#!/usr/bin/env python3
"""Render Episode 026 v3 VFX Peak Lookdev Grid + 24 FPS Consecutive Acting/Lip-Sync/Slow-Mo Proof Strips."""
from __future__ import annotations

import glob
import importlib.util
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw

STUDIO = Path(__file__).resolve().parents[2]
ENGINE = STUDIO / "town-story-engine"
EP_DIR = STUDIO / "townvid" / "episodes" / "026"
BLENDER = Path("/home/antigravity/blender-4.0.2-linux-x64/blender")
ART_DIR = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/b7adf685-0d06-4360-ae5e-99701cd710d9"
)

_cs = importlib.util.spec_from_file_location("ep_config", str(EP_DIR / "ep_config.py"))
CFG = importlib.util.module_from_spec(_cs)
_cs.loader.exec_module(CFG)
RENDER_FPS = int(getattr(CFG, "RENDER_FPS", 24))

os.environ["BOUNCE_FPS"] = str(RENDER_FPS)
os.environ["TSE_ASPECT"] = "16:9"
sys.path[:0] = [
    str(ENGINE / "bounce" / "core"),
    str(ENGINE / "bounce" / "moves"),
    str(ENGINE / "bounce" / "camera"),
    str(ENGINE / "bounce" / "tools"),
]
import anim  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "story_ep26", str(ENGINE / "bounce" / "clips" / CFG.CLIP / "story.py")
)
story = importlib.util.module_from_spec(spec)
spec.loader.exec_module(story)


def _peak_vfx_frame(data: dict, fallback_frac: float = 0.5) -> int:
    n_fr = max(1, len(data["frames"]))
    bvfx = [e for e in data.get("effects", []) if str(e.get("kind", "")).startswith("bvfx_")]
    if not bvfx:
        return max(1, min(n_fr, int(round(n_fr * fallback_frac))))
    priority = {
        "bvfx_severance_dome": 6,
        "bvfx_calamity_beam": 6,
        "bvfx_sovereign_halo": 5,
        "bvfx_solar_judgment": 5,
        "bvfx_slash_wave": 4,
        "bvfx_aura_pillar": 3,
        "bvfx_system_holo": 3,
        "bvfx_clash_burst": 2,
    }
    best = max(
        bvfx,
        key=lambda e: (
            7 if e.get("tier") == "heaven_sever" else priority.get(e.get("kind", ""), 1),
            float(e.get("width", e.get("radius", e.get("length", e.get("height", 1.0))))),
        ),
    )
    t0 = float(best.get("t", 0.0))
    dur = float(best.get("dur", 0.8))
    t_pk = t0 + min(0.45 * dur, 0.55)
    fr = int(round(t_pk * float(RENDER_FPS))) + 1
    return max(1, min(n_fr, fr))


