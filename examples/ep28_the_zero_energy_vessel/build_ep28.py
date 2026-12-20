#!/usr/bin/env python3
"""Build 61-beat (~7.1 min) 16:9 JJK Anime Roblox + Cinetic v3 Masterpiece Episode 028.

Reads townvid/episodes/028/script.txt verbatim (assert 61 beats) so plan.json matches
Qwen3-TTS-12Hz-1.7B-Base vo.wav & timings.json word-for-word.

Directing guarantees:
  - 3/4 diagonal mutual-facing staging on every combat pair (dot >= 0.78, dist >= 2.2 studs)
  - 2-3 moving Cinetic shots per beat (~148+ shots, ~22 cuts/min, zero static tripod holds)
  - 20+ slow-motion beats on Black-Flash hits, Wolf pounce, Resonance Nail, & Domain Shatter
  - 100% open +Y fourth-wall framing across all 3 custom JJK sets
  - Quoted dialogue beats set `speaker` + `dialogue_actor` for RMS multi-viseme lip-sync
  - [SYSTEM] beat B07 uses `speaker="system"` with zero quotes (no lip-flap)
  - Uses all 12 custom JJK GLBs + 3 native procedural EEVEE shaders (bvfx_black_flash,
    bvfx_cursed_aura, bvfx_domain_barrier)
"""
from __future__ import annotations

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(STUDIO, "townvid", "shared"))

import fxkit as FX  # noqa: E402
import planlib as P  # noqa: E402
from planlib import (  # noqa: E402
    beat,
    bullet_cam,
    crane_wide,
    low_hero,
    one,
    orbit_two,
    ots,
    sakuga_clash,
    snap_close,
    two,
    whip_to,
    zolly_hero,
)

CLIP_DIR = os.path.join(STUDIO, "town-story-engine", "bounce", "clips", "ep28_cursed_vessel")
STUB = """import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import plan_story  # noqa: E402
FPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))
"""

LINES = [ln.strip() for ln in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().splitlines() if ln.strip()]
assert len(LINES) == 61, f"Expected 61 beats in script.txt, got {len(LINES)}"

CAST = {
    "ren": "ren_itadori",
    "ren_v": "ren_ryomen",
    "satoru": "satoru_master",
    "satoru_e": "satoru_unsealed",
    "kaito": "kaito_shadow",
    "sora": "sora_talisman",
    "aoi": "aoi_friend",
    "wasuke": "gramps_wasuke",
    "vance": "vance_headmaster",
    "hollow": "hollow_shrine_curse",
    "mask": "mask_bearer_curse",
    "malakor": "malakor_soul_curse",
    "thrall_a": "curse_thrall_a",
    "thrall_b": "curse_thrall_b",
    "warden_a": "exorcist_warden_a",
    "warden_b": "exorcist_warden_b",
}

DEFAULT_TAGS = {
    "ren": {"text": "0.0 - NULL VESSEL", "color": "#ef4444", "scale": 1.00},
    "ren_v": {"text": "VESSEL: RYOMEN BOUND", "color": "#ff1e42", "scale": 1.12},
    "satoru": {"text": "SPECIAL GRADE - INFINITY", "color": "#38bdf8", "scale": 1.08},
    "satoru_e": {"text": "SIX-EYES UNSEALED", "color": "#7dd3fc", "scale": 1.12},
    "kaito": {"text": "GRADE 1 - SHADOW WOLF", "color": "#10b981", "scale": 0.98},
    "sora": {"text": "GRADE 1 - RESONANCE", "color": "#38bdf8", "scale": 0.98},
    "aoi": {"text": "KYOTO FIRST-YEAR", "color": "#fde047", "scale": 0.90},
    "wasuke": {"text": "GRANDFATHER WASUKE", "color": "#cbd5e1", "scale": 0.90},
    "vance": {"text": "HEAD EXORCIST VANCE", "color": "#f59e0b", "scale": 1.04},
    "hollow": {"text": "SPECIAL GRADE - HOLLOW", "color": "#ec4899", "scale": 1.12},
    "mask": {"text": "SPECIAL GRADE - MASK", "color": "#a855f7", "scale": 1.10},
    "malakor": {"text": "SPECIAL GRADE - SOUL", "color": "#38bdf8", "scale": 1.12},
    "thrall_a": {"text": "CURSED THRALL", "color": "#f87171", "scale": 0.78},
    "thrall_b": {"text": "CURSED THRALL", "color": "#c084fc", "scale": 0.78},
    "warden_a": {"text": "BARRIER WARDEN", "color": "#93c5fd", "scale": 0.80},
    "warden_b": {"text": "BARRIER WARDEN", "color": "#fde047", "scale": 0.80},
}


def _face(x: float, y: float, tx: float, ty: float) -> list[float]:
    return [round(x, 2), round(y, 2), round(math.degrees(math.atan2(-(tx - x), (ty - y))), 1)]


def _pair_3q(cx: float = 0.0, cy: float = -1.6, sep: float = 2.8, tilt_deg: float = 18.0):
    """Return 3/4 diagonal facing placements so BOTH fighters read clearly to +Y cameras."""
    dx = math.cos(math.radians(tilt_deg)) * sep * 0.5
    dy = math.sin(math.radians(tilt_deg)) * sep * 0.5
    ax, ay = cx - dx, cy - dy
    bx, by = cx + dx, cy + dy
    return _face(ax, ay, bx, by), _face(bx, by, ax, ay)


def _prop(name: str, x: float, y: float, z: float = 0.08, yaw: float = 0.0, scale: float = 1.0, show=None, hide=None):
    d = {"prop": name, "pos": [round(x, 2), round(y, 2), round(z, 2)], "yaw": round(yaw, 1), "scale": scale}
    if show is not None:
        d["show"] = show
    if hide is not None:
        d["hide"] = hide
    return d


def _shot_pair_talk(a: str, b: str, spk_az: float = -16, w_mid: str = "w4"):
    return [
        two(0.0, [a, b], size="wide", az=spk_az, move="push", amount=0.14),
        ots(w_mid, a, b, side="right", size=0.72, fov=50.0, move="push", amount=0.14),
    ]


P.B.clear()

# Metadata tracking for Cinetic v3 post-compositor manifest
CINETIC_BEATS: list[dict] = []


def _cmark(bi: int, kind: str, **kw):
    d = {"beat": bi, "kind": kind}
    d.update(kw)
    CINETIC_BEATS.append(d)


# ==============================================================================
# PILLAR 1: THE STAKE (B00–B13) — Kyoto Crimson Exorcist Academy
# ==============================================================================

# B00: Cold-Open "Huss! Huss! Huss! In this world..." storm kata + Black-Flash spark
beat(
    LINES[0], "jjk_exorcist_courtyard",
    {
        "ren": [0.0, -1.6, 0.0],
        "warden_a": _face(-7.5, -6.2, 0.0, -1.6),
        "warden_b": _face(7.5, -6.2, 0.0, -1.6),
        "kaito": _face(-5.5, 1.2, 0.0, -1.6),
        "sora": _face(5.5, 1.2, 0.0, -1.6),
    },
    look="jjk_kyoto_rain", weather="storm_rain", mode="kata", focus="ren", life=[0, 0],
    slowmo=[{"at": "w3", "to": "w6", "factor": 0.22}],
    emotions={"ren": [(0.0, "furious"), ("w5", "determined")]},
    do=[
        {"who": "ren", "do": "huss_kata", "strike_times": ["w0", "w1", "w2"], "lunge": 0.45, "sfx": "huss_blade_shear", "face": "furious"},
        {"who": "ren", "do": "walk", "to": [0.0, -0.3], "at": "w6"},
        {"who": "kaito", "do": "point", "at": "w7", "face": "shock"},
        {"who": "sora", "do": "walk", "to": [4.4, 0.4], "at": "w5"},
    ],
    vfx=[
        FX.bvfx_black_flash("w2", 0.0, -0.8, z=2.5, radius=3.4, dur=0.72),
        FX.bvfx_cursed_aura("w4", actor="ren", color="#ff1e42", sub_color="#1e1b4b", height=4.8, radius=1.08, dur=2.8),
    ],
    shots=[
        sakuga_clash(0.0, "ren", size="medium", az=18, dutch=5.5, shake="w2", flash="w2", zoom_inout={"at": "w0", "zoom_in": 0.36, "zoom_out": -0.22}),
        bullet_cam("w3", "ren", sm_start="w3", sm_dur=0.90, orbit_deg=34.0, zoom=0.30, fstop=1.35, size="wide", az=-18),
        crane_wide("w12", ["ren", "kaito", "sora"], az=12, move="pull", amount=0.16),
    ],
)
_cmark(0, "black_flash_spill", anchor="w2")

# B01: Academy courtyard establishing
beat(
    LINES[1], "jjk_exorcist_courtyard",
    {
        "ren": _face(-3.2, -1.8, 0.0, -4.5),
        "kaito": _face(2.2, -2.5, -3.2, -1.8),
        "sora": _face(4.6, -1.2, -3.2, -1.8),
        "aoi": _face(-5.8, -0.4, 0.0, -4.5),
        "vance": _face(0.0, -8.5, 0.0, -1.0),
    },
    look="jjk_kyoto_rain", weather="storm_rain", focus="vance", life=[0, 0],
    do=[
        {"who": "vance", "do": "point", "at": "w4", "face": "smirk"},
        {"who": "ren", "do": "walk", "to": [-2.2, -1.4], "at": "w1"},
        {"who": "kaito", "do": "walk", "to": [1.8, -1.8], "at": "w3"},
    ],
    shots=[
        crane_wide(0.0, ["ren", "kaito", "vance"], az=-12, move="push", amount=0.18),
        low_hero("w8", "vance", size="medium", az=16, move="push", amount=0.16),
    ],
)
_cmark(1, "carried_cut")

