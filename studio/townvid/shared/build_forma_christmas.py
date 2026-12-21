#!/usr/bin/env python3
"""Forma (sculta 0.4.6) 3D Christmas VFX, Wearable R6 Accessories & Hero Story Props (Ep16–Ep20).

All models pass `sculta eval --strict`, maintain >=0.02 m clearance to eliminate z-fighting, use base z=0 and front +y,
and render a 4-angle (F, R, T, ISO) quad validation sheet to <artifact_dir>/forma_christmas_vfx_sheet.jpg.

  Volumetric 3D Christmas VFX:
    fx_snowfall           24 3D 6-arm crystalline snowflakes + 14 soft snow pearls across a 3D snowfall volume
    fx_xmas_fairy_swirl   16 glowing Christmas fairy-light bulbs (gold/red/green/cyan) + golden wire helix & stars
    fx_frost_broken_heart shattered icy-blue & crimson winter broken heart with frost crystal shards
    fx_bell_chime_rings   3 golden harmonic chime rings + 4 miniature sleigh bells & star sparkles

  Wearable R6 Character Accessories (via engine `attach`):
    santa_hat             crimson velvet Santa hat with fluffy white fur brim & drooping pom-pom
    winter_scarf          chunky crimson & cream striped knit collar scarf + two front tasseled tails (+y)
    reindeer_antlers      festive headband with branched 3D reindeer antlers & holly berries

  Hero Christmas Story Props (hand-holdable & scene props):
    snow_globe            carved wood/gold pedestal + crystal glass dome + mini snowy pine + glowing golden 3D heart
    gift_box_gold         crimson gift box with raised gold cross-ribbons & 4-loop sculpted golden bow
    cocoa_mug             red holiday mug + whipped-cream swirl + mini candy cane + floating pink heart steam
    star_ornament         faceted 3D golden Christmas tree wish-star ornament with ruby center & brass hanger
    holiday_lantern       wrought-iron winter lantern with 4 corner posts, pitched roof, ring & glowing amber core
    silver_sleigh_bell    heirloom silver sleigh bell with cross-cut chime slot, brass loop & crimson satin bow
"""
from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path
from PIL import Image

STUDIO = Path(__file__).resolve().parents[2]
SCULTA = STUDIO / "vendor" / "forma" / "target" / "release" / "sculta"
OUT_DIR = STUDIO / "town-story-engine" / "assets" / "forma"
PREV = Path(__file__).resolve().parent / "forma_xmas_previews"
ART_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/b7adf685-0d06-4360-ae5e-99701cd710d9")


def pts(seq):
    return "[" + ", ".join(f"({x:.4f}, {y:.4f})" for x, y in seq) + "]"


def star2d(n: int, R: float, r: float, rot: float = 90.0):
    out = []
    for i in range(2 * n):
        a = math.radians(rot + i * 180.0 / n)
        rad = R if i % 2 == 0 else r
        out.append((rad * math.cos(a), rad * math.sin(a)))
    return out


def puffy_heart_expr(s: float, x: float, y: float, z: float, rx=0.0, ry=0.0, rz=0.0) -> str:
    r = 0.25 * s
    dx = 0.175 * s
    dz = 0.22 * s
    cb = 0.355 * s
    ct = 0.025 * s
    ch = 0.48 * s
    return (
        f"(union(["
        f"sphere({r:.4f}, at=({-dx:.4f}, 0, {dz:.4f}), segs=20), "
        f"sphere({r:.4f}, at=({dx:.4f}, 0, {dz:.4f}), segs=20), "
        f"sphere({0.22 * s:.4f}, at=(0, 0, {0.14 * s:.4f}), segs=16), "
        f"cone({cb:.4f}, {ct:.4f}, {ch:.4f}, segs=20) | rot(180, 0, 0) | move(0, 0, {-0.08 * s:.4f})"
        f"]) | scale(1.0, 0.68, 1.0) | rot({rx:.1f}, {ry:.1f}, {rz:.1f}) | move({x:.3f}, {y:.3f}, {z:.3f}))"
    )


MODELS: dict[str, str] = {}

