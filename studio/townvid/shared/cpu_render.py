#!/usr/bin/env python3
"""Shared 100%-CPU Blender renderer for any townvid episode (generalised from Ep05).

    python cpu_render.py --ep 006 --smoke 0,5,12      one mid frame per beat -> <artifact>/ep06_smoke_strip.jpg
    python cpu_render.py --ep 006 --range 0-9 --no-join   resumable batch
    python cpu_render.py --ep 006                     all segments + vivid-grade join + foley sfx.json
"""
import argparse
import glob
import importlib.util
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from PIL import Image

import argparse as _ap
_pre = _ap.ArgumentParser(add_help=False)
_pre.add_argument("--ep", required=True, help="episode number, e.g. 006 (reads townvid/episodes/<ep>/ep_config.py)")
_pre_args, _ = _pre.parse_known_args()
STUDIO = Path(__file__).resolve().parents[2]
EP_DIR = STUDIO / "townvid" / "episodes" / _pre_args.ep
_cs = importlib.util.spec_from_file_location("ep_config", str(EP_DIR / "ep_config.py"))
CFG = importlib.util.module_from_spec(_cs)
_cs.loader.exec_module(CFG)
ENGINE = STUDIO / "town-story-engine"
CLIP = ENGINE / "bounce" / "clips" / CFG.CLIP
BLENDER = Path("/home/antigravity/blender-4.0.2-linux-x64/blender")
ART_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/b7adf685-0d06-4360-ae5e-99701cd710d9")

RENDER_FPS = int(getattr(CFG, "RENDER_FPS", 10))
IS_WIDE = getattr(CFG, "ASPECT", "9:16") == "16:9"
IS_CINEMA_HQ = bool(getattr(CFG, "CINEMA_HQ", False))
if IS_WIDE:
    os.environ["TSE_ASPECT"] = "16:9"
else:
    os.environ.pop("TSE_ASPECT", None)
RES = getattr(CFG, "RENDER_RES", ("1280x720" if IS_WIDE else "720x1280") if IS_CINEMA_HQ else ("960x540" if IS_WIDE else "540x960"))
SAMPLES = int(getattr(CFG, "RENDER_SAMPLES", 3 if IS_CINEMA_HQ else 1))
DOF_STR = "0" if (IS_CINEMA_HQ and SAMPLES > 1) else "-1"
JOBS = 1

os.environ["BOUNCE_FPS"] = str(RENDER_FPS)
sys.path[:0] = [
    str(ENGINE / "bounce" / "core"),
    str(ENGINE / "bounce" / "moves"),
    str(ENGINE / "bounce" / "camera"),
    str(ENGINE / "bounce" / "tools"),
]
import anim  # noqa: E402
import foley  # noqa: E402

spec = importlib.util.spec_from_file_location("story_" + CFG.CLIP, str(CLIP / "story.py"))
story = importlib.util.module_from_spec(spec)
spec.loader.exec_module(story)


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def render_smoke(indices: list[int]) -> None:
    smoke_dir = EP_DIR / "smoke_frames"
    smoke_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []
    for idx in indices:
        t_s0 = time.perf_counter()
        sc = story.build(idx)
        data = sc.bake(RENDER_FPS)
        n_fr = max(1, len(data["frames"]))
        mid = max(1, int(n_fr * 0.55))
        bpath = smoke_dir / f"smoke_{idx:02d}.json"
        odir = smoke_dir / f"seg_{idx:02d}"
        odir.mkdir(parents=True, exist_ok=True)
        for p in glob.glob(str(odir / "*.png")):
            os.remove(p)
        anim.save(data, str(bpath))
        env_seg = dict(os.environ, SEG=str(idx), BOUNCE_FPS=str(RENDER_FPS), LP_NUM_THREADS="2", OMP_NUM_THREADS="2")
        if IS_CINEMA_HQ:
            env_seg["CINEMA_HQ"] = "1"
            env_seg.pop("CPU_FAST", None)
        else:
            env_seg["CPU_FAST"] = "1"
        if IS_WIDE:
            env_seg["TSE_ASPECT"] = "16:9"
        cmd = [
            str(BLENDER), "-b", "--factory-startup", "-noaudio",
            "--python", str(ENGINE / "bounce" / "render" / "blender_render.py"),
            "--", str(bpath), str(odir),
            "--res", RES, "--samples", str(SAMPLES), "--frames", f"{mid}-{mid}",
            "--blur", "0.0", "--dof", DOF_STR, "--quality", "preview",
        ]
        r = subprocess.run(cmd, env=env_seg, capture_output=True, text=True)
        if "RENDERED" not in r.stdout:
            raise RuntimeError(f"Smoke seg {idx} failed:\n{r.stdout[-1200:]}\n{r.stderr[-1200:]}")
        png = Path(sorted(glob.glob(str(odir / "*.png")))[0])
        saved.append(png)
        log(f"Smoke seg {idx:02d} ({story.SEGMENTS[idx][3]}, frame {mid}/{n_fr}) -> {png.name} in {time.perf_counter()-t_s0:.2f}s")

    imgs = [Image.open(p).convert("RGB") for p in saved]
    strip = Image.new("RGB", (sum(im.width for im in imgs), imgs[0].height))
    x = 0
    for im in imgs:
        strip.paste(im, (x, 0))
        x += im.width
    out_jpg = ART_DIR / f"ep{_pre_args.ep[-2:]}_smoke_strip.jpg"
    strip.save(out_jpg, quality=92)
    log(f"Saved smoke strip -> {out_jpg}")


