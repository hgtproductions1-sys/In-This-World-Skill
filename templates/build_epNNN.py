#!/usr/bin/env python3
"""Skeleton Episode Plan Builder (v5 Standard) — copy to studio/townvid/episodes/NNN/build_epNNN.py.

Demonstrates the three core beat patterns required across a 64-beat episode:
  - Beat 0: Cold-open "Huss! Huss! Huss! In this world..." kata + bullet_cam slow-mo
  - Beat 1: Character introduction + 3D System hologram + zoom_inout punch
  - Beat 2: Mutual face-to-face Sakuga sword duel + blade_clash + hitstop + spectator facing

Expand P.B with all 64 beats matching script.md word-for-word, then run:
  .venv/bin/python townvid/episodes/NNN/build_epNNN.py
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
    low_hero,
    ots,
    sakuga_clash,
)
# Additional planlib helpers available: one, two, crane_wide, orbit_two, whip_to, fly_to, zolly_hero, snap_close

# Match CLIP from ep_config.py
CLIP_NAME = "epNNN_my_story"
CLIP_DIR = os.path.join(STUDIO, "town-story-engine", "bounce", "clips", CLIP_NAME)
STUB = """import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import plan_story  # noqa: E402
FPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))
"""

# Map beat actor IDs -> built avatar folder names under assets/avatars_classic/
CAST = {
    "seo_jin": "seo_jin",
    "seo_yeon": "seo_yeon",
    "tae_min": "tae_min",
    "kang": "guildmaster_kang",
    "kaelos": "dread_knight",
    "van_a": "kr_vanguard_a",
    "van_b": "kr_vanguard_b",
}

DEFAULT_TAGS = {
    "seo_jin": {"text": "0 MANA - NO SPONSOR", "color": "#94a3b8", "scale": 1.02},
    "seo_yeon": {"text": "A-RANK SAINTESS", "color": "#38bdf8", "scale": 1.00},
    "tae_min": {"text": "SSS - SUN APOSTLE", "color": "#fde047", "scale": 1.06},
    "kang": {"text": "SS - IRON VANGUARD", "color": "#f59e0b", "scale": 1.04},
    "kaelos": {"text": "S - ABYSS KNIGHT", "color": "#a855f7", "scale": 1.02},
    "van_a": {"text": "A-RANK VANGUARD", "color": "#93c5fd", "scale": 0.82},
    "van_b": {"text": "A-RANK SHIELD", "color": "#93c5fd", "scale": 0.82},
}


def _face(x: float, y: float, tx: float, ty: float) -> list[float]:
    """Compute [x, y, yaw_deg] facing directly toward (tx, ty) in TSE +y-forward coords."""
    return [x, y, round(math.degrees(math.atan2(-(tx - x), (ty - y))), 1)]


P.B.clear()

# Example Beat 0: Cold-Open 286-BPM "HUSS! HUSS! HUSS! In this world..." + Bullet-Time Slow-Mo
beat(
    "Huss! Huss! Huss! In this world, a glowing Constellation Rank floats in 3D above every hunter's head.",
    "kr_hunter_citadel",
    {
        "seo_jin": [0.0, -1.8, 0.0],
        "van_a": _face(-10.5, -8.5, 0.0, -1.0),
        "van_b": _face(10.5, -8.5, 0.0, -1.0),
    },
    look="kr_storm_night",
    weather="storm_rain",
    mode="kata",
    focus="seo_jin",
    life=[2, 2],
    slowmo=[{"at": "w3", "to": "w6", "factor": 0.18}],
    emotions={"seo_jin": [(0.0, "furious"), ("w4", "determined")]},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "van_a", "do": "hold", "item": "sun_apostle_spear", "at": 0.0},
        {"who": "van_b", "do": "hold", "item": "aegis_crystal_shield", "at": 0.0},
        {"who": "seo_jin", "do": "huss_kata", "strike_times": ["w0", "w1", "w2"], "lunge": 0.48, "sfx": "huss_blade_shear", "face": "furious"},
        {"who": "seo_jin", "do": "walk", "to": [0.0, 0.2], "at": "w6"},
    ],
    vfx=[
        FX.bvfx_slash("w0", (0.0, -1.5), (0.0, 3.8), tier="mortal", width=3.8, tilt=4.0, dur=0.38),
        FX.bvfx_slash("w1", (-0.4, -1.2), (2.8, 3.8), tier="mortal", width=4.0, tilt=22.0, dur=0.38),
        FX.bvfx_slash("w2", (0.3, -0.9), (-2.8, 4.2), tier="mortal", width=4.4, tilt=-24.0, dur=0.52),
    ],
    shots=[
        sakuga_clash(0.0, "seo_jin", size="medium", az=18, dutch=6.0, shake="w1", flash="w2",
                     zoom_inout={"at": "w0", "zoom_in": 0.44, "zoom_out": -0.28}),
        bullet_cam("w3", "seo_jin", sm_start="w3", sm_dur=0.90, orbit_deg=42.0, zoom=0.40,
                   bt_zoom_out=-0.28, fstop=1.22, size="wide", az=-16),
    ],
)

# Example Beat 1: Hologram Cast + Dialogue / OTS Storytelling
beat(
    "SSS-Rank Baek Tae-Min summoned a blazing Solar Judgment spear and sneered, \"Your iron stick belongs in a scrap heap!\"",
    "kr_hunter_citadel",
    {
        "tae_min": _face(0.0, -2.5, 0.0, 2.5),
        "seo_jin": _face(0.0, 2.5, 0.0, -2.5),
        "kang": _face(-6.5, -1.0, 0.0, 0.0),
    },
    look="kr_storm_night",
    weather="storm_rain",
    speaker="rival",
    dialogue_actor="tae_min",
    focus="tae_min",
    emotions={"tae_min": [(0.0, "smug"), ("w8", "grin")], "seo_jin": "determined", "kang": "determined"},
    do=[
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "tae_min", "do": "cast", "at": "w4", "face": "grin"},
        {"who": "seo_jin", "do": "guard", "at": "w6", "recoil": 0.15, "face": "determined"},
    ],
    vfx=[
        FX.bvfx_solar_judgment("w4", 0.0, -4.5, z=0.0, height=18.0, diameter=14.0, dur=2.6),
        FX.bvfx_system_holo("w5", 2.0, -1.8, z=2.55, yaw=-15.0, mode="gold", dur=2.4),
    ],
    shots=[
        low_hero(0.0, "tae_min", size="wide", az=-18, move="push", amount=0.20,
                 zoom_inout={"at": "w4", "zoom_in": 0.36, "zoom_out": -0.24}),
        ots("w8", "tae_min", over="seo_jin", side="right", size=0.72),
    ],
)

# Example Beat 2: Face-to-Face Sakuga Melee Duel (`mode="duel"`, Spectators Orientated to Midpoint)
beat(
    "Huss! My scarred greatsword met Kaelos dead center across the bridge in a storm of sparks!",
    "kr_crimson_gate_bridge",
    {
        "seo_jin": _face(0.0, 1.0, 0.0, -1.2),
        "kaelos": _face(0.0, -1.2, 0.0, 1.0),
        "seo_yeon": _face(6.5, 4.0, 0.0, -0.1),
        "kang": _face(-6.5, 4.0, 0.0, -0.1),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="duel",
    slowmo=[{"at": "w6", "to": "w11", "factor": 0.16}],
    emotions={"seo_jin": "furious", "kaelos": "evil", "seo_yeon": "worried"},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "kaelos", "do": "hold", "item": "astral_greatsword", "at": 0.0},
        {"who": "seo_yeon", "do": "hold", "item": "aegis_crystal_shield", "at": 0.0},
        {"who": "seo_jin", "do": "exchange_flurry", "target": "kaelos", "at": "w0", "exchanges": 2, "gap": 0.40},
        {"who": "seo_jin", "do": "blade_clash", "target": "kaelos", "at": "w6", "hold": 1.4, "sfx": "heavy_iron_clash"},
    ],
    vfx=[
        FX.bvfx_clash_burst("w6", 0.0, -0.1, z=2.45, radius=3.5, color="#fef08a", dur=0.42),
        FX.bvfx_aura_pillar("w5", actor="seo_jin", height=5.0, radius=0.88, color="#38bdf8", sub_color="#fde047", dur=2.6),
    ],
    shots=[
        sakuga_clash(0.0, ["seo_jin", "kaelos"], size="wide", az=70, dutch=6.0, shake="w2", flash="w6",
                     zoom_inout={"at": "w2", "zoom_in": 0.36, "zoom_out": -0.26}),
        bullet_cam("w6", ["seo_jin", "kaelos"], sm_start="w6", sm_dur=0.95, orbit_deg=40.0,
                   zoom=0.38, bt_zoom_out=-0.28, fstop=1.22, size="medium", az=-72, flash="w6"),
    ],
)


def _apply_shot_fix() -> int:
    """Apply camera overrides found by post-motion shot_tuner (`shot_fix_v5.json`)."""
    fp = os.path.join(HERE, "shot_fix_v5.json")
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
            for drop_k in ov.get("drop", []):
                sh.pop(drop_k, None)
            n += 1
    return n


if __name__ == "__main__":
    os.makedirs(CLIP_DIR, exist_ok=True)
    print(f"[build_ep] applied {_apply_shot_fix()} tuned camera overrides")
    script_text = "\n".join(b["text"] for b in P.B) + "\n"
    for dst in (os.path.join(HERE, "script.txt"), os.path.join(CLIP_DIR, "script.txt")):
        with open(dst, "w", encoding="utf-8") as f:
            f.write(script_text)
    P.write_plan(
        HERE,
        CLIP_DIR,
        CAST,
        default_tags=DEFAULT_TAGS,
        default_weather="storm_rain",
        extra_tags=True,
    )
    p_path = os.path.join(CLIP_DIR, "plan.json")
    pdata = json.loads(open(p_path, encoding="utf-8").read())
    pdata["r6_alive"] = True
    n_bvfx = sum(len(b.get("vfx", [])) for b in P.B)
    open(p_path, "w", encoding="utf-8").write(json.dumps(pdata, indent=2))
    with open(os.path.join(CLIP_DIR, "story.py"), "w", encoding="utf-8") as f:
        f.write(STUB)
    print(f"[build_ep] Ready -> {CLIP_DIR}/story.py ({len(P.B)} beats, {n_bvfx} native Blender 3D VFX)")
