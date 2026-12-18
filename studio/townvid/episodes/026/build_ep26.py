#!/usr/bin/env python3
"""Build 64-beat Viral Flagship 16:9 Korean Light Novel Fantasy Action (~8.4 min) plan.json + script.txt + story.py
for Ep026 v2: One Million Mortal Swings.

v2 Viral Upgrades:
  1. Authentic 286-BPM 'HUSS! HUSS! HUSS!' Cold-Open & Combat Kata (`strike_times=["w0", "w1", "w2"]`)
     frame-locked to rapid boxer-exhale bursts before "In this world..." drops with a trailer braaam.
  2. Zero 'Standing Still': Every spoken clause drives word-locked R6 speaking gestures, weight-shifts,
     grounded walks/dashes, continuous training drills, and multi-hit Sakuga `exchange_flurry` combat (`r6_alive.py`).
  3. Native Blender (`bpy`) Skill-Scale 3D VFX (`blender_vfx.py`) proportional to every skill:
     - 3.8m-6.5m Mortal Iron Crescent Waves + wet splash rings + 3D velocity sparks
     - 18.0m SSS Solar Judgment Celestial Spear + 14.0m counter-rotating Triple-Ring Rune Mandala
     - 28.0m Myth-Rank Crimson Severance translucent Fresnel Dome + 12 chaining 3D red lightning arcs
     - 24.0m Swirling Plasma Calamity Beam + twin helices + 6 rushing shock rings
     - 22.0m Golden-Azure Vortex + 16 full-size 3.2m 3D Orbiting Golden Sovereign Greatswords + 35.0m Sky-Splitting Dawn!
"""
from __future__ import annotations

import json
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
    fly_to,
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

CLIP_DIR = os.path.join(STUDIO, "town-story-engine", "bounce", "clips", "ep26_mortal_sovereign")
STUB = """import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import plan_story  # noqa: E402
FPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))
"""

CAST = {
    "seo_jin": "seo_jin",
    "seo_yeon": "seo_yeon",
    "tae_min": "tae_min",
    "kang": "guildmaster_kang",
    "jin_woo": "jin_woo",
    "yu_na": "yu_na",
    "vaelkor": "vaelkor_monarch",
    "kaelos": "dread_knight",
    "van_a": "kr_vanguard_a",
    "van_b": "kr_vanguard_b",
    "hunt_a": "kr_hunter_a",
    "hunt_b": "kr_hunter_b",
    "hunt_c": "kr_hunter_c",
    "cadet_a": "kr_cadet_a",
    "cadet_b": "kr_cadet_b",
    "abyss_g": "kr_abyss_guard",
}

DEFAULT_TAGS = {
    "seo_jin": {"text": "0 MANA - NO SPONSOR", "color": "#94a3b8", "scale": 1.02},
    "seo_yeon": {"text": "A-RANK SAINTESS", "color": "#38bdf8", "scale": 1.00},
    "tae_min": {"text": "SSS - SUN APOSTLE", "color": "#fde047", "scale": 1.06},
    "kang": {"text": "SS - IRON VANGUARD", "color": "#f59e0b", "scale": 1.04},
    "jin_woo": {"text": "S - STORM LANCER", "color": "#2dd4bf", "scale": 0.98},
    "yu_na": {"text": "S - STAR WEAVER", "color": "#e879f9", "scale": 0.98},
    "vaelkor": {"text": "MYTH - ABYSS MONARCH", "color": "#ef4444", "scale": 1.14},
    "kaelos": {"text": "S - ABYSS KNIGHT", "color": "#a855f7", "scale": 1.02},
    "van_a": {"text": "A-RANK VANGUARD", "color": "#93c5fd", "scale": 0.82},
    "van_b": {"text": "A-RANK SHIELD", "color": "#93c5fd", "scale": 0.82},
    "hunt_a": {"text": "B-RANK STRIKER", "color": "#6ee7b7", "scale": 0.80},
    "hunt_b": {"text": "B-RANK RANGER", "color": "#cbd5e1", "scale": 0.80},
    "hunt_c": {"text": "B-RANK MAGE", "color": "#d8b4fe", "scale": 0.80},
    "cadet_a": {"text": "C-RANK CADET", "color": "#bae6fd", "scale": 0.78},
    "cadet_b": {"text": "C-RANK CADET", "color": "#bae6fd", "scale": 0.78},
    "abyss_g": {"text": "ABYSSAL VANGUARD", "color": "#f87171", "scale": 0.84},
}


def severed_tags(extra: dict | None = None) -> dict:
    """All sponsored hunters show crimson ERROR: LINK SEVERED while Seo-Jin's mortal tag stays untouched."""
    d = {
        "seo_yeon": {"text": "ERROR: LINK SEVERED", "color": "#ef4444", "scale": 0.98},
        "tae_min": {"text": "ERROR: LINK SEVERED", "color": "#ef4444", "scale": 1.02},
        "kang": {"text": "ERROR: LINK SEVERED", "color": "#ef4444", "scale": 1.00},
        "jin_woo": {"text": "ERROR: LINK SEVERED", "color": "#ef4444", "scale": 0.96},
        "yu_na": {"text": "ERROR: LINK SEVERED", "color": "#ef4444", "scale": 0.96},
        "van_a": {"text": "LINK SEVERED", "color": "#ef4444", "scale": 0.78},
        "van_b": {"text": "LINK SEVERED", "color": "#ef4444", "scale": 0.78},
        "hunt_a": {"text": "LINK SEVERED", "color": "#ef4444", "scale": 0.76},
        "hunt_b": {"text": "LINK SEVERED", "color": "#ef4444", "scale": 0.76},
        "cadet_a": {"text": "LINK SEVERED", "color": "#ef4444", "scale": 0.74},
    }
    if extra:
        d.update(extra)
    return d


SOVEREIGN_TAG = {"text": "MORTAL SWORD SOVEREIGN", "color": "#fde047", "scale": 1.15}


def _face(x: float, y: float, tx: float, ty: float) -> list[float]:
    import math
    return [x, y, round(math.degrees(math.atan2(-(tx - x), (ty - y))), 1)]


P.B.clear()

# ==============================================================================
# COLD-OPEN HOOK (Beats 0–3): 286-BPM "HUSS! HUSS! HUSS! In this world..." in Full 3D Storm Rain
# ==============================================================================

# Beat 0: Iconic 0-5s viral starter — 3 rapid 286-BPM greatsword strikes parting rain -> bullet-time "In this world..."!
beat(
    "Huss! Huss! Huss! In this world, a glowing Constellation Rank floats in 3D above every hunter's head.",
    "kr_hunter_citadel",
    {
        "seo_jin": [0.0, -1.8, 0.0],
        "van_a": _face(-10.5, -8.5, 0.0, -1.0),
        "van_b": _face(10.5, -8.5, 0.0, -1.0),
        "hunt_a": _face(-13.5, 1.5, 0.0, -1.0),
        "hunt_b": _face(13.5, 1.5, 0.0, -1.0),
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
        {"who": "van_a", "do": "walk", "to": [-7.8, -5.8], "at": "w3"},
        {"who": "van_b", "do": "walk", "to": [7.8, -5.8], "at": "w3"},
    ],
    vfx=[
        FX.bvfx_slash("w0", (0.0, -1.5), (0.0, 3.8), tier="mortal", width=3.8, tilt=4.0, dur=0.38),
        FX.bvfx_slash("w1", (-0.4, -1.2), (2.8, 3.8), tier="mortal", width=4.0, tilt=22.0, dur=0.38),
        FX.bvfx_slash("w2", (0.3, -0.9), (-2.8, 4.2), tier="mortal", width=4.4, tilt=-24.0, dur=0.52),
    ],
    shots=[
        sakuga_clash(0.0, "seo_jin", size="medium", az=18, dutch=6.0, shake="w1", flash="w2", zoom_inout={"at": "w0", "zoom_in": 0.44, "zoom_out": -0.28}),
        bullet_cam("w3", "seo_jin", sm_start="w3", sm_dur=0.90, orbit_deg=42.0, zoom=0.40, bt_zoom_out=-0.28, fstop=1.22, size="wide", az=-16),
    ],
)

# Beat 1: World Law — Constellations sponsor chosen hunters with translucent 3D blue System windows
beat(
    "Star-god Constellations sponsor chosen hunters, and a blue System Window flashed mythical skills right into their hands.",
    "kr_hunter_citadel",
    {
        "tae_min": [0.0, -3.2, 0.0],
        "kang": _face(-5.2, -5.8, 0.0, -1.4),
        "yu_na": _face(5.0, -5.4, 0.0, -1.4),
        "jin_woo": _face(-7.8, -2.5, 0.0, -1.4),
        "van_a": _face(-11.0, -8.2, 0.0, -1.4),
        "van_b": _face(11.0, -8.2, 0.0, -1.4),
    },
    look="kr_storm_night",
    weather="storm_rain",
    focus="tae_min",
    life=[2, 4],
    emotions={"tae_min": [(0.0, "smug"), ("w7", "grin")], "yu_na": [(0.0, "neutral"), ("w9", "happy")], "kang": "determined"},
    do=[
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0, "face": "smug"},
        {"who": "kang", "do": "hold", "item": "astral_greatsword", "at": 0.0},
        {"who": "tae_min", "do": "walk", "to": [0.0, -1.4], "at": 0.05},
        {"who": "tae_min", "do": "cast", "at": "w7", "face": "grin"},
        {"who": "yu_na", "do": "cast", "at": "w9", "face": "happy"},
    ],
    vfx=[
        FX.bvfx_system_holo("w7", 1.85, -0.8, z=2.55, yaw=-18.0, mode="blue", dur=3.0),
        FX.bvfx_aura_pillar("w6", actor="tae_min", height=5.8, radius=1.43, color="#fde047", sub_color="#38bdf8", dur=3.0),
    ],
    shots=[
        low_hero(0.0, "tae_min", size="medium", az=-16, move="push", amount=0.20, punch="w7", zoom_inout={"at": "w7", "zoom_in": 0.40, "zoom_out": -0.28}),
        crane_wide("w9", ["tae_min", "kang", "yu_na"], az=12, move="pull", amount=0.16, flash="w10"),
    ],
)

# Beat 2: Han Seo-Jin's tragedy — shields cadet as mana core shatters & cold 3D '0 MANA' brand locks in
beat(
    "Three years ago my mana core shattered saving a cadet, branding cold steel letters above my head: Zero Mana, No Sponsor.",
    "kr_hunter_citadel",
    {
        "seo_jin": [-0.8, -2.2, 0.0],
        "seo_yeon": _face(4.2, -3.6, -0.8, -2.2),
        "cadet_a": _face(-2.3, -2.7, -0.8, -2.2),
        "van_a": _face(-12.0, -8.5, -0.8, -2.2),
    },
    look="kr_storm_night",
    weather="storm_rain",
    focus="seo_jin",
    emotions={"seo_jin": [(0.0, "sad"), ("w5", "pain"), ("w13", "determined")], "cadet_a": "shock", "seo_yeon": "worried"},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0, "face": "sad"},
        {"who": "seo_yeon", "do": "hold", "item": "aegis_crystal_shield", "at": 0.0, "face": "worried"},
        {"who": "cadet_a", "do": "knockback_skid", "at": "w2", "dist": 0.9, "dur": 0.34, "face": "shock"},
        {"who": "seo_jin", "do": "shield_ally", "ally": "cadet_a", "at": "w5", "tag_at": "w11", "face": "pain"},
        {"who": "seo_yeon", "do": "walk", "to": [2.2, -2.4], "at": "w9"},
    ],
    vfx=[
        FX.bvfx_clash_burst("w5", -1.4, -2.4, z=2.2, radius=3.0, color="#38bdf8", dur=0.45),
    ],
    shots=[
        two(0.0, ["seo_jin", "cadet_a"], size="medium", az=14, move="push", amount=0.18, shake="w5", zoom_inout={"at": "w5", "zoom_in": 0.42, "zoom_out": -0.24}),
        snap_close("w11", "seo_jin", zoom_at="w14", amount=0.34, az=14),
    ],
)

# Beat 3: 1,000 nights of relentless iron discipline — 999,990 swings!
beat(
    "Yet for one thousand storm-soaked nights, I swung a two-hundred-kilogram iron greatsword toward my one millionth strike!",
    "kr_hunter_citadel",
    {
        "seo_jin": [4.8, 0.8, -55.0],
        "seo_yeon": _face(0.8, -2.6, 5.4, 1.4),
        "van_a": _face(-10.5, -7.8, 5.4, 1.4),
        "van_b": _face(11.8, -7.8, 5.4, 1.4),
    },
    look="kr_storm_night",
    weather="storm_rain",
    mode="kata",
    focus="seo_jin",
    emotions={"seo_jin": [(0.0, "determined"), ("w4", "grit"), ("w13", "furious")], "seo_yeon": "worried"},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "seo_jin", "do": "huss_kata", "at": "w4", "strikes": 3, "gap": 0.44, "lunge": 0.45, "sfx": "huss_strike", "face": "furious"},
        {"who": "seo_yeon", "do": "walk", "to": [2.2, -1.6], "at": "w6"},
    ],
    vfx=[
        FX.bvfx_slash("w4", (4.8, 0.8), (8.2, 3.2), tier="mortal", width=4.0, tilt=12.0, dur=0.44),
        FX.bvfx_slash("w6", (5.2, 1.1), (8.6, 3.6), tier="mortal", width=4.2, tilt=-18.0, dur=0.44),
        FX.bvfx_clash_burst("w8", 7.0, 2.3, z=2.1, radius=3.2, color="#38bdf8"),
        FX.bvfx_slash("w9", (5.5, 1.3), (9.0, 4.0), tier="mortal", width=4.6, tilt=16.0, dur=0.48),
    ],
    shots=[
        sakuga_clash(0.0, "seo_jin", size="medium", az=-28, dutch=-5.5, shake="w7", zoom_inout={"at": "w4", "zoom_in": 0.44, "zoom_out": -0.28}),
        whip_to("w9", ["seo_jin", "seo_yeon"], size="wide", az=16, direction="left", flash="w9"),
    ],
)

# ==============================================================================
# ACT 1: THE 18-HUNTER IMPERIAL CITADEL, 18m SSS SOLAR JUDGMENT & SEO-YEON (Beats 4–16)
# ==============================================================================

# Beat 4: Massive 18-character Imperial Hunter Citadel assembly with active marching!
beat(
    "Inside the Imperial Hunter Citadel, eighteen armored vanguard knights and ranked guild masters gathered beneath the mountain storm.",
    "kr_hunter_citadel",
    {
        "kang": [0.0, -8.5, 0.0],
        "yu_na": _face(-3.6, -6.8, 0.0, -2.0),
        "jin_woo": _face(3.6, -6.8, 0.0, -2.0),
        "tae_min": _face(2.6, -1.8, 0.0, -6.2),
        "seo_yeon": _face(-2.8, -1.8, 0.0, -6.2),
        "seo_jin": _face(-6.4, 1.4, 0.0, -6.2),
        "van_a": _face(-9.8, -6.4, 0.0, -2.0),
        "van_b": _face(9.8, -6.4, 0.0, -2.0),
        "hunt_a": _face(-10.5, -1.0, 0.0, -6.2),
        "hunt_b": _face(10.5, -1.0, 0.0, -6.2),
        "hunt_c": _face(6.4, 1.6, 0.0, -6.2),
        "cadet_a": _face(-4.2, 3.2, 0.0, -6.2),
        "cadet_b": _face(4.2, 3.2, 0.0, -6.2),
    },
    look="kr_storm_night",
    weather="storm_rain",
    focus="kang",
    life=[3, 4],
    emotions={"kang": "determined", "tae_min": "smug", "seo_jin": "determined", "seo_yeon": "neutral"},
    do=[
        {"who": "kang", "do": "hold", "item": "astral_greatsword", "at": 0.0},
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0},
        {"who": "seo_yeon", "do": "hold", "item": "aegis_crystal_shield", "at": 0.0},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "kang", "do": "walk", "to": [0.0, -6.2], "at": 0.08},
        {"who": "van_a", "do": "walk", "to": [-8.2, -4.8], "at": 0.12},
        {"who": "van_b", "do": "walk", "to": [8.2, -4.8], "at": 0.12},
        {"who": "seo_jin", "do": "walk", "to": [-5.4, 0.4], "at": "w6"},
    ],
    shots=[
        crane_wide(0.0, ["seo_jin", "kang", "tae_min", "van_b"], az=16, move="pull", amount=0.20),
        two("w10", ["kang", "tae_min"], size="medium", az=-65),
    ],
)

