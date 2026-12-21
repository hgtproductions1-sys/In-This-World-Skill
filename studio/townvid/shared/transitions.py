#!/usr/bin/env python3
"""Zero-drift in-place OpenCV cinema transitions, Sakuga impact frames, and bullet-time optics (Ep26 v4).

Guarantees:
  - Total frame count in `joined_dir` NEVER changes (atomic `.tmp.png` -> `os.replace` over existing files).
  - Handles 4-digit and 5-digit frame names (`0001.png` .. `12491.png`) by sorting numerically on stem.
  - Protects +/-4 frames around every ep_config `QA` and `THUMB` timestamp from Sakuga inversion frames.
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import re
import sys
from pathlib import Path

import cv2
import numpy as np

STUDIO = Path(__file__).resolve().parents[2]
ENGINE = STUDIO / "town-story-engine"
SFX_DIR = ENGINE / "assets" / "sfx"

# Cut boundary specs keyed by `(outgoing_beat, incoming_beat)` (0-based beat indices)
SLASH_WIPES: dict[tuple[int, int], str] = {
    (24, 25): "crimson",
    (32, 33): "azure_gold",
    (35, 36): "gold",
    (41, 42): "gold",
    (45, 46): "gold",
    (48, 49): "crimson",
    (53, 54): "gold",
    (54, 55): "gold",
}

WHIP_PANS: list[tuple[int, int]] = [
    (0, 1),
    (8, 9),
    (17, 18),
    (22, 23),
    (28, 29),
    (29, 30),
    (42, 43),
    (46, 47),
]

CRASH_ZOOMS: list[tuple[int, int]] = [
    (6, 7),
    (16, 17),
    (37, 38),
    (40, 41),
]

DAWN_DISSOLVES: list[tuple[int, int]] = [
    (3, 4),
    (11, 12),
    (15, 16),
    (55, 56),
    (56, 57),
    (62, 63),
]

SAKUGA_IMPACT_BEATS: list[int] = [9, 33, 38, 42, 46, 55]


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
        if tmp.exists():
            tmp.unlink(missing_ok=True)
        raise RuntimeError(f"Failed atomic PNG write for {path}")
    os.replace(str(tmp), str(path))


def _load_protected_frames(clip_dir: Path, fps: int, ep: str | None = None) -> set[int]:
    """Return 0-based frame indices within +/-4 frames of QA / THUMB stills."""
    protected: set[int] = set()
    ep_cfg_path = STUDIO / "townvid" / "episodes" / (ep or "026") / "ep_config.py"
    timings_path = Path(clip_dir) / "timings.json"
    if not ep_cfg_path.exists() or not timings_path.exists():
        return protected
    spec = importlib.util.spec_from_file_location("ep026_cfg_tr", str(ep_cfg_path))
    cfg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cfg)
    timings = json.loads(timings_path.read_text(encoding="utf-8"))
    raw_words = timings.get("words", [])
    raw_times = timings.get("times", [])
    if raw_words and isinstance(raw_words[0], dict):
        words = [w["word"] for w in raw_words]
        times = [[w["start"], w["end"]] for w in raw_words]
    else:
        words = list(raw_words)
        times = list(raw_times)
    dur = float(timings.get("duration", 520.0))

    specs: list[tuple[list[str], float]] = []
    for item in getattr(cfg, "QA", []):
        specs.append((list(item[0]), float(item[1])))
    thumb = getattr(cfg, "THUMB", None)
    if isinstance(thumb, (list, tuple)) and len(thumb) >= 2:
        specs.append((list(thumb[0]), float(thumb[1])))

    for ph, off in specs:
        t_hit = _find_phrase_time(words, times, ph)
        if t_hit is None:
            continue
        ts = max(0.2, min(dur - 0.5, t_hit + off))
        fc = int(round(ts * fps))
        for df in range(-4, 5):
            if fc + df >= 0:
                protected.add(fc + df)
    return protected


def _slash_colors(theme: str) -> tuple[np.ndarray, np.ndarray]:
    """Return (outer_bgr, core_bgr) float32 arrays."""
    if theme == "crimson":
        return np.array([68.0, 58.0, 245.0], dtype=np.float32), np.array([232.0, 232.0, 255.0], dtype=np.float32)
    if theme == "azure_gold":
        return np.array([245.0, 210.0, 62.0], dtype=np.float32), np.array([210.0, 248.0, 255.0], dtype=np.float32)
    return np.array([48.0, 214.0, 255.0], dtype=np.float32), np.array([225.0, 249.0, 255.0], dtype=np.float32)


def _apply_slash_wipe(
    frames: list[Path], cut_idx: int, theme: str, half: int = 3
) -> set[int]:
    touched: set[int] = set()
    i0 = max(0, cut_idx - half)
    i1 = min(len(frames), cut_idx + half)
    if i1 - i0 < 4:
        return touched
    raw = [cv2.imread(str(frames[i]), cv2.IMREAD_COLOR) for i in range(i0, i1)]
    if any(im is None for im in raw):
        return touched
    h, w = raw[0].shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn = xx / float(w)
    yn = yy / float(h)
    # Diagonal katana cut line sweeping top-left -> bottom-right
    diag = xn * 0.72 + yn * 0.28
    outer_col, core_col = _slash_colors(theme)

    tail_end = raw[min(half - 1, len(raw) - 1)]
    head_start = raw[min(half, len(raw) - 1)]
    total = len(raw)
    for m, f_img in enumerate(raw):
        gi = i0 + m
        u = (m + 0.5) / float(total)
        # Keep outgoing real motion before cut & incoming real motion after cut while advancing wipe seam
        if gi < cut_idx:
            src_a = f_img.astype(np.float32)
            src_b = head_start.astype(np.float32)
            wipe_pos = 0.08 + u * 1.15
        else:
            src_a = tail_end.astype(np.float32)
            src_b = f_img.astype(np.float32)
            wipe_pos = 0.08 + u * 1.15

        signed = wipe_pos - diag
        alpha_new = np.clip((signed + 0.045) / 0.09, 0.0, 1.0)[..., None]
        blended = src_a * (1.0 - alpha_new) + src_b * alpha_new

        dist = np.abs(signed)
        beam_intensity = math.sin(math.pi * u) ** 0.75
        outer_glow = np.exp(-((dist / 0.048) ** 2)) * 0.85 * beam_intensity
        core_glow = np.exp(-((dist / 0.014) ** 2)) * 1.05 * beam_intensity

        out = blended + outer_glow[..., None] * outer_col + core_glow[..., None] * core_col
        _atomic_write_png(frames[gi], np.clip(out, 0, 255).astype(np.uint8))
        touched.add(gi)
    return touched


def _apply_whip_pan(frames: list[Path], cut_idx: int, half: int = 3) -> set[int]:
    touched: set[int] = set()
    i0 = max(0, cut_idx - half)
    i1 = min(len(frames), cut_idx + half)
    if i1 - i0 < 4:
        return touched
    raw = [cv2.imread(str(frames[i]), cv2.IMREAD_COLOR) for i in range(i0, i1)]
    if any(im is None for im in raw):
        return touched
    h, w = raw[0].shape[:2]
    tail_end = raw[min(half - 1, len(raw) - 1)]
    head_start = raw[min(half, len(raw) - 1)]
    total = len(raw)

    for m, f_img in enumerate(raw):
        gi = i0 + m
        u = (m + 0.5) / float(total)
        bell = math.sin(math.pi * u) ** 1.15
        s = u * u * (3.0 - 2.0 * u)

        if gi < cut_idx:
            a_im, b_im = f_img, head_start
        else:
            a_im, b_im = tail_end, f_img

        shift_a = int(round(-w * 0.14 * s))
        shift_b = int(round(w * 0.14 * (1.0 - s)))
        ma = np.float32([[1.0, 0.0, shift_a], [0.0, 1.0, 0.0]])
        mb = np.float32([[1.0, 0.0, shift_b], [0.0, 1.0, 0.0]])
        wa = cv2.warpAffine(a_im, ma, (w, h), borderMode=cv2.BORDER_REFLECT101)
        wb = cv2.warpAffine(b_im, mb, (w, h), borderMode=cv2.BORDER_REFLECT101)
        mix = cv2.addWeighted(wa, 1.0 - s, wb, s, 0.0)

        klen = max(5, int(round(37 * bell)) | 1)
        kernel = np.zeros((1, klen), dtype=np.float32)
        kernel[0, :] = 1.0 / float(klen)
        blurred = cv2.filter2D(mix, -1, kernel, borderType=cv2.BORDER_REFLECT101)

        ca = int(round(14 * bell))
        if ca >= 2:
            out = blurred.copy()
            out[:, ca:, 2] = blurred[:, :-ca, 2]
            out[:, :-ca, 0] = blurred[:, ca:, 0]
        else:
            out = blurred

        _atomic_write_png(frames[gi], out)
        touched.add(gi)
    return touched


def _zoom_crop(img: np.ndarray, scale: float) -> np.ndarray:
    if abs(scale - 1.0) < 1e-4:
        return img
    h, w = img.shape[:2]
    m = cv2.getRotationMatrix2D((w * 0.5, h * 0.5), 0.0, float(scale))
    return cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)


def _apply_crash_zoom(frames: list[Path], cut_idx: int, half: int = 3) -> set[int]:
    touched: set[int] = set()
    i0 = max(0, cut_idx - half)
    i1 = min(len(frames), cut_idx + half)
    if i1 - i0 < 4:
        return touched
    raw = [cv2.imread(str(frames[i]), cv2.IMREAD_COLOR) for i in range(i0, i1)]
    if any(im is None for im in raw):
        return touched
    total = len(raw)

    for m, f_img in enumerate(raw):
        gi = i0 + m
        u = (m + 0.5) / float(total)
        if gi < cut_idx:
            ramp = (m + 1) / float(max(1, half))
            base_scale = 1.0 + 0.14 * ramp
            blur_amt = 0.06 * ramp
        else:
            ramp = 1.0 - (m - half) / float(max(1, total - half))
            base_scale = 1.0 + 0.12 * ramp
            blur_amt = 0.05 * ramp

        acc = _zoom_crop(f_img, base_scale).astype(np.float32) * 0.40
        for step_k, wt in ((1.0 + blur_amt, 0.25), (1.0 + blur_amt * 2.0, 0.20), (1.0 + blur_amt * 3.0, 0.15)):
            acc += _zoom_crop(f_img, base_scale * step_k).astype(np.float32) * wt
        bell = math.sin(math.pi * u) ** 1.4
        if gi in (cut_idx - 1, cut_idx):
            # Subtle 12% kinetic edge vignette at crash impact apex
            h, w = f_img.shape[:2]
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            rn = np.hypot((xx - w * 0.5) / (w * 0.5), (yy - h * 0.5) / (h * 0.5))
            vig = np.clip(1.0 - 0.16 * bell * np.clip(rn - 0.55, 0.0, 1.0), 0.78, 1.0)
            acc *= vig[..., None]
        _atomic_write_png(frames[gi], np.clip(acc, 0, 255).astype(np.uint8))
        touched.add(gi)
    return touched


def _apply_dawn_dissolve(frames: list[Path], cut_idx: int, half: int = 5) -> set[int]:
    touched: set[int] = set()
    i0 = max(0, cut_idx - half)
    i1 = min(len(frames), cut_idx + half)
    if i1 - i0 < 4:
        return touched
    raw = [cv2.imread(str(frames[i]), cv2.IMREAD_COLOR) for i in range(i0, i1)]
    if any(im is None for im in raw):
        return touched
    tail_end = raw[min(half - 1, len(raw) - 1)]
    head_start = raw[min(half, len(raw) - 1)]
    total = len(raw)
    warm_glow = np.array([-4.0, 16.0, 28.0], dtype=np.float32)

    for m, f_img in enumerate(raw):
        gi = i0 + m
        u = (m + 0.5) / float(total)
        s = u * u * (3.0 - 2.0 * u)
        if gi < cut_idx:
            a_im, b_im = f_img.astype(np.float32), head_start.astype(np.float32)
        else:
            a_im, b_im = tail_end.astype(np.float32), f_img.astype(np.float32)

        blended = a_im * (1.0 - s) + b_im * s
        bell = math.sin(math.pi * u) ** 1.15
        soft = cv2.GaussianBlur(blended, (0, 0), sigmaX=7.0, sigmaY=7.0)
        out = blended * (1.0 - 0.14 * bell) + soft * (0.14 * bell) + warm_glow * (0.45 * bell)
        _atomic_write_png(frames[gi], np.clip(out, 0, 255).astype(np.uint8))
        touched.add(gi)
    return touched


def _apply_sakuga_impact(frames: list[Path], imp_fr: int, protected: set[int]) -> set[int]:
    """2-frame high-contrast golden-ink anime impact burst + shockwave chroma bloom."""
    touched: set[int] = set()
    if imp_fr < 1 or imp_fr + 1 >= len(frames):
        return touched
    if any((imp_fr + df) in protected for df in (-1, 0, 1, 2)):
        return touched

    im0 = cv2.imread(str(frames[imp_fr]), cv2.IMREAD_COLOR)
    im1 = cv2.imread(str(frames[imp_fr + 1]), cv2.IMREAD_COLOR)
    if im0 is None or im1 is None:
        return touched

    h, w = im0.shape[:2]
    cx, cy = int(w * 0.5), int(h * 0.48)

    # Frame +0: High-contrast quantized anime impact silhouettes + radial speed lines (62% alpha)
    gray = cv2.cvtColor(im0, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.4, tileGridSize=(8, 8)).apply(gray)
    # Invert bright highlights and darken shadows for iconic anime black/gold impact contrast
    hi_mask = (clahe >= 145).astype(np.float32)
    mid_mask = ((clahe >= 92) & (clahe < 145)).astype(np.float32)

    ink_plate = np.zeros((h, w, 3), dtype=np.float32)
    ink_plate[:, :] = np.array([16.0, 14.0, 20.0], dtype=np.float32)  # Deep obsidian ink
    gold_tint = np.array([90.0, 224.0, 255.0], dtype=np.float32)
    white_tint = np.array([235.0, 248.0, 255.0], dtype=np.float32)
    ink_plate = ink_plate * (1.0 - hi_mask[..., None]) + white_tint * hi_mask[..., None]
    ink_plate = ink_plate * (1.0 - 0.65 * mid_mask[..., None]) + gold_tint * (0.65 * mid_mask[..., None])

    # Crisp radial sakuga speed lines from duel focal center
    for k in range(32):
        ang = (2.0 * math.pi * k) / 32.0 + (0.04 if k % 2 else -0.03)
        r0 = int(min(w, h) * (0.14 if k % 3 == 0 else 0.22))
        r1 = int(max(w, h) * 0.90)
        x0, y0 = int(cx + math.cos(ang) * r0), int(cy + math.sin(ang) * r0)
        x1, y1 = int(cx + math.cos(ang) * r1), int(cy + math.sin(ang) * r1)
        col = (180, 242, 255) if k % 2 == 0 else (30, 24, 34)
        cv2.line(ink_plate, (x0, y0), (x1, y1), col, thickness=2 if k % 3 == 0 else 1, lineType=cv2.LINE_AA)

    out0 = np.clip(im0.astype(np.float32) * 0.36 + ink_plate * 0.64, 0, 255).astype(np.uint8)
    _atomic_write_png(frames[imp_fr], out0)
    touched.add(imp_fr)

    # Frame +1: Warm golden chromatic shockwave reverb
    scaled = _zoom_crop(im1, 1.022).astype(np.float32)
    out1 = scaled.copy()
    out1[:, 3:, 2] = scaled[:, :-3, 2]
    out1[:, :-3, 0] = scaled[:, 3:, 0]
    bloom = cv2.GaussianBlur(scaled, (0, 0), sigmaX=5.0, sigmaY=5.0)
    out1 = out1 * 0.86 + bloom * 0.14 + np.array([-4.0, 12.0, 22.0], dtype=np.float32)
    _atomic_write_png(frames[imp_fr + 1], np.clip(out1, 0, 255).astype(np.uint8))
    touched.add(imp_fr + 1)
    return touched


def _apply_bullet_time_optic(frames: list[Path], f_idx: int) -> None:
    """Delicate radial lens edge vignette + 2px chromatic border during slow-motion bullet-time."""
    p = frames[f_idx]
    im = cv2.imread(str(p), cv2.IMREAD_COLOR)
    if im is None:
        return
    h, w = im.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rn = np.hypot((xx - w * 0.5) / (w * 0.5), (yy - h * 0.5) / (h * 0.5))
    edge_w = np.clip((rn - 0.66) / 0.42, 0.0, 1.0)

    shifted = im.astype(np.float32)
    chroma = shifted.copy()
    chroma[:, 2:, 2] = shifted[:, :-2, 2]
    chroma[:, :-2, 0] = shifted[:, 2:, 0]

    ew3 = edge_w[..., None]
    out = shifted * (1.0 - 0.72 * ew3) + chroma * (0.72 * ew3)
    # Soft 12% outer dark-indigo vignette + faint golden highlight lift in center-mid
    vig = 1.0 - 0.14 * (edge_w ** 1.35)
    out *= vig[..., None]
    out += ew3 * np.array([10.0, 4.0, -4.0], dtype=np.float32)
    _atomic_write_png(p, np.clip(out, 0, 255).astype(np.uint8))


def apply_ep26_transitions(clip_dir: Path | str, joined_dir: Path | str, fps: int = 24) -> list[list]:
    """Apply zero-drift cinema transitions, 2-frame Sakuga impacts & bullet-time optics in-place."""
    if hasattr(cv2, "setNumThreads"):
        cv2.setNumThreads(1)

    clip_p = Path(clip_dir)
    join_p = Path(joined_dir)
    frames = sorted(join_p.glob("*.png"), key=lambda p: int(p.stem))
    n_total = len(frames)
    if n_total == 0:
        return []

    tools_dir = str(ENGINE / "bounce" / "tools")
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    import plan_story  # noqa: E402

    os.environ["BOUNCE_FPS"] = str(int(fps))
    _, segments, frames_of, _ = plan_story.load(str(clip_p))

    seg_ranges: list[tuple[int, int]] = []
    for _name, t0, t1, _set_name, _fn in segments:
        f0, f1 = frames_of(t0, t1)
        seg_ranges.append((int(f0), int(f1)))

    protected = _load_protected_frames(clip_p, int(fps))
    touched: set[int] = set()
    extra_sfx: list[list] = []

    def _can_emit(wav_name: str) -> bool:
        return (SFX_DIR / f"{wav_name}.wav").exists()

    def _safe_half(cut_idx: int, desired: int) -> int:
        # Never overwrite protected QA / THUMB frames with a heavy transition flash
        h_s = desired
        while h_s >= 2 and any((cut_idx + d) in protected for d in range(-h_s, h_s)):
            h_s -= 1
        return h_s

    counts = {"slash_wipe": 0, "whip_pan": 0, "crash_zoom": 0, "dawn_dissolve": 0, "sakuga_impact": 0, "bullet_optic": 0}

    # 1. Cut-boundary transitions
    for (b_out, b_in), theme in sorted(SLASH_WIPES.items()):
        if b_in < len(seg_ranges):
            cut_idx = seg_ranges[b_in][0]
            half = _safe_half(cut_idx, 3)
            touched |= _apply_slash_wipe(frames, cut_idx, theme, half=half)
            counts["slash_wipe"] += 1
            if _can_emit("huss_blade_shear"):
                extra_sfx.append([round(max(0.0, cut_idx / float(fps) - 0.05), 3), "huss_blade_shear", 0.48, None])

    for b_out, b_in in WHIP_PANS:
        if b_in < len(seg_ranges):
            cut_idx = seg_ranges[b_in][0]
            half = _safe_half(cut_idx, 3)
            touched |= _apply_whip_pan(frames, cut_idx, half=half)
            counts["whip_pan"] += 1
            sfx_w = "whoosh_1" if _can_emit("whoosh_1") else ("huss_strike" if _can_emit("huss_strike") else "")
            if sfx_w:
                extra_sfx.append([round(max(0.0, cut_idx / float(fps) - 0.05), 3), sfx_w, 0.50, None])

    for b_out, b_in in CRASH_ZOOMS:
        if b_in < len(seg_ranges):
            cut_idx = seg_ranges[b_in][0]
            half = _safe_half(cut_idx, 3)
            touched |= _apply_crash_zoom(frames, cut_idx, half=half)
            counts["crash_zoom"] += 1
            if _can_emit("whoosh_0"):
                extra_sfx.append([round(max(0.0, cut_idx / float(fps) - 0.04), 3), "whoosh_0", 0.44, None])

    for b_out, b_in in DAWN_DISSOLVES:
        if b_in < len(seg_ranges):
            cut_idx = seg_ranges[b_in][0]
            half = _safe_half(cut_idx, 5)
            touched |= _apply_dawn_dissolve(frames, cut_idx, half=half)
            counts["dawn_dissolve"] += 1
            if (b_out, b_in) in ((15, 16), (55, 56), (62, 63)) and _can_emit("rune_chime"):
                extra_sfx.append([round(max(0.0, cut_idx / float(fps) - 0.02), 3), "rune_chime", 0.30, None])

    # 2. 2-frame Sakuga impact frames on peak clash moments + Bullet-Time optical border
    for seg_i, (f0, f1) in enumerate(seg_ranges):
        bake_p = clip_p / "segs_cpu" / str(seg_i) / "bake.json"
        if not bake_p.exists():
            continue
        bake = json.loads(bake_p.read_text(encoding="utf-8"))

        if seg_i in SAKUGA_IMPACT_BEATS:
            efs = [
                ef for ef in bake.get("effects", [])
                if ef.get("kind") in ("bvfx_clash_burst", "impact")
            ]
            if efs:
                t_pk = float(efs[0].get("t", efs[0].get("at", 0.4)))
                imp_fr = f0 + int(round(t_pk * fps))
                if imp_fr < f0 + 4:
                    imp_fr = min(f1 - 4, f0 + 4)
                # Shift forward safely if landing near a protected QA or THUMB timestamp
                while any((imp_fr + d) in protected for d in (-1, 0, 1, 2)) and imp_fr + 5 < f1 - 2:
                    imp_fr += 5
                if f0 + 2 <= imp_fr < f1 - 2 and not (imp_fr in touched or (imp_fr + 1) in touched):
                    got = _apply_sakuga_impact(frames, imp_fr, protected)
                    if got:
                        touched |= got
                        counts["sakuga_impact"] += 1

        for sm in bake.get("slowmo", []):
            if isinstance(sm, (list, tuple)) and len(sm) >= 2:
                st0, st1 = float(sm[0]), float(sm[1])
            elif isinstance(sm, dict):
                st0 = float(sm.get("t0", sm.get("at", 0.0)))
                st1 = float(sm.get("t1", sm.get("to", st0 + 0.8)))
            else:
                continue
            sf0 = max(f0, f0 + int(round(st0 * fps)))
            sf1 = min(f1, f0 + int(round(st1 * fps)))
            for fi in range(sf0, sf1):
                if fi in touched or fi >= n_total:
                    continue
                _apply_bullet_time_optic(frames, fi)
                touched.add(fi)
                counts["bullet_optic"] += 1

    frames_after = len(list(join_p.glob("*.png")))
    assert frames_after == n_total, f"Transition frame drift: before={n_total}, after={frames_after}"
    print(
        f"[transitions] Ep26 v4 zero-drift OK ({frames_after} frames): "
        f"slash_wipe={counts['slash_wipe']}, whip_pan={counts['whip_pan']}, "
        f"crash_zoom={counts['crash_zoom']}, dawn_dissolve={counts['dawn_dissolve']}, "
        f"sakuga_impact={counts['sakuga_impact']} (2fr), bullet_optic={counts['bullet_optic']} fr, "
        f"sfx={len(extra_sfx)}",
        flush=True,
    )
    return extra_sfx


def apply_awakening_color_drain(
    frames_dir: str | Path,
    f_start: int,
    f_end: int,
    ramp_frames: int = 8,
    keep_sat_boost: float = 1.25,
    bg_sat: float = 0.14,
) -> int:
    """Desaturate non-emissive background surfaces while preserving vivid hero aura glow (awakening beat)."""
    import cv2
    import numpy as np

    root = Path(frames_dir)
    if f_end < f_start:
        return 0
    touched = 0
    for fi in range(max(1, int(f_start)), int(f_end) + 1):
        p = root / f"{fi:04d}.png"
        if not p.exists():
            continue
        bgr = cv2.imread(str(p), cv2.IMREAD_COLOR)
        if bgr is None:
            continue
        # Ramp in/out smoothly at boundaries
        r_in = min(1.0, (fi - f_start + 1) / float(max(1, ramp_frames)))
        r_out = min(1.0, (f_end - fi + 1) / float(max(1, ramp_frames)))
        mix = min(r_in, r_out)
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
        sat = hsv[..., 1] / 255.0
        val = hsv[..., 2] / 255.0
        # Preserve glowing high-chroma or luminous aura regions while draining muted world geometry
        aura_mask = np.clip((sat - 0.42) * 3.0 + np.clip(val - 0.72, 0.0, 1.0) * 1.6, 0.0, 1.0)
        target_sat = sat * (bg_sat + (keep_sat_boost - bg_sat) * aura_mask)
        hsv[..., 1] = np.clip((sat * (1.0 - mix) + target_sat * mix) * 255.0, 0.0, 255.0)
        out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
        tmp = p.with_suffix(".tmp.png")
        cv2.imwrite(str(tmp), out, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        os.replace(tmp, p)
        touched += 1
    return touched


def apply_cinema_letterbox(frames_dir: str | Path, box_aspect: float = 1.0) -> int:
    """Apply clean matte black top/bottom cinema letterbox bars (e.g. 1.0 square inside 9:16 portrait)."""
    import cv2

    root = Path(frames_dir)
    pngs = sorted(root.glob("*.png"), key=lambda q: int(q.stem) if q.stem.isdigit() else 0)
    if not pngs or box_aspect <= 0:
        return 0
    touched = 0
    for p in pngs:
        bgr = cv2.imread(str(p), cv2.IMREAD_COLOR)
        if bgr is None:
            continue
        h, w = bgr.shape[:2]
        active_h = int(round(w / float(box_aspect)))
        if active_h >= h - 4:
            continue
        bar = max(2, (h - active_h) // 2)
        bgr[:bar, :] = 0
        bgr[h - bar :, :] = 0
        tmp = p.with_suffix(".tmp.png")
        cv2.imwrite(str(tmp), bgr, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        os.replace(tmp, p)
        touched += 1
    return touched


def _apply_flash_cut(
    frames: list[Path], cut_idx: int, tint_bgr: tuple[int, int, int] = (235, 252, 255), half: int = 2
) -> set[int]:
    """Golden/white portal flash transition calibrated from goopie.yt rea-video findings (2.8% of cuts)."""
    touched: set[int] = set()
    tint = np.array(tint_bgr, dtype=np.float32)
    i0 = max(0, cut_idx - half)
    i1 = min(len(frames), cut_idx + half)
    for idx in range(i0, i1):
        im = cv2.imread(str(frames[idx]), cv2.IMREAD_COLOR)
        if im is None:
            continue
        dist = abs((idx + 0.5) - cut_idx) / max(1.0, float(half))
        alpha = max(0.0, min(0.92, (1.0 - dist) ** 1.2 * 0.92))
        out = np.clip(im.astype(np.float32) * (1.0 - alpha) + tint * alpha, 0.0, 255.0).astype(np.uint8)
        _atomic_write_png(frames[idx], out)
        touched.add(idx)
    return touched


def _apply_blur_cut(frames: list[Path], cut_idx: int, half: int = 3) -> set[int]:
    """Fast Gaussian defocus transition calibrated from goopie.yt & itskikoblox rea-video findings."""
    touched: set[int] = set()
    i0 = max(0, cut_idx - half)
    i1 = min(len(frames), cut_idx + half)
    for idx in range(i0, i1):
        im = cv2.imread(str(frames[idx]), cv2.IMREAD_COLOR)
        if im is None:
            continue
        dist = abs((idx + 0.5) - cut_idx) / max(1.0, float(half))
        k = int(round((1.0 - dist) * 28.0)) | 1
        if k >= 3:
            out = cv2.GaussianBlur(im, (k, k), 0)
            _atomic_write_png(frames[idx], out)
            touched.add(idx)
    return touched


def _apply_red_peril_tint(frames: list[Path], f0: int, f1: int, strength: float = 0.42) -> set[int]:
    """Brief red shock-reaction wash calibrated from tiktokstory421 shot #30 ('appeared')."""
    touched: set[int] = set()
    red = np.array([28.0, 32.0, 235.0], dtype=np.float32)
    for idx in range(max(0, f0), min(len(frames), f1)):
        im = cv2.imread(str(frames[idx]), cv2.IMREAD_COLOR)
        if im is None:
            continue
        out = np.clip(im.astype(np.float32) * (1.0 - strength) + red * strength, 0.0, 255.0).astype(np.uint8)
        _atomic_write_png(frames[idx], out)
        touched.add(idx)
    return touched


