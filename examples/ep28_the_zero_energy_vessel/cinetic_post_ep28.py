#!/usr/bin/env python3
"""Zero-Drift Atomic In-Place Cinetic Post-Compositor (Episode 028 — Leonxlnx/cinetic v3 rules).

Reads `ep28_cinetic_manifest.json` + global PNGs in `frames_cpu/0001.png..NNNN.png`,
applies Cinetic effects atomically (tmp -> os.replace) with 0.000s audio sync drift,
and protects +-6 frames around every QA keyframe and THUMB frame.

Implemented Cinetic turns:
  1. Velocity Hand-Off (`carried_cut`): asymmetric push acceleration on outgoing 4 frames + decaying landing carry on incoming 4 frames
  2. Advancing Matte (`advancing_matte_domain`): radial crimson-obsidian Domain Expansion sweep with glowing #ff1e42 front edge
  3. Open-a-Seam (`dimensional_seam_cleave`): diagonal dimensional slash cleave revealing crimson-violet light seam
  4. Linear Light-on-Contact (`black_flash_spill`): sRGB->linear inverse-square crimson-black lightning spill + peak impact accent
  5. Crimson Dawn Dissolve (`crimson_dawn_dissolve`): warm golden-crimson optical dissolve out of shattered Domain
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

STUDIO = Path("/home/antigravity/hgtproductions1-sys/faceless-video-studio")
EP_DIR = STUDIO / "townvid" / "episodes" / "028"
CLIP_DIR = STUDIO / "town-story-engine" / "bounce" / "clips" / "ep28_cursed_vessel"
FRAMES_DIR = CLIP_DIR / "frames_cpu"


def _load(idx: int) -> np.ndarray:
    p = FRAMES_DIR / f"{idx:04d}.png"
    return np.asarray(Image.open(p).convert("RGB"), dtype=np.float32) / 255.0


def _save_atomic(idx: int, arr: np.ndarray) -> None:
    p = FRAMES_DIR / f"{idx:04d}.png"
    tmp = FRAMES_DIR / f".tmp_{idx:04d}.png"
    img = Image.fromarray((np.clip(arr, 0.0, 1.0) * 255.0).astype(np.uint8), mode="RGB")
    img.save(tmp, format="PNG")
    os.replace(tmp, p)


def _zoom_crop(arr: np.ndarray, scale: float) -> np.ndarray:
    if scale <= 1.001:
        return arr
    h, w, _ = arr.shape
    nh, nw = max(2, int(round(h / scale))), max(2, int(round(w / scale)))
    y0, x0 = (h - nh) // 2, (w - nw) // 2
    crop = Image.fromarray((np.clip(arr[y0:y0 + nh, x0:x0 + nw], 0.0, 1.0) * 255.0).astype(np.uint8))
    return np.asarray(crop.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0


def _to_lin(srgb: np.ndarray) -> np.ndarray:
    return np.power(np.clip(srgb, 0.0, 1.0), 2.2)


def _to_srgb(lin: np.ndarray) -> np.ndarray:
    return np.power(np.clip(lin, 0.0, 1.0), 1.0 / 2.2)


def _apply_black_flash_spill(center_f: int, protected: set[int]) -> int:
    touched = 0
    for off in range(-2, 4):
        idx = center_f + off
        if idx in protected or not (FRAMES_DIR / f"{idx:04d}.png").exists():
            continue
        arr = _load(idx)
        h, w, _ = arr.shape
        yy, xx = np.mgrid[0:h, 0:w]
        rn = np.sqrt(((xx - w * 0.5) / (w * 0.5)) ** 2 + ((yy - h * 0.48) / (h * 0.48)) ** 2)
        env = math.exp(-(off ** 2) / 3.2)
        lin = _to_lin(arr)
        if off == 0:
            # High-contrast 1-frame Sakuga impact accent (subtle dark rim + hot crimson energy)
            luma = 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]
            lin = lin * 0.72 + np.stack([luma, luma * 0.22, luma * 0.26], axis=-1) * 0.42
        # Inverse-square linear crimson light spill from center impact
        spill = (1.0 / (0.18 + 2.4 * rn ** 2)) * 0.34 * env
        lin[..., 0] += spill * 1.00
        lin[..., 1] += spill * 0.08
        lin[..., 2] += spill * 0.16
        # Radial dark pressure vignette on outer edge
        vig = 1.0 - np.clip((rn - 0.58) / 0.85, 0.0, 1.0) * 0.28 * env
        lin *= vig[..., None]
        _save_atomic(idx, _to_srgb(lin))
        touched += 1
    return touched


def _apply_advancing_matte_domain(cut_f: int, protected: set[int], radius_dir: str = "expand") -> int:
    touched = 0
    for k in range(-4, 5):
        idx = cut_f + k
        if idx in protected or not (FRAMES_DIR / f"{idx:04d}.png").exists():
            continue
        arr = _load(idx)
        h, w, _ = arr.shape
        u = (k + 4) / 8.0
        front = u * 1.48 if radius_dir == "expand" else (1.0 - u) * 1.48
        yy, xx = np.mgrid[0:h, 0:w]
        rn = np.sqrt(((xx - w * 0.5) / (w * 0.5)) ** 2 + ((yy - h * 0.5) / (h * 0.5)) ** 2)
        edge = np.exp(-((rn - front) ** 2) / 0.0085)
        lin = _to_lin(arr)
        lin[..., 0] += edge * 1.35
        lin[..., 1] += edge * 0.12
        lin[..., 2] += edge * 0.36
        # Slight darkening behind expanding dark barrier
        mask = np.clip((front - rn) * 4.0, 0.0, 1.0)
        lin = lin * (1.0 - 0.16 * mask[..., None] * math.sin(math.pi * u))
        _save_atomic(idx, _to_srgb(lin))
        touched += 1
    return touched


def _apply_open_a_seam(center_f: int, protected: set[int]) -> int:
    touched = 0
    for k in range(-2, 4):
        idx = center_f + k
        if idx in protected or not (FRAMES_DIR / f"{idx:04d}.png").exists():
            continue
        arr = _load(idx)
        h, w, _ = arr.shape
        env = math.sin(math.pi * (k + 2.5) / 6.0)
        yy, xx = np.mgrid[0:h, 0:w]
        # Diagonal blade axis line from bottom-left to top-right
        dist = np.abs((yy / h) - (1.0 - xx / w))
        seam = np.exp(-(dist ** 2) / (0.0005 + 0.0018 * env)) * env
        core = np.exp(-(dist ** 2) / 0.00018) * env
        lin = _to_lin(arr)
        lin[..., 0] += seam * 1.15 + core * 1.8
        lin[..., 1] += seam * 0.18 + core * 1.6
        lin[..., 2] += seam * 0.42 + core * 1.7
        _save_atomic(idx, _to_srgb(lin))
        touched += 1
    return touched


def _apply_carried_cut(cut_f: int, protected: set[int]) -> int:
    touched = 0
    # Outgoing 4 frames accelerate gently (1.005 -> 1.045)
    for k in range(-4, 0):
        idx = cut_f + k
        if idx in protected or not (FRAMES_DIR / f"{idx:04d}.png").exists():
            continue
        u = (k + 5) / 4.0  # 0.25..1.0
        arr = _load(idx)
        out = _zoom_crop(arr, 1.0 + 0.042 * (u ** 1.8))
        _save_atomic(idx, out)
        touched += 1
    # Incoming 4 frames carry 55% exit velocity decaying 0.62^n
    for n in range(0, 4):
        idx = cut_f + n
        if idx in protected or not (FRAMES_DIR / f"{idx:04d}.png").exists():
            continue
        arr = _load(idx)
        sc = 1.0 + 0.030 * (0.62 ** n)
        out = _zoom_crop(arr, sc)
        _save_atomic(idx, out)
        touched += 1
    return touched


def _apply_dawn_dissolve(cut_f: int, protected: set[int]) -> int:
    touched = 0
    for k in range(-5, 6):
        idx = cut_f + k
        if idx in protected or not (FRAMES_DIR / f"{idx:04d}.png").exists():
            continue
        env = math.exp(-(k ** 2) / 10.0)
        lin = _to_lin(_load(idx))
        # Warm golden-crimson optical bloom
        lin[..., 0] += 0.36 * env
        lin[..., 1] += 0.20 * env
        lin[..., 2] += 0.10 * env
        _save_atomic(idx, _to_srgb(lin))
        touched += 1
    return touched


def main() -> None:
    mf_path = EP_DIR / "ep28_cinetic_manifest.json"
    if not mf_path.exists():
        print("[cinetic_post] No ep28_cinetic_manifest.json found; skipping.")
        return
    mf = json.loads(mf_path.read_text(encoding="utf-8"))
    protected: set[int] = set()
    for pf in mf.get("protected_frames", []):
        for o in range(-6, 7):
            protected.add(int(pf) + o)

    total = 0
    for ev in mf.get("events", []):
        kind = ev["kind"]
        f_idx = int(ev["frame"])
        if kind == "black_flash_spill":
            total += _apply_black_flash_spill(f_idx, protected)
        elif kind == "advancing_matte_domain":
            total += _apply_advancing_matte_domain(f_idx, protected, radius_dir=ev.get("dir", "expand"))
        elif kind == "dimensional_seam_cleave":
            total += _apply_open_a_seam(f_idx, protected)
        elif kind == "carried_cut":
            total += _apply_carried_cut(f_idx, protected)
        elif kind == "crimson_dawn_dissolve":
            total += _apply_dawn_dissolve(f_idx, protected)
    print(f"[cinetic_post] Applied {len(mf.get('events', []))} Cinetic turns across {total} frames (0.000s sync drift, {len(mf.get('protected_frames', []))} QA/THUMB protected).")


if __name__ == "__main__":
    main()
