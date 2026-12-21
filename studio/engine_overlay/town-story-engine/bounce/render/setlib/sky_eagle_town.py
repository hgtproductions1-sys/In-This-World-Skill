"""sky_eagle_town: Classic Roblox town strapped to the back of a colossal flying Golden Eagle.

Coordinate convention (setinfo.py): default camera (az=0) sits at +Y looking toward -Y.
Therefore the Giant Eagle's sculpted head, hooked golden beak & glowing amber eyes sit at -Y (y = -23..-46),
and the low-angled tail fan sits at +Y (y = +16..+42), framing the Eagle's majestic head and 170-stud flapping
wings directly behind the actors in every standard shot.
"""
import math

import bpy
import sets as S
from sets import Batch, _noise_mat, emit_mat, mat, occluder, plane, point


def _clear_old_handlers():
    for h in list(bpy.app.handlers.frame_change_pre):
        if getattr(h, "_sky_eagle_tag", False):
            bpy.app.handlers.frame_change_pre.remove(h)


def _add_cloud_puff(B, cx, cy, cz, scale, m):
    B.box((cx, cy, cz), (scale * 1.6, scale * 1.15, scale * 0.62), m, yaw=0)
    B.box((cx - scale * 0.55, cy + scale * 0.15, cz + scale * 0.18), (scale * 0.95, scale * 0.85, scale * 0.52), m, yaw=12)
    B.box((cx + scale * 0.55, cy - scale * 0.10, cz + scale * 0.22), (scale * 0.90, scale * 0.82, scale * 0.56), m, yaw=-15)


def _parent_group(objs, parent):
    for o in objs:
        o.parent = parent
        o.visible_shadow = False