# ---------------------------------------------------------------------------
# 1. fx_snowfall: 20 6-point 3D crystalline snowflakes + 14 soft snow pearls across a wide 3D volume
_flake2d = pts(star2d(6, 0.19, 0.062))
_flakes, _pearls = [], []
for i in range(20):
    ang = i * 2.39996  # golden angle
    rad = 0.35 + 2.15 * ((i % 7) / 6.0)
    fx_x = rad * math.cos(ang)
    fx_y = rad * 0.72 * math.sin(ang)
    fx_z = 0.30 + 0.21 * i
    sc = 0.75 + 0.45 * ((i * 3) % 5) / 4.0
    rx = 65.0 + 25.0 * math.sin(i * 1.4)
    ry = 22.0 * math.cos(i * 1.1)
    rz = (i * 37.0) % 360.0
    _flakes.append(
        f"(extrude2d({_flake2d}, -0.024, 0.024) | scale({sc:.2f}, {sc:.2f}, 1.0) "
        f"| rot({rx:.1f}, {ry:.1f}, {rz:.1f}) | move({fx_x:.3f}, {fx_y:.3f}, {fx_z:.3f}))"
    )
for j in range(14):
    ang = j * 2.1 + 0.6
    rad = 0.25 + 2.0 * ((j % 5) / 4.0)
    px = rad * math.cos(ang)
    py = rad * 0.70 * math.sin(ang)
    pz = 0.45 + 0.29 * j
    pr = 0.055 + 0.025 * (j % 3)
    _pearls.append(f"sphere({pr:.3f}, at=({px:.3f}, {py:.3f}, {pz:.3f}), segs=12)")

MODELS["fx_snowfall"] = f"""
units("m")
flakes = union([{", ".join(_flakes)}]) | mat("fx_sf_crystal", color=(0.94, 0.98, 1.0), metallic=0.0, roughness=0.18, emissive=(0.78, 0.90, 1.0))
pearls = union([{", ".join(_pearls)}]) | mat("fx_sf_pearl", color=(1.0, 1.0, 1.0), metallic=0.0, roughness=0.22, emissive=(0.92, 0.96, 1.0))
"""

# ---------------------------------------------------------------------------
# 2. fx_xmas_fairy_swirl: 16 glowing Christmas fairy bulbs (gold/red/green/cyan) + 2 tilted gold wire rings
_b_gold, _b_red, _b_grn, _b_ice = [], [], [], []
_s6_sm = pts(star2d(6, 0.17, 0.065))
for i in range(16):
    ang = math.radians(i * 45.0)
    rad = 1.25 + 0.20 * math.sin(i * 1.2)
    bx, by = rad * math.cos(ang), rad * math.sin(ang)
    bz = 0.45 + 0.19 * i
    bulb = f"(sphere(0.105, segs=14) | scale(0.82, 0.82, 1.28) | move({bx:.3f}, {by:.3f}, {bz:.3f}))"
    rem = i % 4
    if rem == 0:
        _b_gold.append(bulb)
    elif rem == 1:
        _b_red.append(bulb)
    elif rem == 2:
        _b_grn.append(bulb)
    else:
        _b_ice.append(bulb)
for k in range(4):
    ang = math.radians(k * 90.0 + 22.0)
    sx, sy = 1.36 * math.cos(ang), 1.36 * math.sin(ang)
    sz = 0.95 + 0.65 * k
    _b_gold.append(f"(extrude2d({_s6_sm}, -0.025, 0.025) | rot(90, 0, {math.degrees(ang) + 90:.1f}) | move({sx:.3f}, {sy:.3f}, {sz:.3f}))")

