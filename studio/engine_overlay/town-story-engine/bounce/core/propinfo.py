"""Prop library metadata (no Blender). The geometry lives in render/proplib.py; this file says how big each prop is,
whether it can be held, how a hand holds it, and where the furniture surfaces are in each set.

Use in plan.json:
    "props": [{"prop": "cookie_jar", "on": "dining_table", "x": -3},            # sits on the table top
              {"prop": "lamp_broken", "pos": [1.6, -1.0, 0], "yaw": 30}]        # on the floor
    {"who": "leo", "do": "hold", "item": "controller", "at": "w2", "until": "w9"}   # in the right hand
"""

# name: size (x, y, z studs, base at z=0, front = +y), hand: can be held. Held items use the classic Roblox tool
# hold: the right arm points forward and the item sits upright in the fist, its front (+y) pointing away from the
# body (grip computed by grip()). Optional per-item "grip" (x, y, z in arm space) / "hold_rot" overrides.
PROPS = {
    # hand props
    "controller":   dict(size=(1.4, 0.8, 0.45), hand=True),
    "mug":          dict(size=(0.9, 0.7, 0.9), hand=True),
    "knife":        dict(size=(0.25, 2.0, 0.12), hand=True),
    "soda":         dict(size=(0.55, 0.55, 1.0), hand=True),
    "toothbrush":   dict(size=(0.18, 1.5, 0.2), hand=True),
    "ticket":       dict(size=(1.0, 0.04, 0.55), hand=True),
    "remote":       dict(size=(0.4, 1.3, 0.18), hand=True),
    "cookie":       dict(size=(0.6, 0.6, 0.15), hand=True),
    "pizza_slice":  dict(size=(1.0, 1.4, 0.15), hand=True),
    "homework":     dict(size=(1.3, 1.7, 0.12), hand=True),
    "phone":        dict(size=(0.55, 0.12, 0.95), hand=True),          # built in blender_render._hand_item
    "camera":       dict(size=(1.0, 0.6, 0.65), hand=True),
    # table / floor props
    "lamp":         dict(size=(1.4, 1.4, 3.2)),
    "lamp_broken":  dict(size=(3.0, 2.4, 0.6)),
    "mud":          dict(size=(4.5, 3.5, 0.06)),
    "cookie_jar":   dict(size=(1.3, 1.3, 1.7)),
    "plates_broken": dict(size=(3.2, 2.6, 0.2)),
    "plate_stack":  dict(size=(1.6, 1.6, 0.7)),
    "pizza_box":    dict(size=(2.4, 2.4, 0.5), hand=True),          # held flat, like a tray
    "nest":         dict(size=(1.8, 1.8, 0.7)),
    "night_light":  dict(size=(0.5, 0.25, 0.7)),
    "homework_desk": dict(size=(2.2, 1.6, 0.2)),
    "console":      dict(size=(3.0, 1.6, 2.6)),
    "skateboard":   dict(size=(0.9, 2.8, 0.45)),
    "bike":         dict(size=(0.7, 4.6, 3.0)),
    "swing_set":    dict(size=(10.0, 4.0, 7.0)),
    "bleachers":    dict(size=(12.0, 6.0, 4.5)),
    "stairs":       dict(size=(5.0, 6.0, 3.0)),
    "remote_floor": dict(size=(0.4, 1.3, 0.18)),
    "tray":         dict(size=(1.8, 1.3, 0.55), hand=True),
    # cooties (2026-11-19)
    "marker":       dict(size=(0.5, 0.5, 2.7), hand=True),
    "pool_noodle":  dict(size=(0.64, 5.0, 0.64), hand=True, grip=(0.0, 0.0, -1.7)),
    "oven_mitt":    dict(size=(0.9, 0.7, 1.0), hand=True),
    "mailbag":      dict(size=(1.5, 0.6, 1.4), hand=True),
    "microphone":   dict(size=(1.2, 1.2, 4.9)),
    "soccer_ball":  dict(size=(1.3, 1.3, 1.3)),
    "cereal_bowl":  dict(size=(1.6, 1.6, 0.7)),
    "wedding_arch": dict(size=(8.0, 1.0, 7.8)),
    "rocking_chair": dict(size=(2.2, 2.8, 4.0)),
    "shelf_photo":  dict(size=(3.0, 0.9, 1.4)),
    "sandbox":      dict(size=(9.0, 8.4, 0.9)),
    "slide":        dict(size=(3.0, 11.0, 6.4)),
    "jungle_gym":   dict(size=(6.4, 3.4, 5.0)),
    "exam_bed":     dict(size=(2.7, 6.1, 3.2)),
    "medical_cabinet": dict(size=(4.1, 1.7, 5.2)),
    # the maze (2026-11-20)
    "maze_door":    dict(size=(7.4, 2.0, 36.0)),
    "maze_slab":    dict(size=(16.0, 3.0, 36.0)),
    "door_leaf":    dict(size=(3.6, 0.4, 5.6)),
    "statue_broken": dict(size=(4.4, 4.4, 8.4)),
    "puddle":       dict(size=(4.4, 4.4, 0.1)),
    "fallen_slab":  dict(size=(9.0, 7.0, 7.5)),
    "map_paper":    dict(size=(1.5, 0.05, 1.15), hand=True),
    "map_stack":    dict(size=(2.6, 2.0, 9.8)),
    "map_pile":     dict(size=(3.0, 2.0, 0.4)),
    "pizza_box_open": dict(size=(2.4, 2.4, 2.6), hand=True),
    "finish_ribbon": dict(size=(8.4, 0.6, 4.8)),
    # Forma (sculta 0.4.6) pure-Rust 3D hero models (assets/forma/*.glb)
    "trophy":         dict(size=(1.58, 1.11, 1.97), hand=True, grip=(0.0, 0.25, -1.65), hold_rot=(0.0, 0.0, 0.0)),
    "megaphone":      dict(size=(1.18, 1.66, 1.28), hand=True, grip=(0.0, -0.35, -1.55)),
    "anchor":         dict(size=(1.98, 0.56, 2.82), hand=True, grip=(0.0, -1.10, -1.75)),
    "gold_boots":     dict(size=(2.06, 1.48, 1.39)),
    "laundry_basket": dict(size=(2.22, 2.22, 2.15), hand=True, grip=(0.0, -0.85, -2.15)),
    "alarm_clock":    dict(size=(1.32, 0.48, 1.85), hand=True, grip=(0.0, -0.65, -1.55)),
    "lifebuoy":       dict(size=(2.41, 2.41, 0.57), hand=True, grip=(0.0, 0.0, -2.15), hold_rot=(0.0, 0.0, 0.0)),
    "gavel":          dict(size=(1.12, 0.67, 2.11), hand=True, grip=(0.0, -0.35, -1.50)),
    "hoverboard":     dict(size=(2.55, 0.85, 0.76)),
    "plunger":        dict(size=(1.16, 1.16, 2.58), hand=True, grip=(0.0, -0.32, -1.65)),
    # Forma emissive VFX props (scaled/animated via plan prop paths)
    "fx_impact_star": dict(size=(3.10, 0.25, 3.10)),
    "fx_shockwave":   dict(size=(3.38, 3.38, 0.28)),
    "fx_aura":        dict(size=(3.10, 3.10, 2.79)),
    "fx_speed_lines": dict(size=(4.70, 1.19, 3.60)),
    "fx_lightning":   dict(size=(1.45, 0.25, 4.20)),
    "fx_energy_orb":  dict(size=(1.84, 1.84, 1.74)),
    "fx_rain_cloud":  dict(size=(2.48, 1.44, 2.92)),
    "fx_hearts":      dict(size=(2.77, 0.14, 1.75)),
    "fx_dizzy_stars": dict(size=(1.54, 1.62, 0.47)),
    "fx_sound_wave":  dict(size=(2.88, 1.66, 2.88)),
    "fx_wings":       dict(size=(5.40, 0.20, 2.11)),
    "fx_cape":        dict(size=(2.40, 0.20, 3.14)),
    # Forma 3D romantic VFX & story props (build_forma_romance.py)
    "fx_puffy_hearts":  dict(size=(2.27, 0.98, 1.77)),
    "fx_sakura_swirl":  dict(size=(2.81, 3.05, 2.75)),
    "fx_broken_heart":  dict(size=(1.80, 0.75, 1.57)),
    "fx_teardrops":     dict(size=(1.75, 0.25, 0.25)),
    "fx_rain_curtain":  dict(size=(2.72, 1.81, 3.36)),
    "fx_starlight_halo": dict(size=(2.71, 2.78, 2.70)),
    "love_letter":      dict(size=(1.20, 0.34, 0.82), hand=True, grip=(0.0, -0.15, -1.62), hold_rot=(0.0, 0.0, 0.0)),
    "rose_bouquet":     dict(size=(1.22, 1.22, 1.50), hand=True, grip=(0.0, -0.10, -1.55), hold_rot=(-125.0, 0.0, 0.0)),
    "red_umbrella":     dict(size=(0.25, 0.25, 0.25), hand=True, grip=(-0.48, -1.55, -1.35), hold_rot=(0.0, 0.0, 0.0)),
    "paper_plane":      dict(size=(1.35, 1.70, 0.28), hand=True, grip=(0.0, -0.15, -1.72), hold_rot=(0.0, 0.0, 0.0)),
    "music_box":        dict(size=(1.55, 1.48, 1.47)),
    # Forma 3D Christmas VFX, R6 Wearables & Hero Story Props (build_forma_christmas.py)
    "fx_snowfall":           dict(size=(4.75, 3.22, 4.30)),
    "fx_xmas_fairy_swirl":   dict(size=(2.87, 2.96, 3.12)),
    "fx_frost_broken_heart": dict(size=(1.83, 0.75, 1.57)),
    "fx_bell_chime_rings":   dict(size=(2.87, 2.87, 0.72)),
    "santa_hat":             dict(size=(0.30, 0.30, 0.30)),
    "winter_scarf":          dict(size=(0.30, 0.30, 0.30), hand=True, grip=(0.0, 0.05, -1.65), hold_rot=(-90.0, 0.0, 0.0)),
    "reindeer_antlers":      dict(size=(0.30, 0.30, 0.30)),
    "snow_globe":            dict(size=(1.36, 1.36, 1.62), hand=True, grip=(0.0, -0.35, -1.65), hold_rot=(-90.0, 0.0, 0.0)),
    "gift_box_gold":         dict(size=(1.30, 1.30, 1.46), hand=True, grip=(0.0, -0.35, -1.72), hold_rot=(-90.0, 0.0, 0.0)),
    "cocoa_mug":             dict(size=(1.02, 0.74, 1.49), hand=True, grip=(-0.10, -0.32, -1.52), hold_rot=(-90.0, 0.0, 0.0)),
    "star_ornament":         dict(size=(1.10, 0.42, 1.30), hand=True, grip=(0.0, -0.30, -1.55), hold_rot=(-90.0, 0.0, 0.0)),
    "holiday_lantern":       dict(size=(0.74, 0.74, 1.58), hand=True, grip=(0.0, -1.35, -1.55), hold_rot=(-90.0, 0.0, 0.0)),
    "silver_sleigh_bell":    dict(size=(0.97, 0.97, 1.15), hand=True, grip=(0.0, -0.25, -1.55), hold_rot=(-90.0, 0.0, 0.0)),
    # Forma 3D Action & Magical Arsenal, Relics, Wearables & Spell VFX (build_forma_magic.py, Ep21+)
    "shadow_katana":         dict(size=(0.56, 0.56, 3.11), hand=True, grip=(0.0, -0.38, -1.52), hold_rot=(-78.0, 0.0, 0.0)),
    "astral_greatsword":     dict(size=(0.33, 1.64, 3.37), hand=True, grip=(0.0, -0.48, -1.52), hold_rot=(-76.0, 0.0, 0.0)),
    "rusty_katana":          dict(size=(0.40, 0.39, 2.75), hand=True, grip=(0.0, -0.35, -1.52), hold_rot=(-78.0, 0.0, 0.0)),
    "arcane_grimoire":       dict(size=(1.16, 0.95, 0.97), hand=True, grip=(0.0, -0.10, -1.72), hold_rot=(-90.0, 0.0, 0.0)),
    "blank_grimoire":        dict(size=(1.16, 0.95, 0.53), hand=True, grip=(0.0, -0.10, -1.72), hold_rot=(-90.0, 0.0, 0.0)),
    "elder_mana_staff":      dict(size=(0.88, 0.46, 3.20), hand=True, grip=(0.0, -1.25, -1.52), hold_rot=(-82.0, 0.0, 0.0)),
    "chrono_pocketwatch":    dict(size=(1.03, 0.27, 1.34), hand=True, grip=(0.0, -0.45, -1.62), hold_rot=(-90.0, 0.0, 0.0)),
    "alchemy_elixir":        dict(size=(0.94, 0.94, 1.30), hand=True, grip=(0.0, -0.42, -1.62), hold_rot=(-90.0, 0.0, 0.0)),
    "soul_beast_egg":        dict(size=(0.94, 0.96, 1.28), hand=True, grip=(0.0, -0.35, -1.72), hold_rot=(-90.0, 0.0, 0.0)),
    "spirit_shield":         dict(size=(1.59, 0.15, 1.84), hand=True, grip=(0.0, -0.92, -1.68), hold_rot=(-90.0, 0.0, 0.0)),
    "dragon_crown":          dict(size=(0.30, 0.30, 0.30)),
    "hunter_cloak":          dict(size=(0.30, 0.30, 0.30)),
    "fx_magic_circle_gold":   dict(size=(4.98, 4.95, 0.60)),
    "fx_magic_circle_violet": dict(size=(5.12, 5.16, 0.81)),
    "fx_sword_slash_crescent": dict(size=(3.52, 2.03, 1.46)),
    "fx_crimson_slash":       dict(size=(3.80, 4.55, 1.73)),
    "fx_mana_pillar":         dict(size=(3.88, 3.88, 5.41)),
    "fx_arcane_beam":         dict(size=(1.63, 6.55, 1.63)),
    "fx_domain_dome":         dict(size=(6.23, 6.23, 3.29)),
    "fx_floating_swords":     dict(size=(4.67, 0.60, 2.29)),
    "fx_dragon_aura":         dict(size=(3.88, 3.26, 3.79)),
    "fx_chrono_clockface":    dict(size=(5.22, 0.36, 5.22)),
    "fx_portal_gate":         dict(size=(5.40, 0.95, 5.72)),
    "fx_phoenix_wings":       dict(size=(5.24, 0.26, 2.14)),
    # Forma 3D Korean Light Novel Weapons, 3D System Hologram Windows & Sakuga VFX (Ep26+)
    "black_iron_greatsword":     dict(size=(0.24, 0.80, 3.32), hand=True, grip=(0.0, -0.52, -1.52), hold_rot=(-76.0, 0.0, 0.0)),
    "sovereign_hwandudaedo":     dict(size=(0.32, 1.62, 3.48), hand=True, grip=(0.0, -0.56, -1.52), hold_rot=(-76.0, 0.0, 0.0)),
    "sun_apostle_spear":         dict(size=(0.26, 1.15, 3.62), hand=True, grip=(0.0, -1.30, -1.52), hold_rot=(-78.0, 0.0, 0.0)),
    "abyssal_monarch_cleaver":   dict(size=(0.30, 1.70, 3.73), hand=True, grip=(0.0, -0.58, -1.54), hold_rot=(-74.0, 0.0, 0.0)),
    "aegis_crystal_shield":      dict(size=(1.48, 0.18, 1.82), hand=True, grip=(0.0, -0.92, -1.66), hold_rot=(-90.0, 0.0, 0.0)),
    "fx_kr_system_window_blue":  dict(size=(2.65, 0.16, 1.63)),
    "fx_kr_system_window_gold":  dict(size=(2.65, 0.16, 1.63)),
    "fx_kr_system_window_red":   dict(size=(2.65, 0.16, 1.63)),
    "fx_slash_arc_iron":         dict(size=(4.75, 2.78, 0.60)),
    "fx_slash_arc_sovereign":    dict(size=(5.58, 3.82, 0.66)),
    "fx_cross_slash_x":          dict(size=(3.25, 0.16, 2.88)),
    "fx_ground_crater_burst":    dict(size=(4.37, 4.62, 1.01)),
    "fx_clash_spark_cone":       dict(size=(2.24, 0.92, 2.24)),
    "fx_sovereign_sword_ring":   dict(size=(5.17, 5.17, 2.05)),
    # Episode 27 Sky-Eagle Town custom classic-Roblox GLB props (build_forma_eagle.py)
    "brass_wrench":              dict(size=(0.89, 2.54, 0.26), hand=True, grip=(0.0, -0.55, -1.62), hold_rot=(0.0, 0.0, 0.0)),
    "brass_compass":             dict(size=(1.18, 1.30, 0.45), hand=True, grip=(0.0, -0.25, -1.58), hold_rot=(0.0, 0.0, 0.0)),
    "gold_ingot_crate":          dict(size=(2.92, 2.12, 1.91)),
    "wing_shackle_chain":        dict(size=(1.15, 3.82, 3.82)),
    "mini_gold_blimp":           dict(size=(5.45, 10.34, 6.93)),
    "baby_golden_eaglet":        dict(size=(7.75, 4.12, 4.16)),
    # Episode 28 Jujutsu Kaisen-inspired GLB weapons, relics, Shikigami & shrines (build_forma_jjk.py)
    "cursed_finger_relic":       dict(size=(0.45, 1.35, 0.45), hand=True, grip=(0.0, -0.10, -1.55), hold_rot=(-90.0, 0.0, 0.0)),
    "talisman_seal_box":         dict(size=(0.95, 1.45, 0.85), hand=True, grip=(0.0, -0.25, -1.65), hold_rot=(-90.0, 0.0, 0.0)),
    "slaughter_cursed_dagger":   dict(size=(0.35, 2.55, 0.22), hand=True, grip=(0.0, -0.55, -1.55), hold_rot=(-90.0, 0.0, 0.0)),
    "exorcist_iron_hammer":      dict(size=(0.95, 2.15, 0.55), hand=True, grip=(0.0, -0.45, -1.55), hold_rot=(-90.0, 0.0, 0.0)),
    "cursed_resonance_nail":     dict(size=(0.38, 1.55, 0.38), hand=True, grip=(0.0, -0.20, -1.55), hold_rot=(-90.0, 0.0, 0.0)),
    "inverted_heaven_halberd":   dict(size=(0.85, 3.65, 0.28), hand=True, grip=(0.0, -0.95, -1.60), hold_rot=(-90.0, 0.0, 0.0)),
    "jade_shadow_wolf":          dict(size=(2.10, 3.80, 2.55)),
    "vermilion_torii_gate":      dict(size=(9.60, 1.80, 9.20)),
    "stone_toro_lantern":        dict(size=(1.65, 1.65, 3.45)),
    "malevolent_skull_shrine":   dict(size=(7.80, 5.40, 7.60)),
    "floating_ofuda_pillar":     dict(size=(1.45, 1.45, 4.80)),
    "eighteen_relic_holo_map":   dict(size=(4.40, 3.10, 2.35)),
}
HAND = {k for k, v in PROPS.items() if v.get("hand")}

