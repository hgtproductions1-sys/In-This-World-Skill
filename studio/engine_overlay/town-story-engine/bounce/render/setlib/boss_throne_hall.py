"""boss_throne_hall: Widescreen 16:9 Underground Abyssal Sovereign Throne Chamber."""
import math

import proplib as PL
from sets import Batch, _noise_mat, cutaway, emit_mat, mat, occluder, plane, point


def build(rng, lk):
    obs_flr = _noise_mat("bth_floor", "#171429", "#241f3d", scale=20.0, rough=0.45, bump=0.14)
    plane("bth_base", -120, -120, 120, 120, 0.0, obs_flr)
    stone = _noise_mat("bth_stone", "#1f1b33", "#2d284a", scale=22.0, rough=0.64)
    gold = mat("bth_gold", "#eab308", 0.28, emit=0.35)
    crimson = emit_mat("bth_red", "#f43f5e", 4.2)
    violet = emit_mat("bth_viol", "#a855f7", 4.4)
    cyan = emit_mat("bth_cyan", "#38bdf8", 3.8)

    B = Batch("bth_cathedral")
    # Grand battle causeway + glowing abyssal rune sigil inlaid in the center
    B.box((0.0, -2.0, 0.03), (12.0, 32.0, 0.06), stone)
    B.cone((0.0, -1.5, 0.045), 11.5, 11.5, 0.05, stone, sides=36)
    for i in range(20):
        a = 2 * math.pi * i / 20
        B.box((10.5 * math.cos(a), -1.5 + 10.5 * math.sin(a), 0.08), (1.3, 0.28, 0.04),
              violet if i % 2 == 0 else crimson, yaw=math.degrees(a) + 90)
    # Flanking glowing mana chasms/fissures at x = +-16
    for sx in (-1, 1):
        B.box((sx * 16.0, -2.0, 0.02), (3.4, 30.0, 0.04), violet)
        B.box((sx * 16.0, -2.0, 0.035), (1.4, 29.0, 0.04), cyan)

    # Stepped Sovereign Throne Dais at y = -11.5..-17.5
    for st_i in range(4):
        B.box((0.0, -13.6 - st_i * 0.7, 0.22 + st_i * 0.42), (16.5 - st_i * 1.4, 5.2 - st_i * 0.6, 0.44), stone)
    # Towering Horned Obsidian Throne matching SEATS["boss_throne_hall"]["throne"] ((0, -14.2), h=2.35)
    B.box((0.0, -14.3, 2.05), (3.6, 2.4, 0.85), stone)
    B.build()

    TB = Batch("bth_throne_back")
    TB.box((0.0, -15.3, 4.85), (3.8, 0.55, 6.2), stone)
    TB.cone((-1.85, -15.3, 7.6), 0.36, 0.04, 2.4, crimson, sides=6)
    TB.cone((1.85, -15.3, 7.6), 0.36, 0.04, 2.4, crimson, sides=6)
    TB.cone((0.0, -15.3, 8.0), 0.44, 0.04, 2.9, gold, sides=6)
    occluder(TB.build())

    # Back cathedral wall spanning -38..+38 with towering abyssal rose window (cutaway if camera goes behind y=-18)
    BW = Batch("bth_back")
    BW.box((0.0, -19.5, 12.0), (76.0, 1.5, 24.0), stone)
    BW.cone((0.0, -18.7, 13.5), 5.6, 5.6, 0.28, violet, sides=24, rot=0.2)
    cutaway(BW.build(), (0.0, -18.2, 5.0), (0, 1, 0))

    # Side & front cutaway walls so wide 16:9 angles never clip
    for sx in (-1, 1):
        SW = Batch("bth_side_" + ("L" if sx < 0 else "R"))
        SW.box((sx * 34.0, -2.0, 12.0), (1.5, 36.0, 24.0), stone)
        cutaway(SW.build(), (sx * 32.8, -2.0, 5.0), (-sx, 0, 0))
    FW = Batch("bth_front")
    FW.box((0.0, 16.0, 12.0), (68.0, 1.2, 24.0), stone)
    cutaway(FW.build(), (0.0, 15.0, 5.0), (0, -1, 0))

    # Abyssal Altar matching SURFACES["boss_throne_hall"]["abyss_altar"] ((0, -7.6), z=3.15)
    AL = Batch("bth_altar")
    AL.box((0.0, -7.6, 1.45), (5.6, 2.6, 2.90), stone)
    AL.box((0.0, -7.6, 3.02), (6.2, 2.8, 0.26), gold)
    AL.box((0.0, -6.22, 1.65), (3.8, 0.14, 1.5), violet)
    occluder(AL.build())

    # 8 Towering KayKit Dungeon Columns, Banners & Brazier Torches across the wide hall
    for sx in (-1, 1):
        for py in (-13.0, -5.5, 2.0, 9.5):
            PL.fantasy_cc0("kaykit_dungeon/Models/gltf/pillar.gltf.glb", (sx * 12.2, py, 0.0), yaw=0, scale=4.2, occ=True)
            PL.fantasy_cc0("kaykit_dungeon/Models/gltf/torchWall.gltf.glb", (sx * 11.2, py, 6.2), yaw=-sx * 90, scale=2.4)
            point((sx * 10.2, py, 6.8), "#c084fc" if py < 0 else "#ff8a4c", 360.0, 1.1)
        for bx in (8.5, 19.5, 27.5):
            PL.fantasy_cc0("kaykit_dungeon/Models/gltf/banner.gltf.glb", (sx * bx, -18.3, 13.5), yaw=0, scale=3.2)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/chest_rare.gltf.glb", (sx * 7.8, -13.2, 0.45), yaw=sx * -25, scale=2.4, occ=True)

    point((0.0, -12.5, 9.5), "#e879f9", 950.0, 2.2)
    point((0.0, -2.0, 8.5), "#a5b4fc", 620.0, 1.6)