# Beat 5: Guildmaster Kang paces the dais & warns of Dimensional Rifts
beat(
    "Guildmaster Kang planted his rune blade on the altar steps and warned, \"Dimensional tremors are spiking across the northern valley. Show your Constellation readiness!\"",
    "kr_hunter_citadel",
    {
        "kang": _face(-0.8, -6.8, 0.4, 0.0),
        "yu_na": _face(-3.8, -6.6, 0.4, -5.8),
        "jin_woo": _face(3.8, -6.6, 0.4, -5.8),
        "tae_min": _face(2.4, -1.6, 0.4, -5.8),
        "seo_yeon": _face(-2.6, -1.6, 0.4, -5.8),
        "seo_jin": _face(-6.2, 1.2, 0.4, -5.8),
        "van_a": _face(-9.0, -5.0, 0.4, -5.8),
        "van_b": _face(9.0, -5.0, 0.4, -5.8),
        "hunt_a": _face(-10.2, -0.6, 0.4, -5.8),
        "hunt_b": _face(10.2, -0.6, 0.4, -5.8),
    },
    look="kr_storm_night",
    weather="storm_rain",
    speaker="mentor",
    dialogue_actor="kang",
    focus="kang",
    life=[2, 2],
    emotions={"kang": [(0.0, "determined"), ("w12", "angry")], "tae_min": "smug"},
    do=[
        {"who": "kang", "do": "hold", "item": "astral_greatsword", "at": 0.0, "face": "determined"},
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0, "face": "smug"},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "kang", "do": "walk", "to": [0.4, -5.8], "at": 0.08},
        {"who": "kang", "do": "point", "xy": [0.0, 2.0], "at": "w11", "face": "angry"},
        {"who": "kang", "do": "slash", "at": "w19", "lunge": 0.5, "sfx": "huss_heavy"},
    ],
    vfx=[
        FX.bvfx_aura_pillar("w18", actor="kang", height=5.2, radius=1.36, color="#f59e0b", sub_color="#fde047", dur=2.2),
    ],
    shots=[
        low_hero(0.0, "kang", size="medium", az=14, move="push", amount=0.18, shout="w12"),
        crane_wide("w12", ["kang", "tae_min", "seo_yeon", "seo_jin"], az=-68, flash="w19", zoom_inout={"at": "w18", "zoom_in": 0.36, "zoom_out": -0.28}),
    ],
)

# Beat 6: Storm-Lancer Jin-Woo & Star-Weaver Yu-Na demonstrate S-Rank Constellation resonance
beat(
    "S-Rank Storm-Lancer Jin-Woo and Star-Weaver Yu-Na raised their hands as twin holographic System Windows hummed above the wet flagstones.",
    "kr_hunter_citadel",
    {
        "jin_woo": [3.0, -4.2, 12.0],
        "yu_na": [-3.0, -4.2, -12.0],
        "kang": _face(0.0, -8.2, 0.0, -3.0),
        "tae_min": _face(5.8, -0.6, 0.0, -3.0),
        "seo_jin": _face(-6.2, 0.8, 0.0, -3.0),
        "van_a": _face(-9.5, -5.2, 0.0, -3.0),
        "van_b": _face(9.5, -5.2, 0.0, -3.0),
        "cadet_a": _face(-4.5, 3.0, 0.0, -3.0),
        "cadet_b": _face(4.5, 3.0, 0.0, -3.0),
    },
    look="kr_storm_night",
    weather="storm_rain",
    focus="yu_na",
    emotions={"yu_na": [(0.0, "neutral"), ("w6", "happy")], "jin_woo": [(0.0, "determined"), ("w8", "grin")], "seo_jin": "determined"},
    do=[
        {"who": "yu_na", "do": "walk", "to": [-2.2, -3.0], "at": 0.05},
        {"who": "jin_woo", "do": "walk", "to": [2.2, -3.0], "at": 0.05},
        {"who": "yu_na", "do": "cast", "at": "w6", "face": "happy", "sfx": "kr_system_open"},
        {"who": "jin_woo", "do": "cast", "at": "w8", "face": "grin"},
        {"who": "yu_na", "do": "look", "turn": -24, "nod": 6, "at": 7.45},
        {"who": "yu_na", "do": "nod", "at": 8.0},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
    ],
    vfx=[
        FX.bvfx_system_holo("w6", -1.4, -2.1, z=2.5, yaw=14, mode="blue", dur=3.0),
        FX.bvfx_system_holo("w8", 1.4, -2.1, z=2.5, yaw=-14, mode="blue", dur=3.0),
        FX.bvfx_aura_pillar("w6", actor="yu_na", height=4.6, radius=1.18, color="#e879f9", sub_color="#38bdf8", dur=2.8),
        FX.bvfx_aura_pillar("w8", actor="jin_woo", height=4.6, radius=1.18, color="#2dd4bf", sub_color="#38bdf8", dur=2.8),
    ],
    shots=[
        two(0.0, ["yu_na", "jin_woo"], size="medium", az=10, move="push", amount=0.18, zoom_inout={"at": "w6", "zoom_in": 0.36, "zoom_out": -0.24}),
        one("w11", "seo_jin", size="close", az=-15),
    ],
)

# Beat 7: SSS-Rank Sun Apostle Baek Tae-Min activates 18m SOLAR JUDGMENT without moving a muscle!
beat(
    "Then SSS-Rank Sun Apostle Baek Tae-Min smirked and activated Solar Judgment without moving a single muscle!",
    "kr_hunter_citadel",
    {
        "tae_min": [0.0, -1.8, 0.0],
        "kang": _face(-4.8, -7.4, 0.0, -1.8),
        "seo_yeon": _face(-5.2, -1.2, 0.0, -1.8),
        "seo_jin": _face(-7.2, 1.4, 0.0, -1.8),
        "hunt_a": _face(5.8, -1.2, 0.0, -1.8),
        "hunt_b": _face(7.4, 1.2, 0.0, -1.8),
        "cadet_a": _face(-3.6, 4.2, 0.0, -1.8),
        "cadet_b": _face(3.8, 4.2, 0.0, -1.8),
    },
    look="kr_storm_night",
    weather="storm_rain",
    focus="tae_min",
    still_actors=["tae_min"],
    emotions={"tae_min": [(0.0, "smug"), ("w6", "grin")], "hunt_a": [(0.0, "neutral"), ("w8", "shock")], "seo_jin": "determined"},
    do=[
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0, "face": "smug"},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"do": "sfx", "name": "solar_pillar_blast", "at": "w6", "gain": 0.90},
        {"who": "hunt_a", "do": "shock", "at": "w8"},
        {"who": "cadet_b", "do": "vanguard_stance", "style": "cheer", "at": "w9"},
    ],
    vfx=[
        FX.bvfx_system_holo("w5", 2.0, -1.0, z=2.6, yaw=-18, mode="gold", dur=3.2),
        FX.bvfx_solar_judgment("w6", 1.4, -9.2, z=0.0, height=14.0, diameter=8.0, dur=3.6),
    ],
    shots=[
        low_hero(0.0, "tae_min", size="wide", az=-14, move="push", amount=0.22, punch="w7", flash="w6", zoom_inout={"at": "w6", "zoom_in": 0.42, "zoom_out": -0.36}),
        snap_close("w10", "tae_min", zoom_at="w11", amount=0.36, az=15),
    ],
)

# Beat 8: Tae-Min strolls up to Seo-Jin and mocks his 0-Mana tag and 'Huss' iron swings
beat(
    "Tae-Min strolled toward my training corner and scoffed, \"Still grunting Huss in the mud, Seo-Jin? One borrowed god-skill hits harder than a million mortal swings!\"",
    "kr_hunter_citadel",
    {
        "tae_min": _face(3.8, -1.8, -1.8, -0.6),
        "seo_jin": _face(-1.8, -0.6, 3.8, -1.8),
        "seo_yeon": _face(-3.8, -2.6, 0.0, -0.6),
        "kang": _face(0.0, -7.8, 0.0, -0.6),
        "hunt_a": _face(5.4, -1.8, 0.0, -0.6),
        "hunt_b": _face(6.2, 0.8, 0.0, -0.6),
        "cadet_a": _face(-5.2, 2.2, 0.0, -0.6),
    },
    look="kr_storm_night",
    weather="storm_rain",
    speaker="rival",
    dialogue_actor="tae_min",
    focus="tae_min",
    emotions={"tae_min": [(0.0, "smug"), ("w8", "grin")], "seo_jin": "determined"},
    do=[
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0, "face": "smug"},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "tae_min", "do": "walk", "to": [1.3, -0.6], "at": 0.05},
        {"who": "tae_min", "do": "point", "xy": [-1.8, -0.6], "at": "w9", "face": "grin"},
        {"who": "seo_jin", "do": "walk", "to": [-1.2, -0.6], "at": "w16"},
    ],
    shots=[
        ots(0.0, "tae_min", "seo_jin", side="right", size=0.72),
        one("w14", "seo_jin", size="close", az=18),
    ],
)

# Beat 9: Tae-Min attacks with his golden spear — rapid clash exchange -> bullet-time silent parry!
beat(
    "He flicked his golden spear to knock me into a puddle, yet my black-iron blade rose in one silent blur and parried his strike cold!",
    "kr_hunter_citadel",
    {
        "seo_jin": _face(-0.95, -0.6, 0.95, -0.6),
        "tae_min": _face(0.95, -0.6, -0.95, -0.6),
        "seo_yeon": _face(-3.8, -2.8, 0.0, -0.6),
        "kang": _face(0.0, -7.5, 0.0, -0.6),
        "jin_woo": _face(3.8, -4.8, 0.0, -0.6),
        "yu_na": _face(-3.6, -5.2, 0.0, -0.6),
        "hunt_a": _face(5.2, -1.2, 0.0, -0.6),
    },
    look="kr_storm_night",
    weather="storm_rain",
    mode="duel",
    slowmo=[{"at": "w14", "to": "w23", "factor": 0.16}],
    emotions={"seo_jin": [(0.0, "determined"), ("w15", "grit")], "tae_min": [(0.0, "smug"), ("w19", "shock")]},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0},
        {"who": "tae_min", "do": "exchange_flurry", "target": "seo_jin", "at": 0.12, "exchanges": 2, "gap": 0.42},
        {"who": "seo_jin", "do": "parry_counter", "attacker": "tae_min", "at": "w11", "delay": 0.28, "recoil": 2.2},
        {"who": "kang", "do": "shock", "at": "w15"},
    ],
    vfx=[
        FX.bvfx_clash_burst("w11", 0.0, -0.6, z=2.35, radius=3.6, color="#38bdf8"),
        FX.bvfx_slash("w14", (-0.8, -0.6), (2.4, -0.6), tier="mortal", width=4.4, tilt=15.0, dur=0.44),
    ],
    shots=[
        sakuga_clash(0.0, ["seo_jin", "tae_min"], size="medium", az=12, dutch=6.5, shake="w11", zoom_inout={"at": "w10", "zoom_in": 0.45, "zoom_out": -0.26}),
        bullet_cam("w14", ["seo_jin", "tae_min"], sm_start="w14", sm_dur=1.05, orbit_deg=44.0, zoom=0.42, bt_zoom_out=-0.28, fstop=1.22, size="medium", az=-22, flash="w15"),
    ],
)

# Beat 10: Tae-Min staggers back clutching his numb wrist — Guildmaster Kang steps forward impressed
beat(
    "Tae-Min's wrist trembled from the raw physical weight, and Guildmaster Kang's eyes narrowed at the crater under my boots.",
    "kr_hunter_citadel",
    {
        "seo_jin": _face(-1.1, -0.6, 2.4, -0.6),
        "tae_min": _face(2.4, -0.6, -1.1, -0.6),
        "kang": _face(0.0, -6.8, -1.1, -0.6),
        "jin_woo": _face(3.6, -4.8, -1.1, -0.6),
        "seo_yeon": _face(-3.6, -2.6, -1.1, -0.6),
    },
    look="kr_storm_night",
    weather="storm_rain",
    focus="tae_min",
    emotions={"tae_min": [(0.0, "shock"), ("w2", "angry")], "kang": "determined", "seo_jin": "determined"},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0, "face": "shock"},
        {"who": "kang", "do": "hold", "item": "astral_greatsword", "at": 0.0},
        {"who": "tae_min", "do": "clutch_wrist", "at": "w1", "dur": 1.8},
        {"who": "kang", "do": "walk", "to": [0.0, -5.2], "at": "w8"},
    ],
    props=[
        FX.crater_burst(0.0, -1.1, -0.6, dur=2.6, s0=0.45, s1=1.15),
    ],
    shots=[
        one(0.0, "tae_min", size="close", az=-16),
        whip_to("w9", "kang", size="medium", az=12, direction="left"),
    ],
)

# Beat 11: Tae-Min saves face with a threat and marches off with the elite raid squad
beat(
    "Flushing red, Tae-Min barked, \"Lucky reflex, porter! Stay behind the supply carts when the real raid starts,\" before marching out with his squad.",
    "kr_hunter_citadel",
    {
        "tae_min": _face(2.2, -0.6, -1.4, -0.6),
        "seo_jin": _face(-1.4, -0.6, 2.2, -0.6),
        "seo_yeon": _face(-3.4, -2.2, 0.5, -0.6),
        "hunt_a": _face(4.8, -1.2, 0.5, -0.6),
        "hunt_b": _face(5.6, 0.8, 0.5, -0.6),
    },
    look="kr_storm_night",
    weather="storm_rain",
    speaker="rival",
    dialogue_actor="tae_min",
    focus="tae_min",
    emotions={"tae_min": "furious", "seo_jin": "determined", "seo_yeon": "worried"},
    do=[
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0, "face": "furious"},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "tae_min", "do": "point", "xy": [-1.4, -0.6], "at": "w4", "face": "furious"},
        {"who": "tae_min", "do": "walk", "to": [9.5, 2.5], "at": "w14"},
        {"who": "hunt_a", "do": "walk", "to": [10.8, 1.5], "at": "w15"},
        {"who": "hunt_b", "do": "walk", "to": [11.2, 3.0], "at": "w15"},
    ],
    shots=[
        two(0.0, ["seo_jin", "tae_min"], size="medium", az=6, shout="w4"),
        one("w14", "seo_jin", size="close", az=16),
    ],
)

# Beat 12: Quiet emotional beat — childhood friend Saintess Yoo Seo-Yeon walks up in the rain
beat(
    "After the courtyard emptied into the rain, only A-Rank Saintess Yoo Seo-Yeon stayed behind beneath the flickering brazier light.",
    "kr_hunter_citadel",
    {
        "seo_jin": [-1.4, -0.4, -55.0],
        "seo_yeon": _face(3.2, -1.8, -1.4, -0.4),
        "van_a": _face(-13.5, -9.5, -0.4, -0.4),
        "van_b": _face(13.5, -9.5, -0.4, -0.4),
    },
    look="kr_storm_night",
    weather="storm_rain",
    focus="seo_yeon",
    emotions={"seo_jin": "sad", "seo_yeon": "worried"},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0, "face": "sad"},
        {"who": "seo_yeon", "do": "walk", "to": [0.6, -0.5], "at": "w3"},
        {"who": "seo_jin", "do": "turn", "yaw": -85, "at": "w9"},
        {"who": "seo_yeon", "do": "look", "turn": 22, "nod": 8, "at": 4.1},
        {"who": "seo_yeon", "do": "nod", "at": 4.7},
    ],
    shots=[
        crane_wide(0.0, ["seo_jin", "seo_yeon"], az=18, move="push", amount=0.18),
        two("w9", ["seo_jin", "seo_yeon"], size="medium", az=-8),
    ],
)

# Beat 13: Why Seo-Jin's core shattered — he shielded young Seo-Yeon!
beat(
    "She was the rookie cadet I shielded three years ago when my mana core shattered, and she had never forgotten a single scar.",
    "kr_hunter_citadel",
    {
        "seo_jin": _face(-0.85, -0.5, 0.85, -0.5),
        "seo_yeon": _face(0.85, -0.5, -0.85, -0.5),
        "van_a": _face(-13.5, -9.5, 0.0, -0.5),
    },
    look="kr_storm_night",
    weather="storm_rain",
    focus="seo_yeon",
    emotions={"seo_jin": "sad", "seo_yeon": [(0.0, "worried"), ("w8", "teary")]},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0, "face": "sad"},
        {"who": "seo_yeon", "do": "walk", "to": [0.62, -0.5], "at": 0.1},
        {"who": "seo_yeon", "do": "pose", "pose": {"torso.pitch": 12, "rarm.swing": 68, "larm.swing": 62, "head.nod": 8}, "at": "w8", "face": "teary"},
    ],
    shots=[
        ots(0.0, "seo_yeon", "seo_jin", side="left", size=0.68),
        one("w10", "seo_jin", size="close", az=16),
    ],
)

# Beat 14: Seo-Yeon gently wraps fresh white cloth around Seo-Jin's bleeding knuckles — 999,997 swings!
beat(
    "Wrapping clean linen around my bruised knuckles, Seo-Yeon whispered softly, \"Nine hundred ninety-nine thousand, nine hundred ninety-seven... I counted every night, Seo-Jin. Your sword is truly yours.\"",
    "kr_hunter_citadel",
    {
        "seo_jin": _face(-0.75, -0.5, 0.75, -0.5),
        "seo_yeon": _face(0.75, -0.5, -0.75, -0.5),
    },
    look="kr_storm_night",
    weather="storm_rain",
    speaker="heroine",
    dialogue_actor="seo_yeon",
    focus="seo_yeon",
    emotions={"seo_yeon": [(0.0, "worried"), ("w10", "teary"), ("w22", "happy")], "seo_jin": [(0.0, "sad"), ("w18", "determined")]},
    contacts=[["seo_jin", "seo_yeon", 0.0, "end"]],
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0, "face": "sad"},
        {"who": "seo_yeon", "do": "tend_hands", "ally": "seo_jin", "at": 0.05, "dur": 3.8},
    ],
    vfx=[
        FX.bvfx_aura_pillar("w14", actor="seo_yeon", height=3.4, radius=0.95, color="#38bdf8", sub_color="#bae6fd", dur=2.6),
    ],
    shots=[
        orbit_two(0.0, ["seo_jin", "seo_yeon"], size="medium", az=8),
        one("w9", "seo_jin", size="close", az=18),
        snap_close("w17", "seo_yeon", zoom_at="w22", amount=0.28, az=-14, size="close"),
    ],
)