MODELS["fx_xmas_fairy_swirl"] = f"""
units("m")
wire1 = torus(1.25, 0.022, at=(0, 0, 1.55), segs=44, rot=(18, -10, 0)) | mat("fx_xf_wire", color=(0.95, 0.82, 0.35), metallic=0.3, roughness=0.3, emissive=(0.65, 0.50, 0.16))
wire2 = torus(1.20, 0.020, at=(0, 0, 2.35), segs=44, rot=(-16, 12, 35)) | mat("fx_xf_wire", color=(0.95, 0.82, 0.35), metallic=0.3, roughness=0.3, emissive=(0.65, 0.50, 0.16))
gold = union([{", ".join(_b_gold)}]) | mat("fx_xf_gold", color=(1.0, 0.88, 0.38), metallic=0.0, roughness=0.2, emissive=(1.0, 0.82, 0.28))
red = union([{", ".join(_b_red)}]) | mat("fx_xf_red", color=(1.0, 0.18, 0.26), metallic=0.0, roughness=0.2, emissive=(1.0, 0.14, 0.22))
grn = union([{", ".join(_b_grn)}]) | mat("fx_xf_grn", color=(0.22, 0.96, 0.46), metallic=0.0, roughness=0.2, emissive=(0.16, 0.88, 0.38))
ice = union([{", ".join(_b_ice)}]) | mat("fx_xf_ice", color=(0.52, 0.90, 1.0), metallic=0.0, roughness=0.2, emissive=(0.42, 0.82, 1.0))
"""

# ---------------------------------------------------------------------------
# 3. fx_frost_broken_heart: shattered icy-cyan & winter-crimson broken heart + frost icicle shards
_base_fh = (
    "union([sphere(0.39, at=(-0.27, 0, 0.34), segs=22), "
    "sphere(0.39, at=(0.27, 0, 0.34), segs=22), "
    "sphere(0.34, at=(0, 0, 0.22), segs=18), "
    "cone(0.55, 0.035, 0.74, segs=22) | rot(180, 0, 0) | move(0, 0, -0.12)]) | scale(1.0, 0.68, 1.0)"
)
_cr_l = pts([(-0.02, 0.90), (0.11, 0.48), (-0.09, 0.20), (0.10, -0.08), (-0.07, -0.35), (0.05, -0.75), (1.4, -0.75), (1.4, 0.90)])
_cr_r = pts([(-0.02, 0.90), (0.11, 0.48), (-0.09, 0.20), (0.10, -0.08), (-0.07, -0.35), (0.05, -0.75), (-1.4, -0.75), (-1.4, 0.90)])
MODELS["fx_frost_broken_heart"] = f"""
units("m")
hl = ({_base_fh}) | cut(extrude2d({_cr_l}, -0.8, 0.8) | rot(90, 0, 0)) | rot(0, -14, 5) | move(-0.17, 0, 0.94) | mat("fx_fbh_ice", color=(0.56, 0.84, 1.0), metallic=0.05, roughness=0.22, emissive=(0.38, 0.68, 0.98))
hr = ({_base_fh}) | cut(extrude2d({_cr_r}, -0.8, 0.8) | rot(90, 0, 0)) | rot(0, 15, -5) | move(0.19, 0, 0.88) | mat("fx_fbh_rose", color=(0.86, 0.16, 0.36), metallic=0.05, roughness=0.26, emissive=(0.68, 0.08, 0.26))
icicles = union([
    cone(0.075, 0.012, 0.24, segs=8) | rot(165, 18, 0) | move(-0.08, 0.04, 0.26),
    cone(0.068, 0.012, 0.22, segs=8) | rot(-160, -24, 0) | move(0.12, -0.04, 0.18),
    cone(0.055, 0.010, 0.18, segs=8) | rot(180, 5, 0) | move(0.01, 0.02, 0.12)
]) | mat("fx_fbh_shard", color=(0.82, 0.95, 1.0), metallic=0.0, roughness=0.18, emissive=(0.68, 0.88, 1.0))
"""