def render_one_seg(idx: int) -> tuple[int, int, float]:
    t0 = time.perf_counter()
    name, s0, s1, _set_name, _fn = story.SEGMENTS[idx]
    f0, f1 = story.frames_of(s0, s1)
    expected = max(1, f1 - f0)

    seg_dir = CLIP / "segs_cpu" / str(idx)
    fdir = seg_dir / "frames"
    seg_dir.mkdir(parents=True, exist_ok=True)
    bake_path = seg_dir / "bake.json"

    env_seg = dict(os.environ, SEG=str(idx), BOUNCE_FPS=str(RENDER_FPS), LP_NUM_THREADS="2", OMP_NUM_THREADS="2")
    if IS_CINEMA_HQ:
        env_seg["CINEMA_HQ"] = "1"
        env_seg.pop("CPU_FAST", None)
    else:
        env_seg["CPU_FAST"] = "1"
    if not (bake_path.exists() and bake_path.stat().st_size > 256):
        sc = story.build(idx)
        data = sc.bake(RENDER_FPS)
        anim.save(data, str(bake_path))

    fdir.mkdir(parents=True, exist_ok=True)
    # Remove any truncated partial PNG (<1 KB) and resume from first missing frame 1..expected
    for p in glob.glob(str(fdir / "*.png")):
        if os.path.getsize(p) < 1024:
            os.remove(p)
    start_fr = 1
    while start_fr <= expected and (fdir / f"{start_fr:04d}.png").exists():
        start_fr += 1
    if start_fr > expected:
        return idx, 0, time.perf_counter() - t0

    cmd = [
        str(BLENDER), "-b", "--factory-startup", "-noaudio",
        "--python", str(ENGINE / "bounce" / "render" / "blender_render.py"),
        "--", str(bake_path), str(fdir),
        "--res", RES, "--samples", str(SAMPLES), "--frames", f"{start_fr}-{expected}",
        "--blur", "0.0", "--dof", DOF_STR, "--quality", "preview",
    ]
    r = subprocess.run(cmd, env=env_seg, capture_output=True, text=True)
    if "RENDERED" not in r.stdout:
        raise RuntimeError(f"Segment {idx} ({name}) failed:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    got = len(glob.glob(str(fdir / "*.png")))
    if got < expected:
        raise RuntimeError(f"Segment {idx} produced {got}/{expected} frames")
    return idx, expected - start_fr + 1, time.perf_counter() - t0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", required=True)
    ap.add_argument("--smoke", type=str, default="", help="Comma-separated beat indices for fast single-frame smoke strip")
    ap.add_argument("--range", type=str, default="", help="Inclusive segment range(s) A-B,C-D (e.g. 0-10,24-30)")
    ap.add_argument("--no-join", action="store_true", help="Skip final vivid-grade join pass (for intermediate batches)")
    ap.add_argument("--join-only", action="store_true", help="Join & vivid-grade pre-rendered GPU frames + build sfx.json & amb.json")
    args = ap.parse_args()
    if args.smoke:
        render_smoke([int(x) for x in args.smoke.split(",") if x.strip()])
        return

    t_all = time.perf_counter()
    n_segs = len(story.SEGMENTS)
    if not args.join_only:
        if args.range:
            want: set[int] = set()
            for pr in args.range.split(","):
                pr = pr.strip()
                if not pr:
                    continue
                if "-" in pr:
                    a_str, b_str = pr.split("-", 1)
                    want.update(range(max(0, int(a_str)), min(n_segs, int(b_str) + 1)))
                else:
                    want.add(int(pr))
            indices = sorted(i for i in want if 0 <= i < n_segs)
        else:
            indices = list(range(n_segs))

        total_expected = sum(max(1, story.frames_of(story.SEGMENTS[i][1], story.SEGMENTS[i][2])[1] - story.frames_of(story.SEGMENTS[i][1], story.SEGMENTS[i][2])[0]) for i in indices)
        log(f"Starting 100%-CPU render batch {indices[0]}..{indices[-1]}: {len(indices)} segments, {total_expected} 3D frames @ {RENDER_FPS}fps {RES} ({JOBS} workers)")

        done_frames = 0
        with ThreadPoolExecutor(max_workers=JOBS) as ex:
            futs = {ex.submit(render_one_seg, i): i for i in indices}
            for fut in as_completed(futs):
                idx, n_fr, dt = fut.result()
                done_frames += n_fr
                elapsed = time.perf_counter() - t_all
                rate = done_frames / max(elapsed, 0.1)
                rem = (total_expected - done_frames) / max(rate, 0.01)
                log(f"seg {idx:02d} ({story.SEGMENTS[idx][0]}, {story.SEGMENTS[idx][3]:12s}): {n_fr:3d} fr in {dt:5.1f}s | "
                    f"batch {done_frames}/{total_expected} ({100*done_frames/total_expected:4.1f}%) | ETA {rem/60:4.1f}m")

        if args.no_join:
            log(f"BATCH_DONE {indices[0]}..{indices[-1]} in {(time.perf_counter()-t_all)/60:.1f} min")
            return

    log("Joining & vivid-grading frames...")
    import grade  # noqa: E402

    joined_dir = CLIP / "frames_cpu"
    joined_dir.mkdir(parents=True, exist_ok=True)

    sfx = []
    amb = []
    pairs = []
    prev_set = None
    for i, (_name, t0, t1, set_name, _fn) in enumerate(story.SEGMENTS):
        f0, f1 = story.frames_of(t0, t1)
        need = max(1, f1 - f0)
        src = sorted(glob.glob(str(CLIP / "segs_cpu" / str(i) / "frames" / "*.png")))
        while len(src) < need and src:
            src.append(src[-1])
        for k, s in enumerate(src[:need]):
            pairs.append((s, str(joined_dir / f"{f0 + k + 1:04d}.png")))
        bake = json.loads((CLIP / "segs_cpu" / str(i) / "bake.json").read_text())
        base = f0 / RENDER_FPS
        fx, bed = foley.segment(bake, base, set_name, prev_set)
        sfx += fx
        if bed:
            if amb and amb[-1][2] == bed[2] and abs(amb[-1][1] - bed[0]) < 0.25:
                amb[-1][1] = bed[1]
            else:
                amb.append(list(bed))
        prev_set = set_name
        for e in bake.get("effects", []):
            if e["kind"] == "sfx":
                sfx.append([round(base + e["t"], 3), e["name"], e.get("gain", 1.0), e.get("dur")])

    valid_dsts = {d for _, d in pairs}
    for p in glob.glob(str(joined_dir / "*.png")):
        if p not in valid_dsts or os.path.getsize(p) < 1024:
            os.remove(p)

    grade.grade_files(pairs, "vivid", jobs=None)
    if IS_CINEMA_HQ and getattr(CFG, "CLIP", "") == "ep26_mortal_sovereign":
        shared_dir = str(Path(__file__).resolve().parent)
        if shared_dir not in sys.path:
            sys.path.insert(0, shared_dir)
        import transitions as _tr  # noqa: E402
        sfx.extend(_tr.apply_ep26_transitions(CLIP, joined_dir, fps=RENDER_FPS))
    sfx.sort(key=lambda x: x[0])
    (CLIP / "sfx.json").write_text(json.dumps(sfx), encoding="utf-8")
    (CLIP / "amb.json").write_text(json.dumps(amb), encoding="utf-8")
    log(f"ALL_3D_JOIN_DONE: {len(pairs)} vivid-graded frames + {len(sfx)} foley SFX + {len(amb)} ambience beds in {(time.perf_counter()-t_all)/60:.2f} min")


if __name__ == "__main__":
    main()
