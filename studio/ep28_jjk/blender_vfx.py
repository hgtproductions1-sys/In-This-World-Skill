"""Native Blender 4.0 EEVEE Procedural 3D Skill-Scale VFX Library (Ep26 v2 Viral Benchmark).

Implements the 4-panel art-direction contract (`ep26_vfx_blender_guideline_1797255915531.jpg`)
directly in native Blender (`bpy`) meshes, procedural Shader Node graphs (`Emission + Transparent
+ LayerWeight/Fresnel + Noise/Voronoi`), and dynamic keyframed scene lights — replacing static
opaque Forma stand-ins for magic & sword skills.

Performance & EEVEE Safety Guarantees:
  1. Every translucent material sets `blend_method = "BLEND"`, `shadow_method = "NONE"`,
     `show_transparent_back = False`, `mat["keep_shader"] = True`, and `mat["no_haze"] = True`.
  2. Zero `hide_render` toggling inside `frame_change_pre`: all VFX lifecycles are keyframed via
     `scale = (0, 0, 0)` (and `light.energy = 0.0`) outside `[f0..f1]`, keeping Blender 4.0
     `scene.render.use_persistent_data = True` 100% cached across frames.
"""
from __future__ import annotations

import math
import random

import bpy
from mathutils import Euler, Vector


def _hex_rgba(h: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    srgb = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in srgb]
    return (lin[0], lin[1], lin[2], alpha)


def _setup_eevee_mat(mat: bpy.types.Material, blend: str = "BLEND") -> None:
    mat.use_nodes = True
    mat["keep_shader"] = True
    mat["no_haze"] = True
    try:
        mat.blend_method = blend
        mat.shadow_method = "NONE"
        mat.show_transparent_back = False
    except Exception:
        pass


_MAT_CACHE: dict[str, bpy.types.Material] = {}


def glow_mat(name: str, col_hex: str, strength: float = 4.2, alpha: float = 0.92) -> bpy.types.Material:
    key = f"glow_{name}_{col_hex}_{strength:.2f}_{alpha:.2f}"
    if key in _MAT_CACHE:
        return _MAT_CACHE[key]
    m = bpy.data.materials.new(key)
    _setup_eevee_mat(m, "OPAQUE" if alpha >= 0.995 else "BLEND")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = _hex_rgba(col_hex)
    em.inputs["Strength"].default_value = strength
    if alpha >= 0.995:
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    else:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs["Fac"].default_value = alpha
        nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
        nt.links.new(em.outputs["Emission"], mx.inputs[2])
        nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    _MAT_CACHE[key] = m
    return m