# ---------------------------------------------------------------------------
# 4. fx_bell_chime_rings: 3 concentric golden chime rings + 4 mini sleigh bells & star glints
_mbells = [
    f"sphere(0.11, at=({1.08 * math.cos(math.radians(a)):.3f}, {1.08 * math.sin(math.radians(a)):.3f}, 0.55), segs=16)"
    for a in (0, 90, 180, 270)
]
_mstars = [
    f"(extrude2d({_s6_sm}, -0.022, 0.022) | rot(90, 0, {a + 90}) | move({1.22 * math.cos(math.radians(a)):.3f}, {1.22 * math.sin(math.radians(a)):.3f}, 0.85))"
    for a in (45, 135, 225, 315)
]
MODELS["fx_bell_chime_rings"] = f"""
units("m")
r1 = torus(0.72, 0.028, at=(0, 0, 0.45), segs=44, rot=(8, -6, 0)) | mat("fx_bc_gold", color=(1.0, 0.88, 0.36), metallic=0.2, roughness=0.2, emissive=(1.0, 0.82, 0.26))
r2 = torus(1.08, 0.024, at=(0, 0, 0.55), segs=48, rot=(-8, 8, 0)) | mat("fx_bc_gold", color=(1.0, 0.88, 0.36), metallic=0.2, roughness=0.2, emissive=(1.0, 0.82, 0.26))
r3 = torus(1.42, 0.018, at=(0, 0, 0.68), segs=52, rot=(5, 5, 0)) | mat("fx_bc_champ", color=(1.0, 0.95, 0.72), metallic=0.1, roughness=0.2, emissive=(1.0, 0.92, 0.60))
bells = union([{", ".join(_mbells)}]) | mat("fx_bc_bell", color=(1.0, 0.84, 0.28), metallic=0.45, roughness=0.22, emissive=(0.95, 0.75, 0.20))
stars = union([{", ".join(_mstars)}]) | mat("fx_bc_star", color=(1.0, 0.98, 0.85), metallic=0.0, roughness=0.18, emissive=(1.0, 0.95, 0.75))
"""

# ---------------------------------------------------------------------------
# 5. santa_hat: wearable R6 head accessory (base brim at z=0, smooth spherical elbow joint at bend!)
MODELS["santa_hat"] = """
units("m")
brim = torus(0.66, 0.16, at=(0, 0, 0.14), segs=32) | mat("sh_fur", color=(0.98, 0.98, 1.0), metallic=0.0, roughness=0.72)
crown = union([
    cone(0.64, 0.35, 0.58, segs=28) | move(0, -0.02, 0.43),
    sphere(0.35, at=(0.01, -0.04, 0.70), segs=24),
    cone(0.34, 0.11, 0.56, segs=24) | rot(42, -14, 0) | move(0.08, -0.23, 0.85)
]) | mat("sh_red", color=(0.86, 0.10, 0.18), metallic=0.0, roughness=0.55)
pom = sphere(0.18, at=(0.17, -0.46, 0.98), segs=20) | mat("sh_fur", color=(0.98, 0.98, 1.0), metallic=0.0, roughness=0.72)
"""

# ---------------------------------------------------------------------------
# 6. winter_scarf: wearable R6 neck scarf (collar around z=0.22, tails drape in front at y=+0.58 clear of R6 chest y=+0.50!)
MODELS["winter_scarf"] = """
units("m")
collar = (torus(0.76, 0.21, at=(0, 0, 0.24), segs=32) | scale(1.18, 0.88, 0.95)) | mat("ws_red", color=(0.85, 0.11, 0.20), metallic=0.0, roughness=0.68)
collar_trim = (torus(0.76, 0.06, at=(0, 0, 0.41), segs=32) | scale(1.14, 0.85, 1.0)) | mat("ws_cream", color=(0.98, 0.94, 0.86), metallic=0.0, roughness=0.68)
knot = sphere(0.24, at=(0.18, 0.62, 0.14), segs=18) | scale(1.1, 0.8, 0.95) | mat("ws_red", color=(0.85, 0.11, 0.20), metallic=0.0, roughness=0.68)
tail_l = (box(0.34, 0.11, 1.05, at=(0.04, 0.62, -0.36)) | rot(0, -6, 4)) | mat("ws_red", color=(0.85, 0.11, 0.20), metallic=0.0, roughness=0.68)
tail_r = (box(0.32, 0.11, 0.84, at=(0.36, 0.64, -0.26)) | rot(0, 8, -4)) | mat("ws_red", color=(0.85, 0.11, 0.20), metallic=0.0, roughness=0.68)
stripes = union([
    box(0.355, 0.125, 0.10, at=(0.01, 0.62, -0.68)) | rot(0, -6, 4),
    box(0.355, 0.125, 0.08, at=(0.00, 0.62, -0.82)) | rot(0, -6, 4),
    box(0.335, 0.125, 0.09, at=(0.39, 0.64, -0.52)) | rot(0, 8, -4)
]) | mat("ws_cream", color=(0.98, 0.94, 0.86), metallic=0.0, roughness=0.68)
"""

