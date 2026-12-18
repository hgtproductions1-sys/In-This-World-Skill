"""Export coarse set collision boxes for the shot planner (camera line-of-sight + foreground-clutter checks).

    blender -b --python bounce/tools/export_collide.py -- <set_name> [<set_name> ...]

Builds each saved set exactly like blender_render.py does, splits every mesh into loose parts (Batch merges hundreds
of boxes into one mesh per material, GLB props are separate objects) and writes the world AABB of every solid part
that can stand between a camera and an actor to render/setlib/<set>.collide.json:
    {"boxes": [[x0, y0, z0, x1, y1, z1], ...]}
Floors, ceilings-of-the-sky (vista far away), tiny trim and flat decals are dropped.
"""
import json
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BOUNCE = os.path.dirname(HERE)
ROOT = os.path.dirname(BOUNCE)
sys.path.insert(0, os.path.join(ROOT, "blender"))
sys.path.insert(0, os.path.join(BOUNCE, "render"))
import sets as bsets  # noqa: E402

REACH = 48.0          # only geometry within this radius of the stage centre matters to camera framing


def loose_parts(ob):
    me = ob.data
    nv = len(me.vertices)
    if nv == 0:
        return []
    co = np.empty(nv * 3, dtype=np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    M = np.array(ob.matrix_world)
    w = co @ M[:3, :3].T + M[:3, 3]
    parent = np.arange(nv)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    ne = len(me.edges)
    if ne:
        ev = np.empty(ne * 2, dtype=np.int64)
        me.edges.foreach_get("vertices", ev)
        for a, b in ev.reshape(-1, 2):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
    roots = np.array([find(i) for i in range(nv)])
    out = []
    for r in np.unique(roots):
        p = w[roots == r]
        out.append((p.min(0), p.max(0)))
    return out


def keep(lo, hi):
    sx, sy, sz = hi - lo
    if hi[2] < 0.9 or sz < 0.35:                 # floors, rugs, decals, curbs
        return False
    if max(sx, sy) > 30.0 and lo[2] < 0.3 and sz < 4.0:   # ground slabs / causeways
        return False
    if max(sx, sy, sz) < 0.45:                   # trim, studs, sparks
        return False
    cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    if (cx * cx + cy * cy) ** 0.5 > REACH:
        return False
    return True


def export(set_name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    look = bsets.look_for(set_name, None)
    bsets.build(set_name, scene, look)
    bsets.finish(look)
    bpy.context.view_layer.update()
    boxes = []
    for ob in scene.objects:
        if ob.type != "MESH" or ob.hide_render:
            continue
        nm = ob.name.lower()
        if any(k in nm for k in ("sky", "vista", "cloud", "rain", "fog", "haze", "star", "ground", "floor", "water")):
            continue
        for lo, hi in loose_parts(ob):
            if keep(lo, hi):
                boxes.append([round(float(v), 2) for v in (*lo, *hi)])
    out = os.path.join(BOUNCE, "render", "setlib", set_name + ".collide.json")
    json.dump({"set": set_name, "boxes": boxes}, open(out, "w"))
    print("COLLIDE", set_name, len(boxes), "boxes ->", out, flush=True)


for nm in sys.argv[sys.argv.index("--") + 1:]:
    export(nm)