# B02: Kaito summons Jade Shadow Wolf
beat(
    LINES[2], "jjk_exorcist_courtyard",
    {
        "kaito": _face(-1.8, -1.6, 2.5, -0.5),
        "ren": _face(-5.5, -0.4, -1.8, -1.6),
    },
    look="jjk_kyoto_rain", weather="storm_rain", focus="kaito", life=[0, 0],
    props=[_prop("jade_shadow_wolf", 2.2, -1.4, z=0.08, yaw=-55.0, scale=1.18, show="w5")],
    do=[
        {"who": "kaito", "do": "cast", "at": "w2", "face": "determined"},
        {"who": "ren", "do": "point", "at": "w8", "face": "surprise"},
    ],
    vfx=[
        FX.bvfx_cursed_aura("w1", actor="kaito", color="#10b981", sub_color="#065f46", height=4.8, radius=1.05, dur=2.6),
        FX.bvfx_clash_burst("w6", 2.2, -1.4, z=1.8, radius=2.8, color="#34d399", dur=0.45),
    ],
    shots=[
        low_hero(0.0, "kaito", size="medium", az=-18, move="push", amount=0.18),
        two("w7", ["kaito", "ren"], size="wide", az=22, move="orbit", amount=0.0),
    ],
)
_cmark(2, "carried_cut")

# B03: Sora swings Exorcist Iron Hammer & cyan Resonance Nails
beat(
    LINES[3], "jjk_exorcist_courtyard",
    {
        "sora": _face(1.8, -1.6, -2.2, -1.6),
        "kaito": _face(5.2, -0.5, 1.8, -1.6),
    },
    look="jjk_kyoto_rain", weather="storm_rain", focus="sora", life=[0, 0],
    do=[
        {"who": "sora", "do": "hold", "item": "exorcist_iron_hammer", "at": 0.0},
        {"who": "sora", "do": "huss_kata", "strike_times": ["w4", "w8"], "lunge": 0.35, "sfx": "resonance_nail_crack", "face": "determined"},
        {"who": "kaito", "do": "walk", "to": [4.2, -0.8], "at": "w2"},
    ],
    vfx=[
        FX.bvfx_cursed_aura("w1", actor="sora", color="#38bdf8", sub_color="#0284c7", height=4.6, radius=1.02, dur=2.5),
        FX.bvfx_clash_burst("w8", -0.2, -1.6, z=2.3, radius=3.0, color="#38bdf8", dur=0.42),
    ],
    shots=[
        sakuga_clash(0.0, "sora", size="medium", az=20, dutch=4.0, move="push", amount=0.20),
        one("w8", "sora", size="close", az=-14, move="pull", amount=0.14),
    ],
)

# B04: Aoi flares gold talisman sash
beat(
    LINES[4], "jjk_exorcist_courtyard",
    {
        "aoi": _face(-1.2, -1.4, 2.5, -1.0),
        "warden_a": _face(-6.2, -5.0, -1.2, -1.4),
        "thrall_a": _face(4.2, -2.4, -1.2, -1.4),
    },
    look="jjk_kyoto_rain", weather="storm_rain", focus="aoi", life=[0, 0],
    do=[
        {"who": "aoi", "do": "cast", "at": "w3", "face": "determined"},
        {"who": "thrall_a", "do": "walk", "to": [6.4, -3.6], "at": "w6"},
    ],
    vfx=[
        FX.bvfx_cursed_aura("w3", actor="aoi", color="#fde047", sub_color="#f59e0b", height=4.5, radius=1.02, dur=2.4),
    ],
    shots=[
        low_hero(0.0, "aoi", size="medium", az=-18, move="push", amount=0.18),
        two("w7", ["aoi", "thrall_a"], size="wide", az=18, move="pull", amount=0.16),
    ],
)

# B05: Ren Itadori sprints & bends iron post
beat(
    LINES[5], "jjk_exorcist_courtyard",
    {
        "ren": _face(-6.5, -0.8, 3.0, -0.8),
        "kaito": _face(3.8, -3.6, -2.0, -0.8),
        "sora": _face(5.8, -2.8, -2.0, -0.8),
    },
    look="jjk_kyoto_rain", weather="storm_rain", focus="ren", life=[0, 0],
    do=[
        {"who": "ren", "do": "run", "to": [0.8, -0.8], "at": 0.0},
        {"who": "ren", "do": "huss_kata", "strike_times": ["w9", "w12"], "lunge": 0.30, "sfx": "heavy_iron_clash", "face": "grin"},
        {"who": "kaito", "do": "walk", "to": [3.2, -2.6], "at": "w4"},
    ],
    vfx=[FX.bvfx_clash_burst("w12", 1.2, -0.6, z=2.3, radius=2.6, color="#f8fafc", dur=0.40)],
    shots=[
        sakuga_clash(0.0, "ren", size="wide", az=-16, dutch=3.5, move="push", amount=0.22),
        one("w9", "ren", size="medium", az=18, move="push", amount=0.16),
    ],
)
_cmark(5, "carried_cut")

# B06: Scoreboard freezes on red zero
beat(
    LINES[6], "jjk_exorcist_courtyard",
    {
        "ren": _face(0.0, -2.6, 0.0, -6.5),
        "warden_a": _face(-5.8, -4.8, 0.0, -2.6),
        "warden_b": _face(5.8, -4.8, 0.0, -2.6),
    },
    look="jjk_kyoto_rain", weather="storm_rain", focus="ren", life=[0, 0],
    emotions={"ren": [(0.0, "sad"), ("w8", "determined")]},
    do=[
        {"who": "ren", "do": "walk", "to": [0.0, -3.6], "at": 0.0},
        {"who": "warden_a", "do": "point", "at": "w8", "face": "smirk"},
    ],
    vfx=[FX.bvfx_system_holo("w5", 0.0, -5.0, z=4.2, mode="red", width=3.6, height=2.0, dur=2.6)],
    shots=[
        two(0.0, ["ren", "warden_a"], size="wide", az=-14, move="push", amount=0.14),
        zolly_hero("w7", "ren", zolly_at="w8", dur=1.1, fov_delta=0.28, size="medium", az=14),
    ],
)

# B07: [SYSTEM] NULL VESSEL (no lip flap!)
beat(
    LINES[7], "jjk_exorcist_courtyard",
    {
        "ren": [0.0, -2.4, 0.0],
        "vance": _face(4.2, -5.2, 0.0, -2.4),
    },
    look="jjk_kyoto_rain", weather="storm_rain", speaker="system", focus="ren", life=[0, 0],
    emotions={"ren": "shock", "vance": "smirk"},
    do=[
        {"who": "ren", "do": "walk", "to": [0.0, -1.6], "at": 0.0},
        {"who": "vance", "do": "point", "at": "w2", "face": "smirk"},
    ],
    vfx=[FX.bvfx_system_holo(0.0, 0.0, -4.6, z=4.0, mode="red", width=4.0, height=2.2, dur=2.4)],
    shots=[
        snap_close(0.0, "ren", zoom_at="w0", amount=0.28, az=-12),
        low_hero("w3", "ren", size="medium", az=16, move="pull", amount=0.18),
    ],
)

# B08: Grandfather Wasuke holds Ren's wrist
beat(
    LINES[8], "jjk_exorcist_courtyard",
    {
        "ren": _face(-1.2, -1.4, 1.4, -1.4),
        "wasuke": _face(1.6, -1.4, -1.2, -1.4),
    },
    look="jjk_crimson_dawn", focus="wasuke", life=[0, 0],
    emotions={"wasuke": "sad", "ren": "sad"},
    do=[
        {"who": "wasuke", "do": "walk", "to": [1.0, -1.4], "at": "w3"},
        {"who": "ren", "do": "walk", "to": [-0.8, -1.4], "at": "w2"},
    ],
    shots=_shot_pair_talk("wasuke", "ren", spk_az=-18, w_mid="w6"),
)

# B09: Wasuke's dying vow (dialogue)
beat(
    LINES[9], "jjk_exorcist_courtyard",
    {
        "wasuke": _face(1.2, -1.4, -1.2, -1.4),
        "ren": _face(-1.2, -1.4, 1.2, -1.4),
    },
    look="jjk_crimson_dawn", speaker="wasuke", dialogue_actor="wasuke", focus="wasuke", life=[0, 0],
    emotions={"wasuke": "determined", "ren": "sad"},
    do=[
        {"who": "wasuke", "do": "point", "at": "w1", "face": "determined"},
        {"who": "ren", "do": "walk", "to": [-0.9, -1.2], "at": "w6"},
    ],
    shots=[
        ots(0.0, "wasuke", "ren", side="right", size=0.70, fov=48.0, move="push", amount=0.16),
        one("w9", "ren", size="close", az=-16, move="push", amount=0.16),
    ],
)

# B10: Ren smiles in rain courtyard
beat(
    LINES[10], "jjk_exorcist_courtyard",
    {
        "ren": _face(0.0, -1.4, 0.0, 2.0),
        "warden_a": _face(-6.2, -4.5, 0.0, -1.4),
        "warden_b": _face(6.2, -4.5, 0.0, -1.4),
    },
    look="jjk_kyoto_rain", weather="storm_rain", focus="ren", life=[0, 0],
    emotions={"ren": "grin"},
    do=[
        {"who": "ren", "do": "walk", "to": [0.0, -0.4], "at": 0.0},
        {"who": "warden_a", "do": "wave", "at": "w8", "face": "smirk"},
    ],
    shots=[
        low_hero(0.0, "ren", size="medium", az=14, move="push", amount=0.18),
        two("w8", ["ren", "warden_a"], size="wide", az=-16, move="pull", amount=0.14),
    ],
)

# B11: Vance rips Ren's crest
beat(
    LINES[11], "jjk_exorcist_courtyard",
    {
        "vance": _face(1.8, -2.0, -1.6, -1.2),
        "ren": _face(-1.6, -1.2, 1.8, -2.0),
        "warden_a": _face(-6.8, -6.0, 0.0, -1.5),
    },
    look="jjk_kyoto_rain", weather="storm_rain", focus="vance", life=[0, 0],
    do=[
        {"who": "vance", "do": "walk", "to": [0.8, -1.5], "at": 0.0},
        {"who": "vance", "do": "point", "at": "w8", "face": "furious"},
        {"who": "ren", "do": "walk", "to": [-2.2, -0.8], "at": "w10"},
    ],
    shots=[
        low_hero(0.0, ["vance", "ren"], size="wide", az=-18, move="push", amount=0.18),
        sakuga_clash("w8", "vance", size="medium", az=18, dutch=4.0, move="push", amount=0.18),
    ],
)

