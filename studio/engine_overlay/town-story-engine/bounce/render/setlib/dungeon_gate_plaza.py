"""dungeon_gate_plaza: Widescreen 16:9 Shattered Castle Gate Plaza & S-Rank Abyssal Rift."""
import math

import proplib as PL
from sets import Batch, _noise_mat, emit_mat, mat, occluder, plane, point


def build(rng, lk):
    stone_gnd = _noise_mat("dgp_ground", "#28263b", "#373450", scale=18.0, rough=0.78, bump=0.20)
    plane("dgp_base", -900, -900, 900, 900, 0.0, stone_gnd)
    cobble = _noise_mat("dgp_cobble", "#43405c", "#565375", scale=24.0, rough=0.66, bump=0.18)
    obs = mat("dgp_obs", "#141122", 0.42)
    abyss_v = emit_mat("dgp_viol", "#a855f7", 4.2)
    abyss_c = emit_mat("dgp_cyan", "#38bdf8", 3.8)
    ember = emit_mat("dgp_ember", "#fb7185", 4.0)

    B = Batch("dgp_plaza")
    B.box((0.0, 1.0, 0.03), (120.0, 18.0, 0.07), cobble)
    B.cone((0.0, -3.5, 0.04), 19.0, 19.0, 0.08, cobble, sides=36)
    # Shattered S-Rank Rift Crater & glowing abyssal fault lines radiating outward
    B.cone((0.0, -14.5, 0.08), 8.2, 7.6, 0.35, obs, sides=24)
    B.cone((0.0, -14.5, 0.26), 6.2, 6.2, 0.08, abyss_v, sides=24)
    for ang_deg, ln in ((-62, 14.0), (-28, 16.5), (0, 15.0), (31, 16.0), (65, 13.5)):
        ar = math.radians(ang_deg)
        cx, cy = -math.sin(ar) * (ln * 0.5 + 3.0), -14.5 + math.cos(ar) * (ln * 0.5 + 2.0)
        B.box((cx, cy, 0.09), (0.36, ln, 0.05), abyss_v if ang_deg % 2 else abyss_c, yaw=ang_deg)

    # Clusters of giant faceted Mana Crystals erupting around the Gate & ramparts
    for cx, cy, sc, col in (
        (-8.8, -13.2, 1.35, abyss_v), (8.8, -13.2, 1.35, abyss_v),
        (-13.5, -8.5, 1.05, abyss_c), (13.5, -8.5, 1.05, abyss_c),
        (-21.0, -11.5, 1.45, abyss_v), (21.0, -11.5, 1.45, abyss_v),
        (-28.5, -5.0, 1.15, ember), (28.5, -5.0, 1.15, ember),
    ):
        C = Batch("dgp_crys")
        C.cone((cx, cy, 0.0), 1.1 * sc, 0.06, 4.4 * sc, col, sides=6, rot=0.3)
        C.cone((cx - 0.9 * sc, cy + 0.5 * sc, 0.0), 0.72 * sc, 0.05, 2.9 * sc, col, sides=6, rot=0.9)
        C.cone((cx + 0.85 * sc, cy + 0.4 * sc, 0.0), 0.68 * sc, 0.05, 2.6 * sc, abyss_c, sides=6, rot=1.4)
        occluder(C.build())
    B.build()

    # Towering Forma S-Rank Abyssal Portal Gate Monolith centerpiece at (0, -15.2)
    gate_ob = PL.build("fx_portal_gate")
    gate_ob.location = (0.0, -15.2, 0.25)
    gate_ob.scale = (1.55, 1.55, 1.55)
    point((0.0, -13.2, 5.8), "#c084fc", 920.0, 2.0)
    point((0.0, -11.0, 2.5), "#38bdf8", 460.0, 1.2)

    # Breached Castle Outer Ramparts, Siege Ballistas & Watchtowers spanning -48..+48 (for 16:9 widescreen!)
    for sx in (-1, 1):
        PL.fantasy_cc0("castle_kit/Models/GLB format/tower-square.glb", (sx * 14.5, -19.5, 0.0), yaw=sx * -8, scale=13.0)
        PL.fantasy_cc0("castle_kit/Models/GLB format/wall.glb", (sx * 25.5, -20.5, 0.0), yaw=0, scale=11.0)
        PL.fantasy_cc0("castle_kit/Models/GLB format/tower-square.glb", (sx * 36.5, -19.5, 0.0), yaw=sx * -14, scale=12.5)
        PL.fantasy_cc0("castle_kit/Models/GLB format/siege-ballista.glb", (sx * 19.5, -9.8, 0.08), yaw=sx * -22, scale=4.5, occ=True)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/pillar_broken.gltf.glb", (sx * 9.8, -9.2, 0.05), yaw=sx * 35, scale=2.8, occ=True)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/torch.gltf.glb", (sx * 11.2, -5.2, 0.08), yaw=0, scale=2.6, occ=True)
        point((sx * 11.2, -5.2, 4.2), "#ffa94d", 320.0, 0.9)

    # Plaza Benches matching SEATS["dungeon_gate_plaza"] (-13.5, 2.4) & (13.5, 2.4)
    for bx in (-13.5, 13.5):
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/bench.gltf.glb", (bx, 2.4, 0.06), yaw=0, scale=2.3, occ=True)

    # Medieval town skyline & mountains behind the breached ramparts
    for hx, hy, yaw, mdl, sc in (
        (-32.0, -38.0, 18, "kaykit_medieval/Models/objects/gltf/house.gltf.glb", 11.0),
        (32.0, -38.0, -18, "kaykit_medieval/Models/objects/gltf/barracks.gltf.glb", 11.0),
        (-52.0, -32.0, 32, "kaykit_medieval/Models/objects/gltf/watchtower.gltf.glb", 12.0),
        (52.0, -32.0, -32, "kaykit_medieval/Models/objects/gltf/watchtower.gltf.glb", 12.0),
        (0.0, -88.0, 0, "kaykit_medieval/Models/objects/gltf/mountain.gltf.glb", 28.0),
        (-74.0, -76.0, 25, "kaykit_medieval/Models/objects/gltf/mountain.gltf.glb", 24.0),
        (74.0, -76.0, -25, "kaykit_medieval/Models/objects/gltf/mountain.gltf.glb", 24.0),
    ):
        PL.fantasy_cc0(mdl, (hx, hy, 0.0), yaw=yaw, scale=sc, shadows=False)
