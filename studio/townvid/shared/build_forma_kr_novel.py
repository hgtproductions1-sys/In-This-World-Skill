#!/usr/bin/env python3
"""Forma (sculta 0.4.6) 14-Piece 3D Korean Light Novel Weapons, 3D System Windows & Sakuga VFX Library (Ep26+ Benchmark).

All 14 models pass `sculta eval --strict`, export to `town-story-engine/assets/forma/*.glb`,
and render a 4-angle quad validation catalog sheet to `<artifact_dir>/forma_kr_novel_sheet.jpg`:
  1. black_iron_greatsword      200kg scarred matte-black iron greatsword with iron ring pommel & cloth wrap
  2. sovereign_hwandudaedo      Awakened Korean Ring-Pommel Sovereign Sword (gold dragon-ring + cyan-gold blade)
  3. sun_apostle_spear          SSS-Rank Sun Apostle twin-winged solar halberd/spear
  4. abyssal_monarch_cleaver    Myth-Rank jagged obsidian & molten-crimson Abyssal Monarch war-cleaver
  5. aegis_crystal_shield       Saintess faceted azure-gold crystal barrier kite shield
  6. fx_kr_system_window_blue   3D Korean Novel Holographic [SYSTEM] Window ( sapphire + cyan brackets & bars )
  7. fx_kr_system_window_gold   3D Korean Novel [HIDDEN PIECE AWAKENED] Gold-Cyan Sovereign System Window
  8. fx_kr_system_window_red    3D Korean Novel [WARNING: SPONSOR SEVERED] Crimson Error System Window
  9. fx_slash_arc_iron          Heavy 210-deg 3D physical air-pressure crescent blade wake + rain-shear shards
 10. fx_slash_arc_sovereign     Blazing 240-deg 3D sakuga gold-core & electric-cyan Sovereign slash wave
 11. fx_cross_slash_x           Intersecting dual 3D X-shaped gold-cyan cross-cleave wave
 12. fx_ground_crater_burst     Radial 3D shattered stone floor crater with 14 erupted rock slabs & glowing cracks
 13. fx_clash_spark_cone        16-needle 3D metal-on-metal blade-lock hitstop spark explosion
 14. fx_sovereign_sword_ring    16-Blade 3D Orbiting Mortal Sword Formation halo (5.6m diameter)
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
PREV = Path(__file__).resolve().parent / "forma_kr_previews"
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


def crescent2d(r_outer: float, r_inner: float, deg_span: float = 210.0, segs: int = 24):
    """Tapered 2D crescent ribbon lying in XY, apex pointing toward +Y."""
    half = math.radians(deg_span * 0.5)
    outer_pts = []
    inner_pts = []
    for i in range(segs + 1):
        u = i / segs
        ang = -half + 2.0 * half * u
        # sin(pi*u) tapers thickness cleanly to sharp tips at both ends
        taper = math.sin(math.pi * u) ** 0.72
        ro = r_outer
        ri = r_outer - (r_outer - r_inner) * max(0.06, taper)
        # angle 0 -> +Y: x = sin(ang), y = cos(ang)
        outer_pts.append((ro * math.sin(ang), ro * math.cos(ang)))
        inner_pts.append((ri * math.sin(ang), ri * math.cos(ang)))
    return outer_pts + list(reversed(inner_pts))


MODELS: dict[str, str] = {}

# ---------------------------------------------------------------------------
# 1. black_iron_greatsword: 200-kg scarred matte-black training iron greatsword (3.28 m)
_iron_blade = pts([(-0.052, -0.24), (0.052, -0.24), (0.024, 0.0), (0.052, 0.24), (-0.052, 0.24), (-0.024, 0.0)])
MODELS["black_iron_greatsword"] = f"""
units("m")
ring_pommel = torus(0.115, 0.032, at=(0, 0, 0.12), segs=22, rot=(0, 90, 0)) | mat("bi_iron", color=(0.18, 0.20, 0.24), metallic=0.68, roughness=0.58)
grip = cyl(0.072, 0.62, segs=16) | move(0, 0, 0.54) | mat("bi_cloth", color=(0.20, 0.19, 0.22), metallic=0.05, roughness=0.85)
wraps = union([
    torus(0.076, 0.017, at=(0, 0, 0.32), segs=18),
    torus(0.076, 0.017, at=(0, 0, 0.46), segs=18),
    torus(0.076, 0.017, at=(0, 0, 0.60), segs=18),
    torus(0.076, 0.017, at=(0, 0, 0.74), segs=18)
]) | mat("bi_bandage", color=(0.68, 0.66, 0.62), metallic=0.0, roughness=0.82)
guard = box(0.22, 0.78, 0.16, at=(0, 0, 0.93)) | mat("bi_dark", color=(0.14, 0.16, 0.20), metallic=0.72, roughness=0.52)
blade = (
    extrude2d({_iron_blade}, 0.0, 1.98)
    | cut(box(0.24, 0.10, 0.08, at=(0, 0.24, 0.65)))
    | cut(box(0.24, 0.09, 0.07, at=(0, -0.24, 1.25)))
    | cut(box(0.24, 0.10, 0.07, at=(0, 0.24, 1.58)))
    | move(0, 0, 1.01)
) | mat("bi_slab", color=(0.16, 0.18, 0.22), metallic=0.74, roughness=0.46)
tip = (cone(0.24, 0.015, 0.30, segs=6) | scale(0.24, 1.0, 1.0) | move(0, 0, 3.14)) | mat("bi_slab", color=(0.20, 0.22, 0.27), metallic=0.76, roughness=0.44)
edge_glint = box(0.065, 0.035, 1.84, at=(0, 0.22, 1.95)) | mat("bi_edge", color=(0.62, 0.70, 0.80), metallic=0.85, roughness=0.25)
"""

# ---------------------------------------------------------------------------
# 2. sovereign_hwandudaedo: Awakened Korean Ring-Pommel Sovereign Greatsword (3.42 m)
_sov_blade = pts([(-0.044, -0.25), (0.044, -0.25), (0.018, 0.0), (0.044, 0.25), (-0.044, 0.25), (-0.018, 0.0)])
MODELS["sovereign_hwandudaedo"] = f"""
units("m")
ring_outer = torus(0.145, 0.034, at=(0, 0, 0.15), segs=26, rot=(0, 90, 0)) | mat("sh_gold", color=(1.0, 0.84, 0.28), metallic=0.86, roughness=0.18, emissive=(0.35, 0.25, 0.05))
ring_dragon = sphere(0.068, at=(0, 0, 0.15), segs=16) | mat("sh_cyan", color=(0.32, 0.94, 1.0), metallic=0.15, roughness=0.12, emissive=(0.45, 0.96, 1.0))
grip = cyl(0.072, 0.62, segs=18) | move(0, 0, 0.60) | mat("sh_obs", color=(0.09, 0.11, 0.18), metallic=0.35, roughness=0.45)
guard = union([
    box(0.20, 0.92, 0.16, at=(0, 0, 0.98)),
    cone(0.12, 0.02, 0.44, segs=10) | rot(-65, 0, 0) | move(0, 0.60, 1.08),
    cone(0.12, 0.02, 0.44, segs=10) | rot(65, 0, 0) | move(0, -0.60, 1.08)
]) | mat("sh_gold", color=(1.0, 0.84, 0.28), metallic=0.86, roughness=0.18, emissive=(0.35, 0.25, 0.05))
guard_core = sphere(0.12, at=(0, 0, 1.00), segs=16) | scale(1.25, 0.85, 1.15) | mat("sh_cyan", color=(0.32, 0.94, 1.0), metallic=0.1, roughness=0.10, emissive=(0.55, 0.98, 1.0))
blade = (extrude2d({_sov_blade}, 0.0, 2.06) | move(0, 0, 1.06)) | mat("sh_darksteel", color=(0.13, 0.16, 0.26), metallic=0.90, roughness=0.16)
tip = (cone(0.25, 0.012, 0.34, segs=6) | scale(0.20, 1.0, 1.0) | move(0, 0, 3.28)) | mat("sh_gold", color=(1.0, 0.88, 0.38), metallic=0.85, roughness=0.16, emissive=(0.45, 0.34, 0.08))
fuller_gold = box(0.10, 0.075, 1.88, at=(0, 0, 2.02)) | mat("sh_gold_em", color=(1.0, 0.88, 0.34), metallic=0.2, roughness=0.12, emissive=(1.0, 0.82, 0.24))
edge_cyan_f = box(0.055, 0.040, 1.94, at=(0, 0.24, 2.04)) | mat("sh_cyan", color=(0.35, 0.95, 1.0), metallic=0.1, roughness=0.10, emissive=(0.55, 0.98, 1.0))
edge_cyan_b = box(0.055, 0.040, 1.94, at=(0, -0.24, 2.04)) | mat("sh_cyan", color=(0.35, 0.95, 1.0), metallic=0.1, roughness=0.10, emissive=(0.55, 0.98, 1.0))
"""

# ---------------------------------------------------------------------------
# 3. sun_apostle_spear: SSS-Rank Sun Apostle twin-winged solar halberd/spear (3.62 m)
_spear_head = pts([(-0.035, -0.16), (0.035, -0.16), (0.015, 0.0), (0.035, 0.16), (-0.035, 0.16), (-0.015, 0.0)])
MODELS["sun_apostle_spear"] = f"""
units("m")
butt = cone(0.08, 0.015, 0.22, segs=12) | rot(180, 0, 0) | move(0, 0, 0.11) | mat("sa_gold", color=(1.0, 0.82, 0.24), metallic=0.85, roughness=0.20)
shaft = cyl(0.054, 2.24, segs=16) | move(0, 0, 1.34) | mat("sa_ivory", color=(0.94, 0.90, 0.82), metallic=0.25, roughness=0.35)
collar = union([
    torus(0.18, 0.035, at=(0, 0, 2.54), segs=24, rot=(0, 90, 0)),
    cone(0.11, 0.02, 0.52, segs=10) | rot(-58, 0, 0) | move(0, 0.34, 2.62),
    cone(0.11, 0.02, 0.52, segs=10) | rot(58, 0, 0) | move(0, -0.34, 2.62)
]) | mat("sa_gold", color=(1.0, 0.82, 0.24), metallic=0.85, roughness=0.18, emissive=(0.45, 0.30, 0.05))
sun_core = sphere(0.12, at=(0, 0, 2.56), segs=16) | mat("sa_sun", color=(1.0, 0.62, 0.14), metallic=0.1, roughness=0.12, emissive=(1.0, 0.58, 0.12))
tip_blade = (extrude2d({_spear_head}, 0.0, 0.72) | move(0, 0, 2.64)) | mat("sa_blade", color=(1.0, 0.93, 0.68), metallic=0.82, roughness=0.16, emissive=(0.45, 0.35, 0.10))
point = (cone(0.16, 0.01, 0.28, segs=6) | scale(0.25, 1.0, 1.0) | move(0, 0, 3.48)) | mat("sa_sun", color=(1.0, 0.86, 0.32), metallic=0.4, roughness=0.14, emissive=(0.95, 0.72, 0.18))
"""

# ---------------------------------------------------------------------------
# 4. abyssal_monarch_cleaver: Myth-Rank jagged obsidian & molten-crimson war-cleaver (3.72 m)
_clv_poly = pts([(-0.055, -0.22), (0.055, -0.22), (0.045, 0.36), (-0.045, 0.36)])
MODELS["abyssal_monarch_cleaver"] = f"""
units("m")
pommel = cone(0.13, 0.02, 0.24, segs=8) | rot(180, 0, 0) | move(0, 0, 0.12) | mat("am_obs", color=(0.08, 0.06, 0.12), metallic=0.78, roughness=0.35)
grip = cyl(0.078, 0.72, segs=14) | move(0, 0, 0.60) | mat("am_grip", color=(0.16, 0.07, 0.10), metallic=0.2, roughness=0.65)
horns = union([
    box(0.24, 0.96, 0.20, at=(0, 0.04, 1.04)),
    cone(0.14, 0.02, 0.55, segs=8) | rot(-55, 0, 0) | move(0, 0.66, 1.18),
    cone(0.14, 0.02, 0.48, segs=8) | rot(62, 0, 0) | move(0, -0.58, 1.15)
]) | mat("am_obs", color=(0.09, 0.07, 0.14), metallic=0.82, roughness=0.28)
eye = sphere(0.14, at=(0, 0.04, 1.06), segs=16) | mat("am_red", color=(1.0, 0.16, 0.18), metallic=0.1, roughness=0.12, emissive=(1.0, 0.14, 0.14))
blade = (
    extrude2d({_clv_poly}, 0.0, 2.25)
    | cut(box(0.28, 0.18, 0.16, at=(0, 0.38, 0.72)))
    | cut(box(0.28, 0.18, 0.16, at=(0, 0.38, 1.48)))
    | move(0, 0.04, 1.14)
) | mat("am_obs", color=(0.07, 0.06, 0.11), metallic=0.86, roughness=0.24)
fang = (cone(0.30, 0.02, 0.38, segs=6) | scale(0.24, 1.0, 1.0) | move(0, 0.12, 3.54)) | mat("am_obs", color=(0.08, 0.06, 0.12), metallic=0.86, roughness=0.24)
vein = box(0.12, 0.09, 2.02, at=(0, 0.16, 2.24)) | mat("am_red", color=(1.0, 0.18, 0.16), metallic=0.1, roughness=0.12, emissive=(1.0, 0.16, 0.12))
"""

# ---------------------------------------------------------------------------
# 5. aegis_crystal_shield: Saintess faceted azure-gold crystal barrier kite shield
_sh_kite = pts([(0.0, -0.92), (0.68, -0.25), (0.74, 0.62), (0.0, 0.90), (-0.74, 0.62), (-0.68, -0.25)])
_sh_inner = pts([(0.0, -0.76), (0.54, -0.20), (0.58, 0.50), (0.0, 0.74), (-0.58, 0.50), (-0.54, -0.20)])
MODELS["aegis_crystal_shield"] = f"""
units("m")
frame = (extrude2d({_sh_kite}, -0.045, 0.045) | rot(90, 0, 0) | move(0, 0, 0.96)) | mat("ac_gold", color=(1.0, 0.86, 0.34), metallic=0.85, roughness=0.20, emissive=(0.25, 0.18, 0.04))
crystal = (extrude2d({_sh_inner}, -0.062, 0.062) | rot(90, 0, 0) | move(0, 0, 0.96)) | mat("ac_azure", color=(0.30, 0.86, 1.0), metallic=0.15, roughness=0.12, emissive=(0.32, 0.84, 1.0))
star = (extrude2d({pts(star2d(4, 0.38, 0.13, 90.0))}, -0.082, 0.082) | rot(90, 0, 0) | move(0, 0, 0.98)) | mat("ac_white", color=(0.95, 0.99, 1.0), metallic=0.2, roughness=0.10, emissive=(0.85, 0.96, 1.0))
"""


# ---------------------------------------------------------------------------
# Helper for 3D Korean Light Novel Holographic System Windows (6, 7, 8)
def _kr_window_sculta(tag: str, pane_rgb: tuple, glow_rgb: tuple, accent_rgb: tuple, mode: str) -> str:
    pr = f"({pane_rgb[0]:.2f}, {pane_rgb[1]:.2f}, {pane_rgb[2]:.2f})"
    gr = f"({glow_rgb[0]:.2f}, {glow_rgb[1]:.2f}, {glow_rgb[2]:.2f})"
    ar = f"({accent_rgb[0]:.2f}, {accent_rgb[1]:.2f}, {accent_rgb[2]:.2f})"
    em_pane = f"({pane_rgb[0]*0.55:.2f}, {pane_rgb[1]*0.55:.2f}, {pane_rgb[2]*0.55:.2f})"
    if mode == "gold":
        emblem = f'(extrude2d({pts(star2d(6, 0.28, 0.12, 90.0))}, -0.075, 0.075) | rot(90, 0, 0) | move(-0.82, 0.0, 0.90)) | mat("{tag}_acc", color={ar}, metallic=0.2, roughness=0.12, emissive={ar})'
    elif mode == "red":
        tri = pts([(0.0, 0.26), (-0.24, -0.18), (0.24, -0.18)])
        emblem = f'(extrude2d({tri}, -0.075, 0.075) | rot(90, 0, 0) | move(-0.82, 0.0, 0.90)) | mat("{tag}_acc", color={ar}, metallic=0.2, roughness=0.12, emissive={ar})'
    else:
        dia = pts([(0.0, 0.25), (0.22, 0.0), (0.0, -0.25), (-0.22, 0.0)])
        emblem = f'(extrude2d({dia}, -0.075, 0.075) | rot(90, 0, 0) | move(-0.82, 0.0, 0.90)) | mat("{tag}_acc", color={ar}, metallic=0.2, roughness=0.12, emissive={ar})'

    return f"""
