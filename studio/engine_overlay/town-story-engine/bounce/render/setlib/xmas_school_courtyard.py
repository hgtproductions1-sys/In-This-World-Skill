"""xmas_school_courtyard: Snowy Maple Hill School Courtyard on the final week before Winter Break.

Red-brick school facade with snow-capped cornice & window sills, glowing warm classroom windows, 3 holiday wreaths,
WINTER FESTIVAL banner, courtyard decorated Roblox Christmas Tree, wreath-wrapped lamps with overhead multicolor
fairy-light strings, two snowy benches (bench_l, bench_r), snowmen, and Roblox Snowy Pines.
"""
import math

import proplib as PL
import sets_school as K
from sets import Batch, _brick_mat, _noise_mat, asphalt_mat, emit_mat, mat, plane, point


def build(rng, lk):
    snow = _noise_mat("xsc_snow", "#eaf3ff", "#ffffff", scale=12.0, rough=0.52, bump=0.22, detail=5)
    walk = _noise_mat("xsc_walk", "#cad7eb", "#e1ebf8", scale=24.0, rough=0.62, bump=0.15)
    asphalt = asphalt_mat("xsc_road")
    snowcap = mat("xsc_snowcap", "#f7fbff", 0.46)
    plane("xsc_ground_snow", -900, -900, 900, 900, 0.0, snow)

    G = Batch("xsc_paths")
    G.box((0.0, -2.0, 0.04), (160.0, 12.0, 0.08), walk)
    G.box((0.0, -10.5, 0.04), (14.0, 14.0, 0.08), walk)
    G.box((0.0, 14.0, 0.03), (400.0, 16.0, 0.06), asphalt)
    G.build()

    brick = _brick_mat("xsc_brick", "#a3483c", "#8e3c31", "#ded3cc", scale=1.7)
    stone = mat("xsc_stone", "#e9e5dc", 0.6)
    door_m = mat("xsc_door", "#22543d", 0.5)
    win_glow = emit_mat("xsc_win", "#ffd98e", 2.2)

    Y0, W, H = -18.5, 92.0, 19.0
    B = Batch("xsc_school")
    B.box((0.0, Y0 - 9.0, H / 2), (W, 18.0, H), brick)
    B.box((0.0, Y0 + 0.25, H + 0.4), (W + 1.4, 1.4, 0.8), stone)
    B.box((0.0, Y0 + 0.30, H + 1.0), (W + 1.8, 1.7, 0.45), snowcap)
    # Entrance portico
    B.box((0.0, Y0 + 1.2, 6.2), (16.0, 2.4, 12.4), stone)
    B.box((0.0, Y0 + 1.4, 12.6), (17.2, 3.0, 0.6), snowcap)
    for dx in (-2.4, 2.4):
        B.box((dx, Y0 + 2.42, 4.1), (4.0, 0.25, 8.2), door_m)
        B.box((dx, Y0 + 2.55, 5.2), (2.4, 0.12, 3.6), win_glow)
    # Classroom windows across 2 floors with snow sills
    for floor_z in (5.5, 13.2):
        for kx in (-36, -27, -18, 18, 27, 36):
            B.box((kx, Y0 + 0.2, floor_z), (5.2, 0.3, 4.8), stone)
            B.box((kx, Y0 + 0.36, floor_z), (4.5, 0.12, 4.1), win_glow)
            B.box((kx, Y0 + 0.45, floor_z - 2.45), (5.6, 0.8, 0.35), snowcap)
    B.box((0.0, Y0 + 2.45, 10.4), (14.4, 0.3, 2.2), mat("xsc_banner", "#b91c1c", 0.5))

    # Overhead fairy-light bulbs strung across courtyard lamps
    bulbs = [
        emit_mat("xsc_b0", "#ffd966", 4.8),
        emit_mat("xsc_b1", "#ff3b5c", 4.5),
        emit_mat("xsc_b2", "#38e578", 4.5),
        emit_mat("xsc_b3", "#66d9ff", 4.5),
    ]
    for side_x in (-1, 1):
        p0 = (side_x * 7.5, Y0 + 2.4, 12.0)
        p1 = (side_x * 16.5, 4.5, 13.5)
        for i in range(13):
            u = i / 12.0
            bx = p0[0] + (p1[0] - p0[0]) * u
            by = p0[1] + (p1[1] - p0[1]) * u
            bz = p0[2] + (p1[2] - p0[2]) * u - 1.2 * 4.0 * u * (1.0 - u)
            B.box((bx, by, bz), (0.28, 0.28, 0.34), bulbs[i % 4])
    B.build()

    K.text("WINTER BREAK", (0.0, Y0 + 2.68, 10.4), 1.35, "#fff3b0", emit=2.2)
    for wx in (-5.2, 0.0, 5.2):
        PL.kenney_holiday("wreath-decorated", (wx, Y0 + 2.6, 8.6 if wx != 0 else 8.9), yaw=0, scale=3.2)
    point((0.0, Y0 + 4.0, 8.5), "#ffd480", 520.0, 1.4)

    # Decorated Roblox Christmas Tree on left lawn + Snowman & Nutcracker on right lawn
    K.place("16638069675", (-21.0, -10.5, 0.0), yaw=18, scale=0.58, occ=True)
    K.place("112611696733811", (-17.2, -7.8, 0.0), yaw=25, scale=0.48, occ=True)
    K.place("125758123706494", (19.5, -9.0, 0.0), yaw=-28, scale=0.78, occ=True)
    PL.kenney_holiday("snowman-hat", (23.0, -6.5, 0.0), yaw=-40, scale=4.0, occ=True)

    # Courtyard Benches (SEATS bench_l=(-7.5, -2.4), bench_r=(7.5, -2.4)) & Wreath Lamps
    for bx in (-7.5, 7.5):
        K.place("park_bench", (bx, -2.4, 0.04), yaw=0, scale=0.92, occ=True)
    for lx in (-16.5, 16.5):
        K.place("lamp", (lx, 4.5, 0.05), yaw=180, scale=0.88, occ=True)
        PL.kenney_holiday("wreath-decorated", (lx, 4.0, 11.5), yaw=0, scale=2.9)
        point((lx, 4.5, 13.5), "#ffd685", 320.0, 0.9)
    for sx, sy, sc in ((-12.5, 4.5, 4.5), (12.5, 4.5, 4.5), (-25.0, -2.0, 5.2), (25.0, -2.0, 5.2)):
        PL.kenney_holiday("snow-pile", (sx, sy, 0.0), yaw=sx * 8, scale=sc)

    # Snowy Pines flanking the school & across the street
    for x in (-54.0, -44.0, 44.0, 54.0):
        K.place("2620742046", (x, -12.0, 0.0), yaw=x * 5, scale=0.52, shadows=True)
    for i in range(44):
        a = rng.uniform(0.05 * math.pi, 0.95 * math.pi)
        r = rng.uniform(36, 130)
        x, y = math.cos(a) * r, math.sin(a) * r
        if abs(x) < 22 + 0.28 * y:
            continue
        K.place("2620742046", (x, y, 0.0), yaw=rng.uniform(0, 360), scale=rng.uniform(0.40, 0.65), shadows=r < 65, occ=r < 75)
