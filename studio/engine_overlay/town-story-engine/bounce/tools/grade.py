"""Vivid colour grade applied to rendered frames (post, no re-render needed).

    python bounce/tools/grade.py <src_dir> <dst_dir> [--preset vivid] [--jobs N]

Target look (user references 2026-11-18): saturated, contrasty, warm-lit Roblox renders - bright colour that
reads instantly on a phone, never flat or washed. Order of operations, in display (sRGB) space:
  1. local contrast ("clarity"): luminance detail against a wide blur, so shapes separate from the background
  2. S-curve contrast pivoting on mid grey, with a slightly deeper black point
  3. vibrance: muted colours get a big chroma boost, already-strong colours a small one (no clipping skin/red)
  4. warmth on everything that is not sky-blue (warm subjects against a cool sky = complementary contrast)
"""
import argparse
import glob
import os
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

PRESETS = {
    # v2 (user 2026-11-18: "slightly brighter, slightly less contrast and saturation, don't change it a lot")
    "vivid": dict(clarity=0.35, clarity_sigma=0.022, contrast=0.30, black=0.012, gamma=0.93, vibrance=0.55,
                  sat=1.05, warm=0.04, shadow_cool=0.0, green_damp=0.3, green_warm=0.10),
    "vivid_v1": dict(clarity=0.45, clarity_sigma=0.022, contrast=0.42, black=0.025, gamma=1.0, vibrance=0.75,
                     sat=1.12, warm=0.05, shadow_cool=0.0, green_damp=0.3, green_warm=0.10),
    "bright_blox": dict(clarity=0.32, clarity_sigma=0.022, contrast=0.28, black=0.008, gamma=0.88, vibrance=0.68,
                        sat=1.12, warm=0.05, shadow_cool=0.0, green_damp=0.22, green_warm=0.08),
    "noir_cinema": dict(clarity=0.42, clarity_sigma=0.020, contrast=0.34, black=0.014, gamma=0.95, vibrance=0.42,
                        sat=1.02, warm=0.05, shadow_cool=0.06, green_damp=0.25, green_warm=0.05),
    "poetic_sunset": dict(clarity=0.22, clarity_sigma=0.024, contrast=0.22, black=0.008, gamma=0.94, vibrance=0.52,
                          sat=1.06, warm=0.08, shadow_cool=0.04, green_damp=0.20, green_warm=0.10),
}


_LUT_Cache = {}


def _pow_lut(gamma):
    lut = _LUT_Cache.get(gamma)
    if lut is None:
        lut = (np.linspace(0.0, 1.0, 2048, dtype=np.float32) ** gamma)
        _LUT_Cache[gamma] = lut
    return lut


_F = np.float32


