"""world_vista: Complete 360-degree Multi-Tier 3D World Horizon & Outer City/Mountain Builder.

Eliminates 'small floating island' sets by surrounding any 3D courtyard/bridge/sanctum with:
  1. Multi-ring terrain skirt & rocky foothills out to 450m (zero void edges from any angle).
  2. 360-degree Mid-Ground Outer Imperial City & Rampart District (r = 36m..86m):
     KayKit & Kenney CC0 medieval castles, barracks, watchtowers, houses, markets, walls, banners,
     plus glowing warm/cyan window & watchtower lantern beacons.
  3. 360-degree Forest & Boulder Belt (r = 48m..125m):
     Dense low-poly pines, CC0 forest trees / dead twisted trees, and rocky outcrops.
  4. Continuous 360-degree Jagged 3D Mountain Range + Distant Citadel Spires + Valley Mist Strata (r = 105m..235m)
     + 3D Celestial Moon / Abyssal Eclipse / Golden Dawn Sun high above the mountain skyline.
"""
import math

import proplib as PL
import sets as S
from sets import Batch, _noise_mat, emit_mat, mat, plane


def build_world_vista(rng, lk, theme="citadel", clear_rx=32.0, clear_ry=26.0):
    lk_name = lk.get("name", "kr_storm_night")
    is_crimson = "crimson" in lk_name or theme == "crimson_chasm"
    is_abyss = "abyss" in lk_name or theme == "abyss_sanctum"
    is_dawn = "dawn" in lk_name or "celestial" in lk_name

    # 1. Vast Outer Terrain Skirt (out to 480m)
    if is_abyss or is_crimson:
        ground_m = _noise_mat("wv_ground_" + theme, "#15111f", "#241934", scale=14.0, rough=0.82, bump=0.18)
        rock_m = _noise_mat("wv_rock_" + theme, "#221c30", "#35294a", scale=18.0, rough=0.78)
    elif is_dawn:
        ground_m = _noise_mat("wv_ground_dawn", "#3b6e4c", "#588f64", scale=16.0, rough=0.84, bump=0.15)
        rock_m = _noise_mat("wv_rock_dawn", "#4b5568", "#66738a", scale=18.0, rough=0.76)
    else:
        ground_m = _noise_mat("wv_ground_storm", "#1d2d3a", "#2a3f4d", scale=16.0, rough=0.68, bump=0.16)
        rock_m = _noise_mat("wv_rock_storm", "#2c3648", "#3e4c63", scale=18.0, rough=0.72)

    plane("wv_outer_terrain", -480, -480, 480, 480, -0.08, ground_m)

    # Emissive lantern/window beacon materials (zero shadow cost, rich background depth bokeh!)
    win_warm = emit_mat("wv_win_warm", "#ffbe55" if not is_crimson else "#ff5964", 3.4)
    win_cyan = emit_mat("wv_win_cyan", "#38bdf8" if not is_crimson else "#c084fc", 3.2)

    # 2. 360-Degree Mid-Ground Outer City & Fortress Ring (r = 40m..84m)
    CITY_BUILDINGS = (
        ("kaykit_medieval/Models/objects/gltf/castle.gltf.glb", 13.5),
        ("kaykit_medieval/Models/objects/gltf/barracks.gltf.glb", 12.0),
        ("kaykit_medieval/Models/objects/gltf/watchtower.gltf.glb", 13.0),
        ("kaykit_medieval/Models/objects/gltf/house.gltf.glb", 11.5),
        ("kaykit_medieval/Models/objects/gltf/market.gltf.glb", 11.0),
        ("kaykit_medieval/Models/objects/gltf/mill.gltf.glb", 12.0),
    )
    B_FOOTHILLS = Batch("wv_foothills")
    B_LIGHTS = Batch("wv_city_beacons")

    n_sectors = 12
    for k in range(n_sectors):
        ang = 2.0 * math.pi * k / n_sectors + 0.08 * math.sin(k * 1.7)
        rad = 48.0 + (k % 3) * 11.5
        bx = rad * math.cos(ang)
        by = rad * math.sin(ang)
        if abs(bx) < clear_rx and abs(by) < clear_ry:
            continue
        yaw_center = math.degrees(math.atan2(-bx, -by))
        terrace_h = 0.5 + (k % 3) * 0.85
        # Raised stone district foundation pad so buildings sit on tiered hills
        B_FOOTHILLS.box((bx, by, terrace_h * 0.5 - 0.1), (13.0, 11.0, terrace_h + 0.2), rock_m, yaw=yaw_center)

        if theme == "abyss_sanctum":
            # Shattered Gothic arches, crypts & monolith towers around 360 perimeter
            if k % 2 == 0:
                PL.fantasy_cc0(
                    "kaykit_halloween/addons/kaykit_halloween_bits/Assets/gltf/crypt.gltf",
                    (bx, by, terrace_h), yaw=yaw_center, scale=4.2, shadows=False,
                )
            else:
                PL.fantasy_cc0(
                    "castle_kit/Models/GLB format/tower-hexagon-base.glb",
                    (bx, by, terrace_h), yaw=yaw_center, scale=11.0, shadows=False,
                )
        else:
            b_rel, b_sc = CITY_BUILDINGS[k % len(CITY_BUILDINGS)]
            PL.fantasy_cc0(b_rel, (bx, by, terrace_h), yaw=yaw_center, scale=b_sc, shadows=False)
            # Outer city curtain walls linking watchtowers
            if k % 2 == 0:
                wx = (rad - 6.5) * math.cos(ang + 0.15)
                wy = (rad - 6.5) * math.sin(ang + 0.15)
                if not (abs(wx) < clear_rx and abs(wy) < clear_ry):
                    PL.fantasy_cc0(
                        "kaykit_medieval/Models/objects/gltf/wall_straight.gltf.glb",
                        (wx, wy, 0.0), yaw=yaw_center, scale=10.5, shadows=False,
                    )

        # Glowing city windows & watchtower beacons
        B_LIGHTS.box((bx, by, terrace_h + 4.2 + (k % 3) * 1.4), (0.65, 0.65, 0.95), win_warm if k % 3 else win_cyan, yaw=yaw_center)
        B_LIGHTS.box((bx + 2.6 * math.sin(ang), by - 2.6 * math.cos(ang), terrace_h + 2.6), (0.48, 0.48, 0.72), win_warm, yaw=yaw_center)

    # 3. 360-Degree Forest & Rocky Outcrop Belt (r = 54m..138m)
    T_PINES = Batch("wv_forest_belt")
    if is_abyss or is_crimson:
        leaf_m = mat("wv_pine_dark", "#1f2438", 0.88)
        trunk_m = mat("wv_trunk_dark", "#2a1f2d", 0.92)
    else:
        leaf_m = mat("wv_pine_green", "#214e3d" if not is_dawn else "#2b6e49", 0.85)
        trunk_m = mat("wv_trunk_brown", "#4a3122", 0.90)

    for i in range(84):
        a = 2.0 * math.pi * ((i * 0.6180339) % 1.0)
        r = 54.0 + (i % 11) * 7.8
        tx, ty = r * math.cos(a), r * math.sin(a)
        if abs(tx) < clear_rx + 8.0 and abs(ty) < clear_ry + 8.0:
            continue
        S.lowpoly_pine(T_PINES, tx, ty, 2.0 + (i % 4) * 0.65, leaf_m, trunk_m, rot=(i * 0.37) % 1.0)

    # Featured CC0 3D trees & jagged rock formations closer to midground
    for k in range(10):
        a = 2.0 * math.pi * (k + 0.5) / 10.0
        r = 38.0 + (k % 2) * 8.5
        rx, ry = r * math.cos(a), r * math.sin(a)
        if abs(rx) < clear_rx + 3.0 and abs(ry) < clear_ry + 3.0:
            continue
        if is_abyss or is_crimson:
            PL.fantasy_cc0(
                "kaykit_halloween/addons/kaykit_halloween_bits/Assets/gltf/tree_dead_large.gltf",
                (rx, ry, 0.0), yaw=k * 37.0, scale=2.8 + (k % 3) * 0.5, shadows=False,
            )
        else:
            tree_glb = (
                "kaykit_medieval/Models/objects/gltf/detail_treeA.gltf.glb"
                if k % 2 == 0
                else "kaykit_medieval/Models/objects/gltf/detail_forestA.gltf.glb"
            )
            PL.fantasy_cc0(tree_glb, (rx, ry, 0.0), yaw=k * 41.0, scale=8.5 + (k % 3) * 1.8, shadows=False)

    # 4. Continuous 360-Degree Jagged 3D Mountain Range + Distant Citadel Spires (r = 112m..230m)
    mtn_snow = mat("wv_mtn_crest", "#6d84a8" if not (is_crimson or is_abyss) else "#542846", 0.78)
    for k in range(14):
        ang = 2.0 * math.pi * k / 14.0
        rad = 128.0 + (k % 3) * 26.0
        mx = rad * math.cos(ang)
        my = rad * math.sin(ang)
        sc = 32.0 + (k % 4) * 7.5
        PL.fantasy_cc0(
            "kaykit_medieval/Models/objects/gltf/mountain.gltf.glb",
            (mx, my, -1.2), yaw=math.degrees(ang) + 90.0, scale=sc, shadows=False,
        )
        # Towering secondary 3D procedural jagged ridge peaks behind the KayKit mountains for epic scale
        ang2 = ang + math.pi / 14.0
        rad2 = 188.0 + (k % 2) * 24.0
        px, py = rad2 * math.cos(ang2), rad2 * math.sin(ang2)
        ph = 46.0 + (k % 5) * 10.5
        pw = 38.0 + (k % 3) * 8.5
        B_FOOTHILLS.cone((px, py, -2.0), pw, 1.2, ph, rock_m, sides=5)
        B_FOOTHILLS.cone((px, py, ph * 0.60), pw * 0.39, 0.8, ph * 0.40, mtn_snow, sides=5)

    # 3 Colossal Distant Imperial Citadel Spires piercing the mountain horizon
    spire_glow = emit_mat("wv_spire_beacon", "#38bdf8" if not is_crimson else "#ef4444", 4.2)
    for ang_deg, dist_s, h_s in ((-105.0, 155.0, 56.0), (-72.0, 168.0, 64.0), (118.0, 162.0, 52.0)):
        ar = math.radians(ang_deg)
        sx, sy = dist_s * math.cos(ar), dist_s * math.sin(ar)
        B_FOOTHILLS.cone((sx, sy, 0.0), 7.5, 3.2, h_s, rock_m, sides=6)
        B_FOOTHILLS.cone((sx, sy, h_s), 3.6, 0.3, 14.0, mtn_snow, sides=6)
        B_LIGHTS.box((sx, sy, h_s + 2.0), (2.2, 2.2, 5.5), spire_glow)

    B_FOOTHILLS.build(shadows=False)
    T_PINES.build(shadows=False)
    for o in B_LIGHTS.build(shadows=False):
        o.visible_shadow = False

    # 5. Low Atmospheric 3D Valley Mist Ribbons + 3D Celestial Moon / Eclipse / Dawn Sun Disc
    mist_col = "#8ab4f8" if not (is_crimson or is_abyss) else ("#c026d3" if is_abyss else "#fb7185")
    if is_dawn:
        mist_col = "#fde68a"
    mist_m = emit_mat("wv_valley_mist", mist_col, 0.65, alpha=0.11)
    mist_m["no_haze"] = True
    B_MIST = Batch("wv_mist_strata")
    for k in range(12):
        ang = 2.0 * math.pi * k / 12.0
        mx, my = 92.0 * math.cos(ang), 92.0 * math.sin(ang)
        B_MIST.box((mx, my, 4.5 + (k % 3) * 2.4), (54.0, 8.0, 3.2), mist_m, yaw=math.degrees(ang) + 90.0)
    for o in B_MIST.build(shadows=False):
        o.visible_shadow = False

    # Colossal Celestial Disc high over the rear (-y) mountain range so wide hero shots look cinematic
    B_CEL = Batch("wv_celestial")
    if is_crimson or is_abyss:
        # Blood-Violet Abyssal Eclipse: dark void core + blazing crimson-gold corona ring!
        cor_m = emit_mat("wv_eclipse_corona", "#ff3b5c", 5.2)
        cor_m["no_haze"] = True
        void_m = mat("wv_eclipse_core", "#06030d", 0.95)
        void_m["no_haze"] = True
        B_CEL.cone((18.0, -215.0, 74.0), 17.5, 17.5, 0.8, cor_m, sides=36)
        B_CEL.cone((18.0, -213.5, 74.0), 14.6, 14.6, 1.0, void_m, sides=36)
    elif is_dawn:
        sun_m = emit_mat("wv_dawn_sun", "#fff0b3", 5.6)
        sun_m["no_haze"] = True
        halo_m = emit_mat("wv_dawn_halo", "#ffb86c", 1.8, alpha=0.22)
        halo_m["no_haze"] = True
        B_CEL.cone((-24.0, -215.0, 58.0), 14.0, 14.0, 0.8, sun_m, sides=32)
        B_CEL.cone((-24.0, -216.0, 58.0), 26.0, 26.0, 0.6, halo_m, sides=32)
    else:
        moon_m = emit_mat("wv_storm_moon", "#dbeafe", 3.8)
        moon_m["no_haze"] = True
        halo_m = emit_mat("wv_moon_halo", "#60a5fa", 1.1, alpha=0.16)
        halo_m["no_haze"] = True
        B_CEL.cone((26.0, -215.0, 78.0), 12.5, 12.5, 0.8, moon_m, sides=32)
        B_CEL.cone((26.0, -216.0, 78.0), 22.0, 22.0, 0.6, halo_m, sides=32)
    for o in B_CEL.build(shadows=False):
        o.rotation_euler = (math.radians(90.0), 0.0, 0.0)
        o.visible_shadow = False
