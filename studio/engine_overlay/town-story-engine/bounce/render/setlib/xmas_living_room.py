"""xmas_living_room: Cozy cutaway Christmas Eve living room with glowing brick fireplace, hanging stockings,
indoor decorated Christmas tree + toy train + stacked presents, frosted night windows, sofa, and holiday rug.

Every wall and ceiling is registered via `cutaway(...)` so 360-deg camera angles (OTS, orbit, wide, close) work cleanly.
"""
import math

import proplib as PL
import sets as S
import sets_school as K
from sets import Batch, _brick_mat, _noise_mat, cutaway, emit_mat, mat, occluder, plane, point


def build(rng, lk):
    X0, X1, Y0, Y1, H = -16.0, 16.0, -12.5, 10.5, 11.0
    planks = _noise_mat("xlr_planks", "#8c532b", "#784421", scale=6.5, rough=0.45, bump=0.08, detail=2)
    plane("xlr_floor", X0 - 25, Y0 - 25, X1 + 25, Y1 + 25, 0.0, planks)

    # Plush crimson & gold holiday rug in center stage
    R = Batch("xlr_rug")
    R.box((0.0, -1.8, 0.03), (13.0, 8.8, 0.06), mat("xlr_rug_gold", "#d9a441", 0.85))
    R.box((0.0, -1.8, 0.045), (12.2, 8.0, 0.05), mat("xlr_rug_red", "#9e1b2a", 0.88))
    R.build(shadows=False)

    wall = mat("xlr_wall", "#f5e6d3", 0.78)
    wain = mat("xlr_wain", "#234d36", 0.62)  # rich evergreen wainscoting!
    trim = mat("xlr_trim", "#fffaf2", 0.48)
    brick = _brick_mat("xlr_fp_brick", "#9c3d32", "#823027", "#dfd3cb", scale=1.9)
    win_night = emit_mat("xlr_win_snow", "#8ab8f0", 1.35)
    ember = emit_mat("xlr_ember", "#ff6b1a", 5.5)
    flame_y = emit_mat("xlr_flame", "#ffc247", 7.5)
    garland_g = mat("xlr_garland", "#1d6338", 0.75)
    bulbs = [
        emit_mat("xlr_b0", "#ffd447", 4.8),
        emit_mat("xlr_b1", "#ff3b52", 4.5),
        emit_mat("xlr_b2", "#34e875", 4.5),
    ]

    def wall_group(name, center, size, p, n, extra=None, addons=()):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 1.8), (size[0], size[1], 3.6), wain)
        B.box((cx, cy, 3.65), (size[0] + 0.08, size[1] + 0.08, 0.16), trim)
        B.box((cx, cy, 3.7 + (H - 3.7) / 2), (size[0], size[1], H - 3.7), wall)
        if extra:
            extra(B)
        obs = B.build() + list(addons)
        cutaway(obs, p, n)

    def back_wall(B):
        # Frosted snowy night windows flanking the brick fireplace
        for wx in (-10.2, 10.2):
            B.box((wx, Y0 + 0.25, 6.0), (5.2, 0.25, 4.8), trim)
            B.box((wx, Y0 + 0.38, 6.0), (4.6, 0.10, 4.2), win_night)
            B.box((wx, Y0 + 0.45, 6.0), (0.18, 0.10, 4.2), trim)
            B.box((wx, Y0 + 0.45, 6.0), (4.6, 0.10, 0.18), trim)
        # Center Brick Fireplace + Chimney Breast + Timber Mantel (mantel surface at z=6.25)
        B.box((0.0, Y0 + 0.85, 5.5), (8.2, 1.7, 11.0), brick)
        B.box((0.0, Y0 + 1.35, 0.22), (9.4, 2.7, 0.44), brick)  # hearth slab
        # Dark firebox interior
        B.box((0.0, Y0 + 1.45, 2.4), (4.6, 0.7, 3.8), mat("xlr_fbox", "#1a1414", 0.95))
        # Bricks framing the firebox + timber mantel shelf at z=6.05..6.25
        B.box((-3.0, Y0 + 1.2, 2.8), (2.2, 1.2, 5.6), brick)
        B.box((3.0, Y0 + 1.2, 2.8), (2.2, 1.2, 5.6), brick)
        B.box((0.0, Y0 + 1.2, 5.15), (8.2, 1.2, 1.6), brick)
        B.box((0.0, Y0 + 1.35, 6.10), (9.6, 2.0, 0.34), mat("xlr_mantel", "#5c3419", 0.52))
        # Glowing logs & flames inside firebox
        for lx in (-0.9, 0.8):
            B.box((lx, Y0 + 1.45, 0.65), (1.8, 0.48, 0.45), mat("xlr_log", "#4a2a16", 0.85), yaw=12 if lx < 0 else -14)
        B.box((0.0, Y0 + 1.45, 0.55), (2.8, 0.7, 0.22), ember)
        B.cone((-0.6, Y0 + 1.45, 0.75), 0.52, 0.05, 1.45, flame_y, sides=7)
        B.cone((0.55, Y0 + 1.45, 0.75), 0.46, 0.05, 1.25, ember, sides=7)
        B.cone((0.0, Y0 + 1.40, 0.80), 0.58, 0.06, 1.75, flame_y, sides=8)
        # Evergreen + glowing fairy-light garland along back wall top
        for k in range(34):
            gx = X0 + 1.0 + k * (X1 - X0 - 2.0) / 33.0
            gz = 9.7 + 0.28 * math.sin(k * 0.75)
            B.box((gx, Y0 + 0.45, gz), (0.85, 0.35, 0.45), garland_g)
            if k % 2 == 0:
                B.box((gx, Y0 + 0.65, gz - 0.12), (0.22, 0.22, 0.28), bulbs[(k // 2) % 3])

    back_addons = [
        PL.kenney_holiday("wreath-decorated", (0.0, Y0 + 1.78, 8.35), yaw=0, scale=4.2),
        PL.kenney_holiday("sock-red-cane", (-3.1, Y0 + 2.38, 4.75), yaw=0, scale=2.3),
        PL.kenney_holiday("sock-green-cane", (-1.1, Y0 + 2.38, 4.75), yaw=0, scale=2.3),
        PL.kenney_holiday("sock-red-cane", (1.1, Y0 + 2.38, 4.75), yaw=0, scale=2.3),
        PL.kenney_holiday("sock-green-cane", (3.1, Y0 + 2.38, 4.75), yaw=0, scale=2.3),
    ]
    wall_group("xlr_back", (0.0, Y0 - 0.25), (X1 - X0, 0.5), (0.0, Y0, 0.0), (0.0, 1.0, 0.0), back_wall, back_addons)
    wall_group("xlr_front", (0.0, Y1 + 0.25), (X1 - X0, 0.5), (0.0, Y1, 0.0), (0.0, -1.0, 0.0))
    wall_group("xlr_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0.0, 0.0), (1.0, 0.0, 0.0))
    wall_group("xlr_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0.0, 0.0), (-1.0, 0.0, 0.0))

    # Indoor Decorated Christmas Tree + Presents + Toy Train in left corner (-11.2, -8.2)
    PL.kenney_holiday("tree-decorated", (-11.2, -8.2, 0.0), yaw=25, scale=4.5, occ=True)
    point((-10.2, -7.2, 5.5), "#ffd875", 420.0, 1.2)
    PL.kenney_holiday("present-a-cube", (-9.0, -7.8, 0.0), yaw=18, scale=3.0, occ=True)
    PL.kenney_holiday("present-b-round", (-10.0, -6.0, 0.0), yaw=-25, scale=3.0, occ=True)
    PL.kenney_holiday("present-b-rectangle", (-12.5, -5.8, 0.0), yaw=40, scale=2.8, occ=True)
    PL.kenney_holiday("train-locomotive", (-8.4, -6.2, 0.05), yaw=35, scale=3.0, occ=True)
    PL.kenney_holiday("train-wagon", (-7.6, -7.4, 0.05), yaw=15, scale=3.0, occ=True)
    PL.kenney_holiday("nutcracker", (6.2, -10.4, 0.0), yaw=-12, scale=4.2, occ=True)

    # Cozy Holiday Sofa (matches SEATS sofa_l=(-2.4, -6.2), sofa_r=(2.4, -6.2)) & Coffee Table (occ=True!)
    SF = Batch("xlr_sofa")
    sofa_m = mat("xlr_sofa_m", "#2c5e43", 0.78)
    pill_m = mat("xlr_pill_m", "#c92a2a", 0.72)
    SF.box((0.0, -6.3, 0.82), (8.4, 2.8, 1.64), sofa_m)
    SF.box((0.0, -7.45, 2.3), (8.4, 0.7, 2.2), sofa_m)
    for sx in (-4.0, 4.0):
        SF.box((sx, -6.3, 1.45), (0.7, 2.8, 1.5), sofa_m)
    SF.box((-3.1, -6.8, 2.1), (1.1, 0.45, 1.1), pill_m, yaw=12)
    SF.box((3.1, -6.8, 2.1), (1.1, 0.45, 1.1), pill_m, yaw=-12)
    occluder(SF.build())

    CT = Batch("xlr_ctable")
    cwood = mat("xlr_cwood", "#6b3e20", 0.48)
    CT.box((0.0, -1.1, 1.62), (7.6, 3.0, 0.26), cwood)
    for tx in (-3.3, 3.3):
        for ty in (-2.2, 0.0):
            CT.box((tx, ty, 0.75), (0.35, 0.35, 1.5), cwood)
    occluder(CT.build())

    # Warm Fireplace Light + Ceiling Chandelier cutaway
    point((0.0, Y0 + 2.8, 2.4), "#ff9442", 820.0, 1.1)
    C = Batch("xlr_ceiling")
    C.box((0.0, 0.0, H + 0.2), (X1 - X0 + 50, Y1 - Y0 + 50, 0.4), mat("xlr_ceil", "#fbf5ec", 0.8))
    C.cone((0.0, -1.5, H - 0.35), 1.5, 0.55, 0.32, emit_mat("xlr_chand", "#ffe2ad", 4.0), sides=12)
    cutaway(C.build(shadows=False), (0.0, 0.0, H), (0.0, 0.0, -1.0))
    K.area_light((0.0, -1.0, H - 0.45), (9.0, 9.0), 1050.0, "#ffe6c4", shadow=True, square=True)
    K.area_light((0.0, Y0 + 2.5, 4.2), (10.0, 4.5), 520.0, "#ffb870", shadow=False, rot=(math.radians(90), 0, 0))