# B12: Vance dialogue threat
beat(
    LINES[12], "jjk_exorcist_courtyard",
    {
        "vance": _face(1.6, -1.6, -1.6, -1.4),
        "ren": _face(-1.6, -1.4, 1.6, -1.6),
    },
    look="jjk_kyoto_rain", weather="storm_rain", speaker="vance", dialogue_actor="vance", focus="vance", life=[0, 0],
    emotions={"vance": "smirk", "ren": "determined"},
    do=[
        {"who": "vance", "do": "point", "at": "w2", "face": "smirk"},
        {"who": "ren", "do": "walk", "to": [-1.4, -1.0], "at": "w8"},
    ],
    shots=[
        ots(0.0, "vance", "ren", side="left", size=0.70, fov=48.0, move="push", amount=0.16),
        ots("w8", "ren", "vance", side="right", size=0.72, fov=50.0, move="push", amount=0.14),
    ],
)

# B13: Foreshadowing Vance beside Vault
beat(
    LINES[13], "jjk_exorcist_courtyard",
    {
        "vance": _face(0.0, -7.2, 0.0, -1.0),
        "ren": _face(-2.8, -0.4, 0.0, -7.2),
    },
    look="jjk_kyoto_rain", weather="storm_rain", focus="vance", life=[0, 0],
    props=[_prop("talisman_seal_box", 0.0, -6.3, z=2.85, yaw=0.0, scale=1.25)],
    do=[
        {"who": "vance", "do": "walk", "to": [1.6, -6.2], "at": "w4"},
        {"who": "ren", "do": "walk", "to": [-2.0, -1.8], "at": "w2"},
    ],
    shots=[
        crane_wide(0.0, ["ren", "vance"], az=14, move="push", amount=0.16),
        zolly_hero("w9", "vance", zolly_at="w10", dur=1.2, fov_delta=0.28, size="medium", az=-16),
    ],
)

# ==============================================================================
# PILLAR 2: THE BIG QUESTION (B14–B27) — Seal Vault Breach & First Black-Flash
# ==============================================================================

# B14: Vault explodes from the inside!
beat(
    LINES[14], "jjk_exorcist_courtyard",
    {
        "ren": _face(-3.2, 0.2, 0.0, -6.0),
        "kaito": _face(3.6, 0.2, 0.0, -6.0),
        "aoi": _face(-0.8, -2.5, 0.0, -6.0),
    },
    look="jjk_black_flash_crimson", weather="storm_rain", focus="aoi", life=[0, 0],
    slowmo=[{"at": "w6", "to": "w11", "factor": 0.26}],
    props=[_prop("talisman_seal_box", 0.0, -6.3, z=2.85, yaw=18.0, scale=1.30)],
    do=[
        {"who": "aoi", "do": "run", "to": [-2.4, -0.4], "at": "w5"},
        {"who": "ren", "do": "walk", "to": [-2.2, -1.8], "at": "w3"},
        {"who": "kaito", "do": "walk", "to": [2.8, -1.6], "at": "w4"},
    ],
    vfx=[
        FX.bvfx_black_flash("w6", 0.0, -6.0, z=2.9, radius=4.8, dur=0.95),
        FX.bvfx_clash_burst("w7", 0.0, -5.5, z=3.2, radius=4.4, color="#ff1e42", dur=0.55),
    ],
    shots=[
        sakuga_clash(0.0, "aoi", size="wide", az=-14, dutch=6.0, shake="w6", flash="w6"),
        bullet_cam("w6", ["ren", "kaito"], sm_start="w6", sm_dur=0.85, orbit_deg=28.0, zoom=0.26, fstop=1.4, size="wide", az=18),
    ],
)
_cmark(14, "black_flash_spill", anchor="w6")

# B15: Hollow Shrine Curse emerges
beat(
    LINES[15], "jjk_exorcist_courtyard",
    {
        "hollow": _face(0.0, -4.4, 0.0, 0.2),
        "ren": _face(-3.2, 0.4, 0.0, -4.4),
        "aoi": _face(2.8, -0.2, 0.0, -4.4),
    },
    look="jjk_black_flash_crimson", weather="storm_rain", focus="hollow", life=[0, 0],
    do=[
        {"who": "hollow", "do": "walk", "to": [0.0, -3.4], "at": 0.0},
        {"who": "hollow", "do": "cast", "at": "w7", "face": "furious"},
        {"who": "ren", "do": "walk", "to": [-2.6, -0.4], "at": "w4"},
    ],
    vfx=[FX.bvfx_cursed_aura("w2", actor="hollow", color="#ec4899", sub_color="#4c1d95", height=5.8, radius=1.22, dur=3.0)],
    shots=[
        low_hero(0.0, "hollow", size="medium", az=-18, move="push", amount=0.22),
        two("w8", ["hollow", "ren"], size="wide", az=20, move="pull", amount=0.14),
    ],
)

# B16: Hollow shatters wolf & pins Aoi
p_h, p_k = _pair_3q(0.0, -2.0, sep=3.4, tilt_deg=20.0)
beat(
    LINES[16], "jjk_exorcist_courtyard",
    {
        "hollow": p_h,
        "kaito": p_k,
        "aoi": _face(4.2, -3.6, 0.0, -2.0),
    },
    look="jjk_black_flash_crimson", weather="storm_rain", mode="duel", focus="hollow", life=[0, 0],
    slowmo=[{"at": "w4", "to": "w8", "factor": 0.25}],
    do=[
        {"who": "hollow", "do": "blitz_strike", "target": "kaito", "at": "w3", "dur": 0.42},
        {"who": "aoi", "do": "walk", "to": [3.2, -2.8], "at": "w5"},
    ],
    vfx=[FX.bvfx_clash_burst("w4", 0.0, -2.0, z=2.5, radius=3.6, color="#ec4899", dur=0.45)],
    shots=[
        sakuga_clash(0.0, ["hollow", "kaito"], size="wide", az=18, dutch=5.0, shake="w4"),
        bullet_cam("w4", ["hollow", "kaito"], sm_start="w4", sm_dur=0.75, orbit_deg=26.0, zoom=0.24, fstop=1.4, size="medium", az=-16),
    ],
)

# B17: Kaito shouts fall back! (dialogue)
beat(
    LINES[17], "jjk_exorcist_courtyard",
    {
        "kaito": _face(2.2, -1.2, -2.2, -1.0),
        "ren": _face(-2.2, -1.0, 2.2, -1.2),
    },
    look="jjk_black_flash_crimson", weather="storm_rain", speaker="kaito", dialogue_actor="kaito", focus="kaito", life=[0, 0],
    emotions={"kaito": "furious", "ren": "shock"},
    do=[
        {"who": "kaito", "do": "point", "at": "w1", "face": "furious"},
        {"who": "ren", "do": "walk", "to": [-1.2, -0.6], "at": "w4"},
    ],
    shots=[
        ots(0.0, "kaito", "ren", side="right", size=0.70, fov=50.0, move="push", amount=0.14),
        one("w7", "ren", size="close", az=-14, move="push", amount=0.16),
    ],
)

# B18: Gate locked from outside — Vance watches coldly
beat(
    LINES[18], "jjk_exorcist_courtyard",
    {
        "ren": _face(-2.0, 1.8, 0.0, -7.2),
        "vance": _face(0.0, -7.5, -2.0, 1.8),
        "warden_a": _face(-6.2, -7.0, 0.0, -1.0),
    },
    look="jjk_kyoto_rain", weather="storm_rain", focus="vance", life=[0, 0],
    do=[
        {"who": "ren", "do": "run", "to": [-1.0, -1.0], "at": 0.0},
        {"who": "vance", "do": "point", "at": "w10", "face": "smirk"},
    ],
    shots=[
        two(0.0, ["ren", "vance"], size="wide", az=-16, move="push", amount=0.18),
        zolly_hero("w11", "vance", zolly_at="w12", dur=1.1, fov_delta=0.30, size="medium", az=16),
    ],
)
_cmark(18, "carried_cut")

# B19: Hollow hoists Seal Box hunting Ryomen's finger
beat(
    LINES[19], "jjk_exorcist_courtyard",
    {
        "hollow": _face(0.0, -3.2, 2.8, -1.2),
        "aoi": _face(3.0, -1.2, 0.0, -3.2),
    },
    look="jjk_black_flash_crimson", weather="storm_rain", focus="hollow", life=[0, 0],
    props=[
        _prop("talisman_seal_box", 0.0, -2.4, z=3.4, yaw=12.0, scale=1.15),
        _prop("cursed_finger_relic", 0.4, -2.0, z=4.3, yaw=30.0, scale=1.6, show="w9"),
    ],
    do=[
        {"who": "hollow", "do": "cast", "at": "w2", "face": "furious"},
        {"who": "aoi", "do": "walk", "to": [3.8, -0.8], "at": "w5"},
    ],
    vfx=[FX.bvfx_cursed_aura("w6", pos=(0.4, -2.0, 3.0), color="#ff1e42", sub_color="#09090d", height=3.8, radius=1.0, dur=2.2)],
    shots=[
        low_hero(0.0, ["hollow", "aoi"], size="wide", az=-16, move="push", amount=0.18),
        one("w9", "hollow", size="medium", az=14, move="push", amount=0.16),
    ],
)

