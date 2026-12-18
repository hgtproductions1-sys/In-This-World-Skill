"""xmas_driveway: Snow-blanketed suburban Maple Hill house, front yard, driveway & bus-stop sidewalk.

Festive holiday upgrade of the suburban house: thick snow-capped gable roofs, glowing golden windows, multicolor
glowing Christmas eaves lights along the roofline, front-door holiday wreath, wooden sled, snowman, mailbox,
lit neighbor houses across the snowy street, and Roblox snowy pines.
"""
import math

import proplib as PL
import sets as S
import sets_school as K
from sets import Batch, _brick_mat, _noise_mat, asphalt_mat, box, emit_mat, mat, plane, point


def build(rng, lk):
    snow = _noise_mat("xd_snow", "#ebf4ff", "#ffffff", scale=12.0, rough=0.52, bump=0.22, detail=5)
    snow_drive = _noise_mat("xd_drive", "#d3e0f2", "#e8f0fc", scale=24.0, rough=0.62, bump=0.15)
    asphalt = asphalt_mat("xd_road")
    snowcap = mat("xd_snowcap", "#f7fbff", 0.46)
    plane("xd_yard_snow", -900, -900, 900, 900, 0.0, snow)

    Bm = Batch("xd_ground")
    Bm.box((0.0, 0.0, 0.04), (17.0, 54.0, 0.08), snow_drive)
    Bm.box((16.0, -18.0, 0.04), (3.4, 14.0, 0.08), snow_drive)
    Bm.box((0.0, 24.0, 0.06), (900.0, 5.2, 0.12), snow_drive)
    Bm.box((0.0, 37.0, 0.03), (900.0, 20.0, 0.06), asphalt)
    Bm.box((0.0, 50.0, 0.06), (900.0, 5.2, 0.12), snow_drive)
    Bm.build()

    brick = _brick_mat("xd_brick")
    trim = mat("xd_trim", "#f7f5f0", 0.55)
    roofm = _noise_mat("xd_roof", "#45424a", "#55505a", scale=110.0, rough=0.85, bump=0.25)
    door = mat("xd_door", "#8b1e24", 0.5)
    warm_win = emit_mat("xd_win_glow", "#ffd685", 2.4)

    y0 = -26.0
    H = Batch("xd_house")
    gw, gd, gh, pitch = 21.0, 26.0, 11.0, math.radians(32)
    H.box((0.0, y0 - gd / 2, gh / 2), (gw, gd, gh), brick)
    ww, wd, wh = 30.0, 22.0, 10.0
    H.box((gw / 2 + ww / 2, y0 - 3 - wd / 2, wh / 2), (ww, wd, wh), brick)
    H.build()

    rise = gw / 2 * math.tan(pitch)
    for yy in (y0 + 0.01, y0 - gd - 0.01):
        me = S.bpy.data.meshes.new("xd_gable")
        me.from_pydata([(gw / 2, yy, gh), (-gw / 2, yy, gh), (0.0, yy, gh + rise)], [], [(0, 1, 2)])
        me.materials.append(brick)
        S._link(S.bpy.data.objects.new("xd_gable", me))
    slab = gw / 2 / math.cos(pitch) + 1.0
    for side in (-1, 1):
        r = box("xd_roof", (side * (gw / 4 + 0.25), y0 - gd / 2, gh + rise / 2 + 0.45), (slab, gd + 1.6, 0.6), roofm, bevel=0)
        r.rotation_euler[1] = side * pitch
        s2 = box("xd_roof_snow", (side * (gw / 4 + 0.25), y0 - gd / 2, gh + rise / 2 + 0.92), (slab + 0.3, gd + 1.9, 0.48), snowcap, bevel=0.08)
        s2.rotation_euler[1] = side * pitch

    wrise = wd / 2 * math.tan(math.radians(26))
    wslab = wd / 2 / math.cos(math.radians(26)) + 1.0
    for side in (-1, 1):
        r = box("xd_wroof", (gw / 2 + ww / 2 + 0.5, y0 - 3 - wd / 2 + side * (wd / 4 + 0.2), wh + wrise / 2 + 0.4),
                (ww + 1.0, wslab, 0.6), roofm, bevel=0)
        r.rotation_euler[0] = -side * math.radians(26)
        s2 = box("xd_wroof_snow", (gw / 2 + ww / 2 + 0.5, y0 - 3 - wd / 2 + side * (wd / 4 + 0.2), wh + wrise / 2 + 0.86),
                 (ww + 1.3, wslab + 0.3, 0.46), snowcap, bevel=0.08)
        s2.rotation_euler[0] = -side * math.radians(26)

    G = Batch("xd_facade")
    G.box((0.0, y0 + 0.15, 4.45), (17.2, 0.3, 8.9), trim)
    gdoor = mat("xd_gdoor", "#f0efe9", 0.45)
    for k in range(4):
        G.box((0.0, y0 + 0.35, 0.95 + k * 2.05), (16.0, 0.25, 1.85), gdoor)
    for k in range(4):
        G.box((-5.7 + k * 3.8, y0 + 0.5, 7.0), (3.0, 0.12, 0.85), warm_win)
    G.box((0.0, y0 + 0.2, gh + 0.2), (gw + 0.4, 0.4, 0.4), trim)

    wy = y0 - 3 + 0.01
    G.box((16.0, wy + 0.2, 3.6), (4.2, 0.3, 7.4), trim)
    G.box((16.0, wy + 0.35, 3.4), (3.4, 0.3, 6.8), door)
    for wx in (24.0, 34.0):
        G.box((wx, wy + 0.2, 5.6), (6.4, 0.3, 4.8), trim)
        G.box((wx, wy + 0.4, 5.6), (5.6, 0.25, 4.0), warm_win)
        G.box((wx, wy + 0.55, 5.6), (0.3, 0.12, 4.0), trim)
        G.box((wx, wy + 0.45, 3.05), (7.0, 0.9, 0.45), snowcap)

    # Multicolor glowing Christmas eaves bulbs along garage gable & house wing roofline!
    bulbs = [
        emit_mat("xd_b0", "#ff3355", 5.0),
        emit_mat("xd_b1", "#ffd43b", 5.0),
        emit_mat("xd_b2", "#2ee66b", 5.0),
        emit_mat("xd_b3", "#4dabf7", 5.0),
    ]
    for i in range(17):
        bx = -10.2 + i * (20.4 / 16.0)
        bz = gh + rise * (1.0 - abs(bx) / (gw / 2)) + 0.35
        G.box((bx, y0 + 0.55, bz), (0.34, 0.34, 0.42), bulbs[i % 4])
    for i in range(20):
        bx = 11.2 + i * 1.5
        G.box((bx, wy + 0.65, wh + 0.15), (0.34, 0.34, 0.42), bulbs[(i + 1) % 4])
    G.build()

    point((0.0, y0 + 3.0, 9.5), "#ffd280", 480.0, 1.4)
    point((22.0, wy + 3.0, 7.5), "#ffc978", 420.0, 1.4)

    # Holiday props: Wreaths on garage & front door, decorated yard pine, snowmen, sled, mailbox!
    PL.kenney_holiday("wreath-decorated", (0.0, y0 + 0.62, gh + rise * 0.52), yaw=0, scale=4.2)
    PL.kenney_holiday("wreath-decorated", (16.0, wy + 0.58, 5.1), yaw=0, scale=3.2)
    PL.kenney_holiday("tree-decorated-snow", (-13.5, -18.5, 0.0), yaw=20, scale=4.6, occ=True)
    PL.kenney_holiday("present-a-rectangle", (-11.8, -16.8, 0.0), yaw=35, scale=3.0, occ=True)
    PL.kenney_holiday("sled-long", (-9.4, -24.2, 0.0), yaw=15, scale=4.0)
    K.place("11901972106", (12.8, -8.5, 0.0), yaw=-28, scale=0.78, occ=True)
    K.place("mailbox", (-9.6, 20.5, 0.06), yaw=90, scale=0.95, occ=True)
    for sx, sy, sc in ((-11.5, 6.0, 4.6), (11.5, 8.0, 4.4), (-16.0, 21.0, 5.0), (16.0, 21.5, 5.0)):
        PL.kenney_holiday("snow-pile", (sx, sy, 0.0), yaw=sx * 11, scale=sc)

    # Neighbor houses & snowy streetlamps + Roblox Snowy Pines (2620742046)
    P = S._models()
    HOUSES = ["8881398029", "9870718323", "8990504731"]
    for i, x in enumerate((-75.0, 72.0)):
        P.place(HOUSES[i % 3], (x, -46.0, 0), yaw=0, scale=1.0, shadows=False)
    for i, x in enumerate((-60.0, -10.0, 40.0, 90.0)):
        P.place(HOUSES[(i + 1) % 3], (x, 78.0, 0), yaw=180, scale=1.0, shadows=False)
    for lx in (-32.0, 28.0):
        K.place("lamp", (lx, 22.0, 0.12), yaw=180, scale=0.9, occ=True)
        PL.kenney_holiday("wreath-decorated", (lx, 21.5, 12.0), yaw=0, scale=2.8)
    for (x, y, sc) in ((-36.0, -12.0, 0.48), (44.0, -10.0, 0.46), (-46.0, 14.0, 0.44), (44.0, 14.0, 0.45),
                       (-16.0, 64.0, 0.50), (30.0, 62.0, 0.46), (-24.0, -68.0, 0.62), (28.0, -70.0, 0.65)):
        K.place("2620742046", (x, y, 0.0), yaw=x * 7, scale=sc, shadows=abs(y) < 50)
    for i in range(60):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(95, 220)
        K.place("2620742046", (math.cos(a) * r, math.sin(a) * r, 0.0), yaw=rng.uniform(0, 360),
                scale=rng.uniform(0.55, 0.85), shadows=False)
