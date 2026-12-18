"""kr_crimson_gate_bridge: Monumental 16:9 Dimensional Abyssal Gate Fortress Bridge & Chasm Vanguard Line."""
import math

import proplib as PL
import world_vista as WV
from sets import Batch, _noise_mat, emit_mat, mat, occluder, point


def build(rng, lk):
    WV.build_world_vista(rng, lk, theme="crimson_chasm", clear_rx=34.0, clear_ry=27.0)

    stone = _noise_mat("kcg_stone", "#282538", "#3b3552", scale=22.0, rough=0.22, bump=0.10)
    dark_obs = _noise_mat("kcg_obs", "#141020", "#211a33", scale=26.0, rough=0.20, bump=0.08)
    crimson_em = emit_mat("kcg_crim", "#ff2e4c", 4.2)
    violet_em = emit_mat("kcg_viol", "#a855f7", 3.8)
    cyan_em = emit_mat("kcg_cyan", "#38bdf8", 3.4)

    B = Batch("kcg_bridge")
    # Glowing Abyssal Chasm below the fortress bridge sides
    B.box((-30.0, -2.0, -3.5), (22.0, 56.0, 0.2), violet_em)
    B.box((30.0, -2.0, -3.5), (22.0, 56.0, 0.2), crimson_em)

    # Massive Stone Fortress Causeway & Raid Plaza (-22..+22 x -26..+22)
    B.box((0.0, -2.0, -0.9), (44.0, 48.0, 2.0), stone)
    B.cone((0.0, -1.5, 0.12), 16.5, 16.5, 0.08, dark_obs, sides=40)
    # Glowing frontline raid containment seal ring
    for i in range(20):
        a = 2.0 * math.pi * i / 20.0
        B.box((14.0 * math.cos(a), -1.5 + 14.0 * math.sin(a), 0.17), (1.6, 0.36, 0.04),
              crimson_em if i % 2 == 0 else violet_em, yaw=math.degrees(a) + 90.0)

    # Bridge Parapet Walls & Broken Battlements along x = +-21.5
    for sx in (-1, 1):
        for ky in range(-5, 5):
            yy = ky * 4.8
            B.box((sx * 21.2, yy, 0.95), (1.5, 3.6, 1.7), stone)
            B.box((sx * 21.2, yy, 2.05), (1.8, 1.4, 0.55), dark_obs)

    # Vanguard Barricade Altar matching SURFACES["kr_crimson_gate_bridge"]["vanguard_barricade"]
    VB = Batch("kcg_barricade")
    VB.box((0.0, -6.4, 1.25), (4.8, 2.2, 2.50), dark_obs)
    VB.box((0.0, -6.4, 2.58), (5.2, 2.5, 0.22), stone)
    VB.box((0.0, -5.25, 1.35), (3.6, 0.14, 1.2), cyan_em)
    occluder(VB.build())

    # Colossal 13-Meter Myth-Rank Dimensional Rift Gate Archway at y = -19.5!
    B.box((-6.2, -19.5, 5.8), (2.6, 2.6, 11.6), dark_obs)
    B.box((6.2, -19.5, 5.8), (2.6, 2.6, 11.6), dark_obs)
    B.box((0.0, -19.5, 11.8), (16.4, 3.0, 2.2), dark_obs)
    for k_r, (rad_g, col_g) in enumerate(((5.2, crimson_em), (3.9, violet_em), (2.5, crimson_em), (1.2, violet_em))):
        for seg in range(20):
            ang = 2.0 * math.pi * seg / 20.0
            B.box((rad_g * math.cos(ang), -19.2 + 0.05 * k_r, 6.0 + rad_g * math.sin(ang)),
                  (0.85, 0.22, 0.32), col_g, yaw=0.0)
    # Jagged Abyssal Crystal Fangs erupting beside the Dimensional Gate
    for sx in (-1, 1):
        B.cone((sx * 10.8, -17.5, 0.0), 1.6, 0.08, 7.2, crimson_em, sides=6)
        B.cone((sx * 14.2, -15.2, 0.0), 1.2, 0.06, 5.2, violet_em, sides=6)

    B.build()

    # Flanking Fortress Towers, Siege Ballistae, Shattered Pillars & Benches
    for sx in (-1, 1):
        PL.fantasy_cc0("castle_kit/Models/GLB format/tower-square.glb", (sx * 20.5, -19.5, 0.1), yaw=0, scale=14.0)
        PL.fantasy_cc0("castle_kit/Models/GLB format/siege-ballista.glb", (sx * 16.5, -10.5, 0.15), yaw=sx * 18, scale=4.2, occ=True)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/pillar_broken.gltf.glb", (sx * 18.0, 0.5, 0.12), yaw=sx * 35, scale=2.8, occ=True)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/bench.gltf.glb", (sx * 13.5, 2.4, 0.12), yaw=0, scale=2.3, occ=True)
        PL.fantasy_cc0("kaykit_halloween/addons/kaykit_halloween_bits/Assets/gltf/post_lantern.gltf",
                       (sx * 19.2, 7.2, 0.12), yaw=0, scale=2.5, occ=True)
        point((sx * 10.8, -16.5, 5.5), "#ff3b5c", 520.0, 1.8, shadow=False)
    point((0.0, -16.8, 7.2), "#c026d3", 860.0, 2.4, shadow=False)