# Beat 15: Seo-Jin steps forward testing his bandaged grip and makes his vow!
beat(
    "I flexed my bandaged hand around the scarred iron grip and answered quietly, \"Three swings left. Even without a god's blessing, I won't stand behind anyone.\"",
    "kr_hunter_citadel",
    {
        "seo_jin": _face(-0.75, -0.5, 0.78, -0.5),
        "seo_yeon": _face(0.78, -0.5, -0.75, -0.5),
    },
    look="kr_storm_night",
    weather="storm_rain",
    speaker="hero",
    dialogue_actor="seo_jin",
    focus="seo_jin",
    emotions={"seo_jin": [(0.0, "determined"), ("w15", "furious")], "seo_yeon": "happy"},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0, "face": "determined"},
        {"who": "seo_jin", "do": "clutch_wrist", "at": 0.1, "dur": 1.35},
        {"who": "seo_jin", "do": "walk", "to": [-0.4, 0.2], "at": "w7"},
        {"who": "seo_jin", "do": "slash", "at": "w15", "lunge": 0.55, "sfx": "huss_blade_shear", "face": "furious"},
    ],
    vfx=[
        FX.bvfx_slash("w15", (-0.4, 0.2), (-0.4, 3.6), tier="mortal", width=3.8, dur=0.40),
    ],
    shots=[
        one(0.0, "seo_jin", size="close", az=16, move="push", amount=0.16),
        two("w11", ["seo_jin", "seo_yeon"], size="medium", az=-10, zoom_inout={"at": "w15", "zoom_in": 0.36, "zoom_out": -0.24}),
    ],
)

# Beat 16: Sudden crimson lightning & Citadel war horns — vanguard sprints to battle stations!
beat(
    "Suddenly crimson lightning split the clouds above the outer city walls as emergency war horns echoed across every mountain peak!",
    "kr_hunter_citadel",
    {
        "seo_jin": _face(-1.0, -0.5, 1.1, -0.6),
        "seo_yeon": _face(1.1, -0.6, -1.0, -0.5),
        "van_a": _face(-11.5, -8.5, 0.0, -14.0),
        "van_b": _face(11.5, -8.5, 0.0, -14.0),
        "hunt_a": _face(-7.5, 3.5, 0.0, -14.0),
        "hunt_b": _face(7.5, 3.5, 0.0, -14.0),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="crisis",
    focus="seo_jin",
    emotions={"seo_jin": "angry", "seo_yeon": "shock"},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0, "face": "angry"},
        {"who": "seo_yeon", "do": "hold", "item": "aegis_crystal_shield", "at": 0.0, "face": "shock"},
        {"who": "seo_yeon", "do": "shock", "at": "w2"},
        {"who": "van_a", "do": "run", "to": [-7.5, -3.5], "at": "w3"},
        {"who": "van_b", "do": "run", "to": [7.5, -3.5], "at": "w3"},
        {"who": "seo_jin", "do": "run", "to": [-0.8, -3.2], "at": "w8"},
        {"who": "seo_yeon", "do": "run", "to": [1.0, -3.2], "at": "w8"},
    ],
    vfx=[
        FX.bvfx_severance_dome("w1", 0.0, -14.0, z=0.0, diameter=20.0, dur=3.4),
    ],
    shots=[
        low_hero(0.0, ["seo_jin", "seo_yeon"], size="wide", az=14, move="pull", amount=0.25, shake="w2", flash="w1", zoom_inout={"at": "w1", "zoom_in": 0.40, "zoom_out": -0.32}),
        whip_to("w9", ["seo_jin", "seo_yeon", "van_a", "van_b"], size="wide", az=145),
    ],
)

# ==============================================================================
# ACT 2: MYTH-RANK CRIMSON GATE BREAK, 28m CONSTELLATION SEVERANCE DOME & BETRAYAL (Beats 17–30)
# ==============================================================================

# Beat 17: 16-character deployment advancing onto `kr_crimson_gate_bridge` before the Myth-Rank Rift!
beat(
    "At the northern fortress bridge, a thirteen-meter Myth-Rank Crimson Gate tore open under a blood-violet eclipse!",
    "kr_crimson_gate_bridge",
    {
        "kang": _face(0.0, 0.4, 0.0, -9.8),
        "tae_min": _face(2.8, 1.0, 0.0, -9.8),
        "jin_woo": _face(-2.8, 1.0, 0.0, -9.8),
        "yu_na": _face(-4.8, 2.2, 0.0, -9.8),
        "seo_yeon": _face(4.6, 2.2, 0.0, -9.8),
        "seo_jin": _face(0.0, 5.4, 0.0, -9.8),
        "van_a": _face(-6.8, -0.4, 0.0, -9.8),
        "van_b": _face(6.8, -0.4, 0.0, -9.8),
        "hunt_a": _face(-8.6, 1.8, 0.0, -9.8),
        "hunt_b": _face(8.6, 1.8, 0.0, -9.8),
        "hunt_c": _face(-3.6, 4.2, 0.0, -9.8),
        "cadet_a": _face(-6.5, 5.2, 0.0, -9.8),
        "cadet_b": _face(6.5, 5.2, 0.0, -9.8),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="crisis",
    focus="kang",
    life=[2, 2],
    do=[
        {"who": "kang", "do": "hold", "item": "astral_greatsword", "at": 0.0, "face": "angry"},
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0, "face": "angry"},
        {"who": "seo_yeon", "do": "hold", "item": "aegis_crystal_shield", "at": 0.0},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "van_a", "do": "hold", "item": "aegis_crystal_shield", "at": 0.0},
        {"who": "van_b", "do": "hold", "item": "aegis_crystal_shield", "at": 0.0},
        {"who": "kang", "do": "walk", "to": [0.0, -1.2], "at": 0.06},
        {"who": "tae_min", "do": "walk", "to": [2.8, -0.6], "at": 0.10},
        {"who": "jin_woo", "do": "walk", "to": [-2.8, -0.6], "at": 0.10},
        {"who": "seo_jin", "do": "walk", "to": [0.0, 3.8], "at": 0.15},
    ],
    vfx=[
        FX.bvfx_severance_dome(0.0, 0.0, -15.0, z=0.0, diameter=14.0, dur=4.0),
    ],
    shots=[
        crane_wide(0.0, ["kang", "tae_min", "jin_woo", "seo_jin"], az=125, move="push", amount=0.22),
        low_hero("w8", ["kang", "tae_min", "jin_woo"], size="wide", az=-125, shake="w9"),
    ],
)

# Beat 18: Dread Knight Kaelos & Abyssal Vanguard charge out of the dimensional rift!
beat(
    "Armored Abyssal Vanguards led by S-Rank Dread Knight Kaelos marched out of the swirling rift onto the shattered bridge!",
    "kr_crimson_gate_bridge",
    {
        "kaelos": _face(-2.2, -7.8, 0.0, -0.5),
        "abyss_g": _face(2.4, -8.0, 0.0, -0.5),
        "kang": _face(0.0, -0.5, -1.8, -4.6),
        "tae_min": _face(3.0, 0.2, -1.8, -4.6),
        "jin_woo": _face(-3.0, 0.2, -1.8, -4.6),
        "seo_yeon": _face(5.2, 1.6, -1.8, -4.6),
        "seo_jin": _face(-0.4, 4.4, -1.8, -4.6),
        "van_a": _face(-6.8, -0.8, -1.8, -4.6),
        "van_b": _face(6.8, -0.8, -1.8, -4.6),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="crisis",
    focus="kaelos",
    emotions={"kaelos": "evil", "abyss_g": "evil", "kang": "angry", "seo_jin": "determined"},
    do=[
        {"who": "kaelos", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0, "face": "angry"},
        {"who": "abyss_g", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0, "face": "angry"},
        {"who": "kang", "do": "hold", "item": "astral_greatsword", "at": 0.0, "face": "angry"},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "kaelos", "do": "walk", "to": [-1.8, -4.6], "at": 0.08},
        {"who": "abyss_g", "do": "walk", "to": [2.0, -4.8], "at": 0.14},
        {"who": "kaelos", "do": "slash", "at": "w12", "lunge": 0.6, "sfx": "huss_heavy"},
    ],
    vfx=[
        FX.bvfx_aura_pillar(0.0, actor="kaelos", height=5.0, radius=1.24, color="#a855f7", sub_color="#ef4444", dur=3.5),
        FX.bvfx_slash("w12", (-1.8, -4.6), (-1.8, -1.2), tier="crimson", width=8.5, dur=0.45),
    ],
    props=[
        {"prop": "abyss_titan:reach", "name": "bridge_titan", "pos": [5.8, -8.4, 0.0], "yaw": 165, "scale": 1.55},
    ],
    shots=[
        low_hero(0.0, ["kaelos", "abyss_g"], size="wide", az=22, move="push", amount=0.22, zoom_inout={"at": "w12", "zoom_in": 0.42, "zoom_out": -0.32}),
        two("w10", ["kang", "tae_min"], size="medium", az=135, flash="w12"),
    ],
)

# Beat 19: Guildmaster Kang orders the Citadel shield wall forward & S-Ranks channel firepower!
beat(
    "Guildmaster Kang raised his greatsword and roared, \"Shield wall hold the bridge! Apostles and S-Ranks, unleash full Constellation firepower!\"",
    "kr_crimson_gate_bridge",
    {
        "kang": _face(0.0, -0.4, -2.0, -5.4),
        "tae_min": _face(2.8, 0.6, -2.0, -5.4),
        "jin_woo": _face(-2.8, 0.6, -2.0, -5.4),
        "yu_na": _face(-5.0, 1.5, -2.0, -5.4),
        "seo_yeon": _face(5.0, 1.5, -2.0, -5.4),
        "seo_jin": _face(-0.6, 4.5, -2.0, -5.4),
        "van_a": _face(-6.8, -0.6, -2.0, -5.4),
        "van_b": _face(6.8, -0.6, -2.0, -5.4),
        "kaelos": _face(-2.0, -5.4, 0.0, -0.4),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    speaker="mentor",
    dialogue_actor="kang",
    focus="kang",
    emotions={"kang": "furious", "tae_min": "grin", "yu_na": "determined"},
    do=[
        {"who": "kang", "do": "hold", "item": "astral_greatsword", "at": 0.0, "face": "furious"},
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0, "face": "grin"},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "kang", "do": "slash", "at": "w4", "lunge": 0.65, "sfx": "huss_heavy", "face": "furious"},
        {"who": "tae_min", "do": "walk", "to": [2.4, -0.4], "at": "w8"},
        {"who": "jin_woo", "do": "walk", "to": [-2.4, -0.4], "at": "w8"},
        {"who": "yu_na", "do": "cast", "at": "w12", "face": "angry", "sfx": "kr_system_open"},
    ],
    vfx=[
        FX.bvfx_system_holo("w11", -3.8, 1.2, z=2.5, yaw=12, mode="blue", dur=2.6),
        FX.bvfx_system_holo("w12", 3.6, 0.2, z=2.5, yaw=-12, mode="gold", dur=2.6),
        FX.bvfx_aura_pillar("w10", actor="kang", height=5.4, radius=1.36, color="#f59e0b", sub_color="#fde047", dur=2.6),
    ],
    shots=[
        one(0.0, "kang", size="medium", az=14, move="push", amount=0.18, shout="w7"),
        low_hero("w9", ["kang", "tae_min", "jin_woo", "yu_na"], size="wide", az=-132, zoom_inout={"at": "w10", "zoom_in": 0.36, "zoom_out": -0.26}),
    ],
)

# Beat 20: Towering Myth-Rank Abyssal Monarch Vaelkor steps through the rift!
beat(
    "Then the rift flames froze solid as towering Myth-Rank Abyssal Monarch Vaelkor stepped through carrying a jagged obsidian cleaver!",
    "kr_crimson_gate_bridge",
    {
        "vaelkor": _face(0.0, -8.2, 0.0, 0.0),
        "kaelos": _face(-3.4, -6.2, 0.0, 0.0),
        "abyss_g": _face(3.4, -6.2, 0.0, 0.0),
        "kang": _face(0.0, 0.2, 0.0, -5.2),
        "tae_min": _face(3.0, 0.8, 0.0, -5.2),
        "jin_woo": _face(-3.0, 0.8, 0.0, -5.2),
        "seo_yeon": _face(5.2, 2.0, 0.0, -5.2),
        "seo_jin": _face(-0.5, 4.8, 0.0, -5.2),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="crisis",
    focus="vaelkor",
    emotions={"vaelkor": "evil", "tae_min": [(0.0, "determined"), ("w10", "shock")], "kang": "angry"},
    do=[
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0, "face": "evil"},
        {"who": "kaelos", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "kang", "do": "hold", "item": "astral_greatsword", "at": 0.0},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "vaelkor", "do": "walk", "to": [0.0, -5.2], "at": "w4"},
        {"who": "tae_min", "do": "shock", "at": "w10"},
        {"who": "jin_woo", "do": "knockback_skid", "at": "w11", "dist": 0.8, "dur": 0.35},
    ],
    vfx=[
        FX.bvfx_aura_pillar("w4", actor="vaelkor", height=8.4, radius=1.86, color="#ef4444", sub_color="#7e22ce", dur=3.8),
    ],
    props=[
        FX.crater_burst("w8", 0.0, -5.2, dur=2.6, s0=0.45, s1=1.35),
    ],
    shots=[
        low_hero(0.0, "vaelkor", size="wide", az=18, move="push", amount=0.28, shake="w8"),
        snap_close("w11", "vaelkor", zoom_at="w12", amount=0.32, az=-18),
    ],
)

# Beat 21: Arrogant Tae-Min dashes forward to claim glory with his borrowed SSS Sun-God Spear!
beat(
    "Hungry for glory, Tae-Min lunged ahead and shouted, \"Out of my way! My Sun-God sponsor will incinerate this monster in one strike!\"",
    "kr_crimson_gate_bridge",
    {
        "tae_min": _face(2.6, 0.6, 0.0, -5.4),
        "vaelkor": _face(0.0, -5.4, 1.4, -1.4),
        "kaelos": _face(-3.4, -5.6, 1.4, -1.4),
        "kang": _face(-1.8, 0.4, 0.5, -3.5),
        "seo_yeon": _face(4.6, 1.8, 0.5, -3.5),
        "seo_jin": _face(-0.6, 4.4, 0.5, -3.5),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    speaker="rival",
    dialogue_actor="tae_min",
    focus="tae_min",
    emotions={"tae_min": "grin", "vaelkor": "evil"},
    do=[
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0, "face": "grin"},
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0, "face": "smug"},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "tae_min", "do": "dash", "to": [1.4, -1.4], "at": "w3", "dur": 0.36},
        {"who": "tae_min", "do": "cast", "at": "w11", "face": "grin"},
    ],
    vfx=[
        FX.bvfx_system_holo("w10", 2.8, -1.0, z=2.55, yaw=-15, mode="gold", dur=2.4),
        FX.bvfx_aura_pillar("w11", actor="tae_min", height=6.2, radius=1.43, color="#fde047", sub_color="#f59e0b", dur=2.4),
    ],
    shots=[
        one(0.0, "tae_min", size="medium", az=-16, move="push", amount=0.20, shout="w8"),
        two("w11", ["tae_min", "vaelkor"], size="wide", az=78),
    ],
)

# Beat 22: Vaelkor steps forward & mocks humanity's borrowed power
beat(
    "Vaelkor raised one armored gauntlet and spoke in a voice like grinding tectonic plates, \"Puppets borrowing starlight... let us cut your strings.\"",
    "kr_crimson_gate_bridge",
    {
        "vaelkor": _face(0.0, -5.4, 1.4, -1.4),
        "kaelos": _face(-3.4, -5.6, 1.4, -1.4),
        "tae_min": _face(1.4, -1.4, 0.0, -4.4),
        "kang": _face(-1.8, 0.2, 0.0, -4.4),
        "seo_jin": _face(-0.4, 4.2, 0.0, -4.4),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    speaker="villain",
    dialogue_actor="vaelkor",
    focus="vaelkor",
    emotions={"vaelkor": "evil", "tae_min": [(0.0, "determined"), ("w14", "shock")]},
    do=[
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0, "face": "evil"},
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "vaelkor", "do": "walk", "to": [0.0, -4.4], "at": 0.1},
        {"who": "vaelkor", "do": "cast", "at": "w14", "face": "furious"},
    ],
    vfx=[
        FX.bvfx_system_holo("w13", -2.0, -3.8, z=2.85, yaw=165, mode="red", width=3.8, height=2.1, dur=2.8),
        FX.bvfx_aura_pillar("w12", actor="vaelkor", height=8.0, radius=1.74, color="#dc2626", sub_color="#7e22ce", dur=2.8),
    ],
    shots=[
        low_hero(0.0, "vaelkor", size="medium", az=16, move="push", amount=0.22),
        one("w14", "tae_min", size="close", az=-14),
    ],
)

