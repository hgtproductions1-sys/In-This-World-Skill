#!/usr/bin/env python3
"""Build 6 custom classic-Roblox beveled 3D props for Episode 27 ("Sky-Eagle Town") via Blender Python.

Exports clean GLBs directly to town-story-engine/assets/forma/ with base z=0, front +y, 1 unit = 1 stud:
  1. brass_wrench.glb       (hand=True)  chunky brass sky-wrench with open jaw & knurled grip
  2. brass_compass.glb      (hand=True)  Grandma's golden-brass compass with glowing cyan/gold dial
  3. gold_ingot_crate.glb   (hand=False) wooden tax crate overflowing with gleaming gold bars
  4. wing_shackle_chain.glb (hand=False) heavy dark-iron clamp shackle + chunky 3D chain links
  5. mini_gold_blimp.glb    (hand=False) Mayor Sterling's golden mini-blimp + fins + gondola basket
  6. baby_golden_eaglet.glb (hand=False) adorable chunky Roblox Baby Golden Eaglet with crest & wings

Usage:
    blender -b --factory-startup --python townvid/shared/build_forma_eagle.py
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
STUDIO = HERE.parents[1]
OUT_DIR = STUDIO / "town-story-engine" / "assets" / "forma"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def hexcol(h: str, a: float = 1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    c = [((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c]
    return (c[0], c[1], c[2], a)


def make_mat(name: str, color: str, rough: float = 0.38, metallic: float = 0.0, emit: float = 0.0, emit_col: str | None = None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = hexcol(color)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if emit > 0:
        bsdf.inputs["Emission Color"].default_value = hexcol(emit_col or color)
        bsdf.inputs["Emission Strength"].default_value = emit
    return m


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link_bm(bm: bmesh.types.BMesh, name: str, mat_obj, bevel: float = 0.03, smooth: bool = False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    me.materials.append(mat_obj)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if bevel > 0:
        md = ob.modifiers.new("Bevel", "BEVEL")
        md.width = bevel
        md.segments = 2
        md.limit_method = "ANGLE"
    return ob


def add_box(name, size, loc, mat_obj, rot=(0, 0, 0), bevel=0.03):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    ob = link_bm(bm, name, mat_obj, bevel=min(bevel, min(size) * 0.25), smooth=False)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def add_cyl(name, r1, r2, h, loc, mat_obj, rot=(0, 0, 0), sides=20, bevel=0.02):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r1, radius2=r2, depth=h)
    ob = link_bm(bm, name, mat_obj, bevel=min(bevel, h * 0.22, max(r1, r2) * 0.22), smooth=True)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def add_sphere(name, r, loc, mat_obj, scale=(1, 1, 1), rot=(0, 0, 0), segs=20, rings=12):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    ob = link_bm(bm, name, mat_obj, bevel=0.0, smooth=True)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def add_torus(name, R, r, loc, mat_obj, rot=(0, 0, 0), seg=24, ring=10):
    bm = bmesh.new()
    rows = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        row = []
        for j in range(ring):
            b = 2 * math.pi * j / ring
            x = (R + r * math.cos(b)) * math.cos(a)
            y = (R + r * math.cos(b)) * math.sin(a)
            z = r * math.sin(b)
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    for i in range(seg):
        for j in range(ring):
            a, b = rows[i][j], rows[(i + 1) % seg][j]
            c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
            bm.faces.new((a, b, c, d))
    ob = link_bm(bm, name, mat_obj, bevel=0.0, smooth=True)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def finalize_and_export(slug: str):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    # Apply modifiers & compute combined world bounds to seat base cleanly at z=0
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            wc = oe.matrix_world @ Vector(c)
            lo.x, lo.y, lo.z = min(lo.x, wc.x), min(lo.y, wc.y), min(lo.z, wc.z)
            hi.x, hi.y, hi.z = max(hi.x, wc.x), max(hi.y, wc.y), max(hi.z, wc.z)
    cx, cy = (lo.x + hi.x) * 0.5, (lo.y + hi.y) * 0.5
    shift = Vector((-cx, -cy, -lo.z))
    for o in objs:
        o.location += shift
    bpy.context.view_layer.update()
    out_path = OUT_DIR / f"{slug}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format="GLB",
        export_apply=True,
        export_yup=True,
        export_materials="EXPORT",
    )
    sz = (round(hi.x - lo.x, 2), round(hi.y - lo.y, 2), round(hi.z - lo.z, 2))
    print(f"EXPORTED {slug}.glb size={sz} bytes={out_path.stat().st_size}", flush=True)
    return sz


def build_brass_wrench():
    reset_scene()
    brass = make_mat("bw_brass", "#eab308", rough=0.25, metallic=0.82)
    brass_dk = make_mat("bw_brass_dk", "#b45309", rough=0.35, metallic=0.75)
    grip = make_mat("bw_grip", "#9a3412", rough=0.68, metallic=0.05)
    add_box("shaft", (0.28, 1.55, 0.16), (0, 0, 0.12), brass, bevel=0.03)
    for k in range(5):
        add_box(f"knurl_{k}", (0.31, 0.08, 0.19), (0, -0.58 + k * 0.16, 0.12), grip, bevel=0.015)
    add_cyl("ring_end", 0.28, 0.28, 0.18, (0, -0.88, 0.12), brass_dk, sides=18, bevel=0.025)
    add_cyl("ring_hole", 0.12, 0.12, 0.20, (0, -0.88, 0.12), grip, sides=16, bevel=0.0)
    # Chunky open jaw at +y
    add_box("head_base", (0.68, 0.34, 0.22), (0, 0.80, 0.12), brass, bevel=0.04)
    add_box("jaw_l", (0.22, 0.48, 0.22), (-0.28, 1.12, 0.12), brass_dk, rot=(0, 0, -14), bevel=0.035)
    add_box("jaw_r", (0.22, 0.48, 0.22), (0.28, 1.12, 0.12), brass_dk, rot=(0, 0, 14), bevel=0.035)
    add_cyl("collar", 0.21, 0.21, 0.26, (0, 0.62, 0.12), brass_dk, sides=16)
    return finalize_and_export("brass_wrench")


def build_brass_compass():
    reset_scene()
    brass = make_mat("bc_brass", "#f59e0b", rough=0.22, metallic=0.86)
    bronze = make_mat("bc_bronze", "#92400e", rough=0.38, metallic=0.72)
    face = make_mat("bc_face", "#0f2744", rough=0.25, emit=0.0)
    needle_n = make_mat("bc_cyan", "#22d3ee", rough=0.18, emit=2.8, emit_col="#22d3ee")
    needle_s = make_mat("bc_gold", "#ef4444", rough=0.22, emit=1.8, emit_col="#f87171")
    tick_m = make_mat("bc_tick", "#fde047", rough=0.20, emit=0.9, emit_col="#fde047")
    add_cyl("body", 0.56, 0.54, 0.24, (0, 0, 0.12), brass, sides=28, bevel=0.03)
    add_torus("bezel", 0.53, 0.06, (0, 0, 0.24), bronze, seg=28, ring=10)
    add_cyl("dial", 0.48, 0.48, 0.04, (0, 0, 0.24), face, sides=28, bevel=0.0)
    for k in range(8):
        a = k * math.pi / 4.0
        add_box(f"tick_{k}", (0.05, 0.12 if k % 2 == 0 else 0.075, 0.035),
                (0.37 * math.sin(a), 0.37 * math.cos(a), 0.27), tick_m, rot=(0, 0, -k * 45), bevel=0.005)
    add_box("needle_north", (0.11, 0.38, 0.05), (0.09, 0.14, 0.29), needle_n, rot=(0, 0, -32), bevel=0.01)
    add_box("needle_south", (0.11, 0.32, 0.05), (-0.08, -0.12, 0.29), needle_s, rot=(0, 0, -32), bevel=0.01)
    add_cyl("pin", 0.08, 0.08, 0.09, (0, 0, 0.30), brass, sides=16)
    add_torus("bail", 0.18, 0.045, (0, 0.66, 0.16), brass, rot=(90, 0, 0), seg=20, ring=8)
    add_box("stem", (0.14, 0.16, 0.14), (0, 0.55, 0.16), bronze, bevel=0.02)
    return finalize_and_export("brass_compass")


def build_gold_ingot_crate():
    reset_scene()
    wood = make_mat("gc_wood", "#92400e", rough=0.72)
    wood_lt = make_mat("gc_wood_lt", "#b45309", rough=0.68)
    iron = make_mat("gc_iron", "#334155", rough=0.45, metallic=0.75)
    gold = make_mat("gc_gold", "#facc15", rough=0.18, metallic=0.92, emit=0.22, emit_col="#fde047")
    add_box("base", (2.8, 2.0, 0.22), (0, 0, 0.11), wood)
    add_box("side_l", (0.20, 2.0, 1.35), (-1.30, 0, 0.72), wood_lt)
    add_box("side_r", (0.20, 2.0, 1.35), (1.30, 0, 0.72), wood_lt)
    add_box("side_f", (2.45, 0.20, 1.35), (0, 0.90, 0.72), wood)
    add_box("side_b", (2.45, 0.20, 1.35), (0, -0.90, 0.72), wood)
    for sx in (-1.34, 1.34):
        for sy in (-0.94, 0.94):
            add_box(f"post_{sx}_{sy}", (0.24, 0.24, 1.48), (sx, sy, 0.74), iron, bevel=0.02)
    add_box("band_f", (2.92, 0.08, 0.16), (0, 1.01, 0.95), iron, bevel=0.01)
    add_box("band_b", (2.92, 0.08, 0.16), (0, -1.01, 0.95), iron, bevel=0.01)
    # Overflowing pyramid of gleaming gold bars
    for row_z, cols, ys in ((1.08, 3, (-0.42, 0.42)), (1.42, 3, (-0.28, 0.28)), (1.76, 2, (0.0,))):
        for ci in range(cols):
            gx = (ci - (cols - 1) * 0.5) * 0.74
            for gy in ys:
                add_box(f"bar_{row_z}_{ci}_{gy}", (0.64, 0.40, 0.30), (gx, gy, row_z), gold,
                        rot=(0, 0, (ci - 1) * 4 if row_z > 1.7 else 0), bevel=0.05)
    return finalize_and_export("gold_ingot_crate")


def build_wing_shackle_chain():
    reset_scene()
    iron = make_mat("ws_iron", "#1e293b", rough=0.42, metallic=0.82)
    steel = make_mat("ws_steel", "#64748b", rough=0.32, metallic=0.88)
    gold_lock = make_mat("ws_lock", "#ef4444", rough=0.28, metallic=0.5, emit=0.65, emit_col="#f87171")
    # Heavy bolted collar ring sitting vertically above ground
    add_torus("collar", 1.55, 0.36, (0, 0, 2.15), iron, rot=(0, 90, 0), seg=24, ring=12)
    add_box("clamp_top", (1.15, 0.95, 0.65), (0, 0, 3.72), steel, bevel=0.05)
    for sx in (-0.36, 0.36):
        add_cyl(f"bolt_{sx}", 0.14, 0.14, 0.45, (sx, 0.45, 3.72), steel, rot=(90, 0, 0), sides=6)
    add_box("padlock", (0.72, 0.36, 0.82), (0, 0.0, 0.78), gold_lock, bevel=0.05)
    # Chunky 3D chain links running forward & down
    for i in range(6):
        add_torus(f"link_{i}", 0.34, 0.11, (0, 0.0 + i * 0.28, max(0.38, 1.95 - i * 0.30)),
                  steel if i % 2 else iron, rot=(90 if i % 2 == 0 else 0, 0, 90 if i % 2 else 0), seg=18, ring=8)
    return finalize_and_export("wing_shackle_chain")


def build_mini_gold_blimp():
    reset_scene()
    gold = make_mat("mb_gold", "#f59e0b", rough=0.24, metallic=0.72)
    gold_hi = make_mat("mb_gold_hi", "#fde047", rough=0.20, metallic=0.65, emit=0.22, emit_col="#fef08a")
    crimson = make_mat("mb_red", "#dc2626", rough=0.38)
    wood = make_mat("mb_wood", "#78350f", rough=0.68)
    rope = make_mat("mb_rope", "#d97706", rough=0.80)
    # Sleek plump golden blimp envelope (+y forward)
    add_sphere("envelope", 2.25, (0, 0, 4.6), gold, scale=(0.95, 2.15, 0.90), segs=28, rings=16)
    add_torus("stripe_mid", 2.12, 0.14, (0, 0.0, 4.6), crimson, rot=(90, 0, 0), seg=28, ring=10)
    add_torus("stripe_f", 1.72, 0.11, (0, 2.6, 4.6), gold_hi, rot=(90, 0, 0), seg=24, ring=8)
    add_cyl("nose_cap", 0.42, 0.12, 0.9, (0, 5.05, 4.6), gold_hi, rot=(-90, 0, 0), sides=16)
    # Tail fins
    for sx in (-1, 1):
        add_box(f"fin_h_{sx}", (1.9, 1.4, 0.18), (sx * 1.65, -3.55, 4.6), crimson, rot=(0, 0, sx * -12), bevel=0.04)
    add_box("fin_top", (0.18, 1.5, 1.75), (0, -3.55, 6.05), crimson, bevel=0.04)
    add_box("fin_bot", (0.18, 1.35, 1.15), (0, -3.55, 3.25), crimson, bevel=0.04)
    # Gondola basket underneath
    add_box("gondola_floor", (1.65, 2.75, 0.24), (0, 0.2, 0.12), wood)
    add_box("gondola_wall_l", (0.18, 2.75, 1.15), (-0.75, 0.2, 0.72), wood)
    add_box("gondola_wall_r", (0.18, 2.75, 1.15), (0.75, 0.2, 0.72), wood)
    add_box("gondola_wall_f", (1.65, 0.18, 1.15), (0, 1.48, 0.72), wood)
    add_box("gondola_wall_b", (1.65, 0.18, 1.15), (0, -1.08, 0.72), wood)
    add_box("trim_g", (1.82, 2.92, 0.18), (0, 0.2, 1.28), gold_hi, bevel=0.02)
    # Rear propeller
    add_cyl("prop_hub", 0.22, 0.22, 0.45, (0, -1.35, 0.9), gold_hi, rot=(90, 0, 0), sides=14)
    add_box("prop_b1", (1.8, 0.10, 0.24), (0, -1.55, 0.9), gold, bevel=0.02)
    add_box("prop_b2", (0.24, 0.10, 1.8), (0, -1.55, 0.9), gold, bevel=0.02)
    # 4 mooring ropes connecting gondola to envelope
    for sx in (-0.72, 0.72):
        for sy in (-0.85, 1.25):
            add_cyl(f"rope_{sx}_{sy}", 0.05, 0.05, 2.25, (sx, sy, 2.35), rope, rot=(0, sx * -10, 0), sides=8)
    return finalize_and_export("mini_gold_blimp")


def build_baby_golden_eaglet():
    reset_scene()
    gold = make_mat("eg_gold", "#d97706", rough=0.38)
    amber = make_mat("eg_amber", "#92400e", rough=0.44)
    cream = make_mat("eg_cream", "#fde68a", rough=0.40)
    beak = make_mat("eg_beak", "#ea580c", rough=0.28)
    eye_g = make_mat("eg_eye_g", "#f59e0b", rough=0.14, emit=0.65, emit_col="#fbbf24")
    pupil = make_mat("eg_pupil", "#090d16", rough=0.10)
    shine = make_mat("eg_shine", "#ffffff", rough=0.05, emit=1.8)

    # Plump adorable Roblox Baby Eaglet body (+y forward)
    add_sphere("body", 1.25, (0, -0.1, 1.75), amber, scale=(1.05, 1.18, 1.05), segs=22, rings=14)
    add_sphere("belly", 1.02, (0, 0.44, 1.62), cream, scale=(0.92, 0.86, 0.92), segs=18, rings=12)
    # Head + cute fluffy golden crest feathers
    add_sphere("head", 0.98, (0, 0.55, 3.05), cream, scale=(1.04, 1.02, 0.96), segs=22, rings=14)
    for k, (dx, dy, dz, rx, ry) in enumerate((
        (0.0, 0.15, 3.98, -28, 0),
        (-0.34, 0.05, 3.86, -24, -22),
        (0.34, 0.05, 3.86, -24, 22),
    )):
        add_box(f"crest_{k}", (0.30, 0.62, 0.24), (dx, dy, dz), gold, rot=(rx, ry, 0), bevel=0.05)
    # Hooked vivid orange-gold beak
    add_cyl("beak_top", 0.36, 0.09, 0.95, (0, 1.50, 2.95), beak, rot=(-104, 0, 0), sides=12, bevel=0.02)
    add_cyl("beak_tip", 0.15, 0.05, 0.40, (0, 1.84, 2.72), beak, rot=(-148, 0, 0), sides=10, bevel=0.01)
    # Expressive big bright eyes with large dark pupils & catchlights
    for sx in (-1, 1):
        add_sphere(f"eye_iris_{sx}", 0.27, (sx * 0.48, 1.24, 3.22), eye_g, scale=(0.88, 0.55, 1.08))
        add_sphere(f"eye_pup_{sx}", 0.21, (sx * 0.50, 1.37, 3.22), pupil, scale=(0.88, 0.46, 1.05))
        add_sphere(f"eye_hi_{sx}", 0.085, (sx * 0.44, 1.44, 3.33), shine)
    # Outspread layered golden-amber wings (strong contrast against clouds!)
    for sx in (-1, 1):
        add_box(f"wing_in_{sx}", (1.65, 1.15, 0.36), (sx * 1.55, -0.05, 2.05), amber, rot=(8, sx * -14, sx * -12), bevel=0.06)
        add_box(f"wing_mid_{sx}", (1.45, 0.90, 0.28), (sx * 2.55, -0.25, 2.32), gold, rot=(10, sx * -20, sx * -18), bevel=0.05)
        for fk in range(3):
            add_box(f"feat_{sx}_{fk}", (1.12, 0.36, 0.16),
                    (sx * (3.12 + fk * 0.12), -0.58 + fk * 0.36, 2.48 - fk * 0.06),
                    cream if fk == 2 else amber, rot=(8, sx * -24, sx * (-26 + fk * 12)), bevel=0.03)
    # Tail fan
    for k, ang in enumerate((-26, 0, 26)):
        add_box(f"tail_{k}", (0.48, 1.25, 0.18), (0.36 * (k - 1), -1.45, 1.58),
                cream if k == 1 else amber, rot=(18, 0, ang), bevel=0.04)
    # Cute talons
    for sx in (-1, 1):
        add_cyl(f"leg_{sx}", 0.18, 0.14, 0.65, (sx * 0.48, 0.05, 0.55), beak, sides=10)
        for tx in (-0.18, 0.0, 0.18):
            add_box(f"toe_{sx}_{tx}", (0.14, 0.52, 0.14), (sx * 0.48 + tx, 0.26, 0.12), beak, rot=(0, 0, tx * -50), bevel=0.03)
    return finalize_and_export("baby_golden_eaglet")


def main():
    sizes = {}
    sizes["brass_wrench"] = build_brass_wrench()
    sizes["brass_compass"] = build_brass_compass()
    sizes["gold_ingot_crate"] = build_gold_ingot_crate()
    sizes["wing_shackle_chain"] = build_wing_shackle_chain()
    sizes["mini_gold_blimp"] = build_mini_gold_blimp()
    sizes["baby_golden_eaglet"] = build_baby_golden_eaglet()
    print("SIZES_JSON", json.dumps(sizes), flush=True)


if __name__ == "__main__":
    main()
