"""kr_monarch_sanctum: Ruined Sky-Cathedral & Abyssal Monarch Sakuga Boss Battlefield."""
import math

import proplib as PL
import world_vista as WV
from sets import Batch, _noise_mat, emit_mat, mat, occluder, point


def build(rng, lk):
    WV.build_world_vista(rng, lk, theme="abyss_sanctum", clear_rx=34.0, clear_ry=28.0)

    slate = _noise_mat("kms_slate", "#1c2233", "#2b354f", scale=22.0, rough=0.18, bump=0.10)
    obs = _noise_mat("kms_obs", "#0e111c", "#181e2e", scale=26.0, rough=0.16, bump=0.08)
    gold_m = mat("kms_gold", "#eab308", 0.24, emit=0.35)
    fissure_gold = emit_mat("kms_fgold", "#fde047", 4.0)
    fissure_cyan = emit_mat("kms_fcyan", "#38bdf8", 3.8)
    fissure_red = emit_mat("kms_fred", "#ef4444", 3.8)

    B = Batch("kms_arena")
    # Colossal Circular Ruined Cathedral Duel Floor (-25..+25) with Sovereign vs Monarch Dual Fissure Rings
    B.cone((0.0, -1.5, 0.02), 25.0, 25.0, 0.12, slate, sides=48)
    B.cone((0.0, -1.5, 0.10), 18.2, 18.2, 0.07, obs, sides=48)
    B.cone((0.0, -1.5, 0.15), 12.5, 12.5, 0.04, slate, sides=40)

    for i in range(24):
        a = 2.0 * math.pi * i / 24.0
        col = fissure_cyan if i % 3 == 0 else (fissure_gold if i % 3 == 1 else fissure_red)
        B.box((15.4 * math.cos(a), -1.5 + 15.4 * math.sin(a), 0.175), (1.6, 0.35, 0.035),
              col, yaw=math.degrees(a) + 90.0)

    # Monarch Dais & Throne Ruin at y = -16 (matches SURFACES["kr_monarch_sanctum"]["monarch_dais"])
    for step in range(3):
        B.box((0.0, -14.0 - step * 1.6, 0.25 + step * 0.45), (22.0 - step * 3.0, 3.2, 0.48), obs)

    MD = Batch("kms_dais")
    MD.box((0.0, -8.8, 1.48), (5.0, 2.4, 2.96), obs)
    MD.box((0.0, -8.8, 3.04), (5.6, 2.7, 0.24), slate)
    MD.box((0.0, -7.52, 1.55), (3.6, 0.14, 1.4), fissure_gold)
    occluder(MD.build())

    # 12 Levitating Shattered Monolith Slabs hovering in the storm air around the 360° arena perimeter!
    M_FLOAT = Batch("kms_floating_monoliths")
    for k in range(12):
        ang = 2.0 * math.pi * k / 12.0 + 0.18
        rad = 26.5 + (k % 3) * 4.2
        mx, my = rad * math.cos(ang), -2.0 + rad * math.sin(ang)
        mz = 5.2 + (k % 4) * 2.4
        M_FLOAT.box((mx, my, mz), (2.4, 1.4, 5.2 + (k % 3) * 1.4), obs, yaw=k * 31.0)
        M_FLOAT.box((mx, my, mz + 0.4), (0.35, 1.5, 3.6), fissure_cyan if k % 2 else fissure_red, yaw=k * 31.0)

    B.build()
    M_FLOAT.build(shadows=False)

    # Ring of Shattered Cathedral Arches & Broken Pillars
    PL.fantasy_cc0("kaykit_halloween/addons/kaykit_halloween_bits/Assets/gltf/arch_gate.gltf",
                   (0.0, -19.5, 1.35), yaw=0, scale=4.8)
    for k, ang_d in enumerate((-148, -116, -78, -42, 42, 78, 116, 148)):
        ar = math.radians(ang_d)
        px, py = 21.5 * math.sin(ar), -1.5 - 20.5 * math.cos(ar)
        if k % 2 == 0:
            PL.fantasy_cc0("kaykit_halloween/addons/kaykit_halloween_bits/Assets/gltf/arch.gltf",
                           (px, py, 0.12), yaw=-ang_d, scale=3.8, occ=True)
        else:
            PL.fantasy_cc0("kaykit_dungeon/Models/gltf/pillar_broken.gltf.glb",
                           (px, py, 0.12), yaw=ang_d, scale=3.2, occ=True)

    # Dramatic Rim/Fill Practical Lights (Gold-Cyan Sovereign vs Crimson Monarch!)
    point((-12.0, -8.0, 7.5), "#38bdf8", 520.0, 2.0, shadow=False)
    point((12.0, -8.0, 7.5), "#ef4444", 520.0, 2.0, shadow=False)
    point((0.0, -15.5, 9.5), "#fde047", 780.0, 2.4, shadow=False)