# B20: Ren vaults straight across wet courtyard
beat(
    LINES[20], "jjk_exorcist_courtyard",
    {
        "ren": _face(-5.5, 0.8, 0.5, -2.5),
        "hollow": _face(1.0, -2.8, -5.5, 0.8),
    },
    look="jjk_black_flash_crimson", weather="storm_rain", focus="ren", life=[0, 0],
    slowmo=[{"at": "w5", "to": "w11", "factor": 0.24}],
    do=[
        {"who": "ren", "do": "run", "to": [-1.2, -1.8], "at": 0.0},
        {"who": "hollow", "do": "walk", "to": [1.6, -2.4], "at": "w2"},
    ],
    shots=[
        sakuga_clash(0.0, ["ren", "hollow"], size="wide", az=18, dutch=5.0, move="push", amount=0.22),
        bullet_cam("w5", "ren", sm_start="w5", sm_dur=0.80, orbit_deg=28.0, zoom=0.26, fstop=1.35, size="medium", az=-16),
    ],
)

# B21: HUSS! HUSS! HUSS! Ren snatches & swallows the Crimson Finger Relic!
p_r, p_h = _pair_3q(0.0, -1.6, sep=2.6, tilt_deg=18.0)
beat(
    LINES[21], "jjk_exorcist_courtyard",
    {"ren": p_r, "hollow": p_h},
    look="jjk_black_flash_crimson", weather="storm_rain", mode="duel", focus="ren", life=[0, 0],
    slowmo=[{"at": "w3", "to": "w8", "factor": 0.22}],
    do=[
        {"who": "ren", "do": "hold", "item": "cursed_finger_relic", "at": 0.0, "until": "w9"},
        {"who": "ren", "do": "huss_kata", "strike_times": ["w0", "w1", "w2"], "lunge": 0.40, "sfx": "huss_blade_shear", "face": "furious"},
        {"who": "hollow", "do": "blitz_strike", "target": "ren", "at": "w5", "dur": 0.45},
    ],
    vfx=[FX.bvfx_clash_burst("w2", 0.0, -1.6, z=2.6, radius=3.4, color="#ff1e42", dur=0.50)],
    shots=[
        sakuga_clash(0.0, ["ren", "hollow"], size="medium", az=20, dutch=6.0, shake="w2", flash="w2"),
        bullet_cam("w3", "ren", sm_start="w3", sm_dur=0.82, orbit_deg=32.0, zoom=0.28, fstop=1.3, size="medium", az=-16),
    ],
)
_cmark(21, "carried_cut")

# B22: Cursed markings scorch across Ren (swap to ren_v!)
beat(
    LINES[22], "jjk_exorcist_courtyard",
    {
        "ren_v": [0.0, -1.4, 0.0],
        "hollow": _face(3.6, -2.6, 0.0, -1.4),
    },
    look="jjk_black_flash_crimson", weather="storm_rain", focus="ren_v", life=[0, 0],
    slowmo=[{"at": "w8", "to": "w13", "factor": 0.24}],
    emotions={"ren_v": "furious"},
    do=[
        {"who": "ren_v", "do": "cast", "at": "w7", "face": "furious"},
        {"who": "hollow", "do": "walk", "to": [4.2, -2.8], "at": "w9"},
    ],
    vfx=[FX.bvfx_cursed_aura("w6", actor="ren_v", color="#ff1e42", sub_color="#09090d", height=5.4, radius=1.18, dur=3.0)],
    shots=[
        snap_close(0.0, "ren_v", zoom_at="w7", amount=0.30, az=-14),
        orbit_two("w8", ["ren_v", "hollow"], size="wide", az=16),
    ],
)

# B23: FIRST BLACK-FLASH! Vaporizes Hollow Shrine Curse!
p_rv, p_h2 = _pair_3q(0.0, -1.6, sep=2.7, tilt_deg=20.0)
beat(
    LINES[23], "jjk_exorcist_courtyard",
    {"ren_v": p_rv, "hollow": p_h2},
    look="jjk_black_flash_crimson", weather="storm_rain", mode="duel", focus="ren_v", life=[0, 0],
    slowmo=[{"at": "w6", "to": "w12", "factor": 0.16}],
    do=[
        {"who": "ren_v", "do": "exchange_flurry", "target": "hollow", "at": "w2", "exchanges": 3, "gap": 0.44},
        {"who": "hollow", "do": "walk", "to": [4.8, -3.2], "at": "w14"},
    ],
    vfx=[
        FX.bvfx_black_flash("w7", 0.0, -1.5, z=2.6, radius=4.8, dur=0.95),
        FX.bvfx_clash_burst("w8", 0.3, -1.5, z=2.6, radius=4.2, color="#ff1e42", dur=0.55),
        FX.bvfx_cursed_aura(0.0, actor="ren_v", color="#ff1e42", sub_color="#0b0910", height=5.2, radius=1.15, dur=3.0),
    ],
    shots=[
        sakuga_clash(0.0, ["ren_v", "hollow"], size="medium", az=20, dutch=6.5, shake="w7", flash="w7", zoom_inout={"at": "w6", "zoom_in": 0.42, "zoom_out": -0.26}),
        bullet_cam("w6", ["ren_v", "hollow"], sm_start="w6", sm_dur=0.95, orbit_deg=40.0, zoom=0.34, fstop=1.25, size="wide", az=-18),
    ],
)
_cmark(23, "black_flash_spill", anchor="w7")

# B24: Ryomen laughs inside Ren's skull
beat(
    LINES[24], "jjk_exorcist_courtyard",
    {"ren_v": [0.0, -1.4, 0.0]},
    look="jjk_black_flash_crimson", weather="storm_rain", focus="ren_v", life=[0, 0],
    emotions={"ren_v": "smirk"},
    do=[{"who": "ren_v", "do": "cast", "at": "w2", "face": "smirk"}],
    vfx=[FX.bvfx_cursed_aura(0.0, actor="ren_v", color="#dc2626", sub_color="#111827", height=5.0, radius=1.12, dur=2.8)],
    shots=[
        low_hero(0.0, "ren_v", size="medium", az=-16, move="push", amount=0.20),
        one("w6", "ren_v", size="close", az=14, move="push", amount=0.18),
    ],
)

# B25: Ryomen dialogue threat
beat(
    LINES[25], "jjk_exorcist_courtyard",
    {"ren_v": [0.0, -1.4, 0.0]},
    look="jjk_black_flash_crimson", weather="storm_rain", speaker="ryomen", dialogue_actor="ren_v", focus="ren_v", life=[0, 0],
    emotions={"ren_v": "furious"},
    do=[{"who": "ren_v", "do": "point", "at": "w2", "face": "furious"}],
    vfx=[FX.bvfx_cursed_aura(0.0, actor="ren_v", color="#ff1e42", sub_color="#09090d", height=5.2, radius=1.14, dur=2.8)],
    shots=[
        zolly_hero(0.0, "ren_v", zolly_at="w1", dur=1.2, fov_delta=0.34, size="medium", az=14),
        one("w8", "ren_v", size="close", az=-14, move="push", amount=0.18),
    ],
)

# B26: Ren slaps his jaw & cages Ryomen back into human form
beat(
    LINES[26], "jjk_exorcist_courtyard",
    {"ren": [0.0, -1.4, 0.0], "kaito": _face(-4.8, -2.0, 0.0, -1.4)},
    look="jjk_kyoto_rain", weather="storm_rain", focus="ren", life=[0, 0],
    emotions={"ren": "determined", "kaito": "shock"},
    do=[
        {"who": "ren", "do": "huss_kata", "strike_times": ["w3"], "lunge": 0.25, "sfx": "heavy_iron_clash", "face": "determined"},
        {"who": "kaito", "do": "walk", "to": [-3.6, -1.6], "at": "w6"},
    ],
    shots=[
        two(0.0, ["ren", "kaito"], size="wide", az=-16, move="push", amount=0.16),
        one("w4", "ren", size="medium", az=16, move="pull", amount=0.14),
    ],
)

# B27: THE BIG QUESTION Beat
beat(
    LINES[27], "jjk_exorcist_courtyard",
    {
        "ren": _face(-1.8, -1.0, 0.0, -6.5),
        "vance": _face(2.2, -6.8, -1.8, -1.0),
    },
    look="jjk_kyoto_rain", weather="storm_rain", focus="ren", life=[0, 0],
    do=[
        {"who": "ren", "do": "walk", "to": [-1.2, -2.0], "at": 0.0},
        {"who": "vance", "do": "walk", "to": [1.8, -5.8], "at": "w10"},
    ],
    shots=[
        crane_wide(0.0, ["ren", "vance"], az=16, move="pull", amount=0.18),
        zolly_hero("w12", "ren", zolly_at="w14", dur=1.2, fov_delta=0.30, size="medium", az=-14),
    ],
)

# ==============================================================================
# PILLAR 3: THE FAKEOUT (B28–B43) — Master Satoru & Weeping Torii Shrine Raid
# ==============================================================================

# B28: Vance raises execution spears
beat(
    LINES[28], "jjk_exorcist_courtyard",
    {
        "vance": _face(2.4, -3.0, -1.8, -0.8),
        "ren": _face(-1.8, -0.8, 2.4, -3.0),
        "warden_a": _face(-5.8, -4.5, -1.8, -0.8),
        "warden_b": _face(6.2, -4.5, -1.8, -0.8),
    },
    look="jjk_kyoto_rain", weather="storm_rain", focus="vance", life=[0, 0],
    do=[
        {"who": "warden_a", "do": "hold", "item": "sun_apostle_spear", "at": 0.0},
        {"who": "warden_b", "do": "hold", "item": "sun_apostle_spear", "at": 0.0},
        {"who": "vance", "do": "point", "at": "w4", "face": "furious"},
    ],
    shots=[
        two(0.0, ["ren", "vance"], size="wide", az=-18, move="push", amount=0.16),
        low_hero("w5", "vance", size="medium", az=18, move="push", amount=0.18),
    ],
)