# Furniture tops per set: name -> (x0, y0, x1, y1, z). A prop "on" one gets z = top and x/y clamped inside.
SURFACES = {
    "dining_room": {"dining_table": (-10.0, -8.4, 10.0, -3.6, 3.05)},
    "bedroom": {"desk": (8.7, -0.5, 11.6, 5.3, 3.15), "bed": (-11.4, -8.0, -5.4, 2.0, 2.5)},
    "cafeteria": {"caf_table_l": (-26.0, 3.8, -17.0, 6.2, 3.1), "caf_table_r": (17.0, 3.8, 26.0, 6.2, 3.1)},
    "map_room": {"desk": (-4.0, -4.4, 4.0, -1.6, 3.1)},
    "xmas_town_square": {
        "market_counter_l": (-16.5, -10.8, -9.5, -8.8, 3.15),
        "market_counter_r": (9.5, -10.8, 16.5, -8.8, 3.15),
    },
    "xmas_living_room": {
        "coffee_table": (-3.8, -2.6, 3.8, 0.4, 1.75),
        "mantel": (-4.8, -12.6, 4.8, -10.8, 6.25),
    },
    "magic_academy": {
        "rune_pedestal": (-2.4, -7.2, 2.4, -4.8, 2.95),
    },
    "forbidden_library": {
        "altar_lectern": (-2.6, -6.8, 2.6, -4.2, 3.10),
        "study_table_l": (-12.5, -2.8, -7.5, -0.4, 2.95),
        "study_table_r": (7.5, -2.8, 12.5, -0.4, 2.95),
    },
    "boss_throne_hall": {
        "abyss_altar": (-3.2, -9.0, 3.2, -6.2, 3.15),
    },
    "sky_sanctuary": {
        "sword_pedestal": (-2.5, -6.5, 2.5, -4.0, 3.05),
    },
    "clockwork_tower": {
        "chrono_pedestal": (-2.4, -6.8, 2.4, -4.4, 3.00),
    },
    "kr_hunter_citadel": {
        "constellation_altar": (-2.6, -8.2, 2.6, -5.6, 3.05),
    },
    "kr_crimson_gate_bridge": {
        "vanguard_barricade": (-3.0, -7.6, 3.0, -5.2, 2.65),
    },
    "kr_monarch_sanctum": {
        "monarch_dais": (-3.4, -10.2, 3.4, -7.4, 3.15),
    },
    "jjk_exorcist_courtyard": {
        "seal_vault_dais": (-2.6, -7.6, 2.6, -5.0, 2.85),
    },
    "jjk_weeping_torii_womb": {
        "torii_altar": (-2.4, -8.2, 2.4, -5.8, 2.55),
    },
    "jjk_domain_purgatory": {
        "shrine_step": (-3.4, -11.8, 3.4, -7.6, 1.05),
    },
}