# Beat 23: 28m MYTH-RANK CONSTELLATION SEVERANCE FRESNEL DOME + Vertigo Zolly!
beat(
    "A blood-red Authority Edict erupted across the sky as Vaelkor's Constellation Severance ripped every god-sponsor link apart!",
    "kr_crimson_gate_bridge",
    {
        "vaelkor": _face(0.0, -4.6, 0.0, -0.4),
        "tae_min": _face(1.8, -0.8, 0.0, -4.6),
        "kang": _face(-1.8, -0.4, 0.0, -4.6),
        "jin_woo": _face(-4.2, 0.6, 0.0, -4.6),
        "yu_na": _face(-5.8, 1.8, 0.0, -4.6),
        "seo_yeon": _face(4.4, 1.4, 0.0, -4.6),
        "seo_jin": _face(0.0, 4.2, 0.0, -4.6),
        "van_a": _face(-7.2, -0.4, 0.0, -4.6),
        "van_b": _face(7.2, -0.4, 0.0, -4.6),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="crisis",
    focus="vaelkor",
    slowmo=[{"at": "w5", "to": "w11", "factor": 0.18}],
    emotions={"vaelkor": "evil", "tae_min": "terror", "kang": "shock", "seo_yeon": "shock"},
    tags={
        "tae_min": [
            {"at": 0.0, "text": "SSS - SUN APOSTLE", "color": "#fde047"},
            {"at": "w8", "text": "ERROR: LINK SEVERED", "color": "#ef4444", "pop": True},
        ],
        "kang": [
            {"at": 0.0, "text": "SS - IRON VANGUARD", "color": "#f59e0b"},
            {"at": "w8", "text": "ERROR: LINK SEVERED", "color": "#ef4444", "pop": True},
        ],
        "jin_woo": [
            {"at": 0.0, "text": "S - STORM LANCER", "color": "#2dd4bf"},
            {"at": "w9", "text": "ERROR: LINK SEVERED", "color": "#ef4444", "pop": True},
        ],
        "yu_na": [
            {"at": 0.0, "text": "S - STAR WEAVER", "color": "#e879f9"},
            {"at": "w9", "text": "ERROR: LINK SEVERED", "color": "#ef4444", "pop": True},
        ],
        "seo_yeon": [
            {"at": 0.0, "text": "A-RANK SAINTESS", "color": "#38bdf8"},
            {"at": "w10", "text": "ERROR: LINK SEVERED", "color": "#ef4444", "pop": True},
        ],
    },
    do=[
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "vaelkor", "do": "cast", "at": "w4", "face": "grin"},
        {"who": "tae_min", "do": "knockback_skid", "at": "w8", "dist": 1.4, "dur": 0.38, "face": "terror"},
        {"who": "kang", "do": "knockback_skid", "at": "w8", "dist": 1.2, "dur": 0.38, "face": "shock"},
        {"who": "jin_woo", "do": "shock", "at": "w9"},
        {"who": "yu_na", "do": "shock", "at": "w9"},
    ],
    vfx=[
        FX.bvfx_system_holo("w2", 0.0, -3.2, z=3.1, yaw=0.0, mode="red", width=4.2, height=2.2, dur=3.4),
        FX.bvfx_severance_dome("w5", 0.0, -4.6, z=0.0, diameter=18.0, dur=3.8),
        FX.bvfx_slash("w7", (0.0, -4.2), (0.0, 3.2), tier="crimson", width=12.0, dur=0.55),
    ],
    shots=[
        zolly_hero(0.0, "vaelkor", zolly_at="w4", dur=1.25, fov_delta=0.36, size="medium", az=18, shake="w8", flash="w5"),
        bullet_cam("w5", ["tae_min", "kang"], sm_start="w5", sm_dur=1.10, orbit_deg=40.0, zoom=0.40, bt_zoom_out=-0.30, fstop=1.24, size="wide", az=126),
    ],
)

# Beat 24: Red [SYSTEM] alert — ERROR: LINK SEVERED! Keep speaker="system" (0 human lip-sync!)
beat(
    "Crimson warning windows screamed across the bridge: \"[SYSTEM] ERROR: LINK SEVERED! ALL CONSTELLATION SKILLS LOCKED!\"",
    "kr_crimson_gate_bridge",
    {
        "tae_min": _face(1.8, -0.2, 0.0, -4.6),
        "kang": _face(-1.8, -0.1, 0.0, -4.6),
        "jin_woo": _face(-4.4, 0.8, 0.0, -4.6),
        "yu_na": _face(-5.8, 2.0, 0.0, -4.6),
        "seo_yeon": _face(4.2, 1.4, 0.0, -4.6),
        "seo_jin": _face(0.0, 4.0, 0.0, -4.6),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    speaker="system",
    mode="crisis",
    focus="tae_min",
    emotions={"tae_min": "terror", "kang": "shock", "seo_yeon": "worried", "seo_jin": "determined"},
    tags=severed_tags(),
    do=[
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0, "face": "terror"},
        {"who": "kang", "do": "hold", "item": "astral_greatsword", "at": 0.0, "face": "shock"},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "tae_min", "do": "shock", "at": "w4"},
        {"who": "kang", "do": "vanguard_stance", "style": "flinch", "at": "w6", "face": "angry"},
        {"who": "jin_woo", "do": "knockback_skid", "at": "w7", "dist": 0.9, "dur": 0.35},
    ],
    vfx=[
        FX.bvfx_system_holo("w1", 1.8, 0.5, z=2.55, yaw=-10, mode="red", width=3.4, height=1.95, dur=3.2),
        FX.bvfx_system_holo("w3", -1.8, 0.6, z=2.55, yaw=10, mode="red", width=3.4, height=1.95, dur=3.2),
    ],
    shots=[
        snap_close(0.0, "tae_min", zoom_at="w4", amount=0.32, az=-14),
        two("w7", ["kang", "jin_woo"], size="medium", az=140),
    ],
)

# Beat 25: Dread Knight Kaelos clashes & blitzes the powerless S-Ranks!
beat(
    "Stripped of borrowed god-mana, Jin-Woo and Guildmaster Kang took Kaelos's heavy cleaver head-on and skidded violently across the wet stones!",
    "kr_crimson_gate_bridge",
    {
        "kaelos": _face(-1.4, -2.4, -1.2, -0.4),
        "vaelkor": _face(1.8, -4.8, -1.3, -1.4),
        "kang": _face(-1.2, -0.4, -1.4, -2.4),
        "jin_woo": _face(-3.4, 0.2, -1.3, -1.4),
        "tae_min": _face(2.8, 0.4, -1.3, -1.4),
        "seo_yeon": _face(4.2, 1.6, -1.3, -1.4),
        "seo_jin": _face(0.0, 4.4, -1.3, -1.4),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="duel",
    slowmo=[{"at": "w10", "to": "w16", "factor": 0.16}],
    emotions={"kaelos": "evil", "kang": "pain", "jin_woo": "pain"},
    tags=severed_tags(),
    do=[
        {"who": "kaelos", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "kang", "do": "hold", "item": "astral_greatsword", "at": 0.0},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "kaelos", "do": "exchange_flurry", "target": "kang", "at": 0.10, "exchanges": 2, "gap": 0.44},
        {"who": "kaelos", "do": "blitz_strike", "target": "kang", "at": "w11", "dur": 0.26, "recoil": 2.9, "sfx": "heavy_iron_clash"},
        {"who": "jin_woo", "do": "knockback_skid", "at": "w12", "dist": 2.6, "dur": 0.44},
    ],
    vfx=[
        FX.bvfx_clash_burst("w11", -1.3, -1.0, z=2.3, radius=4.0, color="#ef4444"),
        FX.bvfx_slash("w11", (-1.6, -2.2), (-1.2, 2.0), tier="crimson", width=10.5, dur=0.50),
    ],
    props=[
        FX.crater_burst("w12", -1.2, 1.8, dur=2.0, s0=0.35, s1=1.20),
    ],
    shots=[
        sakuga_clash(0.0, ["kaelos", "kang"], size="medium", az=76, dutch=7.0, shake="w11", flash="w11"),
        bullet_cam("w10", ["kaelos", "kang"], sm_start="w10", sm_dur=1.0, orbit_deg=42.0, zoom=0.42, bt_zoom_out=-0.30, size="wide", az=-76),
    ],
)

# Beat 26: Tae-Min stumbles backward tapping his dead red System hologram in sheer terror
beat(
    "Tae-Min jabbed at the empty air in panic and cried out, \"My Solar Spear won't ignite! Without my Constellation, I'm just an ordinary human!\"",
    "kr_crimson_gate_bridge",
    {
        "tae_min": _face(2.2, 0.4, -0.2, -2.5),
        "seo_yeon": _face(4.0, 1.8, -0.2, -2.5),
        "kang": _face(-1.6, 2.2, -0.2, -2.5),
        "kaelos": _face(-1.2, -2.2, 2.0, 0.4),
        "vaelkor": _face(1.6, -4.2, 2.0, 0.4),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    speaker="rival",
    dialogue_actor="tae_min",
    mode="crisis",
    focus="tae_min",
    emotions={"tae_min": "terror", "seo_yeon": "determined"},
    tags=severed_tags(),
    do=[
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0, "face": "terror"},
        {"who": "seo_yeon", "do": "hold", "item": "aegis_crystal_shield", "at": 0.0, "face": "determined"},
        {"who": "tae_min", "do": "tap_holo_panic", "at": 0.08, "dur": 1.8},
        {"who": "tae_min", "do": "shock", "at": 2.0},
        {"who": "tae_min", "do": "backwards", "dist": 1.4, "dur": 1.1, "at": "w11"},
    ],
    vfx=[
        FX.bvfx_system_holo("w2", 2.2, -0.2, z=2.5, yaw=-8, mode="red", width=2.9, height=1.7, dur=2.6),
    ],
    shots=[
        one(0.0, "tae_min", size="close", az=-15, shout="w11"),
        two("w15", ["tae_min", "seo_yeon"], size="medium", az=145),
    ],
)

# Beat 27: Kang drops to one knee & Seo-Yeon sprints forward to plant her Aegis shield!
beat(
    "Wounded Guildmaster Kang dropped to one knee, so Seo-Yeon planted her boots in front of the fallen cadets and raised her Aegis shield!",
    "kr_crimson_gate_bridge",
    {
        "seo_yeon": _face(3.2, 1.8, 0.0, -2.6),
        "kang": _face(-1.8, 2.2, 0.0, -2.6),
        "cadet_a": _face(-3.6, 3.8, 0.0, -2.6),
        "cadet_b": _face(3.4, 3.8, 0.0, -2.6),
        "tae_min": _face(2.6, 1.6, 0.0, -2.6),
        "kaelos": _face(-0.4, -2.6, 0.2, 0.8),
        "vaelkor": _face(1.8, -4.6, 0.2, 0.8),
        "seo_jin": _face(-0.4, 5.4, 0.0, -2.6),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="crisis",
    focus="seo_yeon",
    emotions={"kang": "pain", "seo_yeon": "determined", "seo_jin": "angry"},
    tags=severed_tags(),
    do=[
        {"who": "seo_yeon", "do": "hold", "item": "aegis_crystal_shield", "at": 0.0, "face": "determined"},
        {"who": "kang", "do": "hold", "item": "astral_greatsword", "at": 0.0},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "kang", "do": "kneel", "at": "w2", "face": "pain"},
        {"who": "seo_yeon", "do": "run", "to": [0.2, 0.8], "at": "w6"},
        {"who": "seo_yeon", "do": "guard", "at": "w16", "recoil": 0.25, "face": "determined"},
    ],
    shots=[
        low_hero(0.0, "seo_yeon", size="medium", az=16, move="push", amount=0.20),
        two("w11", ["seo_yeon", "kaelos"], size="wide", az=-78),
    ],
)

# Beat 28: Betrayal — SSS Apostle Tae-Min shoves past the cadets and flees in panic!
beat(
    "Instead of helping her hold the line, SSS-Rank Tae-Min shoved past the cadets and abandoned the vanguard to save himself!",
    "kr_crimson_gate_bridge",
    {
        "tae_min": [2.4, 1.4, -145.0],
        "seo_yeon": _face(0.2, 0.8, 0.0, -2.4),
        "cadet_b": _face(3.4, 3.0, 0.0, -2.4),
        "kang": _face(-1.8, 2.6, 0.0, -2.4),
        "kaelos": _face(-0.2, -2.4, 0.2, 0.8),
        "seo_jin": _face(-0.6, 5.2, 0.0, -2.4),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="crisis",
    focus="tae_min",
    emotions={"tae_min": "terror", "seo_yeon": "angry", "seo_jin": "furious", "cadet_b": "shock"},
    tags=severed_tags(),
    do=[
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0, "face": "terror"},
        {"who": "seo_yeon", "do": "hold", "item": "aegis_crystal_shield", "at": 0.0, "face": "angry"},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0, "face": "furious"},
        {"who": "tae_min", "do": "run", "to": [7.8, 7.2], "at": "w4"},
        {"who": "cadet_b", "do": "knockback_skid", "at": "w8", "dist": 1.4, "dur": 0.36},
        {"who": "seo_jin", "do": "walk", "to": [-0.3, 3.8], "at": "w11"},
    ],
    shots=[
        one(0.0, "tae_min", size="medium", az=15, follow=True),
        whip_to("w11", "seo_yeon", size="close", az=14),
    ],
)

# Beat 29: Seo-Yeon braces her Aegis shield as Kaelos stalks closer!
beat(
    "Seo-Yeon braced her trembling arms behind the crystal shield and shouted into the storm, \"Even with zero mana left, I won't let you pass this bridge!\"",
    "kr_crimson_gate_bridge",
    {
        "seo_yeon": _face(0.0, 0.8, 0.0, -3.2),
        "kaelos": _face(0.0, -3.2, 0.0, 0.8),
        "vaelkor": _face(2.2, -4.8, 0.0, -1.2),
        "kang": _face(-2.2, 2.8, 0.0, -1.2),
        "seo_jin": _face(-0.4, 3.8, 0.0, -1.2),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    speaker="heroine",
    dialogue_actor="seo_yeon",
    focus="seo_yeon",
    emotions={"seo_yeon": [(0.0, "worried"), ("w14", "furious")], "kaelos": "evil"},
    tags=severed_tags(),
    do=[
        {"who": "seo_yeon", "do": "hold", "item": "aegis_crystal_shield", "at": 0.0, "face": "worried"},
        {"who": "kaelos", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0, "face": "evil"},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "seo_yeon", "do": "guard", "at": "w3", "recoil": 0.2, "face": "furious"},
        {"who": "kaelos", "do": "walk", "to": [0.0, -2.0], "at": "w9"},
    ],
    shots=[
        low_hero(0.0, "seo_yeon", size="close", az=-14, move="push", amount=0.18, shout="w14"),
        ots("w16", "kaelos", "seo_yeon", side="right", size=0.74),
    ],
)

# Beat 30: Dread Knight Kaelos launches a brutal downward execution cleave at Seo-Yeon!
beat(
    "Dread Knight Kaelos roared and leaped forward with a crushing two-handed abyssal cleave aimed straight at Seo-Yeon!",
    "kr_crimson_gate_bridge",
    {
        "kaelos": _face(0.0, -2.4, 0.0, 0.8),
        "seo_yeon": _face(0.0, 0.8, 0.0, -2.4),
        "vaelkor": _face(2.4, -4.8, 0.0, -0.8),
        "kang": _face(-2.4, 2.8, 0.0, -0.8),
        "seo_jin": _face(-0.2, 3.8, 0.0, -0.8),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="duel",
    slowmo=[{"at": "w6", "to": "w11", "factor": 0.16}],
    emotions={"kaelos": "evil", "seo_yeon": "shock", "seo_jin": "furious"},
    tags=severed_tags(),
    do=[
        {"who": "kaelos", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "seo_yeon", "do": "hold", "item": "aegis_crystal_shield", "at": 0.0},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "kaelos", "do": "blitz_strike", "target": "seo_yeon", "at": "w7", "dur": 0.28, "recoil": 1.6, "sfx": "heavy_iron_clash"},
        {"who": "seo_jin", "do": "run", "to": [0.0, 2.6], "at": "w10"},
    ],
    vfx=[
        FX.bvfx_slash("w6", (0.0, -2.0), (0.0, 1.2), tier="crimson", width=10.5, dur=0.46),
        FX.bvfx_clash_burst("w7", 0.0, 0.1, z=2.3, radius=4.2, color="#ef4444"),
    ],
    shots=[
        sakuga_clash(0.0, ["kaelos", "seo_yeon"], size="medium", az=74, dutch=-7.0, shake="w7", flash="w7", zoom_inout={"at": "w5", "zoom_in": 0.46, "zoom_out": -0.30}),
        snap_close("w10", "seo_jin", zoom_at="w11", amount=0.38, az=14),
    ],
)