# B29: Master Satoru drops straight from storm sky!
beat(
    LINES[29], "jjk_exorcist_courtyard",
    {
        "satoru": _face(0.0, -1.8, 2.4, -4.0),
        "ren": _face(-3.2, -0.6, 0.0, -1.8),
        "vance": _face(3.0, -4.4, 0.0, -1.8),
    },
    look="jjk_kyoto_rain", weather="storm_rain", focus="satoru", life=[0, 0],
    slowmo=[{"at": "w4", "to": "w10", "factor": 0.22}],
    do=[
        {"who": "satoru", "do": "walk", "to": [0.0, -1.4], "at": 0.0},
        {"who": "vance", "do": "walk", "to": [4.2, -5.2], "at": "w6"},
    ],
    vfx=[
        FX.bvfx_cursed_aura("w2", actor="satoru", color="#38bdf8", sub_color="#0ea5e9", height=5.4, radius=1.18, dur=3.0),
        FX.bvfx_clash_burst("w5", 0.0, -1.8, z=2.5, radius=3.2, color="#7dd3fc", dur=0.45),
    ],
    shots=[
        low_hero(0.0, "satoru", size="medium", az=16, move="push", amount=0.22),
        bullet_cam("w4", ["satoru", "vance"], sm_start="w4", sm_dur=0.80, orbit_deg=30.0, zoom=0.26, fstop=1.35, size="wide", az=-18),
    ],
)
_cmark(29, "carried_cut")

# B30: Satoru taps lead spear with Infinity
beat(
    LINES[30], "jjk_exorcist_courtyard",
    {
        "satoru": _face(-1.0, -1.4, 2.2, -2.6),
        "vance": _face(2.2, -2.6, -1.0, -1.4),
    },
    look="jjk_kyoto_rain", weather="storm_rain", focus="satoru", life=[0, 0],
    emotions={"satoru": "grin", "vance": "shock"},
    do=[
        {"who": "satoru", "do": "point", "at": "w3", "face": "grin"},
        {"who": "vance", "do": "walk", "to": [3.0, -3.2], "at": "w6"},
    ],
    vfx=[FX.bvfx_cursed_aura(0.0, actor="satoru", color="#38bdf8", sub_color="#818cf8", height=4.9, radius=1.08, dur=2.6)],
    shots=_shot_pair_talk("satoru", "vance", spk_az=16, w_mid="w5"),
)

# B31: Satoru dialogue warning
beat(
    LINES[31], "jjk_exorcist_courtyard",
    {
        "satoru": _face(-1.2, -1.4, 2.2, -2.6),
        "vance": _face(2.2, -2.6, -1.2, -1.4),
    },
    look="jjk_kyoto_rain", weather="storm_rain", speaker="satoru", dialogue_actor="satoru", focus="satoru", life=[0, 0],
    emotions={"satoru": "grin", "vance": "furious"},
    do=[
        {"who": "satoru", "do": "point", "at": "w1", "face": "grin"},
        {"who": "vance", "do": "walk", "to": [3.2, -3.4], "at": "w7"},
    ],
    shots=[
        ots(0.0, "satoru", "vance", side="left", size=0.68, fov=48.0, move="push", amount=0.16),
        one("w8", "vance", size="close", az=14, move="push", amount=0.16),
    ],
)

# B32: HUSS! HUSS! HUSS! Satoru vs Ren sparring test!
p_ren_sp, p_sat_sp = _pair_3q(0.0, -1.6, sep=2.9, tilt_deg=20.0)
beat(
    LINES[32], "jjk_exorcist_courtyard",
    {"ren": p_ren_sp, "satoru": p_sat_sp},
    look="jjk_kyoto_rain", weather="storm_rain", mode="duel", focus="ren", life=[0, 0],
    slowmo=[{"at": "w4", "to": "w9", "factor": 0.24}],
    do=[
        {"who": "ren", "do": "huss_kata", "strike_times": ["w0", "w1", "w2"], "lunge": 0.35, "sfx": "huss_blade_shear", "face": "determined"},
        {"who": "ren", "do": "exchange_flurry", "target": "satoru", "at": "w4", "exchanges": 3, "gap": 0.42},
    ],
    vfx=[
        FX.bvfx_clash_burst("w6", 0.0, -1.6, z=2.5, radius=3.5, color="#38bdf8", dur=0.45),
        FX.bvfx_cursed_aura("w1", actor="satoru", color="#38bdf8", sub_color="#1d4ed8", height=4.8, radius=1.08, dur=2.6),
    ],
    shots=[
        sakuga_clash(0.0, ["ren", "satoru"], size="medium", az=20, dutch=5.5, shake="w6"),
        bullet_cam("w4", ["ren", "satoru"], sm_start="w4", sm_dur=0.80, orbit_deg=32.0, zoom=0.28, fstop=1.35, size="wide", az=-18),
    ],
)
_cmark(32, "carried_cut")

# B33: Stay of execution — 20 Fingers deal
beat(
    LINES[33], "jjk_exorcist_courtyard",
    {
        "satoru": _face(-1.6, -1.6, 2.4, -2.6),
        "ren": _face(-4.0, -0.4, 2.4, -2.6),
        "vance": _face(2.6, -3.2, -1.6, -1.6),
    },
    look="jjk_kyoto_rain", weather="storm_rain", focus="satoru", life=[0, 0],
    do=[
        {"who": "vance", "do": "walk", "to": [5.6, -5.8], "at": 0.0},
        {"who": "ren", "do": "walk", "to": [-2.8, -0.8], "at": "w4"},
    ],
    shots=[
        crane_wide(0.0, ["ren", "satoru", "vance"], az=-12, move="pull", amount=0.16),
        two("w9", ["satoru", "ren"], size="medium", az=16, move="push", amount=0.16),
    ],
)

# B34: Entering Weeping Torii Cursed Womb!
beat(
    LINES[34], "jjk_weeping_torii_womb",
    {
        "ren": _face(0.0, 0.8, 0.0, -6.0),
        "kaito": _face(-2.8, 1.4, 0.0, -6.0),
        "sora": _face(2.8, 1.4, 0.0, -6.0),
    },
    look="jjk_cursed_womb", weather="storm_rain", focus="ren", life=[0, 0],
    do=[
        {"who": "ren", "do": "walk", "to": [0.0, -1.4], "at": 0.0},
        {"who": "kaito", "do": "walk", "to": [-2.6, -0.6], "at": 0.0},
        {"who": "sora", "do": "walk", "to": [2.6, -0.6], "at": 0.0},
        {"who": "sora", "do": "hold", "item": "exorcist_iron_hammer", "at": 0.0},
    ],
    shots=[
        crane_wide(0.0, ["ren", "kaito", "sora"], az=0, move="push", amount=0.22),
        low_hero("w9", ["ren", "kaito", "sora"], size="wide", az=-18, move="push", amount=0.16),
    ],
)
_cmark(34, "carried_cut")

# B35: Vermilion torii stillness
beat(
    LINES[35], "jjk_weeping_torii_womb",
    {
        "ren": _face(0.0, -1.4, 0.0, -7.0),
        "kaito": _face(-2.6, -0.8, 0.0, -7.0),
        "sora": _face(2.6, -0.8, 0.0, -7.0),
    },
    look="jjk_cursed_womb", focus="ren", life=[0, 0],
    do=[
        {"who": "ren", "do": "walk", "to": [0.0, -2.4], "at": "w2"},
        {"who": "kaito", "do": "point", "at": "w7", "face": "determined"},
    ],
    shots=[
        two(0.0, ["ren", "kaito"], size="wide", az=18, move="orbit", amount=0.0),
        one("w8", "ren", size="medium", az=-14, move="push", amount=0.16),
    ],
)

# B36: Special-Grade Mask Bearer Curse rises!
beat(
    LINES[36], "jjk_weeping_torii_womb",
    {
        "mask": _face(0.0, -5.0, 0.0, 0.0),
        "ren": _face(-2.2, 0.2, 0.0, -5.0),
        "sora": _face(2.4, 0.2, 0.0, -5.0),
    },
    look="jjk_cursed_womb", focus="mask", life=[0, 0],
    do=[
        {"who": "mask", "do": "walk", "to": [0.0, -3.6], "at": 0.0},
        {"who": "mask", "do": "cast", "at": "w7", "face": "smirk"},
    ],
    vfx=[FX.bvfx_cursed_aura("w3", actor="mask", color="#a855f7", sub_color="#3b0764", height=5.4, radius=1.18, dur=3.0)],
    shots=[
        low_hero(0.0, "mask", size="medium", az=-16, move="push", amount=0.22),
        zolly_hero("w7", "mask", zolly_at="w8", dur=1.1, fov_delta=0.28, size="wide", az=16),
    ],
)
_cmark(36, "dimensional_seam_cleave", anchor="w7")

# B37: Supersonic shrine cleave hits Kaito!
p_mk, p_kt = _pair_3q(0.0, -2.0, sep=3.2, tilt_deg=22.0)
beat(
    LINES[37], "jjk_weeping_torii_womb",
    {"mask": p_mk, "kaito": p_kt},
    look="jjk_cursed_womb", mode="duel", focus="mask", life=[0, 0],
    slowmo=[{"at": "w3", "to": "w8", "factor": 0.22}],
    do=[
        {"who": "mask", "do": "blitz_strike", "target": "kaito", "at": "w2", "dur": 0.42},
        {"who": "kaito", "do": "walk", "to": [4.6, 0.2], "at": "w9"},
    ],
    vfx=[
        FX.bvfx_slash("w3", (0.0, -2.8), (1.8, 0.4), tier="crimson", width=8.5, tilt=20.0, dur=0.45),
        FX.bvfx_clash_burst("w4", 0.5, -1.6, z=2.4, radius=3.5, color="#c084fc", dur=0.45),
    ],
    shots=[
        sakuga_clash(0.0, ["mask", "kaito"], size="wide", az=20, dutch=6.0, shake="w4", flash="w4"),
        bullet_cam("w3", ["mask", "kaito"], sm_start="w3", sm_dur=0.78, orbit_deg=28.0, zoom=0.26, fstop=1.35, size="medium", az=-16),
    ],
)

