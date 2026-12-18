"""xmas_town_square: Snowy Maple Hill Christmas Market Plaza & Giant Town Christmas Tree.

Combines real converted free Roblox Creator Store holiday models (16638069675 Giant Christmas Tree, 112611696733811
Presents, 11466549093 Lit Christmas Arch, 11901972106 & 125758123706494 Snowmen, 2620742046 Snowy Pines, 15077974482
StreetLamps, 14874085291 Park Benches) with Kenney CC0 3D Holiday Kit GLBs (nutcracker, wreath-decorated, lights-colored,
present-a-cube, present-b-round, snow-pile) and warm emissive fairy-light garlands for GPU depth-of-field bokeh.
"""
import math

import proplib as PL
import sets as S
import sets_school as K
from sets import Batch, _noise_mat, emit_mat, mat, occluder, plane, point


def _market_stall(cx, cy, title, awning_c1, awning_c2):
    wood = mat("ms_wood_" + title[:3], "#7a4928", 0.65)
    dark = mat("ms_dark_" + title[:3], "#4e2d16", 0.7)
    snow = mat("ms_snow_" + title[:3], "#f6faff", 0.48)
    c1 = mat("ms_aw1_" + title[:3], awning_c1, 0.55)
    c2 = mat("ms_aw2_" + title[:3], awning_c2, 0.55)
    bulb_gold = emit_mat("ms_bulb_" + title[:3], "#ffd97d", 4.2)

    B = Batch("stall_" + title[:3])
    # Counter front at y = cy + 1.0 (matches propinfo SURFACES z=3.15)
    B.box((cx, cy + 1.0, 1.55), (7.6, 2.1, 3.1), wood)
    B.box((cx, cy + 1.0, 3.12), (8.0, 2.4, 0.12), dark)
    # Back wall & side posts
    B.box((cx, cy - 1.8, 3.6), (7.6, 0.4, 7.2), dark)
    for sx in (-3.5, 3.5):
        B.box((cx + sx, cy + 1.8, 3.5), (0.38, 0.38, 7.0), dark)
    # Striped pitched awning + snow cap
    for i in range(7):
        ax = cx - 3.3 + i * 1.1
        B.box((ax, cy + 0.1, 7.25), (1.12, 4.8, 0.28), c1 if i % 2 == 0 else c2)
    B.box((cx, cy - 0.1, 7.52), (8.2, 4.6, 0.26), snow)
    # Warm fairy bulbs under awning
    for i in range(8):
        bx = cx - 3.5 + i * 1.0
        B.box((bx, cy + 2.25, 6.92), (0.24, 0.24, 0.30), bulb_gold)
    obs = B.build()
    obs.append(K.text(title, (cx, cy + 2.28, 6.25), 0.78, "#fff4c2", emit=2.0))
    point((cx, cy + 0.6, 5.4), "#ffcc7a", 420.0, 0.8)
    PL.kenney_holiday("wreath-decorated", (cx, cy - 1.45, 4.6), yaw=0, scale=3.6)
    PL.kenney_holiday("lights-colored", (cx, cy + 2.22, 6.65), yaw=0, scale=6.8)
    occluder(obs)


def _fairy_garland(B, p0, p1, sag, mats):
    n = 14
    for i in range(n + 1):
        u = i / n
        x = p0[0] + (p1[0] - p0[0]) * u
        y = p0[1] + (p1[1] - p0[1]) * u
        z = p0[2] + (p1[2] - p0[2]) * u - sag * 4.0 * u * (1.0 - u)
        B.box((x, y, z), (0.28, 0.28, 0.34), mats[i % len(mats)])


