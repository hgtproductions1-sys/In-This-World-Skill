"""magic_academy: Widescreen 16:9 Royal Arcane Academy Duel Courtyard & Rune Arena."""
import math

import proplib as PL
import sets as S
import sets_school as K
from sets import Batch, _noise_mat, emit_mat, mat, occluder, plane, point


def build(rng, lk):
    lawn = _noise_mat("ma_lawn", "#52b765", "#6fd07c", scale=18.0, rough=0.88, bump=0.16)
    plane("ma_ground", -900, -900, 900, 900, 0.0, lawn)
    marble = _noise_mat("ma_marble", "#e6ecf7", "#f5f8ff", scale=22.0, rough=0.46, bump=0.10)
    slate = _noise_mat("ma_slate", "#374362", "#48567a", scale=26.0, rough=0.55)
    gold = mat("ma_gold", "#eab308", 0.28, emit=0.35)
    rune_cyan = emit_mat("ma_rcyan", "#38bdf8", 3.6)
    rune_gold = emit_mat("ma_rgold", "#fde047", 3.8)

    B = Batch("ma_arena")
    # Grand circular duel arena + wide 16:9 promenade (-60..+60)
    B.cone((0.0, -1.5, 0.02), 19.5, 19.5, 0.10, marble, sides=40)
    B.cone((0.0, -1.5, 0.08), 14.5, 14.5, 0.06, slate, sides=40)
    B.cone((0.0, -1.5, 0.12), 11.8, 11.8, 0.04, marble, sides=36)
    # Glowing arcane duel ring & cardinal rune spokes inlaid in floor
    for i in range(24):
        a = 2 * math.pi * i / 24
        B.box((13.1 * math.cos(a), -1.5 + 13.1 * math.sin(a), 0.145), (1.3, 0.35, 0.04),
              rune_cyan if i % 2 == 0 else rune_gold, yaw=math.degrees(a) + 90)
    B.box((0.0, 9.5, 0.03), (130.0, 8.0, 0.08), marble)
    B.box((0.0, -18.0, 0.04), (48.0, 14.0, 0.10), marble)
    # Stepped grand colonnade terrace at y = -16
    for s_idx in range(3):
        B.box((0.0, -14.5 - s_idx * 1.4, 0.20 + s_idx * 0.35), (42.0 - s_idx * 2.0, 2.8, 0.36), marble)

    # Central Rune Pedestal matching SURFACES["magic_academy"]["rune_pedestal"] (-2.4..-4.8, z=2.95)
    P = Batch("ma_pedestal")
    P.box((0.0, -6.0, 1.35), (3.8, 2.4, 2.70), slate)
    P.box((0.0, -6.0, 2.82), (4.4, 2.7, 0.26), marble)
    P.box((0.0, -4.72, 1.55), (2.6, 0.14, 1.4), rune_gold)
    occluder(P.build())

    # 6 Arcane Rune Obelisks ringing the arena with hovering mana crystals
    for ox, oy in ((-16.5, -9.5), (16.5, -9.5), (-20.5, -0.5), (20.5, -0.5), (-17.5, 7.5), (17.5, 7.5)):
        OB = Batch("ma_obelisk")
        OB.box((ox, oy, 0.45), (2.2, 2.2, 0.9), marble)
        OB.cone((ox, oy, 0.9), 0.85, 0.55, 6.2, slate, sides=6)
        OB.cone((ox, oy, 7.1), 0.55, 0.04, 1.4, gold, sides=6)
        OB.cone((ox, oy, 9.1), 0.42, 0.04, 0.95, rune_cyan, sides=6)
        occluder(OB.build())
        point((ox, oy, 8.8), "#7dd3fc", 260.0, 0.9)

    B.build()

    # Royal Arcane Academy Castle Facade across -46..+46 for sweeping 16:9 widescreen vistas!
    PL.fantasy_cc0("castle_kit/Models/GLB format/tower-square-arch.glb", (0.0, -23.5, 0.9), yaw=0, scale=12.5)
    for sx in (-1, 1):
        PL.fantasy_cc0("castle_kit/Models/GLB format/wall.glb", (sx * 11.5, -23.5, 0.9), yaw=0, scale=11.0)
        PL.fantasy_cc0("castle_kit/Models/GLB format/tower-square.glb", (sx * 22.0, -22.5, 0.9), yaw=0, scale=13.5)
        PL.fantasy_cc0("castle_kit/Models/GLB format/wall.glb", (sx * 33.0, -23.5, 0.5), yaw=0, scale=10.5)
        PL.fantasy_cc0("castle_kit/Models/GLB format/tower-square.glb", (sx * 43.5, -21.5, 0.5), yaw=sx * -12, scale=12.5)
        PL.fantasy_cc0("castle_kit/Models/GLB format/flag-banner-long.glb", (sx * 7.2, -20.0, 6.5), yaw=90, scale=3.6)
        PL.fantasy_cc0("castle_kit/Models/GLB format/flag-banner-long.glb", (sx * 22.0, -15.5, 7.5), yaw=90, scale=3.8)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/weaponRack.gltf.glb", (sx * 14.0, -14.2, 0.95), yaw=0, scale=2.4, occ=True)

    # Academy title crest & warm lighting on the main archway
    K.text("ARCANE ACADEMY", (0.0, -19.2, 12.6), 1.25, "#fef08a", emit=2.6)
    point((0.0, -17.5, 10.5), "#ffe08a", 820.0, 1.6)

    # Stone Benches matching SEATS["magic_academy"] (-13.0, 1.8) & (13.0, 1.8)
    for bx in (-13.0, 13.0):
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/bench.gltf.glb", (bx, 1.8, 0.08), yaw=0, scale=2.3, occ=True)

    # Floating bokeh mana motes across the background for dreamy 16:9 depth-of-field
    M = Batch("ma_motes")
    for i in range(36):
        ang = i * 0.52
        rad = 18.0 + (i % 5) * 4.5
        mx, my = rad * math.cos(ang), -4.0 + rad * 0.55 * math.sin(ang)
        mz = 3.5 + (i % 6) * 1.8
        M.box((mx, my, mz), (0.28, 0.28, 0.28), rune_gold if i % 2 else rune_cyan)
    for o in M.build(shadows=False):
        o.visible_shadow = False

    # Distant mountain & medieval watchtower horizon (-95..+95)
    for mx, my, sc in ((-75.0, -78.0, 24.0), (0.0, -96.0, 28.0), (78.0, -75.0, 25.0)):
        PL.fantasy_cc0("kaykit_medieval/Models/objects/gltf/mountain.gltf.glb", (mx, my, -0.5), yaw=mx, scale=sc, shadows=False)
    T = Batch("ma_pines")
    leaf, trunk = mat("ma_pine", "#2b6e49", 0.85), mat("ma_trunk", "#5a3a28", 0.9)
    for i in range(64):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(48, 140)
        x, y = math.cos(a) * r, math.sin(a) * r
        if -30 < y < 14 and abs(x) < 46:
            continue
        S.lowpoly_pine(T, x, y, rng.uniform(1.8, 3.1), leaf, trunk, rot=rng.uniform(0, 1))
    T.build()