def build(rng, lk):
    S.skybox = True
    is_dive = lk.get("name") in ("blox_storm_dive", "night", "kr_storm_night", "kr_crimson_severance", "kr_sovereign_gold_storm")
    is_storm = lk.get("name") in ("blox_storm_reveal", "blox_storm_dive", "night", "kr_storm_night", "kr_crimson_severance", "kr_sovereign_gold_storm")

    # Classic bright saturated Roblox materials (azure-blue sky deck below makes white 3D cloud puffs POP!)
    cloud_sea_col = "#6284b8" if is_storm else "#7db8f0"
    cloud_hi_col = "#96b8e8" if is_storm else "#cfe8ff"
    cloud_sea = _noise_mat("ea_cloud_sea", cloud_sea_col, cloud_hi_col, scale=26.0, rough=0.88)
    plane("ea_clouds_floor", -950, -950, 950, 950, -14.5, cloud_sea)

    puff_m = mat("ea_cloud_puff", "#cbd5e1" if is_storm else "#ffffff", 0.84, emit=0.14 if is_storm else 0.24)
    wind_m = emit_mat("ea_wind_ribbon", "#e0f2fe" if not is_storm else "#fde68a", 1.5, alpha=0.38)

    gold_feath = mat("ea_gold_feath", "#d97706", 0.42)
    amber_feath = mat("ea_amber_feath", "#b45309", 0.46)
    umber_feath = mat("ea_umber_feath", "#78350f", 0.52)
    cream_feath = mat("ea_cream_feath", "#fef3c7", 0.40)
    beak_gold = mat("ea_beak", "#f59e0b", 0.24)
    beak_tip = mat("ea_beak_tip", "#fbbf24", 0.22)
    eye_amber = emit_mat("ea_eye_amber", "#fbbf24", 4.6 if is_storm else 3.2)
    eye_pupil = mat("ea_eye_pupil", "#0f172a", 0.12)
    eye_hi = emit_mat("ea_eye_hi", "#ffffff", 3.5)

    wood_deck = _noise_mat("ea_deck_wood", "#c9884c", "#dda064", scale=18.0, rough=0.56, bump=0.06)
    leather = _noise_mat("ea_leather", "#8f532c", "#ab683c", scale=14.0, rough=0.62)
    brass = mat("ea_brass", "#f59e0b", 0.24, emit=0.16)
    gold_trim = mat("ea_gold_trim", "#fde047", 0.22, emit=0.35)
    marble = _noise_mat("ea_marble", "#f8fafc", "#e2e8f0", scale=16.0, rough=0.36)
    teal_roof = mat("ea_teal", "#0284c7", 0.36)
    red_awning = mat("ea_red", "#ef4444", 0.40)
    blue_awning = mat("ea_blue", "#2563eb", 0.40)
    dark_iron = mat("ea_iron", "#334155", 0.45)

    # 1) Eagle Torso & Layered Saddle-Town Deck (z = -4.5 .. 0.0)
    BODY = Batch("ea_body")
    BODY.box((0.0, -2.0, -2.75), (34.0, 42.0, 5.2), amber_feath)
    BODY.box((0.0, -2.0, -4.6), (27.0, 38.0, 2.2), umber_feath)
    # Overlapping flank plumage ridges
    for sx in (-1, 1):
        for ry in range(-18, 18, 6):
            BODY.box((sx * 16.2, float(ry), -1.8), (4.5, 5.2, 1.9), gold_feath, yaw=sx * -12)
    # Wooden Roblox Saddle Plaza floor (flat top at z = 0.02)
    BODY.box((0.0, -2.0, -0.14), (32.0, 34.0, 0.32), wood_deck)
    # Center Spine Carpet/Leather Walkway leading straight toward Crown Gate & Eagle Head
    BODY.box((0.0, -2.0, 0.04), (6.4, 32.0, 0.05), leather)
    for gy in range(-14, 14, 4):
        BODY.box((-3.3, float(gy), 0.06), (0.35, 3.0, 0.05), brass)
        BODY.box((3.3, float(gy), 0.06), (0.35, 3.0, 0.05), brass)
    # Giant stitched leather harness straps & gleaming brass buckles wrapping the Eagle's ribs
    for hy in (-11.0, -2.0, 7.0):
        BODY.box((0.0, hy, 0.05), (32.8, 1.6, 0.06), leather)
        for sx in (-1, 1):
            BODY.box((sx * 16.8, hy, -2.0), (1.1, 2.1, 4.4), leather)
            BODY.box((sx * 17.5, hy, -1.6), (0.55, 2.8, 2.2), brass)
            BODY.box((sx * 17.85, hy, -1.6), (0.28, 1.6, 1.2), dark_iron)
    # Low side & +Y wooden safety balustrades (<= 1.05 studs high so low cameras NEVER clip)
    for sx in (-1, 1):
        for ry in range(-15, 14, 4):
            BODY.box((sx * 15.6, float(ry), 0.55), (0.45, 0.45, 1.05), leather)
        BODY.box((sx * 15.6, -1.5, 0.96), (0.38, 31.0, 0.24), brass)
    BODY.box((0.0, 14.5, 0.05), (30.5, 0.45, 0.06), brass)
    BODY.build()

    # 2) Elevated Crown Saddle Gate (-Y side, left/right pillars wide apart so Eagle head stays clear!)
    GATE = Batch("ea_crown_gate")
    GATE.box((0.0, -19.2, 0.22), (24.0, 4.6, 0.48), marble)
    GATE.box((0.0, -17.0, 0.08), (12.0, 1.8, 0.22), marble)
    for sx in (-1, 1):
        GATE.box((sx * 6.4, -19.0, 3.8), (1.8, 1.8, 7.2), marble)
        GATE.box((sx * 6.4, -19.0, 7.6), (2.3, 2.3, 0.65), gold_trim)
        GATE.box((sx * 6.4, -19.0, 0.8), (2.2, 2.2, 0.75), brass)
        # Crown side wing-walls outside the pillars
        GATE.box((sx * 10.6, -19.2, 1.85), (6.4, 0.9, 3.2), marble)
        GATE.box((sx * 10.6, -19.2, 3.65), (6.6, 1.2, 0.42), gold_trim)
    occluder(GATE.build())

    # 3) Town Altitude Meter Monument (-9.2, -12.0) & Great Harness Belfry (+9.2, -12.0)
    PROPS = Batch("ea_plaza_props")
    # Altitude Meter Monument (tall classic Roblox scoreboard)
    PROPS.box((-9.8, -12.6, 0.35), (3.8, 2.0, 0.70), marble)
    PROPS.box((-11.2, -12.6, 3.8), (0.55, 0.55, 6.8), brass)
    PROPS.box((-8.4, -12.6, 3.8), (0.55, 0.55, 6.8), brass)
    PROPS.box((-9.8, -12.6, 5.2), (3.4, 0.42, 3.2), dark_iron)
    PROPS.box((-9.8, -12.34, 5.2), (2.9, 0.14, 2.7), emit_mat("ea_alt_screen", "#38bdf8", 1.8))
    PROPS.box((-9.8, -12.22, 5.75), (2.3, 0.14, 0.38), gold_trim)
    PROPS.box((-9.8, -12.22, 4.95), (1.7, 0.14, 0.32), emit_mat("ea_alt_green", "#4ade80", 2.0))
    PROPS.box((-9.8, -12.6, 7.15), (3.9, 0.75, 0.55), gold_trim)

    # Great Harness Bell Belfry
    PROPS.box((9.8, -12.6, 0.32), (3.8, 2.4, 0.64), leather)
    for sx in (-1.35, 1.35):
        PROPS.box((9.8 + sx, -12.6, 3.65), (0.55, 0.55, 6.5), leather)
    PROPS.box((9.8, -12.6, 7.05), (4.1, 1.5, 0.72), teal_roof)
    PROPS.cone((9.8, -12.6, 4.15), 1.15, 0.58, 1.95, gold_trim, sides=16)
    PROPS.box((9.8, -12.6, 3.05), (0.42, 0.42, 0.55), brass)

    # Colorful classic Roblox Saddle Market Stalls at outer left/right edge (keep stage x=-12..12 wide open!)
    for sx, awning in ((-13.8, red_awning), (13.8, blue_awning)):
        PROPS.box((sx, -2.5, 1.1), (2.4, 5.8, 2.2), wood_deck)
        for sy in (-5.1, 0.1):
            PROPS.box((sx - sx * 0.04, sy, 3.55), (0.35, 0.35, 3.2), leather)
        PROPS.box((sx, -2.5, 5.2), (3.4, 6.6, 0.55), awning)
    occluder(PROPS.build())

    # 4) Colossal Sculpted Golden Eagle Head, Crest, Hooked Beak & Glowing Amber Eyes (-Y Prow!)
    head_piv = bpy.data.objects.new("eagle_head_piv", None)
    bpy.context.scene.collection.objects.link(head_piv)
    head_piv.location = (0.0, -21.5, 2.0)

    HD = Batch("ea_head")
    # Sweeping neck plumage
    HD.box((0.0, -3.5, 2.8), (13.0, 9.5, 9.5), amber_feath)
    HD.box((0.0, -5.8, 6.8), (11.6, 9.2, 8.2), gold_feath)
    # White-golden Eagle Crown Head
    HD.box((0.0, -8.5, 10.6), (11.4, 11.4, 9.2), cream_feath)
    # Noble swept crest feathers on top of head
    for ci, (dx, dz, yaw_c) in enumerate(((-3.4, 14.8, 12), (-1.2, 15.6, 4), (1.2, 15.6, -4), (3.4, 14.8, -12))):
        HD.box((dx, -5.2, dz), (2.3, 6.4, 1.8), cream_feath if ci in (1, 2) else gold_feath, yaw=yaw_c)
    # Fierce golden brow ridges
    for sx in (-1, 1):
        HD.box((sx * 4.4, -12.8, 12.2), (4.2, 3.6, 1.3), gold_feath, yaw=sx * -18)
        # Expressive giant glowing amber eyes facing BOTH sides & front-3/4 (+Y side angled slightly!)
        HD.box((sx * 5.85, -10.8, 10.8), (0.85, 3.4, 2.4), eye_amber, yaw=sx * -8)
        HD.box((sx * 6.32, -10.6, 10.7), (0.45, 1.6, 1.55), eye_pupil, yaw=sx * -8)
        HD.box((sx * 6.58, -11.1, 11.2), (0.28, 0.55, 0.55), eye_hi, yaw=sx * -8)
        # Cheek/side eye visibility facing back toward Plaza (+Y) so actors' backdrop shows blazing eyes!
        HD.box((sx * 5.15, -4.4, 11.4), (2.1, 1.0, 1.5), eye_amber, yaw=sx * 24)
        HD.box((sx * 5.20, -3.9, 11.35), (1.05, 0.45, 0.95), eye_pupil, yaw=sx * 24)
        HD.box((sx * 4.95, -3.65, 11.65), (0.42, 0.25, 0.42), eye_hi, yaw=sx * 24)
    # Giant curved hooked golden beak pointing -Y
    HD.box((0.0, -16.8, 9.6), (5.8, 7.6, 4.4), beak_gold)
    HD.box((0.0, -21.2, 8.2), (3.8, 4.2, 3.8), beak_tip)
    HD.box((0.0, -22.2, 5.6), (2.4, 2.4, 3.4), beak_gold)
    HD.box((0.0, -15.6, 6.8), (4.2, 5.2, 1.8), umber_feath)
    _parent_group(HD.build(shadows=False), head_piv)

    # 5) Colossal 170-Stud Multi-Jointed Flapping Wings (L/R Inner + Outer Phase-Lagged Tips!)
    wing_pivs = []
    for side, sgn in (("L", -1.0), ("R", 1.0)):
        wp = bpy.data.objects.new(f"eagle_wing_{side}", None)
        bpy.context.scene.collection.objects.link(wp)
        wp.location = (sgn * 15.8, -5.5, -0.4)
        WIN = Batch(f"ea_wing_in_{side}")
        # Leading golden spar & thick covert plumage
        WIN.box((sgn * 14.0, -5.0, 0.5), (29.0, 12.5, 2.6), amber_feath, yaw=sgn * -8)
        WIN.box((sgn * 13.5, -1.5, 0.8), (27.0, 8.0, 1.7), gold_feath, yaw=sgn * -10)
        for fi in range(6):
            WIN.box((sgn * (5.5 + fi * 4.4), 5.5 + fi * 0.6, -0.15), (4.0, 16.5, 0.95),
                    gold_feath if fi % 2 == 0 else amber_feath, yaw=sgn * (-8 - fi * 2))
        _parent_group(WIN.build(shadows=False), wp)

        tp = bpy.data.objects.new(f"eagle_tip_{side}", None)
        bpy.context.scene.collection.objects.link(tp)
        tp.parent = wp
        tp.location = (sgn * 27.5, -3.5, 0.3)
        WOT = Batch(f"ea_wing_out_{side}")
        WOT.box((sgn * 14.0, -1.5, 0.35), (29.0, 9.5, 1.6), gold_feath, yaw=sgn * -14)
        for pi in range(7):
            plen = 22.0 + (3 - abs(pi - 3)) * 3.8
            WOT.box((sgn * (8.5 + pi * 5.2), 4.0 + pi * 1.4, -0.12), (4.6, plen, 0.72),
                    cream_feath if pi >= 4 else gold_feath, yaw=sgn * (-20 - pi * 6))
        _parent_group(WOT.build(shadows=False), tp)
        wing_pivs.append((wp, tp, sgn))

    # 6) Low-Angled Sweeping Tail Feather Fan (+Y side, kept low so +Y cameras see right over it!)
    TAIL = Batch("ea_tail")
    for ti in range(9):
        off = ti - 4
        ang = off * 9.5
        tx = off * 3.2
        ty = 26.5 + (4 - abs(off)) * 1.8
        TAIL.box((tx, ty, -0.95), (3.6, 20.5, 0.78), cream_feath if abs(off) >= 3 else gold_feath, yaw=ang)
    for o in TAIL.build(shadows=False):
        o.visible_shadow = False

    # 7) Distant Cloud Banks ringing the horizon (static)
    CLD_BG = Batch("ea_cloud_banks")
    for i in range(42):
        a = 2.0 * math.pi * i / 42.0
        r = rng.uniform(52.0, 128.0)
        cx, cy = r * math.cos(a), r * math.sin(a)
        cz = rng.uniform(-11.5, -5.0)
        _add_cloud_puff(CLD_BG, cx, cy, cz, rng.uniform(7.5, 16.0), puff_m)
    for o in CLD_BG.build(shadows=False):
        o.visible_shadow = False

    # 8) Optional menacing Sky-Poacher Iron Dreadnought Airship ahead in storm/dive looks!
    if is_storm:
        POACH = Batch("ea_poacher_ship")
        p_iron = mat("ea_p_iron", "#1e293b", 0.44)
        p_trim = mat("ea_p_trim", "#64748b", 0.36)
        p_red = emit_mat("ea_p_red", "#ef4444", 3.8)
        POACH.box((0.0, -76.0, 18.0), (26.0, 12.0, 9.5), p_iron)
        POACH.box((0.0, -76.0, 23.2), (18.0, 8.5, 4.0), p_trim)
        for px in range(-10, 11, 5):
            POACH.box((float(px), -69.8, 18.5), (1.8, 0.5, 1.8), p_red)
        POACH.box((0.0, -76.0, 11.5), (10.0, 6.0, 5.5), p_trim)
        for o in POACH.build(shadows=False):
            o.visible_shadow = False

    # 9) 24 Animated Rushing 3D Cloud Puffs + 10 Wind Ribbons flying underneath (-Y -> +Y)
    rushing = []
    for ci in range(20):
        cb = Batch(f"ea_rush_cloud_{ci}")
        sc = rng.uniform(5.0, 10.5)
        _add_cloud_puff(cb, 0.0, 0.0, 0.0, sc, puff_m)
        cob = cb.build(shadows=False)[0]
        cob.visible_shadow = False
        x0 = rng.uniform(-75.0, 75.0)
        if abs(x0) < 16.0:
            x0 += 20.0 if x0 >= 0 else -20.0
        y0 = rng.uniform(-90.0, 90.0)
        z0 = rng.uniform(-12.5, -5.8)
        cob.location = (x0, y0, z0)
        rushing.append((cob, x0, y0, z0, rng.uniform(19.0, 26.0) if not is_dive else rng.uniform(44.0, 60.0)))

    for wi in range(10):
        wb = Batch(f"ea_wind_{wi}")
        wb.box((0.0, 0.0, 0.0), (0.16, 13.0 if not is_dive else 22.0, 0.14), wind_m)
        wob = wb.build(shadows=False)[0]
        wob.visible_shadow = False
        wx = rng.uniform(-52.0, 52.0)
        if abs(wx) < 22.0:
            wx += 24.0 if wx >= 0 else -24.0
        wy = rng.uniform(-90.0, 90.0)
        wz = rng.uniform(3.5, 16.5)
        wob.location = (wx, wy, wz)
        rushing.append((wob, wx, wy, wz, 46.0 if not is_dive else 88.0))

    # Warm accent lights on the saddle plaza & eagle eyes
    point((0.0, -18.5, 8.5), "#ffe59e", 680.0, 1.8)
    point((-9.8, -10.5, 6.2), "#7dd3fc", 380.0, 1.2)
    point((9.8, -10.5, 6.2), "#fde047", 420.0, 1.2)
    if is_storm:
        point((0.0, -6.0, 14.0), "#c7d2fe", 1100.0, 3.0)
        point((0.0, -28.0, 14.0), "#fbbf24", 1400.0, 3.5)

    # Idempotent per-frame animation handler for wing flapping, head breathing & rushing clouds!
    _clear_old_handlers()

    def _eagle_anim_handler(scn, *_):
        fps = max(1.0, float(scn.render.fps))
        t = (scn.frame_current - 1) / fps
        freq = 1.35 if is_dive else 0.56
        flap = math.sin(2.0 * math.pi * freq * t)
        tip_lag = math.sin(2.0 * math.pi * freq * t - 0.85)
        base_yaw = 22.0 if is_dive else 0.0
        for wp, tp, sgn in wing_pivs:
            wp.rotation_euler = (0.0, math.radians(sgn * (10.5 * flap + (5.0 if is_dive else 0.0))), math.radians(sgn * -base_yaw))
            tp.rotation_euler = (0.0, math.radians(sgn * (15.5 * tip_lag)), 0.0)
        head_piv.rotation_euler = (math.radians(2.8 * math.sin(2.0 * math.pi * 0.48 * t) - (8.0 if is_dive else 0.0)),
                                  math.radians(1.6 * math.sin(2.0 * math.pi * 0.31 * t)), 0.0)
        for ob, x0, y0, z0, spd in rushing:
            yn = ((y0 + spd * t + 90.0) % 180.0) - 90.0
            ob.location = (x0, yn, z0)

    _eagle_anim_handler._sky_eagle_tag = True
    bpy.app.handlers.frame_change_pre.append(_eagle_anim_handler)
    _eagle_anim_handler(bpy.context.scene)
