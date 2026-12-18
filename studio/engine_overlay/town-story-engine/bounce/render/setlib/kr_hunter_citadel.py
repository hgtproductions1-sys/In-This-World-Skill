"""kr_hunter_citadel: Flagship 16:9 Korean Light Novel Imperial Hunter Citadel & Constellation Coliseum."""
import math

import proplib as PL
import sets_school as K
import world_vista as WV
from sets import Batch, _noise_mat, emit_mat, mat, occluder, point


def build(rng, lk):
    is_dawn = "dawn" in lk.get("name", "")
    # Complete 360-degree outer Imperial city, pine forests, jagged 3D mountains, mist & celestial sky
    WV.build_world_vista(rng, lk, theme="citadel", clear_rx=35.0, clear_ry=27.0)

    # Wet rain-slicked dark-slate & granite courtyard tiles (low roughness catches specular highlights & SSR!)
    wet_rough = 0.34 if is_dawn else 0.19
    granite = _noise_mat("khc_granite", "#323d52" if not is_dawn else "#cfd8e8",
                         "#46546e" if not is_dawn else "#e5ecf7", scale=24.0, rough=wet_rough, bump=0.08)
    obsidian = _noise_mat("khc_obs", "#182030", "#243046", scale=26.0, rough=wet_rough * 0.9, bump=0.06)
    trim_gold = mat("khc_gold", "#eab308", 0.24, emit=0.32)
    rune_cyan = emit_mat("khc_rcyan", "#38bdf8", 3.4)
    rune_gold = emit_mat("khc_rgold", "#fde047", 3.6)
    brazier_fire = emit_mat("khc_fire", "#ff7b29", 4.6)

    B = Batch("khc_courtyard")
    # Vast stone citadel plaza (-36..+36 x -26..+22) + inlaid 12-Constellation Zodiac Arena
    B.box((0.0, -2.0, 0.01), (72.0, 48.0, 0.08), granite)
    B.cone((0.0, -1.5, 0.05), 18.5, 18.5, 0.08, obsidian, sides=48)
    B.cone((0.0, -1.5, 0.10), 14.2, 14.2, 0.05, granite, sides=48)
    B.cone((0.0, -1.5, 0.13), 10.6, 10.6, 0.04, obsidian, sides=36)

    # 24 inlaid Constellation Zodiac segments & 12 radial star spokes
    for i in range(24):
        a = 2.0 * math.pi * i / 24.0
        B.box((12.4 * math.cos(a), -1.5 + 12.4 * math.sin(a), 0.155), (1.35, 0.32, 0.03),
              rune_cyan if i % 2 == 0 else rune_gold, yaw=math.degrees(a) + 90.0)
        if i % 2 == 0:
            B.box((6.2 * math.cos(a), -1.5 + 6.2 * math.sin(a), 0.152), (0.20, 8.2, 0.025),
                  rune_cyan if i % 4 == 0 else rune_gold, yaw=math.degrees(a) + 90.0)

    # 3-Tier Coliseum Amphitheater Stands on Left (-25), Right (+25), and Rear (-16)
    for tier in range(3):
        B.box((0.0, -15.5 - tier * 1.6, 0.22 + tier * 0.42), (48.0 - tier * 2.0, 2.6, 0.44), granite)
        for sx in (-1, 1):
            B.box((sx * (23.5 + tier * 1.5), -1.5, 0.22 + tier * 0.42), (2.4, 26.0 - tier * 2.0, 0.44), granite)

    # Heavy Iron Training Post & Scarred Strike Dummy at x = -11.5, y = -8.5 (for midnight 10,000-swing training!)
    TP = Batch("khc_train_post")
    TP.box((-11.5, -8.5, 0.35), (1.9, 1.9, 0.7), obsidian)
    TP.cone((-11.5, -8.5, 0.7), 0.48, 0.42, 3.8, mat("khc_iron_post", "#262d3d", 0.55), sides=12)
    TP.box((-11.5, -8.5, 3.1), (1.65, 0.36, 0.36), trim_gold)
    occluder(TP.build())

    # Central Constellation Awakening Altar matching SURFACES["kr_hunter_citadel"]["constellation_altar"]
    AL = Batch("khc_altar")
    AL.box((0.0, -6.9, 1.38), (4.6, 2.5, 2.76), obsidian)
    AL.box((0.0, -6.9, 2.88), (5.2, 2.8, 0.28), granite)
    AL.box((0.0, -5.60, 1.55), (3.2, 0.14, 1.5), rune_gold)
    AL.cone((0.0, -7.8, 3.05), 0.55, 0.06, 2.4, rune_cyan, sides=6)
    occluder(AL.build())

    # 8 Towering Rune Pillars + Warm Blazing Fire Braziers (warm amber key-bounce vs cool storm blue!)
    PILLARS = ((-16.8, -10.5), (16.8, -10.5), (-20.8, -1.5), (20.8, -1.5),
               (-17.5, 7.8), (17.5, 7.8), (-9.2, -13.8), (9.2, -13.8))
    for idx_p, (px, py) in enumerate(PILLARS):
        PB = Batch("khc_pillar_%d" % idx_p)
        PB.box((px, py, 0.5), (2.2, 2.2, 1.0), granite)
        PB.cone((px, py, 1.0), 0.82, 0.62, 6.4, obsidian, sides=8)
        PB.box((px, py, 7.55), (1.8, 1.8, 0.35), trim_gold)
        PB.cone((px, py, 7.75), 0.68, 0.35, 0.55, obsidian, sides=8)
        PB.cone((px, py, 8.15), 0.52, 0.06, 0.95, brazier_fire, sides=7)
        occluder(PB.build())
        # Non-shadow decorative warm point light for fast render + warm/cool cinematic contrast!
        if idx_p < 6:
            point((px, py, 8.8), "#ff9442", 340.0, 1.1, shadow=False)

    B.build()

    # Monumental Citadel Fortress Gatehouse & Twin Bastion Wings (-46..+46)
    PL.fantasy_cc0("castle_kit/Models/GLB format/tower-square-arch.glb", (0.0, -24.0, 1.1), yaw=0, scale=13.5)
    for sx in (-1, 1):
        PL.fantasy_cc0("castle_kit/Models/GLB format/wall.glb", (sx * 12.0, -24.0, 1.1), yaw=0, scale=11.5)
        PL.fantasy_cc0("castle_kit/Models/GLB format/tower-square.glb", (sx * 23.0, -22.8, 1.1), yaw=0, scale=14.2)
        PL.fantasy_cc0("castle_kit/Models/GLB format/wall.glb", (sx * 34.0, -23.5, 0.6), yaw=sx * -10, scale=11.0)
        PL.fantasy_cc0("castle_kit/Models/GLB format/tower-hexagon-base.glb", (sx * 33.5, 0.0, 0.5), yaw=sx * -90, scale=11.5)
        PL.fantasy_cc0("castle_kit/Models/GLB format/tower-hexagon-roof.glb", (sx * 33.5, 0.0, 9.2), yaw=sx * -90, scale=11.5)
        PL.fantasy_cc0("castle_kit/Models/GLB format/flag-banner-long.glb", (sx * 7.6, -20.2, 6.8), yaw=90, scale=3.8)
        PL.fantasy_cc0("castle_kit/Models/GLB format/flag-banner-long.glb", (sx * 23.0, -15.8, 7.8), yaw=90, scale=4.0)
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/weaponRack.gltf.glb", (sx * 15.2, -14.2, 1.15), yaw=0, scale=2.5, occ=True)
        PL.fantasy_cc0("kaykit_halloween/addons/kaykit_halloween_bits/Assets/gltf/lantern_standing.gltf",
                       (sx * 19.5, 3.8, 0.1), yaw=0, scale=2.3, occ=True)

    # 3D Extruded Citadel Crest on Main Fortress Archway
    K.text("HUNTER CITADEL", (0.0, -19.4, 13.4), 1.28, "#38bdf8" if not is_dawn else "#fef08a", emit=2.8)
    point((0.0, -17.5, 11.2), "#7dd3fc" if not is_dawn else "#ffe08a", 680.0, 1.8, shadow=False)

    # Stone Benches matching SEATS["kr_hunter_citadel"] (-14.5, 2.2) & (14.5, 2.2)
    for bx in (-14.5, 14.5):
        PL.fantasy_cc0("kaykit_dungeon/Models/gltf/bench.gltf.glb", (bx, 2.2, 0.08), yaw=0, scale=2.4, occ=True)