# ==============================================================================
# ACT 3: EMOTIONAL LOW POINT & SWING #1,000,000 SOVEREIGN AWAKENING (Beats 31–40)
# ==============================================================================

# Beat 31: Emotional low point — Seo-Yeon's crystal shield cracks, dropping her to her knees as Seo-Jin strides in!
beat(
    "The impact fractured her crystal Aegis into falling shards, dropping Seo-Yeon to her knees on the rain-slick stones.",
    "kr_crimson_gate_bridge",
    {
        "seo_yeon": _face(0.2, 1.8, 0.0, -0.8),
        "kaelos": _face(0.0, -0.8, 0.2, 1.8),
        "vaelkor": _face(2.4, -4.4, 0.2, 1.8),
        "kang": _face(-2.6, 3.0, 0.0, -0.8),
        "seo_jin": _face(-0.2, 3.8, 0.0, -0.8),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="crisis",
    focus="seo_yeon",
    emotions={"seo_yeon": [(0.0, "pain"), ("w6", "cry")], "seo_jin": "furious", "kaelos": "evil"},
    tags=severed_tags(),
    do=[
        {"who": "seo_yeon", "do": "hold", "item": "aegis_crystal_shield", "at": 0.0, "until": "w2", "face": "pain"},
        {"who": "kaelos", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0, "face": "grin"},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0, "face": "furious"},
        {"who": "seo_yeon", "do": "guard", "at": 0.04, "recoil": 0.45, "face": "pain"},
        {"who": "seo_yeon", "do": "kneel", "at": "w6", "face": "cry"},
        {"who": "seo_yeon", "do": "look", "turn": -18, "nod": 16, "at": 4.1},
        {"who": "seo_jin", "do": "walk", "to": [-1.4, 2.5], "at": "w7"},
    ],
    vfx=[
        FX.bvfx_clash_burst("w2", 0.2, 1.6, z=2.1, radius=2.4, color="#38bdf8"),
    ],
    shots=[
        one(0.0, "seo_yeon", size="close", az=16, flash="w2"),
        two("w8", ["seo_yeon", "seo_jin"], size="medium", az=150, height="high"),
    ],
)

# Beat 32: Seo-Yeon pleads `[sigh] Run, Seo-Jin...` kneeling in the rain as Seo-Jin's heavy boots splash right past her!
beat(
    "Looking back through the rain, she pleaded softly, \"Run, Seo-Jin... you don't even have mana...\" just as my boots splashed past her.",
    "kr_crimson_gate_bridge",
    {
        "seo_yeon": _face(0.9, 2.0, -0.3, 2.4),
        "seo_jin": _face(-0.3, 2.4, 0.0, -0.9),
        "kaelos": _face(0.0, -0.9, 0.0, 0.78),
        "vaelkor": _face(2.2, -4.4, 0.0, 0.78),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    speaker="heroine",
    dialogue_actor="seo_yeon",
    focus="seo_yeon",
    emotions={"seo_yeon": "teary", "seo_jin": "determined"},
    tags=severed_tags(),
    do=[
        {"who": "seo_yeon", "do": "kneel", "at": 0.0, "face": "teary"},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0, "face": "determined"},
        {"who": "kaelos", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "seo_jin", "do": "walk", "to": [0.0, 0.78], "at": "w8"},
    ],
    shots=[
        one(0.0, "seo_yeon", size="close", az=-18),
        fly_to("w10", "seo_yeon", "seo_jin", size="medium", az=15),
    ],
)

# Beat 33: Seo-Jin catches Kaelos's downward execution blade in Bullet-Time with zero mana!
beat(
    "Kaelos swung down to finish her, and my scarred black-iron greatsword caught the execution blade dead in mid-air with zero mana!",
    "kr_crimson_gate_bridge",
    {
        "seo_jin": _face(0.0, 0.78, 0.0, -0.82),
        "kaelos": _face(0.0, -0.82, 0.0, 0.78),
        "seo_yeon": _face(1.4, 2.4, 0.0, 0.0),
        "kang": _face(-2.4, 3.0, 0.0, 0.0),
        "vaelkor": _face(2.2, -4.4, 0.0, 0.0),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="duel",
    slowmo=[{"at": "w8", "to": "w16", "factor": 0.15}],
    emotions={"seo_jin": "furious", "kaelos": "shock", "vaelkor": "shock", "seo_yeon": "awe"},
    tags=severed_tags(),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "kaelos", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "kaelos", "do": "exchange_flurry", "target": "seo_jin", "at": 0.08, "exchanges": 2, "gap": 0.42},
        {"who": "seo_jin", "do": "blade_clash", "target": "kaelos", "at": "w8", "hold": 1.8, "sfx": "heavy_iron_clash"},
        {"who": "vaelkor", "do": "shock", "at": "w11"},
    ],
    vfx=[
        FX.bvfx_clash_burst("w8", 0.0, 0.0, z=2.45, radius=4.6, color="#38bdf8", dur=0.45),
    ],
    props=[
        FX.crater_burst("w8", 0.0, 0.75, dur=2.2, s0=0.35, s1=1.22),
    ],
    shots=[
        sakuga_clash(0.0, ["seo_jin", "kaelos"], size="medium", az=76, dutch=7.0, shake="w8"),
        bullet_cam("w8", ["seo_jin", "kaelos"], sm_start="w8", sm_dur=1.15, orbit_deg=44.0, zoom=0.44, bt_zoom_out=-0.28, fstop=1.22, size="medium", az=-78, flash="w8"),
    ],
)

# Beat 34: Vaelkor steps forward in disbelief while Seo-Jin & Kaelos grind blades!
beat(
    "Monarch Vaelkor stared at the grey letters above my head in disbelief: \"Zero Mana, No Sponsor? Why hasn't my Severance Curse crushed your arms?!\"",
    "kr_crimson_gate_bridge",
    {
        "vaelkor": _face(1.6, -4.4, 0.0, 0.78),
        "kaelos": _face(0.0, -0.82, 0.0, 0.78),
        "seo_jin": _face(0.0, 0.78, 0.0, -0.82),
        "seo_yeon": _face(1.5, 2.4, 0.0, 0.0),
        "kang": _face(-2.4, 3.0, 0.0, 0.0),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    speaker="villain",
    dialogue_actor="vaelkor",
    focus="vaelkor",
    emotions={"vaelkor": [(0.0, "shock"), ("w12", "furious")], "seo_jin": "grit"},
    tags=severed_tags(),
    do=[
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0, "face": "shock"},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0, "face": "grit"},
        {"who": "kaelos", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "vaelkor", "do": "walk", "to": [1.4, -3.4], "at": "w2"},
        {"who": "vaelkor", "do": "point", "xy": [0.0, 0.78], "at": "w10", "face": "furious"},
        {"who": "seo_jin", "do": "blade_clash", "target": "kaelos", "at": "w4", "hold": 2.2, "sfx": "sword_clash"},
    ],
    shots=[
        snap_close(0.0, "vaelkor", zoom_at="w11", amount=0.36, az=16),
        low_hero("w14", "seo_jin", size="close", az=14, move="push", amount=0.16),
    ],
)

# Beat 35: Seo-Jin's iconic Korean Light Novel thesis line while shoving Kaelos back!
beat(
    "I locked eyes with the Monarch through the falling rain and said quietly, \"You cannot sever a god I never kneeled to. Every gram of this strength belongs to my own two hands.\"",
    "kr_crimson_gate_bridge",
    {
        "seo_jin": _face(0.0, 0.78, 0.0, -0.85),
        "kaelos": _face(0.0, -0.85, 0.0, 0.78),
        "vaelkor": _face(1.4, -3.6, 0.0, 0.78),
        "seo_yeon": _face(1.5, 2.4, 0.0, 0.0),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    speaker="hero",
    dialogue_actor="seo_jin",
    focus="seo_jin",
    emotions={"seo_jin": [(0.0, "determined"), ("w22", "angry")], "vaelkor": "evil"},
    tags=severed_tags(),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0, "face": "determined"},
        {"who": "kaelos", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "seo_jin", "do": "walk", "to": [0.0, 0.25], "at": "w10"},
        {"who": "kaelos", "do": "knockback_skid", "at": "w11", "dist": 0.7, "dur": 0.35},
    ],
    shots=[
        one(0.0, "seo_jin", size="close", az=-14, move="push", amount=0.18),
        ots("w15", "vaelkor", "seo_jin", side="right", size=0.76),
    ],
)

# Beat 36: Swing #999,998 — "HUSS!" Seo-Jin hurls Dread Knight Kaelos skidding across the bridge!
beat(
    "Huss! Swing nine hundred ninety-nine thousand, nine hundred ninety-eight hurled Dread Knight Kaelos skidding across the bridge!",
    "kr_crimson_gate_bridge",
    {
        "seo_jin": _face(0.0, 0.65, 0.0, -0.90),
        "kaelos": _face(0.0, -0.90, 0.0, 0.65),
        "abyss_g": _face(2.4, -2.4, 0.0, 0.65),
        "seo_yeon": _face(1.6, 2.5, 0.0, 0.0),
        "kang": _face(-2.4, 2.8, 0.0, 0.0),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="duel",
    slowmo=[{"at": "w0", "to": "w6", "factor": 0.18}],
    emotions={"seo_jin": "furious", "kaelos": "pain", "abyss_g": "shock", "seo_yeon": "awe"},
    tags=severed_tags(),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "kaelos", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "seo_jin", "do": "parry_counter", "attacker": "kaelos", "at": "w0", "delay": 0.18, "recoil": 3.4},
        {"who": "seo_jin", "do": "exchange_flurry", "target": "abyss_g", "at": "w7", "exchanges": 2, "gap": 0.45},
        {"who": "seo_yeon", "do": "shock", "at": "w8"},
        {"who": "abyss_g", "do": "vanguard_stance", "at": 5.15, "face": "angry"},
    ],
    vfx=[
        FX.bvfx_slash("w0", (0.0, 0.5), (0.0, -3.8), tier="mortal", width=6.5, dur=0.48),
        FX.bvfx_clash_burst("w0", 0.0, -0.1, z=2.4, radius=4.2, color="#38bdf8"),
    ],
    shots=[
        sakuga_clash(0.0, ["seo_jin", "kaelos"], size="medium", az=-76, dutch=6.5, shake="w1", flash="w0", zoom_inout={"at": "w2", "zoom_in": 0.45, "zoom_out": -0.32}),
        whip_to("w9", ["seo_yeon", "kang"], size="medium", az=135),
    ],
)

# Beat 37: Swing #999,999 — "HUSS!" Golden fissures blaze along the black-iron greatsword!
beat(
    "Huss! Swing nine hundred ninety-nine thousand, nine hundred ninety-nine split the Abyssal Guard's shield as golden fractures blazed along my iron blade!",
    "kr_crimson_gate_bridge",
    {
        "seo_jin": _face(0.4, 0.1, 1.5, -1.3),
        "abyss_g": _face(1.5, -1.3, 0.4, 0.1),
        "kaelos": _face(-0.4, -3.8, 0.4, 0.1),
        "vaelkor": _face(0.0, -5.6, 0.4, 0.1),
        "seo_yeon": _face(1.6, 2.6, 0.8, -0.5),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="duel",
    emotions={"seo_jin": "furious", "abyss_g": "shock", "seo_yeon": "awe"},
    tags=severed_tags(),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "abyss_g", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "seo_jin", "do": "blitz_strike", "target": "abyss_g", "at": "w0+0.12", "dur": 0.22, "recoil": 3.4, "sfx": "huss_heavy"},
        {"who": "seo_jin", "do": "walk", "to": [0.0, -0.3], "at": "w10"},
    ],
    vfx=[
        FX.bvfx_slash("w0", (0.4, 0.1), (2.8, -3.6), tier="sovereign", width=11.5, tilt=18.0, dur=0.52),
        FX.bvfx_clash_burst("w0+0.12", 1.1, -0.7, z=2.3, radius=4.5, color="#fde047"),
        FX.bvfx_aura_pillar("w9", actor="seo_jin", height=6.6, radius=1.43, color="#fde047", sub_color="#38bdf8", dur=2.6),
    ],
    shots=[
        sakuga_clash(0.0, ["seo_jin", "abyss_g"], size="medium", az=22, dutch=-6.5, shake="w1", flash="w0", zoom_inout={"at": "w0+0.12", "zoom_in": 0.48, "zoom_out": -0.34}),
        whip_to("w11", "seo_jin", size="close", az=-15),
    ],
)

# Beat 38: SWING #1,000,000 — "HUSS!" Black-iron shell explodes into Sovereign Hwandudaedo in Bullet-Time!
beat(
    "Huss! On my one millionth mortal swing, the black-iron crust exploded into starlight, unveiling the golden ring-pommel Sovereign Hwandudaedo!",
    "kr_crimson_gate_bridge",
    {
        "seo_jin": _face(0.0, -0.4, 0.0, -5.6),
        "vaelkor": _face(0.0, -5.6, 0.0, -0.4),
        "kaelos": _face(-3.2, -4.4, 0.0, -0.4),
        "seo_yeon": _face(6.6, -1.6, 0.0, -0.4),
        "kang": _face(-6.6, -1.6, 0.0, -0.4),
        "jin_woo": _face(-9.0, -2.4, 0.0, -0.4),
        "yu_na": _face(9.0, -2.4, 0.0, -0.4),
    },
    look="kr_sovereign_gold_storm",
    weather="storm_rain",
    mode="duel",
    focus="seo_jin",
    slowmo=[{"at": "w5", "to": "w13", "factor": 0.14}],
    emotions={"seo_jin": [(0.0, "furious"), ("w11", "determined")], "vaelkor": "shock", "kaelos": "shock", "seo_yeon": "awe"},
    tags=severed_tags({
        "seo_jin": [
            {"at": 0.0, "text": "0 MANA - NO SPONSOR", "color": "#94a3b8"},
            {"at": "w4", "text": "SWING #1,000,000!", "color": "#38bdf8", "scale": 1.12, "pop": True},
        ],
    }),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0, "until": "w6"},
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": "w6"},
        {"who": "seo_jin", "do": "huss_kata", "strike_times": ["w0", "w5"], "lunge": 0.55, "sfx": "huss_heavy", "face": "furious"},
        {"who": "vaelkor", "do": "knockback_skid", "at": "w6", "dist": 1.4, "dur": 0.40, "face": "shock"},
        {"who": "kaelos", "do": "knockback_skid", "at": "w6", "dist": 2.0, "dur": 0.42, "face": "shock"},
    ],
    vfx=[
        FX.bvfx_aura_pillar("w3", actor="seo_jin", height=11.6, radius=1.98, color="#fde047", sub_color="#38bdf8", dur=3.8),
        FX.bvfx_slash("w5", (0.0, -0.2), (0.0, -5.6), tier="sovereign", width=16.5, dur=0.60, cross=True),
        FX.bvfx_clash_burst("w5", 0.0, -0.4, z=2.5, radius=5.6, color="#fde047", dur=0.50),
    ],
    props=[
        FX.crater_burst("w4", 0.0, -0.4, dur=2.6, s0=0.45, s1=1.40),
    ],
    shots=[
        low_hero(0.0, "seo_jin", size="wide", az=14, move="push", amount=0.28, crash="w4", flash="w0"),
        bullet_cam("w5", "seo_jin", sm_start="w5", sm_dur=1.20, orbit_deg=48.0, zoom=0.46, bt_zoom_out=-0.34, fstop=1.20, size="wide", az=-18, flash="w5"),
    ],
)

# Beat 39: Blazing Translucent 3D GOLD Korean System Hologram — keep speaker="system" (0 human lip-sync!)
beat(
    "A blazing golden System Window unfolded in mid-air: \"[SYSTEM] HIDDEN PIECE ACHIEVED! NEW SELF-FORGED AUTHORITY AWAKENED: MORTAL SWORD SOVEREIGN!\"",
    "kr_crimson_gate_bridge",
    {
        "seo_jin": _face(0.0, -0.4, 0.0, -5.8),
        "vaelkor": _face(0.0, -5.8, 0.0, -0.4),
        "seo_yeon": _face(3.6, 2.2, 0.0, -1.0),
        "kang": _face(-3.6, 2.4, 0.0, -1.0),
        "jin_woo": _face(-6.2, 1.8, 0.0, -1.0),
        "yu_na": _face(6.2, 1.8, 0.0, -1.0),
    },
    look="kr_sovereign_gold_storm",
    weather="storm_rain",
    speaker="system",
    focus="seo_jin",
    emotions={"seo_jin": "determined", "kang": "awe", "yu_na": "awe", "seo_yeon": "awe"},
    tags=severed_tags({
        "seo_jin": [
            {"at": 0.0, "text": "SWING #1,000,000!", "color": "#38bdf8", "scale": 1.10},
            {"at": "w8", "text": "MORTAL SWORD SOVEREIGN", "color": "#fde047", "scale": 1.16, "pop": True},
        ],
    }),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "determined"},
        {"who": "seo_jin", "do": "walk", "to": [0.0, -1.2], "at": "w4"},
        {"who": "seo_jin", "do": "slash", "at": "w14", "lunge": 0.5, "sfx": "huss_heavy", "face": "angry"},
        {"who": "kang", "do": "vanguard_stance", "style": "awe", "at": "w9"},
        {"who": "yu_na", "do": "vanguard_stance", "style": "awe", "at": "w10"},
    ],
    vfx=[
        FX.bvfx_system_holo("w1", 1.9, -0.2, z=2.65, yaw=-20, mode="gold", width=3.8, height=2.15, dur=3.8),
        FX.bvfx_aura_pillar(0.0, actor="seo_jin", height=9.6, radius=1.74, color="#fde047", sub_color="#38bdf8", dur=4.0),
        FX.bvfx_slash("w14", (0.0, -1.2), (0.0, -4.8), tier="sovereign", width=13.5, dur=0.48),
    ],
    shots=[
        zolly_hero(0.0, "seo_jin", zolly_at="w5", dur=1.30, fov_delta=-0.38, size="medium", az=-15, flash="w8"),
        crane_wide("w11", ["seo_jin", "vaelkor", "seo_yeon", "kang"], az=76, zoom_inout={"at": "w13", "zoom_in": 0.38, "zoom_out": -0.30}),
    ],
)

