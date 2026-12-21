#!/usr/bin/env python3
"""Verify studio layout, external binaries, Python dependencies, assets, and GPU access for In This World Skill."""
from __future__ import annotations

import argparse
import importlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def _run_ver(cmd: list[str]) -> str | None:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        out = (r.stdout or r.stderr or "").strip().splitlines()
        return out[0] if out else None
    except Exception:
        return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Check $ITW_STUDIO setup and dependencies.")
    ap.add_argument("--json", action="store_true", help="Print JSON summary.")
    args = ap.parse_args()

    studio = Path(os.environ.get("ITW_STUDIO", os.path.expanduser("~/itw-studio"))).expanduser()
    out_dir = Path(os.environ.get("ITW_OUT_DIR", os.path.expanduser("~/itw_out"))).expanduser()
    blender_env = os.environ.get("BLENDER_BIN", "")
    blender_candidates = [
        blender_env,
        str(studio / "blender-4.0.2-linux-x64" / "blender"),
        shutil.which("blender") or "",
    ]
    blender_bin = next((c for c in blender_candidates if c and Path(c).exists()), "")

    checks: list[dict] = []

    def add(name: str, ok: bool, level: str, detail: str) -> None:
        checks.append({"name": name, "ok": ok, "level": level, "detail": detail})

    # Core tools
    add("python", sys.version_info >= (3, 10), "FAIL", f"{sys.version.split()[0]} ({sys.executable})")

    ff_v = _run_ver(["ffmpeg", "-version"])
    add("ffmpeg", bool(ff_v), "FAIL", ff_v or "not found on PATH")
    fp_v = _run_ver(["ffprobe", "-version"])
    add("ffprobe", bool(fp_v), "FAIL", fp_v or "not found on PATH")

    bl_v = _run_ver([blender_bin, "--version"]) if blender_bin else None
    bl_ok = bool(bl_v and "4.0." in bl_v)
    add("blender_4.0", bl_ok, "WARN" if not blender_bin else ("PASS" if bl_ok else "WARN"),
        f"{bl_v} ({blender_bin})" if bl_v else "Blender 4.0.x not found (set BLENDER_BIN or run setup_studio.sh)")

    # Python modules
    mods = ["numpy", "scipy", "PIL", "cv2", "soundfile", "pocketsphinx", "edge_tts", "faster_whisper", "librosa"]
    missing_mods = []
    for m in mods:
        try:
            importlib.import_module(m)
        except Exception:
            missing_mods.append(m)
    add("python_deps", len(missing_mods) == 0, "FAIL",
        "all installed" if not missing_mods else f"missing: {', '.join(missing_mods)}")

    # Studio structure
    required_paths = [
        studio / "town-story-engine" / "bounce" / "render" / "blender_vfx.py",
        studio / "town-story-engine" / "bounce" / "moves" / "sakuga_combat.py",
        studio / "town-story-engine" / "bounce" / "moves" / "r6_alive.py",
        studio / "townvid" / "shared" / "master.py",
        studio / "townvid" / "shared" / "planlib.py",
        studio / "tools" / "colab_blender.py",
        studio / "colab" / "make_episode_scripts.py",
    ]
    missing_studio = [str(p.relative_to(studio)) for p in required_paths if not p.exists()]
    add("studio_layout", len(missing_studio) == 0, "WARN",
        f"ok at {studio}" if not missing_studio else f"incomplete studio ({studio}); missing {len(missing_studio)} files")
    add("out_dir", out_dir.exists(), "WARN", str(out_dir))

    # External downloadable assets
    tse = studio / "town-story-engine"
    add("cc0_fantasy_kits", (tse / "assets" / "fantasy_cc0").exists(), "WARN",
        str(tse / "assets" / "fantasy_cc0"))
    forma_dir = tse / "assets" / "forma"
    forma_glbs = list(forma_dir.glob("*.glb")) if forma_dir.exists() else []
    cc0_jjk_dir = tse / "assets" / "cc0_jjk"
    cc0_jjk_files = [p for p in cc0_jjk_dir.iterdir() if p.is_file()] if cc0_jjk_dir.exists() else []
    add(
        "forma_glb_vault",
        len(forma_glbs) > 0 and cc0_jjk_dir.exists(),
        "WARN",
        f"forma={len(forma_glbs)} .glb ({forma_dir}); cc0_jjk={len(cc0_jjk_files)} files ({cc0_jjk_dir})",
    )
    add("face_decals", (tse / "assets" / "generated" / "faces" / "determined_talk_a.png").exists(), "WARN",
        "run tools/build_expressive_faces.py")
    add("huss_cc_sfx", (tse / "assets" / "sfx" / "huss_cc_0.wav").exists(), "WARN",
        "download CC BY 4.0 huss & run colab/huss_cut.py")
    music_dir = Path.home() / "music_cc0"
    add("music_cc0", music_dir.exists(), "WARN", f"{music_dir} (OpenGameArt CC0 tracks)")

    # Turnkey Local-GPU runners
    import ast
    runner_paths = [
        studio / "townvid" / "shared" / "local_gpu_render.py",
        studio / "townvid" / "shared" / "local_gpu_voice.py",
    ]
    runner_status = []
    runners_ok = True
    for rp in runner_paths:
        if not rp.exists():
            runners_ok = False
            runner_status.append(f"{rp.name}: missing")
        else:
            try:
                ast.parse(rp.read_text(encoding="utf-8"), filename=str(rp))
                runner_status.append(f"{rp.name}: ok")
            except SyntaxError as exc:
                runners_ok = False
                runner_status.append(f"{rp.name}: syntax error L{exc.lineno}")
    add("local_gpu_runners", runners_ok, "WARN", "; ".join(runner_status))

    # PyTorch / CUDA probe (safe if torch is not installed)
    try:
        import torch  # type: ignore
        tv = getattr(torch, "__version__", "unknown")
        if torch.cuda.is_available():
            dev_name = torch.cuda.get_device_name(0)
            props = torch.cuda.get_device_properties(0)
            vram_gb = props.total_memory / (1024 ** 3)
            add("torch_cuda", True, "WARN", f"torch {tv} | CUDA ready: {dev_name} ({vram_gb:.1f} GB)")
        else:
            add("torch_cuda", False, "WARN", f"torch {tv} installed (CPU only; CUDA unavailable)")
    except Exception:
        add("torch_cuda", False, "WARN", "torch not installed (optional; needed for local GPU qwen3/chatterbox)")

    # GPU / Compute options
    gpu_notes = []
    nv = _run_ver(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"])
    if nv:
        gpu_notes.append(f"local GPU: {nv}")
    colab_bin = shutil.which("colab") or str(Path.home() / ".local" / "bin" / "colab")
    if Path(colab_bin).exists():
        gpu_notes.append(f"colab CLI: {colab_bin}")
    if os.environ.get("RUNPOD_API_KEY"):
        gpu_notes.append("RUNPOD_API_KEY set")
    add("gpu_backend", len(gpu_notes) > 0, "WARN",
        "; ".join(gpu_notes) if gpu_notes else "none detected yet (CPU fallback only unless Colab/local GPU/RunPod configured)")

    if args.json:
        print(json.dumps({"studio": str(studio), "out_dir": str(out_dir), "checks": checks}, indent=2))
    else:
        print(f"ITW_STUDIO  = {studio}")
        print(f"ITW_OUT_DIR = {out_dir}\n")
        for c in checks:
            tag = "OK  " if c["ok"] else c["level"].ljust(4)
            print(f"[{tag}] {c['name']:18s} {c['detail']}")

    hard_fails = [c for c in checks if not c["ok"] and c["level"] == "FAIL"]
    return 1 if hard_fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
