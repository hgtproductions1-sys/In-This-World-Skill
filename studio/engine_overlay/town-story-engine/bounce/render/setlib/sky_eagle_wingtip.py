"""sky_eagle_wingtip: Milo's precarious cottage and brass sky-winch on Primary Feather Number Nine.

Built atop a giant layered golden-amber wingtip feather jutting over 30,000 feet of open sky and rushing 3D clouds.
Cottage sits at +X so center-left stage (-8..+4) opens straight onto clouds, distant Golden Eagle head silhouette,
and (in storm/dive looks) the looming Sky-Poacher Iron Dreadnought Airship.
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


def build(rng, lk):
    S.skybox = True
    is_dive = lk.get("name") in ("blox_storm_dive", "night", "kr_storm_night", "kr_crimson_severance", "kr_sovereign_gold_storm")
    is_storm = lk.get("name") in ("blox_storm_reveal", "blox_storm_dive", "night", "kr_storm_night", "kr_crimson_severance", "kr_sovereign_gold_storm")

    cloud_sea = _noise_mat("wt_cloud_sea", "#6284b8" if is_storm else "#7db8f0",
                           "#96b8e8" if is_storm else "#cfe8ff", scale=26.0, rough=0.88)
    plane("wt_clouds_floor", -950, -950, 950, 950, -14.0, cloud_sea)

    puff_m = mat("wt_puff", "#cbd5e1" if is_storm else "#ffffff", 0.84, emit=0.14 if is_storm else 0.24)
    wind_m = emit_mat("wt_wind", "#e0f2fe" if not is_storm else "#fde68a", 1.5, alpha=0.38)

    gold_feath = mat("wt_gold", "#d97706", 0.40)
    amber_feath = mat("wt_amber", "#b45309", 0.45)
    cream_feath = mat("wt_cream", "#fef3c7", 0.38)
    wood_deck = _noise_mat("wt_wood", "#c9884c", "#dda064", scale=18.0, rough=0.55)
    cottage_teal = mat("wt_teal", "#0ea5e9", 0.38)
    roof_red = mat("wt_red", "#ef4444", 0.40)
    brass = mat("wt_brass", "#f59e0b", 0.22, emit=0.20)
    rope = mat("wt_rope", "#92400e", 0.78)
    win_glow = emit_mat("wt_win", "#fef08a", 2.2)

    # 1) Giant Primary Feather Number Nine deck (top surface at z = 0.0)
    FE = Batch("wt_feather_deck")
    FE.box((0.0, -1.0, -0.55), (26.0, 22.0, 1.1), gold_feath)
    FE.box((-2.5, -1.0, -0.05), (23.0, 19.5, 0.14), wood_deck)
    # Central feather rachis spine ridge gleaming gold
    FE.box((0.0, -1.0, -1.25), (3.8, 25.0, 1.4), cream_feath)
    # Plank seams & warning edge stripe on Feather #9
    for px in range(-11, 5, 4):
        FE.box((float(px), -1.0, 0.03), (0.18, 19.2, 0.04), rope)
    # Adjacent feather tips fanning beneath (+X toward main Eagle body!)
    FE.box((17.5, -4.5, -1.6), (16.0, 13.0, 0.9), amber_feath, yaw=-8)
    FE.box((29.0, -7.5, -2.1), (18.0, 14.5, 1.2), gold_feath, yaw=-12)
    # Low rope & timber safety rail on outer sky edge (-X and -Y kept <= 1.05 high)
    for ry in range(-9, 8, 4):
        FE.box((-12.2, float(ry), 0.55), (0.42, 0.42, 1.05), rope)
    FE.box((-12.2, -1.0, 0.95), (0.28, 17.5, 0.20), brass)
    FE.box((-1.0, 8.8, 0.05), (19.0, 0.38, 0.06), brass)
    FE.build()

    # 2) Milo's Classic Roblox Wingtip Cottage #9 (offset to +X so sky/clouds & winch dominate left/center!)
    CT = Batch("wt_cottage")
    CT.box((8.6, -5.8, 2.75), (6.4, 5.8, 5.5), cottage_teal)
    CT.box((8.6, -5.8, 5.85), (7.6, 7.0, 0.75), roof_red)
    CT.box((8.6, -5.8, 6.75), (5.8, 5.2, 1.15), roof_red)
    CT.box((8.6, -5.8, 7.55), (3.4, 3.2, 0.72), roof_red)
    # Front wooden door & warm glowing windows facing +Y camera
    CT.box((7.5, -2.84, 1.75), (1.75, 0.16, 3.4), wood_deck)
    CT.box((10.1, -2.84, 3.25), (1.55, 0.16, 1.55), win_glow)
    CT.box((5.34, -5.8, 3.25), (0.16, 1.65, 1.55), win_glow)
    # Signplate above door (#9)
    CT.box((7.5, -2.76, 4.15), (1.9, 0.14, 0.75), brass)
    occluder(CT.build())

    # 3) Grandma's Brass Sky-Winch + Spoked Gear Wheel + Golden Anchor Cables (-5.2, -5.2)
    WN = Batch("wt_winch")
    WN.box((-5.2, -5.2, 0.32), (3.6, 2.6, 0.64), rope)
    WN.box((-6.4, -5.2, 1.65), (0.48, 0.56, 2.45), brass)
    WN.box((-4.0, -5.2, 1.65), (0.48, 0.56, 2.45), brass)
    WN.cone((-5.2, -5.2, 2.0), 0.78, 0.78, 2.15, brass, sides=16)
    # Spoked wheel on left flank
    WN.box((-6.85, -5.2, 2.0), (0.28, 2.4, 0.28), brass)
    WN.box((-6.85, -5.2, 2.0), (0.28, 0.28, 2.4), brass)
    # Taut golden feather-cables linking winch toward cottage & main eagle wing
    WN.box((0.8, -5.2, 2.05), (10.5, 0.16, 0.16), brass)
    WN.box((-1.5, -9.2, 1.25), (0.16, 9.2, 0.16), brass, yaw=28)
    occluder(WN.build())

    # 4) Connected Distant Main Golden Eagle Body, Neck, Head, Crest & Glowing Eye (+X, -Y)
    DIST = Batch("wt_dist_eagle")
    DIST.box((48.0, -34.0, 2.0), (30.0, 24.0, 12.5), amber_feath)
    DIST.box((44.5, -42.5, 6.2), (16.5, 13.5, 10.5), gold_feath)
    DIST.box((41.5, -48.0, 12.8), (12.6, 12.2, 10.2), cream_feath)
    # Crest feathers on top of distant head
    DIST.box((41.5, -44.5, 18.6), (3.0, 6.5, 2.0), cream_feath, yaw=10)
    DIST.box((44.5, -44.5, 17.8), (2.6, 6.0, 1.8), gold_feath, yaw=-8)
    # Curved golden beak facing left/forward
    DIST.box((34.2, -52.2, 12.2), (5.8, 6.6, 4.2), brass, yaw=26)
    DIST.box((31.2, -53.8, 10.0), (3.4, 3.6, 3.6), brass, yaw=26)
    DIST.box((35.5, -46.8, 13.8), (1.3, 3.4, 2.2), emit_mat("wt_dist_eye", "#fbbf24", 4.0))
    DIST.box((34.9, -46.6, 13.7), (0.6, 1.6, 1.5), mat("wt_dist_pup", "#0f172a", 0.1))
    for o in DIST.build(shadows=False):
        o.visible_shadow = False

    # 5) Storm/Dive Sky-Poacher Iron Dreadnought Airship ahead (-X, -Y)
    if is_storm:
        PO = Batch("wt_poacher")
        p_iron = mat("wt_p_iron", "#1e293b", 0.44)
        p_red = emit_mat("wt_p_red", "#ef4444", 3.8)
        PO.box((-12.0, -58.0, 13.5), (24.0, 11.0, 9.0), p_iron)
        for px in range(-20, -3, 5):
            PO.box((float(px), -52.3, 14.0), (1.7, 0.5, 1.7), p_red)
        for o in PO.build(shadows=False):
            o.visible_shadow = False

    # 6) Horizon Cloud Banks + Animated Rushing 3D Cloud Puffs
    BG = Batch("wt_cloud_bg")
    for i in range(36):
        a = 2.0 * math.pi * i / 36.0
        r = rng.uniform(46.0, 118.0)
        _add_cloud_puff(BG, r * math.cos(a), r * math.sin(a), rng.uniform(-11.0, -4.5), rng.uniform(7.0, 15.0), puff_m)
    for o in BG.build(shadows=False):
        o.visible_shadow = False

    rushing = []
    for ci in range(18):
        cb = Batch(f"wt_rush_{ci}")
        _add_cloud_puff(cb, 0.0, 0.0, 0.0, rng.uniform(4.8, 9.5), puff_m)
        cob = cb.build(shadows=False)[0]
        cob.visible_shadow = False
        x0 = rng.uniform(-62.0, 62.0)
        if abs(x0) < 13.5:
            x0 += 18.0 if x0 >= 0 else -18.0
        y0 = rng.uniform(-85.0, 85.0)
        z0 = rng.uniform(-12.0, -5.2)
        cob.location = (x0, y0, z0)
        rushing.append((cob, x0, y0, z0, rng.uniform(22.0, 29.0) if not is_dive else rng.uniform(50.0, 68.0)))

    for wi in range(10):
        wb = Batch(f"wt_wind_{wi}")
        wb.box((0.0, 0.0, 0.0), (0.32, 16.0 if not is_dive else 24.0, 0.22), wind_m)
        wob = wb.build(shadows=False)[0]
        wob.visible_shadow = False
        wx = rng.uniform(-34.0, 34.0)
        if abs(wx) < 8.0:
            wx += 14.0 if wx >= 0 else -14.0
        wy = rng.uniform(-85.0, 85.0)
        wz = rng.uniform(1.8, 12.0)
        wob.location = (wx, wy, wz)
        rushing.append((wob, wx, wy, wz, 48.0 if not is_dive else 92.0))

    point((-5.2, -3.5, 5.2), "#fde047", 420.0, 1.2)
    point((7.5, -1.8, 5.2), "#fff3c4", 360.0, 1.2)
    if is_storm:
        point((-6.0, -8.0, 12.0), "#bfdbfe", 1050.0, 2.8)

    _clear_old_handlers()

    def _wt_anim_handler(scn, *_):
        fps = max(1.0, float(scn.render.fps))
        t = (scn.frame_current - 1) / fps
        for ob, x0, y0, z0, spd in rushing:
            yn = ((y0 + spd * t + 85.0) % 170.0) - 85.0
            ob.location = (x0, yn, z0)

    _wt_anim_handler._sky_eagle_tag = True
    bpy.app.handlers.frame_change_pre.append(_wt_anim_handler)
    _wt_anim_handler(bpy.context.scene)