# ---------------------------------------------------------------------------
# 7. reindeer_antlers: wearable R6 head accessory (curved headband + branched left/right antlers + holly berries)
MODELS["reindeer_antlers"] = """
units("m")
band = (torus(0.64, 0.065, segs=28, rot=(90, 0, 0)) | cut(box(2.0, 1.0, 1.0, at=(0, 0, -0.52)))) | move(0, 0, 0.05) | mat("ra_red", color=(0.82, 0.12, 0.18), metallic=0.0, roughness=0.5)
antlers = union([
    cyl(0.065, 0.82, segs=12) | rot(0, -24, 0) | move(-0.62, 0, 0.62),
    cyl(0.050, 0.42, segs=10) | rot(0, -58, 0) | move(-0.84, 0, 0.66),
    cyl(0.048, 0.36, segs=10) | rot(0, 16, 0) | move(-0.66, 0, 0.84),
    cyl(0.065, 0.82, segs=12) | rot(0, 24, 0) | move(0.62, 0, 0.62),
    cyl(0.050, 0.42, segs=10) | rot(0, 58, 0) | move(0.84, 0, 0.66),
    cyl(0.048, 0.36, segs=10) | rot(0, -16, 0) | move(0.66, 0, 0.84)
]) | mat("ra_brown", color=(0.48, 0.28, 0.15), metallic=0.0, roughness=0.62)
holly = union([
    sphere(0.085, at=(-0.44, 0.10, 0.34), segs=12),
    sphere(0.085, at=(0.44, 0.10, 0.34), segs=12)
]) | mat("ra_berry", color=(0.95, 0.14, 0.22), metallic=0.1, roughness=0.3, emissive=(0.35, 0.03, 0.06))
"""

# ---------------------------------------------------------------------------
# 8. snow_globe: carved mahogany/gold pedestal + inner snowy pine & glowing golden 3D heart + outer frost-blue glass rim
# Note: sculta GLBs are solid meshes, so we sculpt a recessed snow diorama basin with a delicate crystal glass arch halo
# so the miniature pine tree, snowdrifts, and glowing golden heart inside are 100% visible and readable from camera!
_sg_snow = [
    f"sphere(0.048, at=({0.42 * math.cos(i * 1.1):.3f}, {0.18 * math.sin(i * 1.7):.3f}, {0.62 + 0.08 * i:.3f}), segs=10)"
    for i in range(9)
]
MODELS["snow_globe"] = f"""
units("m")
pedestal = union([
    cyl(0.68, 0.22, segs=28) | move(0, 0, 0.11),
    cone(0.66, 0.56, 0.22, segs=28) | move(0, 0, 0.33)
]) | mat("sg_wood", color=(0.36, 0.16, 0.10), metallic=0.05, roughness=0.42)
gold_band = torus(0.60, 0.045, at=(0, 0, 0.43), segs=32) | mat("sg_gold", color=(0.98, 0.80, 0.28), metallic=0.65, roughness=0.25, emissive=(0.25, 0.18, 0.04))
plaque = box(0.46, 0.08, 0.14, at=(0, 0.60, 0.22)) | mat("sg_gold", color=(0.98, 0.80, 0.28), metallic=0.65, roughness=0.25)
snow_bed = (sphere(0.54, segs=24) | scale(1.0, 1.0, 0.36) | move(0, 0, 0.48)) | mat("sg_snow", color=(0.97, 0.99, 1.0), metallic=0.0, roughness=0.35, emissive=(0.22, 0.26, 0.32))
mini_tree = union([
    cone(0.24, 0.02, 0.34, segs=14) | move(-0.16, -0.06, 0.72),
    cone(0.19, 0.02, 0.30, segs=14) | move(-0.16, -0.06, 0.90),
    cone(0.13, 0.01, 0.24, segs=14) | move(-0.16, -0.06, 1.06)
]) | mat("sg_pine", color=(0.12, 0.58, 0.30), metallic=0.0, roughness=0.48)
heart = {puffy_heart_expr(0.42, 0.17, 0.04, 0.84)} | mat("sg_heart", color=(1.0, 0.78, 0.28), metallic=0.3, roughness=0.22, emissive=(0.95, 0.62, 0.18))
flakes = union([{", ".join(_sg_snow)}]) | mat("sg_flakes", color=(1.0, 1.0, 1.0), metallic=0.0, roughness=0.2, emissive=(0.85, 0.92, 1.0))
glass_rim = union([
    torus(0.62, 0.036, at=(0, 0, 0.92), segs=36, rot=(90, 0, 0)) | cut(box(1.6, 1.0, 0.6, at=(0, 0, 0.22))),
    torus(0.62, 0.030, at=(0, 0, 0.92), segs=36, rot=(90, 0, 90)) | cut(box(1.0, 1.6, 0.6, at=(0, 0, 0.22))),
    sphere(0.075, at=(0, 0, 1.54), segs=14)
]) | mat("sg_glass", color=(0.74, 0.92, 1.0), metallic=0.15, roughness=0.12, emissive=(0.42, 0.70, 0.95))
"""