def build(rng, lk):
    snow = _noise_mat("xts_snow", "#eaf3ff", "#ffffff", scale=12.0, rough=0.52, bump=0.22, detail=5)
    plane("xts_snow_plane", -900, -900, 900, 900, 0.0, snow)
    cobble = _noise_mat("xts_cobble", "#c3d2e8", "#dce7f7", scale=26.0, rough=0.62, bump=0.18)
    ice_rim = mat("xts_rim", "#e3eefc", 0.42)

    G = Batch("xts_plaza")
    G.cone((0.0, -2.0, 0.03), 18.5, 18.5, 0.08, cobble, sides=32)
    G.box((0.0, 1.5, 0.035), (110.0, 9.0, 0.07), cobble)
    G.box((0.0, -14.0, 0.035), (14.0, 24.0, 0.07), cobble)
    G.cone((0.0, -18.5, 0.12), 6.2, 5.8, 0.45, ice_rim, sides=24)
    G.build()

    # Centerpiece: Giant Roblox Decorated Christmas Tree + glowing lights + presents + Nutcracker guards
    K.place("16638069675", (0.0, -18.5, 0.45), yaw=15, scale=0.82)
    point((0.0, -16.0, 10.5), "#ffd478", 950.0, 1.8)
    point((0.0, -15.5, 4.5), "#ffb86c", 520.0, 1.2)
    K.place("112611696733811", (-5.2, -14.2, 0.05), yaw=22, scale=0.58, occ=True)
    K.place("112611696733811", (5.4, -14.0, 0.05), yaw=-24, scale=0.55, occ=True)
    PL.kenney_holiday("present-a-cube", (-2.2, -13.4, 0.05), yaw=15, scale=3.2, occ=True)
    PL.kenney_holiday("present-b-round", (2.4, -13.2, 0.05), yaw=-20, scale=3.2, occ=True)
    PL.kenney_holiday("nutcracker", (-7.4, -13.5, 0.05), yaw=14, scale=4.8, occ=True)
    PL.kenney_holiday("nutcracker", (7.4, -13.5, 0.05), yaw=-14, scale=4.8, occ=True)

    # Left & Right Christmas Market Stalls (surfaces registered in propinfo.py)
    _market_stall(-13.0, -10.8, "SNOW GLOBES", "#c9182b", "#fff8f0")
    _market_stall(13.0, -10.8, "HOT COCOA", "#1b6b3a", "#fff8f0")

    # Lit Roblox Christmas Hedge Archway behind the tree plaza + Sleigh display on far right
    K.place("11466549093", (0.0, -31.0, 0.05), yaw=90, scale=0.95)
    K.place("126551004041772", (25.0, -15.0, 0.05), yaw=-55, scale=0.82, occ=True)
    K.place("2593148613", (21.0, -9.5, 0.05), yaw=-55, scale=1.0, occ=True)

    # Two snowy park benches (matching SEATS bench_l=(-9.5, 2.2), bench_r=(9.5, 2.2), facing +y yaw=0)
    for bx in (-9.5, 9.5):
        K.place("park_bench", (bx, 2.2, 0.04), yaw=0, scale=0.92, occ=True)

    # Wreath-decorated Roblox streetlamps + overhead fairy-light garlands (creates dreamy bokeh orbs!)
    bulb_mats = [
        emit_mat("xts_b_gold", "#ffd966", 4.8),
        emit_mat("xts_b_red", "#ff3b5c", 4.5),
        emit_mat("xts_b_grn", "#38e578", 4.5),
        emit_mat("xts_b_ice", "#66d9ff", 4.5),
    ]
    FG = Batch("xts_fairy_strings")
    lamp_pts = [(-17.5, -3.5), (17.5, -3.5), (-19.5, 7.5), (19.5, 7.5)]
    for lx, ly in lamp_pts:
        K.place("lamp", (lx, ly, 0.05), yaw=180 if ly < 0 else 0, scale=0.85, occ=True)
        PL.kenney_holiday("wreath-decorated", (lx, ly + (0.45 if ly < 0 else -0.45), 11.5), yaw=0, scale=3.0)
        point((lx, ly, 13.5), "#ffd88a", 320.0, 0.9)
    _fairy_garland(FG, (-17.5, -3.5, 13.8), (-4.0, -16.0, 15.5), 1.4, bulb_mats)
    _fairy_garland(FG, (17.5, -3.5, 13.8), (4.0, -16.0, 15.5), 1.4, bulb_mats)
    _fairy_garland(FG, (-17.5, -3.5, 13.8), (-19.5, 7.5, 13.8), 1.1, bulb_mats)
    _fairy_garland(FG, (17.5, -3.5, 13.8), (19.5, 7.5, 13.8), 1.1, bulb_mats)
    for o in FG.build(shadows=False):
        o.visible_shadow = False

    # Snowmen & snowbanks
    K.place("11901972106", (-21.5, -11.0, 0.0), yaw=35, scale=0.82, occ=True)
    PL.kenney_holiday("snowman-hat", (21.5, -5.0, 0.0), yaw=-35, scale=4.2, occ=True)
    for sx, sy, sc in ((-14.0, 6.2, 4.5), (14.5, 6.4, 4.2), (-23.0, -2.0, 5.5), (24.0, 1.5, 5.2)):
        PL.kenney_holiday("snow-pile", (sx, sy, 0.0), yaw=sx * 9, scale=sc)

    # Cozy festive town houses & cabins in mid-background + snowy pine horizon ring
    for hx, hy, hyaw, hid in (
        (-46.0, -38.0, 20, "8881398029"),
        (46.0, -38.0, -20, "9870718323"),
        (-62.0, 18.0, 75, "8990504731"),
        (64.0, 20.0, -75, "8881398029"),
    ):
        K.place(hid, (hx, hy, 0.0), yaw=hyaw, scale=0.95, shadows=False)

    for i in range(72):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(32, 145)
        x, y = math.cos(a) * r, math.sin(a) * r
        if y > -2 and abs(x) < 22 + 0.32 * max(0.0, y):
            continue
        if -38 < y < -8 and abs(x) < 28:
            continue
        K.place("2620742046", (x, y, 0.0), yaw=rng.uniform(0, 360), scale=rng.uniform(0.36, 0.62), shadows=r < 65, occ=r < 75)
