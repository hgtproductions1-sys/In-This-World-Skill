"""jjk_weeping_torii_womb: Cursed Womb vermilion torii shrine corridor (open +Y fourth wall)."""
import math

import proplib as PL
import world_vista as WV
from sets import Batch, _noise_mat, emit_mat, occluder, point


def build(rng, lk):
    WV.build_world_vista(rng, lk, theme="citadel", clear_rx=32.0, clear_ry=26.0)

    obs = _noise_mat("jtw_obs", "#1e2030", "#2f304c", scale=22.0, rough=0.14, bump=0.06)
    stone = _noise_mat("jtw_stone", "#32344a", "#4a4466", scale=20.0, rough=0.38, bump=0.10)
    jade = emit_mat("jtw_jade", "#34d399", 3.6)
    violet = emit_mat("jtw_violet", "#a855f7", 3.8)

    B = Batch("jtw_floor")
    # Cracked obsidian mirror floor & raised central shrine causeway
    B.box((0.0, -2.0, 0.01), (60.0, 44.0, 0.08), obs)
    B.box((0.0, -2.0, 0.08), (11.5, 34.0, 0.08), stone)
    # Recessed glowing jade & violet curse-vein runner strips
    for sx in (-6.0, 6.0):
        B.box((sx, -2.0, 0.13), (0.35, 32.0, 0.03), jade if sx < 0 else violet)
    B.build()

    # Shrine altar matching SURFACES["jjk_weeping_torii_womb"]["torii_altar"]
    AL = Batch("jtw_altar")
    AL.box((0.0, -7.0, 1.15), (4.4, 2.2, 2.30), stone)
    AL.box((0.0, -7.0, 2.42), (4.9, 2.5, 0.24), obs)
    AL.box((0.0, -5.85, 1.25), (2.6, 0.12, 1.15), violet)
    occluder(AL.build())

    # Receding vermilion torii avenue toward -Y (completely open +Y camera zone!)
    for idx_t, ty in enumerate((-5.8, -11.4, -17.0, -22.2)):
        tg = PL.build("vermilion_torii_gate")
        tg.location = (0.0, ty, 0.10)
        sc = 1.16 + idx_t * 0.08
        tg.scale = (sc, sc, sc)

    # Flanking glowing CC0 crystal clusters & Stone Toro Lanterns
    for sx in (-1, 1):
        for ly in (-9.5, -2.5, 4.5):
            lt = PL.build("stone_toro_lantern")
            lt.location = (sx * 9.8, ly, 0.08)
            lt.scale = (1.12, 1.12, 1.12)
            point((sx * 9.8, ly, 2.9), "#ffb347", 270.0, 1.1, shadow=False)
        for cy_pos in (-15.0, -9.5):
            PL.fantasy_cc0("crystals/glTF/cristals.glb", (sx * 14.8, cy_pos, 0.05), yaw=sx * 35, scale=0.22)
        op = PL.build("floating_ofuda_pillar")
        op.location = (sx * 10.6, -12.8, 0.08)
        op.scale = (1.15, 1.15, 1.15)
        point((sx * 12.2, -5.0, 4.0), "#c084fc" if sx > 0 else "#34d399", 360.0, 1.6, shadow=False)

    # Stone benches matching SEATS
    for bx in (-12.5, 12.5):
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/bench.gltf.glb", (bx, 2.0, 0.08), yaw=0, scale=2.3, occ=True)
