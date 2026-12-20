"""jjk_domain_purgatory: Domain Expansion — Iron Coffin Purgatory arena (open +Y fourth wall)."""
import math

import proplib as PL
import world_vista as WV
from sets import Batch, _noise_mat, emit_mat, occluder, point


def build(rng, lk):
    WV.build_world_vista(rng, lk, theme="citadel", clear_rx=36.0, clear_ry=28.0)

    mirror = _noise_mat("jdp_mirror", "#261220", "#3a192c", scale=20.0, rough=0.12, bump=0.05)
    bone = _noise_mat("jdp_bone", "#cfc4b2", "#a89d8a", scale=14.0, rough=0.68, bump=0.12)
    obsidian = _noise_mat("jdp_obs", "#19111b", "#291a2e", scale=22.0, rough=0.45, bump=0.08)
    crimson = emit_mat("jdp_crim", "#ff1e42", 4.6)
    violet = emit_mat("jdp_viol", "#9333ea", 3.8)

    B = Batch("jdp_arena")
    # 36m crimson blood-mirror circular arena + dark stepped ring
    B.cone((0.0, -2.5, 0.01), 22.0, 22.0, 0.08, mirror, sides=48)
    B.cone((0.0, -2.5, 0.06), 14.5, 14.5, 0.05, obsidian, sides=48)
    B.cone((0.0, -2.5, 0.09), 10.2, 10.2, 0.04, mirror, sides=48)

    # Flush glowing Domain seal segments around arena perimeter
    for i in range(24):
        a = 2.0 * math.pi * i / 24.0
        B.box((12.4 * math.cos(a), -2.5 + 12.4 * math.sin(a), 0.13), (1.35, 0.30, 0.025),
              crimson if i % 2 == 0 else violet, yaw=math.degrees(a) + 90.0)

    # Monolithic curved bone ribs & obsidian pillars strictly around sides & rear (|x| >= 11.8 or y <= -8.5)
    rib_angles = [18, 42, 68, 112, 138, 162, 198, 342]
    for deg in rib_angles:
        rad = math.radians(deg)
        rx = 16.5 * math.cos(rad)
        ry = -2.5 + 16.5 * math.sin(rad)
        if ry > 4.5:
            continue  # Keep +Y fourth wall 100% open!
        PB = Batch(f"jdp_rib_{deg}")
        PB.box((rx, ry, 0.6), (2.2, 2.2, 1.2), obsidian)
        PB.cone((rx, ry, 1.2), 0.92, 0.36, 9.8, bone, sides=8)
        PB.box((rx, ry, 6.2), (1.2, 0.4, 0.4), crimson, yaw=deg)
        occluder(PB.build())

    B.build()

    # Hero Malevolent Skull Shrine centerpiece at (0, -10.8)
    sh = PL.build("malevolent_skull_shrine")
    sh.location = (0.0, -10.8, 0.08)
    sh.scale = (1.35, 1.35, 1.35)
    point((0.0, -7.8, 4.8), "#ff2e4c", 620.0, 2.2, shadow=False)

    # Flanking glowing Stone Toro Lanterns & Ofuda boundary obelisks
    for sx in (-1, 1):
        op = PL.build("floating_ofuda_pillar")
        op.location = (sx * 11.2, -9.2, 0.08)
        op.scale = (1.18, 1.18, 1.18)
        point((sx * 12.5, -2.5, 5.2), "#a855f7", 360.0, 1.6, shadow=False)
        lt = PL.build("stone_toro_lantern")
        lt.location = (sx * 13.5, 1.5, 0.08)
        lt.scale = (1.12, 1.12, 1.12)
        point((sx * 13.5, 1.5, 3.0), "#ff6b6b", 260.0, 1.1, shadow=False)
