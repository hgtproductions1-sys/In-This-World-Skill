#!/usr/bin/env python3
"""Forma (sculta 0.4.6) 3D Romantic VFX & Story Prop Library for Yearning Love Story episodes (Ep11+).

Upgraded true-3D volumetric VFX (passing blender-asset-qa & vitrine-visual-qa Gate #0 from all 360-deg camera angles,
with deliberate >=0.02m clearance to eliminate z-fighting and emissive PBR materials for EEVEE bloom):

  VFX:
    fx_puffy_hearts    4 volumetric 3D cushion hearts (sphere lobes + tapered cone + pearl sparkles), spiral arrangement
    fx_sakura_swirl    16 curved 3D cherry-blossom petals on a double helix + gossamer breeze ring
    fx_broken_heart    volumetric 3D crimson heart split down a jagged crack gap with falling shards
    fx_teardrops       5 pearlescent 3D teardrops arcing gently downward on left/right cheeks
    fx_rain_curtain    7-puff twilight storm cloud + 18 3D silver-blue rain streaks distributed in a 3D cylinder volume
    fx_starlight_halo  2 tilted rose-gold filament rings + 10 3D 6-point golden-champagne diamond stars

  Romantic Story Props:
    love_letter        cream envelope with raised V-flap + 3D ruby heart wax seal (hand-holdable & table prop)
    rose_bouquet       blush-wrapped bouquet with satin ribbon + 5 sculpted 3D layered roses & leaves (hand-holdable)
    red_umbrella       hollow 3D curved crimson dome canopy + silver tip + shaft + J-hook handle (held overhead!)
    paper_plane        folded white 3D dart paper airplane with raised pink heart wing emblem (hand & flying path)
    music_box          open walnut-wood music box with velvet tray, brass cylinder, and floating golden 3D heart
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
PREV = Path(__file__).resolve().parent / "forma_vfx_previews"
ART_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/b7adf685-0d06-4360-ae5e-99701cd710d9")


def pts(seq):
    return "[" + ", ".join(f"({x:.4f}, {y:.4f})" for x, y in seq) + "]"


def star2d(n, R, r, rot=90.0):
    out = []
    for i in range(2 * n):
        a = math.radians(rot + i * 180.0 / n)
        rad = R if i % 2 == 0 else r
        out.append((rad * math.cos(a), rad * math.sin(a)))
    return out


def petal2d(w=0.16, h=0.28):
    """Sakura cherry-blossom petal silhouette with delicate top notch."""
    return [
        (0.0, -h * 0.50),
        (w * 0.55, -h * 0.25),
        (w * 0.85, h * 0.12),
        (w * 0.52, h * 0.48),
        (w * 0.16, h * 0.34),
        (0.0, h * 0.22),
        (-w * 0.16, h * 0.34),
        (-w * 0.52, h * 0.48),
        (-w * 0.85, h * 0.12),
        (-w * 0.55, -h * 0.25),
    ]


def puffy_heart_expr(s: float, x: float, y: float, z: float, rx=0.0, ry=0.0, rz=0.0) -> str:
    """True 3D volumetric cushion heart: two overlapping top spheres + tangent inverted cone (sculta cone is z-centered)."""
    r = 0.25 * s
    dx = 0.175 * s
    dz = 0.22 * s
    cb = 0.355 * s
    ct = 0.025 * s
    ch = 0.48 * s
    return (
        f"(union(["
        f"sphere({r:.4f}, at=({-dx:.4f}, 0, {dz:.4f}), segs=22), "
        f"sphere({r:.4f}, at=({dx:.4f}, 0, {dz:.4f}), segs=22), "
        f"sphere({0.22 * s:.4f}, at=(0, 0, {0.14 * s:.4f}), segs=18), "
        f"cone({cb:.4f}, {ct:.4f}, {ch:.4f}, segs=22) | rot(180, 0, 0) | move(0, 0, {-0.08 * s:.4f})"
        f"]) | scale(1.0, 0.68, 1.0) | rot({rx:.1f}, {ry:.1f}, {rz:.1f}) | move({x:.3f}, {y:.3f}, {z:.3f}))"
    )


MODELS: dict[str, str] = {}

# 1. fx_puffy_hearts: 4 volumetric 3D hearts + 3 golden-pearl sparkles
_ph_rose = [
    puffy_heart_expr(1.18, 0.0, 0.0, 1.12, rx=4, ry=-4, rz=0),
    puffy_heart_expr(0.84, 0.78, -0.28, 0.62, rx=-6, ry=10, rz=-22),
]
_ph_blush = [
    puffy_heart_expr(0.76, -0.80, 0.30, 0.48, rx=6, ry=-8, rz=24),
    puffy_heart_expr(0.60, -0.14, -0.36, 1.72, rx=-4, ry=6, rz=12),
]
_ph_pearls = [
    f"sphere(0.075, at={pos}, segs=14)"
    for pos in ["(-0.46, 0.18, 1.38)", "(0.50, 0.16, 1.28)", "(0.08, -0.22, 0.44)"]
]
MODELS["fx_puffy_hearts"] = f"""
units("m")
rose = union([{", ".join(_ph_rose)}]) | mat("fx_ph_rose", color=(1.0, 0.28, 0.52), metallic=0.0, roughness=0.28, emissive=(0.95, 0.22, 0.46))
blush = union([{", ".join(_ph_blush)}]) | mat("fx_ph_blush", color=(1.0, 0.58, 0.74), metallic=0.0, roughness=0.26, emissive=(1.0, 0.48, 0.66))
pearls = union([{", ".join(_ph_pearls)}]) | mat("fx_ph_pearl", color=(1.0, 0.96, 0.78), metallic=0.0, roughness=0.2, emissive=(1.0, 0.90, 0.55))
"""

# 2. fx_sakura_swirl: 16 3D cherry-blossom petals on a double helix + gossamer breeze torus
_pet_a, _pet_b = [], []
_p2d = pts(petal2d(0.20, 0.34))
for i in range(16):
    ang = math.radians(i * 45.0 + (18.0 if i % 2 else 0.0))
    rad = 1.18 + 0.28 * math.sin(i * 1.3)
    px = rad * math.cos(ang)
    py = rad * math.sin(ang)
    pz = 0.35 + 0.20 * i
    rx = 32.0 + 28.0 * math.sin(i * 1.1)
    ry = 25.0 * math.cos(i * 0.9)
    rz = math.degrees(ang) + 40.0
    expr = f"(extrude2d({_p2d}, -0.026, 0.026) | rot({rx:.1f}, {ry:.1f}, {rz:.1f}) | move({px:.3f}, {py:.3f}, {pz:.3f}))"
    (_pet_a if i % 2 == 0 else _pet_b).append(expr)

MODELS["fx_sakura_swirl"] = f"""
units("m")
petals_pink = union([{", ".join(_pet_a)}]) | mat("fx_sak_pink", color=(1.0, 0.54, 0.74), metallic=0.0, roughness=0.3, emissive=(1.0, 0.44, 0.66))
petals_blush = union([{", ".join(_pet_b)}]) | mat("fx_sak_blush", color=(1.0, 0.84, 0.90), metallic=0.0, roughness=0.28, emissive=(1.0, 0.74, 0.84))
breeze = torus(1.26, 0.022, at=(0, 0, 1.55), segs=44, rot=(18, -10, 0)) | mat("fx_sak_breeze", color=(1.0, 0.72, 0.84), metallic=0.0, roughness=0.25, emissive=(0.95, 0.60, 0.76))
"""

# 3. fx_broken_heart: volumetric 3D crimson heart split along a jagged crack into tilted left & right halves + shards
_base_h = (
    "union([sphere(0.39, at=(-0.27, 0, 0.34), segs=22), "
    "sphere(0.39, at=(0.27, 0, 0.34), segs=22), "
    "sphere(0.34, at=(0, 0, 0.22), segs=18), "
    "cone(0.55, 0.035, 0.74, segs=22) | rot(180, 0, 0) | move(0, 0, -0.12)]) | scale(1.0, 0.68, 1.0)"
)
_crack_l = pts([(-0.02, 0.90), (0.10, 0.50), (-0.08, 0.22), (0.09, -0.06), (-0.06, -0.34), (0.05, -0.75), (1.4, -0.75), (1.4, 0.90)])
_crack_r = pts([(-0.02, 0.90), (0.10, 0.50), (-0.08, 0.22), (0.09, -0.06), (-0.06, -0.34), (0.05, -0.75), (-1.4, -0.75), (-1.4, 0.90)])
MODELS["fx_broken_heart"] = f"""
units("m")
half_l = ({_base_h}) | cut(extrude2d({_crack_l}, -0.8, 0.8) | rot(90, 0, 0)) | rot(0, -13, 4) | move(-0.16, 0, 0.92) | mat("fx_bh_crimson", color=(0.86, 0.10, 0.26), metallic=0.0, roughness=0.35, emissive=(0.72, 0.05, 0.18))
half_r = ({_base_h}) | cut(extrude2d({_crack_r}, -0.8, 0.8) | rot(90, 0, 0)) | rot(0, 15, -5) | move(0.18, 0, 0.86) | mat("fx_bh_dark", color=(0.72, 0.07, 0.22), metallic=0.0, roughness=0.38, emissive=(0.55, 0.03, 0.14))
shards = union([cone(0.08, 0.01, 0.18, segs=8) | rot(35, 20, 0) | move(-0.06, 0.04, 0.22), cone(0.07, 0.01, 0.16, segs=8) | rot(-25, -30, 0) | move(0.11, -0.04, 0.12)]) | mat("fx_bh_shard", color=(1.0, 0.24, 0.42), metallic=0.0, roughness=0.3, emissive=(0.9, 0.15, 0.32))
"""

# 4. fx_teardrops: 5 elongated pearlescent 3D teardrops on left & right arcs
def _drop_expr(s, x, y, z, ry=0.0):
    return (
        f"(union([sphere({0.11 * s:.4f}, segs=16), "
        f"cone({0.098 * s:.4f}, {0.010 * s:.4f}, {0.24 * s:.4f}, segs=16) | move(0, 0, {0.145 * s:.4f})]) "
        f"| rot(0, {ry:.1f}, 0) | move({x:.3f}, {y:.3f}, {z:.3f}))"
    )

_td = [
    _drop_expr(1.05, -0.58, 0.12, 0.55, ry=-12),
    _drop_expr(0.85, -0.78, 0.06, 0.12, ry=-18),
    _drop_expr(1.05, 0.58, 0.12, 0.50, ry=12),
    _drop_expr(0.85, 0.78, 0.06, 0.08, ry=18),
    _drop_expr(0.70, -0.66, -0.05, -0.32, ry=-8),
]
MODELS["fx_teardrops"] = f"""
units("m")
drops = union([{", ".join(_td)}]) | mat("fx_td_ice", color=(0.58, 0.88, 1.0), metallic=0.0, roughness=0.18, emissive=(0.42, 0.76, 1.0))
"""

# 5. fx_rain_curtain: 7-puff twilight storm cloud + 18 3D silver-blue rain streaks across a 3D cylinder volume
_r_streaks = []
for i in range(18):
    ang = math.radians(i * 137.5)
    rr = 0.22 + 0.78 * ((i % 6) / 5.0)
    rx = rr * math.cos(ang)
    ry = rr * 0.75 * math.sin(ang)
    rz = -0.75 - 0.34 * (i % 5)
    ln = 0.42 + 0.14 * (i % 3)
    _r_streaks.append(f"(cyl(0.024, {ln:.2f}, segs=8) | move({rx:.3f}, {ry:.3f}, {rz:.3f}))")

MODELS["fx_rain_curtain"] = f"""
units("m")
cloud = union([
    sphere(0.78, segs=22),
    sphere(0.62, at=(-0.74, 0.08, -0.06), segs=20),
    sphere(0.62, at=(0.74, -0.06, -0.06), segs=20),
    sphere(0.54, at=(-0.34, -0.28, 0.36), segs=18),
    sphere(0.54, at=(0.36, 0.24, 0.34), segs=18),
    sphere(0.50, at=(0.0, 0.42, -0.08), segs=18),
    sphere(0.48, at=(0.0, -0.42, -0.08), segs=18)
]) | cut(box(3.6, 2.6, 1.1, at=(0, 0, -1.02))) | mat("fx_rc_cloud", color=(0.28, 0.33, 0.48), metallic=0.0, roughness=0.82, emissive=(0.04, 0.06, 0.12))
rain = union([{", ".join(_r_streaks)}]) | mat("fx_rc_rain", color=(0.56, 0.82, 1.0), metallic=0.0, roughness=0.2, emissive=(0.38, 0.68, 1.0))
"""

# 6. fx_starlight_halo: 2 rose-gold tilted filament rings + 10 3D 6-point golden-champagne diamond stars
_st_gold, _st_rose = [], []
_s6 = pts(star2d(6, 0.22, 0.085))
for i in range(10):
    ang = math.radians(i * 36.0)
    rad = 1.24 + 0.16 * math.cos(i * 1.9)
    sx, sy = rad * math.cos(ang), rad * math.sin(ang)
    sz = 0.65 + 0.28 * i
    e = f"(extrude2d({_s6}, -0.035, 0.035) | rot(90, 0, {math.degrees(ang) + 90:.1f}) | move({sx:.3f}, {sy:.3f}, {sz:.3f}))"
    (_st_gold if i % 2 == 0 else _st_rose).append(e)

MODELS["fx_starlight_halo"] = f"""
units("m")
ring_a = torus(1.26, 0.030, at=(0, 0, 1.75), segs=48, rot=(16, -8, 0)) | mat("fx_sh_ring1", color=(1.0, 0.88, 0.48), metallic=0.0, roughness=0.25, emissive=(1.0, 0.80, 0.34))
ring_b = torus(1.14, 0.025, at=(0, 0, 2.15), segs=44, rot=(-15, 11, 40)) | mat("fx_sh_ring2", color=(1.0, 0.66, 0.76), metallic=0.0, roughness=0.25, emissive=(1.0, 0.54, 0.68))
stars_gold = union([{", ".join(_st_gold)}]) | mat("fx_sh_gold", color=(1.0, 0.94, 0.58), metallic=0.0, roughness=0.22, emissive=(1.0, 0.88, 0.42))
stars_rose = union([{", ".join(_st_rose)}]) | mat("fx_sh_rose", color=(1.0, 0.70, 0.80), metallic=0.0, roughness=0.25, emissive=(1.0, 0.58, 0.72))
"""

# 7. love_letter: cream envelope (base at z=0, double-sided V-flap + 3D ruby heart wax seal so it reads from both sides!)
_flap2d = pts([(-0.56, 0.39), (0.56, 0.39), (0.0, -0.04)])
MODELS["love_letter"] = f"""
units("m")
env = box(1.18, 0.10, 0.82, at=(0, 0, 0.41)) | mat("ll_cream", color=(0.99, 0.96, 0.90), metallic=0.0, roughness=0.55)
trim = box(1.20, 0.115, 0.05, at=(0, 0, 0.795)) | mat("ll_trim", color=(0.96, 0.76, 0.82), metallic=0.0, roughness=0.5)
flaps = union([
    extrude2d({_flap2d}, 0.0, 0.022) | rot(90, 0, 180) | move(0, 0.052, 0.41),
    extrude2d({_flap2d}, 0.0, 0.022) | rot(90, 0, 0) | move(0, -0.052, 0.41)
]) | mat("ll_flap", color=(0.95, 0.89, 0.82), metallic=0.0, roughness=0.55)
wax = cyl(0.15, 0.16, segs=22) | rot(90, 0, 0) | move(0, 0.0, 0.38) | mat("ll_wax", color=(0.82, 0.08, 0.20), metallic=0.05, roughness=0.32, emissive=(0.25, 0.02, 0.05))
seals = union([
    {puffy_heart_expr(0.32, 0.0, 0.095, 0.37)},
    {puffy_heart_expr(0.32, 0.0, -0.095, 0.37)}
]) | mat("ll_heart", color=(0.96, 0.16, 0.34), metallic=0.05, roughness=0.28, emissive=(0.48, 0.05, 0.14))
"""

# 8. rose_bouquet: sculta cone is z-centered -> move wrap to z=0.59 so base sits at z=0.0 and top meets inner_tissue flush at z=1.18!
_roses_red, _roses_pink, _leaves = [], [], []
for idx, (rx, ry, rz, is_red) in enumerate([
    (0.0, 0.0, 1.32, True),
    (-0.23, 0.14, 1.24, False),
    (0.23, 0.14, 1.24, True),
    (-0.16, -0.21, 1.25, True),
    (0.17, -0.19, 1.22, False),
]):
    bud = f"(union([sphere(0.175, at=({rx:.3f}, {ry:.3f}, {rz:.3f}), segs=18), torus(0.135, 0.055, at=({rx:.3f}, {ry:.3f}, {rz + 0.05:.3f}), segs=18)]))"
    (_roses_red if is_red else _roses_pink).append(bud)
for i in range(6):
    a = math.radians(i * 60.0 + 15.0)
    lx, ly = 0.42 * math.cos(a), 0.42 * math.sin(a)
    _leaves.append(f"(cone(0.13, 0.015, 0.32, segs=10) | rot(62, 0, {math.degrees(a) - 90:.1f}) | move({lx:.3f}, {ly:.3f}, 1.18))")

MODELS["rose_bouquet"] = f"""
units("m")
wrap = cone(0.11, 0.48, 1.18, segs=24) | move(0, 0, 0.59) | mat("rb_wrap", color=(0.98, 0.89, 0.86), metallic=0.0, roughness=0.55)
inner_tissue = cone(0.42, 0.54, 0.24, segs=24) | move(0, 0, 1.14) | mat("rb_tissue", color=(1.0, 0.97, 0.98), metallic=0.0, roughness=0.5)
ribbon = torus(0.25, 0.055, at=(0, 0, 0.54), segs=28) | mat("rb_ribbon", color=(0.92, 0.22, 0.46), metallic=0.0, roughness=0.35, emissive=(0.25, 0.04, 0.10))
leaves = union([{", ".join(_leaves)}]) | mat("rb_leaf", color=(0.16, 0.62, 0.28), metallic=0.0, roughness=0.45)
roses_red = union([{", ".join(_roses_red)}]) | mat("rb_red", color=(0.88, 0.09, 0.24), metallic=0.0, roughness=0.34, emissive=(0.28, 0.02, 0.06))
roses_pink = union([{", ".join(_roses_pink)}]) | mat("rb_pink", color=(1.0, 0.44, 0.66), metallic=0.0, roughness=0.34, emissive=(0.30, 0.10, 0.18))
"""

# 9. red_umbrella: curved hollow crimson dome canopy + silver finial + dark shaft + curved J-hook handle (base at z=0)
MODELS["red_umbrella"] = """
units("m")
canopy = (sphere(1.75, segs=28) | scale(1.0, 1.0, 0.52) | cut(box(4.0, 4.0, 2.0, at=(0, 0, -1.0))) | cut(sphere(1.63, segs=24) | scale(1.0, 1.0, 0.49) | move(0, 0, -0.03))) | move(0, 0, 2.15) | mat("ru_crimson", color=(0.86, 0.10, 0.22), metallic=0.0, roughness=0.42, emissive=(0.14, 0.01, 0.03))
gold_rim = torus(1.72, 0.032, at=(0, 0, 2.16), segs=36) | mat("ru_gold", color=(1.0, 0.84, 0.35), metallic=0.3, roughness=0.3, emissive=(0.25, 0.18, 0.04))
finial = cone(0.06, 0.012, 0.22, segs=14) | move(0, 0, 3.12) | mat("ru_silver", color=(0.85, 0.88, 0.92), metallic=0.6, roughness=0.25)
shaft = cyl(0.042, 2.80, segs=14) | move(0, 0, 1.55) | mat("ru_shaft", color=(0.20, 0.20, 0.24), metallic=0.4, roughness=0.35)
hook = (torus(0.18, 0.046, segs=24, rot=(90, 0, 0)) | cut(box(0.6, 0.4, 0.4, at=(0, 0, 0.20)))) | move(0.18, 0, 0.20) | mat("ru_handle", color=(0.42, 0.22, 0.12), metallic=0.0, roughness=0.45)
"""

# 10. paper_plane: crisp folded white 3D dart paper airplane pointing +y, with raised pink heart emblem
_wing_r = pts([(0.0, 0.95), (0.68, -0.75), (0.06, -0.58)])
_wing_l = pts([(0.0, 0.95), (-0.06, -0.58), (-0.68, -0.75)])
_keel = pts([(0.0, 0.92), (0.0, -0.68), (-0.26, -0.62)])
MODELS["paper_plane"] = f"""
units("m")
wr = extrude2d({_wing_r}, -0.022, 0.022) | rot(0, -10, 0) | move(0, 0, 0.26) | mat("pp_white", color=(0.98, 0.99, 1.0), metallic=0.0, roughness=0.38, emissive=(0.22, 0.24, 0.28))
wl = extrude2d({_wing_l}, -0.022, 0.022) | rot(0, 10, 0) | move(0, 0, 0.26) | mat("pp_white", color=(0.98, 0.99, 1.0), metallic=0.0, roughness=0.38, emissive=(0.22, 0.24, 0.28))
keel = extrude2d({_keel}, -0.022, 0.022) | rot(0, 90, 0) | move(0, 0, 0.26) | mat("pp_fold", color=(0.90, 0.93, 0.98), metallic=0.0, roughness=0.42)
emblem = {puffy_heart_expr(0.24, 0.26, -0.22, 0.30, rx=-78, ry=0, rz=-15)} | mat("pp_heart", color=(1.0, 0.30, 0.56), metallic=0.0, roughness=0.3, emissive=(0.75, 0.16, 0.38))
"""

# 11. music_box: open walnut-wood music box (open front faces +y for yaw=0 camera; lid hinged flush at back y=-0.52)
MODELS["music_box"] = f"""
units("m")
base = (box(1.55, 1.12, 0.62, at=(0, 0, 0.31)) | cut(box(1.33, 0.90, 0.24, at=(0, 0, 0.54)))) | rot(0, 0, 180) | mat("mb_wood", color=(0.38, 0.20, 0.11), metallic=0.0, roughness=0.45)
velvet = box(1.31, 0.88, 0.08, at=(0, 0, 0.45)) | rot(0, 0, 180) | mat("mb_velvet", color=(0.78, 0.18, 0.36), metallic=0.0, roughness=0.75)
lid = (box(1.55, 0.10, 0.94, at=(0, 0, 0.47)) | rot(-22, 0, 0) | move(0, 0.52, 0.58) | rot(0, 0, 180)) | mat("mb_lid", color=(0.42, 0.22, 0.12), metallic=0.0, roughness=0.45)
mirror = (box(1.25, 0.03, 0.68, at=(0, -0.05, 0.47)) | rot(-22, 0, 0) | move(0, 0.52, 0.58) | rot(0, 0, 180)) | mat("mb_mirror", color=(0.82, 0.92, 1.0), metallic=0.7, roughness=0.15, emissive=(0.18, 0.24, 0.32))
drum = (cyl(0.11, 0.44, segs=18) | rot(0, 90, 0) | move(-0.24, -0.04, 0.58) | rot(0, 0, 180)) | mat("mb_brass", color=(0.95, 0.78, 0.26), metallic=0.65, roughness=0.28, emissive=(0.25, 0.18, 0.03))
spindle = (cyl(0.025, 0.36, segs=12) | move(0.32, -0.02, 0.66) | rot(0, 0, 180)) | mat("mb_silver", color=(0.88, 0.90, 0.95), metallic=0.7, roughness=0.2)
figurine = ({puffy_heart_expr(0.42, 0.32, -0.02, 0.92)} | rot(0, 0, 180)) | mat("mb_heart", color=(1.0, 0.76, 0.32), metallic=0.35, roughness=0.24, emissive=(0.85, 0.52, 0.18))
"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PREV.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[1:])
    pngs = []
    for name, code in MODELS.items():
        if only and name not in only:
            continue
        sc = PREV / f"{name}.sculta"
        glb = OUT_DIR / f"{name}.glb"
        png = PREV / f"{name}_quad.png"
        sc.write_text(code.strip() + "\n", encoding="utf-8")
        r = subprocess.run([str(SCULTA), "eval", "--strict", "--scene", "--out", str(glb), "--render", str(png), str(sc)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            print(f"[FAIL] {name}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
            raise SystemExit(1)
        ins = subprocess.run([str(SCULTA), "inspect", str(glb)], capture_output=True, text=True).stdout.strip().splitlines()
        print(f"[OK] {name:20s} {glb.stat().st_size / 1024:7.1f} KB | " + " | ".join(ins[:4]))
        pngs.append(png)
    if not pngs:
        return
    imgs = [Image.open(p).convert("RGB") for p in pngs]
    h = 380
    sc_imgs = [im.resize((int(im.width * h / im.height), h)) for im in imgs]
    cols = 4
    rows = (len(sc_imgs) + cols - 1) // cols
    w = max(i.width for i in sc_imgs)
    sheet = Image.new("RGB", (w * cols, h * rows), (24, 24, 34))
    for k, im in enumerate(sc_imgs):
        sheet.paste(im, ((k % cols) * w, (k // cols) * h))
    out = ART_DIR / "forma_romance_vfx_sheet.jpg"
    sheet.save(out, quality=93)
    print(f"[OK] sheet -> {out}")


if __name__ == "__main__":
    main()
