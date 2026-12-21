#!/usr/bin/env python3
"""Turnkey Local-GPU / CPU Blender 4.0 EEVEE renderer for In-This-World episodes.

Generalized from Ep28's `ep28_render_daemon.py` and `cpu_render.py`:
  - Sorts segments longest-first by `bake.json` byte size for balanced multi-worker utilization.
  - Per-frame resume (`os.path.getsize(frame) > 1024`).
  - Exports `GPU_HQ=1`, `CINEMA_HQ=1`, `PAINTED=1`, `BOUNCE_FPS`, and `TSE_ASPECT`.
  - Sets NVIDIA EGL env vars ONLY on Linux when the exact files/dirs exist on disk.
  - Supports `--smoke`, `--proof-grid`, `--segs` (pass-2 targeted re-renders), `--join` (ffmpeg -> raw.mp4),
    `--cpu` fallback, `--dry-run`, and graceful Ctrl+C subprocess shutdown.

Examples:
    python3 local_gpu_render.py --ep 028 --workers 3 --res 1280x720 --samples 4 --dof 0 --proof-grid --join
    python3 local_gpu_render.py --ep 027 --res 1080x1920 --smoke --segs 0,14,24
    python3 local_gpu_render.py --clip /path/to/clip --segs 4,12-15 --workers 2 --dry-run
"""
from __future__ import annotations

import argparse
import concurrent.futures
import glob
import importlib.util
import json
import math
import os
import platform
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

_ACTIVE_PROCS: set[subprocess.Popen[str]] = set()
_PROCS_LOCK = threading.Lock()
_STOP_EVENT = threading.Event()


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def _find_studio_root() -> Path:
    env_studio = os.environ.get("ITW_STUDIO", "").strip()
    if env_studio and Path(env_studio).exists():
        return Path(env_studio).expanduser().resolve()
    here = Path(__file__).resolve()
    # Layout A: $STUDIO/townvid/shared/local_gpu_render.py
    if (here.parents[2] / "town-story-engine").exists():
        return here.parents[2]
    # Layout B: $SKILL/studio/townvid/shared/local_gpu_render.py
    if (here.parents[2] / "engine_overlay" / "town-story-engine").exists():
        return here.parents[2]
    return here.parents[2]


def _find_engine_root(studio: Path) -> Path:
    for cand in (
        studio / "town-story-engine",
        studio / "engine_overlay" / "town-story-engine",
    ):
        if (cand / "bounce" / "render" / "blender_render.py").exists():
            return cand
    return studio / "town-story-engine"