def apply_archetype_transitions(
    joined_dir: str | Path,
    clip_dir: str | Path,
    fps: int = 30,
    archetype: str = "bright_blox_simulator",
    ep: str | None = None,
    cut_boundaries: list[tuple[int, str]] | None = None,
) -> list[list]:
    """Zero-drift archetype-driven transitions (flash, blur, zoom, whip, dissolve, red_peril).

    `cut_boundaries`: optional explicit list of `(frame_idx, kind)` pairs; otherwise uses
    `plan_story.load(clip_dir)` and applies sparse viral transition punctuation matching
    rea-video's measured non-cut share (4.6%–25.5%) without touching protected QA frames.
    """
    join_p = Path(joined_dir)
    clip_p = Path(clip_dir)
    frames = sorted(join_p.glob("*.png"), key=lambda q: int(q.stem) if q.stem.isdigit() else 0)
    if not frames:
        return []
    protected = _load_protected_frames(clip_p, int(fps), ep=ep)
    touched: set[int] = set()
    extra_sfx: list[list] = []

    if cut_boundaries is None:
        tools_dir = str(ENGINE / "bounce" / "tools")
        if tools_dir not in sys.path:
            sys.path.insert(0, tools_dir)
        import plan_story  # noqa: E402
        os.environ["BOUNCE_FPS"] = str(int(fps))
        _, segments, frames_of, _ = plan_story.load(str(clip_p))
        seg_starts = [int(frames_of(t0, t1)[0]) for _, t0, t1, _, _ in segments]
        cut_boundaries = []
        # Sparse punctuation pattern tuned per archetype from rea-video 23-ref forensics
        palette = {
            "bright_blox_simulator": ["flash", "blur", "zoom", "whip"],
            "aura_academy_awakening": ["flash", "zoom", "dissolve"],
            "noir_buddy_mystery": ["blur", "zoom", "flash"],
            "urban_power_thriller": ["whip", "zoom", "flash"],
            "poetic_sunset_drama": ["dissolve", "blur"],
            "isekai_litrpg_builder": ["whip", "flash", "zoom"],
        }.get(archetype, ["flash", "zoom"])
        step = 6 if archetype in ("urban_power_thriller", "isekai_litrpg_builder") else 9
        for k, f_idx in enumerate(seg_starts[1::step]):
            cut_boundaries.append((f_idx, palette[k % len(palette)]))

    for f_idx, kind in cut_boundaries:
        if any((f_idx + d) in protected for d in range(-3, 4)):
            continue
        if kind == "flash":
            touched |= _apply_flash_cut(frames, f_idx, half=2)
            if (SFX_DIR / "whoosh_0.wav").exists():
                extra_sfx.append([round(max(0.0, f_idx / float(fps) - 0.03), 3), "whoosh_0", 0.40, None])
        elif kind == "blur":
            touched |= _apply_blur_cut(frames, f_idx, half=3)
        elif kind == "whip":
            touched |= _apply_whip_pan(frames, f_idx, half=3)
            if (SFX_DIR / "whoosh_1.wav").exists():
                extra_sfx.append([round(max(0.0, f_idx / float(fps) - 0.04), 3), "whoosh_1", 0.46, None])
        elif kind == "zoom":
            touched |= _apply_crash_zoom(frames, f_idx, half=3)
        elif kind == "dissolve":
            touched |= _apply_dawn_dissolve(frames, f_idx, half=5)
        elif kind == "red_peril":
            touched |= _apply_red_peril_tint(frames, f_idx, f_idx + max(8, int(fps * 0.6)))
    print(f"[transitions] archetype={archetype} applied={len(cut_boundaries)} touched={len(touched)} fr", flush=True)
    return extra_sfx
