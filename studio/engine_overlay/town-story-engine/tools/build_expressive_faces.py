#!/usr/bin/env python3
"""Generate crisp 1024x1024 RGBA Roblox-Anime Expressive Faces, Blink Frames & 4-Viseme Lip-Sync Decals.

Fixes inaccurate legacy decals (such as inverted / \\ worried brows on angry.png) and synthesizes
18 distinct emotions x 6 states (base, _blink, _talk_a, _talk_o, _talk_e, _talk_m) = 108 face decals,
plus legacy alias decals and Episode 26 default avatar face assignments.
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FACES_DIR = ROOT / "assets" / "generated" / "faces"
CLASSIC_DIR = ROOT / "assets" / "avatars_classic"
ART_DIR = Path(
    os.environ.get("ITW_OUT_DIR", os.path.expanduser("~/itw_out"))
)

S = 2  # Supersample 2x (2048x2048 -> 1024x1024 LANCZOS)
INK = (14, 17, 28, 255)
WHITE = (255, 255, 255, 255)
MOUTH_DARK = (52, 12, 24, 255)
TONGUE = (232, 68, 96, 255)
BLUSH_PINK = (244, 114, 134, 130)
TEAR_BLUE = (186, 230, 253, 235)
TEAR_HI = (240, 249, 255, 250)

# Emotion specs:
# brow: ("fierce" | "furrow" | "arch" | "smug" | "sad" | "high" | "evil", tilt_deg_or_depth)
# eye: ("anime" | "narrow" | "happy_arc" | "shock" | "wince" | "evil" | "awe" | "teary" | "cry")
# mouth_rest: ("neutral" | "smirk" | "scowl" | "grit" | "frown" | "smile" | "grin" | "open_happy" | "gasp" | "sob" | "evil_grin" | "awe_o")
EMOTIONS: dict[str, dict] = {
    "neutral":    {"brow": "arch",   "brow_str": 0.25, "eye": "anime",     "mouth": "neutral"},
    "determined": {"brow": "fierce", "brow_str": 0.72, "eye": "anime",     "mouth": "smirk"},
    "angry":      {"brow": "fierce", "brow_str": 1.00, "eye": "narrow",    "mouth": "scowl"},
    "furious":    {"brow": "fierce", "brow_str": 1.25, "eye": "narrow",    "mouth": "grit"},
    "grit":       {"brow": "fierce", "brow_str": 1.10, "eye": "narrow",    "mouth": "grit"},
    "smug":       {"brow": "smug",   "brow_str": 0.85, "eye": "narrow",    "mouth": "smug"},
    "grin":       {"brow": "fierce", "brow_str": 0.55, "eye": "anime",     "mouth": "grin"},
    "happy":      {"brow": "arch",   "brow_str": 0.55, "eye": "anime",     "mouth": "open_happy", "blush": True},
    "joy":        {"brow": "high",   "brow_str": 0.65, "eye": "happy_arc", "mouth": "open_happy", "blush": True},
    "sad":        {"brow": "sad",    "brow_str": 0.85, "eye": "anime",     "mouth": "frown"},
    "worried":    {"brow": "sad",    "brow_str": 0.72, "eye": "teary",     "mouth": "wavy"},
    "pain":       {"brow": "sad",    "brow_str": 1.00, "eye": "wince",     "mouth": "grit"},
    "shock":      {"brow": "high",   "brow_str": 1.00, "eye": "shock",     "mouth": "gasp"},
    "terror":     {"brow": "sad",    "brow_str": 1.15, "eye": "shock",     "mouth": "gasp", "sweat": True},
    "teary":      {"brow": "sad",    "brow_str": 0.90, "eye": "teary",     "mouth": "frown", "blush": True},
    "cry":        {"brow": "sad",    "brow_str": 1.15, "eye": "cry",       "mouth": "sob"},
    "evil":       {"brow": "evil",   "brow_str": 1.20, "eye": "evil",      "mouth": "evil_grin"},
    "awe":        {"brow": "high",   "brow_str": 0.75, "eye": "awe",       "mouth": "awe_o"},
}

AVATAR_DEFAULTS = {
    "seo_jin": "determined",
    "seo_yeon": "neutral",
    "tae_min": "smug",
    "guildmaster_kang": "determined",
    "jin_woo": "determined",
    "yu_na": "neutral",
    "vaelkor_monarch": "evil",
    "dread_knight": "evil",
    "kr_vanguard_a": "determined",
    "kr_vanguard_b": "determined",
    "kr_hunter_a": "determined",
    "kr_hunter_b": "neutral",
    "kr_hunter_c": "neutral",
    "kr_cadet_a": "neutral",
    "kr_cadet_b": "neutral",
    "kr_abyss_guard": "evil",
}


def _sc(v: float) -> float:
    return v * S


def _thick_poly(dr: ImageDraw.ImageDraw, pts: list[tuple[float, float]], fill, w: float) -> None:
    spts = [(_sc(x), _sc(y)) for x, y in pts]
    sw = max(2, int(round(_sc(w))))
    dr.line(spts, fill=fill, width=sw, joint="curve")
    r = sw * 0.48
    for sx, sy in (spts[0], spts[-1]):
        dr.ellipse([sx - r, sy - r, sx + r, sy + r], fill=fill)


def _draw_brow(dr: ImageDraw.ImageDraw, side: int, kind: str, strength: float, eye_y_mask: bool = False) -> None:
    """side: -1 = viewer-left eye, +1 = viewer-right eye. Lower y = higher on forehead."""
    cx = 512.0 + side * 158.0
    if kind in ("fierce", "evil"):
        # Fierce \ / slant: outer corner HIGH (y=252), inner corner LOW (y=356..385)
        y_out = 258.0 - 10.0 * (strength - 1.0)
        y_in = 342.0 + 26.0 * (strength - 0.7)
        x_out = cx + side * 88.0
        x_in = cx - side * 78.0
        y_mid = (y_out + y_in) * 0.5 - 6.0
        thick = 22.0 if kind == "fierce" else 24.0
        _thick_poly(dr, [(x_out, y_out), (cx + side * 10.0, y_mid), (x_in, y_in)], INK, thick)
    elif kind == "sad":
        # Vulnerable / \ slant: inner corner HIGH (y=248), outer corner LOW (y=328)
        y_in = 252.0 - 14.0 * (strength - 0.7)
        y_out = 326.0 + 16.0 * (strength - 0.7)
        x_out = cx + side * 82.0
        x_in = cx - side * 72.0
        _thick_poly(dr, [(x_out, y_out), (cx - side * 14.0, (y_out + y_in) * 0.5 - 8.0), (x_in, y_in)], INK, 19.0)
    elif kind == "smug":
        if side < 0:
            # Raised cocky eyebrow
            _thick_poly(dr, [(cx - 82.0, 268.0), (cx + 8.0, 240.0), (cx + 76.0, 272.0)], INK, 20.0)
        else:
            # Dropped sharp brow
            _thick_poly(dr, [(cx - 76.0, 344.0), (cx + 12.0, 326.0), (cx + 86.0, 314.0)], INK, 21.0)
    elif kind == "high":
        _thick_poly(dr, [(cx - side * 74.0, 266.0), (cx, 232.0), (cx + side * 80.0, 268.0)], INK, 18.0)
    else:  # "arch"
        y_b = 304.0 - 14.0 * strength
        _thick_poly(dr, [(cx - side * 74.0, y_b + 12.0), (cx, y_b - 12.0), (cx + side * 80.0, y_b + 14.0)], INK, 18.0)


def _draw_eye(dr: ImageDraw.ImageDraw, mask_dr: ImageDraw.ImageDraw, side: int, spec: dict, blink: bool) -> None:
    cx = 512.0 + side * 156.0
    cy = 482.0
    if blink:
        is_fierce = spec["brow"] in ("fierce", "evil")
        if is_fierce:
            pts = [(cx - side * 66.0, cy + 28.0), (cx + side * 6.0, cy + 16.0), (cx + side * 76.0, cy - 8.0)]
        elif spec["eye"] in ("happy_arc", "smile"):
            pts = [(cx - side * 64.0, cy + 20.0), (cx, cy - 18.0), (cx + side * 70.0, cy + 22.0)]
        else:
            pts = [(cx - side * 64.0, cy + 10.0), (cx, cy + 26.0), (cx + side * 70.0, cy + 8.0)]
        _thick_poly(dr, pts, INK, 22.0)
        return

    em = spec["eye"]
    if em == "happy_arc":
        _thick_poly(dr, [(cx - side * 68.0, cy + 24.0), (cx, cy - 36.0), (cx + side * 74.0, cy + 24.0)], INK, 24.0)
        return
    if em == "wince":
        # Tight anime > < wince
        tip_x = cx - side * 58.0
        _thick_poly(dr, [(cx + side * 66.0, cy - 42.0), (tip_x, cy + 2.0), (cx + side * 68.0, cy + 44.0)], INK, 24.0)
        return
    if em == "shock":
        rx, ry = 66.0, 92.0
        dr.ellipse([_sc(cx - rx), _sc(cy - ry), _sc(cx + rx), _sc(cy + ry)], fill=WHITE, outline=INK, width=int(_sc(14)))
        pr = 26.0
        dr.ellipse([_sc(cx - pr), _sc(cy - pr * 1.25), _sc(cx + pr), _sc(cy + pr * 1.25)], fill=INK)
        dr.ellipse([_sc(cx - 12), _sc(cy - 22), _sc(cx + 6), _sc(cy - 4)], fill=WHITE)
        return

    # Standard stylized anime-Roblox iris
    rx = 66.0
    ry = 86.0 if em != "narrow" else 74.0
    cy_e = cy + (10.0 if em == "narrow" else 0.0)
    iris_main = (18, 24, 42, 255)
    iris_tint = {
        "evil": (127, 29, 48, 255),
        "awe": (250, 204, 21, 255),
        "teary": (56, 189, 248, 255),
        "cry": (56, 189, 248, 255),
    }.get(em, (45, 72, 128, 255))

    # Crisp dark eye silhouette
    dr.rounded_rectangle(
        [_sc(cx - rx), _sc(cy_e - ry), _sc(cx + rx), _sc(cy_e + ry)],
        radius=_sc(56),
        fill=iris_main,
    )
    # Lower subtle colored iris crescent
    ir_x, ir_y0, ir_y1 = rx * 0.72, cy_e - ry * 0.08, cy_e + ry * 0.86
    dr.ellipse([_sc(cx - ir_x), _sc(ir_y0), _sc(cx + ir_x), _sc(ir_y1)], fill=iris_tint)
    # Inner dark pupil core
    dr.ellipse([_sc(cx - 26), _sc(cy_e - 12), _sc(cx + 26), _sc(cy_e + 44)], fill=(10, 12, 20, 255))

    # Fierce or smug heavy upper eyelid chop / cat-eye lash flare
    if spec["brow"] in ("fierce", "evil") or em == "narrow":
        drop_in = 36.0 if spec["brow"] in ("fierce", "evil") else 24.0
        # Erase top-inner corner with transparent mask so skin shows above angled eyelid!
        poly_cut = [
            (_sc(cx - side * (rx + 18)), _sc(cy_e - ry - 25)),
            (_sc(cx + side * (rx + 18)), _sc(cy_e - ry - 25)),
            (_sc(cx + side * (rx + 18)), _sc(cy_e - ry + 14.0)),
            (_sc(cx - side * (rx + 18)), _sc(cy_e - ry + drop_in + 26.0)),
        ]
        mask_dr.polygon(poly_cut, fill=0)
        # Re-stroke heavy slanted upper lash
        _thick_poly(
            dr,
            [(cx - side * (rx + 4.0), cy_e - ry + drop_in + 24.0), (cx + side * (rx + 14.0), cy_e - ry + 10.0)],
            INK,
            18.0,
        )
    else:
        # Upper outer anime lash wing
        _thick_poly(
            dr,
            [(cx - side * rx, cy_e - ry * 0.45), (cx, cy_e - ry * 0.98), (cx + side * (rx + 14.0), cy_e - ry * 0.35)],
            INK,
            16.0,
        )

    # Specular catchlights (upper-inner large white + lower-outer sparkle)
    hx = cx - side * 20.0
    hy = cy_e - ry * 0.34 + (14.0 if (spec["brow"] in ("fierce", "evil") or em == "narrow") else 0.0)
    dr.ellipse([_sc(hx - 20), _sc(hy - 22), _sc(hx + 20), _sc(hy + 22)], fill=WHITE)
    sx2 = cx + side * 24.0
    sy2 = cy_e + ry * 0.42
    dr.ellipse([_sc(sx2 - 10), _sc(sy2 - 10), _sc(sx2 + 10), _sc(sy2 + 10)], fill=WHITE)
    if em == "awe":
        # Golden starlight diamond highlight
        dx, dy = cx, cy_e + 12.0
        dr.polygon([(_sc(dx), _sc(dy - 22)), (_sc(dx + 14), _sc(dy)), (_sc(dx), _sc(dy + 22)), (_sc(dx - 14), _sc(dy))], fill=(254, 240, 138, 255))

    # Tear pool & droplets
    if em in ("teary", "cry"):
        dr.ellipse([_sc(cx - 50), _sc(cy_e + ry - 30), _sc(cx + 50), _sc(cy_e + ry + 6)], fill=TEAR_BLUE)
        dr.ellipse([_sc(cx - 26), _sc(cy_e + ry - 20), _sc(cx + 6), _sc(cy_e + ry - 6)], fill=TEAR_HI)
        if em == "cry":
            tx = cx + side * 26.0
            dr.rounded_rectangle([_sc(tx - 16), _sc(cy_e + ry - 4), _sc(tx + 16), _sc(cy_e + ry + 110)], radius=_sc(16), fill=TEAR_BLUE)
            dr.ellipse([_sc(tx - 8), _sc(cy_e + ry + 78), _sc(tx + 4), _sc(cy_e + ry + 98)], fill=TEAR_HI)


def _draw_mouth(dr: ImageDraw.ImageDraw, kind: str, mood_tilt: str = "flat") -> None:
    cx, cy = 512.0, 742.0
    # Mood bias for open visemes: angry/sad/cry corners slightly lower, happy/smug slightly lifted
    bias = 0.0
    if mood_tilt in ("scowl", "frown", "sob", "wavy"):
        bias = -10.0
    elif mood_tilt in ("smile", "open_happy", "grin", "smirk", "smug", "evil_grin"):
        bias = 10.0

    if kind == "talk_a":
        rx, ry = 76.0, 48.0
        y0 = cy - ry + 6.0
        y1 = cy + ry + 6.0
        if bias >= 0:
            dr.chord([_sc(cx - rx), _sc(y0 - 20), _sc(cx + rx), _sc(y1 + 10)], start=0, end=180, fill=MOUTH_DARK, outline=INK, width=int(_sc(11)))
            dr.chord([_sc(cx - rx), _sc(y0 - 20), _sc(cx + rx), _sc(y0 + 36)], start=0, end=180, fill=WHITE, outline=INK, width=int(_sc(9)))
            dr.ellipse([_sc(cx - 40), _sc(cy + 14), _sc(cx + 40), _sc(y1 + 2)], fill=TONGUE)
            dr.chord([_sc(cx - rx), _sc(y0 - 20), _sc(cx + rx), _sc(y1 + 10)], start=0, end=180, outline=INK, width=int(_sc(11)))
        else:
            dr.rounded_rectangle([_sc(cx - rx), _sc(y0 + 6), _sc(cx + rx), _sc(y1 + 12)], radius=_sc(36), fill=MOUTH_DARK, outline=INK, width=int(_sc(11)))
            dr.rectangle([_sc(cx - rx + 18), _sc(y0 + 10), _sc(cx + rx - 18), _sc(y0 + 26)], fill=WHITE)
            dr.ellipse([_sc(cx - 38), _sc(cy + 20), _sc(cx + 38), _sc(y1 + 6)], fill=TONGUE)
            dr.rounded_rectangle([_sc(cx - rx), _sc(y0 + 6), _sc(cx + rx), _sc(y1 + 12)], radius=_sc(36), outline=INK, width=int(_sc(11)))
        return

    if kind == "talk_o":
        rx, ry = 42.0, 46.0
        dr.ellipse([_sc(cx - rx), _sc(cy - ry + 4), _sc(cx + rx), _sc(cy + ry + 4)], fill=MOUTH_DARK, outline=INK, width=int(_sc(11)))
        dr.ellipse([_sc(cx - 22), _sc(cy + 16), _sc(cx + 22), _sc(cy + ry - 4)], fill=TONGUE)
        dr.ellipse([_sc(cx - rx), _sc(cy - ry + 4), _sc(cx + rx), _sc(cy + ry + 4)], outline=INK, width=int(_sc(11)))
        return

    if kind == "talk_e":
        rx, ry = 82.0, 26.0
        dr.rounded_rectangle([_sc(cx - rx), _sc(cy - ry + 4), _sc(cx + rx), _sc(cy + ry + 4)], radius=_sc(22), fill=WHITE, outline=INK, width=int(_sc(11)))
        dr.line([(_sc(cx - rx + 14), _sc(cy + 4)), (_sc(cx + rx - 14), _sc(cy + 4))], fill=(203, 213, 225, 255), width=int(_sc(5)))
        dr.rounded_rectangle([_sc(cx - rx), _sc(cy - ry + 4), _sc(cx + rx), _sc(cy + ry + 4)], radius=_sc(22), outline=INK, width=int(_sc(11)))
        return

    if kind == "talk_m":
        _thick_poly(dr, [(cx - 64.0, cy + 4.0), (cx, cy + 6.0 - bias * 0.2), (cx + 64.0, cy + 4.0)], INK, 15.0)
        return

    # Base resting expressions
    if kind == "neutral":
        _thick_poly(dr, [(cx - 58.0, cy - 4.0), (cx, cy + 12.0), (cx + 58.0, cy - 4.0)], INK, 15.0)
    elif kind == "smirk":
        _thick_poly(dr, [(cx - 58.0, cy + 8.0), (cx + 12.0, cy + 4.0), (cx + 64.0, cy - 12.0)], INK, 15.0)
    elif kind == "smug":
        _thick_poly(dr, [(cx - 62.0, cy + 10.0), (cx + 10.0, cy + 6.0), (cx + 72.0, cy - 20.0)], INK, 16.0)
    elif kind == "scowl":
        _thick_poly(dr, [(cx - 68.0, cy + 18.0), (cx, cy - 8.0), (cx + 68.0, cy + 18.0)], INK, 16.0)
    elif kind == "frown":
        _thick_poly(dr, [(cx - 62.0, cy + 20.0), (cx, cy - 12.0), (cx + 62.0, cy + 20.0)], INK, 15.0)
    elif kind == "wavy":
        _thick_poly(dr, [(cx - 66.0, cy + 12.0), (cx - 22.0, cy - 4.0), (cx + 22.0, cy + 10.0), (cx + 66.0, cy - 2.0)], INK, 14.0)
    elif kind == "grit":
        rx, ry = 80.0, 24.0
        dr.rounded_rectangle([_sc(cx - rx), _sc(cy - ry), _sc(cx + rx), _sc(cy + ry)], radius=_sc(16), fill=WHITE, outline=INK, width=int(_sc(11)))
        dr.line([(_sc(cx - rx + 10), _sc(cy)), (_sc(cx + rx - 10), _sc(cy))], fill=INK, width=int(_sc(6)))
        for tx in (-48, -24, 0, 24, 48):
            dr.line([(_sc(cx + tx), _sc(cy - ry + 6)), (_sc(cx + tx), _sc(cy + ry - 6))], fill=(100, 116, 139, 180), width=int(_sc(4)))
    elif kind == "grin":
        rx, ry = 84.0, 40.0
        dr.chord([_sc(cx - rx), _sc(cy - ry - 12), _sc(cx + rx), _sc(cy + ry + 12)], start=0, end=180, fill=WHITE, outline=INK, width=int(_sc(12)))
    elif kind == "open_happy":
        rx, ry = 78.0, 48.0
        dr.chord([_sc(cx - rx), _sc(cy - ry - 14), _sc(cx + rx), _sc(cy + ry + 14)], start=0, end=180, fill=MOUTH_DARK, outline=INK, width=int(_sc(11)))
        dr.ellipse([_sc(cx - 42), _sc(cy + 10), _sc(cx + 42), _sc(cy + ry + 6)], fill=TONGUE)
        dr.chord([_sc(cx - rx), _sc(cy - ry - 14), _sc(cx + rx), _sc(cy + ry + 14)], start=0, end=180, outline=INK, width=int(_sc(11)))
    elif kind == "evil_grin":
        rx, ry = 88.0, 42.0
        dr.chord([_sc(cx - rx), _sc(cy - ry - 16), _sc(cx + rx), _sc(cy + ry + 16)], start=0, end=180, fill=MOUTH_DARK, outline=INK, width=int(_sc(12)))
        dr.chord([_sc(cx - rx), _sc(cy - ry - 16), _sc(cx + rx), _sc(cy - ry + 34)], start=0, end=180, fill=WHITE, outline=INK, width=int(_sc(9)))
        for sx_f in (-48.0, 48.0):
            dr.polygon([(_sc(cx + sx_f - 10), _sc(cy - 8)), (_sc(cx + sx_f + 10), _sc(cy - 8)), (_sc(cx + sx_f), _sc(cy + 16))], fill=WHITE)
        dr.chord([_sc(cx - rx), _sc(cy - ry - 16), _sc(cx + rx), _sc(cy + ry + 16)], start=0, end=180, outline=INK, width=int(_sc(12)))
    elif kind == "gasp":
        dr.ellipse([_sc(cx - 44), _sc(cy - 54), _sc(cx + 44), _sc(cy + 58)], fill=MOUTH_DARK, outline=INK, width=int(_sc(12)))
    elif kind == "sob":
        dr.rounded_rectangle([_sc(cx - 64), _sc(cy - 18), _sc(cx + 64), _sc(cy + 46)], radius=_sc(28), fill=MOUTH_DARK, outline=INK, width=int(_sc(11)))
        dr.ellipse([_sc(cx - 32), _sc(cy + 10), _sc(cx + 32), _sc(cy + 40)], fill=TONGUE)
    elif kind == "awe_o":
        dr.ellipse([_sc(cx - 30), _sc(cy - 22), _sc(cx + 30), _sc(cy + 30)], fill=MOUTH_DARK, outline=INK, width=int(_sc(10)))


def render_face(emo: str, state: str) -> Image.Image:
    spec = EMOTIONS[emo]
    sz = 1024 * S
    eye_layer = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    eye_dr = ImageDraw.Draw(eye_layer)
    eye_mask = Image.new("L", (sz, sz), 255)
    mask_dr = ImageDraw.Draw(eye_mask)

    blink = (state == "blink")
    for side in (-1, 1):
        _draw_eye(eye_dr, mask_dr, side, spec, blink=blink)

    # Apply eyelid alpha clip cleanly without touching brows/mouth
    r, g, b, a = eye_layer.split()
    from PIL import ImageChops
    a = ImageChops.multiply(a, eye_mask)
    eye_layer = Image.merge("RGBA", (r, g, b, a))

    canvas = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    dr = ImageDraw.Draw(canvas)

    if spec.get("blush"):
        for side in (-1, 1):
            bx = 512.0 + side * 212.0
            dr.ellipse([_sc(bx - 56), _sc(602), _sc(bx + 56), _sc(648)], fill=BLUSH_PINK)
            _thick_poly(dr, [(bx - 24, 632), (bx - 8, 616)], (225, 75, 100, 190), 5.0)
            _thick_poly(dr, [(bx + 8, 632), (bx + 24, 616)], (225, 75, 100, 190), 5.0)
    if spec.get("sweat"):
        dr.polygon([(_sc(760), _sc(278)), (_sc(786), _sc(344)), (_sc(734), _sc(344))], fill=TEAR_BLUE, outline=INK)
        dr.ellipse([_sc(734), _sc(322), _sc(786), _sc(372)], fill=TEAR_BLUE, outline=INK, width=int(_sc(6)))

    canvas = Image.alpha_composite(canvas, eye_layer)
    dr = ImageDraw.Draw(canvas)
    for side in (-1, 1):
        _draw_brow(dr, side, spec["brow"], spec["brow_str"])

    m_kind = spec["mouth"] if state in ("base", "blink") else state
    _draw_mouth(dr, m_kind, mood_tilt=spec["mouth"])

    return canvas.resize((1024, 1024), Image.Resampling.LANCZOS)


def main() -> None:
    FACES_DIR.mkdir(parents=True, exist_ok=True)
    written = 0
    for emo in EMOTIONS:
        for st_key, suf in (("base", ""), ("blink", "_blink"), ("talk_a", "_talk_a"), ("talk_o", "_talk_o"), ("talk_e", "_talk_e"), ("talk_m", "_talk_m")):
            im = render_face(emo, st_key)
            im.save(FACES_DIR / f"{emo}{suf}.png")
            written += 1

    # Maintain compatibility aliases
    aliases = {
        "talk.png": "neutral_talk_a.png",
        "scream.png": "furious_talk_a.png",
        "sob.png": "cry.png",
        "love.png": "awe.png",
        "sus.png": "smug.png",
        "face.png": "neutral.png",
    }
    for dst_nm, src_nm in aliases.items():
        shutil.copy2(FACES_DIR / src_nm, FACES_DIR / dst_nm)

    # Update Ep26 cast avatar default face.png cleanly (preserving face_orig.png backup)
    if CLASSIC_DIR.exists():
        for av_nm, def_emo in AVATAR_DEFAULTS.items():
            av_dir = CLASSIC_DIR / av_nm
            f_path = av_dir / "face.png"
            bkp_path = av_dir / "face_orig.png"
            if av_dir.exists():
                if f_path.exists() and not bkp_path.exists():
                    shutil.copy2(f_path, bkp_path)
                shutil.copy2(FACES_DIR / f"{def_emo}.png", f_path)

    # Build inspection contact sheet on warm Roblox skin backdrop (#f3ceb2)
    tiles: list[tuple[str, Image.Image]] = [
        ("determined", Image.open(FACES_DIR / "determined.png")),
        ("angry (\\ /)", Image.open(FACES_DIR / "angry.png")),
        ("furious", Image.open(FACES_DIR / "furious.png")),
        ("evil", Image.open(FACES_DIR / "evil.png")),
        ("smug", Image.open(FACES_DIR / "smug.png")),
        ("happy", Image.open(FACES_DIR / "happy.png")),
        ("joy", Image.open(FACES_DIR / "joy.png")),
        ("worried (/ \\)", Image.open(FACES_DIR / "worried.png")),
        ("teary", Image.open(FACES_DIR / "teary.png")),
        ("pain", Image.open(FACES_DIR / "pain.png")),
        ("shock", Image.open(FACES_DIR / "shock.png")),
        ("awe", Image.open(FACES_DIR / "awe.png")),
        ("det_blink", Image.open(FACES_DIR / "determined_blink.png")),
        ("det_talk_a", Image.open(FACES_DIR / "determined_talk_a.png")),
        ("det_talk_o", Image.open(FACES_DIR / "determined_talk_o.png")),
        ("det_talk_e", Image.open(FACES_DIR / "determined_talk_e.png")),
        ("det_talk_m", Image.open(FACES_DIR / "determined_talk_m.png")),
        ("teary_talk_a", Image.open(FACES_DIR / "teary_talk_a.png")),
    ]
    tw, th = 220, 240
    cols = 6
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (tw * cols, th * rows), (15, 20, 32))
    draw = ImageDraw.Draw(sheet)
    for i, (lbl, im) in enumerate(tiles):
        x0, y0 = (i % cols) * tw, (i // cols) * th
        skin = Image.new("RGBA", (200, 200), (242, 204, 176, 255))
        fg = im.convert("RGBA").resize((200, 200), Image.Resampling.LANCZOS)
        comp = Image.alpha_composite(skin, fg).convert("RGB")
        sheet.paste(comp, (x0 + 10, y0 + 28))
        draw.text((x0 + 12, y0 + 6), lbl, fill=(253, 224, 71))

    out_sheet = ART_DIR / "ep26_v3_faces_sheet.jpg"
    sheet.save(out_sheet, quality=94)
    print(f"[faces] Wrote {written} decals -> {FACES_DIR} and contact sheet -> {out_sheet}")


if __name__ == "__main__":
    main()