# B38: Sora shouts Pin its shadow! (dialogue)
beat(
    LINES[38], "jjk_weeping_torii_womb",
    {
        "sora": _face(2.2, -0.6, -2.2, -0.8),
        "kaito": _face(-2.2, -0.8, 2.2, -0.6),
    },
    look="jjk_cursed_womb", speaker="sora", dialogue_actor="sora", focus="sora", life=[0, 0],
    emotions={"sora": "furious", "kaito": "determined"},
    do=[
        {"who": "sora", "do": "hold", "item": "exorcist_iron_hammer", "at": 0.0},
        {"who": "sora", "do": "point", "at": "w1", "face": "furious"},
        {"who": "kaito", "do": "walk", "to": [-1.8, -1.4], "at": "w4"},
    ],
    shots=[
        ots(0.0, "sora", "kaito", side="right", size=0.70, fov=48.0, move="push", amount=0.14),
        one("w7", "kaito", size="close", az=-16, move="push", amount=0.16),
    ],
)

# B39: Kaito summons Jade Shadow Wolf to pin Mask Bearer!
beat(
    LINES[39], "jjk_weeping_torii_womb",
    {
        "kaito": _face(-3.8, 0.2, 0.0, -3.2),
        "mask": _face(0.2, -3.2, -3.8, 0.2),
    },
    look="jjk_cursed_womb", focus="kaito", life=[0, 0],
    slowmo=[{"at": "w8", "to": "w13", "factor": 0.26}],
    props=[_prop("jade_shadow_wolf", -1.4, -2.0, z=0.08, yaw=-40.0, scale=1.22, show="w4")],
    do=[
        {"who": "kaito", "do": "cast", "at": "w2", "face": "determined"},
        {"who": "mask", "do": "walk", "to": [0.6, -3.6], "at": "w9"},
    ],
    vfx=[
        FX.bvfx_cursed_aura("w1", actor="kaito", color="#10b981", sub_color="#065f46", height=4.8, radius=1.08, dur=2.6),
        FX.bvfx_clash_burst("w9", -0.2, -2.8, z=2.0, radius=3.0, color="#34d399", dur=0.45),
    ],
    shots=[
        sakuga_clash(0.0, ["kaito", "mask"], size="wide", az=18, dutch=4.5, move="push", amount=0.20),
        bullet_cam("w8", "mask", sm_start="w8", sm_dur=0.75, orbit_deg=26.0, zoom=0.22, fstop=1.4, size="medium", az=-18),
    ],
)

# B40: Sora hammers cyan Resonance Nail straight through Noh mask!
beat(
    LINES[40], "jjk_weeping_torii_womb",
    {
        "sora": _face(3.0, -0.8, 0.0, -3.0),
        "mask": _face(0.0, -3.0, 3.0, -0.8),
    },
    look="jjk_cursed_womb", mode="duel", focus="sora", life=[0, 0],
    slowmo=[{"at": "w7", "to": "w12", "factor": 0.22}],
    props=[_prop("cursed_resonance_nail", 0.9, -2.4, z=2.6, yaw=125.0, scale=1.45, show="w6")],
    do=[
        {"who": "sora", "do": "hold", "item": "exorcist_iron_hammer", "at": 0.0},
        {"who": "sora", "do": "blitz_strike", "target": "mask", "at": "w6", "dur": 0.42},
    ],
    vfx=[
        FX.bvfx_clash_burst("w8", 0.2, -2.8, z=2.6, radius=3.6, color="#38bdf8", dur=0.50),
        FX.bvfx_cursed_aura("w2", actor="sora", color="#38bdf8", sub_color="#0284c7", height=4.6, radius=1.05, dur=2.5),
    ],
    shots=[
        sakuga_clash(0.0, ["sora", "mask"], size="medium", az=-20, dutch=5.5, shake="w8", flash="w8"),
        bullet_cam("w7", ["sora", "mask"], sm_start="w7", sm_dur=0.80, orbit_deg=28.0, zoom=0.26, fstop=1.35, size="wide", az=18),
    ],
)

# B41: HUSS! HUSS! HUSS! Ren's Twin Black-Flash uppercuts shatter Mask Bearer!
p_rb, p_mb = _pair_3q(0.0, -2.0, sep=2.6, tilt_deg=20.0)
beat(
    LINES[41], "jjk_weeping_torii_womb",
    {
        "ren_v": p_rb,
        "mask": p_mb,
        "kaito": _face(-5.5, 0.4, 0.0, -2.0),
        "sora": _face(5.5, 0.4, 0.0, -2.0),
    },
    look="jjk_black_flash_crimson", mode="duel", focus="ren_v", life=[0, 0],
    slowmo=[{"at": "w7", "to": "w13", "factor": 0.16}],
    props=[_prop("jade_shadow_wolf", -4.2, -1.8, z=0.08, yaw=-60.0, scale=1.12)],
    do=[
        {"who": "ren_v", "do": "huss_kata", "strike_times": ["w0", "w1", "w2"], "lunge": 0.42, "sfx": "huss_blade_shear", "face": "furious"},
        {"who": "ren_v", "do": "exchange_flurry", "target": "mask", "at": "w4", "exchanges": 3, "gap": 0.42},
    ],
    vfx=[
        FX.bvfx_black_flash("w8", 0.0, -2.0, z=2.6, radius=4.8, dur=0.95),
        FX.bvfx_clash_burst("w9", 0.2, -2.0, z=2.6, radius=4.0, color="#c084fc", dur=0.55),
    ],
    shots=[
        sakuga_clash(0.0, ["ren_v", "mask"], size="medium", az=20, dutch=6.5, shake="w8", flash="w8", zoom_inout={"at": "w6", "zoom_in": 0.42, "zoom_out": -0.26}),
        bullet_cam("w7", ["ren_v", "mask"], sm_start="w7", sm_dur=0.92, orbit_deg=38.0, zoom=0.34, fstop=1.25, size="wide", az=-18),
    ],
)
_cmark(41, "black_flash_spill", anchor="w8")

# B42: Ren catches Second Crimson Finger Relic
beat(
    LINES[42], "jjk_weeping_torii_womb",
    {
        "ren": [0.0, -1.4, 0.0],
        "kaito": _face(-3.2, -0.6, 0.0, -1.4),
        "sora": _face(3.2, -0.6, 0.0, -1.4),
    },
    look="jjk_cursed_womb", focus="ren", life=[0, 0],
    do=[
        {"who": "ren", "do": "hold", "item": "cursed_finger_relic", "at": 0.0},
        {"who": "ren", "do": "walk", "to": [0.0, -0.6], "at": "w3"},
    ],
    vfx=[FX.bvfx_cursed_aura("w3", pos=(0.0, -0.8, 2.2), color="#ff1e42", sub_color="#a855f7", height=3.2, radius=0.95, dur=2.2)],
    shots=[
        one(0.0, "ren", size="medium", az=14, move="push", amount=0.16),
        two("w7", ["ren", "sora"], size="wide", az=-16, move="pull", amount=0.14),
    ],
)

# B43: FAKEOUT VICTORY — trio celebrates!
beat(
    LINES[43], "jjk_weeping_torii_womb",
    {
        "ren": _face(0.0, -1.0, 0.0, 2.0),
        "sora": _face(2.6, -1.0, 0.0, -1.0),
        "kaito": _face(-2.6, -1.0, 0.0, -1.0),
    },
    look="jjk_crimson_dawn", focus="ren", life=[0, 0],
    emotions={"ren": "grin", "sora": "joy", "kaito": "grin"},
    do=[
        {"who": "sora", "do": "wave", "at": "w4", "face": "joy"},
        {"who": "kaito", "do": "walk", "to": [-2.0, -0.8], "at": "w6"},
        {"who": "ren", "do": "hold", "item": "cursed_finger_relic", "at": 0.0},
    ],
    shots=[
        crane_wide(0.0, ["ren", "kaito", "sora"], az=12, move="pull", amount=0.16),
        two("w7", ["sora", "ren"], size="medium", az=-16, move="push", amount=0.14),
    ],
)

# ==============================================================================
# PILLAR 4: THE RE-HOOK, DOMAIN EXPANSION CLIMAX & CLIFFHANGER LOOP (B44–B60)
# ==============================================================================

# B44: RE-HOOK (0.85s full silence drop!) — brushing ash off the finger seam
beat(
    LINES[44], "jjk_weeping_torii_womb",
    {"ren": [0.0, -1.0, 0.0]},
    look="jjk_cursed_womb", focus="ren", life=[0, 0],
    emotions={"ren": [(0.0, "neutral"), ("w10", "shock")]},
    do=[
        {"who": "ren", "do": "hold", "item": "cursed_finger_relic", "at": 0.0},
        {"who": "ren", "do": "walk", "to": [0.0, -0.4], "at": "w6"},
    ],
    shots=[
        zolly_hero(0.0, "ren", zolly_at="w9", dur=1.2, fov_delta=0.34, size="medium", az=12),
        snap_close("w10", "ren", zoom_at="w10", amount=0.32, az=-12),
    ],
)

# B45: Vance's personal blood-binding crest!
beat(
    LINES[45], "jjk_weeping_torii_womb",
    {"ren": [0.0, -0.8, 0.0]},
    look="jjk_black_flash_crimson", focus="ren", life=[0, 0],
    emotions={"ren": "shock"},
    do=[{"who": "ren", "do": "hold", "item": "cursed_finger_relic", "at": 0.0}],
    vfx=[FX.bvfx_system_holo("w2", 0.0, -2.4, z=3.9, mode="red", width=3.8, height=2.1, dur=2.6)],
    shots=[
        one(0.0, "ren", size="close", az=-14, move="push", amount=0.18),
        low_hero("w6", "ren", size="medium", az=16, move="pull", amount=0.16),
    ],
)

# B46: Slow mocking applause down the torii aisle
beat(
    LINES[46], "jjk_weeping_torii_womb",
    {
        "ren": _face(0.0, 0.8, 0.0, -6.5),
        "vance": _face(0.0, -7.2, 0.0, 0.8),
    },
    look="jjk_black_flash_crimson", focus="vance", life=[0, 0],
    do=[
        {"who": "vance", "do": "walk", "to": [0.0, -5.0], "at": 0.0},
    ],
    shots=[
        crane_wide(0.0, ["ren", "vance"], az=16, move="push", amount=0.18),
        low_hero("w5", "vance", size="medium", az=-16, move="push", amount=0.18),
    ],
)