def _render_seg_frames(job: tuple[int, list[int]]) -> tuple[int, dict[int, Path]]:
    idx, frame_nums = job
    t0 = time.perf_counter()
    smoke_dir = EP_DIR / "smoke_v2" / f"seg_{idx:02d}"
    smoke_dir.mkdir(parents=True, exist_ok=True)
    for p in glob.glob(str(smoke_dir / "*.png")):
        os.remove(p)

    sc = story.build(idx)
    data = sc.bake(RENDER_FPS)
    n_fr = max(1, len(data["frames"]))
    if not frame_nums:
        frame_nums = [_peak_vfx_frame(data)]
    frame_nums = sorted({max(1, min(n_fr, f)) for f in frame_nums})
    bpath = smoke_dir / "bake.json"
    anim.save(data, str(bpath))

    env_seg = dict(
        os.environ,
        SEG=str(idx),
        BOUNCE_FPS=str(RENDER_FPS),
        TSE_ASPECT="16:9",
        CINEMA_HQ="1",
        LP_NUM_THREADS="2",
        OMP_NUM_THREADS="2",
    )
    env_seg.pop("CPU_FAST", None)

    ranges: list[tuple[int, int]] = []
    for f in frame_nums:
        if ranges and f <= ranges[-1][1] + 2:
            ranges[-1] = (ranges[-1][0], f)
        else:
            ranges.append((f, f))

    for r0, r1 in ranges:
        cmd = [
            str(BLENDER), "-b", "--factory-startup", "-noaudio",
            "--python", str(ENGINE / "bounce" / "render" / "blender_render.py"),
            "--", str(bpath), str(smoke_dir),
            "--res", "960x540", "--samples", "2", "--frames", f"{r0}-{r1}",
            "--blur", "0.0", "--dof", "0", "--quality", "preview",
        ]
        r = subprocess.run(cmd, env=env_seg, capture_output=True, text=True)
        if "RENDERED" not in r.stdout:
            raise RuntimeError(f"Smoke seg {idx} frames {r0}-{r1} failed:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")

    out_map: dict[int, Path] = {}
    all_pngs = sorted(Path(p) for p in glob.glob(str(smoke_dir / "*.png")))
    for p in all_pngs:
        digits = "".join(ch for ch in p.stem if ch.isdigit())
        if digits and int(digits) in frame_nums:
            out_map[int(digits)] = p
    print(f"[smoke_v2] Seg {idx:02d} rendered {sorted(out_map.keys())} @ {RENDER_FPS}fps in {time.perf_counter()-t0:.1f}s", flush=True)
    return idx, out_map


def _label(im: Image.Image, txt: str) -> Image.Image:
    im = im.copy()
    d = ImageDraw.Draw(im)
    d.rectangle([6, 6, 8 + len(txt) * 7 + 12, 28], fill=(10, 14, 24))
    d.text((12, 10), txt, fill=(253, 224, 71))
    return im