# Beat 40: Kang & Seo-Yeon marvel as Vaelkor tears open his Monarch Sanctum!
beat(
    "Guildmaster Kang breathed in awe, \"He didn't borrow a Constellation... he became a Sovereign himself!\" as Vaelkor tore the rift wide into his Monarch Sanctum!",
    "kr_crimson_gate_bridge",
    {
        "kang": _face(-2.0, 2.6, -0.2, -3.2),
        "seo_yeon": _face(1.8, 2.4, -0.2, -3.2),
        "seo_jin": _face(0.0, -1.0, 0.0, -5.6),
        "vaelkor": _face(0.0, -5.6, 0.0, -1.0),
        "kaelos": _face(-2.8, -4.4, 0.0, -1.0),
    },
    look="kr_sovereign_gold_storm",
    weather="crimson_tempest",
    speaker="mentor",
    dialogue_actor="kang",
    focus="kang",
    emotions={"kang": "awe", "seo_yeon": "joy", "seo_jin": "determined", "vaelkor": "furious"},
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0},
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "seo_jin", "do": "walk", "to": [0.0, -2.2], "at": "w8"},
        {"who": "vaelkor", "do": "cast", "at": "w15", "face": "furious"},
    ],
    vfx=[
        FX.bvfx_severance_dome("w14", 0.0, -6.4, z=0.0, diameter=14.0, dur=2.6),
    ],
    shots=[
        two(0.0, ["kang", "seo_yeon"], size="medium", az=145),
        fly_to("w12", "kang", "vaelkor", size="wide", az=18, shake="w15"),
    ],
)

# ==============================================================================
# ACT 4: EXTENDED NON-SLOP SAKUGA BOSS DUEL IN THE MONARCH SANCTUM (Beats 41–56)
# ==============================================================================

# Beat 41: Entering `kr_monarch_sanctum` — Seo-Jin advances fearlessly as Kaelos & Abyss Guard flank!
beat(
    "Inside the ruined Sky-Cathedral Sanctum, levitating obsidian monoliths circled a blood-red eclipse while our Citadel vanguard watched through the breach.",
    "kr_monarch_sanctum",
    {
        "seo_jin": _face(0.0, 4.6, 0.0, -6.8),
        "vaelkor": _face(0.0, -6.8, 0.0, 2.4),
        "kaelos": _face(-3.6, -2.8, 0.0, 2.4),
        "abyss_g": _face(3.6, -2.8, 0.0, 2.4),
        "seo_yeon": _face(6.4, 6.2, 0.0, -1.0),
        "kang": _face(-6.4, 6.2, 0.0, -1.0),
        "jin_woo": _face(-8.6, 5.4, 0.0, -1.0),
        "yu_na": _face(8.6, 5.4, 0.0, -1.0),
    },
    look="kr_sovereign_gold_storm",
    weather="abyss_ash",
    focus="seo_jin",
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "angry"},
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0, "face": "angry"},
        {"who": "kaelos", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "abyss_g", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "seo_jin", "do": "walk", "to": [0.0, 2.4], "at": 0.08},
        {"who": "kaelos", "do": "walk", "to": [-2.4, -1.4], "at": "w4"},
        {"who": "abyss_g", "do": "walk", "to": [2.4, -1.4], "at": "w4"},
        {"who": "seo_jin", "do": "look", "turn": 28, "nod": -6, "at": 2.85},
        {"who": "seo_jin", "do": "look", "turn": -22, "nod": -4, "at": 3.55},
    ],
    vfx=[
        FX.bvfx_aura_pillar(0.0, actor="seo_jin", height=6.8, radius=1.43, color="#fde047", sub_color="#38bdf8", dur=3.8),
    ],
    shots=[
        crane_wide(0.0, ["seo_jin", "kaelos", "abyss_g", "vaelkor"], az=76, move="pull", amount=0.20, zoom_inout={"at": "w4", "zoom_in": 0.36, "zoom_out": -0.28}),
        low_hero("w10", "seo_jin", size="medium", az=-16, move="push", amount=0.18),
    ],
)

# Beat 42: Phase 1 — Kaelos & Abyssal Guard pincer-charge -> rapid 3-hit clash flurry -> Sovereign blitz!
beat(
    "Dread Knight Kaelos and his elite Abyssal Guard pincer-charged from both flanks, blades trailing violet death-fire!",
    "kr_monarch_sanctum",
    {
        "seo_jin": _face(0.0, 2.2, 0.0, -1.6),
        "kaelos": _face(-3.0, -1.6, 0.0, 2.2),
        "abyss_g": _face(3.0, -1.6, 0.0, 2.2),
        "vaelkor": _face(0.0, -7.2, 0.0, 0.2),
        "seo_yeon": _face(6.8, 6.2, 0.0, 0.2),
        "kang": _face(-6.8, 6.2, 0.0, 0.2),
    },
    look="kr_sovereign_gold_storm",
    weather="abyss_ash",
    mode="duel",
    slowmo=[{"at": "w9", "to": "w14", "factor": 0.16}],
    emotions={"seo_jin": "furious", "kaelos": "pain", "abyss_g": "pain"},
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0},
        {"who": "kaelos", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "abyss_g", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "kaelos", "do": "run", "to": [-1.4, 0.8], "at": 0.05},
        {"who": "seo_jin", "do": "exchange_flurry", "target": "kaelos", "at": "w3", "exchanges": 2, "gap": 0.42},
        {"who": "seo_jin", "do": "blitz_strike", "target": "abyss_g", "at": "w10", "dur": 0.24, "recoil": 3.4, "sfx": "huss_strike"},
        {"who": "abyss_g", "do": "vanguard_stance", "at": 5.2, "face": "angry"},
    ],
    vfx=[
        FX.bvfx_slash("w10", (0.2, 1.4), (3.4, -1.8), tier="sovereign", width=14.0, tilt=-18.0, dur=0.48),
        FX.bvfx_clash_burst("w10", 1.8, -0.4, z=2.3, radius=4.4, color="#fde047"),
    ],
    shots=[
        sakuga_clash(0.0, ["seo_jin", "abyss_g", "kaelos"], size="wide", az=-76, dutch=6.5, shake="w10", flash="w10", zoom_inout={"at": "w9", "zoom_in": 0.44, "zoom_out": -0.32}),
        bullet_cam("w10", ["seo_jin", "abyss_g"], sm_start="w10", sm_dur=0.95, orbit_deg=40.0, zoom=0.40, bt_zoom_out=-0.28, size="medium", az=72),
    ],
)

# Beat 43: Phase 1 Finisher — "HUSS!" One-Flash Mortal Blitz shatters Kaelos across the cathedral floor!
beat(
    "Huss! Pivoting off my back heel in one golden flash, my Hwandudaedo shattered Kaelos across the sanctum pillars!",
    "kr_monarch_sanctum",
    {
        "seo_jin": _face(1.4, -0.2, -1.8, -0.8),
        "kaelos": _face(-1.8, -0.8, 1.4, -0.2),
        "vaelkor": _face(0.0, -7.2, 0.0, -0.5),
        "seo_yeon": _face(6.8, 6.2, 0.0, -0.5),
        "kang": _face(-6.8, 6.2, 0.0, -0.5),
    },
    look="kr_sovereign_gold_storm",
    weather="abyss_ash",
    mode="duel",
    slowmo=[{"at": "w0+0.15", "to": "w6", "factor": 0.16}],
    emotions={"seo_jin": "furious", "kaelos": "pain", "vaelkor": "angry"},
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0},
        {"who": "kaelos", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "seo_jin", "do": "blitz_strike", "target": "kaelos", "at": "w0+0.15", "dur": 0.22, "recoil": 3.8, "sfx": "huss_heavy"},
        {"who": "seo_jin", "do": "huss_kata", "at": "w8", "strikes": 2, "gap": 0.44, "lunge": 0.4, "sfx": "huss_blade_shear"},
        {"who": "kaelos", "do": "knockback_skid", "attacker": "seo_jin", "at": "w12", "dist": 2.4, "dur": 0.44},
    ],
    vfx=[
        FX.bvfx_slash("w0", (1.2, -0.2), (-4.4, -1.4), tier="sovereign", width=15.5, dur=0.52, cross=True),
        FX.bvfx_clash_burst("w0+0.15", -1.2, -0.8, z=2.4, radius=4.8, color="#fde047"),
    ],
    props=[
        FX.crater_burst("w2", -4.2, -1.2, dur=2.2, s0=0.4, s1=1.32),
    ],
    shots=[
        sakuga_clash(0.0, ["seo_jin", "kaelos"], size="medium", az=18, dutch=-7.0, crash="w1", flash="w0"),
        whip_to("w10", "vaelkor", size="medium", az=16),
    ],
)

# Beat 44: Phase 2 — Abyssal Monarch Vaelkor descends from his throne dais & unleashes crimson pressure!
beat(
    "Vaelkor ripped his giant cleaver from the obsidian dais and thundered, \"Enough! Taste the weight of an ancient Monarch, mortal insect!\"",
    "kr_monarch_sanctum",
    {
        "vaelkor": _face(0.0, -6.4, -0.4, 1.8),
        "seo_jin": _face(-0.4, 1.8, 0.0, -2.6),
        "seo_yeon": _face(6.8, 6.2, 0.0, -1.0),
        "kang": _face(-6.8, 6.2, 0.0, -1.0),
        "tae_min": _face(8.8, 7.2, 0.0, -1.0),
    },
    look="kr_sovereign_gold_storm",
    weather="abyss_ash",
    speaker="villain",
    dialogue_actor="vaelkor",
    focus="vaelkor",
    emotions={"vaelkor": "furious", "seo_jin": "determined"},
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0, "face": "furious"},
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "determined"},
        {"who": "vaelkor", "do": "walk", "to": [0.0, -2.6], "at": "w3"},
        {"who": "vaelkor", "do": "slash", "at": "w13", "lunge": 0.65, "sfx": "heavy_iron_clash"},
    ],
    vfx=[
        FX.bvfx_aura_pillar("w2", actor="vaelkor", height=8.8, radius=1.86, color="#ef4444", sub_color="#7e22ce", dur=3.6),
        FX.bvfx_slash("w13", (0.0, -2.4), (0.0, 1.0), tier="crimson", width=12.0, dur=0.48),
    ],
    shots=[
        low_hero(0.0, "vaelkor", size="wide", az=18, move="push", amount=0.25, shout="w11"),
        two("w13", ["seo_jin", "vaelkor"], size="wide", az=76, zoom_inout={"at": "w13", "zoom_in": 0.42, "zoom_out": -0.30}),
    ],
)

# Beat 45: Speechless Tae-Min watches as Seo-Jin sprints straight at the Myth-Rank Monarch and clashes!
beat(
    "Cowering near the breach, Tae-Min whispered in disbelief as I lowered my shoulders and sprinted straight toward the Myth-Rank Monarch!",
    "kr_monarch_sanctum",
    {
        "tae_min": _face(7.4, 6.8, 0.0, -1.0),
        "seo_yeon": _face(5.4, 6.2, 0.0, -1.0),
        "kang": _face(-5.6, 6.2, 0.0, -1.0),
        "seo_jin": _face(0.0, 3.2, 0.0, -2.6),
        "vaelkor": _face(0.0, -2.6, 0.0, 0.4),
    },
    look="kr_sovereign_gold_storm",
    weather="abyss_ash",
    mode="duel",
    emotions={"tae_min": "shock", "seo_jin": "grit", "vaelkor": "furious"},
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0, "face": "shock"},
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0},
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "tae_min", "do": "shock", "at": "w3"},
        {"who": "seo_jin", "do": "run", "to": [0.0, 0.4], "at": "w7"},
        {"who": "seo_jin", "do": "blitz_strike", "target": "vaelkor", "at": "w14", "dur": 0.25, "recoil": 0.5, "sfx": "huss_heavy"},
    ],
    vfx=[
        FX.bvfx_clash_burst("w14", 0.0, -1.6, z=2.5, radius=5.0, color="#fde047"),
        FX.bvfx_slash("w14", (0.0, 0.2), (0.0, -3.4), tier="sovereign", width=14.5, dur=0.46),
    ],
    shots=[
        two(0.0, ["tae_min", "seo_yeon"], size="medium", az=135),
        sakuga_clash("w8", ["seo_jin", "vaelkor"], size="wide", az=76, dutch=6.5, shake="w14", zoom_inout={"at": "w13", "zoom_in": 0.46, "zoom_out": -0.32}),
    ],
)

# Beat 46: Phase 2 Centerpiece — Blade-on-Cleaver Lock + Multi-Hit Sakuga Exchange Flurry!
beat(
    "We locked blades dead center on the rune floor, gold Hwandudaedo grinding against obsidian steel as shockwaves cracked the stone beneath us!",
    "kr_monarch_sanctum",
    {
        "seo_jin": _face(0.0, 0.92, 0.0, -0.92),
        "vaelkor": _face(0.0, -0.92, 0.0, 0.92),
        "seo_yeon": _face(6.2, 6.0, 0.0, 0.0),
        "kang": _face(-6.2, 6.0, 0.0, 0.0),
        "jin_woo": _face(-8.2, 5.2, 0.0, 0.0),
        "yu_na": _face(8.2, 5.2, 0.0, 0.0),
    },
    look="kr_sovereign_gold_storm",
    weather="abyss_ash",
    mode="duel",
    slowmo=[{"at": "w1", "to": "w8", "factor": 0.16}],
    emotions={"seo_jin": "grit", "vaelkor": "furious"},
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0},
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "seo_jin", "do": "blade_clash", "target": "vaelkor", "at": "w1", "hold": 1.6, "sfx": "heavy_iron_clash"},
        {"who": "seo_jin", "do": "exchange_flurry", "target": "vaelkor", "at": "w9", "exchanges": 4, "gap": 0.42},
    ],
    vfx=[
        FX.bvfx_clash_burst("w1", 0.0, 0.0, z=2.5, radius=2.6, color="#fde047", dur=0.45),
        FX.bvfx_clash_burst("w10", 0.0, 0.0, z=2.5, radius=2.4, color="#ef4444", dur=0.42),
        FX.bvfx_aura_pillar(0.0, actor="seo_jin", height=5.8, radius=0.88, color="#fde047", sub_color="#38bdf8", dur=3.8),
        FX.bvfx_aura_pillar(0.0, actor="vaelkor", height=5.8, radius=0.88, color="#ef4444", sub_color="#7e22ce", dur=3.8),
    ],
    props=[
        FX.crater_burst("w2", 0.0, 0.0, dur=3.0, s0=0.45, s1=1.45),
    ],
    shots=[
        sakuga_clash(0.0, ["seo_jin", "vaelkor"], size="wide", az=72, dutch=6.5, shake="w2", flash="w1", zoom_inout={"at": "w2", "zoom_in": 0.36, "zoom_out": -0.26}),
        bullet_cam("w9", ["seo_jin", "vaelkor"], sm_start="w10", sm_dur=1.05, orbit_deg=-42.0, zoom=0.40, bt_zoom_out=-0.28, size="medium", az=-74, flash="w10"),
    ],
)

