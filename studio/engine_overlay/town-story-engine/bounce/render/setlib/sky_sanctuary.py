"""sky_sanctuary: Widescreen 16:9 Floating Celestial Cloud Shrine & Soul-Sword Altar."""
import math

import proplib as PL
import sets as S
from sets import Batch, _noise_mat, emit_mat, mat, occluder, plane, point


def build(rng, lk):
    S.skybox = True
    cloud_sea = _noise_mat("ss_cloud_sea", "#fff5e4", "#ffffff", scale=32.0, rough=0.88)
    plane("ss_clouds_base", -950, -950, 950, 950, -6.5, cloud_sea)
    marble = _noise_mat("ss_marble", "#f6f8ff", "#ffffff", scale=18.0, rough=0.40, bump=0.08)
    jade_slate = _noise_mat("ss_slate", "#3b6e8c", "#4d89ad", scale=22.0, rough=0.48)
    gold = mat("ss_gold", "#f59e0b", 0.24, emit=0.40)
    star_gold = emit_mat("ss_sgold", "#fde047", 4.2)
    star_cyan = emit_mat("ss_scyan", "#38bdf8", 3.8)
    cloud_puff = mat("ss_puff", "#fffaf0", 0.82, emit=0.18)

    B = Batch("ss_island")
    # Floating Celestial Marble Sanctuary Island + Underside tapered rock spire
    B.cone((0.0, -1.5, -7.5), 4.0, 23.5, 7.55, jade_slate, sides=32)
    B.cone((0.0, -1.5, 0.0), 23.0, 23.0, 0.14, marble, sides=40)
    B.cone((0.0, -1.5, 0.12), 15.2, 15.2, 0.06, jade_slate, sides=36)
    B.cone((0.0, -1.5, 0.16), 12.6, 12.6, 0.04, marble, sides=36)
    for i in range(24):
        a = 2 * math.pi * i / 24
        B.box((13.9 * math.cos(a), -1.5 + 13.9 * math.sin(a), 0.19), (1.3, 0.30, 0.03),
              star_gold if i % 2 == 0 else star_cyan, yaw=math.degrees(a) + 90)

    # Celestial Sky-Bridge extending back to the Inner Shrine Spire (y = -22..-46)
    for bi in range(4):
        PL.fantasy_cc0("castle_kit/Models/GLB format/bridge-straight.glb", (0.0, -24.5 - bi * 6.2, -5.8), yaw=90, scale=6.8)
    B.cone((0.0, -52.0, -9.0), 3.0, 14.0, 9.2, jade_slate, sides=20)
    B.cone((0.0, -52.0, 0.1), 13.5, 13.5, 0.3, marble, sides=24)
    PL.fantasy_cc0("kaykit_medieval/Models/objects/gltf/castle.gltf.glb", (0.0, -52.0, 0.35), yaw=0, scale=14.0, shadows=False)

    # Central Soul-Sword Pedestal matching SURFACES["sky_sanctuary"]["sword_pedestal"] ((0, -5.25), z=3.05)
    SP = Batch("ss_pedestal")
    SP.cone((0.0, -5.25, 0.18), 3.6, 3.1, 0.55, marble, sides=16)
    SP.box((0.0, -5.25, 1.75), (4.2, 2.4, 2.15), jade_slate)
    SP.box((0.0, -5.25, 2.93), (4.8, 2.7, 0.24), gold)
    SP.box((0.0, -3.88, 1.75), (2.8, 0.14, 1.3), star_gold)
    occluder(SP.build())

    # Grand Celestial Gate Archways & Flanking Floating Sub-Islands (-44..+44 for 16:9 widescreen!)
    PL.fantasy_cc0("castle_kit/Models/GLB format/tower-square-arch.glb", (0.0, -18.8, 0.12), yaw=0, scale=11.5)
    for sx in (-1, 1):
        PL.fantasy_cc0("castle_kit/Models/GLB format/flag-banner-long.glb", (sx * 5.8, -16.2, 5.8), yaw=90, scale=3.6)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/pillar.gltf.glb", (sx * 16.5, -10.5, 0.12), yaw=0, scale=3.8, occ=True)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/pillar.gltf.glb", (sx * 19.5, -0.5, 0.12), yaw=0, scale=3.5, occ=True)
        # Flanking levitating sky islands in widescreen background
        B.cone((sx * 42.0, -26.0, -6.0), 2.5, 10.5, 7.2, jade_slate, sides=16)
        B.cone((sx * 42.0, -26.0, 1.2), 10.2, 10.2, 0.25, marble, sides=16)
        PL.fantasy_cc0("castle_kit/Models/GLB format/tower-square.glb", (sx * 42.0, -26.0, 1.4), yaw=sx * -18, scale=10.5, shadows=False)

    # Volumetric-look 3D Cloud Banks ringing the floating sanctuary across 360 deg
    for i in range(54):
        a = 2 * math.pi * i / 54
        r = rng.uniform(27.0, 88.0)
        cx, cy = r * math.cos(a), -6.0 + r * 0.75 * math.sin(a)
        cz = rng.uniform(-5.5, -1.2)
        w = rng.uniform(7.5, 16.0)
        B.box((cx, cy, cz), (w, w * 0.72, rng.uniform(2.8, 5.2)), cloud_puff, yaw=rng.uniform(0, 180))
    B.build()

    # Stone Benches matching SEATS["sky_sanctuary"] (-11.5, 1.6) & (11.5, 1.6)
    for bx in (-11.5, 11.5):
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/bench.gltf.glb", (bx, 1.6, 0.14), yaw=0, scale=2.2, occ=True)

    # Hovering golden mana lanterns around the sky shrine
    L = Batch("ss_lanterns")
    for lx, ly, lz in ((-14.0, -12.0, 7.2), (14.0, -12.0, 7.2), (-18.0, 3.5, 6.8), (18.0, 3.5, 6.8), (-7.5, -17.0, 9.2), (7.5, -17.0, 9.2)):
        L.box((lx, ly, lz), (0.65, 0.65, 0.95), star_gold)
        point((lx, ly, lz), "#ffe082", 340.0, 1.0)
    for o in L.build(shadows=False):
        o.visible_shadow = False
    point((0.0, -5.2, 6.8), "#fff0a8", 720.0, 1.7)