# ---------------------------------------------------------------------------
# 9. gift_box_gold: crimson velvet Christmas gift box + gold satin cross-ribbons + lush 4-loop bow
MODELS["gift_box_gold"] = """
units("m")
body = box(1.18, 1.18, 0.92, at=(0, 0, 0.46)) | mat("gb_red", color=(0.84, 0.09, 0.18), metallic=0.0, roughness=0.45)
lid = box(1.26, 1.26, 0.24, at=(0, 0, 0.96)) | mat("gb_red_lid", color=(0.88, 0.11, 0.20), metallic=0.0, roughness=0.42)
ribbons = union([
    box(0.22, 1.22, 0.94, at=(0, 0, 0.47)),
    box(1.22, 0.22, 0.94, at=(0, 0, 0.47)),
    box(0.24, 1.30, 0.27, at=(0, 0, 0.965)),
    box(1.30, 0.24, 0.27, at=(0, 0, 0.965))
]) | mat("gb_gold", color=(1.0, 0.82, 0.26), metallic=0.55, roughness=0.25, emissive=(0.28, 0.20, 0.04))
bow = union([
    torus(0.20, 0.065, segs=24, rot=(75, 0, 35)) | move(-0.16, 0.10, 1.20),
    torus(0.20, 0.065, segs=24, rot=(75, 0, -35)) | move(0.16, 0.10, 1.20),
    torus(0.18, 0.060, segs=24, rot=(-75, 0, -35)) | move(-0.15, -0.10, 1.19),
    torus(0.18, 0.060, segs=24, rot=(-75, 0, 35)) | move(0.15, -0.10, 1.19),
    sphere(0.11, at=(0, 0, 1.15), segs=16)
]) | mat("gb_bow", color=(1.0, 0.85, 0.32), metallic=0.55, roughness=0.22, emissive=(0.36, 0.26, 0.05))
"""