def _find_blender(explicit: str | None, studio: Path) -> str:
    candidates = [
        explicit or "",
        os.environ.get("BLENDER_BIN", ""),
        str(studio / "blender-4.0.2-linux-x64" / "blender"),
        str(Path.home() / "blender-4.0.2-linux-x64" / "blender"),
        shutil.which("blender") or "",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return str(c)
    return explicit or os.environ.get("BLENDER_BIN", "") or "blender"


def _load_ep_config(ep_dir: Path) -> Any | None:
    cfg_path = ep_dir / "ep_config.py"
    if not cfg_path.exists():
        return None
    spec = importlib.util.spec_from_file_location("ep_config_local_gpu", str(cfg_path))
    if spec is None or spec.loader is None:
        return None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _parse_segs(spec: str, available: list[int]) -> list[int]:
    if not spec.strip():
        return available
    want: set[int] = set()
    avail_set = set(available)
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a_s, b_s = part.split("-", 1)
            a, b = int(a_s), int(b_s)
            for i in range(min(a, b), max(a, b) + 1):
                if i in avail_set:
                    want.add(i)
        else:
            idx = int(part)
            if idx in avail_set:
                want.add(idx)
    return sorted(want)


def _find_segs_root(clip_dir: Path) -> Path:
    for name in ("segs_cpu", "segs"):
        d = clip_dir / name
        if d.exists() and any(c.is_dir() and c.name.isdigit() for c in d.iterdir()):
            return d
    return clip_dir / "segs_cpu"


def _build_env(seg_idx: int, fps: int, aspect: str, use_cpu: bool) -> dict[str, str]:
    env = dict(os.environ)
    env["SEG"] = str(seg_idx)
    env["BOUNCE_FPS"] = str(fps)
    env["TSE_ASPECT"] = aspect
    env["GPU_HQ"] = "0" if use_cpu else "1"
    env["CINEMA_HQ"] = "1"
    env["PAINTED"] = "1"
    if use_cpu:
        env["LP_NUM_THREADS"] = env.get("LP_NUM_THREADS", "2")
        env["OMP_NUM_THREADS"] = env.get("OMP_NUM_THREADS", "2")
    else:
        # Conditional NVIDIA EGL setup: only apply on Linux when exact files/dirs exist.
        if platform.system() == "Linux":
            egl_vendor = "/usr/share/glvnd/egl_vendor.d/10_nvidia.json"
            if Path(egl_vendor).is_file():
                env["__EGL_VENDOR_LIBRARY_FILENAMES"] = egl_vendor
            nv_lib_dirs = [d for d in ("/usr/lib64-nvidia", "/usr/lib/x86_64-linux-gnu/nvidia") if Path(d).is_dir()]
            if nv_lib_dirs:
                cur_ld = env.get("LD_LIBRARY_PATH", "")
                prefix = ":".join(nv_lib_dirs)
                env["LD_LIBRARY_PATH"] = f"{prefix}:{cur_ld}" if cur_ld else prefix
    return env


def _register_signal_handlers() -> None:
    def _handle(signum: int, _frame: Any) -> None:
        _STOP_EVENT.set()
        log(f"Received signal {signum}; terminating active Blender worker(s)...")
        with _PROCS_LOCK:
            for p in list(_ACTIVE_PROCS):
                try:
                    p.terminate()
                except Exception:
                    pass

    signal.signal(signal.SIGINT, _handle)
    signal.signal(signal.SIGTERM, _handle)


def _run_subprocess_cancellable(cmd: list[str], env: dict[str, str]) -> tuple[int, str, str]:
    if _STOP_EVENT.is_set():
        return -1, "", "cancelled"
    proc = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    with _PROCS_LOCK:
        _ACTIVE_PROCS.add(proc)
    try:
        stdout, stderr = proc.communicate()
        return proc.returncode, stdout or "", stderr or ""
    except KeyboardInterrupt:
        _STOP_EVENT.set()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        raise
    finally:
        with _PROCS_LOCK:
            _ACTIVE_PROCS.discard(proc)


def _count_bake_frames(bake_path: Path) -> int:
    data = json.loads(bake_path.read_text(encoding="utf-8"))
    return max(1, len(data.get("frames", [])))


def _first_missing_frame(fdir: Path, total_frames: int) -> int:
    s = 1
    while s <= total_frames:
        fp = fdir / f"{s:04d}.png"
        if not fp.exists() or fp.stat().st_size <= 1024:
            return s
        s += 1
    return total_frames + 1


def _render_segment(
    idx: int,
    segs_root: Path,
    blender_bin: str,
    render_script: Path,
    res: str,
    samples: int,
    blur: float,
    dof: int,
    quality: str,
    fps: int,
    aspect: str,
    use_cpu: bool,
    smoke: bool,
    retries: int,
    err_dir: Path,
    dry_run: bool,
) -> tuple[int, str, int, float]:
    if _STOP_EVENT.is_set():
        return idx, "CANCELLED", 0, 0.0

    t0 = time.perf_counter()
    seg_dir = segs_root / str(idx)
    bake_path = seg_dir / "bake.json"
    if not bake_path.exists():
        return idx, "NO_BAKE", 0, 0.0

    n_frames = _count_bake_frames(bake_path)
    if smoke:
        fdir = seg_dir / "smoke_frames"
        fdir.mkdir(parents=True, exist_ok=True)
        mid = max(1, int(round(n_frames * 0.5)))
        frame_range = f"{mid}-{mid}"
        planned_count = 1
    else:
        fdir = seg_dir / "frames"
        fdir.mkdir(parents=True, exist_ok=True)
        start_fr = _first_missing_frame(fdir, n_frames)
        if start_fr > n_frames:
            log(f"[CACHED] seg={idx:03d} ({n_frames} frames)")
            return idx, "CACHED", 0, time.perf_counter() - t0
        frame_range = f"{start_fr}-{n_frames}"
        planned_count = n_frames - start_fr + 1

    env = _build_env(idx, fps, aspect, use_cpu)
    cmd = [
        blender_bin, "-b", "--factory-startup", "-noaudio",
        "--python", str(render_script), "--",
        str(bake_path), str(fdir),
        "--res", res,
        "--samples", str(samples),
        "--frames", frame_range,
        "--blur", str(blur),
        "--dof", str(dof),
        "--quality", quality,
    ]
    if dry_run:
        log(f"[DRY-RUN] seg={idx:03d} bake={bake_path.stat().st_size}B frames={frame_range} cmd={' '.join(cmd)}")
        return idx, "DRY_RUN", planned_count, 0.0

    err_dir.mkdir(parents=True, exist_ok=True)
    for att in range(1, retries + 1):
        if _STOP_EVENT.is_set():
            return idx, "CANCELLED", 0, time.perf_counter() - t0
        rc, out, err = _run_subprocess_cancellable(cmd, env)
        if rc == 0 and "RENDERED" in out:
            dt = time.perf_counter() - t0
            log(f"[DONE] seg={idx:03d} frames={frame_range} ({planned_count} fr) dt={dt:.1f}s")
            return idx, "DONE", planned_count, dt
        err_file = err_dir / f"render_err_{idx:03d}.txt"
        err_file.write_text((out[-4000:] if out else "") + "\n---\n" + (err[-4000:] if err else ""), encoding="utf-8")
        log(f"[RETRY] seg={idx:03d} att={att}/{retries} rc={rc} err_log={err_file.name}")

    log(f"[ERR] seg={idx:03d} failed after {retries} attempts")
    return idx, "ERR", 0, time.perf_counter() - t0


def _build_proof_grid(clip_dir: Path, segs_root: Path, seg_indices: list[int], smoke: bool, out_path: Path | None = None) -> Path | None:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        log("[WARN] Pillow not installed; skipping --proof-grid.")
        return None

    thumbs: list[tuple[int, Path]] = []
    for idx in sorted(seg_indices):
        fdir = segs_root / str(idx) / ("smoke_frames" if smoke else "frames")
        pngs = sorted(p for p in fdir.glob("*.png") if p.stat().st_size > 1024)
        if not pngs:
            continue
        pick = pngs[len(pngs) // 2]
        thumbs.append((idx, pick))

    if not thumbs:
        log("[WARN] No rendered frames found for --proof-grid.")
        return None

    sample = Image.open(thumbs[0][1]).convert("RGB")
    tw = 320
    th = max(120, int(round(tw * sample.height / max(1, sample.width))))
    cols = min(6, max(1, int(math.ceil(math.sqrt(len(thumbs))))))
    rows = int(math.ceil(len(thumbs) / cols))
    grid = Image.new("RGB", (cols * tw, rows * th), (16, 18, 22))
    draw = ImageDraw.Draw(grid)

    for pos, (idx, p) in enumerate(thumbs):
        r, c = divmod(pos, cols)
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        grid.paste(im, (c * tw, r * th))
        draw.rectangle((c * tw + 4, r * th + 4, c * tw + 74, r * th + 24), fill=(0, 0, 0))
        draw.text((c * tw + 10, r * th + 8), f"S{idx:03d}", fill=(255, 230, 120))

    dest = out_path or (clip_dir / "all_scenes_proof.jpg")
    grid.save(dest, quality=92)
    log(f"[PROOF-GRID] Saved {len(thumbs)} tiles ({cols}x{rows}) -> {dest}")
    return dest


def _join_to_raw_mp4(clip_dir: Path, segs_root: Path, seg_indices: list[int], fps: int, out_mp4: Path | None = None, dry_run: bool = False) -> Path | None:
    dest = out_mp4 or (clip_dir / "raw.mp4")
    ordered = sorted(seg_indices)
    concat_file = clip_dir / "_concat_raw.txt"
    mp4_parts = [segs_root / str(i) / "seg.mp4" for i in ordered]

    if all(p.exists() and p.stat().st_size > 1024 for p in mp4_parts):
        lines = [f"file '{p.resolve()}'" for p in mp4_parts]
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_file), "-c", "copy", str(dest)]
        mode = "seg.mp4 stream-copy"
    else:
        frame_files: list[Path] = []
        for i in ordered:
            fdir = segs_root / str(i) / "frames"
            pngs = sorted(p for p in fdir.glob("*.png") if p.stat().st_size > 1024)
            frame_files.extend(pngs)
        if not frame_files:
            log("[WARN] No segment MP4s or PNG frames found to join.")
            return None
        lines = [f"file '{p.resolve()}'\nduration {1.0 / max(1, fps):.6f}" for p in frame_files]
        # Repeat last frame per ffmpeg concat demuxer spec so final duration isn't dropped
        lines.append(f"file '{frame_files[-1].resolve()}'")
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_file),
            "-vsync", "cfr", "-r", str(fps),
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            str(dest),
        ]
        mode = f"{len(frame_files)} PNG frames -> libx264 @ {fps}fps"

    if dry_run:
        log(f"[DRY-RUN] Join ({mode}) -> {dest}")
        return dest

    concat_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        subprocess.run(cmd, check=True)
    finally:
        concat_file.unlink(missing_ok=True)
    log(f"[JOIN] Wrote {dest} ({mode})")
    return dest


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description="Turnkey Local-GPU (or --cpu) Blender 4.0 EEVEE renderer with longest-first scheduling and per-frame resume."
    )
    ap.add_argument("--ep", default="", help="Episode directory name/number under townvid/episodes/ (e.g. 028)")
    ap.add_argument("--clip", default="", help="Explicit clip folder path (overrides --ep lookup)")
    ap.add_argument("--workers", type=int, default=3, help="Parallel Blender worker count (default: 3; scale to VRAM)")
    ap.add_argument("--res", default="", help="Render resolution WxH (e.g. 1280x720, 720x1280, 1920x1080, 1080x1920)")
    ap.add_argument("--samples", type=int, default=4, help="EEVEE TAA render samples (default: 4)")
    ap.add_argument("--blur", type=float, default=0.0, help="Motion blur shutter (default: 0.0)")
    ap.add_argument("--dof", type=int, default=0, help="Depth of field toggle: 0=off (Ep28 auto-DOF fix), 1=on, -1=auto (default: 0)")
    ap.add_argument("--quality", default="preview", help="Quality preset passed to blender_render.py (default: preview)")
    ap.add_argument("--blender", default="", help="Path to Blender executable (fallback: BLENDER_BIN env or PATH)")
    ap.add_argument("--fps", type=int, default=0, help="Override BOUNCE_FPS (default: ep_config.RENDER_FPS or 24)")
    ap.add_argument("--smoke", action="store_true", help="Render quick single mid-frame smoke test per selected segment")
    ap.add_argument("--proof-grid", action="store_true", help="Assemble all_scenes_proof.jpg contact sheet across rendered scenes")
    ap.add_argument("--segs", default="", help="Comma-separated segment IDs/ranges to render (e.g. 0,4,12-15 for pass-2 fixes)")
    ap.add_argument("--join", action="store_true", help="Concatenate finished segment mp4s/frames via ffmpeg into raw.mp4")
    ap.add_argument("--cpu", action="store_true", help="Force CPU fallback instead of GPU/EGL")
    ap.add_argument("--retries", type=int, default=3, help="Retry count per failed segment (default: 3)")
    ap.add_argument("--dry-run", action="store_true", help="Print planned commands without launching Blender or ffmpeg")
    return ap


