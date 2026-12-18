"""clockwork_tower: Widescreen 16:9 Grand Chrono-Arcane Clock Tower Plaza & Time Boulevard."""
import math

import proplib as PL
import sets_school as K
from sets import Batch, _noise_mat, emit_mat, mat, occluder, plane, point


def build(rng, lk):
    pave = _noise_mat("ct_pave", "#33394f", "#454d69", scale=20.0, rough=0.68, bump=0.14)
    plane("ct_ground", -900, -900, 900, 900, 0.0, pave)
    marble = _noise_mat("ct_marble", "#e2e8f0", "#f1f5f9", scale=22.0, rough=0.46)
    brass = mat("ct_brass", "#d97706", 0.26, emit=0.25)
    gold_glow = emit_mat("ct_gold", "#fde047", 4.2)
    cyan_glow = emit_mat("ct_cyan", "#38bdf8", 4.0)
    dark_iron = mat("ct_iron", "#1e293b", 0.38)

    B = Batch("ct_plaza")
    # Giant inlaid 12-Hour Sundial / Clockwork Compass Plaza Floor
    B.cone((0.0, -1.5, 0.03), 19.0, 19.0, 0.08, marble, sides=40)
    B.cone((0.0, -1.5, 0.08), 14.8, 14.8, 0.05, pave, sides=36)
    for i in range(12):
        a = 2 * math.pi * i / 12
        B.box((12.6 * math.cos(a), -1.5 + 12.6 * math.sin(a), 0.12), (0.85, 2.2, 0.04),
              gold_glow if i % 3 == 0 else cyan_glow, yaw=math.degrees(a))
    B.box((0.0, 10.5, 0.03), (130.0, 9.0, 0.07), marble)

    # Grand Chrono Spire Clock Tower at (0, -22.5)
    B.box((0.0, -22.5, 8.5), (10.5, 9.5, 17.0), dark_iron)
    B.box((0.0, -22.5, 18.0), (11.6, 10.6, 2.2), brass)
    B.cone((0.0, -22.5, 19.1), 6.2, 0.3, 7.5, brass, sides=8)
    for gz in (4.5, 9.5, 14.5):
        B.box((-5.3, -22.5, gz), (0.35, 9.8, 0.45), brass)
        B.box((5.3, -22.5, gz), (0.35, 9.8, 0.45), brass)
    B.build()

    # Giant Glowing Forma Clockface mounted high on the Chrono Tower front (y = -17.4, z = 9.8)!
    tower_clock = PL.build("fx_chrono_clockface")
    tower_clock.location = (0.0, -17.3, 8.5)
    tower_clock.scale = (1.55, 1.55, 1.55)
    K.text("CHRONO BANK", (0.0, -17.4, 5.4), 1.15, "#7dd3fc", emit=2.8)
    point((0.0, -15.5, 12.5), "#38bdf8", 880.0, 1.9)
    point((0.0, -15.5, 6.0), "#fde047", 540.0, 1.4)

    # Central Chrono Pedestal matching SURFACES["clockwork_tower"]["chrono_pedestal"] ((0, -5.6), z=3.00)
    CP = Batch("ct_pedestal")
    CP.box((0.0, -5.6, 1.38), (4.0, 2.2, 2.76), dark_iron)
    CP.box((0.0, -5.6, 2.88), (4.6, 2.5, 0.24), brass)
    CP.box((0.0, -4.42, 1.55), (2.6, 0.14, 1.2), cyan_glow)
    occluder(CP.build())

    # Flanking Chrono Guild Arcades, Market Stalls, Watchtowers & Streetlamps across -48..+48 (16:9 widescreen!)
    for sx in (-1, 1):
        PL.fantasy_cc0("castle_kit/Models/GLB format/wall-doorway.glb", (sx * 12.0, -21.5, 0.0), yaw=0, scale=10.5)
        PL.fantasy_cc0("castle_kit/Models/GLB format/tower-square.glb", (sx * 22.5, -21.0, 0.0), yaw=0, scale=12.5)
        PL.fantasy_cc0("kaykit_medieval/Models/objects/gltf/market.gltf.glb", (sx * 24.0, -11.5, 0.0), yaw=sx * -25, scale=9.5, occ=True)
        PL.fantasy_cc0("kaykit_medieval/Models/objects/gltf/house.gltf.glb", (sx * 36.5, -22.0, 0.0), yaw=sx * -12, scale=11.5)
        PL.fantasy_cc0("kaykit_medieval/Models/objects/gltf/mill.gltf.glb", (sx * 48.0, -25.0, 0.0), yaw=sx * -20, scale=11.5, shadows=False)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/bench.gltf.glb", (sx * 12.0, 2.0, 0.08), yaw=0, scale=2.2, occ=True)

        # Brass & Time-Crystal Lampposts creating golden-cyan bokeh
        for lx, ly in ((sx * 16.5, -6.5), (sx * 19.5, 6.5)):
            LP = Batch("ct_lamp")
            LP.cone((lx, ly, 0.05), 0.55, 0.35, 0.8, brass, sides=8)
            LP.box((lx, ly, 4.2), (0.30, 0.30, 7.2), dark_iron)
            LP.box((lx, ly, 8.1), (0.95, 0.95, 1.2), cyan_glow if ly < 0 else gold_glow)
            occluder(LP.build())
            point((lx, ly, 8.2), "#7dd3fc" if ly < 0 else "#ffd966", 340.0, 1.0)
