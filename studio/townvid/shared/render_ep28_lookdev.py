#!/usr/bin/env python3
"""Render an 8-panel Episode 028 3D Lookdev QA sheet (cast, 12 GLBs, 3 sets, JJK bvfx shaders)."""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from PIL import Image, ImageDraw

STUDIO = Path("/home/antigravity/hgtproductions1-sys/faceless-video-studio")
ENGINE = STUDIO / "town-story-engine"
RENDER_DIR = ENGINE / "bounce" / "render"
ART_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/b7adf685-0d06-4360-ae5e-99701cd710d9")
TMP = Path("/tmp/ep28_lookdev")
TMP.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(RENDER_DIR))
sys.path.insert(0, str(ENGINE / "bounce" / "core"))

import sets as S  # noqa: E402
import proplib as PL  # noqa: E402
import blender_vfx as BVFX  # noqa: E402


def _setup_cam(loc, target, lens=32.0, res=(640, 360)):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "MATERIAL"
    sc.display.shading.show_backface_culling = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    cd = bpy.data.cameras.new("qa_cam")
    cd.lens = lens
    cd.clip_end = 400.0
    co = bpy.data.objects.new("qa_cam", cd)
    sc.collection.objects.link(co)
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    return co


def _render_panel(idx: int, label: str, setup_fn, loc, target, lens=32.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PL._GLB_PROTO_CACHE.clear()
    PL._MATS.clear()
    BVFX._MAT_CACHE.clear()
    setup_fn()
    _setup_cam(loc, target, lens=lens)
    out = TMP / f"p{idx}.png"
    bpy.context.scene.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    return out, label


def _build_hand_weapons():
    import random
    lk = S.look_for("jjk_exorcist_courtyard")
    # Dark neutral floor + 6 hand weapons/relics lined up clearly
    B = S.Batch("floor")
    B.box((0, 0, -0.05), (22, 10, 0.1), S.mat("fl", "#202532", 0.6))
    B.build()
    items = ["cursed_finger_relic", "talisman_seal_box", "slaughter_cursed_dagger",
             "exorcist_iron_hammer", "cursed_resonance_nail", "inverted_heaven_halberd"]
    for i, nm in enumerate(items):
        o = PL.build(nm)
        o.location = (-5.5 + i * 2.2, 0.0, 0.25 if i < 2 else 0.75)
        o.rotation_euler = (math.radians(20), 0.0, math.radians(-20))
        o.scale = (1.35 if i < 2 else 0.95,) * 3


def _build_structures():
    B = S.Batch("floor")
    B.box((0, 0, -0.05), (36, 18, 0.1), S.mat("fl", "#202532", 0.6))
    B.build()
    specs = [
        ("jade_shadow_wolf", (-9.5, 0.0, 0.0), 32, 1.15),
        ("stone_toro_lantern", (-5.2, -1.0, 0.0), 0, 1.15),
        ("floating_ofuda_pillar", (-2.2, -1.0, 0.0), 0, 1.05),
        ("vermilion_torii_gate", (3.2, -3.5, 0.0), 0, 0.65),
        ("malevolent_skull_shrine", (10.5, -3.0, 0.0), -18, 0.65),
        ("eighteen_relic_holo_map", (2.5, 2.2, 0.0), -15, 0.95),
    ]
    for nm, loc, yw, sc in specs:
        o = PL.build(nm)
        o.location = loc
        o.rotation_euler = (0.0, 0.0, math.radians(yw))
        o.scale = (sc, sc, sc)


def _build_set_demo(set_name):
    def _fn():
        lk = S.look_for(set_name)
        S.build(set_name, bpy.context.scene, lk)
    return _fn


def _build_vfx_demo():
    lk = S.look_for("jjk_domain_purgatory")
    S.build("jjk_domain_purgatory", bpy.context.scene, lk)
    frames = [{"t": i / 24.0, "actors": {}} for i in range(24)]
    effects = [
        {"kind": "bvfx_black_flash", "at": 0.0, "dur": 1.0, "pos": [0.0, 0.0, 2.6], "radius": 3.8, "color": "#ff1e42"},
        {"kind": "bvfx_domain_barrier", "at": 0.0, "dur": 1.0, "pos": [0.0, -3.0, 0.0], "radius": 26.0, "color": "#dc2626", "vein_color": "#6d28d9"},
    ]
    BVFX.build_vfx({"effects": effects, "frames": frames, "fps": 24})
    bpy.context.scene.frame_set(8)


def _build_cast_preview():
    # Simple R6 mannequin lineup showing 8 custom avatar textures via body.png + face.png
    B = S.Batch("floor")
    B.box((0, 0, -0.05), (26, 10, 0.1), S.mat("fl", "#252c3d", 0.6))
    B.build()
    cast_names = [
        "ren_itadori", "ren_ryomen", "satoru_master", "satoru_unsealed",
        "kaito_shadow", "sora_talisman", "hollow_shrine_curse", "mask_bearer_curse",
    ]
    av_root = ENGINE / "assets" / "avatars"
    import json
    for i, nm in enumerate(cast_names):
        x = -8.75 + i * 2.5
        av_d = av_root / nm
        aj = json.loads((av_d / "avatar.json").read_text())
        h = aj.get("height", 1.0)
        head_c = aj["parts"]["Head"]["color"]
        # Head with face.png
        m_face = bpy.data.materials.new(f"mf_{nm}")
        m_face.use_nodes = True
        bsdf = m_face.node_tree.nodes.get("Principled BSDF")
        tex = m_face.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(av_d / "face.png"))
        m_face.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        # Simple colored torso from outfit dominant color
        m_hd = S.mat(f"hd_{nm}", "#%02x%02x%02x" % tuple(int(max(0, min(1, c)) * 255) for c in head_c), 0.5)
        body_colors = {
            "ren_itadori": "#1f2940", "ren_ryomen": "#28121c", "satoru_master": "#19213a",
            "satoru_unsealed": "#1e3a5f", "kaito_shadow": "#10322b", "sora_talisman": "#24304a",
            "hollow_shrine_curse": "#dbd5cb", "mask_bearer_curse": "#3c1854",
        }
        B2 = S.Batch(f"c_{nm}")
        B2.box((x, 0, 1.0 * h), (1.4, 0.8, 2.0 * h), S.mat(f"lg_{nm}", "#141824", 0.55))
        B2.box((x, 0, 3.0 * h), (1.5, 0.85, 1.9 * h), S.mat(f"tr_{nm}", body_colors[nm], 0.5))
        B2.box((x, 0, 4.55 * h), (1.05, 1.05, 1.05), m_hd)
        B2.build()