# Beat 47: 286-BPM "HUSS! HUSS! HUSS!" 3-Cut Sakuga Deflection & Bullet-Time Counter-Cleave!
beat(
    "Huss! Huss! Huss! I deflected three supersonic cleaver swings in half a breath and carved a blazing crescent across Vaelkor's breastplate!",
    "kr_monarch_sanctum",
    {
        "seo_jin": _face(0.0, 0.86, 0.0, -0.88),
        "vaelkor": _face(0.0, -0.88, 0.0, 0.86),
        "seo_yeon": _face(6.4, 6.0, 0.0, 0.0),
        "kang": _face(-6.4, 6.0, 0.0, 0.0),
    },
    look="kr_sovereign_gold_storm",
    weather="abyss_ash",
    mode="duel",
    slowmo=[{"at": "w11", "to": "w18", "factor": 0.16}],
    emotions={"seo_jin": "furious", "vaelkor": "pain"},
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0},
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "seo_jin", "do": "huss_kata", "strike_times": ["w0", "w1", "w2"], "lunge": 0.30, "sfx": "huss_blade_shear"},
        {"who": "vaelkor", "do": "exchange_flurry", "target": "seo_jin", "at": "w4", "exchanges": 2, "gap": 0.40},
        {"who": "seo_jin", "do": "parry_counter", "attacker": "vaelkor", "at": "w11", "delay": 0.26, "recoil": 3.6},
    ],
    vfx=[
        FX.bvfx_clash_burst("w0", 0.0, 0.0, z=2.45, radius=3.8, color="#fde047"),
        FX.bvfx_clash_burst("w1", 0.2, 0.0, z=2.55, radius=4.0, color="#38bdf8"),
        FX.bvfx_clash_burst("w2", -0.2, 0.0, z=2.45, radius=4.4, color="#fde047"),
        FX.bvfx_slash("w12", (0.0, 0.5), (0.0, -4.4), tier="sovereign", width=16.0, tilt=16.0, dur=0.55, cross=True),
    ],
    shots=[
        sakuga_clash(0.0, ["seo_jin", "vaelkor"], size="medium", az=-74, dutch=6.5, shake="w1", flash="w0"),
        bullet_cam("w11", ["seo_jin", "vaelkor"], sm_start="w12", sm_dur=1.10, orbit_deg=44.0, zoom=0.42, bt_zoom_out=-0.32, fstop=1.22, size="wide", az=74, flash="w12"),
    ],
)

# Beat 48: Vaelkor skids into his own obsidian throne steps — roaring in fury!
beat(
    "Skidding three meters into his own throne steps, Vaelkor clutched his cracked armor and snarled, \"A mere human dared draw Monarch blood?!\"",
    "kr_monarch_sanctum",
    {
        "vaelkor": _face(0.0, -3.6, 0.0, 1.0),
        "seo_jin": _face(0.0, 1.0, 0.0, -3.6),
        "seo_yeon": _face(6.4, 6.0, 0.0, -1.5),
        "kang": _face(-6.4, 6.0, 0.0, -1.5),
    },
    look="kr_sovereign_gold_storm",
    weather="abyss_ash",
    speaker="villain",
    dialogue_actor="vaelkor",
    focus="vaelkor",
    emotions={"vaelkor": "furious", "seo_jin": "determined"},
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0, "face": "furious"},
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "determined"},
        {"who": "vaelkor", "do": "knockback_skid", "at": 0.05, "dist": 1.4, "dur": 0.42, "face": "furious"},
        {"who": "vaelkor", "do": "cast", "at": "w13", "face": "furious"},
    ],
    vfx=[
        FX.bvfx_aura_pillar("w12", actor="vaelkor", height=9.2, radius=1.86, color="#ef4444", sub_color="#7e22ce", dur=2.6),
    ],
    props=[
        FX.crater_burst(0.0, 0.0, -4.6, dur=2.4, s0=0.5, s1=1.30),
    ],
    shots=[
        one(0.0, "vaelkor", size="medium", az=-18),
        two("w11", ["seo_jin", "vaelkor"], size="wide", az=-76, shout="w15", zoom_inout={"at": "w13", "zoom_in": 0.42, "zoom_out": -0.30}),
    ],
)

# Beat 49: Phase 3 — Vaelkor unleashes 24m SWIRLING PLASMA CALAMITY BEAM in Bullet-Time!
beat(
    "Enraged, Vaelkor channeled the entire blood-eclipse into his cleaver and unleashed a colossal crimson calamity beam across the sanctum!",
    "kr_monarch_sanctum",
    {
        "vaelkor": _face(0.0, -4.8, 0.0, 1.4),
        "seo_jin": _face(0.0, 1.4, 0.0, -4.8),
        "seo_yeon": _face(6.4, 6.0, 0.0, -1.0),
        "kang": _face(-6.4, 6.0, 0.0, -1.0),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="duel",
    slowmo=[{"at": "w7", "to": "w14", "factor": 0.16}],
    emotions={"vaelkor": "furious", "seo_jin": "grit"},
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0},
        {"who": "vaelkor", "do": "cast", "at": "w5", "face": "furious", "sfx": "calamity_beam_roar"},
        {"who": "seo_jin", "do": "guard", "at": "w9", "recoil": 0.4, "face": "grit"},
        {"who": "seo_jin", "do": "knockback_skid", "at": "w11", "dist": 2.4, "dur": 0.48, "face": "grit"},
    ],
    vfx=[
        FX.bvfx_severance_dome("w2", 0.0, -4.8, z=0.0, diameter=13.5, dur=2.0),
        FX.bvfx_calamity_beam("w7", (0.0, -3.9, 2.45), (0.0, 1.35, 2.2), width=2.6, length=5.6, dur=2.6),
        FX.bvfx_clash_burst("w10", 0.0, 1.35, z=2.3, radius=4.8, color="#ef4444"),
    ],
    shots=[
        low_hero(0.0, ["vaelkor", "seo_jin"], size="wide", az=76, move="push", amount=0.22, shake="w7", flash="w7"),
        bullet_cam("w9", ["seo_jin", "vaelkor"], sm_start="w9", sm_dur=1.05, orbit_deg=-40.0, zoom=0.38, bt_zoom_out=-0.30, fstop=1.24, size="wide", az=-74),
    ],
)

# Beat 50: Seo-Jin drives his Hwandudaedo into the stone slabs in a shower of sparks to halt skid! (THUMBNAIL HERO!)
beat(
    "Driving my blade into the stone slabs to halt my skid in a shower of sparks, I felt the linen bandage Seo-Yeon tied around my palm.",
    "kr_monarch_sanctum",
    {
        "seo_jin": _face(0.0, 3.2, 0.0, -4.6),
        "vaelkor": _face(0.0, -4.6, 0.0, 3.2),
        "seo_yeon": _face(5.6, 6.0, 0.0, 3.2),
        "kang": _face(-6.2, 6.0, 0.0, 3.2),
    },
    look="kr_sovereign_gold_storm",
    weather="abyss_ash",
    focus="seo_jin",
    emotions={"seo_jin": [(0.0, "grit"), ("w16", "determined")], "seo_yeon": "worried"},
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "grit"},
        {"who": "seo_jin", "do": "sword_brake_skid", "at": 0.04, "dist": 1.6, "dur": 0.56, "glance_at": "w16"},
        {"who": "seo_yeon", "do": "walk", "to": [4.6, 5.4], "at": "w11"},
    ],
    vfx=[
        FX.bvfx_clash_burst(0.08, 0.0, 3.2, z=0.8, radius=3.8, color="#fde047", dur=0.45),
        FX.bvfx_aura_pillar("w6", actor="seo_jin", height=6.0, radius=1.30, color="#fde047", sub_color="#38bdf8", dur=3.0),
    ],
    props=[
        FX.crater_burst(0.08, 0.0, 3.4, dur=2.4, s0=0.45, s1=1.25),
    ],
    shots=[
        snap_close(0.0, "seo_jin", zoom_at="w3", amount=0.28, az=-16, flash=0.08),
        fly_to("w14", "seo_jin", "seo_yeon", size="close", az=-14),
    ],
)

# Beat 51: Seo-Yeon runs forward to the archway & calls out with all her heart!
beat(
    "From the cathedral archway Seo-Yeon called out with all her heart, \"You never needed a god, Seo-Jin! Show him what comes after one million!\"",
    "kr_monarch_sanctum",
    {
        "seo_yeon": _face(4.8, 5.6, 0.0, 3.2),
        "kang": _face(-5.8, 5.8, 0.0, 3.2),
        "jin_woo": _face(-7.8, 5.2, 0.0, 3.2),
        "yu_na": _face(7.4, 5.2, 0.0, 3.2),
        "seo_jin": _face(0.0, 3.2, 0.0, -4.4),
        "vaelkor": _face(0.0, -4.4, 0.0, 3.2),
    },
    look="kr_sovereign_gold_storm",
    weather="abyss_ash",
    speaker="heroine",
    dialogue_actor="seo_yeon",
    focus="seo_yeon",
    emotions={"seo_yeon": [(0.0, "teary"), ("w11", "joy")], "seo_jin": "happy"},
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "happy"},
        {"who": "seo_yeon", "do": "walk", "to": [3.8, 4.8], "at": 0.06},
        {"who": "seo_yeon", "do": "point", "xy": [0.0, 3.2], "at": "w7", "face": "joy"},
        {"who": "seo_jin", "do": "walk", "to": [0.0, 2.4], "at": "w14"},
    ],
    shots=[
        one(0.0, "seo_yeon", size="medium", az=-18, move="push", amount=0.16, shout="w11"),
        one("w13", "seo_jin", size="close", az=15),
    ],
)

# Beat 52: Seo-Jin strides forward lifting his golden blade with unstoppable Sovereign conviction!
beat(
    "Exhaling steam into the cold night air, I lifted my golden blade and smiled: \"One million swings wasn't the finish line, Vaelkor... it was Swing Number One.\"",
    "kr_monarch_sanctum",
    {
        "seo_jin": _face(0.0, 2.8, 0.0, -4.2),
        "vaelkor": _face(0.0, -4.2, 0.0, 2.8),
        "seo_yeon": _face(5.2, 5.6, 0.0, -1.0),
        "kang": _face(-5.8, 5.8, 0.0, -1.0),
    },
    look="kr_sovereign_gold_storm",
    weather="abyss_ash",
    speaker="hero",
    dialogue_actor="seo_jin",
    focus="seo_jin",
    emotions={"seo_jin": [(0.0, "happy"), ("w14", "grin"), ("w22", "determined")], "vaelkor": "shock"},
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "happy"},
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0, "face": "shock"},
        {"who": "seo_jin", "do": "walk", "to": [0.0, 1.6], "at": "w3"},
        {"who": "seo_jin", "do": "slash", "at": "w18", "lunge": 0.45, "sfx": "huss_blade_shear", "face": "determined"},
    ],
    vfx=[
        FX.bvfx_aura_pillar("w6", actor="seo_jin", height=8.8, radius=1.61, color="#fde047", sub_color="#38bdf8", dur=3.5),
    ],
    shots=[
        low_hero(0.0, "seo_jin", size="close", az=14, move="push", amount=0.20),
        two("w14", ["seo_jin", "vaelkor"], size="wide", az=-74, zoom_inout={"at": "w18", "zoom_in": 0.40, "zoom_out": -0.28}),
    ],
)

# Beat 53: Phase 4 Ultimate Setup — 22m GOLDEN-AZURE VORTEX + 16 ORBITING 3.2m GOLDEN SWORDS!
beat(
    "Sixteen orbiting blades forged from every broken training sword I ever shattered rose into a spinning golden halo around my shoulders!",
    "kr_monarch_sanctum",
    {
        "seo_jin": _face(0.0, 2.0, 0.0, -4.2),
        "vaelkor": _face(0.0, -4.2, 0.0, 2.0),
        "seo_yeon": _face(5.8, 5.8, 0.0, 2.0),
        "kang": _face(-5.8, 5.8, 0.0, 2.0),
        "tae_min": _face(7.8, 6.6, 0.0, 2.0),
    },
    look="kr_sovereign_gold_storm",
    weather="abyss_ash",
    focus="seo_jin",
    slowmo=[{"at": "w2", "to": "w8", "factor": 0.18}],
    emotions={"seo_jin": "determined", "vaelkor": "terror", "tae_min": "awe"},
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "determined"},
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "seo_jin", "do": "cast", "at": "w2", "face": "furious", "sfx": "kr_sovereign_awaken"},
        {"who": "vaelkor", "do": "knockback_skid", "at": "w8", "dist": 0.9, "dur": 0.38, "face": "terror"},
        {"who": "tae_min", "do": "shock", "at": "w9"},
    ],
    vfx=[
        FX.bvfx_sovereign_halo("w1", actor="seo_jin", swords=16, vortex_diameter=22.0, halo_radius=3.5, dur=5.6),
        FX.bvfx_system_holo("w4", 2.4, 2.3, z=2.65, yaw=-15, mode="gold", width=3.4, height=1.9, dur=3.2),
    ],
    shots=[
        low_hero(0.0, "seo_jin", size="medium", az=-14, move="pull", amount=0.26, punch="w4", flash="w1"),
        bullet_cam("w5", "seo_jin", sm_start="w5", sm_dur=1.0, orbit_deg=38.0, zoom=0.36, bt_zoom_out=-0.32, fstop=1.24, size="wide", az=16),
    ],
)

# Beat 54: Parabolic Sky Leap against the Blood-Violet Eclipse in Bullet-Time!
beat(
    "Huss! Kicking off the shattered stone, I launched skyward in front of the blood-eclipse with sixteen golden swords trailing like comet wings!",
    "kr_monarch_sanctum",
    {
        "seo_jin": _face(0.0, 1.8, 0.0, -3.2),
        "vaelkor": _face(0.0, -3.2, 0.0, 1.8),
        "seo_yeon": _face(5.8, 5.8, 0.0, -1.0),
        "kang": _face(-5.8, 5.8, 0.0, -1.0),
    },
    look="kr_sovereign_gold_storm",
    weather="abyss_ash",
    mode="duel",
    slowmo=[{"at": "w7", "to": "w14", "factor": 0.16}],
    emotions={"seo_jin": "furious", "vaelkor": "terror"},
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0},
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
        {"who": "seo_jin", "do": "dash", "to": [0.0, 0.4], "at": "w0", "dur": 0.30},
        {"who": "seo_jin", "do": "aerial_cleave", "to": [0.0, -1.65], "at": "w10", "dur": 0.68, "apex": 4.4, "sfx": "huss_heavy"},
    ],
    vfx=[
        FX.bvfx_sovereign_halo(0.0, actor="seo_jin", swords=16, vortex_diameter=22.0, halo_radius=3.6, dur=5.5),
        FX.bvfx_clash_burst("w10", 0.0, -2.2, z=2.5, radius=5.4, color="#fde047"),
    ],
    shots=[
        bullet_cam(0.0, ["seo_jin", "vaelkor"], sm_start="w7", sm_dur=1.10, orbit_deg=42.0, zoom=0.40, bt_zoom_out=-0.28, fstop=1.24, size="wide", az=74, shake="w10", flash="w10"),
        sakuga_clash("w11", ["seo_jin", "vaelkor"], size="medium", az=-74, dutch=7.0),
    ],
)

# Beat 55: CLIMAX FINISHER — 35.0m SKY-SPLITTING FIRST MORTAL FORM: HEAVEN-SEVERING DAWN in Bullet-Time!
beat(
    "Huss!! First Mortal Form: Heaven-Severing Dawn split Vaelkor's obsidian cleaver in half and cleaved the entire eclipse sky open!",
    "kr_monarch_sanctum",
    {
        "seo_jin": _face(0.0, -1.65, 0.0, -4.2),
        "vaelkor": _face(0.0, -4.2, 0.0, -1.65),
        "seo_yeon": _face(8.4, -0.4, 0.0, -2.5),
        "kang": _face(-8.4, -0.4, 0.0, -2.5),
        "jin_woo": _face(-10.6, -1.6, 0.0, -2.5),
        "yu_na": _face(10.6, -1.6, 0.0, -2.5),
    },
    look="kr_sovereign_gold_storm",
    weather="abyss_ash",
    mode="duel",
    focus="seo_jin",
    slowmo=[{"at": "w3", "to": "w11", "factor": 0.14}],
    emotions={"seo_jin": "furious", "vaelkor": "terror", "seo_yeon": "awe", "kang": "awe"},
    tags=severed_tags({"seo_jin": SOVEREIGN_TAG}),
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0},
        {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0, "until": "w6"},
        {"who": "seo_jin", "do": "huss_kata", "strike_times": ["w0", "w3", "w6"], "lunge": 0.45, "sfx": "heaven_sever_cleave"},
        {"who": "vaelkor", "do": "knockback_skid", "at": "w6", "dist": 4.4, "dur": 0.56, "face": "terror"},
    ],
    vfx=[
        FX.bvfx_sovereign_halo(0.0, actor="seo_jin", swords=16, vortex_diameter=24.0, halo_radius=3.7, dur=5.6),
        FX.bvfx_slash("w0", (0.0, -1.4), (0.0, -5.8), tier="sovereign", width=16.5, z=2.5, tilt=18.0, dur=0.75, cross=True),
        FX.bvfx_slash("w3", (0.0, -1.8), (0.0, -10.5), tier="heaven_sever", width=35.0, z=5.8, tilt=22.0, dur=2.6, cross=True),
        FX.bvfx_clash_burst("w5", 0.0, -2.5, z=2.6, radius=5.0, color="#fde047", dur=0.55),
    ],
    props=[
        FX.crater_burst("w3", 0.0, -2.5, dur=2.8, s0=0.55, s1=1.60),
    ],
    shots=[
        low_hero(0.0, ["seo_jin", "vaelkor"], size="wide", az=74, move="pull", amount=0.22, crash="w2", flash="w0"),
        bullet_cam("w3", ["seo_jin", "vaelkor"], sm_start="w3", sm_dur=1.35, orbit_deg=50.0, zoom=0.46, bt_zoom_out=-0.38, fstop=1.20, size="wide", az=-76, flash="w3"),
        low_hero("w12", "seo_jin", size="medium", az=-16, zoom_inout={"at": "w13", "zoom_in": 0.34, "zoom_out": -0.28}),
    ],
)