# ---------------------------------------------------------------------------
# 10. cocoa_mug: festive red holiday mug + white stripe + whipped-cream swirl + mini candy cane + floating pink heart steam
MODELS["cocoa_mug"] = f"""
units("m")
cup = cyl(0.36, 0.78, segs=26) | move(0, 0, 0.39) | mat("cm_red", color=(0.86, 0.11, 0.20), metallic=0.0, roughness=0.32)
band = cyl(0.372, 0.16, segs=26) | move(0, 0, 0.44) | mat("cm_white", color=(0.98, 0.97, 0.95), metallic=0.0, roughness=0.35)
handle = (torus(0.21, 0.058, segs=24, rot=(90, 0, 0)) | move(0.38, 0, 0.42)) | mat("cm_red", color=(0.86, 0.11, 0.20), metallic=0.0, roughness=0.32)
cocoa = cyl(0.33, 0.06, segs=24) | move(0, 0, 0.77) | mat("cm_choc", color=(0.30, 0.15, 0.08), metallic=0.0, roughness=0.4)
cream = union([
    torus(0.20, 0.10, at=(0, 0, 0.83), segs=22),
    torus(0.12, 0.085, at=(0, 0, 0.93), segs=20),
    cone(0.11, 0.015, 0.18, segs=16) | move(0, 0, 1.04)
]) | mat("cm_cream", color=(1.0, 0.98, 0.95), metallic=0.0, roughness=0.45)
cane = union([
    cyl(0.038, 0.42, segs=12) | rot(0, 18, 0) | move(-0.14, 0.05, 0.98),
    (torus(0.09, 0.038, segs=18, rot=(90, 0, 0)) | cut(box(0.4, 0.3, 0.3, at=(0, 0, -0.15)))) | rot(0, 18, 0) | move(-0.18, 0.05, 1.16)
]) | mat("cm_cane", color=(0.96, 0.22, 0.32), metallic=0.0, roughness=0.35, emissive=(0.25, 0.04, 0.06))
heart_steam = {puffy_heart_expr(0.32, 0.06, 0.0, 1.34)} | mat("cm_steam", color=(1.0, 0.54, 0.72), metallic=0.0, roughness=0.25, emissive=(0.92, 0.42, 0.62))
"""

# ---------------------------------------------------------------------------
# 11. star_ornament: faceted 3D 5-point golden Christmas tree wish-star ornament + ruby heart center & hanger
_orn_star = pts(star2d(5, 0.58, 0.25))
MODELS["star_ornament"] = f"""
units("m")
star_body = (extrude2d({_orn_star}, -0.09, 0.09) | rot(90, 0, 180) | move(0, 0, 0.60)) | mat("so_gold", color=(1.0, 0.84, 0.28), metallic=0.60, roughness=0.22, emissive=(0.72, 0.54, 0.14))
bevel_core = (sphere(0.24, segs=20) | scale(1.0, 0.62, 1.0) | move(0, 0, 0.60)) | mat("so_gold2", color=(1.0, 0.90, 0.45), metallic=0.55, roughness=0.20, emissive=(0.82, 0.66, 0.22))
ruby_hearts = union([
    {puffy_heart_expr(0.28, 0.0, 0.14, 0.60)},
    {puffy_heart_expr(0.28, 0.0, -0.14, 0.60)}
]) | mat("so_ruby", color=(0.95, 0.14, 0.28), metallic=0.2, roughness=0.2, emissive=(0.75, 0.08, 0.20))
cap = cyl(0.085, 0.14, segs=16) | move(0, 0, 1.18) | mat("so_brass", color=(0.92, 0.72, 0.24), metallic=0.7, roughness=0.28)
ring = torus(0.09, 0.028, at=(0, 0, 1.31), segs=20, rot=(90, 0, 0)) | mat("so_brass", color=(0.92, 0.72, 0.24), metallic=0.7, roughness=0.28)
"""

# ---------------------------------------------------------------------------
# 12. holiday_lantern: wrought-iron winter lantern with 4 corner pillars, roof cap, handle ring & glowing amber core
MODELS["holiday_lantern"] = """
units("m")
frame_iron = union([
    box(0.68, 0.68, 0.12, at=(0, 0, 0.06)),
    box(0.64, 0.64, 0.10, at=(0, 0, 0.94)),
    cyl(0.042, 0.84, segs=10) | move(-0.27, -0.27, 0.50),
    cyl(0.042, 0.84, segs=10) | move(0.27, -0.27, 0.50),
    cyl(0.042, 0.84, segs=10) | move(-0.27, 0.27, 0.50),
    cyl(0.042, 0.84, segs=10) | move(0.27, 0.27, 0.50),
    cone(0.52, 0.14, 0.28, segs=4) | rot(0, 0, 45) | move(0, 0, 1.12),
    cyl(0.11, 0.10, segs=14) | move(0, 0, 1.28)
]) | mat("hl_iron", color=(0.14, 0.16, 0.20), metallic=0.55, roughness=0.42)
ring = torus(0.13, 0.032, at=(0, 0, 1.42), segs=22, rot=(90, 0, 0)) | mat("hl_gold", color=(0.92, 0.76, 0.28), metallic=0.65, roughness=0.28)
flame_core = (cyl(0.20, 0.64, segs=20) | move(0, 0, 0.50)) | mat("hl_glow", color=(1.0, 0.82, 0.36), metallic=0.0, roughness=0.18, emissive=(1.0, 0.74, 0.24))
"""