def main() -> int:
    ap = build_arg_parser()
    args = ap.parse_args()

    if not args.ep and not args.clip:
        ap.error("Specify at least one of --ep or --clip.")

    studio = _find_studio_root()
    engine = _find_engine_root(studio)
    render_script = engine / "bounce" / "render" / "blender_render.py"

    cfg = None
    ep_dir: Path | None = None
    if args.ep:
        cand_ep = Path(args.ep)
        ep_dir = cand_ep if cand_ep.is_dir() else (studio / "townvid" / "episodes" / args.ep)
        cfg = _load_ep_config(ep_dir)

    if args.clip:
        clip_dir = Path(args.clip).expanduser().resolve()
    elif cfg is not None and hasattr(cfg, "CLIP"):
        clip_dir = engine / "bounce" / "clips" / str(cfg.CLIP)
    else:
        raise SystemExit(f"Could not determine clip dir for --ep {args.ep!r} (missing ep_config.py or CLIP); pass --clip explicitly.")

    aspect = os.environ.get("TSE_ASPECT", "").strip() or (str(getattr(cfg, "ASPECT", "16:9")) if cfg else "16:9")
    if aspect not in ("16:9", "9:16"):
        aspect = "16:9"
    fps = args.fps or (int(getattr(cfg, "RENDER_FPS", 24)) if cfg else 24)
    res = args.res.strip() or ("720x1280" if aspect == "9:16" else "1280x720")
    blender_bin = _find_blender(args.blender, studio)

    segs_root = _find_segs_root(clip_dir)
    if not segs_root.exists():
        if args.dry_run:
            log(f"[DRY-RUN] Studio={studio} Engine={engine} Clip={clip_dir} SegsRoot={segs_root} (not found yet)")
            log(f"[DRY-RUN] Blender={blender_bin} Res={res} Aspect={aspect} FPS={fps} Workers={args.workers} CPU={args.cpu}")
            return 0
        raise SystemExit(f"Segment directory not found: {segs_root}")

    available = sorted(int(d.name) for d in segs_root.iterdir() if d.is_dir() and d.name.isdigit() and (d / "bake.json").exists())
    if not available:
        raise SystemExit(f"No segments with bake.json found under {segs_root}")

    selected = _parse_segs(args.segs, available)
    if not selected:
        raise SystemExit(f"No matching segments for --segs {args.segs!r} (available: {available[0]}..{available[-1]})")

    # Sort longest-first by bake.json size for optimal multi-worker load balancing.
    scheduled = sorted(selected, key=lambda i: -(segs_root / str(i) / "bake.json").stat().st_size)
    workers = max(1, min(args.workers, len(scheduled)))
    err_dir = clip_dir / "render_logs"

    log(
        f"START mode={'CPU' if args.cpu else 'GPU/EGL'} segs={len(scheduled)} workers={workers} "
        f"res={res} aspect={aspect} fps={fps} samples={args.samples} dof={args.dof} smoke={args.smoke}"
    )

    _register_signal_handlers()
    results: list[tuple[int, str, int, float]] = []
    t_all = time.perf_counter()
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            futs = [
                ex.submit(
                    _render_segment,
                    i, segs_root, blender_bin, render_script,
                    res, args.samples, args.blur, args.dof, args.quality,
                    fps, aspect, args.cpu, args.smoke, args.retries, err_dir, args.dry_run,
                )
                for i in scheduled
            ]
            for fut in concurrent.futures.as_completed(futs):
                results.append(fut.result())
    except KeyboardInterrupt:
        _STOP_EVENT.set()
        log("Interrupted by user; exiting cleanly.")
        return 130

    n_done = sum(1 for _, st, _, _ in results if st == "DONE")
    n_cached = sum(1 for _, st, _, _ in results if st == "CACHED")
    n_err = sum(1 for _, st, _, _ in results if st == "ERR")
    n_frames = sum(nf for _, _, nf, _ in results)
    log(
        f"SUMMARY done={n_done} cached={n_cached} err={n_err} frames_rendered={n_frames} "
        f"elapsed={time.perf_counter() - t_all:.1f}s"
    )

    if args.proof_grid and not args.dry_run:
        _build_proof_grid(clip_dir, segs_root, selected, smoke=args.smoke)

    if args.join and not args.smoke:
        _join_to_raw_mp4(clip_dir, segs_root, available, fps=fps, dry_run=args.dry_run)

    return 1 if n_err > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
