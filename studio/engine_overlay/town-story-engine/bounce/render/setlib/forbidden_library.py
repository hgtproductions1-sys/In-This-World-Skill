"""forbidden_library: Widescreen 16:9 Towering Grimoire Sanctum & Arcane Archive."""
import math

import proplib as PL
import sets as S
from sets import Batch, _noise_mat, cutaway, emit_mat, mat, occluder, plane, point


def build(rng, lk):
    wood_flr = _noise_mat("fl_wood", "#3c2618", "#4e3220", scale=18.0, rough=0.48, bump=0.12)
    plane("fl_floor", -80, -80, 80, 80, 0.0, wood_flr)
    stone = _noise_mat("fl_stone", "#24223a", "#312e4f", scale=22.0, rough=0.68)
    carpet = _noise_mat("fl_rug", "#5b1636", "#7a1d48", scale=16.0, rough=0.82)
    gold = mat("fl_gold", "#eab308", 0.26, emit=0.35)
    glass_cyan = emit_mat("fl_gcyan", "#38bdf8", 3.2)
    glass_violet = emit_mat("fl_gviol", "#c084fc", 3.0)
    candle_glow = emit_mat("fl_candle", "#fde047", 4.5)

    B = Batch("fl_sanctum")
    # Royal crimson-gold runner carpet & circular rune inlay
    B.box((0.0, -1.0, 0.03), (8.4, 24.0, 0.06), carpet)
    B.cone((0.0, -1.5, 0.045), 7.8, 7.8, 0.05, carpet, sides=32)
    for i in range(16):
        a = 2 * math.pi * i / 16
        B.box((7.2 * math.cos(a), -1.5 + 7.2 * math.sin(a), 0.075), (1.1, 0.24, 0.03),
              candle_glow if i % 2 == 0 else glass_cyan, yaw=math.degrees(a) + 90)

    B.build()

    # Hero back cathedral wall (y = -14.5) with cutaway so reverse shots from behind the altar never hit stone!
    BW = Batch("fl_back")
    BW.box((0.0, -14.8, 10.5), (68.0, 1.2, 21.0), stone)
    for wx, wcol in ((-14.0, glass_violet), (0.0, glass_cyan), (14.0, glass_violet)):
        BW.box((wx, -14.1, 11.2), (5.2, 0.25, 11.5), gold)
        BW.box((wx, -14.0, 11.2), (4.4, 0.28, 10.6), wcol)
    BW.box((0.0, -12.4, 9.4), (62.0, 3.8, 0.45), wood_flr)
    BW.box((0.0, -10.5, 10.2), (62.0, 0.28, 1.5), gold)
    cutaway(BW.build(), (0.0, -13.6, 5.0), (0, 1, 0))

    # Side walls (x = +-26) & front cutaway wall (y = +14) so 360 camera angles never hit walls!
    for sx in (-1, 1):
        SW = Batch("fl_side_" + ("L" if sx < 0 else "R"))
        SW.box((sx * 26.5, -1.0, 10.5), (1.2, 28.0, 21.0), stone)
        cutaway(SW.build(), (sx * 25.5, -1.0, 5.0), (-sx, 0, 0))
    FW = Batch("fl_front")
    FW.box((0.0, 14.5, 10.5), (54.0, 1.0, 21.0), stone)
    cutaway(FW.build(), (0.0, 13.8, 5.0), (0, -1, 0))

    # Towering KayKit Filled Bookcases lining the back, mezzanine, and side wings
    for bx in (-21.0, -10.5, -5.2, 5.2, 10.5, 21.0):
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/bookcaseWideFilled.gltf.glb", (bx, -13.2, 0.0), yaw=0, scale=4.4, occ=True)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/bookcaseWideFilled.gltf.glb", (bx, -13.2, 9.65), yaw=0, scale=4.2, occ=True)
    for sx in (-1, 1):
        for by in (-8.5, -1.5, 5.5):
            PL.fantasy_cc0("kaykit_dungeon/Models/gltf/bookcaseWideFilled.gltf.glb",
                           (sx * 24.4, by, 0.0), yaw=-sx * 90, scale=4.4, occ=True)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/pillar.gltf.glb", (sx * 17.5, -11.5, 0.0), yaw=0, scale=3.6, occ=True)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/torchWall.gltf.glb", (sx * 17.5, -10.0, 5.5), yaw=0, scale=2.4)
        point((sx * 16.5, -8.5, 6.2), "#ffcc70", 380.0, 1.1)

    # Central Altar Lectern matching SURFACES["forbidden_library"]["altar_lectern"] ((0, -5.5), z=3.10)
    AL = Batch("fl_lectern")
    AL.box((0.0, -5.5, 0.22), (5.8, 3.6, 0.44), stone)
    AL.box((0.0, -5.5, 1.65), (4.2, 2.2, 2.50), stone)
    AL.box((0.0, -5.5, 2.98), (4.8, 2.5, 0.24), gold)
    AL.box((0.0, -4.32, 1.75), (2.8, 0.14, 1.4), glass_cyan)
    occluder(AL.build())
    point((0.0, -4.5, 5.8), "#7dd3fc", 520.0, 1.4)

    # Left & Right Study Tables + Benches matching SURFACES & SEATS
    for sx, tx in ((-1, -10.0), (1, 10.0)):
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/tableLarge.gltf.glb", (tx, -1.6, 0.0), yaw=0, scale=2.4, occ=True)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/bookOpenA.gltf.glb", (tx - 0.9, -1.6, 2.96), yaw=18 * sx, scale=2.0, occ=True)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/potionLarge_blue.gltf.glb", (tx + 1.2, -1.8, 2.96), yaw=0, scale=2.0, occ=True)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/bench.gltf.glb", (tx, -3.8, 0.0), yaw=0, scale=2.2, occ=True)

    # Levitating enchanted spellbooks & warm bokeh candle chandeliers overhead
    FL = Batch("fl_floating_candles")
    for i in range(22):
        ang = 2 * math.pi * i / 22
        rad = 6.5 + (i % 3) * 4.2
        cx, cy = rad * math.cos(ang), -2.5 + rad * 0.55 * math.sin(ang)
        cz = 7.2 + (i % 4) * 1.4
        FL.box((cx, cy, cz), (0.20, 0.20, 0.55), gold)
        FL.box((cx, cy, cz + 0.36), (0.24, 0.24, 0.28), candle_glow)
        if i % 4 == 0:
            PL.fantasy_cc0("kaykit_dungeon/Models/gltf/spellBook.gltf.glb", (cx, cy, cz - 1.1), yaw=i * 37, scale=2.1, shadows=False)
    for o in FL.build(shadows=False):
        o.visible_shadow = False
    point((0.0, 1.5, 9.5), "#ffe4a8", 740.0, 1.8)