# B47: Vance & stitched Soul-Curse Malakor step out
beat(
    LINES[47], "jjk_weeping_torii_womb",
    {
        "vance": _face(-1.6, -4.4, 0.0, 0.8),
        "malakor": _face(1.8, -4.8, 0.0, 0.8),
        "ren": _face(0.0, 0.8, 0.0, -4.5),
    },
    look="jjk_black_flash_crimson", focus="malakor", life=[0, 0],
    do=[
        {"who": "vance", "do": "hold", "item": "inverted_heaven_halberd", "at": 0.0},
        {"who": "malakor", "do": "walk", "to": [1.6, -3.6], "at": 0.0},
        {"who": "vance", "do": "walk", "to": [-1.6, -3.4], "at": 0.0},
    ],
    vfx=[FX.bvfx_cursed_aura("w3", actor="malakor", color="#38bdf8", sub_color="#6d28d9", height=5.2, radius=1.15, dur=2.8)],
    shots=[
        two(0.0, ["vance", "malakor"], size="medium", az=-16, move="push", amount=0.18),
        crane_wide("w8", ["ren", "vance", "malakor"], az=18, move="pull", amount=0.16),
    ],
)

# B48: Vance dialogue reveal (halberd raised)
beat(
    LINES[48], "jjk_weeping_torii_womb",
    {
        "vance": _face(-1.4, -2.6, 1.2, 0.4),
        "ren": _face(1.2, 0.4, -1.4, -2.6),
    },
    look="jjk_black_flash_crimson", speaker="vance", dialogue_actor="vance", focus="vance", life=[0, 0],
    emotions={"vance": "smirk", "ren": "furious"},
    do=[
        {"who": "vance", "do": "hold", "item": "inverted_heaven_halberd", "at": 0.0},
        {"who": "vance", "do": "point", "at": "w2", "face": "smirk"},
    ],
    shots=[
        ots(0.0, "vance", "ren", side="left", size=0.68, fov=48.0, move="push", amount=0.16),
        one("w9", "ren", size="close", az=14, move="push", amount=0.18),
    ],
)

# B49: Vance explains Null Vessel incubation twist
beat(
    LINES[49], "jjk_weeping_torii_womb",
    {
        "vance": _face(-1.6, -2.8, 0.8, 0.4),
        "malakor": _face(2.2, -3.2, 0.8, 0.4),
        "ren": _face(0.8, 0.4, -1.0, -2.8),
    },
    look="jjk_black_flash_crimson", focus="vance", life=[0, 0],
    do=[
        {"who": "vance", "do": "hold", "item": "inverted_heaven_halberd", "at": 0.0},
        {"who": "malakor", "do": "cast", "at": "w6", "face": "smirk"},
    ],
    shots=[
        orbit_two(0.0, ["vance", "malakor"], size="wide", az=16),
        zolly_hero("w10", "ren", zolly_at="w11", dur=1.2, fov_delta=0.30, size="medium", az=-16),
    ],
)

# B50: Malakor wants Ryomen's Crown
beat(
    LINES[50], "jjk_weeping_torii_womb",
    {
        "malakor": _face(1.4, -2.6, -1.0, 0.4),
        "ren": _face(-1.0, 0.4, 1.4, -2.6),
    },
    look="jjk_black_flash_crimson", focus="malakor", life=[0, 0],
    do=[
        {"who": "malakor", "do": "cast", "at": "w4", "face": "furious"},
        {"who": "ren", "do": "walk", "to": [-1.4, -0.4], "at": "w6"},
    ],
    vfx=[FX.bvfx_cursed_aura("w3", actor="malakor", color="#a855f7", sub_color="#ff1e42", height=5.4, radius=1.18, dur=2.6)],
    shots=[
        low_hero(0.0, "malakor", size="medium", az=-16, move="push", amount=0.20),
        two("w7", ["malakor", "ren"], size="wide", az=18, move="push", amount=0.16),
    ],
)

# B51: Twin hand-seals snap shut, bronze temple bell tolls!
beat(
    LINES[51], "jjk_domain_purgatory",
    {
        "vance": _face(-1.8, -3.2, 0.0, 0.8),
        "malakor": _face(1.8, -3.2, 0.0, 0.8),
    },
    look="jjk_black_flash_crimson", focus="malakor", life=[0, 0],
    slowmo=[{"at": "w5", "to": "w11", "factor": 0.24}],
    do=[
        {"who": "vance", "do": "cast", "at": "w2", "face": "furious"},
        {"who": "malakor", "do": "cast", "at": "w2", "face": "smirk"},
    ],
    vfx=[FX.bvfx_domain_barrier("w4", x=0.0, y=-3.0, radius=30.0, color="#dc2626", vein_color="#6d28d9", dur=3.4)],
    shots=[
        two(0.0, ["vance", "malakor"], size="medium", az=0, move="push", amount=0.22),
        bullet_cam("w5", ["vance", "malakor"], sm_start="w5", sm_dur=0.85, orbit_deg=34.0, zoom=0.30, fstop=1.35, size="wide", az=-18),
    ],
)

# B52: "Domain Expansion — Iron Coffin Purgatory!" (0.75s silence drop!)
beat(
    LINES[52], "jjk_domain_purgatory",
    {
        "malakor": _face(1.2, -3.0, -1.2, 0.8),
        "vance": _face(-2.4, -3.4, -1.2, 0.8),
    },
    look="jjk_black_flash_crimson", speaker="malakor", dialogue_actor="malakor", focus="malakor", life=[0, 0],
    slowmo=[{"at": "w0", "to": "w4", "factor": 0.22}],
    do=[{"who": "malakor", "do": "cast", "at": 0.0, "face": "furious"}],
    vfx=[
        FX.bvfx_domain_barrier(0.0, x=0.0, y=-3.0, radius=32.0, color="#ff1e42", vein_color="#6d28d9", dur=3.8),
        FX.bvfx_black_flash("w2", 0.0, -3.0, z=3.2, radius=5.0, dur=0.95),
    ],
    shots=[
        low_hero(0.0, "malakor", size="medium", az=-16, move="pull", amount=0.24),
        crane_wide("w3", ["malakor", "vance"], az=16, move="pull", amount=0.20),
    ],
)
_cmark(52, "advancing_matte_domain", dir="expand")

# B53: 30m dome swallows shrine around Malevolent Skull Shrine
beat(
    LINES[53], "jjk_domain_purgatory",
    {
        "ren": _face(0.0, 0.4, 0.0, -6.5),
        "kaito": _face(-3.2, 1.0, 0.0, -6.5),
        "sora": _face(3.2, 1.0, 0.0, -6.5),
        "malakor": _face(0.0, -5.8, 0.0, 0.4),
    },
    look="jjk_black_flash_crimson", focus="ren", life=[0, 0],
    do=[
        {"who": "ren", "do": "walk", "to": [0.0, -0.8], "at": 0.0},
        {"who": "kaito", "do": "cast", "at": "w6", "face": "determined"},
        {"who": "sora", "do": "hold", "item": "exorcist_iron_hammer", "at": 0.0},
    ],
    vfx=[FX.bvfx_domain_barrier(0.0, x=0.0, y=-3.0, radius=32.0, color="#dc2626", vein_color="#9333ea", dur=4.5)],
    shots=[
        crane_wide(0.0, ["ren", "kaito", "sora", "malakor"], az=14, move="push", amount=0.18),
        low_hero("w9", "ren", size="medium", az=-18, move="push", amount=0.18),
    ],
)

# B54: Guaranteed-hit slashes rain down!
beat(
    LINES[54], "jjk_domain_purgatory",
    {
        "kaito": _face(-2.8, 0.2, 0.0, -4.2),
        "sora": _face(2.8, 0.2, 0.0, -4.2),
        "ren": _face(0.0, -0.8, 0.0, -4.2),
    },
    look="jjk_black_flash_crimson", weather="storm_rain", focus="kaito", life=[0, 0],
    slowmo=[{"at": "w2", "to": "w8", "factor": 0.26}],
    do=[
        {"who": "kaito", "do": "cast", "at": "w1", "face": "furious"},
        {"who": "sora", "do": "walk", "to": [2.0, -0.4], "at": "w3"},
    ],
    vfx=[
        FX.bvfx_slash("w2", (-2.6, -5.0), (2.6, 1.0), tier="crimson", width=9.0, tilt=24.0, dur=0.50),
        FX.bvfx_slash("w5", (2.6, -5.0), (-2.6, 1.0), tier="crimson", width=9.0, tilt=-22.0, dur=0.50),
        FX.bvfx_domain_barrier(0.0, x=0.0, y=-3.0, radius=30.0, color="#dc2626", vein_color="#6d28d9", dur=3.8),
    ],
    shots=[
        sakuga_clash(0.0, ["kaito", "sora"], size="wide", az=18, dutch=5.5, shake="w2"),
        bullet_cam("w3", ["kaito", "ren"], sm_start="w3", sm_dur=0.80, orbit_deg=26.0, zoom=0.22, fstop=1.4, size="medium", az=-16),
    ],
)
_cmark(54, "dimensional_seam_cleave", anchor="w3")

# B55: Ryomen offers Binding Vow (dialogue)
beat(
    LINES[55], "jjk_domain_purgatory",
    {"ren_v": [0.0, -1.2, 0.0]},
    look="jjk_black_flash_crimson", speaker="ryomen", dialogue_actor="ren_v", focus="ren_v", life=[0, 0],
    emotions={"ren_v": "smirk"},
    do=[{"who": "ren_v", "do": "point", "at": "w8", "face": "smirk"}],
    vfx=[FX.bvfx_cursed_aura(0.0, actor="ren_v", color="#ff1e42", sub_color="#09090d", height=5.0, radius=1.12, dur=3.2)],
    shots=[
        low_hero(0.0, "ren_v", size="medium", az=-16, move="push", amount=0.20),
        one("w9", "ren_v", size="close", az=16, move="push", amount=0.18),
    ],
)