# Seats per set: name -> (x, y, yaw, h). yaw = the way the sitter faces (0 = toward the camera side +y).
SEATS = {
    "dining_room": {"chair%d" % (i + 1): (x, -10.0, 0.0, 1.55) for i, x in enumerate((-8, -4, 0, 4, 8))},
    "park": {"bench%d" % (i + 1): (x, -4.6, 0.0, 1.45) for i, x in enumerate((-22.0, -6.0, 10.0, 34.0))},
    "school_front": {"bench": (30.0, 3.9, 0.0, 1.6)},
    "bedroom": {"bed": (-5.9, -3.0, -90.0, 2.5)},
    "map_room": {"chair": (0.0, -6.4, 0.0, 1.6)},
    "xmas_town_square": {
        "bench_l": (-9.5, 2.2, 0.0, 1.45),
        "bench_r": (9.5, 2.2, 0.0, 1.45),
    },
    "xmas_school_courtyard": {
        "bench_l": (-7.5, -2.4, 0.0, 1.45),
        "bench_r": (7.5, -2.4, 0.0, 1.45),
    },
    "xmas_living_room": {
        "sofa_l": (-2.4, -6.2, 0.0, 1.65),
        "sofa_r": (2.4, -6.2, 0.0, 1.65),
    },
    "north_pole": {
        "bench_l": (-9.0, 2.5, 0.0, 1.45),
        "bench_r": (9.0, 2.5, 0.0, 1.45),
    },
    "magic_academy": {
        "bench_l": (-13.0, 1.8, 0.0, 1.50),
        "bench_r": (13.0, 1.8, 0.0, 1.50),
    },
    "forbidden_library": {
        "bench_l": (-10.0, -3.8, 0.0, 1.55),
        "bench_r": (10.0, -3.8, 0.0, 1.55),
    },
    "dungeon_gate_plaza": {
        "bench_l": (-13.5, 2.4, 0.0, 1.45),
        "bench_r": (13.5, 2.4, 0.0, 1.45),
    },
    "boss_throne_hall": {
        "throne": (0.0, -14.2, 0.0, 2.35),
    },
    "sky_sanctuary": {
        "bench_l": (-11.5, 1.6, 0.0, 1.50),
        "bench_r": (11.5, 1.6, 0.0, 1.50),
    },
    "clockwork_tower": {
        "bench_l": (-12.0, 2.0, 0.0, 1.45),
        "bench_r": (12.0, 2.0, 0.0, 1.45),
    },
    "kr_hunter_citadel": {
        "bench_l": (-14.5, 2.2, 0.0, 1.50),
        "bench_r": (14.5, 2.2, 0.0, 1.50),
    },
    "kr_crimson_gate_bridge": {
        "bench_l": (-13.5, 2.4, 0.0, 1.45),
        "bench_r": (13.5, 2.4, 0.0, 1.45),
    },
    "kr_monarch_sanctum": {
        "throne": (0.0, -16.0, 0.0, 2.40),
    },
    "jjk_exorcist_courtyard": {
        "bench_l": (-14.0, 2.0, 0.0, 1.50),
        "bench_r": (14.0, 2.0, 0.0, 1.50),
    },
    "jjk_weeping_torii_womb": {
        "bench_l": (-12.5, 2.0, 0.0, 1.50),
        "bench_r": (12.5, 2.0, 0.0, 1.50),
    },
    "jjk_domain_purgatory": {
        "altar_seat": (0.0, -10.8, 0.0, 1.05),
    },
}
SWING_SEATS = ((-2.2, 0.0), (2.2, 0.0))       # seat offsets inside a swing_set prop; seat top 1.66