def grade(rgb, p):
    """rgb float32 HxWx3 in 0..1 (sRGB) -> graded uint8 BGR ready for cv2.imwrite."""
    x = rgb  # float32
    h, w_px = x.shape[:2]
    L = x[..., 0] * _F(0.2126) + x[..., 1] * _F(0.7152) + x[..., 2] * _F(0.0722)
    # 1. clarity at 1/4 scale (strictly float32)
    sig = float(p["clarity_sigma"]) * w_px
    L_small = cv2.resize(L, (max(8, w_px // 4), max(8, h // 4)), interpolation=cv2.INTER_AREA)
    blur_s = cv2.GaussianBlur(L_small, (0, 0), max(0.8, sig * 0.25))
    blur = cv2.resize(blur_s, (w_px, h), interpolation=cv2.INTER_LINEAR)
    mid_w = _F(1.0) - np.abs(_F(2.0) * L - _F(1.0))
    Ln = np.clip(L + _F(p["clarity"]) * (L - blur) * mid_w, _F(0.0), _F(1.0))
    x = x * ((Ln + _F(1e-4)) / (L + _F(1e-4)))[..., None]

    # 2. contrast S-curve + black point + fast 8-bit/float32 gamma
    s = x * x * (_F(3.0) - _F(2.0) * x)
    x = x + _F(p["contrast"]) * (s - x)
    blk = _F(p["black"])
    x = np.clip((x - blk) * _F(1.0 / (1.0 - float(blk))), _F(0.0), _F(1.0))
    gam = float(p.get("gamma", 1.0))
    if gam != 1.0:
        # Fast uint16 -> float32 cv2/table lookup without 3D int32 fancy-index overhead
        lut8 = ((np.arange(256, dtype=np.float32) * _F(1.0 / 255.0)) ** _F(gam))
        x = cv2.LUT((x * _F(255.0) + _F(0.5)).astype(np.uint8), lut8)

    # 3. vibrance + saturation (strictly float32)
    L3 = (x[..., 0] * _F(0.2126) + x[..., 1] * _F(0.7152) + x[..., 2] * _F(0.0722))[..., None]
    mx, mn = x.max(2, keepdims=True), x.min(2, keepdims=True)
    sat = (mx - mn) / (mx + _F(1e-4))
    green = np.clip((x[..., 1:2] - np.maximum(x[..., 0:1], x[..., 2:3])) * _F(4.0), _F(0.0), _F(1.0))
    k = _F(p["sat"]) * (_F(1.0) + _F(4.0 * p["vibrance"]) * sat * (_F(1.0) - sat)) - _F(p["green_damp"]) * green
    x = L3 + (x - L3) * k
    x[..., 0:1] += _F(p["green_warm"]) * green * x[..., 1:2]

    # 4. warm the non-sky, cool deep shadows (strictly float32)
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    sky = np.clip((b - np.maximum(r, g)) * _F(5.0), _F(0.0), _F(1.0))
    w = _F(p["warm"]) * (_F(1.0) - sky) * np.clip(L3[..., 0] * _F(2.0), _F(0.0), _F(1.0))
    x[..., 0] = r * (_F(1.0) + w)
    x[..., 2] = b * (_F(1.0) - w)
    if p["shadow_cool"]:
        x[..., 2] += _F(p["shadow_cool"]) * np.clip(_F(1.0) - L3[..., 0] * _F(3.0), _F(0.0), _F(1.0))
    return np.clip(x, _F(0.0), _F(1.0))


def _one(job):
    src, dst, preset = job
    if os.path.exists(dst) and os.path.getsize(dst) > 1024 and os.path.getmtime(dst) >= os.path.getmtime(src):
        return
    bgr = cv2.imread(src, cv2.IMREAD_COLOR)
    if bgr.shape[1] > bgr.shape[0] and bgr.shape[:2] != (540, 960):
        bgr = cv2.resize(bgr, (960, 540), interpolation=cv2.INTER_AREA)
    im = bgr[..., ::-1].astype(np.float32) * _F(1.0 / 255.0)
    out = grade(im, PRESETS[preset])
    tmp_dst = dst[:-4] + ".tmp.png"
    cv2.imwrite(tmp_dst, (out[..., ::-1] * _F(255.0) + _F(0.5)).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    os.replace(tmp_dst, dst)


def grade_files(pairs, preset="vivid", jobs=None):
    from concurrent.futures import ProcessPoolExecutor
    todo = [(s, d, preset) for s, d in pairs if not (os.path.exists(d) and os.path.getsize(d) > 1024 and os.path.getmtime(d) >= os.path.getmtime(s))]
    if not todo:
        return
    with ProcessPoolExecutor(max_workers=jobs or max(2, os.cpu_count() or 2)) as ex:
        list(ex.map(_one, todo, chunksize=32))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--preset", default="vivid")
    ap.add_argument("--jobs", type=int, default=None)
    a = ap.parse_args()
    os.makedirs(a.dst, exist_ok=True)
    fs = sorted(glob.glob(os.path.join(a.src, "*.png")))
    grade_files([(f, os.path.join(a.dst, os.path.basename(f))) for f in fs], a.preset, a.jobs)
    print("graded", len(fs))
