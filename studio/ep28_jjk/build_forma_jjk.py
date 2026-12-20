#!/usr/bin/env python3
"""Build 12 bespoke Jujutsu Kaisen-inspired 3D GLB props & shrine structures via headless Blender.

Run:
    blender -b -P townvid/shared/build_forma_jjk.py

Outputs directly to:
    town-story-engine/assets/forma/<name>.glb

Conventions:
  - Base at z = 0 (except hand items centered cleanly around grip origin / base at z=0)
  - Front faces +Y (engine convention)
  - Multi-material Principled BSDF + emissive accents (picked up automatically by proplib.MAGIC_GLOW_PROPS)
  - Clean bevelled chunky stylized anime-Roblox silhouettes
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

STUDIO = Path(__file__).resolve().parents[2]
OUT_DIR = STUDIO / "town-story-engine" / "assets" / "forma"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _hex_lin(h: str) -> tuple[float, float, float, float]:
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in srgb]
    return (lin[0], lin[1], lin[2], 1.0)


def _mat(name: str, color: str, rough: float = 0.45, metal: float = 0.0,
         emit_color: str | None = None, emit_strength: float = 0.0, alpha: float = 1.0) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = m.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = _hex_lin(color)
    bsdf.inputs["Roughness"].default_value = rough
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = metal
    if "Alpha" in bsdf.inputs and alpha < 0.999:
        bsdf.inputs["Alpha"].default_value = alpha
    if emit_color and emit_strength > 0.0:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = _hex_lin(emit_color)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emit_strength
    return m


class MeshKit:
    def __init__(self, name: str):
        self.name = name
        self.objs: list[bpy.types.Object] = []

    def _add(self, bm: bmesh.types.BMesh, m: bpy.types.Material, loc=(0, 0, 0), rot=(0, 0, 0),
             bevel: float = 0.0, smooth: bool = False) -> bpy.types.Object:
        me = bpy.data.meshes.new(f"{self.name}_{len(self.objs)}")
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(m)
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel > 0.0:
            md = ob.modifiers.new("Bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
            deps = bpy.context.evaluated_depsgraph_get()
            eval_ob = ob.evaluated_get(deps)
            new_me = bpy.data.meshes.new_from_object(eval_ob)
            ob.modifiers.clear()
            ob.data = new_me
            bpy.data.meshes.remove(me)
        self.objs.append(ob)
        return ob

    def box(self, size, loc, m, rot=(0, 0, 0), bevel=0.02, smooth=False):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        bv = min(bevel, min(size) * 0.25) if bevel > 0 else 0.0
        return self._add(bm, m, loc, rot, bevel=bv, smooth=smooth)

    def cyl(self, r1, r2, h, loc, m, rot=(0, 0, 0), segs=16, smooth=True, bevel=0.0):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                              radius1=r1, radius2=r2, depth=h)
        return self._add(bm, m, loc, rot, bevel=bevel, smooth=smooth)

    def sphere(self, r, loc, m, scale=(1, 1, 1), rot=(0, 0, 0), u=16, v=10, smooth=True):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._add(bm, m, loc, rot, smooth=smooth)

    def torus(self, R, r, loc, m, rot=(0, 0, 0), seg=24, ring=8):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2.0 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2.0 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                bm.faces.new((rows[i][j], rows[(i + 1) % seg][j],
                              rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]))
        return self._add(bm, m, loc, rot, smooth=True)

    def prism(self, verts_2d, depth, loc, m, rot=(0, 0, 0)):
        """Extrude 2D polygon in XZ plane along Y (-depth/2..+depth/2)."""
        bm = bmesh.new()
        hd = depth * 0.5
        f_verts = [bm.verts.new((x, -hd, z)) for (x, z) in verts_2d]
        b_verts = [bm.verts.new((x, hd, z)) for (x, z) in verts_2d]
        bm.faces.new(f_verts)
        bm.faces.new(list(reversed(b_verts)))
        n = len(verts_2d)
        for i in range(n):
            ni = (i + 1) % n
            bm.faces.new((f_verts[i], b_verts[i], b_verts[ni], f_verts[ni]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return self._add(bm, m, loc, rot, smooth=False)

    def export(self, filename: str) -> None:
        out_path = OUT_DIR / filename
        bpy.ops.object.select_all(action="DESELECT")
        for o in self.objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = self.objs[0]
        bpy.ops.export_scene.gltf(
            filepath=str(out_path),
            export_format="GLB",
            use_selection=True,
            export_apply=True,
            export_yup=True,
            export_materials="EXPORT",
        )
        sz_kb = out_path.stat().st_size / 1024.0
        print(f"[build_forma_jjk] Exported {filename:34s} ({sz_kb:6.1f} KB)")


def build_cursed_finger_relic():
    _clear_scene()
    k = MeshKit("cursed_finger_relic")
    m_skin = _mat("cfr_skin", "#4b1620", rough=0.62)
    m_wrap = _mat("cfr_wrap", "#c9b392", rough=0.88)
    m_claw = _mat("cfr_claw", "#0d0912", rough=0.22, metal=0.25)
    m_vein = _mat("cfr_vein", "#ff1e42", rough=0.20, emit_color="#ff1e42", emit_strength=3.8)
    m_base = _mat("cfr_base", "#1c202c", rough=0.55, metal=0.45)

    # Tiny display cradle base (optional visual stability on dais) + gnarled finger pointing +Y
    k.box((0.40, 0.72, 0.08), (0.0, -0.05, 0.04), m_base, bevel=0.015)
    k.box((0.26, 0.12, 0.16), (0.0, -0.28, 0.12), m_base, bevel=0.01)
    # 3 segments of gnarled finger curving gently upward along +Y
    k.cyl(0.145, 0.125, 0.44, (0.0, -0.34, 0.24), m_skin, rot=(82, 0, 0), segs=14)
    k.cyl(0.125, 0.110, 0.40, (0.0, 0.04, 0.30), m_skin, rot=(78, 0, 0), segs=14)
    k.cyl(0.110, 0.085, 0.32, (0.0, 0.36, 0.38), m_skin, rot=(72, 0, 0), segs=14)
    # Knuckle rings + linen wrap
    k.cyl(0.158, 0.158, 0.18, (0.0, -0.44, 0.23), m_wrap, rot=(82, 0, 0), segs=12)
    k.torus(0.128, 0.022, (0.0, -0.14, 0.27), m_skin, rot=(80, 0, 0), seg=14, ring=8)
    k.torus(0.108, 0.020, (0.0, 0.22, 0.34), m_skin, rot=(75, 0, 0), seg=14, ring=8)
    # Obsidian claw tip
    k.cyl(0.082, 0.008, 0.30, (0.0, 0.56, 0.46), m_claw, rot=(64, 0, 0), segs=10)
    # Glowing crimson cursed veins
    for sx, yy, zz in ((-0.09, -0.12, 0.32), (0.09, 0.08, 0.34), (0.0, 0.26, 0.43)):
        k.box((0.032, 0.28, 0.025), (sx, yy, zz), m_vein, rot=(12, 0, sx * 90), bevel=0.005)
    k.export("cursed_finger_relic.glb")


def build_talisman_seal_box():
    _clear_scene()
    k = MeshKit("talisman_seal_box")
    m_wood = _mat("tsb_wood", "#5a2d1c", rough=0.60)
    m_gold = _mat("tsb_gold", "#d4a23a", rough=0.28, metal=0.80)
    m_rope = _mat("tsb_rope", "#b91c1c", rough=0.78)
    m_paper = _mat("tsb_paper", "#f5e3a4", rough=0.85, emit_color="#ffd166", emit_strength=0.45)
    m_ink = _mat("tsb_ink", "#991b1b", rough=0.4, emit_color="#ff2b45", emit_strength=1.6)

    # Lacquered cedar chest
    k.box((0.88, 1.32, 0.68), (0.0, 0.0, 0.34), m_wood, bevel=0.03)
    k.box((0.94, 1.38, 0.12), (0.0, 0.0, 0.72), m_wood, bevel=0.025)
    # Gold corner brackets
    for sx in (-0.42, 0.42):
        for sy in (-0.64, 0.64):
            k.box((0.12, 0.12, 0.76), (sx, sy, 0.38), m_gold, bevel=0.015)
    # Crimson binding rope cross
    k.box((0.97, 0.09, 0.80), (0.0, 0.0, 0.40), m_rope, bevel=0.02)
    k.box((0.09, 1.41, 0.80), (0.0, 0.0, 0.40), m_rope, bevel=0.02)
    k.torus(0.14, 0.035, (0.0, 0.0, 0.81), m_rope, rot=(0, 0, 0), seg=18, ring=8)
    # Ofuda seal strips wrapping front & top
    k.box((0.24, 0.03, 0.56), (0.16, 0.68, 0.42), m_paper, rot=(0, 8, 0), bevel=0.005)
    k.box((0.08, 0.04, 0.38), (0.16, 0.69, 0.42), m_ink, rot=(0, 8, 0), bevel=0.002)
    k.box((0.24, 0.62, 0.03), (-0.18, 0.15, 0.80), m_paper, rot=(0, 0, -14), bevel=0.005)
    k.box((0.07, 0.42, 0.04), (-0.18, 0.15, 0.81), m_ink, rot=(0, 0, -14), bevel=0.002)
    k.export("talisman_seal_box.glb")


def build_slaughter_cursed_dagger():
    _clear_scene()
    k = MeshKit("slaughter_cursed_dagger")
    m_steel = _mat("scd_steel", "#b8c4d8", rough=0.22, metal=0.90)
    m_edge = _mat("scd_edge", "#ff1e42", rough=0.18, emit_color="#ff1e42", emit_strength=3.4)
    m_wrap = _mat("scd_wrap", "#d6c3a5", rough=0.88)
    m_guard = _mat("scd_guard", "#1b202b", rough=0.35, metal=0.75)

    # Wrapped handle running along Y (-1.20 .. -0.35)
    k.cyl(0.085, 0.085, 0.86, (0.0, -0.78, 0.11), m_wrap, rot=(90, 0, 0), segs=12)
    k.box((0.30, 0.12, 0.18), (0.0, -0.32, 0.11), m_guard, bevel=0.02)
    k.cyl(0.11, 0.08, 0.14, (0.0, -1.24, 0.11), m_guard, rot=(90, 0, 0), segs=12)
    # Heavy cleaver blade extending along +Y (-0.26 .. +1.25)
    blade_pts = [(-0.08, -0.26), (0.08, -0.26), (0.14, 0.65), (0.05, 1.24), (-0.09, 0.85)]
    bm = bmesh.new()
    vs0 = [bm.verts.new((x, y, 0.07)) for (x, y) in blade_pts]
    vs1 = [bm.verts.new((x, y, 0.15)) for (x, y) in blade_pts]
    bm.faces.new(vs0)
    bm.faces.new(list(reversed(vs1)))
    for i in range(len(blade_pts)):
        ni = (i + 1) % len(blade_pts)
        bm.faces.new((vs0[i], vs1[i], vs1[ni], vs0[ni]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    k._add(bm, m_steel, (0, 0, 0), smooth=False)
    # Glowing crimson edge strip along spine/edge
    k.box((0.045, 1.38, 0.04), (0.115, 0.42, 0.11), m_edge, rot=(0, 0, -4), bevel=0.008)
    k.box((0.035, 0.90, 0.09), (0.0, 0.25, 0.11), m_edge, bevel=0.005)
    k.export("slaughter_cursed_dagger.glb")


def build_exorcist_iron_hammer():
    _clear_scene()
    k = MeshKit("exorcist_iron_hammer")
    m_wood = _mat("eih_wood", "#533527", rough=0.68)
    m_steel = _mat("eih_steel", "#a6b3c7", rough=0.26, metal=0.88)
    m_dark = _mat("eih_dark", "#1f2937", rough=0.45, metal=0.72)
    m_glow = _mat("eih_glow", "#38bdf8", rough=0.20, emit_color="#38bdf8", emit_strength=3.2)

    # Shaft along +Y
    k.cyl(0.075, 0.085, 1.75, (0.0, -0.15, 0.26), m_wood, rot=(90, 0, 0), segs=12)
    k.cyl(0.10, 0.10, 0.34, (0.0, -0.82, 0.26), m_dark, rot=(90, 0, 0), segs=12)
    # Heavy forged steel head perpendicular along X
    k.box((0.88, 0.38, 0.40), (0.0, 0.72, 0.26), m_steel, bevel=0.05)
    k.cyl(0.21, 0.23, 0.14, (-0.46, 0.72, 0.26), m_dark, rot=(0, 90, 0), segs=12)
    k.cyl(0.21, 0.23, 0.14, (0.46, 0.72, 0.26), m_dark, rot=(0, 90, 0), segs=12)
    # Glowing exorcist ward stamp on both faces
    k.box((0.26, 0.12, 0.05), (0.0, 0.72, 0.47), m_glow, bevel=0.01)
    k.box((0.26, 0.12, 0.05), (0.0, 0.72, 0.05), m_glow, bevel=0.01)
    k.export("exorcist_iron_hammer.glb")


def build_cursed_resonance_nail():
    _clear_scene()
    k = MeshKit("cursed_resonance_nail")
    m_iron = _mat("crn_iron", "#334155", rough=0.30, metal=0.88)
    m_cyan = _mat("crn_cyan", "#38bdf8", rough=0.14, emit_color="#38bdf8", emit_strength=5.2)

    # Oversized exorcist nail pointing along +Y
    k.cyl(0.19, 0.19, 0.10, (0.0, -0.68, 0.19), m_iron, rot=(90, 0, 0), segs=16)
    k.cyl(0.085, 0.075, 1.05, (0.0, -0.14, 0.19), m_iron, rot=(90, 0, 0), segs=10)
    k.cyl(0.075, 0.008, 0.42, (0.0, 0.58, 0.19), m_cyan, rot=(90, 0, 0), segs=8)
    # Spiral cursed runes along shaft
    k.box((0.18, 0.72, 0.045), (0.0, -0.05, 0.19), m_cyan, rot=(0, 45, 0), bevel=0.008)
    k.box((0.045, 0.72, 0.18), (0.0, -0.05, 0.19), m_cyan, rot=(0, 45, 0), bevel=0.008)
    k.export("cursed_resonance_nail.glb")


def build_inverted_heaven_halberd():
    _clear_scene()
    k = MeshKit("inverted_heaven_halberd")
    m_shaft = _mat("ihh_shaft", "#27232c", rough=0.52, metal=0.35)
    m_steel = _mat("ihh_steel", "#cbd5e1", rough=0.18, metal=0.92)
    m_crimson = _mat("ihh_crim", "#dc2626", rough=0.20, emit_color="#ff2e4c", emit_strength=2.8)

    # Long polearm shaft (-1.70 .. +0.70)
    k.cyl(0.07, 0.08, 2.40, (0.0, -0.50, 0.18), m_shaft, rot=(90, 0, 0), segs=12)
    k.torus(0.14, 0.032, (0.0, -1.72, 0.18), m_steel, rot=(0, 0, 0), seg=16, ring=8)
    # Cross-guard + two-pronged jagged inverted blade (+0.70 .. +1.95)
    k.box((0.68, 0.18, 0.14), (0.0, 0.70, 0.18), m_shaft, bevel=0.02)
    for sx in (-0.20, 0.20):
        k.box((0.18, 0.92, 0.06), (sx, 1.18, 0.18), m_steel, rot=(0, 0, -sx * 24), bevel=0.015)
        k.cyl(0.10, 0.01, 0.44, (sx * 1.15, 1.72, 0.18), m_steel, rot=(-90, 0, sx * 22), segs=6)
    k.box((0.08, 1.05, 0.075), (0.0, 1.24, 0.18), m_crimson, bevel=0.01)
    k.export("inverted_heaven_halberd.glb")


def build_jade_shadow_wolf():
    _clear_scene()
    k = MeshKit("jade_shadow_wolf")
    m_body = _mat("jsw_body", "#122624", rough=0.38, metal=0.28)
    m_facet = _mat("jsw_facet", "#1e5c4c", rough=0.30, metal=0.35)
    m_jade = _mat("jsw_jade", "#10b981", rough=0.14, emit_color="#34d399", emit_strength=5.0)

    # Four sturdy legs (base z=0)
    for sx in (-0.52, 0.52):
        for sy in (-0.92, 0.78):
            k.box((0.36, 0.42, 1.15), (sx, sy, 0.575), m_body, bevel=0.05)
            k.box((0.38, 0.48, 0.18), (sx, sy + 0.08, 0.09), m_facet, bevel=0.03)
    # Origami-faceted torso & chest mane
    k.box((1.18, 2.05, 0.96), (0.0, -0.05, 1.38), m_body, bevel=0.12)
    k.box((1.42, 0.92, 1.06), (0.0, 0.78, 1.54), m_facet, rot=(10, 0, 0), bevel=0.12)
    # Neck & head facing +Y
    k.box((0.88, 0.96, 0.86), (0.0, 1.26, 2.02), m_body, rot=(12, 0, 0), bevel=0.08)
    k.box((0.50, 0.72, 0.40), (0.0, 1.78, 1.90), m_facet, bevel=0.05)  # snout
    # Pointed Shikigami ears
    for sx in (-0.32, 0.32):
        k.cyl(0.18, 0.02, 0.56, (sx, 1.22, 2.58), m_facet, rot=(-8, sx * -18, 0), segs=4)
    # Glowing emerald eyes + forehead sigil diamond
    for sx in (-0.28, 0.28):
        k.box((0.18, 0.14, 0.11), (sx, 1.62, 2.15), m_jade, bevel=0.02)
    k.box((0.20, 0.08, 0.26), (0.0, 1.68, 2.34), m_jade, rot=(0, 45, 0), bevel=0.01)
    # Bushy faceted tail pointing -Y
    k.box((0.56, 1.15, 0.54), (0.0, -1.42, 1.68), m_facet, rot=(28, 0, 0), bevel=0.08)
    k.box((0.36, 0.45, 0.36), (0.0, -1.88, 1.95), m_jade, rot=(28, 0, 0), bevel=0.06)
    k.export("jade_shadow_wolf.glb")


def build_vermilion_torii_gate():
    _clear_scene()
    k = MeshKit("vermilion_torii_gate")
    m_red = _mat("vtg_red", "#c82d22", rough=0.42)
    m_black = _mat("vtg_black", "#171920", rough=0.35, metal=0.25)
    m_stone = _mat("vtg_stone", "#2c303a", rough=0.80)
    m_gold = _mat("vtg_gold", "#f59e0b", rough=0.25, metal=0.85, emit_color="#fbbf24", emit_strength=0.6)
    m_rope = _mat("vtg_rope", "#d6b87c", rough=0.88)
    m_white = _mat("vtg_white", "#f8fafc", rough=0.60, emit_color="#e0f2fe", emit_strength=0.8)

    # Pillars + stone bases
    for sx in (-3.25, 3.25):
        k.cyl(0.68, 0.60, 0.90, (sx, 0.0, 0.45), m_stone, segs=16)
        k.cyl(0.46, 0.40, 7.60, (sx, 0.0, 4.70), m_red, segs=16)
    # Lower crossbeam (nuki) & upper beam (kasagi)
    k.box((8.60, 0.46, 0.56), (0.0, 0.0, 6.75), m_red, bevel=0.04)
    k.box((9.50, 0.85, 0.72), (0.0, 0.0, 8.35), m_red, bevel=0.05)
    k.box((9.85, 1.12, 0.34), (0.0, 0.0, 8.85), m_black, bevel=0.04)
    for sx in (-4.85, 4.85):
        k.box((0.92, 1.12, 0.36), (sx, 0.0, 9.02), m_black, rot=(0, -14 if sx > 0 else 14, 0), bevel=0.03)
    # Center nameplate tablet
    k.box((0.88, 0.32, 1.25), (0.0, 0.20, 7.55), m_black, bevel=0.03)
    k.box((0.56, 0.36, 0.92), (0.0, 0.22, 7.55), m_gold, bevel=0.02)
    # Shimenawa rope & white shide strips
    k.cyl(0.20, 0.20, 5.8, (0.0, 0.32, 6.22), m_rope, rot=(0, 90, 0), segs=12)
    for xx in (-1.6, -0.55, 0.55, 1.6):
        k.box((0.26, 0.05, 0.72), (xx, 0.42, 5.75), m_white, rot=(0, 12 if xx > 0 else -12, 0), bevel=0.01)
    k.export("vermilion_torii_gate.glb")


def build_stone_toro_lantern():
    _clear_scene()
    k = MeshKit("stone_toro_lantern")
    m_stone = _mat("stl_stone", "#646d7a", rough=0.82)
    m_dark = _mat("stl_dark", "#3e4654", rough=0.86)
    m_amber = _mat("stl_amber", "#ffae42", rough=0.25, emit_color="#ffb347", emit_strength=6.2)

    # Hexagonal pedestal, shaft, lantern box & pagoda cap (base z=0)
    k.cyl(0.76, 0.62, 0.34, (0.0, 0.0, 0.17), m_dark, segs=6)
    k.cyl(0.32, 0.26, 1.38, (0.0, 0.0, 1.03), m_stone, segs=8)
    k.cyl(0.58, 0.64, 0.24, (0.0, 0.0, 1.84), m_dark, segs=6)
    # Warm glowing paper core + 4 stone corner posts
    k.box((0.68, 0.68, 0.76), (0.0, 0.0, 2.34), m_amber, bevel=0.02)
    for sx in (-0.36, 0.36):
        for sy in (-0.36, 0.36):
            k.box((0.14, 0.14, 0.80), (sx, sy, 2.34), m_dark, bevel=0.01)
    # Pagoda roof & finial
    k.cyl(0.98, 0.24, 0.56, (0.0, 0.0, 3.00), m_stone, segs=4, rot=(0, 0, 45))
    k.sphere(0.16, (0.0, 0.0, 3.36), m_dark, u=12, v=8)
    k.export("stone_toro_lantern.glb")


def build_malevolent_skull_shrine():
    _clear_scene()
    k = MeshKit("malevolent_skull_shrine")
    m_wood = _mat("mss_wood", "#23191d", rough=0.72)
    m_roof = _mat("mss_roof", "#16141a", rough=0.60, metal=0.18)
    m_bone = _mat("mss_bone", "#dcd3c1", rough=0.68)
    m_crim = _mat("mss_crim", "#dc2626", rough=0.22, emit_color="#ff1e42", emit_strength=4.6)

    # Raised dark stone shrine dais
    k.box((7.4, 5.0, 0.90), (0.0, 0.0, 0.45), m_roof, bevel=0.08)
    # Front steps
    k.box((2.8, 1.3, 0.42), (0.0, 2.85, 0.21), m_roof, bevel=0.04)
    # Four dark shrine pillars + glowing crimson inner maw cavity
    for sx in (-2.5, 2.5):
        for sy in (-1.6, 1.6):
            k.cyl(0.32, 0.28, 3.7, (sx, sy, 2.75), m_wood, segs=10)
    k.box((3.8, 2.6, 3.2), (0.0, -0.2, 2.50), m_wood, bevel=0.06)
    k.box((2.4, 0.28, 2.45), (0.0, 1.15, 2.25), m_crim, bevel=0.04)
    # Swept tiered demonic roof
    k.box((8.2, 5.6, 0.52), (0.0, 0.0, 4.78), m_roof, bevel=0.08)
    k.cyl(4.9, 1.3, 2.0, (0.0, 0.0, 5.95), m_roof, segs=4, rot=(0, 0, 45))
    # 4 horned bone skulls mounted around shrine corners & peak
    for sx, sy, zz, sc in ((-2.8, 2.1, 1.35, 0.95), (2.8, 2.1, 1.35, 0.95),
                           (-2.2, 1.9, 5.35, 0.72), (2.2, 1.9, 5.35, 0.72)):
        k.sphere(0.68 * sc, (sx, sy, zz), m_bone, scale=(0.95, 1.0, 1.08), u=12, v=8)
        for hx in (-0.42, 0.42):
            k.cyl(0.14 * sc, 0.02, 0.85 * sc, (sx + hx * sc, sy - 0.1, zz + 0.72 * sc), m_bone,
                  rot=(-18, hx * -40, 0), segs=8)
        for ex in (-0.22, 0.22):
            k.sphere(0.12 * sc, (sx + ex * sc, sy + 0.56 * sc, zz + 0.05), m_crim, u=8, v=6)
    k.box((0.95, 0.24, 0.65), (0.0, 2.15, 5.30), m_crim, bevel=0.03)
    k.export("malevolent_skull_shrine.glb")


def build_floating_ofuda_pillar():
    _clear_scene()
    k = MeshKit("floating_ofuda_pillar")
    m_basalt = _mat("fop_basalt", "#252b38", rough=0.72)
    m_cyan = _mat("fop_cyan", "#38bdf8", rough=0.18, emit_color="#38bdf8", emit_strength=4.2)
    m_gold = _mat("fop_gold", "#f5d682", rough=0.35, emit_color="#fde047", emit_strength=2.4)

    # Pedestal + obelisk
    k.box((1.40, 1.40, 0.48), (0.0, 0.0, 0.24), m_basalt, bevel=0.04)
    k.cyl(0.56, 0.36, 3.85, (0.0, 0.0, 2.40), m_basalt, segs=4, rot=(0, 0, 45))
    k.cyl(0.36, 0.04, 0.55, (0.0, 0.0, 4.58), m_cyan, segs=4, rot=(0, 0, 45))
    # Spiraling floating glowing ofuda talismans around shaft
    for i in range(6):
        a = i * math.pi / 3.0
        r = 0.72
        z = 1.15 + i * 0.54
        k.box((0.28, 0.04, 0.62), (r * math.cos(a), r * math.sin(a), z),
              m_gold if i % 2 == 0 else m_cyan, rot=(8, 12, math.degrees(a) + 90), bevel=0.008)
    k.export("floating_ofuda_pillar.glb")


def build_eighteen_relic_holo_map():
    _clear_scene()
    k = MeshKit("eighteen_relic_holo_map")
    m_table = _mat("erhm_table", "#262d3d", rough=0.58, metal=0.45)
    m_gold = _mat("erhm_gold", "#eab308", rough=0.28, metal=0.80)
    m_holo = _mat("erhm_holo", "#0ea5e9", rough=0.15, emit_color="#38bdf8", emit_strength=2.6, alpha=0.55)
    m_pin = _mat("erhm_pin", "#ff1e42", rough=0.10, emit_color="#ff1e42", emit_strength=7.2)

    # Heavy war table base (top at z = 1.25)
    for sx in (-1.75, 1.75):
        for sy in (-1.05, 1.05):
            k.box((0.36, 0.36, 1.10), (sx, sy, 0.55), m_table, bevel=0.03)
    k.box((4.25, 2.85, 0.24), (0.0, 0.0, 1.18), m_table, bevel=0.04)
    k.box((4.36, 2.96, 0.06), (0.0, 0.0, 1.31), m_gold, bevel=0.015)
    # Translucent glowing holo projection slab
    k.box((3.75, 2.35, 0.08), (0.0, 0.0, 1.44), m_holo, bevel=0.01)
    # Archipelago relief ridges
    for (cx, cy, sx, sy, rotz) in (
        (-0.95, -0.35, 0.90, 0.55, 24),
        (-0.05, 0.05, 1.25, 0.72, 18),
        (0.95, 0.42, 0.85, 0.62, -16),
    ):
        k.box((sx, sy, 0.14), (cx, cy, 1.54), m_holo, rot=(0, 0, rotz), bevel=0.02)
    # 18 pulsing crimson Finger Relic beacon pins
    pins = [
        (-1.25, -0.55), (-0.98, -0.25), (-0.72, -0.52), (-0.52, -0.18), (-0.28, -0.44), (-0.18, 0.02),
        (0.05, -0.22), (0.22, 0.25), (0.42, -0.12), (0.58, 0.35), (0.82, 0.12), (1.02, 0.48),
        (1.22, 0.24), (1.35, 0.62), (-0.82, 0.28), (-0.38, 0.46), (0.12, 0.58), (0.68, 0.66),
    ]
    for px, py in pins:
        k.cyl(0.025, 0.012, 0.48, (px, py, 1.78), m_pin, segs=6)
        k.sphere(0.085, (px, py, 2.08), m_pin, u=8, v=6)
    k.export("eighteen_relic_holo_map.glb")


def main() -> None:
    for fn in (
        build_cursed_finger_relic,
        build_talisman_seal_box,
        build_slaughter_cursed_dagger,
        build_exorcist_iron_hammer,
        build_cursed_resonance_nail,
        build_inverted_heaven_halberd,
        build_jade_shadow_wolf,
        build_vermilion_torii_gate,
        build_stone_toro_lantern,
        build_malevolent_skull_shrine,
        build_floating_ofuda_pillar,
        build_eighteen_relic_holo_map,
    ):
        fn()
    print("[build_forma_jjk] DONE — 12 bespoke JJK GLB models exported to", OUT_DIR)


if __name__ == "__main__":
    main()
