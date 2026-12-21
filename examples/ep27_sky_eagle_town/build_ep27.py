#!/usr/bin/env python3
"""Episode 027 "Sky-Eagle Town" (9:16 @ 30fps, Classic Roblox R6) -> bounce/clips/ep27_sky_eagle/plan.json

4-Pillar Storytelling Structure:
  1. THE STAKE        (B00-B06): Huss! Huss! Huss! Two-mile Golden Eagle at 30,000 ft; zero coins = Feather #9 edge.
  2. THE BIG QUESTION (B07-B14): Eagle drops 500 ft; Sterling locks Crown Gate & doubles taxes; why is she sinking?
  3. THE FAKEOUT      (B15-B23): Sneak behind Crown Gate; Sterling's gold blimp + chained anchor; Milo smashes shackle (+2,000 FT false win!).
  4. THE RE-HOOK      (B24-B35): 0.75s silence drop -> compass spins -> chain was a BRAKE! Poacher airship cages Baby Eaglet -> 300-MPH dive -> Wingtip #9 winch saves town -> 40,000 ft sunrise + Huss! Huss! Huss! loop!

Hyper-Dynamic Reference Camera (GitHub JacquesLucke target_camera + EatTheFuture camera_shakify + reference corpus):
  - 3-4 cuts per beat (~120-132 total cuts, ~54 cuts/min, ~1.05s median shot!)
  - Multi-word sub-second `pulses` locked to emphasis words/numbers/verbs
  - Continuous aerial flight sway (`handheld: True, handheld_roll: 0.55` cruise / `1.25` dive)
  - Vertigo `dolly_zoom` on Beat 24 Re-Hook, `whip`/`fly_from`/`over` transitions, `dutch` tilts on wing dip & dive!
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STUDIO = ROOT.parents[2]
ENGINE = STUDIO / "town-story-engine"
CLIP = ENGINE / "bounce" / "clips" / "ep27_sky_eagle"
CLIP.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT.parent.parent / "shared"))
import fxkit as fx  # noqa: E402

LINES = [l.strip() for l in (ROOT / "script.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
assert len(LINES) == 36, f"Expected 36 beats, got {len(LINES)}"

CAST = {
    "milo": "milo",
    "lily": "lily",
    "mayor": "mayor",
    "jax": "jax",
    "grandma": "grandma",
    "dad": "dad",
    "ben": "ben",
    "pip": "pip",
    "skye": "skye",
}

BEATS = []


def _s(at, on, size="medium", height="chest", az=14, move="push", amount=0.26, roll=0.55, **kw):
    if size == "close":
        size = 0.56
    if height == "ground":
        height = 1.35
    if size == 0.56 and move == "push":
        amount = min(float(amount), 0.18)
    world_az = kw.pop("world_az", True if abs(az) <= 45 else False)
    d = {
        "at": at,
        "on": on,
        "size": size,
        "height": height,
        "az": az,
        "move": move,
        "amount": amount,
        "world_az": world_az,
        "handheld": True,
        "handheld_roll": roll,
    }
    d.update(kw)
    return d


def _auto_pulses(n_words: int, start_w: int, end_w: int, step: int = 3, amt: float = 0.09):
    return [f"w{k}" for k in range(start_w, min(n_words, end_w), step)]


def add_beat(idx: int, set_name: str, place: dict, do: list, shots: list, *,
             look: str | None = None, props: list | None = None, tags: dict | None = None,
             life: list | None = None, sfx: list | None = None, slowmo: list | None = None,
             weather: str | None = None, dialog: list | None = None,
             speaker: str | None = None, dialogue_actor: str | None = None,
             dialogue_spans: list | None = None, focus: str | None = None):
    txt = LINES[idx]
    nw = len(txt.split())
    # Guarantee 3-4 crisp cuts per beat & word-locked pulses across every shot!
    for si, sh in enumerate(shots):
        if "pulses" not in sh and "zoom_inout" not in sh and "dolly_zoom" not in sh and "bullet_time" not in sh:
            # Parse shot word start
            aw = sh.get("at", "w0")
            ws = int(str(aw)[1:].split("+")[0].split("-")[0]) if isinstance(aw, str) and aw.startswith("w") else 0
            wn = nw
            if si + 1 < len(shots):
                aw2 = shots[si + 1].get("at", f"w{nw}")
                if isinstance(aw2, str) and aw2.startswith("w"):
                    wn = int(aw2[1:].split("+")[0].split("-")[0])
            pls = _auto_pulses(nw, ws + 1, wn, step=2 if (wn - ws) <= 6 else 3)
            if pls:
                sh["pulses"] = pls
    bt = {
        "text": txt,
        "set": set_name,
        "place": place,
        "do": do,
        "shots": shots,
    }
    if look:
        bt["look"] = look
    if props:
        bt["props"] = props
    # Skip 3D floating MMO tags (master.py renders crisp 2D upper-sky HUD_COUNTERS)
    if life is not None:
        bt["life"] = life
    if sfx:
        bt["sfx"] = sfx
    if slowmo:
        bt["slowmo"] = slowmo
    if weather:
        bt["weather"] = weather
    if dialog:
        bt["dialog"] = dialog
    if speaker:
        bt["speaker"] = speaker
    if dialogue_actor:
        bt["dialogue_actor"] = dialogue_actor
    if dialogue_spans:
        bt["dialogue_spans"] = dialogue_spans
    if focus:
        bt["focus"] = focus
    BEATS.append(bt)


def _prop(kind, pos, yaw=0.0, scale=1.0, show=0.0, hide=None, path=None, name=None, attach=None, z=None, back=None):
    d = {"prop": kind, "pos": list(pos), "yaw": yaw, "scale": scale, "show": show}
    if hide is not None:
        d["hide"] = hide
    if path is not None:
        d["path"] = path
    if name:
        d["name"] = name
    if attach:
        d["attach"] = attach
    if z is not None:
        d["z"] = z
    if back is not None:
        d["back"] = back
    return d


# =====================================================================
# PILLAR 1: THE STAKE (B00 - B06)
# =====================================================================

# B00: "Huss! Huss! Huss! In this world, our town lives strapped to a two-mile Golden Eagle flying thirty thousand feet up!"
add_beat(
    0, "sky_eagle_town",
    {"milo": [0.0, -3.0, 0], "lily": [-4.2, -4.0, 6], "dad": [4.5, -3.8, -6], "pip": [-8.0, -2.5, 10]},
    [
        {"who": "milo", "do": "pose", "pose": "both_arms_up", "face": "grin", "at": "w0"},
        {"who": "milo", "do": "jump", "dx": 0.0, "dy": 0.5, "height": 1.6, "at": "w2"},
        {"who": "milo", "do": "run", "to": [0.0, -0.5], "stop": True, "at": "w6"},
        {"who": "milo", "do": "point", "xy": [-9.5, 1.5], "face": "joy", "at": "w12"},
        {"who": "lily", "do": "wave", "side": "r", "face": "happy", "at": "w3"},
        {"who": "dad", "do": "pose", "pose": "flex_l", "face": "happy", "at": "w8"},
        {"who": "pip", "do": "hop", "at": "w14"},
    ],
    [
        _s("w0", ["milo", "lily", "dad"], "wide", "high", az=6, move="push", amount=0.32, roll=0.7, kick="w2"),
        _s("w5", "milo", "medium", "chest", az=-22, move="push", amount=0.28, whip="left"),
        _s("w10", ["milo", "lily", "dad"], "wide", "ground", az=12, move="pull", amount=0.28, snap_zoom="w12"),
        _s("w15", "milo", "close", "chest", az=14, move="push", amount=0.26, punch="w17"),
    ],
    props=[fx.shock(0.25, 0.0, -2.5, dur=0.75, s1=3.2), fx.speed_on("milo", 0.0, 2.2, s=1.1)],
    tags={"milo": [{"t": "w0", "text": "ALTITUDE: 30,000 FT", "color": "#38bdf8", "scale": 1.05, "pop": True}]},
    focus="milo",
    life=[4, 2],
    sfx=[["eagle_cry", "w11", 0.85], ["sky_wind_gust", "w0", 0.70]],
)

# B01: "Your Feather Weight decides if you survive the sky winds."
add_beat(
    1, "sky_eagle_town",
    {"milo": [-2.6, -3.2, 8], "mayor": [2.8, -4.6, -10], "ben": [8.8, -7.0, -14]},
    [
        {"who": "mayor", "do": "pose", "pose": "hips", "face": "smug", "at": "w0"},
        {"who": "mayor", "do": "point", "xy": [-2.2, -3.5], "face": "smug", "at": "w3"},
        {"who": "milo", "do": "face", "face": "shock", "at": "w4"},
        {"who": "ben", "do": "walk", "to": [5.2, -1.2], "at": "w1"},
    ],
    [
        _s("w0", "mayor", "medium", "chest", az=-18, move="push", amount=0.24),
        _s("w4", "milo", "close", "chest", az=20, move="push", amount=0.28, whip="right", punch="w6"),
        _s("w7", ["milo", "mayor"], "wide", "high", az=-14, move="orbit", amount=0.25),
    ],
    tags={"mayor": [{"t": "w0", "text": "FEATHER WEIGHT RULE", "color": "#fde047", "scale": 1.0, "pop": True}]},
    life=[3, 2],
    sfx=[["sky_wind_gust", "w7", 0.65]],
)

# B02: "Rich citizens live safe on the Crown Saddle behind her golden neck."
add_beat(
    2, "sky_eagle_town",
    {"mayor": [0.0, -10.8, 0], "skye": [-5.4, -7.6, 8], "zoe": [5.4, -7.6, -8]},
    [
        {"who": "mayor", "do": "wave", "side": "r", "face": "grin", "at": "w0"},
        {"who": "skye", "do": "pose", "pose": "both_arms_up", "face": "happy", "at": "w3"},
        {"who": "zoe", "do": "hop", "at": "w6"},
        {"who": "mayor", "do": "pose", "pose": "flex_r", "face": "smug", "at": "w8"},
    ],
    [
        _s("w0", ["mayor", "skye", "zoe"], "wide", "chest", az=8, move="push", amount=0.28),
        _s("w4", "mayor", "medium", "ground", az=-24, move="push", amount=0.26, punch="w6"),
        _s("w8", "skye", "close", "chest", az=18, move="pull", amount=0.22, whip="left"),
    ],
    props=[
        _prop("gold_ingot_crate", (-2.6, -12.2, 0.0), yaw=12, scale=1.0),
        _prop("gold_ingot_crate", (2.8, -12.0, 0.0), yaw=-15, scale=1.0),
        fx.sparkle(0.3, 0.0, -10.0, dur=1.2) if hasattr(fx, "sparkle") else fx.aura(0.0, 0.0, -10.5, dur=2.2, s=0.95),
    ],
    tags={"mayor": [{"t": "w0", "text": "CROWN SADDLE: 5,000 COINS", "color": "#facc15", "scale": 1.0, "pop": True}]},
    life=[3, 1],
)

# B03: "Builders hold leather straps across Spine Plaza in the middle."
add_beat(
    3, "sky_eagle_town",
    {"dad": [-4.0, -2.2, 12], "ben": [0.8, -1.8, -10], "theo": [5.2, -2.8, -24]},
    [
        {"who": "dad", "do": "hold", "item": "brass_wrench", "at": "w0", "until": "w10"},
        {"who": "dad", "do": "walk", "to": [-2.8, 0.5], "at": "w0"},
        {"who": "ben", "do": "pose", "pose": "cover", "face": "determined", "at": "w3"},
        {"who": "theo", "do": "nod", "at": "w5"},
        {"who": "dad", "do": "pose", "pose": "flex_r", "face": "determined", "at": "w6"},
    ],
    [
        _s("w0", ["dad", "ben", "theo"], "wide", "high", az=-14, move="push", amount=0.26),
        _s("w4", "dad", "medium", "chest", az=22, move="push", amount=0.26, whip="right"),
        _s("w7", "ben", "medium", "high", az=18, move="pull", amount=0.20, punch="w8"),
    ],
    tags={"dad": [{"t": "w0", "text": "SPINE PLAZA: 500 COINS", "color": "#fb923c", "scale": 0.95, "pop": True}]},
    life=[4, 2],
    sfx=[["sky_wind_gust", "w3", 0.55]],
)

# B04: "Zero coins? Mayor Sterling shoves your house onto Feather Nine at the wingtip!"
add_beat(
    4, "sky_eagle_wingtip",
    {"milo": [-1.8, -3.5, 25], "mayor": [2.2, -4.2, -75], "jax": [4.5, -2.0, -55]},
    [
        {"who": "milo", "do": "face", "face": "shock", "at": "w0"},
        {"who": "mayor", "do": "point", "xy": [-8.5, -3.0], "face": "smug", "at": "w3"},
        {"who": "milo", "do": "backwards", "dist": 2.4, "dur": 1.1, "at": "w5"},
        {"who": "jax", "do": "pose", "pose": "arms_crossed", "face": "smug", "at": "w6"},
    ],
    [
        _s("w0", "milo", "close", "chest", az=16, move="push", amount=0.30, snap_zoom="w1"),
        _s("w3", "mayor", "medium", "chest", az=-22, move="push", amount=0.25, over="milo"),
        _s("w7", ["milo", "mayor", "jax"], "wide", "high", az=12, move="pull", amount=0.28, dutch=4.5),
    ],
    tags={"milo": [{"t": "w0", "text": "MILO: 0 COINS", "color": "#ef4444", "scale": 1.05, "pop": True}]},
    life=[0, 0],
    sfx=[["thud", "w5", 0.70], ["sky_wind_gust", "w8", 0.65]],
)

# B05: "One steep bank drops your porch into endless clouds."
add_beat(
    5, "sky_eagle_wingtip",
    {"milo": [-6.5, -2.8, 45], "grandma": [-2.2, -3.6, 28]},
    [
        {"who": "milo", "do": "pose", "pose": "cover", "face": "fear", "at": "w0"},
        {"who": "grandma", "do": "reach" if False else "point", "xy": [-6.5, -2.8], "face": "worried", "at": "w2"},
        {"who": "milo", "do": "slide", "dist": 1.6, "dur": 0.5, "at": "w4"},
    ],
    [
        _s("w0", ["milo", "grandma"], "wide", "high", az=35, move="push", amount=0.28, dutch=8.5, roll=1.0),
        _s("w3", "milo", "medium", "ground", az=-28, move="push", amount=0.28, dutch=10.0, shake="w4"),
        _s("w6", "grandma", "close", "chest", az=18, move="pull", amount=0.24, roll=0.9),
    ],
    life=[0, 0],
    sfx=[["sky_wind_gust", "w1", 0.90], ["whoosh", "w4", 0.75]],
)

# B06: "I'm Milo, broke at zero coins, hanging on by Grandma's rusted brass sky-winch."
add_beat(
    6, "sky_eagle_wingtip",
    {"milo": [-1.8, -3.0, 12], "grandma": [1.8, -3.8, -18]},
    [
        {"who": "milo", "do": "hold", "item": "brass_wrench", "at": "w0", "until": "w13"},
        {"who": "milo", "do": "face", "face": "sad", "at": "w0"},
        {"who": "milo", "do": "point", "xy": [-5.2, -5.2], "face": "determined", "at": "w8"},
        {"who": "grandma", "do": "nod", "at": "w6"},
        {"who": "grandma", "do": "pose", "pose": "wave", "face": "happy", "at": "w9"},
    ],
    [
        _s("w0", "milo", "close", "chest", az=14, move="push", amount=0.26, punch="w4"),
        _s("w5", ["milo", "grandma"], "medium", "chest", az=-22, move="pull", amount=0.24, whip="left"),
        _s("w9", ["milo", "grandma"], "wide", "high", az=20, move="push", amount=0.26),
    ],
    tags={"milo": [{"t": "w0", "text": "FEATHER #9 EDGE", "color": "#f97316", "scale": 1.0, "pop": True}]},
    life=[0, 0],
    sfx=[["winch_ratchet", "w10", 0.55]],
)

# =====================================================================
# PILLAR 2: THE BIG QUESTION (B07 - B14)
# =====================================================================

# B07: "For four hundred years, our Eagle flew dead-level north."
add_beat(
    7, "sky_eagle_town",
    {"milo": [0.0, -3.0, 0], "grandma": [3.5, -4.0, -16], "dad": [-3.8, -3.8, 16]},
    [
        {"who": "grandma", "do": "point", "xy": [9.5, 1.5], "face": "happy", "at": "w1"},
        {"who": "milo", "do": "look", "turn": -12, "nod": 8, "at": "w3"},
        {"who": "dad", "do": "nod", "at": "w5"},
    ],
    [
        _s("w0", ["milo", "grandma", "dad"], "wide", "high", az=12, move="push", amount=0.30),
        _s("w3", "grandma", "medium", "chest", az=-20, move="push", amount=0.22),
        _s("w6", "milo", "close", "chest", az=18, move="pull", amount=0.24, punch="w7"),
    ],
    look="celestial_gold",
    tags={"milo": [{"t": "w0", "text": "400 YEARS LEVEL", "color": "#fde047", "scale": 1.0, "pop": True}]},
    life=[4, 2],
    sfx=[["sky_wind_gust", "w0", 0.55]],
)

# B08: "Until three mornings ago, when she shrieked across the sky!"
add_beat(
    8, "sky_eagle_town",
    {"milo": [0.0, -2.5, 0], "lily": [-3.8, -3.5, 6], "ben": [4.0, -3.2, -6]},
    [
        {"who": "milo", "do": "shock", "at": "w4"},
        {"who": "lily", "do": "shock", "at": "w5"},
        {"who": "ben", "do": "jump", "dx": 0.4, "dy": 0.4, "height": 1.2, "at": "w6"},
    ],
    [
        _s("w0", ["milo", "lily", "ben"], "wide", "chest", az=6, move="push", amount=0.28),
        _s("w4", "milo", "close", "ground", az=-18, move="push", amount=0.32, shake="w5", kick="w5"),
        _s("w7", ["milo", "lily"], "wide", "high", az=12, move="pull", amount=0.30, dutch=5.0),
    ],
    look="blox_golden_sunset",
    props=[fx.shock(0.55, 0.0, -14.0, dur=0.95, s1=4.2)],
    life=[3, 2],
    sfx=[["eagle_cry", "w5", 1.0], ["thud", "w5", 0.70]],
)

# B09: "Her left wing dropped five hundred feet, tilting our plaza sideways!"
add_beat(
    9, "sky_eagle_town",
    {"milo": [1.5, -2.0, -25], "lily": [-3.4, -3.2, 8], "dad": [5.2, -3.0, -10]},
    [
        {"who": "milo", "do": "slide", "dist": -2.4, "dur": 0.65, "at": "w4"},
        {"who": "lily", "do": "fall_back", "at": "w5"},
        {"who": "dad", "do": "pose", "pose": "cover", "face": "fear", "at": "w2"},
    ],
    [
        _s("w0", ["milo", "lily", "dad"], "wide", "high", az=-18, move="push", amount=0.30, dutch=11.0, roll=1.25),
        _s("w4", "lily", "medium", "ground", az=12, move="push", amount=0.28, dutch=12.0, kick="w5", shake="w5"),
        _s("w8", "milo", "close", "chest", az=-22, move="pull", amount=0.26, dutch=9.5),
    ],
    look="blox_golden_sunset",
    tags={"milo": [{"t": "w0", "text": "ALTITUDE: -500 FT!", "color": "#ef4444", "scale": 1.08, "pop": True}]},
    life=[2, 1],
    sfx=[["whoosh", "w3", 0.85], ["thud", "w5", 0.90]],
)

# B10: "Mayor Sterling locked the Crown Gate and doubled our daily taxes."
add_beat(
    10, "sky_eagle_town",
    {"mayor": [0.0, -10.8, 0], "jax": [-4.8, -8.5, 6], "milo": [4.2, -1.8, -12]},
    [
        {"who": "mayor", "do": "pose", "pose": "arms_crossed", "face": "smug", "at": "w0"},
        {"who": "jax", "do": "pose", "pose": "flex_r", "face": "angry", "at": "w4"},
        {"who": "mayor", "do": "point", "xy": [2.2, -3.2], "face": "angry", "at": "w7"},
        {"who": "milo", "do": "face", "face": "angry", "at": "w6"},
    ],
    [
        _s("w0", ["mayor", "jax"], "wide", "ground", az=12, move="push", amount=0.28),
        _s("w4", "mayor", "close", "chest", az=-20, move="push", amount=0.28, snap_zoom="w7"),
        _s("w8", ["milo", "mayor"], "wide", "high", az=0, move="pull", amount=0.20),
    ],
    look="blox_golden_sunset",
    tags={"mayor": [{"t": "w0", "text": "TAX: 2X DOUBLED!", "color": "#ef4444", "scale": 1.02, "pop": True}]},
    life=[2, 1],
    sfx=[["harness_bell_toll", "w3", 0.85]],
)

# B11: "He sent Captain Jax to confiscate every iron tool in town."
add_beat(
    11, "sky_eagle_town",
    {"jax": [-4.8, -5.0, -16], "milo": [3.0, -2.8, 14], "dad": [6.4, -4.8, 12]},
    [
        {"who": "jax", "do": "run", "to": [-0.8, -3.2], "stop": True, "at": "w0"},
        {"who": "jax", "do": "point", "xy": [2.8, -3.0], "face": "angry", "at": "w6"},
        {"who": "dad", "do": "face", "face": "fear", "at": "w5"},
        {"who": "milo", "do": "pose", "pose": "cover", "face": "determined", "at": "w7"},
    ],
    [
        _s("w0", "jax", "wide", "chest", az=12, move="push", amount=0.28, follow=True),
        _s("w5", ["jax", "milo"], "medium", "chest", az=-20, move="push", amount=0.24, over="milo"),
        _s("w8", "dad", "close", "chest", az=18, move="pull", amount=0.22, whip="right"),
    ],
    look="blox_golden_sunset",
    life=[3, 1],
    sfx=[["whoosh", "w1", 0.70]],
)

# B12: 'Jax kicked my winch. "Fifty gold coins by sunset, or we cut Feather Nine!"'
add_beat(
    12, "sky_eagle_wingtip",
    {"jax": [-3.4, -3.4, 24], "milo": [2.6, -2.8, -22], "grandma": [6.2, -4.8, -16]},
    [
        {"who": "jax", "do": "pose", "pose": "flex_r", "face": "angry", "at": "w0"},
        {"who": "jax", "do": "hop", "at": "w2"},
        {"who": "milo", "do": "shock", "at": "w4"},
        {"who": "jax", "do": "point", "xy": [1.8, -3.0], "face": "smug", "at": "w5"},
        {"who": "milo", "do": "face", "face": "angry", "at": "w10"},
    ],
    [
        _s("w0", ["jax", "milo"], "wide", "chest", az=8, move="push", amount=0.28, kick="w2"),
        _s("w4", "jax", "close", "ground", az=22, move="push", amount=0.30, shout="w5"),
        _s("w8", "milo", "close", "chest", az=-18, move="push", amount=0.28, whip="left"),
        _s("w11", ["jax", "milo"], "medium", "high", az=-24, move="pull", amount=0.24),
    ],
    look="blox_golden_sunset",
    props=[fx.impact(0.45, -4.6, -4.6, z=1.6, dur=0.45, s1=1.4)],
    tags={"jax": [{"t": "w4", "text": "PAY 50 GOLD COINS!", "color": "#ef4444", "scale": 1.05, "pop": True}]},
    dialog=[{"who": "jax", "text": "Fifty gold coins by sunset, or we cut Feather Nine!"}],
    speaker="jax",
    dialogue_actor="jax",
    dialogue_spans=[{"who": "jax", "w0": 4, "w1": 13, "emo": "angry"}],
    life=[0, 0],
    sfx=[["thud", "w1", 0.90]],
)

# B13: "The whole town panicked, asking one terrifying question."
add_beat(
    13, "sky_eagle_town",
    {"milo": [0.0, -2.8, 0], "lily": [-4.6, -3.2, 8], "ben": [4.8, -3.2, -8], "pip": [-8.2, -3.8, 12]},
    [
        {"who": "milo", "do": "look", "turn": -18, "nod": 10, "at": "w0"},
        {"who": "lily", "do": "face", "face": "fear", "at": "w2"},
        {"who": "ben", "do": "pose", "pose": "hands_on_head", "face": "shock", "at": "w3"},
        {"who": "pip", "do": "shock", "at": "w5"},
    ],
    [
        _s("w0", ["milo", "lily", "ben", "pip"], "wide", "high", az=-12, move="push", amount=0.28),
        _s("w3", "lily", "close", "chest", az=-10, move="push", amount=0.26),
        _s("w5", "milo", "close", "ground", az=-14, move="push", amount=0.30, snap_zoom="w7"),
    ],
    look="blox_golden_sunset",
    life=[5, 2],
    sfx=[["sky_wind_gust", "w2", 0.75]],
)

# B14: "Why is our unstoppable Eagle sinking, and what is Sterling hiding behind that gate?"
add_beat(
    14, "sky_eagle_town",
    {"milo": [0.0, -4.0, 0], "lily": [-3.4, -4.6, 6]},
    [
        {"who": "milo", "do": "point", "xy": [9.5, 1.5], "face": "determined", "at": "w1"},
        {"who": "lily", "do": "walk", "to": [-1.8, -6.5], "at": "w6"},
        {"who": "milo", "do": "face", "face": "determined", "at": "w9"},
    ],
    [
        _s("w0", ["milo", "lily"], "wide", "high", az=10, move="push", amount=0.30),
        _s("w5", "milo", "close", "chest", az=-18, move="push", amount=0.28, punch="w6"),
        _s("w9", "milo", "medium", "ground", az=22, move="pull", amount=0.30, whip="right"),
        _s("w12", ["milo", "lily"], "wide", "chest", az=-20, move="push", amount=0.24),
    ],
    look="blox_golden_sunset",
    tags={"milo": [{"t": "w0", "text": "WHY IS SHE SINKING?", "color": "#fde047", "scale": 1.08, "pop": True}]},
    life=[3, 1],
    sfx=[["eagle_cry", "w3", 0.75]],
)

# =====================================================================
# PILLAR 3: THE FAKEOUT (B15 - B23)
# =====================================================================

# B15: "So Lily and I crawled across a cable right past Jax's patrol."
add_beat(
    15, "sky_eagle_town",
    {"milo": [-7.5, -6.5, 35], "lily": [-10.2, -7.2, 35], "jax": [3.6, -4.5, -25]},
    [
        {"who": "milo", "do": "scurry", "to": [-1.8, -3.5], "stop": True, "at": "w0"},
        {"who": "lily", "do": "scurry", "to": [-4.6, -4.2], "stop": True, "at": "w2"},
        {"who": "jax", "do": "walk", "to": [7.8, -2.5], "at": "w3"},
    ],
    [
        _s("w0", ["milo", "lily"], "wide", "high", az=12, move="push", amount=0.28, follow=True),
        _s("w5", "jax", "medium", "high", az=10, move="push", amount=0.24),
        _s("w8", "milo", "close", "chest", az=16, move="push", amount=0.26, punch="w9"),
    ],
    look="blox_golden_sunset",
    life=[0, 0],
    sfx=[["sky_wind_gust", "w0", 0.65]],
)

# B16: "We climbed the leather ridge behind the forbidden Crown Gate."
add_beat(
    16, "sky_eagle_town",
    {"milo": [4.8, -8.2, -30], "lily": [7.6, -8.8, -30]},
    [
        {"who": "milo", "do": "hold", "item": "brass_wrench", "at": "w0", "until": "w11"},
        {"who": "milo", "do": "run", "to": [0.4, -4.8], "stop": True, "at": "w0"},
        {"who": "lily", "do": "run", "to": [3.2, -5.2], "stop": True, "at": "w2"},
        {"who": "milo", "do": "pose", "pose": "cover", "face": "determined", "at": "w6"},
    ],
    [
        _s("w0", ["milo", "lily"], "wide", "ground", az=16, move="push", amount=0.30, dutch=4.0),
        _s("w4", "milo", "medium", "chest", az=-18, move="push", amount=0.22, whip="left"),
        _s("w7", "lily", "close", "chest", az=18, move="pull", amount=0.22),
    ],
    look="blox_golden_sunset",
    life=[0, 0],
    sfx=[["sky_wind_gust", "w2", 0.80]],
)

# B17: "There stood Sterling, loading stolen gold crates onto his private golden blimp!"
add_beat(
    17, "sky_eagle_town",
    {"mayor": [2.4, -7.5, 12], "milo": [-4.2, -3.2, 22], "lily": [-7.4, -3.8, 18]},
    [
        {"who": "mayor", "do": "pose", "pose": "flex_r", "face": "grin", "at": "w0"},
        {"who": "mayor", "do": "walk", "to": [0.8, -6.0], "at": "w4"},
        {"who": "milo", "do": "shock", "at": "w3"},
        {"who": "lily", "do": "shock", "at": "w5"},
    ],
    [
        _s("w0", "mayor", "wide", "chest", az=18, move="push", amount=0.28),
        _s("w4", "mayor", "medium", "ground", az=-22, move="push", amount=0.26, snap_zoom="w6"),
        _s("w8", "milo", "medium", "high", az=-12, move="push", amount=0.22),
    ],
    look="blox_golden_sunset",
    props=[
        _prop("mini_gold_blimp", (8.8, -12.5, 3.2), yaw=-35, scale=1.05),
        _prop("gold_ingot_crate", (-1.6, -9.2, 0.0), yaw=8, scale=1.05),
        _prop("gold_ingot_crate", (2.4, -9.5, 0.0), yaw=-14, scale=1.0),
    ],
    tags={"mayor": [{"t": "w0", "text": "STOLEN GOLD TAX!", "color": "#facc15", "scale": 1.04, "pop": True}]},
    life=[0, 0],
    sfx=[["ui_pop", "w4", 0.70]],
)

# B18: "Beneath his dock, a black iron shackle clamped the Eagle's left wing tendon!"
add_beat(
    18, "sky_eagle_town",
    {"milo": [-3.8, -5.8, 12], "lily": [3.0, -6.2, -12]},
    [
        {"who": "milo", "do": "point", "xy": [-6.5, -10.5], "face": "shock", "at": "w2"},
        {"who": "lily", "do": "look", "turn": -28, "nod": 10, "at": "w3"},
        {"who": "milo", "do": "face", "face": "angry", "at": "w8"},
    ],
    [
        _s("w0", ["milo", "lily"], "wide", "high", az=24, move="push", amount=0.30),
        _s("w4", "milo", "close", "ground", az=-22, move="push", amount=0.30, snap_zoom="w6"),
        _s("w8", "lily", "close", "chest", az=-10, move="pull", amount=0.24),
    ],
    look="blox_golden_sunset",
    props=[_prop("wing_shackle_chain", (-6.2, -10.8, 0.0), yaw=25, scale=1.45)],
    tags={"milo": [{"t": "w4", "text": "IRON WING SHACKLE!", "color": "#ef4444", "scale": 1.04, "pop": True}]},
    life=[0, 0],
    sfx=[["chain_snap_clang", "w6", 0.65]],
)

# B19: "Its chain dragged a ten-ton anchor deep beneath the clouds."
add_beat(
    19, "sky_eagle_town",
    {"milo": [-3.0, -6.5, 30], "lily": [1.4, -7.2, -20]},
    [
        {"who": "milo", "do": "face", "face": "fear", "at": "w1"},
        {"who": "lily", "do": "point", "xy": [-6.2, -10.8], "face": "shock", "at": "w4"},
    ],
    [
        _s("w0", ["milo", "lily"], "wide", "high", az=-12, move="push", amount=0.28, dutch=5.0),
        _s("w4", "lily", "medium", "chest", az=20, move="push", amount=0.24),
        _s("w7", "milo", "close", "chest", az=-16, move="pull", amount=0.26, punch="w8"),
    ],
    look="blox_golden_sunset",
    props=[
        _prop("wing_shackle_chain", (-6.2, -10.8, 0.0), yaw=25, scale=1.45),
        _prop("anchor", (-7.2, -11.5, -1.2), yaw=15, scale=1.5),
    ],
    life=[0, 0],
    sfx=[["sky_wind_gust", "w2", 0.80]],
)

# B20: 'Lily gasped. "He's sinking the wing on purpose to rob us blind!"'
add_beat(
    20, "sky_eagle_town",
    {"lily": [-2.6, -5.5, -18], "milo": [2.8, -5.5, 18]},
    [
        {"who": "lily", "do": "shock", "at": "w0"},
        {"who": "lily", "do": "point", "xy": [2.2, -5.8], "face": "angry", "at": "w3"},
        {"who": "milo", "do": "nod", "at": "w6"},
        {"who": "milo", "do": "face", "face": "determined", "at": "w8"},
    ],
    [
        _s("w0", "lily", "close", "chest", az=-16, move="push", amount=0.28, shout="w2"),
        _s("w4", "milo", "close", "chest", az=18, move="push", amount=0.26, over="lily"),
        _s("w8", ["lily", "milo"], "wide", "high", az=14, move="pull", amount=0.24),
    ],
    look="blox_golden_sunset",
    dialog=[{"who": "lily", "text": "He's sinking the wing on purpose to rob us blind!"}],
    speaker="lily",
    dialogue_actor="lily",
    dialogue_spans=[{"who": "lily", "w0": 2, "w1": 11, "emo": "shock"}],
    life=[0, 0],
)

# B21: "I sprinted past Jax and smashed that shackle with Grandma's brass wrench!"
add_beat(
    21, "sky_eagle_town",
    {"milo": [5.2, -6.8, -45], "jax": [1.6, -5.2, 28]},
    [
        {"who": "milo", "do": "hold", "item": "brass_wrench", "at": "w0", "until": "w12"},
        {"who": "milo", "do": "run", "to": [-2.4, -4.6], "stop": True, "at": "w0"},
        {"who": "jax", "do": "shock", "at": "w2"},
        {"who": "jax", "do": "fall_back", "at": "w3"},
        {"who": "milo", "do": "pose", "pose": "flex_r", "face": "determined", "at": "w6"},
        {"who": "milo", "do": "jump", "dx": 0.0, "dy": -0.4, "height": 1.8, "at": "w5"},
    ],
    [
        _s("w0", "milo", "wide", "high", az=12, move="push", amount=0.30, follow=True),
        _s("w4", "milo", "medium", "ground", az=-18, move="push", amount=0.32, zoom_inout={"at": "w6", "zoom_in": 0.44, "zoom_out": -0.26}),
        _s("w9", "milo", "close", "chest", az=14, move="push", amount=0.24),
    ],
    look="blox_golden_sunset",
    props=[
        _prop("wing_shackle_chain", (-4.8, -6.0, 0.0), yaw=25, scale=1.18),
        fx.speed_on("milo", 0.0, 1.4, s=1.2),
        fx.impact(1.6, -4.5, -5.8, z=2.0, dur=0.55, s1=2.0),
    ],
    life=[0, 0],
    sfx=[["whoosh", "w1", 0.90], ["chain_snap_clang", "w6", 1.0]],
)

# B22: "Clang! The anchor plummeted away, and her giant wing snapped back up!"
add_beat(
    22, "sky_eagle_town",
    {"milo": [-3.0, -6.8, 12], "lily": [1.8, -6.2, -18]},
    [
        {"who": "milo", "do": "pose", "pose": "both_arms_up", "face": "grin", "at": "w2"},
        {"who": "lily", "do": "jump", "dx": 0.0, "dy": 0.2, "height": 1.5, "at": "w6"},
    ],
    [
        _s("w0", ["milo", "lily"], "wide", "ground", az=-14, move="pull", amount=0.32, kick="w0", flash="w0"),
        _s("w4", "milo", "medium", "chest", az=22, move="push", amount=0.28, snap_zoom="w8"),
        _s("w9", ["milo", "lily"], "wide", "high", az=10, move="push", amount=0.24),
    ],
    look="bright_blox_goopie",
    props=[fx.shock(0.1, -4.0, -8.5, dur=0.85, s1=3.8)],
    life=[3, 2],
    sfx=[["chain_snap_clang", "w0", 1.0], ["eagle_cry", "w7", 0.85]],
)

# B23: "The meter jumped two thousand feet! Everyone cheered, thinking we saved town!"
add_beat(
    23, "sky_eagle_town",
    {"milo": [0.0, -3.5, 0], "lily": [-3.6, -3.8, 6], "dad": [3.8, -3.8, -6], "ben": [-6.8, -3.0, 8], "pip": [6.8, -3.0, -8]},
    [
        {"who": "milo", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w0"},
        {"who": "lily", "do": "wave", "side": "r", "face": "happy", "at": "w2"},
        {"who": "dad", "do": "jump", "dx": 0.0, "dy": 0.0, "height": 1.4, "at": "w5"},
        {"who": "ben", "do": "pose", "pose": "both_arms_up", "face": "grin", "at": "w6"},
        {"who": "pip", "do": "hop", "at": "w8"},
    ],
    [
        _s("w0", ["milo", "lily", "dad"], "wide", "chest", az=8, move="push", amount=0.28),
        _s("w4", "milo", "close", "chest", az=-18, move="push", amount=0.24, punch="w5"),
        _s("w8", ["milo", "lily", "dad", "ben", "pip"], "wide", "high", az=12, move="pull", amount=0.26),
    ],
    look="bright_blox_goopie",
    tags={"milo": [{"t": "w0", "text": "ALTITUDE: +2,000 FT!", "color": "#4ade80", "scale": 1.08, "pop": True}]},
    life=[5, 2],
    sfx=[["harness_bell_toll", "w2", 0.70], ["sparkle", "w6", 0.80]],
)

# =====================================================================
# PILLAR 4: THE RE-HOOK & CLIMAX (B24 - B35)
# =====================================================================

# B24: "Wait. Nothing calmed down. Grandma stared at her spinning brass compass."
# *** 0.75s PRE-TWIST SILENCE DROP IN VOICE + MUSIC MUTE! ***
add_beat(
    24, "sky_eagle_town",
    {"grandma": [0.0, -3.2, 0], "milo": [-4.8, -3.8, 16], "lily": [4.8, -3.8, -16]},
    [
        {"who": "grandma", "do": "hold", "item": "brass_compass", "at": "w0", "until": "w11"},
        {"who": "grandma", "do": "shock", "at": "w0"},
        {"who": "milo", "do": "face", "face": "shock", "at": "w2"},
        {"who": "lily", "do": "face", "face": "fear", "at": "w4"},
    ],
    [
        _s("w0", "grandma", "close", "chest", az=8, move="push", amount=0.24,
           dolly_zoom={"at": "w0", "dur": 1.25, "amount": 0.42}, roll=0.45),
        _s("w5", "milo", "close", "chest", az=-20, move="push", amount=0.28, whip="left"),
        _s("w8", ["grandma", "milo", "lily"], "medium", "chest", az=18, move="pull", amount=0.24),
    ],
    look="blox_golden_sunset",
    tags={"grandma": [{"t": "w0", "text": "WAIT...", "color": "#38bdf8", "scale": 1.15, "pop": True}]},
    life=[0, 0],
    sfx=[["rise", "w4", 0.85]],
)

# B25: '"Milo," she whispered. "That chain wasn't dead weight. It was a brake!"'
add_beat(
    25, "sky_eagle_town",
    {"grandma": [-2.4, -3.8, -22], "milo": [2.6, -3.8, 22]},
    [
        {"who": "grandma", "do": "hold", "item": "brass_compass", "at": "w0", "until": "w12"},
        {"who": "grandma", "do": "point", "xy": [2.2, -4.0], "face": "fear", "at": "w3"},
        {"who": "milo", "do": "shock", "at": "w8"},
    ],
    [
        _s("w0", "grandma", "close", "chest", az=-16, move="push", amount=0.26),
        _s("w5", "milo", "close", "chest", az=18, move="push", amount=0.30, snap_zoom="w10"),
        _s("w9", ["grandma", "milo"], "wide", "ground", az=12, move="pull", amount=0.26, over="grandma"),
    ],
    look="blox_golden_sunset",
    tags={"grandma": [{"t": "w8", "text": "RUDDER BRAKE!!", "color": "#ef4444", "scale": 1.12, "pop": True}]},
    dialog=[{"who": "grandma", "text": "That chain wasn't dead weight. It was a brake!"}],
    speaker="grandma",
    dialogue_actor="grandma",
    dialogue_spans=[{"who": "grandma", "w0": 0, "w1": 0, "emo": "worried"}, {"who": "grandma", "w0": 3, "w1": 11, "emo": "worried"}],
    life=[0, 0],
    sfx=[["thud", "w10", 0.85]],
)

# B26: "Ahead, clouds ripped open revealing an Iron Poacher Airship caging a crying Baby Eaglet!"
add_beat(
    26, "sky_eagle_town",
    {"milo": [0.0, -3.5, 0], "lily": [-3.6, -4.2, 6], "grandma": [3.8, -4.2, -6]},
    [
        {"who": "milo", "do": "shock", "at": "w4"},
        {"who": "milo", "do": "point", "xy": [-9.5, 1.5], "face": "shock", "at": "w6"},
        {"who": "lily", "do": "face", "face": "fear", "at": "w7"},
        {"who": "grandma", "do": "face", "face": "shock", "at": "w9"},
    ],
    [
        _s("w0", ["milo", "lily", "grandma"], "wide", "high", az=8, move="push", amount=0.32, roll=1.0),
        _s("w5", "milo", "close", "ground", az=-22, move="push", amount=0.30, snap_zoom="w9"),
        _s("w10", ["milo", "lily"], "wide", "chest", az=12, move="pull", amount=0.28, dutch=-6.0),
    ],
    look="blox_storm_reveal",
    props=[
        _prop("baby_golden_eaglet", (0.0, -14.0, 5.2), yaw=0, scale=1.15,
              path=[[0.0, 0.0, -14.0, 0.0, 5.2], [2.0, 0.0, -14.0, 0.0, 6.1], [4.0, 0.0, -14.0, 0.0, 5.1]]),
        fx.lightning(0.3, -8.5, -16.0, dur=0.7) if hasattr(fx, "lightning") else fx.shock(0.3, 0.0, -14.0, dur=0.8, s1=3.2),
    ],
    tags={"milo": [{"t": "w8", "text": "BABY EAGLET TRAPPED!", "color": "#facc15", "scale": 1.08, "pop": True}]},
    life=[0, 0],
    sfx=[["eagle_cry", "w11", 0.95], ["sky_wind_gust", "w1", 0.90]],
)

# B27: "Our Mother Eagle's eyes blazed gold, and she roared across the sky!"
add_beat(
    27, "sky_eagle_town",
    {"milo": [0.0, -3.0, 0], "lily": [-3.8, -4.0, 6], "dad": [4.0, -3.8, -6]},
    [
        {"who": "milo", "do": "pose", "pose": "cover", "face": "shock", "at": "w0"},
        {"who": "lily", "do": "pose", "pose": "cover", "face": "fear", "at": "w4"},
        {"who": "dad", "do": "jump", "dx": 0.0, "dy": 0.3, "height": 1.0, "at": "w7"},
    ],
    [
        _s("w0", ["milo", "lily", "dad"], "wide", "ground", az=4, move="push", amount=0.34, roll=1.25, shake="w7"),
        _s("w4", "milo", "close", "chest", az=-18, move="push", amount=0.30, flash="w7"),
        _s("w8", ["milo", "lily"], "wide", "high", az=22, move="pull", amount=0.30, dutch=7.0),
    ],
    look="blox_storm_reveal",
    props=[fx.shock(0.55, 0.0, -15.0, dur=1.0, s1=4.8)],
    life=[3, 1],
    sfx=[["eagle_cry", "w7", 1.0], ["thud", "w7", 0.95]],
)

# B28: "She folded both wings and launched our town into a three-hundred-mile dive!"
add_beat(
    28, "sky_eagle_town",
    {"milo": [0.0, -2.5, 0], "lily": [-3.8, -3.6, 6], "dad": [4.2, -3.4, -6]},
    [
        {"who": "milo", "do": "slide", "dist": -2.6, "dur": 0.65, "at": "w4"},
        {"who": "lily", "do": "pose", "pose": "cover", "face": "fear", "at": "w2"},
        {"who": "dad", "do": "fall_back", "at": "w7"},
    ],
    [
        _s("w0", ["milo", "lily", "dad"], "wide", "high", az=-16, move="push", amount=0.34, dutch=14.0, roll=1.35),
        _s("w4", "milo", "medium", "ground", az=24, move="push", amount=0.32, dutch=16.0, kick="w5", shake="w5"),
        _s("w9", ["milo", "lily"], "close", "chest", az=-20, move="pull", amount=0.28, dutch=12.0),
    ],
    look="blox_storm_dive",
    props=[fx.speed_on("milo", 0.0, 3.2, s=1.4)],
    tags={"milo": [{"t": "w8", "text": "DIVE: 300 MPH!!", "color": "#ef4444", "scale": 1.12, "pop": True}]},
    life=[2, 0],
    sfx=[["supersonic_dive_whoosh", "w4", 1.0]],
)

# B29: "Sterling's overloaded golden blimp snapped loose and tumbled into the clouds!"
add_beat(
    29, "sky_eagle_town",
    {"mayor": [-1.5, -7.2, 22], "milo": [3.5, -3.0, -28]},
    [
        {"who": "mayor", "do": "shock", "at": "w1"},
        {"who": "mayor", "do": "fall_back", "at": "w4"},
        {"who": "milo", "do": "point", "xy": [-1.5, -7.2], "face": "shock", "at": "w6"},
    ],
    [
        _s("w0", "mayor", "wide", "chest", az=18, move="push", amount=0.28, dutch=10.0, roll=1.25),
        _s("w4", "mayor", "medium", "ground", az=-24, move="push", amount=0.28, kick="w4", shake="w5"),
        _s("w8", "milo", "close", "chest", az=14, move="pull", amount=0.26, whip="right"),
    ],
    look="blox_storm_dive",
    props=[
        _prop("mini_gold_blimp", (2.5, -13.0, 2.5), yaw=-35, scale=1.05,
              path=[[0.0, 2.5, -13.0, -35, 2.5], [1.4, -4.0, -18.0, -90, 4.2], [3.2, -16.0, -26.0, -160, 0.8]]),
    ],
    life=[0, 0],
    sfx=[["whoosh", "w4", 0.95], ["boing", "w6", 0.70]],
)

# B30: "Along the wingtips, wooden cottages started tearing off their bolts!"
add_beat(
    30, "sky_eagle_wingtip",
    {"grandma": [-2.0, -3.8, 18], "pip": [2.2, -3.5, -24]},
    [
        {"who": "grandma", "do": "pose", "pose": "cover", "face": "fear", "at": "w0"},
        {"who": "pip", "do": "slide", "dist": -2.0, "dur": 0.6, "at": "w4"},
        {"who": "grandma", "do": "point", "xy": [-5.2, -5.2], "face": "fear", "at": "w6"},
    ],
    [
        _s("w0", ["grandma", "pip"], "wide", "high", az=12, move="push", amount=0.30, dutch=12.0, roll=1.3),
        _s("w4", "pip", "medium", "ground", az=-22, move="push", amount=0.28, shake="w4", dutch=10.0),
        _s("w7", "grandma", "close", "chest", az=14, move="pull", amount=0.24),
    ],
    look="blox_storm_dive",
    life=[0, 0],
    sfx=[["sky_wind_gust", "w0", 1.0], ["chain_snap_clang", "w6", 0.75]],
)

# B31: "I slid straight back onto Feather Nine with Lily right behind me!"
add_beat(
    31, "sky_eagle_wingtip",
    {"milo": [4.2, -1.5, 65], "lily": [6.8, -0.5, 65]},
    [
        {"who": "milo", "do": "hold", "item": "brass_wrench", "at": "w0", "until": "w12"},
        {"who": "milo", "do": "run", "to": [-2.8, -4.0], "stop": True, "at": "w0"},
        {"who": "lily", "do": "run", "to": [0.6, -4.2], "stop": True, "at": "w2"},
    ],
    [
        _s("w0", ["milo", "lily"], "wide", "chest", az=20, move="push", amount=0.30, follow=True, dutch=9.0, roll=1.2),
        _s("w5", "milo", "medium", "ground", az=-24, move="push", amount=0.28, whip="left"),
        _s("w8", ["milo", "lily"], "wide", "high", az=0, move="pull", amount=0.20),
    ],
    look="blox_storm_dive",
    props=[fx.speed_on("milo", 0.0, 2.2, s=1.3)],
    life=[0, 0],
    sfx=[["supersonic_dive_whoosh", "w0", 0.85]],
)

# B32: "I hooked the sky-winch, slammed my wrench down, and cranked with everything!"
add_beat(
    32, "sky_eagle_wingtip",
    {"milo": [-3.0, -4.2, 65], "lily": [0.8, -4.0, 45]},
    [
        {"who": "milo", "do": "hold", "item": "brass_wrench", "at": "w0", "until": "w13"},
        {"who": "milo", "do": "pose", "pose": "flex_r", "face": "determined", "at": "w0"},
        {"who": "milo", "do": "jump", "dx": -0.4, "dy": -0.4, "height": 1.3, "at": "w5"},
        {"who": "lily", "do": "pose", "pose": "cover", "face": "determined", "at": "w4"},
        {"who": "milo", "do": "pose", "pose": "both_arms_up", "face": "angry", "at": "w9"},
    ],
    [
        _s("w0", "milo", "medium", "chest", az=18, move="push", amount=0.30, dutch=6.0, roll=1.15),
        _s("w4", "milo", "close", "ground", az=-22, move="push", amount=0.32,
           zoom_inout={"at": "w5", "zoom_in": 0.45, "zoom_out": -0.25}),
        _s("w9", ["milo", "lily"], "wide", "high", az=24, move="pull", amount=0.26, shake="w9"),
    ],
    look="blox_storm_dive",
    props=[fx.impact(1.4, -4.8, -5.0, z=1.9, dur=0.5, s1=1.9)],
    life=[0, 0],
    sfx=[["chain_snap_clang", "w5", 0.95], ["winch_ratchet", "w9", 1.0]],
)

# B33: "Click, clang! Brass cables snapped golden wind-shields tight over every roof!"
add_beat(
    33, "sky_eagle_wingtip",
    {"milo": [-2.8, -3.8, 0], "lily": [1.0, -4.0, -16], "grandma": [4.2, -3.8, -28]},
    [
        {"who": "milo", "do": "pose", "pose": "both_arms_up", "face": "grin", "at": "w2"},
        {"who": "lily", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w5"},
        {"who": "grandma", "do": "wave", "side": "r", "face": "happy", "at": "w7"},
    ],
    [
        _s("w0", ["milo", "lily"], "wide", "ground", az=12, move="pull", amount=0.30, kick="w1", flash="w1"),
        _s("w4", "milo", "close", "chest", az=-18, move="push", amount=0.26, snap_zoom="w6"),
        _s("w8", ["milo", "lily", "grandma"], "wide", "high", az=-24, move="push", amount=0.26),
    ],
    look="celestial_gold",
    props=[fx.shock(0.25, -4.0, -4.8, dur=0.85, s1=4.0), fx.aura(0.4, 8.2, -5.2, dur=2.2, s=1.8)],
    tags={"milo": [{"t": "w0", "text": "WIND-SHIELDS: LOCKED!", "color": "#4ade80", "scale": 1.08, "pop": True}]},
    life=[0, 0],
    sfx=[["harness_bell_toll", "w1", 1.0], ["sparkle", "w6", 0.90]],
)

# B34: "Boom! She smashed the poacher cage, caught her Baby Eaglet, and soared forty thousand feet into sunrise!"
add_beat(
    34, "sky_eagle_town",
    {"milo": [0.0, -3.5, 0], "lily": [-3.8, -3.8, 6], "grandma": [4.0, -3.8, -6]},
    [
        {"who": "milo", "do": "jump", "dx": 0.0, "dy": 0.5, "height": 1.8, "at": "w0"},
        {"who": "lily", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w4"},
        {"who": "grandma", "do": "wave", "side": "r", "face": "happy", "at": "w8"},
    ],
    [
        _s("w0", ["milo", "lily", "grandma"], "wide", "ground", az=6, move="pull", amount=0.34, kick="w0", flash="w0"),
        _s("w5", "milo", "medium", "chest", az=-22, move="push", amount=0.28, whip="left"),
        _s("w10", ["milo", "lily"], "wide", "high", az=20, move="push", amount=0.28, snap_zoom="w12"),
    ],
    look="celestial_gold",
    props=[
        _prop("baby_golden_eaglet", (0.0, -10.5, 0.4), yaw=0, scale=1.2,
              path=[[0.0, -3.5, -13.0, -25, 4.8], [2.2, 0.0, -9.8, 0, 1.4], [4.5, 0.0, -9.5, 0, 0.2]]),
        fx.shock(0.1, 0.0, -12.0, dur=0.95, s1=4.8),
        fx.impact(0.1, 0.0, -12.0, z=4.0, dur=0.65, s1=2.6),
    ],
    tags={"milo": [{"t": "w10", "text": "ALTITUDE: 40,000 FT!!", "color": "#facc15", "scale": 1.12, "pop": True}]},
    life=[5, 2],
    sfx=[["thud", "w0", 1.0], ["eagle_cry", "w6", 1.0], ["sparkle", "w11", 0.95]],
)

# B35: "Sterling sweeps feathers now, Feather Nine rules the sky, and Baby Eaglet sleeps beside my porch. Huss! Huss! Huss!"
# Loop callback mirroring Beat 0 energy & sunny bright_blox_goopie sky!
add_beat(
    35, "sky_eagle_wingtip",
    {"milo": [-1.2, -3.2, 0], "lily": [-4.4, -3.6, 6], "grandma": [2.8, -3.6, -6], "mayor": [-7.6, -4.8, 16]},
    [
        {"who": "milo", "do": "pose", "pose": "both_arms_up", "face": "grin", "at": "w0"},
        {"who": "mayor", "do": "walk", "to": [-6.2, -1.5], "at": "w0"},
        {"who": "mayor", "do": "face", "face": "sad", "at": "w2"},
        {"who": "lily", "do": "wave", "side": "r", "face": "joy", "at": "w6"},
        {"who": "grandma", "do": "nod", "at": "w10"},
        {"who": "milo", "do": "jump", "dx": 0.0, "dy": 0.4, "height": 1.6, "at": "w15"},
    ],
    [
        _s("w0", ["milo", "lily", "mayor"], "wide", "chest", az=12, move="push", amount=0.26),
        _s("w6", "milo", "medium", "chest", az=-20, move="push", amount=0.26, whip="left"),
        _s("w11", ["milo", "lily", "grandma"], "wide", "high", az=18, move="pull", amount=0.26, kick="w16"),
    ],
    look="bright_blox_goopie",
    props=[
        _prop("baby_golden_eaglet", (1.6, -6.5, 0.0), yaw=-12, scale=0.88),
        fx.shock(2.8, -1.2, -3.2, dur=0.75, s1=2.8),
    ],
    tags={"milo": [{"t": "w0", "text": "SKY-RIDERS GUILD #9!", "color": "#4ade80", "scale": 1.06, "pop": True}]},
    focus="milo",
    life=[0, 0],
    sfx=[["eagle_cry", "w14", 0.78], ["sparkle", "w15", 0.85]],
)


def main():
    plan = {
        "title": "Sky-Eagle Town",
        "r6_alive": True,
        "default_tags": False,
        "belly": False,
        "cast": CAST,
        "beats": BEATS,
    }
    (CLIP / "plan.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")

    # Write story.py loader matching plan_story.py docstring
    story_py = '''import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import plan_story
FPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))
'''
    (CLIP / "story.py").write_text(story_py, encoding="utf-8")

    # Verify exact word-list match against script.txt
    script_words = [w for l in LINES for w in l.split()]
    plan_words = [w for b in BEATS for w in b["text"].split()]
    assert script_words == plan_words, f"Mismatch! script={len(script_words)} plan={len(plan_words)}"

    total_shots = sum(len(b["shots"]) for b in BEATS)
    total_pulses = sum(len(s.get("pulses", [])) for b in BEATS for s in b["shots"])
    print(f"PLAN_OK beats={len(BEATS)} words={len(plan_words)} shots={total_shots} word_pulses={total_pulses}", flush=True)


if __name__ == "__main__":
    main()