def main() -> None:
    only_set = None
    if "--only" in sys.argv:
        oi = sys.argv.index("--only")
        if oi + 1 < len(sys.argv):
            only_set = {int(x) for x in sys.argv[oi + 1].split(",") if x.strip()}

    # Dynamically compute 24fps target frame numbers for proof strips
    b0_frames = [3, 7, 11, 15, 19, 24]
    b2_frames = [20, 88]
    b7_frames = [36, 72]
    b14_frames = [56, 60, 64, 68]
    b33_frames = [46, 52, 58]
    b46_frames = [18, 30, 42]

    jobs = [
        (0, b0_frames),
        (2, b2_frames),
        (7, b7_frames),
        (9, []),
        (14, b14_frames),
        (23, []),
        (33, b33_frames),
        (38, []),
        (46, b46_frames),
        (49, []),
        (53, []),
        (55, []),
        (63, []),
    ]
    res_map: dict[int, dict[int, Path]] = {}
    run_jobs = []
    for idx, fns in jobs:
        sdir = EP_DIR / "smoke_v2" / f"seg_{idx:02d}"
        existing = {int("".join(c for c in p.stem if c.isdigit())): p for p in sorted(Path(p) for p in glob.glob(str(sdir / "*.png")))}
        if only_set is not None and idx not in only_set and existing and (not fns or all(f in existing for f in fns)):
            res_map[idx] = existing
        else:
            run_jobs.append((idx, fns))

    with ThreadPoolExecutor(max_workers=2) as ex:
        for idx, fmap in ex.map(_render_seg_frames, run_jobs):
            res_map[idx] = fmap

    # 1. Build 2x5 VFX Lookdev & Cinematography Grid
    vfx_panels = [
        (0, 15, "B00: 286-BPM HUSS + Bullet-Time"),
        (7, 72, "B07: Still Tae-Min + 18m Solar Pillar"),
        (9, None, "B09: Bullet-Time Parry + Clash"),
        (23, None, "B23: Zolly 28m Crimson Severance"),
        (33, 52, "B33: Bullet-Time Blade Catch"),
        (38, None, "B38: Millionth Swing Awaken"),
        (46, 30, "B46: Sovereign vs Monarch Flurry"),
        (49, None, "B49: Bullet-Time Calamity Beam"),
        (53, None, "B53: 16x Golden Swords Halo"),
        (55, None, "B55: 35m Heaven-Severing Dawn"),
    ]
    tw, th = 640, 360
    grid = Image.new("RGB", (tw * 2, th * 5), (8, 10, 16))
    for i, (seg_i, f_pick, title) in enumerate(vfx_panels):
        fmap = res_map[seg_i]
        fn = f_pick if (f_pick and f_pick in fmap) else sorted(fmap.keys())[len(fmap) // 2]
        im = Image.open(fmap[fn]).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        im = _label(im, f"{title} (f{fn})")
        grid.paste(im, ((i % 2) * tw, (i // 2) * th))
    vfx_out = ART_DIR / "ep26_smoke_strip.jpg"
    grid.save(vfx_out, quality=93)
    print(f"[smoke_v2] Saved VFX & Cinema Grid -> {vfx_out}", flush=True)

    # 2. Build 3x6 24-FPS Motion, Acting, Lip-Sync & Slow-Mo Proof Strip
    mw, mh = 420, 236
    mgrid = Image.new("RGB", (mw * 6, mh * 3), (8, 10, 16))

    # Row 1: Beat 0 HUSS + Slow-Mo (6 frames)
    for c, fn in enumerate(sorted(res_map[0].keys())[:6]):
        im = Image.open(res_map[0][fn]).convert("RGB").resize((mw, mh), Image.Resampling.LANCZOS)
        im = _label(im, f"B00 f{fn} t={fn/RENDER_FPS:.2f}s (HUSS kata)")
        mgrid.paste(im, (c * mw, 0))

    # Row 2: Literal Acting + Lip-Sync Progression (B02 kneel/tag, B07 still, B14 4-frame tend_hands + talking)
    row2 = [
        (2, b2_frames[1], "B02 shield->kneel & tag"),
        (7, b7_frames[1], "B07 still Tae-Min arms crossed"),
        (14, b14_frames[0], f"B14 tend_hands f{b14_frames[0]} (talk)"),
        (14, b14_frames[1], f"B14 tend_hands f{b14_frames[1]} (talk)"),
        (14, b14_frames[2], f"B14 tend_hands f{b14_frames[2]} (talk)"),
        (14, b14_frames[3], f"B14 tend_hands f{b14_frames[3]} (talk)"),
    ]
    for c, (si, fn, lbl) in enumerate(row2):
        fmap = res_map[si]
        pk = fn if fn in fmap else sorted(fmap.keys())[0]
        im = Image.open(fmap[pk]).convert("RGB").resize((mw, mh), Image.Resampling.LANCZOS)
        im = _label(im, lbl)
        mgrid.paste(im, (c * mw, mh))

    # Row 3: Beat 33 Slow-Mo Blade Catch Orbit (3 frames) + Beat 46 Multi-Angle Duel (3 frames)
    row3 = [
        (33, b33_frames[0], f"B33 slow-mo catch f{b33_frames[0]}"),
        (33, b33_frames[1], f"B33 slow-mo orbit f{b33_frames[1]}"),
        (33, b33_frames[2], f"B33 slow-mo orbit f{b33_frames[2]}"),
        (46, b46_frames[0], f"B46 duel clash f{b46_frames[0]}"),
        (46, b46_frames[1], f"B46 duel clash f{b46_frames[1]}"),
        (46, b46_frames[2], f"B46 duel clash f{b46_frames[2]}"),
    ]
    for c, (si, fn, lbl) in enumerate(row3):
        fmap = res_map[si]
        pk = fn if fn in fmap else sorted(fmap.keys())[0]
        im = Image.open(fmap[pk]).convert("RGB").resize((mw, mh), Image.Resampling.LANCZOS)
        im = _label(im, lbl)
        mgrid.paste(im, (c * mw, mh * 2))

    mot_out = ART_DIR / "ep26_v2_motion_proof.jpg"
    mgrid.save(mot_out, quality=93)
    print(f"[smoke_v2] Saved 24fps Motion/Face/Lip-Sync Proof -> {mot_out}", flush=True)


if __name__ == "__main__":
    main()
