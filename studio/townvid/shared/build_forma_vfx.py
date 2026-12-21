#!/usr/bin/env python3
"""Shared FORMA VFX library for the action-anime "In This World" episodes (Ep06+).

Every visual effect is a real 3D Forma (sculta 0.4.6) model with bright emissive PBR materials, exported as
.glb into town-story-engine/assets/forma/ and placed INSIDE the Blender scene as an animated prop
(position / spin / scale keys + show/hide), so it is lit, occluded and framed like everything else.

  fx_impact_star   12-point anime hit star (orange rim + hot-yellow core), vertical, origin = centre
  fx_shockwave     double ground ring (cyan + white), flat on the floor, origin = floor
  fx_aura          crown of flame spikes around a character (gold + orange), origin = floor
  fx_speed_lines   fan of white streaks behind a dasher, origin = floor
  fx_lightning     zig-zag power bolt (electric yellow + blue glow layer), origin = bottom tip
  fx_energy_orb    charged ki-orb with two orbit rings, origin = centre
  fx_rain_cloud    sad little storm cloud with falling drops, origin = cloud centre
  fx_hearts        three floating pink hearts, origin = floor of the group
  fx_dizzy_stars   halo ring of five gold stars for knocked-out rivals, origin = centre
  fx_sound_wave    three expanding sonic rings (shout attack), axis along +y, origin = first ring
  fx_cape          red blanket cape with a gold star + gold collar (flat in xz, hangs down), origin = collar centre
  fx_wings         pair of glowing white feather wings with a gold rim (spans x, flat in xz), origin = between the shoulders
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


def star(n, R, r, rot=90.0):
    out = []
    for i in range(2 * n):
        a = math.radians(rot + i * 180.0 / n)
        rad = R if i % 2 == 0 else r
        out.append((rad * math.cos(a), rad * math.sin(a)))
    return out


def heart(s):
    out = []
    for i in range(40):
        t = 2 * math.pi * i / 40
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        out.append((x * s, y * s))
    return out


BOLT = [(-0.20, 4.0), (-0.55, 1.9), (-0.05, 1.9), (-0.55, 0.0), (0.65, 2.5), (0.15, 2.5), (0.70, 4.0)]

MODELS: dict[str, str] = {}

MODELS["fx_impact_star"] = f"""
units("m")
rim = extrude2d({pts(star(12, 1.55, 0.78))}, -0.07, 0.07) | rot(90, 0, 0) | mat("fx_star_orange", color=(1.0, 0.42, 0.05), metallic=0.0, roughness=0.4, emissive=(1.0, 0.36, 0.02))
core = extrude2d({pts(star(12, 1.02, 0.52, rot=105))}, -0.06, 0.06) | rot(90, 0, 0) | move(0, -0.12, 0) | mat("fx_star_core", color=(1.0, 0.96, 0.55), metallic=0.0, roughness=0.3, emissive=(1.0, 0.92, 0.45))
"""

MODELS["fx_shockwave"] = """
units("m")
outer = torus(1.55, 0.14, at=(0, 0, 0.16), segs=48) | mat("fx_wave_cyan", color=(0.25, 0.92, 1.0), metallic=0.0, roughness=0.3, emissive=(0.15, 0.85, 1.0))
inner = torus(1.05, 0.08, at=(0, 0, 0.10), segs=40) | mat("fx_wave_white", color=(0.95, 1.0, 1.0), metallic=0.0, roughness=0.3, emissive=(0.9, 0.98, 1.0))
"""

_aura_gold = []
_aura_orange = []
for i in range(12):
    a = math.radians(i * 30.0)
    x, y = 1.25 * math.cos(a), 1.25 * math.sin(a)
    h = 2.1 + 0.7 * math.sin(i * 1.7)
    c = f"cone(0.30, 0.03, {h:.2f}, segs=12) | move({x:.3f}, {y:.3f}, 0.0)"
    (_aura_gold if i % 2 == 0 else _aura_orange).append(c)
MODELS["fx_aura"] = f"""
units("m")
spikes_gold = union([{", ".join(_aura_gold)}]) | mat("fx_aura_gold", color=(1.0, 0.85, 0.15), metallic=0.0, roughness=0.35, emissive=(1.0, 0.78, 0.1))
spikes_orange = union([{", ".join(_aura_orange)}]) | mat("fx_aura_orange", color=(1.0, 0.45, 0.08), metallic=0.0, roughness=0.35, emissive=(1.0, 0.38, 0.04))
base = torus(1.25, 0.10, at=(0, 0, 0.10), segs=40) | mat("fx_aura_ring", color=(1.0, 0.97, 0.7), metallic=0.0, roughness=0.3, emissive=(1.0, 0.95, 0.6))
"""

_lines = []
for i, (zz, yy, ln, rr) in enumerate([(0.7, 0.0, 3.6, 0.06), (1.2, 0.5, 2.6, 0.05), (1.7, -0.4, 4.2, 0.07),
                                      (2.2, 0.3, 3.0, 0.05), (2.7, -0.2, 3.8, 0.06), (3.2, 0.45, 2.4, 0.045),
                                      (3.7, -0.35, 3.3, 0.05), (4.2, 0.1, 2.8, 0.045), (0.95, -0.6, 2.2, 0.04)]):
    _lines.append(f"cyl({rr}, {ln}, segs=10) | rot(0, 90, 0) | move({-ln / 2 - 0.4 - 0.25 * (i % 3):.3f}, {yy}, {zz})")
MODELS["fx_speed_lines"] = f"""
units("m")
streaks = union([{", ".join(_lines)}]) | mat("fx_speed_white", color=(0.92, 0.98, 1.0), metallic=0.0, roughness=0.3, emissive=(0.85, 0.95, 1.0))
"""

MODELS["fx_lightning"] = f"""
units("m")
bolt = extrude2d({pts(BOLT)}, -0.08, 0.08) | rot(90, 0, 0) | mat("fx_bolt_yellow", color=(1.0, 0.95, 0.25), metallic=0.0, roughness=0.3, emissive=(1.0, 0.9, 0.15))
glow = extrude2d({pts([(x * 1.16, y * 1.05 - 0.1) for x, y in BOLT])}, -0.05, 0.05) | rot(90, 0, 0) | move(0, 0.12, 0) | mat("fx_bolt_blue", color=(0.35, 0.65, 1.0), metallic=0.0, roughness=0.3, emissive=(0.25, 0.55, 1.0))
"""

MODELS["fx_energy_orb"] = """
units("m")
core = sphere(0.55, segs=28) | mat("fx_orb_core", color=(0.8, 0.97, 1.0), metallic=0.0, roughness=0.2, emissive=(0.7, 0.95, 1.0))
ring_a = torus(0.86, 0.06, segs=40, rot=(70, 0, 0)) | mat("fx_orb_cyan", color=(0.2, 0.85, 1.0), metallic=0.0, roughness=0.3, emissive=(0.1, 0.8, 1.0))
ring_b = torus(0.86, 0.06, segs=40, rot=(70, 0, 90)) | mat("fx_orb_gold", color=(1.0, 0.8, 0.2), metallic=0.0, roughness=0.3, emissive=(1.0, 0.72, 0.12))
"""

_drops = []
for (dx, dz) in [(-0.6, -0.95), (-0.2, -1.35), (0.25, -1.0), (0.6, -1.45), (0.0, -1.85)]:
    _drops.append(f"sphere(0.11, segs=12) | scale(1, 1, 1.9) | move({dx}, 0, {dz})")
MODELS["fx_rain_cloud"] = f"""
units("m")
cloud = union([sphere(0.72, segs=24), sphere(0.56, at=(-0.68, 0, -0.08), segs=20), sphere(0.56, at=(0.68, 0, -0.08), segs=20), sphere(0.5, at=(-0.3, 0, 0.36), segs=20), sphere(0.5, at=(0.34, 0, 0.32), segs=20)]) | cut(box(3.2, 2.0, 1.0, at=(0, 0, -0.95))) | mat("fx_cloud_grey", color=(0.38, 0.41, 0.52), metallic=0.0, roughness=0.8)
drops = union([{", ".join(_drops)}]) | mat("fx_drop_blue", color=(0.35, 0.65, 1.0), metallic=0.0, roughness=0.2, emissive=(0.2, 0.5, 1.0))
"""

_hearts = []
for (hx, hz, s) in [(0.0, 1.0, 0.045), (-0.9, 0.3, 0.03), (0.85, 0.45, 0.034)]:
    _hearts.append(f"extrude2d({pts(heart(s))}, -0.07, 0.07) | rot(90, 0, 0) | move({hx}, 0, {hz})")
MODELS["fx_hearts"] = f"""
units("m")
hearts = union([{", ".join(_hearts)}]) | mat("fx_heart_pink", color=(1.0, 0.36, 0.62), metallic=0.0, roughness=0.35, emissive=(1.0, 0.25, 0.55))
"""

_stars = []
for i in range(5):
    a = math.radians(i * 72.0)
    _stars.append(f"extrude2d({pts(star(5, 0.26, 0.11))}, -0.05, 0.05) | rot(90, 0, {i * 72.0 + 90:.1f}) | move({0.72 * math.cos(a):.3f}, {0.72 * math.sin(a):.3f}, 0.0)")
MODELS["fx_dizzy_stars"] = f"""
units("m")
halo = torus(0.72, 0.035, segs=40) | mat("fx_halo_white", color=(0.95, 0.95, 1.0), metallic=0.0, roughness=0.3, emissive=(0.8, 0.85, 1.0))
stars = union([{", ".join(_stars)}]) | mat("fx_dizzy_gold", color=(1.0, 0.86, 0.2), metallic=0.0, roughness=0.3, emissive=(1.0, 0.8, 0.1))
"""

MODELS["fx_sound_wave"] = """
units("m")
ring1 = torus(0.55, 0.07, segs=36, rot=(90, 0, 0)) | mat("fx_sonic_white", color=(0.95, 1.0, 1.0), metallic=0.0, roughness=0.3, emissive=(0.9, 1.0, 1.0))
ring2 = torus(0.95, 0.08, at=(0, 0.75, 0), segs=40, rot=(90, 0, 0)) | mat("fx_sonic_cyan", color=(0.3, 0.9, 1.0), metallic=0.0, roughness=0.3, emissive=(0.2, 0.85, 1.0))
ring3 = torus(1.35, 0.09, at=(0, 1.5, 0), segs=48, rot=(90, 0, 0)) | mat("fx_sonic_violet", color=(0.7, 0.45, 1.0), metallic=0.0, roughness=0.3, emissive=(0.6, 0.35, 1.0))
"""

_WING = [(0.25, 0.35), (0.9, 1.05), (1.7, 1.45), (2.5, 1.6), (2.3, 0.95), (2.0, 1.05), (1.85, 0.45), (1.55, 0.6), (1.35, 0.0), (1.05, 0.2), (0.8, -0.35), (0.55, -0.05), (0.25, -0.1)]
MODELS["fx_wings"] = f"""
units("m")
wr = extrude2d({pts(_WING)}, -0.06, 0.06) | rot(90, 0, 0) | mat("fx_wing_white", color=(0.97, 0.99, 1.0), metallic=0.0, roughness=0.35, emissive=(0.85, 0.92, 1.0))
wl = extrude2d({pts([(-x, z) for x, z in reversed(_WING)])}, -0.06, 0.06) | rot(90, 0, 0) | mat("fx_wing_white", color=(0.97, 0.99, 1.0), metallic=0.0, roughness=0.35, emissive=(0.85, 0.92, 1.0))
gr = extrude2d({pts([(x * 1.08, z * 1.08 - 0.04) for x, z in _WING])}, -0.04, 0.04) | rot(90, 0, 0) | move(0, -0.1, 0) | mat("fx_wing_gold", color=(1.0, 0.82, 0.2), metallic=0.0, roughness=0.3, emissive=(1.0, 0.75, 0.12))
gl = extrude2d({pts([(-x * 1.08, z * 1.08 - 0.04) for x, z in reversed(_WING)])}, -0.04, 0.04) | rot(90, 0, 0) | move(0, -0.1, 0) | mat("fx_wing_gold", color=(1.0, 0.82, 0.2), metallic=0.0, roughness=0.3, emissive=(1.0, 0.75, 0.12))
"""

_CAPE = [(-0.8, 0.0), (0.8, 0.0), (1.05, -1.5), (1.2, -3.0), (0.8, -2.85), (0.4, -3.05), (0.0, -2.9), (-0.4, -3.05),
         (-0.8, -2.85), (-1.2, -3.0), (-1.05, -1.5)]
MODELS["fx_cape"] = f"""
units("m")
cloth = extrude2d({pts(_CAPE)}, -0.05, 0.05) | rot(90, 0, 0) | mat("fx_cape_red", color=(0.85, 0.08, 0.1), metallic=0.0, roughness=0.6, emissive=(0.12, 0.0, 0.0))
collar = cyl(0.09, 1.7, segs=12) | rot(0, 90, 0) | mat("fx_cape_gold", color=(1.0, 0.8, 0.2), metallic=0.0, roughness=0.35, emissive=(0.5, 0.36, 0.05))
emblem = extrude2d({pts(star(5, 0.55, 0.23))}, -0.03, 0.03) | rot(90, 0, 0) | move(0, -0.08, -1.35) | mat("fx_cape_star", color=(1.0, 0.86, 0.2), metallic=0.0, roughness=0.35, emissive=(0.8, 0.62, 0.08))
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
        print(f"[OK] {name:16s} {glb.stat().st_size / 1024:7.1f} KB | " + " | ".join(ins[:3]))
        pngs.append(png)
    if not pngs:
        return
    imgs = [Image.open(p).convert("RGB") for p in pngs]
    h = 360
    sc_imgs = [im.resize((int(im.width * h / im.height), h)) for im in imgs]
    cols = 5
    rows = (len(sc_imgs) + cols - 1) // cols
    w = max(i.width for i in sc_imgs)
    sheet = Image.new("RGB", (w * cols, h * rows), (30, 32, 40))
    for k, im in enumerate(sc_imgs):
        sheet.paste(im, ((k % cols) * w, (k // cols) * h))
    out = ART_DIR / "forma_vfx_library_sheet.jpg"
    sheet.save(out, quality=92)
    print(f"[OK] sheet -> {out}")


if __name__ == "__main__":
    main()