def main():
    panels = [
        (0, "1. 6 JJK Hand Weapons & Relics (GLB)", _build_hand_weapons, (0.0, 9.5, 3.6), (0.0, 0.0, 0.8), 32),
        (1, "2. Wolf, Torii, Shrine, Lantern, Pillar, Holo Map", _build_structures, (0.5, 18.5, 6.2), (0.5, -1.0, 2.0), 30),
        (2, "3. Set: jjk_exorcist_courtyard (Open +Y)", _build_set_demo("jjk_exorcist_courtyard"), (0.0, 16.5, 7.2), (0.0, -8.5, 2.6), 28),
        (3, "4. Set: jjk_weeping_torii_womb (Open +Y)", _build_set_demo("jjk_weeping_torii_womb"), (0.0, 14.5, 5.2), (0.0, -9.0, 2.8), 28),
        (4, "5. Set: jjk_domain_purgatory (Open +Y)", _build_set_demo("jjk_domain_purgatory"), (0.0, 16.5, 6.5), (0.0, -8.5, 3.0), 28),
        (5, "6. VFX: Black-Flash + Domain Barrier", _build_vfx_demo, (0.0, 15.0, 5.5), (0.0, -2.0, 2.8), 26),
        (6, "7. Cast Silhouette & Heights (8 of 16)", _build_cast_preview, (0.0, 15.0, 4.2), (0.0, 0.0, 2.4), 32),
        (7, "8. CC0 Lantern.glb (Khronos CC0)", lambda: (lambda o: (setattr(o, "location", (0, 0, 0)), setattr(o, "scale", (0.28, 0.28, 0.28))))(PL.cc0_jjk("Lantern")), (0.0, 10.5, 5.2), (0.0, 0.0, 3.8), 34),
    ]
    outs = []
    for idx, lbl, fn, loc, tgt, lens in panels:
        try:
            p, l = _render_panel(idx, lbl, fn, loc, tgt, lens)
            outs.append((p, l))
            print(f"[lookdev] Rendered panel {idx}: {l}")
        except Exception as exc:
            print(f"[lookdev] ERROR panel {idx} ({lbl}): {exc}")

    # Stitch 4x2 contact sheet
    w, h = 640, 360
    sheet = Image.new("RGB", (w * 2, h * 4), (16, 20, 28))
    dr = ImageDraw.Draw(sheet)
    for i, (p, lbl) in enumerate(outs):
        if p.exists():
            im = Image.open(p).convert("RGB").resize((w, h))
            x, y = (i % 2) * w, (i // 2) * h
            sheet.paste(im, (x, y))
            dr.rectangle((x + 6, y + 6, x + 460, y + 32), fill=(10, 14, 22))
            dr.text((x + 12, y + 12), lbl, fill=(248, 250, 252))
    out_jpg = ART_DIR / "ep28_3d_assets_and_sets_qa.jpg"
    sheet.save(out_jpg, quality=92)
    print(f"[lookdev] Saved {out_jpg}")


if __name__ == "__main__":
    main()