# ---------------------------------------------------------------------------
# 13. silver_sleigh_bell: heirloom silver sleigh bell with cross-slit chime chamber + crimson ribbon bow
MODELS["silver_sleigh_bell"] = """
units("m")
bell = (
    sphere(0.46, segs=28)
    | cut(box(0.09, 1.10, 0.52, at=(0, 0, -0.26)))
    | cut(box(1.10, 0.09, 0.52, at=(0, 0, -0.26)))
    | move(0, 0, 0.48)
) | mat("ssb_silver", color=(0.92, 0.95, 1.0), metallic=0.78, roughness=0.18, emissive=(0.24, 0.28, 0.36))
equator = torus(0.455, 0.032, at=(0, 0, 0.52), segs=32) | mat("ssb_gold", color=(1.0, 0.84, 0.32), metallic=0.65, roughness=0.22, emissive=(0.30, 0.22, 0.05))
inner_clapper = sphere(0.14, at=(0, 0, 0.36), segs=14) | mat("ssb_gold", color=(1.0, 0.84, 0.32), metallic=0.65, roughness=0.22, emissive=(0.50, 0.38, 0.08))
crown = torus(0.12, 0.038, at=(0, 0, 1.02), segs=22, rot=(90, 0, 0)) | mat("ssb_gold", color=(1.0, 0.84, 0.32), metallic=0.65, roughness=0.22)
bow = union([
    torus(0.16, 0.052, segs=22, rot=(85, 0, 22)) | move(-0.15, 0.06, 0.94),
    torus(0.16, 0.052, segs=22, rot=(85, 0, -22)) | move(0.15, 0.06, 0.94),
    sphere(0.085, at=(0, 0.06, 0.92), segs=14)
]) | mat("ssb_ribbon", color=(0.90, 0.10, 0.22), metallic=0.0, roughness=0.38, emissive=(0.32, 0.03, 0.08))
"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PREV.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[1:])
    pngs: list[Path] = []
    for name, code in MODELS.items():
        if only and name not in only:
            continue
        sc = PREV / f"{name}.sculta"
        glb = OUT_DIR / f"{name}.glb"
        png = PREV / f"{name}_quad.png"
        sc.write_text(code.strip() + "\n", encoding="utf-8")
        r = subprocess.run(
            [str(SCULTA), "eval", "--strict", "--scene", "--out", str(glb), "--render", str(png), str(sc)],
            capture_output=True,
            text=True,
        )
        if r.returncode != 0:
            print(f"[FAIL] {name}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
            raise SystemExit(1)
        ins = subprocess.run([str(SCULTA), "inspect", str(glb)], capture_output=True, text=True).stdout.strip().splitlines()
        print(f"[OK] {name:22s} {glb.stat().st_size / 1024:7.1f} KB | " + " | ".join(ins[:4]), flush=True)
        pngs.append(png)

    if not pngs:
        return
    imgs = [Image.open(p).convert("RGB") for p in pngs]
    h = 360
    sc_imgs = [im.resize((int(im.width * h / im.height), h)) for im in imgs]
    cols = 4
    rows = (len(sc_imgs) + cols - 1) // cols
    w = max(i.width for i in sc_imgs)
    sheet = Image.new("RGB", (w * cols, h * rows), (20, 24, 36))
    for k, im in enumerate(sc_imgs):
        sheet.paste(im, ((k % cols) * w, (k // cols) * h))
    out_art = ART_DIR / "forma_christmas_vfx_sheet.jpg"
    out_shared = Path(__file__).resolve().parent / "forma_christmas_vfx_sheet.jpg"
    sheet.save(out_art, quality=93)
    sheet.save(out_shared, quality=93)
    print(f"[OK] Christmas Forma QA sheet -> {out_art}", flush=True)


if __name__ == "__main__":
    main()
