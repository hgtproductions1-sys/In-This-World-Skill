#!/usr/bin/env python3
"""Zero-drift in-place OpenCV cinema transitions for Episode 027 ("Sky-Eagle Town").

Guarantees:
  - Total frame count in `frames_cpu/` NEVER changes (atomic `.tmp.png` -> `os.replace`).
  - Protects +/-5 frames around every `ep_config.QA` timestamp.
  - Never inverts or darkens luma (bright classic-Roblox palette stays >= 75/255).

Transitions:
  - Directional motion-blur whip-pans (4 frames): B03->B04, B14->B15, B30->B31
  - Radial crash-zooms (4 frames):                B07->B08, B21->B22, B27->B28
  - Warm golden sunrise flash-dissolve (5 frames): B33->B34
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent
STUDIO = ROOT.parents[2]
ENGINE = STUDIO / "town-story-engine"
CLIP = ENGINE / "bounce" / "clips" / "ep27_sky_eagle"
FRAMES_DIR = CLIP / "frames_cpu"


def _clean_tok(w: str) -> str:
    return re.sub(r"[^a-z0-9']+", "", w.lower())


def _find_phrase_time(words: list[str], times: list[list[float]], target: list[str]) -> float | None:
    cleans = [_clean_tok(w) for w in words]
    for cand in (
        [_clean_tok(t) for t in target if _clean_tok(t)],
        [_clean_tok(p) for t in target for p in t.split("-") if _clean_tok(p)],
    ):
        m = len(cand)
        if m:
            for i in range(len(cleans) - m + 1):
                if all(cand[k] in cleans[i + k] for k in range(m)):
                    return float(times[i][0])
    return None


def _atomic_write_png(path: Path, img_bgr: np.ndarray) -> None:
    tmp = path.with_suffix(".tmp.png")
    ok = cv2.imwrite(str(tmp), img_bgr)
    if not ok or not tmp.exists() or tmp.stat().st_size < 1024:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"Failed atomic PNG write for {path}")
    os.replace(str(tmp), str(path))


def _motion_blur_h(img: np.ndarray, ksize: int) -> np.ndarray:
    k = max(3, int(ksize) | 1)
    ker = np.zeros((k, k), dtype=np.float32)
    ker[k // 2, :] = 1.0 / k
    return cv2.filter2D(img, -1, ker, borderType=cv2.BORDER_REPLICATE)


def _zoom_frame(img: np.ndarray, scale: float) -> np.ndarray:
    h, w = img.shape[:2]
    if scale <= 1.001:
        return img
    cw = max(2, int(round(w / scale)))
    ch = max(2, int(round(h / scale)))
    x0 = (w - cw) // 2
    y0 = (h - ch) // 2
    crop = img[y0:y0 + ch, x0:x0 + cw]
    return cv2.resize(crop, (w, h), interpolation=cv2.INTER_LINEAR)


def _radial_zoom_blur(img: np.ndarray, strength: float) -> np.ndarray:
    if strength <= 0.01:
        return img
    acc = img.astype(np.float32)
    steps = (1.0 + 0.03 * strength, 1.0 + 0.06 * strength, 1.0 + 0.10 * strength)
    for s in steps:
        acc += _zoom_frame(img, s).astype(np.float32)
    return np.clip(acc / (1.0 + len(steps)), 0, 255).astype(np.uint8)


def _load_protected_indices(fps: int) -> set[int]:
    prot: set[int] = set()
    cfg_spec = importlib.util.spec_from_file_location("ep027_cfg_tr", str(ROOT / "ep_config.py"))
    cfg = importlib.util.module_from_spec(cfg_spec)
    cfg_spec.loader.exec_module(cfg)

    timings = json.loads((CLIP / "timings.json").read_text(encoding="utf-8"))
    words = list(timings["words"])
    times = list(timings["times"])
    dur = float(timings["duration"])

    for ph, off, _tag in getattr(cfg, "QA", []):
        t_hit = _find_phrase_time(words, times, list(ph))
        if t_hit is None:
            continue
        ts = max(0.2, min(dur - 0.5, t_hit + float(off)))
        fc = int(round(ts * fps))  # 0-based approx
        for df in range(-5, 6):
            if fc + df >= 0:
                prot.add(fc + df)
    return prot


def _cut_frame_map(fps: int) -> dict[tuple[int, int], int]:
    os.environ["BOUNCE_FPS"] = str(fps)
    os.environ["TSE_ASPECT"] = "9:16"
    for sub in ("core", "moves", "camera", "tools"):
        sys.path.insert(0, str(ENGINE / "bounce" / sub))
    spec = importlib.util.spec_from_file_location("story_ep27_tr", str(CLIP / "story.py"))
    story = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(story)
    cuts: dict[tuple[int, int], int] = {}
    for i in range(len(story.SEGMENTS) - 1):
        _n, _s0, s1, _set, _fn = story.SEGMENTS[i]
        _f0, f1 = story.frames_of(_s0, s1)
        cuts[(i, i + 1)] = int(f1)  # 0-based index of first frame of beat i+1
    return cuts


def main() -> None:
    fps = 30
    pngs = sorted(FRAMES_DIR.glob("*.png"), key=lambda p: int(p.stem))
    n_tot = len(pngs)
    assert n_tot > 100, f"Expected rendered frames in {FRAMES_DIR}, found {n_tot}"

    cuts = _cut_frame_map(fps)
    prot = _load_protected_indices(fps)

    applied = 0
    skipped = 0

    def _safe_write(idx: int, img: np.ndarray) -> bool:
        nonlocal skipped
        if idx < 0 or idx >= n_tot or idx in prot:
            skipped += 1
            return False
        _atomic_write_png(pngs[idx], img)
        return True

    # 1) Directional motion-blur whip-pans (4 frames across cut: c-2, c-1, c, c+1)
    whip_pairs = [(3, 4), (14, 15), (30, 31)]
    for pair in whip_pairs:
        c = cuts[pair]
        if c - 2 < 0 or c + 1 >= n_tot:
            continue
        im_out = cv2.imread(str(pngs[c - 1]))
        im_in = cv2.imread(str(pngs[c]))
        if im_out is None or im_in is None:
            continue
        for off, ksize, alpha_in in ((-2, 27, 0.0), (-1, 55, 0.25), (0, 55, 0.75), (1, 27, 1.0)):
            idx = c + off
            base = cv2.imread(str(pngs[idx]))
            if base is None:
                continue
            src = cv2.addWeighted(im_out, 1.0 - alpha_in, im_in, alpha_in, 0.0) if 0.0 < alpha_in < 1.0 else base
            out = _motion_blur_h(src, ksize)
            # subtle bright wind sheen so luma stays high
            out = np.clip(out.astype(np.float32) * 1.04 + 6.0, 0, 255).astype(np.uint8)
            if _safe_write(idx, out):
                applied += 1
        print(f"WHIP_PAN {pair[0]:02d}->{pair[1]:02d} at frame {c}")

    # 2) Radial crash-zooms (4 frames across cut: c-2, c-1, c, c+1)
    crash_pairs = [(7, 8), (21, 22), (27, 28)]
    for pair in crash_pairs:
        c = cuts[pair]
        if c - 2 < 0 or c + 1 >= n_tot:
            continue
        for off, scale, blur in ((-2, 1.08, 0.55), (-1, 1.18, 0.95), (0, 1.18, 0.95), (1, 1.07, 0.50)):
            idx = c + off
            base = cv2.imread(str(pngs[idx]))
            if base is None:
                continue
            z = _zoom_frame(base, scale)
            out = _radial_zoom_blur(z, blur)
            out = np.clip(out.astype(np.float32) * 1.05 + 8.0, 0, 255).astype(np.uint8)
            if _safe_write(idx, out):
                applied += 1
        print(f"CRASH_ZOOM {pair[0]:02d}->{pair[1]:02d} at frame {c}")

    # 3) Warm golden sunrise flash-dissolve (5 frames across cut: c-2..c+2)
    pair = (33, 34)
    c = cuts[pair]
    gold_bgr = np.array([150.0, 225.0, 255.0], dtype=np.float32)  # warm golden-white BGR
    if c - 2 >= 0 and c + 2 < n_tot:
        im_out = cv2.imread(str(pngs[c - 1]))
        im_in = cv2.imread(str(pngs[c]))
        if im_out is not None and im_in is not None:
            for off, a_in, flash in ((-2, 0.15, 0.18), (-1, 0.35, 0.48), (0, 0.65, 0.58), (1, 0.85, 0.34), (2, 1.0, 0.14)):
                idx = c + off
                base = cv2.imread(str(pngs[idx]))
                if base is None:
                    continue
                mix = cv2.addWeighted(im_out, 1.0 - a_in, im_in, a_in, 0.0) if a_in < 1.0 else base
                out = np.clip(mix.astype(np.float32) * (1.0 - flash) + gold_bgr * flash, 0, 255).astype(np.uint8)
                if _safe_write(idx, out):
                    applied += 1
            print(f"GOLDEN_DISSOLVE 33->34 at frame {c}")

    n_after = len(list(FRAMES_DIR.glob("*.png")))
    assert n_after == n_tot, f"Frame drift detected! {n_after} != {n_tot}"
    print(f"TRANSITIONS_OK total_frames={n_after} modified={applied} protected_skips={skipped}")


if __name__ == "__main__":
    main()