def seat(set_name, name, props=()):
    """-> dict(x, y, yaw, h) for a named seat in the set, or "swing1"/"swing2" on a swing_set prop in the beat."""
    import math
    if name.startswith("swing"):
        k = int(name[5:] or 1) - 1
        for p in props:
            if p.get("prop") == "swing_set":
                ox, oy = SWING_SEATS[k]
                c, s = math.cos(math.radians(p.get("yaw", 0))), math.sin(math.radians(p.get("yaw", 0)))
                x, y = p["pos"][0] + ox * c - oy * s, p["pos"][1] + ox * s + oy * c
                return dict(x=x, y=y, yaw=p.get("yaw", 0), h=1.66)
        raise ValueError("sit on %r: the beat has no swing_set prop" % name)
    x, y, yaw, h = SEATS[set_name][name]
    return dict(x=x, y=y, yaw=yaw, h=h)


def grip(name):
    """-> (loc, rot_deg) of a held item in the right arm's space (arm local -z runs shoulder -> fist, arm local +y
    = world up when the arm points forward)."""
    info = PROPS.get(name, {})
    sx, sy, sz = info.get("size", (0.5, 0.5, 0.5))
    loc = info.get("grip", (0.0, -sz * 0.5 + 0.25, -1.6 - max(0.0, sy / 2 - 0.35)))
    return loc, info.get("hold_rot", (-90.0, 0.0, 0.0))


def size(name):
    return PROPS[name]["size"]


def place_on(set_name, on, x=None, y=None):
    """-> (x, y, z) on top of furniture `on` in `set_name` (x/y default to its middle, clamped inside)."""
    x0, y0, x1, y1, z = SURFACES[set_name][on]
    x = (x0 + x1) / 2 if x is None else min(max(x, x0 + 0.5), x1 - 0.5)
    y = (y0 + y1) / 2 if y is None else min(max(y, y0 + 0.5), y1 - 0.5)
    return x, y, z
