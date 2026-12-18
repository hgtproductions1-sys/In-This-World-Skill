"""Blender side of the bounce engine: renders a baked scene (JSON from core/anim.py Scene.bake) to PNG frames.

    blender -b --python bounce/render/blender_render.py -- <bake.json> <outdir> [--res 540x960] [--samples 16]
            [--frames a-b] [--blur 0.5] [--dof 0] [--quality auto|preview|final] [--look day|night|interior]

Uses the project's R6 avatars (assets/avatars/<name>, real Roblox meshes) through blender/rbx_import.py.
EEVEE, Standard view transform, Roblox "Future"-like look (render/sets.py LOOKS): sun with a 2 deg penumbra,
blue-violet ambient, compositor bloom + saturation/contrast grade, distance haze, auto depth of field.

--dof   0 (default) = automatic from the look: background blur by shot size (framed height at the camera
          target): wides sharp, mediums ~3 px, close-ups ~6 px by day; night 5/8.5/11 px (at 540 wide).
        >0 = fixed physical f-stop (old behaviour), <0 = off.
--quality  preview (fast, ~0.2 s/frame at 540x960) | final (more shadow rays, raytraced GI, AO). auto = final
          when the width is >= 1080 or --samples >= 32.
--look  override the set's look. bake.json may also carry "look": "<name>" or {key: value} overrides.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
BOUNCE = os.path.dirname(HERE)
ROOT = os.path.dirname(BOUNCE)
sys.path.insert(0, os.path.join(ROOT, "blender"))
sys.path.insert(0, HERE)
import rbx_import  # noqa: E402
import sets as bsets  # noqa: E402  (bounce/render/sets.py)

argv = sys.argv[sys.argv.index("--") + 1:]
bake_path, outdir = os.path.abspath(argv[0]), os.path.abspath(argv[1])


def opt(name, default):
    return argv[argv.index(name) + 1] if name in argv else default


RES = [int(v) for v in opt("--res", "540x960").split("x")]
SAMPLES = int(opt("--samples", 16))
BLUR = float(opt("--blur", 0.5))
DOF = float(opt("--dof", 0))          # 0 = auto from the look, >0 fixed f-stop, <0 off
FR = opt("--frames", None)
QUALITY = opt("--quality", "auto")
if QUALITY == "auto":
    QUALITY = "final" if (RES[0] >= 1080 or SAMPLES >= 32) else "preview"
FACES = os.path.join(ROOT, "assets", "generated", "faces")

data = json.load(open(bake_path))
frames = data["frames"]
# per-joint euler order (limbs "XZY" = Roblox CFrame.Angles(raise, twist, swing)); old bakes: all "XYZ"
JOINT_ORDER = data.get("joint_order", {})
SET_NAME = data.get("set", "baseplate")
LOOK = bsets.look_for(SET_NAME, opt("--look", None) or data.get("look"))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = RES
scene.render.resolution_percentage = 100
scene.render.fps = data["fps"]
scene.frame_start, scene.frame_end = 1, len(frames)
if FR:
    a, b = FR.split("-")
    scene.frame_start, scene.frame_end = int(a), int(b)
ee = scene.eevee
ee.taa_render_samples = SAMPLES
final = QUALITY == "final"
for attr, val in (("use_shadows", True), ("use_raytracing", final), ("shadow_ray_count", 3 if final else 1),
                  ("shadow_step_count", 12 if final else 6), ("use_fast_gi", True),
                  ("fast_gi_distance", 6.0), ("shadow_resolution_scale", 1.0 if final else 0.5),
                  ("bokeh_max_size", 60.0), ("gi_diffuse_bounces", 2),
                  ("use_bloom", True), ("bloom_threshold", 1.18), ("bloom_intensity", 0.044),
                  ("bloom_radius", 5.6), ("bloom_knee", 0.5), ("bloom_clamp", 2.2)):
    try:
        setattr(ee, attr, val)
    except Exception:
        pass
try:
    ee.ray_tracing_options.resolution_scale = "2"
except Exception:
    pass
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0
scene.render.use_motion_blur = BLUR > 0
if BLUR > 0:
    scene.render.motion_blur_shutter = BLUR
    try:
        ee.motion_blur_steps = 2
    except Exception:
        pass
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
scene.render.image_settings.compression = 15 if (os.environ.get("GPU_HQ") or os.environ.get("CINEMA_HQ") or os.environ.get("CPU_FAST")) else 65
try:
    if os.environ.get("CPU_FAST") and not os.environ.get("CINEMA_HQ"):
        bpy.context.preferences.system.anisotropic_filter = "FILTER_2"
        ee.shadow_cascade_size = "1024"
        ee.use_gtao = False
    else:
        bpy.context.preferences.system.anisotropic_filter = "FILTER_16"   # keeps the stud grid crisp to the horizon
except Exception:
    pass
scene.render.film_transparent = False

# ------------------------------------------------------------------ camera (first: billboards track it)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.sensor_fit = "VERTICAL"
cam.data.sensor_height = 24.0
cam.data.clip_start = 0.1
cam.data.clip_end = 5000
cam.rotation_mode = "QUATERNION"

# ------------------------------------------------------------------ set
SET = bsets.build(SET_NAME, scene, LOOK)
for p in data.get("props", []):
    bsets.prop(p, data["fps"])
bsets.finish(LOOK)

# ------------------------------------------------------------------ actors
rigs = {}
for name, avatar in data["actors"].items():
    cdir = os.path.join(ROOT, "assets", "avatars_classic", avatar)      # real catalogue shirts/pants
    adir = cdir if os.path.isdir(cdir) and not os.environ.get("PAINTED") else os.path.join(ROOT, "assets", "avatars", avatar)
    rig = rbx_import.import_avatar(adir, name)
    rig["root"].rotation_mode = "XYZ"
    rigs[name] = rig
    for ob in rig["collection"].objects:
        if ob.type == "MESH":
            ob.visible_shadow = True

# hand props (phone / camera) on the right hand, shown in their windows; belly shell for heavy characters
HELD = {}
BELLY = {}


def _hand_item(kind, arm):
    import bmesh  # noqa
    def bx(name, size, loc, color, emit=0.0):
        me = bpy.data.meshes.new(name)
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
             (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me.from_pydata(v, [], f)
        me.materials.append(bsets.emit_mat(name, color, emit) if emit else bsets.mat(name, color, 0.35))
        ob = bpy.data.objects.new(name, me)
        scene.collection.objects.link(ob)
        ob.parent = arm
        ob.location = loc
        return ob
    if kind not in ("phone", "camera"):           # prop library item, gripped per core/propinfo.py
        import proplib
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
        import propinfo
        loc, rot = propinfo.grip(kind)
        root = proplib.build(kind, parent=arm)
        root.location = loc
        root.rotation_euler = tuple(math.radians(a) for a in rot)
        return [root] + list(root.children_recursive)
    if kind == "phone":       # held at the hand, screen toward the face
        return [bx("phone", (0.55, 0.12, 0.95), (0, 0.18, -1.2), "#15161a"),
                bx("phone_screen", (0.45, 0.03, 0.8), (0, 0.11, -1.2), "#7dd3fc", 1.2),
                bx("phone_case", (0.58, 0.06, 0.98), (0, 0.26, -1.2), "#f472b6")]
    return [bx("camera_body", (1.0, 0.6, 0.65), (-0.3, 0.45, -1.15), "#2b2d33"),
            bx("camera_lens", (0.45, 0.45, 0.45), (-0.3, 0.9, -1.15), "#111111"),
            bx("camera_ring", (0.5, 0.06, 0.5), (-0.3, 1.12, -1.15), "#c0c4cc"),
            bx("camera_flash", (0.3, 0.1, 0.18), (-0.55, 0.78, -0.8), "#f8fafc", 0.6)]


for aname, items in (data.get("held") or {}).items():
    arm = rigs[aname]["parts"].get("Right Arm")
    if arm is None:
        continue
    for kind, t0, t1 in items:
        HELD.setdefault(aname, []).append((_hand_item(kind, arm), t0, t1))

for aname, rig in rigs.items():
    if any("girth" in fr["actors"].get(aname, {}) for fr in frames[:: max(1, len(frames) // 40)] + frames[-1:]):
        tor = rig["parts"]["Torso"]
        shell = bpy.data.objects.new(tor.name + "_belly", tor.data)      # same mesh + shirt texture, widened
        scene.collection.objects.link(shell)
        shell.parent = rig["joints"]["Torso"]
        shell.location = tor.location
        shell.rotation_euler = tor.rotation_euler
        shell.hide_render = True
        BELLY[aname] = shell
        rig["collection"].objects.link(shell) if shell.name not in rig["collection"].objects else None

# cooties bug kit (baked "bug" 0..3): green spots climb the body (0-1), antennae pop out (2), wings flap (3)
BUGS = {}


def _bug_kit(aname, rig):
    import bmesh
    import random as _r
    from mathutils import Vector as _V
    rng = _r.Random(sum(map(ord, aname)) * 7919)
    spot_m = bsets.mat("cootie_spot", "#5fd13f", 0.45)
    dark_m = bsets.mat("cootie_spot_dk", "#3c9a2a", 0.5)
    me = bpy.data.meshes.new("cootie_spot")                         # one shared flattened-sphere mesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(spot_m)
    spots = []
    plan = [("Left Arm", 0.00, 0.40, 8), ("Torso", 0.25, 0.70, 10), ("Right Arm", 0.40, 0.80, 7),
            ("Left Leg", 0.50, 0.85, 5), ("Right Leg", 0.55, 0.90, 5), ("Head", 0.70, 1.00, 6)]
    for part, u0, u1, n in plan:
        ob = rig["parts"].get(part)
        if ob is None:
            continue
        bb = [_V(c) for c in ob.bound_box]
        lo = _V((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
        hi = _V((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
        for k in range(n):
            fz = (k + rng.uniform(0.1, 0.9)) / n                    # bottom -> top, so they "climb"
            if part == "Head":
                fz = 0.25 + 0.5 * fz
            z = lo.z + (hi.z - lo.z) * (0.06 + 0.88 * fz)
            face = rng.choice(("front", "front", "left", "right", "back")) if part != "Head" else rng.choice(("left", "right", "back", "front_side"))
            fx, fy = rng.uniform(0.15, 0.85), rng.uniform(0.15, 0.85)
            x = lo.x + (hi.x - lo.x) * fx
            y = lo.y + (hi.y - lo.y) * fy
            r = rng.uniform(0.11, 0.2) * (0.8 if part == "Head" else 1.0)
            sc = [r, r, r]
            if face in ("front", "front_side"):
                y, sc[1] = hi.y + 0.01, r * 0.3
                if face == "front_side":
                    x = lo.x + (hi.x - lo.x) * rng.choice((0.12, 0.88))
            elif face == "back":
                y, sc[1] = lo.y - 0.01, r * 0.3
            elif face == "left":
                x, sc[0] = lo.x - 0.01, r * 0.3
            else:
                x, sc[0] = hi.x + 0.01, r * 0.3
            s = bpy.data.objects.new("%s_spot" % aname, me)
            s.data = me
            scene.collection.objects.link(s)
            s.parent = ob
            s.location = (x, y, z)
            s.scale = sc
            if rng.random() < 0.3:                                  # a few darker spots (per-object material)
                s.material_slots[0].link = "OBJECT"
                s.material_slots[0].material = dark_m
            s.hide_render = True
            spots.append((s, u0 + (u1 - u0) * fz))
    head = rig["parts"].get("Head")
    ant = []
    if head is not None:
        bb = [_V(c) for c in head.bound_box]
        top = max(c.z for c in bb)
        cy = (min(c.y for c in bb) + max(c.y for c in bb)) / 2
        stem_m, tip_m = bsets.mat("cootie_ant", "#1f2937", 0.5), bsets.mat("cootie_tip", "#5fd13f", 0.4)
        for sx in (-1, 1):
            piv = bpy.data.objects.new("%s_antpiv" % aname, None)
            scene.collection.objects.link(piv)
            piv.parent = head
            piv.location = (sx * 0.35, cy + 0.1, top - 0.15)
            piv.rotation_euler = (math.radians(-15), math.radians(sx * 22), 0)
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.07, depth=1.5, location=(0, 0, 0.75))
            st = bpy.context.active_object
            st.data.materials.append(stem_m)
            st.parent = piv
            st.location = (0, 0, 0.75)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.2, location=(0, 0, 1.55))
            tp = bpy.context.active_object
            tp.data.materials.append(tip_m)
            tp.parent = piv
            tp.location = (0, 0, 1.55)
            for o in (st, tp):
                o.hide_render = True
            ant.append((piv, [st, tp]))
    tor = rig["parts"].get("Torso")
    wings = []
    if tor is not None:
        bb = [_V(c) for c in tor.bound_box]
        back = min(c.y for c in bb)
        ztop = max(c.z for c in bb)
        wing_m = bsets.emit_mat("cootie_wing", "#d9f7ff", 0.35)
        vein_m = bsets.mat("cootie_vein", "#7dd3fc", 0.4)
        for sx in (-1, 1):
            piv = bpy.data.objects.new("%s_wingpiv" % aname, None)
            scene.collection.objects.link(piv)
            piv.parent = tor
            piv.location = (sx * 0.25, back - 0.15, ztop - 0.35)
            parts = []
            for j, (L, Wd, dz) in enumerate(((2.6, 1.3, 0.35), (1.9, 0.9, -0.75))):   # big upper + small lower wing
                bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=0.5)   # oval wing
                w = bpy.context.active_object
                bpy.ops.object.shade_smooth()
                w.scale = (L, 0.05, Wd)
                w.location = (sx * (L / 2 + 0.1), 0, dz)
                w.rotation_euler = (0, math.radians(sx * (-18 if j == 0 else 15)), 0)
                w.data.materials.append(wing_m)
                w.parent = piv
                bpy.ops.mesh.primitive_cube_add(size=1.0)
                v = bpy.context.active_object
                v.scale = (L * 0.9, 0.07, 0.07)
                v.location = w.location
                v.rotation_euler = w.rotation_euler
                v.data.materials.append(vein_m)
                v.parent = piv
                parts += [w, v]
            for o in parts:
                o.hide_render = True
            wings.append((piv, parts, sx))
    BUGS[aname] = dict(spots=spots, ant=ant, wings=wings)


for aname, rig in rigs.items():
    if any(fr["actors"].get(aname, {}).get("bug", 0) > 0 for fr in frames):
        _bug_kit(aname, rig)


def _bug_update(name, st, vis, t_now):
    k = BUGS[name]
    g = st.get("bug", 0.0)
    for s, thr in k["spots"]:
        s.hide_render = (not vis) or min(g, 1.0) < thr + 1e-3 or g <= 0.0
    a = max(0.0, min(1.0, (g - 1.4) / 0.5))                          # antennae grow out (with a little overshoot)
    for piv, objs in k["ant"]:
        sc = a * (1.0 + 0.25 * math.sin(math.pi * a)) if a < 1 else 1.0
        piv.scale = (1.0, 1.0, max(0.001, sc))
        for o in objs:
            o.hide_render = (not vis) or a <= 0.02
    w = max(0.0, min(1.0, (g - 2.4) / 0.5))
    for piv, objs, sx in k["wings"]:
        flap = 28.0 * math.sin(t_now * 2 * math.pi * 7.0)              # buzz
        piv.rotation_euler = (0, math.radians(sx * flap), math.radians(sx * 35))
        piv.scale = (max(0.001, w), 1.0, max(0.001, w))
        for o in objs:
            o.hide_render = (not vis) or w <= 0.02


# holes: anyone below the floor stands in a visible pit (dark hole + cracked rim chunks) that follows them
HOLES = {}


def _make_hole(aname):
    import random as _r
    rng = _r.Random(hash(aname) & 0xffff)
    root = bpy.data.objects.new(aname + "_hole", None)
    scene.collection.objects.link(root)
    pit = bpy.data.meshes.new("pit")
    n, R = 20, 1.0
    vs = [(0.0, 0.0, 0.0)] + [(R * math.cos(2 * math.pi * k / n) * rng.uniform(0.9, 1.1),
                                R * math.sin(2 * math.pi * k / n) * rng.uniform(0.9, 1.1), 0.0) for k in range(n)]
    fs = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    pit.from_pydata(vs, [], fs)
    pit.materials.append(bsets.mat("pit", "#1b1512", 0.95))
    po = bpy.data.objects.new("pit", pit)
    scene.collection.objects.link(po)
    po.parent = root
    po.location = (0, 0, 0.03)
    objs = [po]
    rim = [bsets.mat("rim_a", "#8a7f78", 0.85), bsets.mat("rim_b", "#5c534d", 0.85)]
    for k in range(14):                                   # broken floor chunks tilted around the edge
        a = 2 * math.pi * k / 14 + rng.uniform(-0.15, 0.15)
        me = bpy.data.meshes.new("chunk")
        sx, sy, sz = rng.uniform(0.18, 0.32), rng.uniform(0.12, 0.22), rng.uniform(0.06, 0.12)
        v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
             (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me.from_pydata(v, [], f)
        me.materials.append(rng.choice(rim))
        c = bpy.data.objects.new("chunk", me)
        scene.collection.objects.link(c)
        c.parent = root
        r = 1.05 + rng.uniform(-0.05, 0.12)
        c.location = (r * math.cos(a), r * math.sin(a), 0.07)
        c.rotation_euler = (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), a)
        objs.append(c)
    HOLES[aname] = (root, objs)


for aname in rigs:
    if any(fr["actors"].get(aname, {}).get("loc", (0, 0, 0))[2] < -0.08 for fr in frames):
        _make_hole(aname)

GROUND = {}      # (round x, round y) -> top of the floor there (sidewalks and paths sit above z = 0)


def _ground_z(x, y):
    """Height of the walkable surface around (x, y): rays straight down at the hole's rim (outside the body),
    ignoring characters; the highest floor hit below 0.6 wins. Cached per 0.25 stud."""
    key = (round(x * 4), round(y * 4))
    if key in GROUND:
        return GROUND[key]
    dg = bpy.context.evaluated_depsgraph_get()
    rig_objs = {o.name for r in rigs.values() for o in r["collection"].objects}
    best = 0.0
    for dx, dy in ((1.9, 0), (-1.9, 0), (0, 1.9), (0, -1.9)):
        ok, loc, _n, _i, ob, _m = scene.ray_cast(dg, (x + dx, y + dy, 0.6), (0, 0, -1), distance=1.2)
        if ok and ob is not None and ob.name not in rig_objs and not ob.name.startswith(("pit", "chunk")):
            best = max(best, loc[2])
    GROUND[key] = best
    return best

# face swaps: one image node per head material, swapped by a frame handler
face_nodes = {}
for name, rig in rigs.items():
    head = rig["parts"]["Head"]
    for slot in head.material_slots:
        for n in slot.material.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                face_nodes[name] = (n, n.image)
face_imgs = {}


def face_image(fname):
    if fname not in face_imgs:
        p = os.path.join(FACES, fname + ".png")
        face_imgs[fname] = bpy.data.images.load(p, check_existing=True) if os.path.exists(p) else None
    return face_imgs[fname]


# ------------------------------------------------------------------ compositor: bloom + grade


def build_compositor(lk):
    """Exposure -> bloom (glare) -> to sRGB -> saturation, contrast, lift -> back to linear.
    Grading in display space matches Roblox ColorCorrection (contrast pivots on mid grey)."""
    if os.environ.get("GPU_HQ") == "1" or os.environ.get("CINEMA_HQ") == "1":
        is_gpu = os.environ.get("GPU_HQ") == "1"
        try:
            scene.render.use_compositing = False
            scene.render.image_settings.compression = 15
            scene.view_settings.exposure = float(lk.get("exposure", 0.0))
            ee.shadow_cube_size = "512" if is_gpu else "256"
            ee.shadow_cascade_size = "2048" if is_gpu else "1024"
            ee.use_soft_shadows = is_gpu
            ee.use_gtao = True
            ee.gtao_distance = 1.25 if is_gpu else 0.95
            ee.gtao_factor = 1.0
            ee.gtao_quality = 0.5 if is_gpu else 0.25
            ee.use_ssr = is_gpu
            ee.use_ssr_halfres = not is_gpu
            ee.ssr_quality = 0.5 if is_gpu else 0.22
            ee.ssr_max_roughness = 0.55 if is_gpu else 0.42
            if lk.get("bloom"):
                ee.use_bloom = True
                ee.bloom_threshold = lk.get("bloom_threshold", 0.80)
                ee.bloom_intensity = lk["bloom"] * 0.22
                ee.bloom_radius = 6.2
        except Exception:
            pass
        # Keep Sun shadow + strongest hero practical lights; disable shadows on minor decorative points
        _pts = []
        for _ob in bpy.data.objects:
            if _ob.type == "LIGHT":
                if _ob.data.type == "SUN":
                    _ob.data.use_shadow = True
                else:
                    _pts.append(_ob)
        _pts.sort(key=lambda o: getattr(o.data, "energy", 0.0), reverse=True)
        _max_pt_sh = 3 if is_gpu else 1
        for _k, _ob in enumerate(_pts):
            if not is_gpu and not getattr(_ob.data, "use_shadow", False):
                continue
            _ob.data.use_shadow = _k < _max_pt_sh
        if not is_gpu:
            return
    if os.environ.get("CPU_FAST") == "1" and os.environ.get("GPU_HQ") != "1" and os.environ.get("CINEMA_HQ") != "1":
        try:
            scene.render.use_compositing = False
            ee.shadow_cube_size = "256"
            ee.shadow_cascade_size = "1024"
            ee.use_gtao = True
            ee.gtao_distance = 0.7
            ee.use_ssr = False
            if lk.get("bloom"):
                ee.use_bloom = True
                ee.bloom_threshold = lk.get("bloom_threshold", 0.85)
                ee.bloom_intensity = lk["bloom"] * 0.16
                ee.bloom_radius = 5.5
        except Exception:
            pass
        _has_sun = any(o.type == "LIGHT" and o.data.type == "SUN" for o in bpy.data.objects)
        _kept = False
        for _ob in bpy.data.objects:
            if _ob.type == "LIGHT":
                if _ob.data.type == "SUN":
                    _ob.data.use_shadow = True
                elif not _has_sun and not _kept:
                    _ob.data.use_shadow = True
                    _kept = True
                else:
                    _ob.data.use_shadow = False
        return
    if hasattr(scene, "use_nodes") and bpy.app.version[0] < 5:
        scene.use_nodes = True
        ng = scene.node_tree
        ng.nodes.clear()
        N, L = ng.nodes, ng.links.new
        rl = N.new("CompositorNodeRLayers")
        cur = rl.outputs["Image"]
        if lk.get("exposure"):
            ex = N.new("CompositorNodeExposure")
            ex.inputs["Exposure"].default_value = lk["exposure"]
            L(cur, ex.inputs["Image"])
            cur = ex.outputs["Image"]
        if lk.get("bloom"):
            try:
                ee.use_bloom = True
                ee.bloom_threshold = lk.get("bloom_threshold", 0.9)
                ee.bloom_intensity = lk["bloom"] * 0.15
            except Exception:
                pass
        if abs(lk.get("sat", 1.0) - 1.0) > 1e-3:
            hs = N.new("CompositorNodeHueSat")
            hs.inputs["Saturation"].default_value = lk["sat"]
            L(cur, hs.inputs["Image"])
            cur = hs.outputs["Image"]
        if abs(lk.get("contrast", 0.0)) > 1e-3:
            bc = N.new("CompositorNodeBrightContrast")
            bc.inputs["Contrast"].default_value = 100.0 * lk["contrast"]
            L(cur, bc.inputs["Image"])
            cur = bc.outputs["Image"]
        out = N.new("CompositorNodeComposite")
        L(cur, out.inputs["Image"])
        scene.render.use_compositing = True
        return
    ng = bpy.data.node_groups.new("bounce_comp", "CompositorNodeTree")
    try:
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    except Exception:
        pass
    N, L = ng.nodes, ng.links.new
    rl = N.new("CompositorNodeRLayers")
    cur = rl.outputs["Image"]
    if lk.get("exposure"):
        ex = N.new("CompositorNodeExposure")
        ex.inputs["Exposure"].default_value = lk["exposure"]
        L(cur, ex.inputs["Image"])
        cur = ex.outputs["Image"]
    if lk.get("bloom"):
        g = N.new("CompositorNodeGlare")
        g.inputs["Type"].default_value = "Bloom"
        try:
            g.inputs["Quality"].default_value = "High" if final else "Medium"
        except Exception:
            pass
        g.inputs["Threshold"].default_value = lk.get("bloom_threshold", 0.9)
        g.inputs["Smoothness"].default_value = 0.25
        g.inputs["Strength"].default_value = lk["bloom"]
        g.inputs["Size"].default_value = lk.get("bloom_size", 0.55)
        L(cur, g.inputs["Image"])
        cur = g.outputs["Image"]
    to = N.new("CompositorNodeConvertColorSpace")
    to.from_color_space, to.to_color_space = "Linear Rec.709", "sRGB"
    L(cur, to.inputs["Image"])
    cur = to.outputs["Image"]
    if abs(lk.get("sat", 1.0) - 1.0) > 1e-3:
        hs = N.new("CompositorNodeHueSat")
        hs.inputs["Saturation"].default_value = lk["sat"]
        L(cur, hs.inputs["Image"])
        cur = hs.outputs["Image"]
    if abs(lk.get("contrast", 0.0)) > 1e-3:
        bc = N.new("CompositorNodeBrightContrast")
        bc.inputs["Contrast"].default_value = 100.0 * lk["contrast"]
        L(cur, bc.inputs["Image"])
        cur = bc.outputs["Image"]
    lift = lk.get("lift") or (0, 0, 0)
    if any(abs(v) > 1e-4 for v in lift):
        mx = N.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "ADD"
        mx.inputs[0].default_value = 1.0
        L(cur, mx.inputs[6])
        mx.inputs[7].default_value = (lift[0], lift[1], lift[2], 1.0)
        cur = mx.outputs[2]
    back = N.new("CompositorNodeConvertColorSpace")
    back.from_color_space, back.to_color_space = "sRGB", "Linear Rec.709"
    L(cur, back.inputs["Image"])
    out = N.new("NodeGroupOutput")
    L(back.outputs["Image"], out.inputs[0])
    scene.compositing_node_group = ng
    try:
        scene.render.use_compositing = True
    except Exception:
        pass


build_compositor(LOOK)


# ------------------------------------------------------------------ DOF


def cam_quat(pos, target, roll):
    d = Vector(target) - Vector(pos)
    q = d.to_track_quat("-Z", "Y")
    q = q @ Euler((0, 0, math.radians(roll))).to_quaternion()
    return q


def _interp(table, h):
    """table: ((framed_height, px), ...) descending heights."""
    if h >= table[0][0]:
        return table[0][1]
    for (h0, p0), (h1, p1) in zip(table, table[1:]):
        if h >= h1:
            u = (h0 - h) / (h0 - h1)
            return p0 + (p1 - p0) * u
    return table[-1][1]


def auto_fstop(D, fov_deg, px540, behind=12.0):
    """f-stop that blurs a background `behind` studs past the focus plane by px540 px (at 540x960 vertical ref)."""
    if px540 <= 0.05:
        return 0.0
    f = 12.0 / math.tan(math.radians(fov_deg) / 2)     # mm, 24 mm sensor height
    Dm, Db = D * 1000.0, (D + behind) * 1000.0
    coc_mm = (px540 / 960.0) * 24.0 if RES[0] >= RES[1] else px540 * (RES[0] / 540.0) / RES[1] * 24.0
    N = f * f * (Db - Dm) / (coc_mm * Db * max(Dm - f, 1.0))
    return max(0.02, min(64.0, N))


dof_table = LOOK.get("dof")
use_dof = DOF > 0 or (DOF == 0 and bool(dof_table))
cam.data.dof.use_dof = use_dof
if DOF > 0:
    cam.data.dof.aperture_fstop = DOF

# ------------------------------------------------------------------ keyframes (one per frame for everything)
dof_log = []
for i, fr in enumerate(frames):
    f = i + 1
    c = fr["cam"]
    cam.location = c["pos"]
    cam.rotation_quaternion = cam_quat(c["pos"], c["target"], c["roll"])
    cam.data.angle = math.radians(c["fov"])
    cam.data.shift_x, cam.data.shift_y = c["sx"], c["sy"]
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
    cam.data.keyframe_insert("shift_x", frame=f)
    cam.data.keyframe_insert("shift_y", frame=f)
    if use_dof:
        D = (Vector(c["pos"]) - Vector(c["target"])).length
        cam.data.dof.focus_distance = D
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
        if c.get("fstop") and float(c["fstop"]) > 0.0:
            cam.data.dof.aperture_fstop = float(c["fstop"])
            cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
        elif DOF == 0:
            h = 2 * D * math.tan(math.radians(c["fov"]) / 2)
            px = _interp(dof_table, h)
            N = auto_fstop(D, c["fov"], px)
            cam.data.dof.aperture_fstop = N if N > 0 else 64.0
            cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
            dof_log.append((f, round(h, 1), round(px, 1), round(N, 2)))
    for name, st in fr["actors"].items():
        rig = rigs[name]
        r = rig["root"]
        r.location = st["loc"]
        r.rotation_euler = (0, 0, st["yaw"])
        r.keyframe_insert("location", frame=f)
        r.keyframe_insert("rotation_euler", frame=f)
        hide_r = not st.get("vis", True)
        if r.hide_render != hide_r:
            r.hide_render = hide_r
        if f == 1 or hide_r != (not frames[i - 1]["actors"].get(name, {}).get("vis", True)):
            r.keyframe_insert("hide_render", frame=f)
        for part, e in st["joints"].items():
            j = rig["joints"][part]
            j.rotation_mode = JOINT_ORDER.get(part, "XYZ")
            j.rotation_euler = e
            j.keyframe_insert("rotation_euler", frame=f)
if dof_log:
    print("DOF (frame, framed h, px, f-stop):", dof_log[:: max(1, len(dof_log) // 8)])


# ------------------------------------------------------------------ True 3D Floating Overhead Rank Letters + Full-World 3D Weather
ACTOR_HEAD_TOP = {}
bpy.context.view_layer.update()
for _anm, _rig in rigs.items():
    _hob = _rig["parts"].get("Head")
    if _hob is not None:
        _top_z = max((_hob.matrix_world @ Vector(_c)).z for _c in _hob.bound_box)
        for _aob in _rig["collection"].objects:
            if _aob.type == "MESH" and _aob != _hob:
                _top_z = max(_top_z, max((_aob.matrix_world @ Vector(_c)).z for _c in _aob.bound_box))
        ACTOR_HEAD_TOP[_anm] = max(4.8, min(7.2, _top_z))
    else:
        ACTOR_HEAD_TOP[_anm] = 5.3

HEAD_TAGS_3D = {}   # actor_name -> [(entry_dict, root_empty, [child_render_objs], phase)]


def _build_head_tags_3d():
    raw_tags = data.get("head_tags") or {}
    if not raw_tags:
        return
    font_obj = None
    for fpath in (
        os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf"),
        os.path.join(ROOT, "assets", "fonts", "Montserrat-800.ttf"),
    ):
        if os.path.exists(fpath):
            try:
                font_obj = bpy.data.fonts.load(fpath, check_existing=True)
                break
            except Exception:
                pass
    dark_back_m = bsets.mat("htag_obsidian_outline", "#060913", rough=0.82)
    dark_back_m["no_haze"] = True
    emit_cache = {}

    def _tag_emit(col_hex):
        if col_hex not in emit_cache:
            m = bsets.emit_mat("htag_em_" + col_hex.lstrip("#"), col_hex, 2.35)
            m["no_haze"] = True
            emit_cache[col_hex] = m
        return emit_cache[col_hex]

    for aname, entries in raw_tags.items():
        if aname not in rigs:
            continue
        phase = (sum(ord(ch) for ch in aname) % 37) * 0.17
        built_list = []
        for idx_e, ent in enumerate(entries):
            txt = str(ent.get("text", "")).strip()
            if not txt:
                continue
            col_hex = str(ent.get("color", "#fde047"))
            em_m = _tag_emit(col_hex)
            grp = bpy.data.objects.new(f"htag_{aname}_{idx_e}", None)
            grp.rotation_mode = "QUATERNION"
            scene.collection.objects.link(grp)

            # 1) Front 3D extruded & beveled glowing rank letters
            cu_f = bpy.data.curves.new(f"htag_f_{aname}_{idx_e}", "FONT")
            cu_f.body = txt
            cu_f.size = 0.45
            cu_f.resolution_u = 2
            cu_f.extrude = 0.052
            cu_f.bevel_depth = 0.008
            cu_f.bevel_resolution = 0
            cu_f.align_x = "CENTER"
            cu_f.align_y = "CENTER"
            if font_obj is not None:
                cu_f.font = font_obj
            cu_f.materials.append(em_m)
            ob_f = bpy.data.objects.new(f"htag_f_{aname}_{idx_e}", cu_f)
            scene.collection.objects.link(ob_f)
            ob_f.parent = grp
            ob_f.location = (0.0, 0.0, 0.024)
            ob_f.visible_shadow = False

            # 2) 3D dark obsidian extruded outline/shadow letters directly behind for 100% contrast against any sky
            cu_b = bpy.data.curves.new(f"htag_b_{aname}_{idx_e}", "FONT")
            cu_b.body = txt
            cu_b.size = 0.45
            cu_b.resolution_u = 2
            cu_b.offset = 0.015
            cu_b.extrude = 0.062
            cu_b.bevel_depth = 0.010
            cu_b.bevel_resolution = 0
            cu_b.align_x = "CENTER"
            cu_b.align_y = "CENTER"
            if font_obj is not None:
                cu_b.font = font_obj
            cu_b.materials.append(dark_back_m)
            ob_b = bpy.data.objects.new(f"htag_b_{aname}_{idx_e}", cu_b)
            scene.collection.objects.link(ob_b)
            ob_b.parent = grp
            ob_b.location = (0.0, -0.015, -0.022)
            ob_b.visible_shadow = False

            # 3) Sleek 3D floating rank underline bar + dark backing bevel bar
            bar_w = max(1.35, min(6.2, len(txt) * 0.245))
            ob_bar = bsets.box(f"htag_bar_{aname}_{idx_e}", (0.0, -0.30, 0.012), (bar_w, 0.046, 0.055), em_m, bevel=0.01)
            ob_bar.parent = grp
            ob_bar.rotation_euler = (0.0, 0.0, 0.0)
            ob_bar.visible_shadow = False
            ob_barb = bsets.box(f"htag_barb_{aname}_{idx_e}", (0.0, -0.30, -0.025), (bar_w + 0.14, 0.082, 0.065), dark_back_m, bevel=0.01)
            ob_barb.parent = grp
            ob_barb.rotation_euler = (0.0, 0.0, 0.0)
            ob_barb.visible_shadow = False

            cobjs = [ob_f, ob_b, ob_bar, ob_barb]
            built_list.append((ent, grp, cobjs, phase))
        if built_list:
            HEAD_TAGS_3D[aname] = built_list

    # Pre-bake all 3D FONT curve objects into static MESHes once so per-frame transforms never re-tessellate text!
    if HEAD_TAGS_3D:
        dg = bpy.context.evaluated_depsgraph_get()
        for _anm, _blist in HEAD_TAGS_3D.items():
            for _ent, _grp, _cobjs, _ph in _blist:
                for _ci in (0, 1):
                    _fo = _cobjs[_ci]
                    if _fo.type == "FONT":
                        _me = bpy.data.meshes.new_from_object(_fo.evaluated_get(dg))
                        _old_cu = _fo.data
                        _mo = bpy.data.objects.new(_fo.name + "_m", _me)
                        scene.collection.objects.link(_mo)
                        _mo.parent = _grp
                        _mo.location = tuple(_fo.location)
                        _mo.visible_shadow = False
                        bpy.data.objects.remove(_fo, do_unlink=True)
                        bpy.data.curves.remove(_old_cu, do_unlink=True)
                        _cobjs[_ci] = _mo


WEATHER_STATE = {"mode": None, "particles": [], "ripples": [], "bolts": [], "sun_ob": None, "sun_base": 3.0}


def _prism_mesh(name, sx, sy, sz, mat_obj):
    me = bpy.data.meshes.new(name)
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    v = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
         (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f)
    me.materials.append(mat_obj)
    return me


def _ring_mesh(name, r_in, r_out, segs, mat_obj):
    me = bpy.data.meshes.new(name)
    vs, fs = [], []
    for k in range(segs):
        a = 2.0 * math.pi * k / segs
        c, s = math.cos(a), math.sin(a)
        vs.append((r_in * c, r_in * s, 0.0))
        vs.append((r_out * c, r_out * s, 0.0))
    for k in range(segs):
        k2 = (k + 1) % segs
        fs.append((2 * k, 2 * k + 1, 2 * k2 + 1, 2 * k2))
    me.from_pydata(vs, [], fs)
    me.materials.append(mat_obj)
    return me


def _build_world_weather():
    import random as _rnd
    wmode = data.get("weather")
    if not wmode:
        return
    WEATHER_STATE["mode"] = wmode
    rng = _rnd.Random(26026)
    for _ob in bpy.data.objects:
        if _ob.type == "LIGHT" and _ob.data.type == "SUN":
            WEATHER_STATE["sun_ob"] = _ob
            WEATHER_STATE["sun_base"] = float(_ob.data.energy)
            break

    if wmode in ("storm_rain", "crimson_tempest"):
        is_crim = wmode == "crimson_tempest"
        r_col = "#fda4af" if is_crim else "#bae6fd"
        rain_m = bsets.emit_mat("wx_rain_streak", r_col, 1.55)
        # Batch 150 slanted 3D rain needles into 2 vertically-tiled 3D volume meshes (2 draw calls instead of 150!)
        vs_r, fs_r = [], []
        dx_t, dz_t = -0.11, 0.62
        hw = 0.013
        for _rk in range(75):
            rx0 = rng.uniform(-22.0, 22.0)
            ry0 = rng.uniform(-22.0, 22.0)
            rz0 = rng.uniform(0.0, 18.0)
            b_i = len(vs_r)
            vs_r.extend([
                (rx0 - hw, ry0 - hw, rz0), (rx0 + hw, ry0 - hw, rz0),
                (rx0 + hw, ry0 + hw, rz0), (rx0 - hw, ry0 + hw, rz0),
                (rx0 - hw + dx_t, ry0 - hw, rz0 + dz_t), (rx0 + hw + dx_t, ry0 - hw, rz0 + dz_t),
                (rx0 + hw + dx_t, ry0 + hw, rz0 + dz_t), (rx0 - hw + dx_t, ry0 + hw, rz0 + dz_t),
            ])
            fs_r.extend([
                (b_i, b_i + 1, b_i + 5, b_i + 4), (b_i + 1, b_i + 2, b_i + 6, b_i + 5),
                (b_i + 2, b_i + 3, b_i + 7, b_i + 6), (b_i + 3, b_i, b_i + 4, b_i + 7),
            ])
        rain_vol_me = bpy.data.meshes.new("wx_rain_vol_me")
        rain_vol_me.from_pydata(vs_r, [], fs_r)
        rain_vol_me.materials.append(rain_m)
        for tile_idx in (0, 1):
            ob = bpy.data.objects.new(f"wx_rain_vol_{tile_idx}", rain_vol_me)
            scene.collection.objects.link(ob)
            ob.visible_shadow = False
            WEATHER_STATE["particles"].append((ob, 0.0, 0.0, tile_idx * 18.0, 24.0))

        rip_m = bsets.emit_mat("wx_rain_ripple", "#e0f2fe" if not is_crim else "#fecdd3", 1.35, alpha=0.44)
        rip_me = _ring_mesh("wx_rip_me", 0.36, 0.44, 12, rip_m)
        for k in range(16):
            ob = bpy.data.objects.new(f"wx_rip_{k}", rip_me)
            scene.collection.objects.link(ob)
            ob.visible_shadow = False
            WEATHER_STATE["ripples"].append((
                ob, rng.uniform(-16.0, 16.0), rng.uniform(-14.0, 10.0), rng.uniform(0.0, 1.0),
            ))

        # 3 Towering Full-Sky Jagged 3D Lightning Bolt Trees in the distant mountain sky!
        bolt_m = bsets.emit_mat("wx_sky_bolt", "#f0f9ff" if not is_crim else "#ffe4e6", 7.5)
        for b_idx, (bx, by, b_seed) in enumerate(((-36.0, -96.0, 0.2), (28.0, -104.0, 1.5), (-4.0, -112.0, 2.7))):
            B_BLT = bsets.Batch(f"wx_bolt_{b_idx}")
            cx, cz = bx, 46.0
            for seg in range(9):
                nx = cx + rng.uniform(-3.6, 3.6)
                nz = cz - 4.8
                mx, mz = (cx + nx) * 0.5, (cz + nz) * 0.5
                ang = math.degrees(math.atan2(nx - cx, cz - nz))
                B_BLT.box((mx, by, mz), (0.55, 0.55, 5.4), bolt_m)
                if seg in (2, 5):
                    B_BLT.box((mx + (3.2 if seg == 2 else -3.2), by, mz - 1.8), (0.32, 0.32, 4.2), bolt_m)
                cx, cz = nx, nz
            bobjs = B_BLT.build(shadows=False)
            for o in bobjs:
                o.visible_shadow = False
                o.hide_render = False
                o.scale = (0.0, 0.0, 0.0)
            WEATHER_STATE["bolts"].append((bobjs, b_seed))

    elif wmode in ("abyss_ash", "golden_dawn"):
        is_ash = wmode == "abyss_ash"
        m1 = bsets.emit_mat("wx_mote_a", "#fbbf24" if is_ash else "#fef08a", 3.2 if is_ash else 2.8)
        vs_m, fs_m = [], []
        hs = 0.042
        span_z = 14.0
        for _mk in range(70):
            mx0 = rng.uniform(-21.0, 21.0)
            my0 = rng.uniform(-21.0, 21.0)
            mz0 = rng.uniform(0.0, span_z)
            b_i = len(vs_m)
            vs_m.extend([
                (mx0 - hs, my0 - hs, mz0 - hs), (mx0 + hs, my0 - hs, mz0 - hs),
                (mx0 + hs, my0 + hs, mz0 - hs), (mx0 - hs, my0 + hs, mz0 - hs),
                (mx0 - hs, my0 - hs, mz0 + hs), (mx0 + hs, my0 - hs, mz0 + hs),
                (mx0 + hs, my0 + hs, mz0 + hs), (mx0 - hs, my0 + hs, mz0 + hs),
            ])
            fs_m.extend([
                (b_i, b_i + 3, b_i + 2, b_i + 1), (b_i + 4, b_i + 5, b_i + 6, b_i + 7),
                (b_i, b_i + 1, b_i + 5, b_i + 4), (b_i + 1, b_i + 2, b_i + 6, b_i + 5),
                (b_i + 2, b_i + 3, b_i + 7, b_i + 6), (b_i + 3, b_i, b_i + 4, b_i + 7),
            ])
        mote_vol_me = bpy.data.meshes.new("wx_mote_vol_me")
        mote_vol_me.from_pydata(vs_m, [], fs_m)
        mote_vol_me.materials.append(m1)
        for tile_idx in (0, 1):
            ob = bpy.data.objects.new(f"wx_mote_vol_{tile_idx}", mote_vol_me)
            scene.collection.objects.link(ob)
            ob.visible_shadow = False
            WEATHER_STATE["particles"].append((ob, 0.0, 0.0, tile_idx * span_z, 2.2 if is_ash else 0.9))

        if not is_ash:
            ray_m = bsets.emit_mat("wx_godray", "#fde68a", 0.92, alpha=0.048)
            ray_me = _prism_mesh("wx_godray_me", 3.8, 0.35, 40.0, ray_m)
            for k, (rx, ry) in enumerate(((-17.0, -16.0), (-7.0, -20.0), (4.5, -18.0), (16.5, -15.0),
                                          (-13.5, -9.0), (13.5, -9.0))):
                ob = bpy.data.objects.new(f"wx_ray_{k}", ray_me)
                scene.collection.objects.link(ob)
                ob.visible_shadow = False
                ob.location = (rx, ry, 17.5)
                ob.rotation_euler = (math.radians(18.0), math.radians(24.0), math.radians(-14.0))


def _update_world_weather(t_now, cam_tgt):
    wmode = WEATHER_STATE["mode"]
    if not wmode:
        return
    cx = cam_tgt[0] if cam_tgt else 0.0
    cy = cam_tgt[1] if cam_tgt else 0.0
    if wmode in ("storm_rain", "crimson_tempest"):
        fall = (24.0 * t_now) % 18.0
        drift_x = -((3.2 * t_now) % 8.0) + 4.0
        for _tile_idx, (ob, _x0, _y0, z_off, _spd) in enumerate(WEATHER_STATE["particles"]):
            ob.location = (cx + drift_x, cy, z_off - fall)
        for ob, rx, ry, ph in WEATHER_STATE["ripples"]:
            u = (t_now * 2.4 + ph) % 1.0
            if u > 0.86:
                ob.scale = (0.0, 0.0, 0.0)
            else:
                sc = 0.20 + 1.15 * u
                ob.location = (cx * 0.45 + rx, cy * 0.45 + ry, 0.045)
                ob.scale = (sc, sc, 1.0)
        for bobjs, b_seed in WEATHER_STATE["bolts"]:
            cyc = (t_now + b_seed) % 3.2
            on_b = (0.0 <= cyc < 0.11) or (0.18 <= cyc < 0.25)
            bsc = (1.0, 1.0, 1.0) if on_b else (0.0, 0.0, 0.0)
            for o in bobjs:
                o.scale = bsc
    elif wmode in ("abyss_ash", "golden_dawn"):
        span_z = 14.0
        spd = 2.2 if wmode == "abyss_ash" else 0.9
        rise = (spd * t_now) % span_z
        swirl_x = 1.1 * math.sin(t_now * 1.1)
        swirl_y = 0.8 * math.cos(t_now * 0.9)
        for _tile_idx, (ob, _x0, _y0, z_off, _s) in enumerate(WEATHER_STATE["particles"]):
            ob.location = (cx + swirl_x, cy + swirl_y, (z_off + rise) - span_z)


_build_head_tags_3d()
_build_world_weather()

# Precompute per-cut bystander lens-blocking hides so crowd actors in 16-20 cast scenes never block medium/close shots
ACTOR_SHOT_HIDE = set()
_ASPECT_RATIO = 16.0 / 9.0 if os.environ.get("TSE_ASPECT") == "16:9" else 9.0 / 16.0
for _fr in frames:
    _cut = _fr.get("cut", 0)
    _cp = Vector(_fr["cam"]["pos"])
    _tg_raw = _fr["cam"].get("target")
    if not _tg_raw:
        continue
    _ct = Vector(_tg_raw)
    _ray = _ct - _cp
    _rlen = _ray.length
    if _rlen < 1.2:
        continue
    _ru = _ray / _rlen
    _tan_v = math.tan(math.radians(_fr["cam"].get("fov", 38.0)) * 0.5)
    _tan_h = _tan_v * _ASPECT_RATIO
    for _anm, _ast in _fr["actors"].items():
        if (_anm, _cut) in ACTOR_SHOT_HIDE or not _ast.get("vis", True):
            continue
        _achest = Vector((_ast["loc"][0], _ast["loc"][1], _ast["loc"][2] + 3.2))
        if (_achest - _ct).length < 2.45:
            continue
        _v = _achest - _cp
        _cdist = _v.length
        _proj = _v.dot(_ru)
        if _cdist < 3.45 and (_rlen - _cdist) > 1.8:
            ACTOR_SHOT_HIDE.add((_anm, _cut))
        elif 0.15 < _proj < min(_rlen - 1.85, _rlen * 0.70) and _cdist < 9.2:
            _perp_vec = _v - _ru * _proj
            _horiz = math.hypot(_perp_vec.x, _perp_vec.y)
            if _horiz < (_proj * _tan_h * 0.92 + 1.75):
                ACTOR_SHOT_HIDE.add((_anm, _cut))


TAG_MAX_PER_FRAME = int(os.environ.get("TAG_MAX", "5"))
TAG_DECISION = {}     # (cut, actor, tag text) -> shown?  decided once per shot so tags never flicker mid-shot


def _place_head_tags(cands, cam_d, cam_pos, cut=0):
    """Greedy screen-space declutter: rank tags (newly popped first, then bigger/main-cast, then nearer), project
    each tag's rectangle with the shot camera, and hide any tag that would overlap one already placed (or exceed
    TAG_MAX_PER_FRAME). The decision is cached per shot."""
    if not cands:
        return
    tg = cam_d.get("target")
    fov = float(cam_d.get("fov", 50.0))
    aspect = scene.render.resolution_x / max(1.0, float(scene.render.resolution_y))
    placed = []
    if tg is not None:
        fwd = (Vector(tg) - cam_pos).normalized()
        right = fwd.cross(Vector((0.0, 0.0, 1.0)))
        right = right.normalized() if right.length > 1e-6 else Vector((1.0, 0.0, 0.0))
        up = right.cross(fwd)
        th = math.tan(math.radians(fov) / 2.0)
    order = sorted(cands, key=lambda c: (0 if c[1].get("pop") else 1, -round(float(c[1].get("scale", 1.0)), 2), c[6]))
    for name, ent, grp, tpos, d_cam, sc, cdist in order:
        key = (cut, name, str(ent.get("text", "")))
        ok = len(placed) < TAG_MAX_PER_FRAME
        rect = None
        if ok and tg is not None:
            rel = tpos - cam_pos
            depth = rel.dot(fwd)
            if depth <= 0.3:
                ok = False
            else:
                cx = rel.dot(right) / (depth * th * aspect)
                cy = rel.dot(up) / (depth * th)
                half_w = 0.5 * max(1.35, min(6.2, len(str(ent.get("text", ""))) * 0.245)) * sc / (depth * th * aspect)
                half_h = 0.42 * sc / (depth * th)
                rect = (cx - half_w, cy - half_h, cx + half_w, cy + half_h)
                for r in placed:
                    if rect[0] < r[2] + 0.02 and rect[2] > r[0] - 0.02 and rect[1] < r[3] + 0.015 and rect[3] > r[1] - 0.015:
                        ok = False
                        break
        if key in TAG_DECISION:
            ok = TAG_DECISION[key] and (rect is None or len(placed) < TAG_MAX_PER_FRAME)
        else:
            TAG_DECISION[key] = ok
        if ok:
            if rect is not None:
                placed.append(rect)
            grp.location = tpos
            horiz = max(0.5, math.hypot(d_cam.x, d_cam.y))
            d_clamped = Vector((d_cam.x, d_cam.y, max(-0.38 * horiz, min(0.38 * horiz, d_cam.z))))
            grp.rotation_quaternion = d_clamped.to_track_quat("Z", "Y")
            grp.scale = (sc, sc, sc)
        else:
            grp.scale = (0.0, 0.0, 0.0)
            grp.location = (0.0, 0.0, -999.0)


# visibility of children follows root via a handler (hide_render does not inherit)
def _apply_frame(scn, *_):
    i = max(0, min(len(frames) - 1, scn.frame_current - 1))
    fr = frames[i]
    cut_now = fr.get("cut", 0)
    t_now = (scn.frame_current - 1) / data["fps"]
    t_act = float(fr.get("t_act", t_now))
    t_wx = float(fr.get("t_wx", t_now))
    flash_amt = float(fr.get("flash", 0.0))
    scn.view_settings.exposure = float(LOOK.get("exposure", 0.0)) + flash_amt * 1.35
    cam_pos = Vector(fr["cam"]["pos"])
    tg_raw = fr["cam"].get("target")
    cam_rlen = (Vector(tg_raw) - cam_pos).length if tg_raw else 20.0
    _tag_cands = []
    for name, st in fr["actors"].items():
        vis = st.get("vis", True) and ((name, cut_now) not in ACTOR_SHOT_HIDE)
        want_hide = not vis
        for ob in rigs[name]["collection"].objects:
            if ob.hide_render != want_hide:
                ob.hide_render = want_hide
        for objs, t0, t1 in HELD.get(name, []):
            hide_h = not (vis and t0 <= t_act <= t1)
            for o in objs:
                if o.hide_render != hide_h:
                    o.hide_render = hide_h
        if name in HEAD_TAGS_3D:
            entries_built = HEAD_TAGS_3D[name]
            active_idx = 0
            for idx_e, (ent, _grp, _cobjs, _ph) in enumerate(entries_built):
                if ent["t"] <= t_act + 1e-4:
                    active_idx = idx_e
            lx, ly, lz = st["loc"]
            act_cam_d = (Vector((lx, ly, lz + 3.5)) - cam_pos).length
            tag_depth_ok = (cam_rlen >= 10.5) or (act_cam_d <= cam_rlen + 3.6)
            for idx_e, (ent, grp, _cobjs, ph) in enumerate(entries_built):
                show_t = vis and tag_depth_ok and (idx_e == active_idx)
                if show_t:
                    hz = lz + ACTOR_HEAD_TOP.get(name, 5.3) + 0.72 + 0.055 * math.sin(t_act * 2.7 + ph)
                    tpos = Vector((lx, ly, hz))
                    d_cam = cam_pos - tpos
                    cdist = max(3.5, d_cam.length)
                    sc = float(ent.get("scale", 1.0)) * max(0.76, min(1.32, cdist / 14.0))
                    if ent.get("pop") and 0.0 <= (t_act - ent["t"]) < 0.34:
                        u_p = (t_act - ent["t"]) / 0.34
                        sc *= (0.25 + 1.07 * math.sin(math.pi * min(1.0, u_p * 0.78))) if u_p < 0.65 else (1.0 + 0.24 * (1.0 - u_p) / 0.35)
                    _tag_cands.append((name, ent, grp, tpos, d_cam, sc, cdist))
                else:
                    grp.scale = (0.0, 0.0, 0.0)
                    grp.location = (0.0, 0.0, -999.0)
        if name in HOLES:
            root, objs = HOLES[name]
            depth = -st["loc"][2]
            show = vis and depth > 0.08
            hide_hole = not show
            for o in objs:
                if o.hide_render != hide_hole:
                    o.hide_render = hide_hole
            if show:
                rad = 1.35 + 0.25 * min(1.0, depth / 2.0) + 0.25 * st.get("girth", 0.0)
                root.location = (st["loc"][0], st["loc"][1], HOLE_Z.get((name, scn.frame_current), 0.0))
                root.scale = (rad, rad, 1.0)
        if name in BUGS:
            _bug_update(name, st, vis, t_act)
        if name in BELLY:
            g = st.get("girth", 0.0)
            hide_b = (not vis) or g < 0.03
            if BELLY[name].hide_render != hide_b:
                BELLY[name].hide_render = hide_b
            if not hide_b:
                BELLY[name].scale = (1.0 + 0.22 * g, 1.0 + 1.25 * g, 0.92 - 0.05 * g)   # x wide, y = belly out
        fn = st.get("face")
        if name in face_nodes:
            node, orig = face_nodes[name]
            tgt_img = (face_image(fn) if fn else None) or orig   # None = the avatar's own face
            if node.image != tgt_img:
                node.image = tgt_img
    _place_head_tags(_tag_cands, fr["cam"], cam_pos, cut_now)
    _update_world_weather(t_wx, fr["cam"].get("target"))
    bsets.update_effects(scn.frame_current, data, fr)
    bsets.update_cutaways(fr["cam"]["pos"], fr["cam"].get("target"))
    bsets.apply_shot_hides(fr.get("cut", 0), t_act)   # per shot, never mid-shot


bsets.build_effects(data)
import blender_vfx  # noqa: E402
blender_vfx.build_vfx(data)
bsets.precompute_shot_hides(frames, data["fps"])
HOLE_Z = {}                         # (actor, frame) -> floor height under that actor's hole
for _fi, _fr in enumerate(frames):
    for _n in HOLES:
        _st = _fr["actors"].get(_n)
        if _st and _st["loc"][2] < -0.08:
            HOLE_Z[(_n, _fi + 1)] = _ground_z(_st["loc"][0], _st["loc"][1])
bpy.app.handlers.frame_change_pre.append(_apply_frame)

# linear interpolation between the per-frame keys + strip constant hide_render fcurves that dirty depsgraph
for ob in list(bpy.data.objects) + [cam.data]:
    ad = getattr(ob, "animation_data", None)
    if ad and ad.action:
        try:
            for fc in list(ad.action.fcurves):
                if fc.data_path == "hide_render":
                    vals = {round(kp.co[1]) for kp in fc.keyframe_points}
                    if len(vals) <= 1:
                        if vals:
                            ob.hide_render = bool(next(iter(vals)))
                        ad.action.fcurves.remove(fc)
                    continue
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
        except AttributeError:  # Blender 5 layered actions
            for layer in ad.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            if fc.data_path == "hide_render":
                                for kp in fc.keyframe_points:
                                    kp.interpolation = "CONSTANT"
                                continue
                            for kp in fc.keyframe_points:
                                kp.interpolation = "LINEAR"

try:
    scene.render.use_persistent_data = True
except Exception:
    pass

if (os.environ.get("CPU_FAST") or os.environ.get("CINEMA_HQ")) and not os.environ.get("GPU_HQ"):
    scene.render.use_compositing = False
    scene.view_settings.exposure = float(LOOK.get("exposure", 0.0))
    scene.render.image_settings.compression = 15
    for _m in bpy.data.materials:
        if not _m.use_nodes or _m.get("keep_shader"):
            continue
        _nt = _m.node_tree
        _bsdf = next((n for n in _nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if _bsdf:
            for _lnk in list(_nt.links):
                if _lnk.to_node == _bsdf and _lnk.to_socket.name == "Normal":
                    _nt.links.remove(_lnk)
            _ramps = [n for n in _nt.nodes if n.type == "VALTORGB"]
            if _ramps and any(n.type == "TEX_NOISE" for n in _nt.nodes):
                _c0 = _ramps[0].color_ramp.elements[0].color
                _c1 = _ramps[0].color_ramp.elements[-1].color
                for _lnk in list(_nt.links):
                    if _lnk.to_node == _bsdf and _lnk.to_socket.name == "Base Color":
                        _nt.links.remove(_lnk)
                _bsdf.inputs["Base Color"].default_value = tuple((_c0[k] + _c1[k]) * 0.5 for k in range(4))
    if scene.world and scene.world.use_nodes:
        for _wn in scene.world.node_tree.nodes:
            if _wn.type == "TEX_NOISE":
                _wn.inputs["Detail"].default_value = 1.5 if os.environ.get("CINEMA_HQ") else 1.0

os.makedirs(outdir, exist_ok=True)
scene.render.filepath = os.path.join(outdir, "")
scene.render.use_file_extension = True
print("LOOK", LOOK["name"], "quality", QUALITY, "dof", "auto" if DOF == 0 else DOF)
bpy.ops.render.render(animation=True)
print("RENDERED", scene.frame_start, scene.frame_end, "->", outdir)