# Beat 56: Vaelkor dissolves into starlight ash & every hunter's Constellation link flashes back online!
beat(
    "As Vaelkor dissolved into drifting ash and the Dimensional Rift collapsed, every severed Constellation rank across the Citadel flashed back online!",
    "kr_monarch_sanctum",
    {
        "seo_jin": [0.0, -1.4, 0.0],
        "seo_yeon": _face(4.2, 3.8, 0.0, -1.4),
        "kang": _face(-4.2, 3.8, 0.0, -1.4),
        "jin_woo": _face(-6.4, 3.4, 0.0, -1.4),
        "yu_na": _face(6.4, 3.4, 0.0, -1.4),
    },
    look="kr_sovereign_gold_storm",
    weather="golden_dawn",
    focus="seo_jin",
    emotions={"seo_jin": "happy", "seo_yeon": "joy", "kang": "happy", "yu_na": "joy", "jin_woo": "happy"},
    tags={
        "seo_jin": SOVEREIGN_TAG,
        "seo_yeon": [
            {"at": 0.0, "text": "ERROR: LINK SEVERED", "color": "#ef4444"},
            {"at": "w11", "text": "A-RANK SAINTESS", "color": "#38bdf8", "pop": True},
        ],
        "kang": [
            {"at": 0.0, "text": "ERROR: LINK SEVERED", "color": "#ef4444"},
            {"at": "w11", "text": "SS - IRON VANGUARD", "color": "#f59e0b", "pop": True},
        ],
        "jin_woo": [
            {"at": 0.0, "text": "ERROR: LINK SEVERED", "color": "#ef4444"},
            {"at": "w12", "text": "S - STORM LANCER", "color": "#2dd4bf", "pop": True},
        ],
        "yu_na": [
            {"at": 0.0, "text": "ERROR: LINK SEVERED", "color": "#ef4444"},
            {"at": "w12", "text": "S - STAR WEAVER", "color": "#e879f9", "pop": True},
        ],
    },
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "happy"},
        {"who": "seo_yeon", "do": "walk", "to": [2.2, 1.4], "at": "w5"},
        {"who": "kang", "do": "walk", "to": [-2.4, 1.6], "at": "w6"},
        {"who": "jin_woo", "do": "hop", "at": "w12"},
        {"who": "yu_na", "do": "wave", "at": "w12", "face": "joy"},
    ],
    vfx=[
        FX.bvfx_aura_pillar(0.0, pos=(0.0, -5.2, 0.0), height=7.6, radius=1.61, color="#fde047", sub_color="#38bdf8", dur=2.6),
        FX.bvfx_system_holo("w11", 0.0, -0.4, z=2.6, yaw=0.0, mode="gold", dur=2.8),
    ],
    shots=[
        crane_wide(0.0, ["seo_jin", "seo_yeon", "kang", "jin_woo", "yu_na"], az=16, move="pull", amount=0.20),
        one("w11", "seo_yeon", size="medium", az=8, flash="w11"),
        one("w12", "kang", size="medium", az=-8, move="push", amount=0.16),
    ],
)

# ==============================================================================
# ACT 5: GOLDEN DAWN OVER THE COMPLETE 360° WORLD & EARNED EPILOGUE (Beats 57–63)
# ==============================================================================

# Beat 57: Slanted 3D volumetric golden sunbeams illuminate the entire 18-cast Citadel & mountain valley!
beat(
    "Back at the Imperial Citadel, golden sunbeams poured through parting clouds across the outer city rooftops and surrounding mountain peaks!",
    "kr_hunter_citadel",
    {
        "seo_jin": [-0.9, 2.2, 0.0],
        "seo_yeon": [1.1, 2.0, 12.0],
        "kang": _face(-3.4, -2.6, 0.0, 0.8),
        "yu_na": _face(-5.8, -3.6, 0.0, 0.8),
        "jin_woo": _face(3.8, -2.6, 0.0, 0.8),
        "tae_min": _face(6.2, -1.8, 0.0, 0.8),
        "van_a": _face(-8.6, -4.8, 0.0, 0.8),
        "van_b": _face(8.6, -4.8, 0.0, 0.8),
        "hunt_a": _face(-10.2, -1.2, 0.0, 0.8),
        "hunt_b": _face(10.2, -1.2, 0.0, 0.8),
        "hunt_c": _face(-7.4, 0.8, 0.0, 0.8),
        "cadet_a": _face(-4.8, 0.2, 0.0, 0.8),
        "cadet_b": _face(7.8, 0.6, 0.0, 0.8),
    },
    look="kr_golden_dawn",
    weather="golden_dawn",
    focus="seo_jin",
    life=[3, 4],
    emotions={"seo_jin": "happy", "seo_yeon": "joy", "kang": "happy"},
    tags={"seo_jin": SOVEREIGN_TAG},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "happy"},
        {"who": "seo_jin", "do": "walk", "to": [-0.9, 0.8], "at": 0.1},
        {"who": "seo_yeon", "do": "walk", "to": [1.1, 0.7], "at": 0.12},
        {"who": "van_a", "do": "hop", "at": "w5"},
        {"who": "van_b", "do": "wave", "at": "w6", "face": "joy"},
        {"who": "cadet_a", "do": "hop", "at": "w7"},
    ],
    shots=[
        crane_wide(0.0, ["seo_jin", "seo_yeon", "kang", "van_b"], az=16, move="pull", amount=0.22),
        low_hero("w10", ["seo_jin", "seo_yeon"], size="wide", az=165),
    ],
)

# Beat 58: Guildmaster Kang strides up & salutes the first Mortal Sword Sovereign!
beat(
    "Guildmaster Kang saluted with his greatsword before the cheering ranks and declared, \"Today the Citadel bows not to borrowed gods, but to our first Mortal Sword Sovereign!\"",
    "kr_hunter_citadel",
    {
        "kang": _face(-2.8, -4.4, 0.0, -1.0),
        "seo_jin": _face(0.0, -1.0, -1.8, -3.2),
        "seo_yeon": _face(1.8, -1.2, -1.8, -3.2),
        "yu_na": _face(-4.8, -3.8, -0.8, -2.0),
        "jin_woo": _face(3.8, -3.8, -0.8, -2.0),
        "van_a": _face(-8.2, -4.8, -0.8, -2.0),
        "van_b": _face(8.2, -4.8, -0.8, -2.0),
        "cadet_a": _face(-3.6, 2.8, -0.8, -2.0),
        "cadet_b": _face(4.2, 2.8, -0.8, -2.0),
    },
    look="kr_golden_dawn",
    weather="golden_dawn",
    speaker="mentor",
    dialogue_actor="kang",
    focus="kang",
    life=[2, 4],
    emotions={"kang": "happy", "seo_jin": "happy", "seo_yeon": "joy", "yu_na": "joy"},
    tags={"seo_jin": SOVEREIGN_TAG},
    do=[
        {"who": "kang", "do": "hold", "item": "astral_greatsword", "at": 0.0, "face": "happy"},
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "happy"},
        {"who": "kang", "do": "walk", "to": [-1.8, -3.2], "at": 0.08},
        {"who": "kang", "do": "point", "xy": [0.0, -1.0], "at": "w16", "face": "happy"},
        {"who": "jin_woo", "do": "hop", "at": "w18"},
        {"who": "yu_na", "do": "wave", "at": "w19", "face": "joy"},
    ],
    shots=[
        one(0.0, "kang", size="medium", az=15, shout="w12"),
        crane_wide("w12", ["seo_jin", "seo_yeon", "kang", "jin_woo", "yu_na"], az=-16),
    ],
)

# Beat 59: Humbled Baek Tae-Min lays his golden spear on the stones, bows deeply in shame & walks to the rookie post
beat(
    "Across the flagstones, Baek Tae-Min laid his golden spear on the ground and bowed his head in silent shame before walking to the rookie training post.",
    "kr_hunter_citadel",
    {
        "tae_min": _face(2.8, 1.4, -0.4, -0.8),
        "seo_jin": _face(-0.4, -0.8, 2.8, 1.4),
        "seo_yeon": _face(1.4, -1.2, 2.8, 1.4),
        "kang": _face(-3.4, -4.2, 2.8, 1.4),
    },
    look="kr_golden_dawn",
    weather="golden_dawn",
    focus="tae_min",
    emotions={"tae_min": "sad", "seo_jin": "determined", "kang": "determined"},
    tags={"seo_jin": SOVEREIGN_TAG},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "determined"},
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear", "at": 0.0, "until": "w5", "face": "sad"},
        {"who": "tae_min", "do": "lay_weapon_bow", "at": "w5", "bow_at": "w13"},
        {"who": "tae_min", "do": "walk", "to": [7.2, 2.0], "at": "w20"},
    ],
    props=[
        {"prop": "sun_apostle_spear", "name": "grounded_spear", "pos": [2.2, 1.1, 0.14], "yaw": -35, "pitch": 88, "show": "w5"},
    ],
    shots=[
        one(0.0, "tae_min", size="medium", az=-18),
        two("w12", ["seo_jin", "tae_min"], size="wide", az=14),
    ],
)

# Beat 60: Seo-Yeon walks up beside Seo-Jin under the golden god-rays!
beat(
    "Seo-Yeon stepped beside me in the warm morning light, touching the frayed linen on my wrist with bright tears in her eyes.",
    "kr_hunter_citadel",
    {
        "seo_jin": [-0.75, -0.8, -75],
        "seo_yeon": [2.2, -1.1, 75],
        "kang": _face(-5.2, -5.5, 0.0, -0.8),
        "yu_na": _face(5.4, -5.2, 0.0, -0.8),
    },
    look="kr_golden_dawn",
    weather="golden_dawn",
    focus="seo_yeon",
    emotions={"seo_yeon": [(0.0, "happy"), ("w16", "teary")], "seo_jin": "happy"},
    contacts=[["seo_jin", "seo_yeon", "w6", "end"]],
    tags={"seo_jin": SOVEREIGN_TAG},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "happy"},
        {"who": "seo_yeon", "do": "walk", "to": [0.75, -0.8], "at": 0.05},
        {"who": "seo_yeon", "do": "pose", "pose": {"torso.pitch": 10, "rarm.swing": 72, "larm.swing": 62, "head.tilt": 8}, "at": "w9", "face": "teary"},
        {"who": "seo_yeon", "do": "look", "turn": 14, "nod": -8, "at": 4.1},
        {"who": "seo_yeon", "do": "nod", "at": 4.6},
    ],
    vfx=[
        FX.bvfx_aura_pillar("w6", actor="seo_jin", height=3.8, radius=1.12, color="#fde047", sub_color="#38bdf8", dur=2.8),
    ],
    shots=[
        orbit_two(0.0, ["seo_jin", "seo_yeon"], size="medium", az=10),
        one("w11", "seo_yeon", size="close", az=-14),
    ],
)

# Beat 61: Seo-Yeon's teasing, heartfelt line looking up at his 3D gold crown
beat(
    "Looking up at the glowing gold letters above my head, she smiled and asked, \"Now that you're a Sovereign, can you finally take one morning off?\"",
    "kr_hunter_citadel",
    {
        "seo_jin": [-0.75, -0.8, -75],
        "seo_yeon": [0.75, -0.8, 75],
    },
    look="kr_golden_dawn",
    weather="golden_dawn",
    speaker="heroine",
    dialogue_actor="seo_yeon",
    focus="seo_yeon",
    emotions={"seo_yeon": "joy", "seo_jin": "happy"},
    tags={"seo_jin": SOVEREIGN_TAG},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "happy"},
        {"who": "seo_yeon", "do": "point", "xy": [-0.75, -0.8], "at": "w3", "face": "joy"},
        {"who": "seo_yeon", "do": "wave", "at": "w11", "face": "joy"},
    ],
    shots=[
        ots(0.0, "seo_yeon", "seo_jin", side="left", size=0.68),
        one("w12", "seo_jin", size="close", az=16),
    ],
)

# Beat 62: Seo-Jin turns & walks out toward the sunrise over the 360-deg mountain range
beat(
    "I looked out across the sunlit city and distant mountains, tightened my grip on the Hwandudaedo, and grinned back at her.",
    "kr_hunter_citadel",
    {
        "seo_jin": [-0.4, -0.8, -25],
        "seo_yeon": [1.6, -1.2, 25],
        "van_a": _face(-9.5, -6.5, 0.0, 0.0),
        "van_b": _face(9.5, -6.5, 0.0, 0.0),
    },
    look="kr_golden_dawn",
    weather="golden_dawn",
    focus="seo_jin",
    emotions={"seo_jin": [(0.0, "happy"), ("w17", "grin")], "seo_yeon": "joy"},
    tags={"seo_jin": SOVEREIGN_TAG},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "happy"},
        {"who": "seo_jin", "do": "walk", "to": [0.0, 0.2], "at": "w2"},
        {"who": "seo_jin", "do": "turn", "yaw": 18, "at": "w14"},
    ],
    shots=[
        low_hero(0.0, ["seo_jin", "seo_yeon"], size="wide", az=18, move="pull", amount=0.22),
        one("w10", "seo_jin", size="medium", az=-14),
    ],
)

# Beat 63: Resonant callback ending — Swing #1,000,001 synced to 286-BPM "HUSS! HUSS! HUSS!" (`w17, w18, w19`)!
beat(
    "\"Not a chance,\" I laughed, stepping forward into the golden dawn for swing one million and one: Huss! Huss! Huss!",
    "kr_hunter_citadel",
    {
        "seo_jin": [0.0, -0.8, 0.0],
        "seo_yeon": _face(2.4, -1.6, 0.0, 0.4),
        "kang": _face(-4.8, -5.4, 0.0, 0.4),
        "van_a": _face(-9.5, -6.5, 0.0, 0.4),
        "van_b": _face(9.5, -6.5, 0.0, 0.4),
    },
    look="kr_golden_dawn",
    weather="golden_dawn",
    speaker="hero",
    dialogue_actor="seo_jin",
    mode="kata",
    focus="seo_jin",
    emotions={"seo_jin": [(0.0, "grin"), ("w17", "furious")], "seo_yeon": "joy"},
    tags={"seo_jin": SOVEREIGN_TAG},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0, "face": "grin"},
        {"who": "seo_jin", "do": "walk", "to": [0.0, 0.6], "at": "w5"},
        {"who": "seo_jin", "do": "huss_kata", "strike_times": ["w17", "w18", "w19"], "lunge": 0.45, "sfx": "huss_blade_shear", "face": "furious"},
        {"who": "seo_yeon", "do": "wave", "at": "w14", "face": "joy"},
    ],
    vfx=[
        FX.bvfx_slash("w17", (0.0, 0.6), (0.0, 5.2), tier="sovereign", width=11.0, tilt=8.0, dur=0.40),
        FX.bvfx_slash("w18", (-0.3, 0.8), (3.0, 5.4), tier="sovereign", width=12.5, tilt=22.0, dur=0.40),
        FX.bvfx_slash("w19", (0.3, 1.0), (-3.0, 5.8), tier="sovereign", width=15.0, tilt=-20.0, dur=0.52, cross=True),
    ],
    shots=[
        low_hero(0.0, ["seo_jin", "seo_yeon"], size="wide", az=-16, move="pull", amount=0.24),
        sakuga_clash("w14", "seo_jin", size="medium", az=18, dutch=4.5, flash="w19", zoom_inout={"at": "w17", "zoom_in": 0.44, "zoom_out": -0.32}),
    ],
)


def _apply_shot_fix() -> int:
    """v5: camera overrides found by the post-motion shot tuner (az / height / bullet orbit, or dropping a
    whip / fly-through that would pass through set geometry). Keyed by beat index and shot index."""
    fp = os.path.join(HERE, "shot_fix_v5.json")
    if not os.path.exists(fp):
        return 0
    fixes = json.load(open(fp, encoding="utf-8"))
    n = 0
    for bi, per in fixes.items():
        shots = P.B[int(bi)].get("shots", [])
        for k, ov in per.items():
            sh = shots[int(k)]
            if ov.get("az") is not None:
                sh["az"] = ov["az"]
            if ov.get("height") is not None:
                sh["height"] = ov["height"]
            if ov.get("size") is not None:
                sh["size"] = ov["size"]
            if ov.get("bullet_time") is not None:
                sh["bullet_time"] = ov["bullet_time"]
            for key in ov.get("drop", []):
                sh.pop(key, None)
            n += 1
    return n


if __name__ == "__main__":
    os.makedirs(CLIP_DIR, exist_ok=True)
    print(f"[build_ep26 v5] applied {_apply_shot_fix()} tuned camera overrides")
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
    # Mark r6_alive=True in plan.json explicitly
    p_path = os.path.join(CLIP_DIR, "plan.json")
    pdata = json.loads(open(p_path, encoding="utf-8").read())
    pdata["r6_alive"] = True
    n_bvfx = sum(len(b.get("vfx", [])) for b in P.B)
    open(p_path, "w", encoding="utf-8").write(json.dumps(pdata, indent=2))
    with open(os.path.join(CLIP_DIR, "story.py"), "w", encoding="utf-8") as f:
        f.write(STUB)
    print(f"[build_ep26 v3] Ready -> {CLIP_DIR}/story.py ({len(P.B)} beats, {n_bvfx} native Blender 3D VFX)")