units("m")
pane = box(2.56, 0.042, 1.56, at=(0, 0, 0.95)) | mat("{tag}_pane", color={pr}, metallic=0.15, roughness=0.18, emissive={em_pane})
header = box(2.38, 0.095, 0.24, at=(0, 0, 1.50)) | mat("{tag}_hdr", color={gr}, metallic=0.2, roughness=0.12, emissive={gr})
brackets = union([
    box(0.56, 0.115, 0.085, at=(-1.04, 0, 1.72)),
    box(0.085, 0.115, 0.48, at=(-1.28, 0, 1.52)),
    box(0.56, 0.115, 0.085, at=(1.04, 0, 1.72)),
    box(0.085, 0.115, 0.48, at=(1.28, 0, 1.52)),
    box(0.56, 0.115, 0.085, at=(-1.04, 0, 0.18)),
    box(0.085, 0.115, 0.48, at=(-1.28, 0, 0.38)),
    box(0.56, 0.115, 0.085, at=(1.04, 0, 0.18)),
    box(0.085, 0.115, 0.48, at=(1.28, 0, 0.38))
]) | mat("{tag}_brk", color={gr}, metallic=0.2, roughness=0.10, emissive={gr})
data_bars = union([
    box(1.40, 0.105, 0.11, at=(0.24, 0, 1.12)),
    box(1.16, 0.105, 0.09, at=(0.12, 0, 0.88)),
    box(1.50, 0.105, 0.09, at=(0.29, 0, 0.64)),
    box(0.88, 0.105, 0.08, at=(-0.03, 0, 0.42))
]) | mat("{tag}_bars", color={ar}, metallic=0.1, roughness=0.10, emissive={ar})
icon = {emblem}
"""


MODELS["fx_kr_system_window_blue"] = _kr_window_sculta(
    "ksw_b", (0.06, 0.18, 0.38), (0.22, 0.86, 1.0), (0.72, 0.96, 1.0), "blue"
)
MODELS["fx_kr_system_window_gold"] = _kr_window_sculta(
    "ksw_g", (0.14, 0.22, 0.34), (1.0, 0.84, 0.24), (0.38, 0.96, 1.0), "gold"
)
MODELS["fx_kr_system_window_red"] = _kr_window_sculta(
    "ksw_r", (0.28, 0.05, 0.08), (1.0, 0.18, 0.20), (1.0, 0.64, 0.22), "red"
)

# ---------------------------------------------------------------------------
# 9. fx_slash_arc_iron: Heavy 210-deg 3D physical air-pressure crescent blade wake + rain-shear droplets
_arc_iron_outer = pts(crescent2d(1.92, 1.24, deg_span=205.0, segs=26))
_arc_iron_core = pts(crescent2d(1.86, 1.54, deg_span=188.0, segs=24))
_iron_drops = [
    f"(cone(0.07, 0.01, 0.42, segs=8) | rot(-90, 0, {a:.1f}) | move({2.18 * math.sin(math.radians(a)):.3f}, {2.18 * math.cos(math.radians(a)):.3f}, {0.35 + 0.08 * (idx % 3):.3f}))"
    for idx, a in enumerate(range(-80, 88, 18))
]
MODELS["fx_slash_arc_iron"] = f"""
units("m")
wake = (extrude2d({_arc_iron_outer}, -0.025, 0.025) | rot(12, 0, 0) | move(0, 0, 0.42)) | mat("sai_wake", color=(0.64, 0.82, 0.96), metallic=0.15, roughness=0.14, emissive=(0.52, 0.76, 0.95))
edge = (extrude2d({_arc_iron_core}, -0.042, 0.042) | rot(12, 0, 0) | move(0, 0.03, 0.44)) | mat("sai_core", color=(0.94, 0.98, 1.0), metallic=0.2, roughness=0.10, emissive=(0.92, 0.98, 1.0))
spray = union([{", ".join(_iron_drops)}]) | mat("sai_drop", color=(0.78, 0.92, 1.0), metallic=0.1, roughness=0.12, emissive=(0.68, 0.88, 1.0))
"""

# ---------------------------------------------------------------------------
# 10. fx_slash_arc_sovereign: Blazing 240-deg 3D sakuga gold-core & electric-cyan Sovereign slash wave
_arc_sov_outer = pts(crescent2d(2.24, 1.32, deg_span=236.0, segs=30))
_arc_sov_gold = pts(crescent2d(2.16, 1.66, deg_span=216.0, segs=28))
_sov_shards = [
    f"(cone(0.11, 0.01, 0.54, segs=6) | rot(-90, 0, {a:.1f}) | move({2.52 * math.sin(math.radians(a)):.3f}, {2.52 * math.cos(math.radians(a)):.3f}, {0.42 + 0.10 * (idx % 3):.3f}))"
    for idx, a in enumerate(range(-96, 104, 18))
]
MODELS["fx_slash_arc_sovereign"] = f"""
units("m")
cyan_wake = (extrude2d({_arc_sov_outer}, -0.030, 0.030) | rot(10, 0, 0) | move(0, 0, 0.45)) | mat("sas_cyan", color=(0.22, 0.92, 1.0), metallic=0.1, roughness=0.10, emissive=(0.30, 0.95, 1.0))
gold_core = (extrude2d({_arc_sov_gold}, -0.052, 0.052) | rot(10, 0, 0) | move(0, 0.03, 0.47)) | mat("sas_gold", color=(1.0, 0.90, 0.36), metallic=0.2, roughness=0.08, emissive=(1.0, 0.86, 0.30))
shards = union([{", ".join(_sov_shards)}]) | mat("sas_gold", color=(1.0, 0.88, 0.34), metallic=0.2, roughness=0.10, emissive=(1.0, 0.82, 0.24))
"""

# ---------------------------------------------------------------------------
# 11. fx_cross_slash_x: Intersecting dual 3D X-shaped gold-cyan cross-cleave wave (faces +y/-y)
_x_blade = pts([(-2.15, -0.04), (-0.42, -0.18), (0.0, -0.22), (0.42, -0.18), (2.15, -0.04), (0.42, 0.18), (0.0, 0.22), (-0.42, 0.18)])
MODELS["fx_cross_slash_x"] = f"""
units("m")
slash_a = (extrude2d({_x_blade}, -0.045, 0.045) | rot(90, 0, 0) | rot(0, 42, 0) | move(0, 0, 1.75)) | mat("csx_gold", color=(1.0, 0.88, 0.32), metallic=0.2, roughness=0.10, emissive=(1.0, 0.84, 0.26))
slash_b = (extrude2d({_x_blade}, -0.045, 0.045) | rot(90, 0, 0) | rot(0, -42, 0) | move(0, 0.04, 1.75)) | mat("csx_cyan", color=(0.28, 0.94, 1.0), metallic=0.1, roughness=0.10, emissive=(0.38, 0.98, 1.0))
nexus = (extrude2d({pts(star2d(4, 0.78, 0.18, 0.0))}, -0.075, 0.075) | rot(90, 0, 0) | move(0, 0.02, 1.75)) | mat("csx_white", color=(1.0, 0.98, 0.92), metallic=0.1, roughness=0.08, emissive=(1.0, 0.96, 0.86))
"""

# ---------------------------------------------------------------------------
# 12. fx_ground_crater_burst: Radial 3D shattered stone crater + 14 erupted rock slabs + glowing fissures
_crater_slabs = []
_crater_spokes = []
for k in range(14):
    ang = k * (360.0 / 14.0)
    rad = 1.65 + (k % 3) * 0.22
    rx = rad * math.cos(math.radians(ang))
    ry = rad * math.sin(math.radians(ang))
    h_sl = 0.42 + (k % 3) * 0.18
    _crater_slabs.append(
        f"(box(0.58, 0.44, {h_sl:.2f}) | rot(26, -14, {ang:.1f}) | move({rx:.3f}, {ry:.3f}, {h_sl * 0.42:.3f}))"
    )
for k in range(8):
    ang = k * 45.0
    _crater_spokes.append(
        f"(box(2.15, 0.09, 0.06) | rot(0, 0, {ang:.1f}) | move({0.95 * math.cos(math.radians(ang)):.3f}, {0.95 * math.sin(math.radians(ang)):.3f}, 0.05))"
    )
MODELS["fx_ground_crater_burst"] = f"""
units("m")
pit = cyl(1.45, 0.06, segs=24) | move(0, 0, 0.03) | mat("gcb_pit", color=(0.08, 0.09, 0.13), metallic=0.1, roughness=0.92)
fissure_ring = torus(1.38, 0.055, at=(0, 0, 0.06), segs=32) | mat("gcb_glow", color=(0.35, 0.94, 1.0), metallic=0.1, roughness=0.12, emissive=(0.45, 0.96, 1.0))
fissure_spokes = union([{", ".join(_crater_spokes)}]) | mat("gcb_gold", color=(1.0, 0.84, 0.28), metallic=0.2, roughness=0.12, emissive=(1.0, 0.78, 0.20))
slabs = union([{", ".join(_crater_slabs)}]) | mat("gcb_stone", color=(0.28, 0.31, 0.38), metallic=0.18, roughness=0.76)
"""

# ---------------------------------------------------------------------------
# 13. fx_clash_spark_cone: 16-needle 3D metal-on-metal blade-lock hitstop spark explosion
_sparks_gold, _sparks_cyan = [], []
for k in range(16):
    az = k * 22.5
    el = 28.0 if k % 2 == 0 else -22.0
    ln = 1.28 if k % 3 == 0 else 0.96
    dx = 0.58 * math.cos(math.radians(az))
    dy = 0.32 * math.sin(math.radians(el))
    dz = 0.58 * math.sin(math.radians(az))
    expr = f"(cone(0.068, 0.008, {ln:.2f}, segs=6) | rot({el:.1f}, {90.0 - az:.1f}, 0) | move({dx:.3f}, {dy:.3f}, {1.25 + dz:.3f}))"
    if k % 3 == 0:
        _sparks_cyan.append(expr)
    else:
        _sparks_gold.append(expr)
MODELS["fx_clash_spark_cone"] = f"""
units("m")
core = sphere(0.24, at=(0, 0, 1.25), segs=16) | mat("csc_white", color=(1.0, 0.98, 0.90), metallic=0.1, roughness=0.08, emissive=(1.0, 0.96, 0.85))
gold_needles = union([{", ".join(_sparks_gold)}]) | mat("csc_gold", color=(1.0, 0.80, 0.24), metallic=0.2, roughness=0.10, emissive=(1.0, 0.76, 0.18))
cyan_needles = union([{", ".join(_sparks_cyan)}]) | mat("csc_cyan", color=(0.35, 0.95, 1.0), metallic=0.1, roughness=0.10, emissive=(0.48, 0.98, 1.0))
ring = torus(0.86, 0.036, at=(0, 0, 1.25), segs=32, rot=(90, 0, 0)) | mat("csc_gold", color=(1.0, 0.88, 0.36), metallic=0.2, roughness=0.10, emissive=(1.0, 0.84, 0.28))
"""

# ---------------------------------------------------------------------------
# 14. fx_sovereign_sword_ring: 16-Blade 3D Orbiting Mortal Sword Formation halo (5.6m diameter)
_ring_blades, _ring_hilts = [], []
for k in range(16):
    ang = k * (360.0 / 16.0)
    rad = 2.45
    bx = rad * math.cos(math.radians(ang))
    by = rad * math.sin(math.radians(ang))
    bz = 1.65 + 0.24 * math.sin(math.radians(ang * 2.0))
    _ring_blades.append(
        f"(cone(0.11, 0.012, 1.48, segs=6) | scale(0.32, 1.0, 1.0) | rot(18, 0, {ang:.1f}) | move({bx:.3f}, {by:.3f}, {bz:.3f}))"
    )
    _ring_hilts.append(
        f"(torus(0.11, 0.025, at=({bx:.3f}, {by:.3f}, {bz - 0.72:.3f}), segs=16, rot=(90, 0, {ang:.1f})))"
    )
MODELS["fx_sovereign_sword_ring"] = f"""
units("m")
orbit_outer = torus(2.45, 0.042, at=(0, 0, 1.35), segs=56) | mat("ssr_gold", color=(1.0, 0.86, 0.30), metallic=0.2, roughness=0.12, emissive=(1.0, 0.82, 0.22))
orbit_inner = torus(1.82, 0.032, at=(0, 0, 0.95), segs=48) | mat("ssr_cyan", color=(0.28, 0.94, 1.0), metallic=0.1, roughness=0.10, emissive=(0.38, 0.96, 1.0))
blades = union([{", ".join(_ring_blades)}]) | mat("ssr_cyan", color=(0.40, 0.96, 1.0), metallic=0.2, roughness=0.10, emissive=(0.52, 0.98, 1.0))
hilts = union([{", ".join(_ring_hilts)}]) | mat("ssr_gold", color=(1.0, 0.86, 0.30), metallic=0.3, roughness=0.12, emissive=(1.0, 0.82, 0.24))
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
        ins_txt = subprocess.run([str(SCULTA), "inspect", str(glb)], capture_output=True, text=True).stdout.strip()
        ins = ins_txt.splitlines()
        print(f"[OK] {name:28s} {glb.stat().st_size / 1024:7.1f} KB | " + " | ".join(ins[:4]), flush=True)
        pngs.append(png)

    if not pngs:
        return
    imgs = [Image.open(p).convert("RGB") for p in pngs]
    h = 320
    sc_imgs = [im.resize((int(im.width * h / im.height), h)) for im in imgs]
    cols = 4
    rows = (len(sc_imgs) + cols - 1) // cols
    w = max(i.width for i in sc_imgs)
    sheet = Image.new("RGB", (w * cols, h * rows), (14, 17, 28))
    for k, im in enumerate(sc_imgs):
        sheet.paste(im, ((k % cols) * w, (k // cols) * h))
    out_art = ART_DIR / "forma_kr_novel_sheet.jpg"
    out_shared = Path(__file__).resolve().parent / "forma_kr_novel_sheet.jpg"
    sheet.save(out_art, quality=93)
    sheet.save(out_shared, quality=93)
    print(f"[OK] Korean Light Novel Arsenal & VFX QA sheet -> {out_art}", flush=True)


if __name__ == "__main__":
    main()