def plasma_mat(
    name: str,
    col_core: str,
    col_outer: str,
    strength: float = 5.0,
    alpha: float = 0.84,
    noise_scale: float = 4.5,
) -> bpy.types.Material:
    key = f"plasma_{name}_{col_core}_{col_outer}_{strength:.2f}_{alpha:.2f}_{noise_scale:.1f}"
    if key in _MAT_CACHE:
        return _MAT_CACHE[key]
    m = bpy.data.materials.new(key)
    _setup_eevee_mat(m, "BLEND")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 3.0
    ns.inputs["Roughness"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.24
    cr.color_ramp.elements[0].color = _hex_rgba(col_outer)
    cr.color_ramp.elements[1].position = 0.76
    cr.color_ramp.elements[1].color = _hex_rgba(col_core)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])

    a_ramp = nt.nodes.new("ShaderNodeValToRGB")
    a_ramp.color_ramp.elements[0].position = 0.15
    a_ramp.color_ramp.elements[0].color = (alpha * 0.38, alpha * 0.38, alpha * 0.38, 1.0)
    a_ramp.color_ramp.elements[1].position = 0.82
    a_ramp.color_ramp.elements[1].color = (min(1.0, alpha * 1.12), min(1.0, alpha * 1.12), min(1.0, alpha * 1.12), 1.0)
    nt.links.new(ns.outputs["Fac"], a_ramp.inputs["Fac"])

    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(cr.outputs["Color"], em.inputs["Color"])

    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(a_ramp.outputs["Color"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(em.outputs["Emission"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    _MAT_CACHE[key] = m
    return m


def fresnel_dome_mat(
    name: str,
    col_rim: str,
    col_vein: str,
    strength: float = 6.2,
    center_alpha: float = 0.06,
    rim_alpha: float = 0.88,
) -> bpy.types.Material:
    """Translucent center + blazing Fresnel rim + Voronoi energy veins so actors inside stay 100% clear."""
    key = f"fdome_{name}_{col_rim}_{col_vein}_{strength:.1f}"
    if key in _MAT_CACHE:
        return _MAT_CACHE[key]
    m = bpy.data.materials.new(key)
    _setup_eevee_mat(m, "BLEND")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.42

    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 2.4
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 3.8
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    vein_cr = nt.nodes.new("ShaderNodeValToRGB")
    vein_cr.color_ramp.elements[0].position = 0.0
    vein_cr.color_ramp.elements[0].color = (0.22, 0.22, 0.22, 1.0)
    vein_cr.color_ramp.elements[1].position = 0.14
    vein_cr.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(vor.outputs["Distance"], vein_cr.inputs["Fac"])

    add_a = nt.nodes.new("ShaderNodeMath")
    add_a.operation = "ADD"
    nt.links.new(pw.outputs["Value"], add_a.inputs[0])
    nt.links.new(vein_cr.outputs["Color"], add_a.inputs[1])

    map_a = nt.nodes.new("ShaderNodeMapRange")
    map_a.inputs["From Min"].default_value = 0.0
    map_a.inputs["From Max"].default_value = 1.0
    map_a.inputs["To Min"].default_value = center_alpha
    map_a.inputs["To Max"].default_value = rim_alpha
    nt.links.new(add_a.outputs["Value"], map_a.inputs["Value"])

    col_cr = nt.nodes.new("ShaderNodeValToRGB")
    col_cr.color_ramp.elements[0].position = 0.15
    col_cr.color_ramp.elements[0].color = _hex_rgba(col_rim)
    col_cr.color_ramp.elements[1].position = 0.85
    col_cr.color_ramp.elements[1].color = _hex_rgba(col_vein)
    nt.links.new(add_a.outputs["Value"], col_cr.inputs["Fac"])

    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(col_cr.outputs["Color"], em.inputs["Color"])

    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(map_a.outputs["Result"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(em.outputs["Emission"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    # v5: a camera INSIDE the dome used to see the whole inner wall (white/red frame-fill).  Outward normals +
    # backface culling => the dome reads as a shell from outside and vanishes from inside (floor ring/bolts stay).
    m.use_backface_culling = True
    if hasattr(m, "show_transparent_back"):
        m.show_transparent_back = False
    _MAT_CACHE[key] = m
    return m


def _link_ob(name: str, data_obj, parent=None) -> bpy.types.Object:
    ob = bpy.data.objects.new(name, data_obj)
    bpy.context.scene.collection.objects.link(ob)
    if data_obj is not None and hasattr(ob, "visible_shadow"):
        ob.visible_shadow = False
    if parent is not None:
        ob.parent = parent
    return ob


def _vfx_light(name: str, col_hex: str, radius: float = 2.5) -> bpy.types.Object:
    ld = bpy.data.lights.new(name, type="POINT")
    ld.color = _hex_rgba(col_hex)[:3]
    ld.shadow_soft_size = radius
    ld.use_shadow = False
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _key_zero_bounds(ob: bpy.types.Object, f0: int, f1: int) -> None:
    ob.scale = (0.0, 0.0, 0.0)
    ob.keyframe_insert("scale", frame=0)
    if f0 > 1:
        ob.keyframe_insert("scale", frame=f0 - 1)
    ob.scale = (0.0, 0.0, 0.0)
    ob.keyframe_insert("scale", frame=f1 + 1)


def _key_light_pulse(lob: bpy.types.Object, f0: int, f1: int, peak_w: float, pos_fn) -> None:
    lob.data.energy = 0.0
    lob.data.keyframe_insert("energy", frame=0)
    if f0 > 1:
        lob.data.keyframe_insert("energy", frame=f0 - 1)
    span = max(1, f1 - f0)
    for f in range(f0, f1 + 1):
        u = (f - f0) / span
        env = math.sin(math.pi * min(1.0, u / 0.25)) if u < 0.125 else max(0.0, 1.0 - (u - 0.125) / 0.875) ** 1.35
        lob.location = pos_fn(u)
        lob.keyframe_insert("location", frame=f)
        lob.data.energy = peak_w * env
        lob.data.keyframe_insert("energy", frame=f)
    lob.data.energy = 0.0
    lob.data.keyframe_insert("energy", frame=f1 + 1)


# ------------------------------------------------------------------ Geometry Generators


def _crescent_mesh(
    name: str, radius: float, width: float, thickness: float, span_deg: float, mat: bpy.types.Material, segs: int = 28
) -> bpy.types.Mesh:
    """True 3D tapered double-bevel anime sword-wave crescent pointing along +Y."""
    vs, fs = [], []
    half_a = math.radians(span_deg * 0.5)
    for i in range(segs + 1):
        u = i / segs
        ang = -half_a + 2.0 * half_a * u
        taper = math.sin(math.pi * u) ** 0.72
        w_loc = width * taper
        th_loc = thickness * taper
        # +Y is angle 0: x = sin(ang), y = cos(ang)
        sx, cy = math.sin(ang), math.cos(ang)
        r_lead = radius + w_loc * 0.36
        r_mid = radius
        r_trail = max(0.05, radius - w_loc * 0.64)
        vs.extend([
            (sx * r_lead, cy * r_lead, 0.0),               # 0: razor leading edge
            (sx * r_mid, cy * r_mid, th_loc * 0.5),        # 1: top ridge
            (sx * r_trail, cy * r_trail, 0.0),             # 2: trailing feather edge
            (sx * r_mid, cy * r_mid, -th_loc * 0.5),       # 3: bottom ridge
        ])
    for i in range(segs):
        b0, b1 = i * 4, (i + 1) * 4
        for k in range(4):
            k2 = (k + 1) % 4
            fs.append((b0 + k, b1 + k, b1 + k2, b0 + k2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    return me


def _ring_disc_mesh(name: str, r_in: float, r_out: float, z_h: float, mat: bpy.types.Material, segs: int = 40) -> bpy.types.Mesh:
    vs, fs = [], []
    for k in range(segs):
        a = 2.0 * math.pi * k / segs
        c, s = math.cos(a), math.sin(a)
        vs.extend([
            (r_in * c, r_in * s, -z_h * 0.5),
            (r_out * c, r_out * s, -z_h * 0.5),
            (r_out * c, r_out * s, z_h * 0.5),
            (r_in * c, r_in * s, z_h * 0.5),
        ])
    for k in range(segs):
        b0, b1 = k * 4, ((k + 1) % segs) * 4
        for q in range(4):
            q2 = (q + 1) % 4
            fs.append((b0 + q, b1 + q, b1 + q2, b0 + q2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    return me


def _cyl_mesh(
    name: str, r0: float, r1: float, length: float, mat: bpy.types.Material, segs: int = 24, axis: str = "Z"
) -> bpy.types.Mesh:
    vs, fs = [], []
    for ring_i, (rr, zz) in enumerate(((r0, 0.0), (r1, length))):
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            c, s = math.cos(a), math.sin(a)
            if axis == "Y":
                vs.append((rr * c, zz, rr * s))
            else:
                vs.append((rr * c, rr * s, zz))
    for k in range(segs):
        k2 = (k + 1) % segs
        fs.append((k, k2, segs + k2, segs + k))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    return me


def _helix_ribbon_mesh(
    name: str, radius: float, length: float, turns: float, width: float, mat: bpy.types.Material,
    steps: int = 56, axis: str = "Z", phase: float = 0.0
) -> bpy.types.Mesh:
    vs, fs = [], []
    for i in range(steps + 1):
        u = i / steps
        ang = phase + u * turns * 2.0 * math.pi
        taper = math.sin(math.pi * u) ** 0.55
        w = width * max(0.18, taper)
        c, s = math.cos(ang), math.sin(ang)
        pos_along = u * length
        if axis == "Y":
            vs.append((radius * c, pos_along - w * 0.5, radius * s))
            vs.append(((radius + w * 0.65) * c, pos_along + w * 0.5, (radius + w * 0.65) * s))
        else:
            vs.append((radius * c, radius * s, pos_along - w * 0.5))
            vs.append(((radius + w * 0.65) * c, (radius + w * 0.65) * s, pos_along + w * 0.5))
    for i in range(steps):
        b = i * 2
        fs.append((b, b + 1, b + 3, b + 2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    return me


def _hemisphere_mesh(name: str, radius: float, mat: bpy.types.Material, u_segs: int = 32, v_segs: int = 14) -> bpy.types.Mesh:
    vs, fs = [], []
    for iv in range(v_segs + 1):
        phi = (math.pi * 0.5) * (iv / v_segs)
        cp, sp = math.cos(phi), math.sin(phi)
        for iu in range(u_segs):
            th = 2.0 * math.pi * iu / u_segs
            vs.append((radius * cp * math.cos(th), radius * cp * math.sin(th), radius * sp))
    for iv in range(v_segs):
        for iu in range(u_segs):
            iu2 = (iu + 1) % u_segs
            a = iv * u_segs + iu
            b = iv * u_segs + iu2
            c = (iv + 1) * u_segs + iu2
            d = (iv + 1) * u_segs + iu
            fs.append((a, b, c, d))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    return me


def _jagged_bolt_mesh(
    name: str, p0: Vector, p1: Vector, thickness: float, mat: bpy.types.Material, rng: random.Random, steps: int = 9
) -> bpy.types.Mesh:
    pts = [p0]
    d = p1 - p0
    perp1 = Vector((-d.y, d.x, 0.0)).normalized() if math.hypot(d.x, d.y) > 1e-3 else Vector((1, 0, 0))
    perp2 = Vector((0.0, 0.0, 1.0))
    amp = max(0.35, d.length * 0.11)
    for i in range(1, steps):
        u = i / steps
        jitter = (perp1 * rng.uniform(-amp, amp) + perp2 * rng.uniform(-amp * 0.4, amp * 0.7)) * math.sin(math.pi * u)
        pts.append(p0.lerp(p1, u) + jitter)
    pts.append(p1)
    vs, fs = [], []
    for idx, pt in enumerate(pts):
        th = thickness * (1.15 - 0.65 * (idx / len(pts)))
        vs.extend([
            (pt.x - th, pt.y, pt.z),
            (pt.x + th, pt.y, pt.z),
            (pt.x, pt.y, pt.z + th),
            (pt.x, pt.y, pt.z - th),
        ])
    for i in range(len(pts) - 1):
        b0, b1 = i * 4, (i + 1) * 4
        for q, q2 in ((0, 2), (2, 1), (1, 3), (3, 0)):
            fs.append((b0 + q, b1 + q, b1 + q2, b0 + q2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    return me


def _hwandudaedo_sword_mesh(name: str, length: float, mat_blade: bpy.types.Material, mat_hilt: bpy.types.Material) -> bpy.types.Mesh:
    """Full 3.2m native Blender 3D Golden Ring-Pommel Sovereign Greatsword pointing along +Z."""
    vs, fs, mat_idx = [], [], []

    def add_box(cx, cy, cz, sx, sy, sz, m_i):
        b = len(vs)
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        vs.extend([
            (cx - hx, cy - hy, cz - hz), (cx + hx, cy - hy, cz - hz),
            (cx + hx, cy + hy, cz - hz), (cx - hx, cy + hy, cz - hz),
            (cx - hx, cy - hy, cz + hz), (cx + hx, cy - hy, cz + hz),
            (cx + hx, cy + hy, cz + hz), (cx - hx, cy + hy, cz + hz),
        ])
        for fc in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            fs.append(tuple(b + k for k in fc))
            mat_idx.append(m_i)

    # Ring pommel (8-seg octagon ring)
    segs = 8
    r_in, r_out = 0.11, 0.19
    b_r = len(vs)
    for k in range(segs):
        a = 2.0 * math.pi * k / segs
        c, s = math.cos(a), math.sin(a)
        vs.extend([(r_in * c, -0.03, r_in * s), (r_out * c, -0.03, r_out * s),
                   (r_out * c, 0.03, r_out * s), (r_in * c, 0.03, r_in * s)])
    for k in range(segs):
        p0, p1 = b_r + k * 4, b_r + ((k + 1) % segs) * 4
        for q in range(4):
            q2 = (q + 1) % 4
            fs.append((p0 + q, p1 + q, p1 + q2, p0 + q2))
            mat_idx.append(1)

    # Grip + Sovereign winged crossguard
    add_box(0.0, 0.0, 0.45, 0.10, 0.07, 0.56, 1)
    add_box(0.0, 0.0, 0.76, 0.68, 0.11, 0.12, 1)
    # Diamond double-edged blade + razor tip
    b_bl = len(vs)
    z0, z_mid, z_tip = 0.82, length * 0.82, length
    w0, w_mid, th = 0.21, 0.16, 0.055
    vs.extend([
        (-w0, 0.0, z0), (0.0, th, z0), (w0, 0.0, z0), (0.0, -th, z0),
        (-w_mid, 0.0, z_mid), (0.0, th * 0.75, z_mid), (w_mid, 0.0, z_mid), (0.0, -th * 0.75, z_mid),
        (0.0, 0.0, z_tip),
    ])
    for q in range(4):
        q2 = (q + 1) % 4
        fs.append((b_bl + q, b_bl + q2, b_bl + 4 + q2, b_bl + 4 + q))
        mat_idx.append(0)
        fs.append((b_bl + 4 + q, b_bl + 4 + q2, b_bl + 8))
        mat_idx.append(0)

    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat_blade)
    me.materials.append(mat_hilt)
    for poly, mi in zip(me.polygons, mat_idx):
        poly.material_index = mi
    return me


def _vortex_spiral_mesh(name: str, max_radius: float, arms: int, mat: bpy.types.Material) -> bpy.types.Mesh:
    vs, fs = [], []
    steps = 36
    for arm_i in range(arms):
        base_a = 2.0 * math.pi * arm_i / arms
        b_off = len(vs)
        for s_i in range(steps + 1):
            u = s_i / steps
            r = 0.8 + (max_radius - 0.8) * (u ** 0.88)
            ang = base_a + u * 3.4 * math.pi
            w = (0.35 + 1.15 * math.sin(math.pi * u))
            z = 0.06 + 0.35 * (1.0 - u)
            c, s = math.cos(ang), math.sin(ang)
            vs.append(((r - w * 0.5) * c, (r - w * 0.5) * s, z))
            vs.append(((r + w * 0.5) * c, (r + w * 0.5) * s, z * 0.4))
        for s_i in range(steps):
            k = b_off + s_i * 2
            fs.append((k, k + 1, k + 3, k + 2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    return me


# ------------------------------------------------------------------ Master VFX Builder


def _actor_xy_at(frames: list[dict], actor_name: str, frame_1idx: int, fallback=(0.0, 0.0, 0.0)) -> tuple[float, float, float]:
    fi = max(0, min(len(frames) - 1, frame_1idx - 1))
    st = frames[fi].get("actors", {}).get(actor_name)
    if st and "loc" in st:
        loc = st["loc"]
        return float(loc[0]), float(loc[1]), float(loc[2])
    return fallback


def _u_act(frames: list[dict], f: int, t0: float, dur: float, fps: float) -> float:
    fi = max(0, min(len(frames) - 1, f - 1))
    ta = float(frames[fi].get("t_act", (f - 1) / fps)) if frames else (f - 1) / fps
    return max(0.0, min(1.0, (ta - t0) / max(1e-4, dur)))


def build_vfx(data: dict) -> None:
    """Build all `bvfx_*` native Blender 4.0 EEVEE skill effects present in `data['effects']`."""
    fps = float(data["fps"])
    frames = data.get("frames", [])
    n_total = max(1, len(frames))
    rng = random.Random(2602)

    TIER_PALETTE = {
        "mortal": ("#ffffff", "#38bdf8", "#7dd3fc", 3.8, 135.0),
        "crimson": ("#ffe4e6", "#ef4444", "#a855f7", 10.5, 220.0),
        "sovereign": ("#ffffff", "#facc15", "#38bdf8", 15.0, 310.0),
        "heaven_sever": ("#ffffff", "#fde047", "#38bdf8", 35.0, 420.0),
    }

    for idx_e, e in enumerate(data.get("effects", [])):
        kind = str(e.get("kind", ""))
        if not kind.startswith("bvfx_"):
            continue

        t0 = float(e.get("t", 0.0))
        dur = max(0.20, float(e.get("dur", 1.2)))
        f0 = max(1, min(n_total, int(round(t0 * fps)) + 1))
        f1 = max(f0 + 1, min(n_total, int(round((t0 + dur) * fps)) + 1))
        span = max(1, f1 - f0)

        # ---------------------------------------------------------- 1. SLASH WAVE (3.8m -> 35m Sky-Splitting!)
        if kind == "bvfx_slash_wave":
            tier = str(e.get("tier", "mortal"))
            c_core, c_wake, c_spark, def_diam, peak_w = TIER_PALETTE.get(tier, TIER_PALETTE["mortal"])
            diam = float(e.get("width", def_diam))
            rad = diam * 0.5
            frm = e.get("frm", [0.0, 0.0])
            to = e.get("to", [0.0, 4.5])
            z_h = float(e.get("z", 2.1 if tier != "heaven_sever" else 6.2))
            tilt_deg = float(e.get("tilt", 12.0))
            pitch_up = math.radians(-48.0 if tier == "heaven_sever" else 0.0)
            dx, dy = float(to[0]) - float(frm[0]), float(to[1]) - float(frm[1])
            yaw_rad = math.atan2(-dx, dy) if math.hypot(dx, dy) > 1e-4 else 0.0

            root = _link_ob(f"bvfx_slash_{idx_e}", None)
            _key_zero_bounds(root, f0, f1)

            m_core = glow_mat(f"sl_core_{tier}", c_core, strength=6.6 if tier == "heaven_sever" else 5.2, alpha=0.96)
            m_wake = plasma_mat(f"sl_wake_{tier}", c_wake, c_spark, strength=4.6, alpha=0.78, noise_scale=3.8)

            ob_core = _link_ob(
                f"sl_c_{idx_e}",
                _crescent_mesh(f"sl_cm_{idx_e}", rad * 0.96, rad * 0.24, max(0.10, rad * 0.06), 215.0, m_core),
                parent=root,
            )
            ob_wake = _link_ob(
                f"sl_w_{idx_e}",
                _crescent_mesh(f"sl_wm_{idx_e}", rad, rad * 0.58, max(0.22, rad * 0.13), 235.0, m_wake),
                parent=root,
            )
            ob_core.rotation_euler = (pitch_up, math.radians(tilt_deg), 0.0)
            ob_wake.rotation_euler = (pitch_up, math.radians(tilt_deg), 0.0)

            if tier in ("sovereign", "heaven_sever") and e.get("cross", tier == "heaven_sever"):
                ob_x = _link_ob(
                    f"sl_x_{idx_e}",
                    _crescent_mesh(f"sl_xm_{idx_e}", rad * 0.92, rad * 0.44, max(0.18, rad * 0.10), 220.0, m_wake),
                    parent=root,
                )
                ob_x.rotation_euler = (pitch_up * 0.85, math.radians(-tilt_deg - (34.0 if tier == "heaven_sever" else 28.0)), 0.0)

            for f in range(f0, f1 + 1):
                u = _u_act(frames, f, t0, dur, fps)
                eu = 1.0 - (1.0 - u) ** 2.4
                px = float(frm[0]) + dx * eu
                py = float(frm[1]) + dy * eu
                sc = (0.58 + 0.54 * eu) * (1.0 if u < 0.76 else max(0.05, 1.0 - (u - 0.76) / 0.24))
                root.location = (px, py, z_h + u * (4.2 if tier == "heaven_sever" else 0.25))
                root.rotation_euler = (0.0, 0.0, yaw_rad)
                root.scale = (sc, sc, sc)
                root.keyframe_insert("location", frame=f)
                root.keyframe_insert("rotation_euler", frame=f)
                root.keyframe_insert("scale", frame=f)

            # Expanding wet-splash / ground shock ring beneath the slash!
            m_ring = glow_mat(f"sl_ring_{tier}", c_spark, strength=3.4, alpha=0.62)
            ring_ob = _link_ob(
                f"sl_rg_{idx_e}",
                _ring_disc_mesh(f"sl_rgm_{idx_e}", 0.78, 1.0, 0.05, m_ring, segs=36),
            )
            _key_zero_bounds(ring_ob, f0, f1)
            for f in range(f0, f1 + 1):
                u = _u_act(frames, f, t0, dur, fps)
                rs = max(1.6, min(11.0, rad * 0.85)) * (0.28 + 0.92 * (1.0 - (1.0 - u) ** 2.2))
                fade_z = max(0.05, 1.0 - u * 0.85)
                ring_ob.location = (float(frm[0]) + dx * 0.28, float(frm[1]) + dy * 0.28, 0.06)
                ring_ob.scale = (rs, rs, fade_z)
                ring_ob.keyframe_insert("location", frame=f)
                ring_ob.keyframe_insert("scale", frame=f)

            # 12 flying 3D velocity spark streaks!
            m_sp = glow_mat(f"sl_sp_{tier}", c_core, strength=6.0, alpha=0.95)
            sp_me = _cyl_mesh(f"sl_spm_{idx_e}", 0.045, 0.008, 0.85, m_sp, segs=6, axis="Y")
            for si in range(12):
                sob = _link_ob(f"sl_sp_{idx_e}_{si}", sp_me)
                _key_zero_bounds(sob, f0, f1)
                ang_s = yaw_rad + rng.uniform(-0.85, 0.85)
                spd_s = min(9.0, rad) * rng.uniform(0.9, 1.8)
                vz = rng.uniform(0.4, 2.8)
                p_start = Vector((float(frm[0]) + rng.uniform(-0.5, 0.5), float(frm[1]) + rng.uniform(-0.5, 0.5), min(3.5, z_h * 0.8)))
                v_dir = Vector((-math.sin(ang_s) * spd_s, math.cos(ang_s) * spd_s, vz))
                sob.rotation_euler = (math.radians(rng.uniform(-18, 28)), 0.0, ang_s)
                for f in range(f0, f1 + 1):
                    u = _u_act(frames, f, t0, dur, fps)
                    sob.location = p_start + v_dir * (1.0 - (1.0 - u) ** 2)
                    sc_s = max(0.02, (1.0 - u) * min(2.0, 0.7 + rad * 0.12))
                    sob.scale = (sc_s, sc_s * 1.4, sc_s)
                    sob.keyframe_insert("location", frame=f)
                    sob.keyframe_insert("scale", frame=f)

            lob = _vfx_light(f"sl_lt_{idx_e}", c_wake, radius=max(1.8, min(6.0, rad * 0.4)))
            _key_light_pulse(
                lob, f0, f1, peak_w,
                lambda u, x0=float(frm[0]), y0=float(frm[1]), ddx=dx, ddy=dy, zh=z_h: (x0 + ddx * u, y0 + ddy * u, zh + 0.6),
            )

        # ---------------------------------------------------------- 2. 18m SSS SOLAR JUDGMENT + 14m TRIPLE RUNE CIRCLE
        elif kind == "bvfx_solar_judgment":
            cx, cy, cz = [float(v) for v in (list(e.get("pos", [0.0, 0.0, 0.0])) + [0.0])[:3]]
            height_m = float(e.get("height", 18.0))
            circle_d = float(e.get("diameter", 14.0))
            crad = circle_d * 0.5

            root = _link_ob(f"bvfx_solar_{idx_e}", None)
            root.location = (cx, cy, cz)
            _key_zero_bounds(root, f0, f1)

            m_gold_core = glow_mat("sol_core", "#fffbeb", strength=5.8, alpha=0.95)
            m_gold_pl = plasma_mat("sol_pl", "#fde047", "#d97706", strength=4.2, alpha=0.68, noise_scale=3.2)
            m_gold_rune = glow_mat("sol_rune", "#facc15", strength=4.4, alpha=0.86)

            # 18m Celestial Spear Core + Swirling Solar Sheath + Twin Spiraling Helices
            spear_core = _link_ob(f"sol_sc_{idx_e}", _cyl_mesh(f"sol_scm_{idx_e}", 0.36, 0.20, height_m, m_gold_core, 20), root)
            spear_outer = _link_ob(f"sol_so_{idx_e}", _cyl_mesh(f"sol_som_{idx_e}", 1.10, 0.74, height_m, m_gold_pl, 24), root)
            for h_i in range(2):
                hx = _link_ob(
                    f"sol_hx_{idx_e}_{h_i}",
                    _helix_ribbon_mesh(f"sol_hxm_{idx_e}_{h_i}", 1.42, height_m * 0.92, 3.2, 0.38, m_gold_rune, phase=h_i * math.pi),
                    root,
                )
                for f in range(f0, f1 + 1):
                    u = _u_act(frames, f, t0, dur, fps)
                    hx.rotation_euler = (0.0, 0.0, u * math.radians(420.0))
                    hx.keyframe_insert("rotation_euler", frame=f)

            # 14m Triple-Ring Counter-Rotating Rune Circle on Floor
            rings = []
            for ri, (r_a, r_b, spd_deg) in enumerate(((0.94, 1.00, 140.0), (0.66, 0.72, -200.0), (0.36, 0.41, 260.0))):
                rob = _link_ob(
                    f"sol_rg_{idx_e}_{ri}",
                    _ring_disc_mesh(f"sol_rgm_{idx_e}_{ri}", crad * r_a, crad * r_b, 0.06, m_gold_rune, segs=48),
                    root,
                )
                rob.location = (0.0, 0.0, 0.06 + ri * 0.02)
                rings.append((rob, spd_deg))
            # 6 Inscribed Hexagram Rune Spokes
            spoke_me = _cyl_mesh(f"sol_spk_{idx_e}", 0.06, 0.06, crad * 1.88, m_gold_rune, segs=6, axis="Y")
            for si in range(6):
                sp_ob = _link_ob(f"sol_sp_{idx_e}_{si}", spoke_me, rings[1][0])
                ang = math.pi * si / 6.0
                sp_ob.location = (math.sin(ang) * crad * 0.94, -math.cos(ang) * crad * 0.94, 0.02)
                sp_ob.rotation_euler = (0.0, 0.0, ang)

            # 8 Volumetric Solar Bloom Rays around the 14m Arena
            ray_me = _cyl_mesh(f"sol_ray_{idx_e}", 0.20, 0.03, 8.5, plasma_mat("sol_ray_m", "#fef08a", "#f59e0b", 3.2, 0.44), 10)
            for bi in range(8):
                ang_b = 2.0 * math.pi * bi / 8.0
                rb = crad * 0.78
                bob = _link_ob(f"sol_b_{idx_e}_{bi}", ray_me, root)
                bob.location = (math.cos(ang_b) * rb, math.sin(ang_b) * rb, 0.0)

            for f in range(f0, f1 + 1):
                u = _u_act(frames, f, t0, dur, fps)
                u_lin = (f - f0) / span
                grow_xy = min(1.0, u / 0.16) * (1.0 if u_lin < 0.80 else max(0.05, 1.0 - (u_lin - 0.80) / 0.20))
                pulse = 1.0 + 0.08 * math.sin(u * math.pi * 8.0)
                root.scale = (grow_xy, grow_xy, min(1.0, 0.25 + u / 0.12))
                root.keyframe_insert("scale", frame=f)
                spear_outer.scale = (pulse, pulse, 1.0)
                spear_outer.rotation_euler = (0.0, 0.0, -u * math.radians(300.0))
                spear_outer.keyframe_insert("scale", frame=f)
                spear_outer.keyframe_insert("rotation_euler", frame=f)
                spear_core.scale = (1.0, 1.0, 1.0)
                for rob, spd_d in rings:
                    rob.rotation_euler = (0.0, 0.0, math.radians(u * spd_d))
                    rob.keyframe_insert("rotation_euler", frame=f)

            lob = _vfx_light(f"sol_lt_{idx_e}", "#fde047", radius=4.5)
            _key_light_pulse(lob, f0, f1, 320.0, lambda _u, x=cx, y=cy, z=cz: (x, y, z + 4.8))

        # ---------------------------------------------------------- 3. 28m MYTH-RANK CRIMSON SEVERANCE FRESNEL DOME + RED LIGHTNING
        elif kind == "bvfx_severance_dome":
            cx, cy, cz = [float(v) for v in (list(e.get("pos", [0.0, -3.0, 0.0])) + [0.0])[:3]]
            max_diam = float(e.get("diameter", 28.0))
            max_r = max_diam * 0.5

            root = _link_ob(f"bvfx_dome_{idx_e}", None)
            root.location = (cx, cy, cz)
            _key_zero_bounds(root, f0, f1)

            m_dome = fresnel_dome_mat("sev_dome", "#dc2626", "#fca5a5", strength=3.8, center_alpha=0.03, rim_alpha=0.72)
            m_bolt = glow_mat("sev_bolt", "#fecdd3", strength=6.2, alpha=0.95)
            m_ring = plasma_mat("sev_ring", "#f43f5e", "#7e22ce", strength=4.6, alpha=0.78, noise_scale=5.0)

            dome_ob = _link_ob(f"sev_dm_{idx_e}", _hemisphere_mesh(f"sev_dmm_{idx_e}", 1.0, m_dome), root)
            floor_ring = _link_ob(f"sev_fr_{idx_e}", _ring_disc_mesh(f"sev_frm_{idx_e}", 0.93, 1.0, 0.08, m_ring, 48), root)
            floor_ring.location = (0.0, 0.0, 0.06)

            # 3 Helical Orbit Rings around the Monarch Core
            hel_rings = []
            for hi, tilt in enumerate(((26.0, 14.0), (-28.0, 18.0), (10.0, -32.0))):
                hob = _link_ob(f"sev_hr_{idx_e}_{hi}", _ring_disc_mesh(f"sev_hrm_{idx_e}_{hi}", 0.30, 0.34, 0.05, m_ring, 40), root)
                hob.location = (0.0, 0.0, 0.22)
                hob.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), 0.0)
                hel_rings.append(hob)

            # 12 Jagged 3D Red Lightning Arcs Chaining Across the Dome & Bridge
            for bi in range(12):
                ang = 2.0 * math.pi * bi / 12.0 + rng.uniform(-0.18, 0.18)
                p0 = Vector((math.cos(ang) * 0.12, math.sin(ang) * 0.12, 0.25))
                p1 = Vector((math.cos(ang) * 0.98, math.sin(ang) * 0.98, rng.uniform(0.03, 0.45)))
                b_me = _jagged_bolt_mesh(f"sev_blm_{idx_e}_{bi}", p0, p1, 0.018, m_bolt, rng)
                _link_ob(f"sev_bl_{idx_e}_{bi}", b_me, root)

            for f in range(f0, f1 + 1):
                u = _u_act(frames, f, t0, dur, fps)
                u_lin = (f - f0) / span
                exp_u = 1.0 - (1.0 - min(1.0, u / 0.42)) ** 2.6
                fade = 1.0 if u_lin < 0.78 else max(0.05, 1.0 - (u_lin - 0.78) / 0.22)
                r_now = (1.6 + (max_r - 1.6) * exp_u) * fade
                root.scale = (r_now, r_now, r_now * 0.78)
                root.rotation_euler = (0.0, 0.0, math.radians(u * 65.0))
                root.keyframe_insert("scale", frame=f)
                root.keyframe_insert("rotation_euler", frame=f)
                dome_ob.scale = (1.0, 1.0, 1.0)
                for hi, hob in enumerate(hel_rings):
                    hob.rotation_euler[2] = math.radians(u * (280.0 if hi % 2 == 0 else -320.0))
                    hob.keyframe_insert("rotation_euler", frame=f)

            lob = _vfx_light(f"sev_lt_{idx_e}", "#ef4444", radius=5.0)
            _key_light_pulse(lob, f0, f1, 310.0, lambda _u, x=cx, y=cy, z=cz: (x, y, z + 3.8))

        # ---------------------------------------------------------- 4. 24m SWIRLING PLASMA CALAMITY BEAM + HELICAL RINGS
        elif kind == "bvfx_calamity_beam":
            frm = [float(v) for v in (list(e.get("frm", [0.0, -4.4, 2.4])) + [2.4])[:3]]
            to = [float(v) for v in (list(e.get("to", [0.0, 8.5, 2.2])) + [2.2])[:3]]
            p0, p1 = Vector(frm), Vector(to)
            d_vec = p1 - p0
            length_m = max(4.5, float(e.get("length", d_vec.length)))
            dir_n = d_vec.normalized() if d_vec.length > 1e-4 else Vector((0.0, 1.0, 0.0))
            beam_w = float(e.get("width", 2.8))

            root = _link_ob(f"bvfx_beam_{idx_e}", None)
            root.rotation_mode = "QUATERNION"
            root.location = p0
            root.rotation_quaternion = dir_n.to_track_quat("Y", "Z")
            _key_zero_bounds(root, f0, f1)

            col_a = str(e.get("core_color", "#ffe4e6"))
            col_b = str(e.get("outer_color", "#ef4444"))
            col_c = str(e.get("accent_color", "#a855f7"))
            m_core = glow_mat("bm_core", col_a, strength=6.8, alpha=0.96)
            m_shell = plasma_mat("bm_shell", col_b, col_c, strength=4.8, alpha=0.72, noise_scale=3.8)
            m_helix = glow_mat("bm_hx", col_b, strength=5.4, alpha=0.88)

            _link_ob(f"bm_c_{idx_e}", _cyl_mesh(f"bm_cm_{idx_e}", beam_w * 0.16, beam_w * 0.20, length_m, m_core, 18, axis="Y"), root)
            sh_ob = _link_ob(f"bm_s_{idx_e}", _cyl_mesh(f"bm_sm_{idx_e}", beam_w * 0.42, beam_w * 0.50, length_m, m_shell, 24, axis="Y"), root)
            hx_obs = []
            for hi in range(2):
                ho = _link_ob(
                    f"bm_hx_{idx_e}_{hi}",
                    _helix_ribbon_mesh(f"bm_hxm_{idx_e}_{hi}", beam_w * 0.56, length_m, 4.0, 0.36, m_helix, axis="Y", phase=hi * math.pi),
                    root,
                )
                hx_obs.append(ho)

            # 6 Rushing Shockwave Torus Rings Racing Along the Beam!
            r_me = _ring_disc_mesh(f"bm_rgm_{idx_e}", beam_w * 0.60, beam_w * 0.76, 0.10, m_helix, segs=32)
            rush_rings = []
            for ri in range(6):
                ro = _link_ob(f"bm_rg_{idx_e}_{ri}", r_me, root)
                ro.rotation_euler = (math.radians(90.0), 0.0, 0.0)
                rush_rings.append(ro)

            # Impact Blast Hemisphere at Beam End
            imp_ob = _link_ob(
                f"bm_imp_{idx_e}",
                _hemisphere_mesh(f"bm_impm_{idx_e}", beam_w * 0.78, fresnel_dome_mat("bm_imp_m", col_b, col_a, 5.6, 0.12, 0.88)),
                root,
            )
            imp_ob.location = (0.0, min(length_m, max(3.0, d_vec.length)), 0.0)
            imp_ob.rotation_euler = (math.radians(-90.0), 0.0, 0.0)

            for f in range(f0, f1 + 1):
                u = _u_act(frames, f, t0, dur, fps)
                u_lin = (f - f0) / span
                open_w = min(1.0, u / 0.12) * (1.0 if u_lin < 0.80 else max(0.05, 1.0 - (u_lin - 0.80) / 0.20))
                reach_y = min(1.0, u / 0.15)
                pulse = 1.0 + 0.10 * math.sin(u * math.pi * 14.0)
                root.scale = (open_w * pulse, reach_y, open_w * pulse)
                root.keyframe_insert("scale", frame=f)
                sh_ob.rotation_euler = (0.0, math.radians(u * 480.0), 0.0)
                sh_ob.keyframe_insert("rotation_euler", frame=f)
                for hi, ho in enumerate(hx_obs):
                    ho.rotation_euler = (0.0, math.radians(u * (560.0 if hi == 0 else -560.0)), 0.0)
                    ho.keyframe_insert("rotation_euler", frame=f)
                for ri, ro in enumerate(rush_rings):
                    prog = ((u * 2.4 + ri / 6.0) % 1.0)
                    ro.location = (0.0, prog * length_m * 0.95, 0.0)
                    rsc = 0.7 + 0.65 * prog
                    ro.scale = (rsc, rsc, 1.0)
                    ro.keyframe_insert("location", frame=f)
                    ro.keyframe_insert("scale", frame=f)

            lob = _vfx_light(f"bm_lt_{idx_e}", col_b, radius=4.0)
            _key_light_pulse(lob, f0, f1, 340.0, lambda u, a=p0, b=p1: tuple(a.lerp(b, min(1.0, u * 1.4))))

        # ---------------------------------------------------------- 5. 16 ORBITING 3.8m GOLDEN SWORDS CROWN + 22m GOLDEN-AZURE VORTEX
        elif kind == "bvfx_sovereign_halo":
            actor_nm = e.get("actor")
            pos_def = tuple(float(v) for v in (list(e.get("pos", [0.0, 0.0, 0.0])) + [0.0])[:3])
            n_swords = int(e.get("swords", 16))
            vortex_d = float(e.get("vortex_diameter", 22.0))
            halo_r = float(e.get("halo_radius", 3.6))

            root = _link_ob(f"bvfx_halo_{idx_e}", None)
            _key_zero_bounds(root, f0, f1)

            m_blade = glow_mat("sov_blade", "#fef08a", strength=6.4, alpha=0.98)
            m_hilt = glow_mat("sov_hilt", "#f59e0b", strength=4.2, alpha=0.98)
            m_vortex_g = plasma_mat("sov_vg", "#fde047", "#38bdf8", strength=4.8, alpha=0.74, noise_scale=3.0)
            m_vortex_b = plasma_mat("sov_vb", "#38bdf8", "#1d4ed8", strength=4.2, alpha=0.66, noise_scale=3.8)

            # 22m Swirling Golden-Azure Ground Vortex
            vort_g = _link_ob(f"sov_vg_{idx_e}", _vortex_spiral_mesh(f"sov_vgm_{idx_e}", vortex_d * 0.5, 4, m_vortex_g), root)
            vort_b = _link_ob(f"sov_vb_{idx_e}", _vortex_spiral_mesh(f"sov_vbm_{idx_e}", vortex_d * 0.46, 4, m_vortex_b), root)
            vort_b.rotation_euler = (0.0, 0.0, math.radians(45.0))

            # Upright Celestial Sovereign Halo Crown of 16 Full-Size 3.8m 3D Golden Greatswords (Exact Panel 4 Match!)
            halo_yaw_grp = _link_ob(f"sov_hyaw_{idx_e}", None, root)
            halo_spin_grp = _link_ob(f"sov_hgrp_{idx_e}", None, halo_yaw_grp)
            sw_me = _hwandudaedo_sword_mesh(f"sov_swm_{idx_e}", 3.75, m_blade, m_hilt)
            for si in range(n_swords):
                # Fan in an iconic 250-deg upright mandala arch (-25 deg .. +205 deg) in local X-Z behind shoulders!
                frac = si / max(1, n_swords - 1)
                ang = math.radians(-25.0 + 230.0 * frac)
                sob = _link_ob(f"sov_sw_{idx_e}_{si}", sw_me, halo_spin_grp)
                r_ring = halo_r * (1.06 if si % 2 == 0 else 0.90)
                lx = math.cos(ang) * r_ring
                lz = math.sin(ang) * r_ring * 0.82
                ly = -0.75 - (0.30 if si % 2 == 1 else 0.0)
                sob.location = (lx, ly, lz)
                # Point blade radially outward in X-Z plane (+ slight forward fan) so every broad blade silhouette shines!
                out_dir = Vector((math.cos(ang), 0.14, math.sin(ang) * 0.85)).normalized()
                sob.rotation_mode = "QUATERNION"
                sob.rotation_quaternion = out_dir.to_track_quat("Z", "Y")
                sob.scale = (1.35, 1.35, 1.05)

            for f in range(f0, f1 + 1):
                u = _u_act(frames, f, t0, dur, fps)
                u_lin = (f - f0) / span
                fi = max(0, min(len(frames) - 1, f - 1))
                st = frames[fi].get("actors", {}).get(actor_nm) if actor_nm else None
                if st and "loc" in st:
                    ax, ay, az = float(st["loc"][0]), float(st["loc"][1]), float(st["loc"][2])
                    ayaw = float(st.get("yaw", 0.0))
                else:
                    ax, ay, az, ayaw = pos_def[0], pos_def[1], pos_def[2], 0.0

                grow = min(1.0, u / 0.16) * (1.0 if u_lin < 0.90 else max(0.1, 1.0 - (u_lin - 0.90) / 0.10))
                root.location = (ax, ay, 0.0)
                root.scale = (grow, grow, grow)
                root.keyframe_insert("location", frame=f)
                root.keyframe_insert("scale", frame=f)

                vort_g.rotation_euler = (0.0, 0.0, math.radians(u * 260.0))
                vort_b.rotation_euler = (0.0, 0.0, math.radians(45.0 + u * 320.0))
                vort_g.keyframe_insert("rotation_euler", frame=f)
                vort_b.keyframe_insert("rotation_euler", frame=f)

                # Keep upright 16-sword crown centered behind actor's shoulders & rocking/spinning majestically!
                halo_yaw_grp.location = (0.0, 0.0, az + 2.85 + 0.20 * math.sin(u * math.pi * 4.0))
                halo_yaw_grp.rotation_euler = (0.0, 0.0, ayaw)
                halo_yaw_grp.keyframe_insert("location", frame=f)
                halo_yaw_grp.keyframe_insert("rotation_euler", frame=f)

                halo_spin_grp.rotation_euler = (math.radians(-14.0), math.radians(16.0 * math.sin(u * math.pi * 3.0)), 0.0)
                halo_spin_grp.keyframe_insert("rotation_euler", frame=f)

            lob = _vfx_light(f"sov_lt_{idx_e}", "#fde047", radius=4.5)
            _key_light_pulse(
                lob, f0, f1, 290.0,
                lambda u, nm=actor_nm, pd=pos_def: (
                    (_actor_xy_at(frames, nm, f0 + int(u * span), pd)[0],
                     _actor_xy_at(frames, nm, f0 + int(u * span), pd)[1],
                     _actor_xy_at(frames, nm, f0 + int(u * span), pd)[2] + 3.8)
                    if nm else (pd[0], pd[1], pd[2] + 3.8)
                ),
            )

        # ---------------------------------------------------------- 6. TRANSLUCENT 3D [SYSTEM] HOLOGRAM PANEL
        elif kind == "bvfx_system_holo":
            cx, cy, cz = [float(v) for v in (list(e.get("pos", [0.0, 0.0, 2.5])) + [2.5])[:3]]
            yaw_deg = float(e.get("yaw", 0.0))
            mode = str(e.get("mode", "blue"))
            c_glass, c_neon = {
                "blue": ("#0c4a6e", "#38bdf8"),
                "gold": ("#422006", "#fde047"),
                "red": ("#450a0a", "#ef4444"),
            }.get(mode, ("#0c4a6e", "#38bdf8"))
            w_p = float(e.get("width", 3.3))
            h_p = float(e.get("height", 1.95))

            root = _link_ob(f"bvfx_holo_{idx_e}", None)
            root.location = (cx, cy, cz)
            root.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
            _key_zero_bounds(root, f0, f1)

            m_glass = glow_mat(f"holo_gl_{mode}", c_glass, strength=1.2, alpha=0.42)
            m_neon = glow_mat(f"holo_ne_{mode}", c_neon, strength=5.4, alpha=0.94)

            def _panel_box(nm, lx, ly, lz, sx, sy, sz, mt):
                me = bpy.data.meshes.new(nm)
                hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
                v = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
                     (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
                fc = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
                me.from_pydata(v, [], fc)
                me.materials.append(mt)
                o = _link_ob(nm, me, root)
                o.location = (lx, ly, lz)
                return o

            _panel_box(f"hl_bg_{idx_e}", 0.0, 0.0, 0.0, w_p, 0.04, h_p, m_glass)
            _panel_box(f"hl_top_{idx_e}", 0.0, 0.02, h_p * 0.5, w_p + 0.12, 0.06, 0.09, m_neon)
            _panel_box(f"hl_bot_{idx_e}", 0.0, 0.02, -h_p * 0.5, w_p + 0.12, 0.06, 0.09, m_neon)
            _panel_box(f"hl_l_{idx_e}", -w_p * 0.5, 0.02, 0.0, 0.08, 0.06, h_p, m_neon)
            _panel_box(f"hl_r_{idx_e}", w_p * 0.5, 0.02, 0.0, 0.08, 0.06, h_p, m_neon)
            # Glowing HUD data bars inside translucent window
            for bi, (zw, bw_f) in enumerate(((0.24, 0.72), (-0.02, 0.84), (-0.26, 0.58))):
                _panel_box(f"hl_ln_{idx_e}_{bi}", 0.0, 0.03, h_p * zw, w_p * bw_f, 0.03, 0.09, m_neon)

            for f in range(f0, f1 + 1):
                u = (f - f0) / span
                sx = min(1.0, u / 0.10) * (1.0 if u < 0.88 else max(0.05, 1.0 - (u - 0.88) / 0.12))
                sz = (1.12 * math.sin(math.pi * 0.5 * min(1.0, u / 0.14))) if u < 0.14 else (1.0 * sx)
                root.scale = (sx, 1.0, sz)
                root.location = (cx, cy, cz + 0.06 * math.sin(u * math.pi * 4.0))
                root.keyframe_insert("scale", frame=f)
                root.keyframe_insert("location", frame=f)

        # ---------------------------------------------------------- 7. SAKUGA CLASH SPARK BURST + SHOCK TORUS
        elif kind == "bvfx_clash_burst":
            cx, cy, cz = [float(v) for v in (list(e.get("pos", [0.0, 0.0, 2.5])) + [2.5])[:3]]
            rad = float(e.get("radius", 3.4))
            col_c = str(e.get("color", "#fef08a"))

            m_sp = glow_mat(f"cl_sp_{col_c}", "#ffffff", strength=7.5, alpha=0.97)
            m_rg = glow_mat(f"cl_rg_{col_c}", col_c, strength=5.5, alpha=0.80)
            sp_me = _cyl_mesh(f"cl_spm_{idx_e}", 0.055, 0.008, 1.05, m_sp, segs=6, axis="Y")

            for si in range(18):
                sob = _link_ob(f"cl_s_{idx_e}_{si}", sp_me)
                sob.rotation_mode = "QUATERNION"
                _key_zero_bounds(sob, f0, f1)
                th = 2.0 * math.pi * si / 18.0 + rng.uniform(-0.15, 0.15)
                ph = rng.uniform(-0.55, 0.75)
                d_v = Vector((math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph), math.sin(ph))).normalized()
                sob.rotation_quaternion = d_v.to_track_quat("Y", "Z")
                dist_s = rad * rng.uniform(0.65, 1.25)
                p_base = Vector((cx, cy, cz))
                for f in range(f0, f1 + 1):
                    u = _u_act(frames, f, t0, dur, fps)
                    sob.location = p_base + d_v * (dist_s * (1.0 - (1.0 - u) ** 2.6))
                    sc = max(0.03, (1.0 - u) * (0.75 + rad * 0.16))
                    sob.scale = (sc, sc * 1.45, sc)
                    sob.keyframe_insert("location", frame=f)
                    sob.keyframe_insert("scale", frame=f)

            rob = _link_ob(f"cl_rg_{idx_e}", _ring_disc_mesh(f"cl_rgm_{idx_e}", 0.84, 1.0, 0.06, m_rg, 32))
            rob.location = (cx, cy, cz)
            rob.rotation_euler = (math.radians(68.0), math.radians(rng.uniform(-25, 25)), 0.0)
            _key_zero_bounds(rob, f0, f1)
            for f in range(f0, f1 + 1):
                u = _u_act(frames, f, t0, dur, fps)
                rs = rad * (0.25 + 0.95 * (1.0 - (1.0 - u) ** 2.4))
                rob.scale = (rs, rs, max(0.05, 1.0 - u))
                rob.keyframe_insert("scale", frame=f)

            lob = _vfx_light(f"cl_lt_{idx_e}", col_c, radius=2.2)
            _key_light_pulse(lob, f0, f1, 190.0, lambda _u, x=cx, y=cy, z=cz: (x, y, z))

        # ---------------------------------------------------------- 8. RANK-SCALED CHARACTER AURA PILLAR (4m..12m)
        elif kind == "bvfx_aura_pillar":
            actor_nm = e.get("actor")
            pos_def = tuple(float(v) for v in (list(e.get("pos", [0.0, 0.0, 0.0])) + [0.0])[:3])
            h_m = float(e.get("height", 6.5))
            r_m = float(e.get("radius", 2.2))
            col_main = str(e.get("color", "#fde047"))
            col_sub = str(e.get("sub_color", "#38bdf8"))

            root = _link_ob(f"bvfx_aura_{idx_e}", None)
            _key_zero_bounds(root, f0, f1)
            m_aur = plasma_mat(f"aur_{col_main}", col_main, col_sub, strength=4.8, alpha=0.66, noise_scale=4.2)
            m_rng = glow_mat(f"aur_rg_{col_main}", col_main, strength=4.5, alpha=0.84)

            for hi in range(3):
                ho = _link_ob(
                    f"aur_hx_{idx_e}_{hi}",
                    _helix_ribbon_mesh(f"aur_hxm_{idx_e}_{hi}", r_m * (0.72 + 0.16 * hi), h_m, 2.2, 0.42, m_aur, phase=hi * 2.094),
                    root,
                )
                for f in range(f0, f1 + 1):
                    u = _u_act(frames, f, t0, dur, fps)
                    ho.rotation_euler = (0.0, 0.0, math.radians(u * (320.0 if hi % 2 == 0 else -280.0)))
                    ho.keyframe_insert("rotation_euler", frame=f)

            rg = _link_ob(f"aur_rg_{idx_e}", _ring_disc_mesh(f"aur_rgm_{idx_e}", r_m * 1.15, r_m * 1.32, 0.06, m_rng, 36), root)
            rg.location = (0.0, 0.0, 0.06)

            for f in range(f0, f1 + 1):
                u = _u_act(frames, f, t0, dur, fps)
                u_lin = (f - f0) / span
                ax, ay, az = _actor_xy_at(frames, actor_nm, f, pos_def) if actor_nm else pos_def
                env = min(1.0, u / 0.15) * (1.0 if u_lin < 0.85 else max(0.08, 1.0 - (u_lin - 0.85) / 0.15))
                pl = 1.0 + 0.07 * math.sin(u * math.pi * 10.0)
                root.location = (ax, ay, max(0.0, az))
                root.scale = (env * pl, env * pl, env)
                root.keyframe_insert("location", frame=f)
                root.keyframe_insert("scale", frame=f)

        # ---------------------------------------------------------- 9. JJK BLACK-FLASH SPATIAL DISTORTION + CRIMSON LIGHTNING
        elif kind == "bvfx_black_flash":
            cx, cy, cz = [float(v) for v in (list(e.get("pos", [0.0, 0.0, 2.6])) + [2.6])[:3]]
            rad = float(e.get("radius", 3.6))
            col_rim = str(e.get("color", "#ff1e42"))

            root = _link_ob(f"bvfx_bf_{idx_e}", None)
            root.location = (cx, cy, cz)
            _key_zero_bounds(root, f0, f1)

            # Pitch-black inner spatial distortion sphere
            m_core = glow_mat(f"bf_core_{idx_e}", "#09090d", strength=0.05, alpha=0.98)
            m_rim = fresnel_dome_mat(f"bf_rim_{col_rim}", col_rim, "#ffffff", strength=4.2, center_alpha=0.05, rim_alpha=0.78)
            m_bolt = glow_mat(f"bf_bolt_{col_rim}", col_rim, strength=4.6, alpha=0.98)
            m_blk = glow_mat(f"bf_blk_{idx_e}", "#0b0910", strength=0.1, alpha=0.96)

            core_me = bpy.data.meshes.new(f"bf_corem_{idx_e}")
            import bmesh as _bm
            bm = _bm.new()
            _bm.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=rad * 0.24)
            bm.to_mesh(core_me)
            bm.free()
            core_me.materials.append(m_core)
            core_ob = _link_ob(f"bf_core_{idx_e}", core_me, root)

            rim_me = bpy.data.meshes.new(f"bf_rimm_{idx_e}")
            bm = _bm.new()
            _bm.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=rad * 0.34)
            bm.to_mesh(rim_me)
            bm.free()
            rim_me.materials.append(m_rim)
            rim_ob = _link_ob(f"bf_rim_{idx_e}", rim_me, root)

            # 10 jagged 3D crimson-black lightning bolts radiating outward
            bolts = []
            for bi in range(10):
                th = 2.0 * math.pi * bi / 10.0 + rng.uniform(-0.22, 0.22)
                ph = rng.uniform(-0.42, 0.68)
                d_v = Vector((math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph), math.sin(ph))).normalized()
                b_mat = m_bolt if bi % 3 != 0 else m_blk
                b_me = _jagged_bolt_mesh(
                    f"bf_bm_{idx_e}_{bi}", d_v * (rad * 0.16), d_v * (rad * rng.uniform(1.10, 1.55)),
                    0.11 if bi % 3 != 0 else 0.14, b_mat, rng, steps=9,
                )
                bolts.append(_link_ob(f"bf_b_{idx_e}_{bi}", b_me, root))

            # Expanding shock torus ring
            rg_ob = _link_ob(f"bf_rg_{idx_e}", _ring_disc_mesh(f"bf_rgm_{idx_e}", 0.78, 1.0, 0.08, m_bolt, 36), root)
            rg_ob.rotation_euler = (math.radians(76.0), math.radians(rng.uniform(-22, 22)), 0.0)

            for f in range(f0, f1 + 1):
                u = _u_act(frames, f, t0, dur, fps)
                env = min(1.0, u / 0.12) * max(0.0, 1.0 - max(0.0, u - 0.15) / 0.85) ** 0.75
                sc = max(0.04, env)
                root.scale = (sc, sc, sc)
                root.keyframe_insert("scale", frame=f)
                rs = rad * (0.28 + 1.05 * (1.0 - (1.0 - u) ** 2.2))
                rg_ob.scale = (rs, rs, max(0.08, 1.0 - u))
                rg_ob.keyframe_insert("scale", frame=f)
                core_ob.scale = (1.0 + 0.18 * math.sin(u * 28.0),) * 3
                core_ob.keyframe_insert("scale", frame=f)
                rim_ob.scale = (1.0 + 0.28 * u,) * 3
                rim_ob.keyframe_insert("scale", frame=f)
                for bi, bob in enumerate(bolts):
                    bs = 0.65 + 0.75 * u
                    bob.rotation_euler = (0.0, 0.0, math.radians((u * 90.0) * (1 if bi % 2 == 0 else -1)))
                    bob.scale = (bs, bs, bs)
                    bob.keyframe_insert("rotation_euler", frame=f)
                    bob.keyframe_insert("scale", frame=f)

            lob = _vfx_light(f"bf_lt_{idx_e}", col_rim, radius=3.0)
            _key_light_pulse(lob, f0, f1, 220.0, lambda _u, x=cx, y=cy, z=cz: (x, y, z))

        # ---------------------------------------------------------- 10. JJK HOLLOW FRESNEL CURSED AURA (r <= 1.25)
        elif kind == "bvfx_cursed_aura":
            actor_nm = e.get("actor")
            pos_def = tuple(float(v) for v in (list(e.get("pos", [0.0, 0.0, 0.0])) + [0.0])[:3])
            h_m = min(3.5, float(e.get("height", 3.5)))
            r_m = min(1.25, float(e.get("radius", 1.15)))
            col_main = str(e.get("color", "#38bdf8"))
            col_sub = str(e.get("sub_color", "#6366f1"))

            root = _link_ob(f"bvfx_ca_{idx_e}", None)
            _key_zero_bounds(root, f0, f1)
            m_shell = fresnel_dome_mat(f"ca_sh_{col_main}", col_main, col_sub, strength=2.2, center_alpha=0.0, rim_alpha=0.38)
            m_hx = plasma_mat(f"ca_hx_{col_main}", col_main, col_sub, strength=2.8, alpha=0.42, noise_scale=4.8)
            m_rng = glow_mat(f"ca_rg_{col_main}", col_main, strength=2.8, alpha=0.75)

            _link_ob(f"ca_sh_{idx_e}", _cyl_mesh(f"ca_shm_{idx_e}", r_m, r_m * 0.72, h_m, m_shell, segs=24, axis="Z"), root)
            helices = []
            for hi in range(2):
                ho = _link_ob(
                    f"ca_hx_{idx_e}_{hi}",
                    _helix_ribbon_mesh(f"ca_hxm_{idx_e}_{hi}", r_m * (0.82 + 0.16 * hi), h_m, 1.8, 0.28, m_hx, phase=hi * math.pi),
                    root,
                )
                helices.append(ho)
            rg = _link_ob(f"ca_rg_{idx_e}", _ring_disc_mesh(f"ca_rgm_{idx_e}", r_m * 1.05, r_m * 1.24, 0.05, m_rng, 32), root)
            rg.location = (0.0, 0.0, 0.06)

            for f in range(f0, f1 + 1):
                u = _u_act(frames, f, t0, dur, fps)
                u_lin = (f - f0) / span
                ax, ay, az = _actor_xy_at(frames, actor_nm, f, pos_def) if actor_nm else pos_def
                env = min(1.0, u / 0.14) * (1.0 if u_lin < 0.86 else max(0.06, 1.0 - (u_lin - 0.86) / 0.14))
                pl = 1.0 + 0.06 * math.sin(u * math.pi * 10.0)
                root.location = (ax, ay, max(0.0, az))
                root.scale = (env * pl, env * pl, env)
                root.keyframe_insert("location", frame=f)
                root.keyframe_insert("scale", frame=f)
                for hi, ho in enumerate(helices):
                    ho.rotation_euler = (0.0, 0.0, math.radians(u * (340.0 if hi == 0 else -300.0)))
                    ho.keyframe_insert("rotation_euler", frame=f)

        # ---------------------------------------------------------- 11. JJK DOMAIN EXPANSION BARRIER HEMISPHERE
        elif kind == "bvfx_domain_barrier":
            cx, cy, cz = [float(v) for v in (list(e.get("pos", [0.0, -3.0, 0.0])) + [0.0])[:3]]
            rad = float(e.get("radius", 30.0))
            hem_rad = max(rad, 48.0)
            col_rim = str(e.get("color", "#dc2626"))
            col_vein = str(e.get("vein_color", "#6d28d9"))

            root = _link_ob(f"bvfx_dom_{idx_e}", None)
            root.location = (cx, cy, cz)
            _key_zero_bounds(root, f0, f1)

            m_dome = fresnel_dome_mat(f"dom_sh_{col_rim}", col_rim, col_vein, strength=2.0, center_alpha=0.0, rim_alpha=0.35)
            m_ring = glow_mat(f"dom_rg_{col_rim}", col_rim, strength=2.8, alpha=0.88)
            m_ring2 = glow_mat(f"dom_rg2_{col_vein}", col_vein, strength=2.4, alpha=0.80)

            _link_ob(f"dom_hem_{idx_e}", _hemisphere_mesh(f"dom_hmm_{idx_e}", hem_rad, m_dome, u_segs=36, v_segs=16), root)
            r1 = _link_ob(f"dom_r1_{idx_e}", _ring_disc_mesh(f"dom_r1m_{idx_e}", 10.6, 11.3, 0.09, m_ring, 48), root)
            r1.location = (0.0, 0.0, 0.14)
            r2 = _link_ob(f"dom_r2_{idx_e}", _ring_disc_mesh(f"dom_r2m_{idx_e}", 15.6, 16.5, 0.10, m_ring2, 48), root)
            r2.location = (0.0, 0.0, 0.12)

            for f in range(f0, f1 + 1):
                u = _u_act(frames, f, t0, dur, fps)
                u_lin = (f - f0) / span
                sc = (0.82 + 0.18 * min(1.0, u / 0.08)) * (1.0 if u_lin < 0.92 else max(0.2, 1.0 - (u_lin - 0.92) / 0.08))
                root.scale = (sc, sc, sc)
                root.keyframe_insert("scale", frame=f)
                r1.rotation_euler = (0.0, 0.0, math.radians(u * 120.0))
                r2.rotation_euler = (0.0, 0.0, math.radians(-u * 95.0))
                r1.keyframe_insert("rotation_euler", frame=f)
                r2.keyframe_insert("rotation_euler", frame=f)