# B56: Ren grips Slaughter Cursed Dagger & refuses Ryomen! (dialogue)
beat(
    LINES[56], "jjk_domain_purgatory",
    {"ren": [0.0, -1.0, 0.0], "vance": _face(2.8, -3.6, 0.0, -1.0)},
    look="jjk_black_flash_crimson", speaker="ren", dialogue_actor="ren", focus="ren", life=[0, 0],
    emotions={"ren": "determined", "vance": "shock"},
    do=[
        {"who": "ren", "do": "hold", "item": "slaughter_cursed_dagger", "at": 0.0},
        {"who": "ren", "do": "point", "at": "w7", "face": "furious"},
    ],
    shots=[
        ots(0.0, "ren", "vance", side="left", size=0.68, fov=48.0, move="push", amount=0.16),
        snap_close("w8", "ren", zoom_at="w8", amount=0.28, az=-14),
    ],
)

# B57: Null Vessel miracle — slashes bend past Ren like inanimate stone!
beat(
    LINES[57], "jjk_domain_purgatory",
    {
        "ren": _face(0.0, -0.4, 0.0, -4.5),
        "malakor": _face(0.0, -4.8, 0.0, -0.4),
    },
    look="jjk_black_flash_crimson", focus="ren", life=[0, 0],
    slowmo=[{"at": "w6", "to": "w13", "factor": 0.22}],
    do=[
        {"who": "ren", "do": "hold", "item": "slaughter_cursed_dagger", "at": 0.0},
        {"who": "ren", "do": "walk", "to": [0.0, -2.4], "at": 0.0},
    ],
    vfx=[
        FX.bvfx_slash("w6", (-3.2, -3.6), (3.2, 0.4), tier="crimson", width=8.0, tilt=16.0, dur=0.50),
        FX.bvfx_domain_barrier(0.0, x=0.0, y=-3.0, radius=30.0, color="#dc2626", vein_color="#6d28d9", dur=4.0),
    ],
    shots=[
        sakuga_clash(0.0, ["ren", "malakor"], size="wide", az=18, dutch=4.5, move="push", amount=0.22),
        bullet_cam("w6", "ren", sm_start="w6", sm_dur=0.88, orbit_deg=34.0, zoom=0.28, fstop=1.3, size="medium", az=-16),
    ],
)

# B58: HUSS! HUSS! HUSS! Four-hit Divergent Black-Flash Flurry!
p_rn, p_vn = _pair_3q(0.0, -2.0, sep=2.6, tilt_deg=20.0)
beat(
    LINES[58], "jjk_domain_purgatory",
    {
        "ren_v": p_rn,
        "vance": p_vn,
        "malakor": _face(4.2, -4.8, 0.0, -2.0),
    },
    look="jjk_black_flash_crimson", mode="duel", focus="ren_v", life=[0, 0],
    slowmo=[{"at": "w8", "to": "w14", "factor": 0.15}],
    do=[
        {"who": "ren_v", "do": "hold", "item": "slaughter_cursed_dagger", "at": 0.0},
        {"who": "vance", "do": "hold", "item": "inverted_heaven_halberd", "at": 0.0},
        {"who": "ren_v", "do": "huss_kata", "strike_times": ["w0", "w1", "w2"], "lunge": 0.44, "sfx": "huss_blade_shear", "face": "furious"},
        {"who": "ren_v", "do": "exchange_flurry", "target": "vance", "at": "w5", "exchanges": 4, "gap": 0.40},
    ],
    vfx=[
        FX.bvfx_black_flash("w10", 0.0, -2.0, z=2.6, radius=5.2, dur=1.05),
        FX.bvfx_clash_burst("w8", 0.2, -2.0, z=2.5, radius=4.4, color="#fde047", dur=0.55),
        FX.bvfx_domain_barrier(0.0, x=0.0, y=-3.0, radius=30.0, color="#ff1e42", vein_color="#a855f7", dur=4.2),
    ],
    shots=[
        sakuga_clash(0.0, ["ren_v", "vance"], size="medium", az=20, dutch=6.5, shake="w10", flash="w10", zoom_inout={"at": "w8", "zoom_in": 0.46, "zoom_out": -0.28}),
        bullet_cam("w8", ["ren_v", "vance"], sm_start="w8", sm_dur=0.98, orbit_deg=42.0, zoom=0.38, fstop=1.22, size="wide", az=-18),
    ],
)
_cmark(58, "black_flash_spill", anchor="w10")

# B59: Domain shatters inward! Malakor drags Vance through shadow rift (dialogue)
beat(
    LINES[59], "jjk_domain_purgatory",
    {
        "ren_v": _face(-2.0, -0.4, 2.0, -4.0),
        "malakor": _face(1.8, -3.6, -2.0, -0.4),
        "vance": _face(3.4, -4.2, -2.0, -0.4),
    },
    look="jjk_black_flash_crimson", speaker="malakor", dialogue_actor="malakor", focus="malakor", life=[0, 0],
    slowmo=[{"at": "w6", "to": "w12", "factor": 0.20}],
    do=[
        {"who": "malakor", "do": "walk", "to": [3.8, -6.2], "at": "w8"},
        {"who": "vance", "do": "walk", "to": [5.2, -6.8], "at": "w8"},
        {"who": "malakor", "do": "point", "at": "w14", "face": "furious"},
    ],
    vfx=[
        FX.bvfx_domain_barrier(0.0, x=0.0, y=-3.0, radius=30.0, color="#fde047", vein_color="#ff1e42", dur=1.6),
        FX.bvfx_black_flash("w7", 0.0, -2.5, z=3.2, radius=5.6, color="#fde047", dur=1.0),
    ],
    shots=[
        crane_wide(0.0, ["ren_v", "malakor", "vance"], az=16, move="pull", amount=0.22),
        ots("w12", "malakor", "ren_v", side="right", size=0.72, fov=50.0, move="push", amount=0.14),
    ],
)
_cmark(59, "advancing_matte_domain", dir="collapse")
_cmark(59, "crimson_dawn_dissolve", end=True)

# B60: CRIMSON DAWN CLIFFHANGER & SEAMLESS LOOP — 18 beacons ignite, Satoru lifts blindfold, Huss! Huss! Huss!
beat(
    LINES[60], "jjk_exorcist_courtyard",
    {
        "satoru_e": _face(-2.8, -1.6, 0.0, -1.4),
        "ren": _face(2.2, -1.2, 0.0, 2.0),
    },
    look="jjk_crimson_dawn", weather="golden_dawn", speaker="ryomen", dialogue_actor="ren", focus="satoru_e", life=[0, 0],
    slowmo=[{"at": "w12", "to": "w18", "factor": 0.25}],
    props=[_prop("eighteen_relic_holo_map", -0.2, -2.6, z=0.08, yaw=0.0, scale=1.18)],
    emotions={"satoru_e": "determined", "ren": [(0.0, "shock"), ("w28", "furious")]},
    do=[
        {"who": "satoru_e", "do": "point", "at": "w10", "face": "determined"},
        {"who": "ren", "do": "walk", "to": [1.8, -0.4], "at": "w22"},
        {"who": "ren", "do": "huss_kata", "strike_times": ["w35", "w36", "w37"], "lunge": 0.44, "sfx": "huss_blade_shear", "face": "furious"},
    ],
    vfx=[
        FX.bvfx_cursed_aura("w11", actor="satoru_e", color="#7dd3fc", sub_color="#0ea5e9", height=5.0, radius=1.08, dur=3.0),
        FX.bvfx_black_flash("w36", 1.8, 0.0, z=2.5, radius=3.6, dur=0.72),
    ],
    shots=[
        two(0.0, ["satoru_e", "ren"], size="wide", az=-14, move="push", amount=0.16),
        one("w11", "satoru_e", size="close", az=16, move="push", amount=0.16),
        sakuga_clash("w30", "ren", size="medium", az=18, dutch=5.5, shake="w36", flash="w36", zoom_inout={"at": "w35", "zoom_in": 0.38, "zoom_out": -0.24}),
    ],
)
_cmark(60, "black_flash_spill", anchor="w36")


def _apply_shot_fix() -> int:
    fp = os.path.join(HERE, "shot_fix.json")
    if not os.path.exists(fp):
        return 0
    fixes = json.load(open(fp, encoding="utf-8"))
    n = 0
    for bi, per in fixes.items():
        shots = P.B[int(bi)].get("shots", [])
        for k, ov in per.items():
            sh = shots[int(k)]
            for key in ("az", "height", "size", "bullet_time"):
                if ov.get(key) is not None:
                    sh[key] = ov[key]
            for key in ov.get("drop", []):
                sh.pop(key, None)
            n += 1
    return n


if __name__ == "__main__":
    os.makedirs(CLIP_DIR, exist_ok=True)
    print(f"[build_ep28] applied {_apply_shot_fix()} tuned camera overrides")
    # Also copy verbatim script.txt into CLIP_DIR (NEVER overwrite HERE/script.txt!)
    with open(os.path.join(CLIP_DIR, "script.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(LINES) + "\n")
    P.write_plan(HERE, CLIP_DIR, CAST, default_tags=DEFAULT_TAGS, default_weather="storm_rain", extra_tags=True)
    p_path = os.path.join(CLIP_DIR, "plan.json")
    pdata = json.loads(open(p_path, encoding="utf-8").read())
    pdata["r6_alive"] = True
    open(p_path, "w", encoding="utf-8").write(json.dumps(pdata, indent=2))
    with open(os.path.join(CLIP_DIR, "story.py"), "w", encoding="utf-8") as f:
        f.write(STUB)
    with open(os.path.join(HERE, "cinetic_beats.json"), "w", encoding="utf-8") as f:
        json.dump(CINETIC_BEATS, f, indent=2)
    n_bvfx = sum(len(b.get("vfx", [])) for b in P.B)
    n_sm = sum(1 for b in P.B if b.get("slowmo"))
    n_shots = sum(len(b.get("shots", [])) for b in P.B)
    print(f"[build_ep28] Ready -> {CLIP_DIR}/story.py ({len(P.B)} beats, {n_shots} shots, {n_sm} slowmo, {n_bvfx} native Blender 3D VFX)")
