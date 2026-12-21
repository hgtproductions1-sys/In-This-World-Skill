#!/usr/bin/env python3
"""Episode 028 — Jujutsu Kaisen-Inspired 16-Character Custom Anime R6 Cast Builder.

Builds 16 bespoke R6 avatars with custom painted 512x512 uniforms, cursed markings,
blindfolds, porcelain Noh masks, patchwork stitches, and donor hair/horn accessories
into BOTH:
  - town-story-engine/assets/avatars_classic/<name>/
  - town-story-engine/assets/avatars/<name>/
so custom anime outfits ALWAYS load regardless of the PAINTED environment flag.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

STUDIO = Path(__file__).resolve().parents[2]
ENGINE = STUDIO / "town-story-engine"
sys.path.insert(0, str(ENGINE))

from rbx import outfit  # noqa: E402

CLASSIC_DIR = ENGINE / "assets" / "avatars_classic"
AVATAR_DIR = ENGINE / "assets" / "avatars"


def hex_rgb01(h: str) -> list[float]:
    h = h.lstrip("#")
    return [round(int(h[i:i + 2], 16) / 255.0, 4) for i in (0, 2, 4)]


def tint_texture(src_png: Path, dst_png: Path, target_hex: str, strength: float = 0.85, bright: float = 1.05) -> None:
    im = Image.open(src_png).convert("RGBA")
    arr = np.asarray(im, dtype=np.float32) / 255.0
    rgb = arr[..., :3]
    alpha = arr[..., 3:4]
    lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])[..., None]
    shaded = np.clip((0.26 + 0.96 * lum) * bright, 0.0, 1.35)
    tgt = np.array(hex_rgb01(target_hex), dtype=np.float32).reshape((1, 1, 3))
    recolored = np.clip(shaded * tgt, 0.0, 1.0)
    mixed = np.clip(rgb * (1.0 - strength) + recolored * strength, 0.0, 1.0)
    out = np.concatenate([mixed, alpha], axis=-1)
    Image.fromarray((out * 255.0).astype(np.uint8), mode="RGBA").save(dst_png)


def paint_custom_face(base_face_path: Path, mode: str | None) -> Image.Image:
    im = Image.open(base_face_path).convert("RGBA")
    if not mode:
        return im
    w, h = im.size
    d = ImageDraw.Draw(im)

    if mode == "ryomen":
        # Crimson inner eyes + black Sukuna cursed facial bands & nose bridge bar
        d.line([(int(w * 0.16), int(h * 0.24)), (int(w * 0.84), int(h * 0.24))], fill=(18, 12, 18, 255), width=max(4, h // 42))
        for cx in (0.31, 0.69):
            d.ellipse((int(w * (cx - 0.075)), int(h * 0.34), int(w * (cx + 0.075)), int(h * 0.49)), fill=(220, 28, 52, 255), outline=(15, 10, 15, 255), width=max(2, h // 90))
            d.ellipse((int(w * (cx - 0.025)), int(h * 0.39), int(w * (cx + 0.025)), int(h * 0.44)), fill=(255, 224, 160, 255))
            # Curved cheek cursed marks
            d.line([(int(w * (cx - 0.11)), int(h * 0.56)), (int(w * (cx + 0.11)), int(h * 0.59))], fill=(18, 12, 18, 255), width=max(3, h // 48))
            d.line([(int(w * (cx - 0.07)), int(h * 0.66)), (int(w * (cx + 0.07)), int(h * 0.68))], fill=(18, 12, 18, 255), width=max(3, h // 56))
        # Forehead diamond mark
        d.polygon([(w * 0.50, h * 0.13), (w * 0.55, h * 0.22), (w * 0.50, h * 0.29), (w * 0.45, h * 0.22)], fill=(20, 14, 22, 255))

    elif mode == "blindfold":
        # Sleek matte-black Satoru blindfold band covering upper eyes
        d.rectangle((0, int(h * 0.24), w, int(h * 0.54)), fill=(14, 16, 22, 255))
        d.line([(0, int(h * 0.26)), (w, int(h * 0.26))], fill=(46, 56, 78, 255), width=max(2, h // 90))
        d.line([(0, int(h * 0.52)), (w, int(h * 0.52))], fill=(30, 38, 56, 255), width=max(2, h // 90))
        # Subtle confident smirk
        d.arc((int(w * 0.36), int(h * 0.62), int(w * 0.64), int(h * 0.78)), start=15, end=155, fill=(32, 22, 24, 255), width=max(3, h // 64))

    elif mode == "six_eyes":
        # Luminous cyan Six-Eyes iris + white sky sheen
        for cx in (0.31, 0.69):
            d.ellipse((int(w * (cx - 0.095)), int(h * 0.32), int(w * (cx + 0.095)), int(h * 0.51)), fill=(224, 247, 255, 255), outline=(15, 23, 42, 255), width=max(3, h // 72))
            d.ellipse((int(w * (cx - 0.060)), int(h * 0.35), int(w * (cx + 0.060)), int(h * 0.48)), fill=(56, 189, 248, 255))
            d.ellipse((int(w * (cx - 0.024)), int(h * 0.39), int(w * (cx + 0.024)), int(h * 0.44)), fill=(14, 116, 144, 255))
            d.ellipse((int(w * (cx + 0.01)), int(h * 0.35), int(w * (cx + 0.05)), int(h * 0.39)), fill=(255, 255, 255, 255))

    elif mode == "noh_mask":
        # Eerie white porcelain Noh mask with vertical black eye slits & crimson tears
        d.rounded_rectangle((int(w * 0.14), int(h * 0.08), int(w * 0.86), int(h * 0.90)), radius=int(w * 0.22), fill=(238, 236, 242, 255), outline=(52, 42, 68, 255), width=max(4, h // 48))
        for cx in (0.34, 0.66):
            d.ellipse((int(w * (cx - 0.08)), int(h * 0.33), int(w * (cx + 0.08)), int(h * 0.45)), fill=(22, 14, 30, 255))
            d.line([(int(w * cx), int(h * 0.45)), (int(w * cx), int(h * 0.72))], fill=(185, 28, 52, 255), width=max(4, h // 42))
        d.line([(int(w * 0.34), int(h * 0.72)), (int(w * 0.50), int(h * 0.78)), (int(w * 0.66), int(h * 0.72))], fill=(28, 16, 36, 255), width=max(4, h // 46))

    elif mode == "hollow_curse":
        # Bone-white skull visage with glowing magenta slits & jagged jaw
        d.rectangle((0, 0, w, h), fill=(228, 224, 218, 255))
        for cx in (0.30, 0.70):
            d.polygon([(w * (cx - 0.12), h * 0.32), (w * (cx + 0.10), h * 0.38), (w * (cx + 0.04), h * 0.50), (w * (cx - 0.10), h * 0.46)], fill=(18, 12, 22, 255))
            d.ellipse((int(w * (cx - 0.035)), int(h * 0.38), int(w * (cx + 0.035)), int(h * 0.45)), fill=(244, 63, 198, 255))
        d.rectangle((int(w * 0.22), int(h * 0.64), int(w * 0.78), int(h * 0.80)), fill=(24, 14, 28, 255))
        for tx in range(5):
            xx = int(w * (0.28 + tx * 0.105))
            d.line([(xx, int(h * 0.64)), (xx, int(h * 0.80))], fill=(228, 224, 218, 255), width=max(3, w // 64))

    elif mode == "malakor_stitch":
        # Patchwork stitch lines across nose/cheeks + heterochromatic amber/cyan eyes
        d.line([(int(w * 0.12), int(h * 0.55)), (int(w * 0.88), int(h * 0.55))], fill=(30, 26, 38, 255), width=max(3, h // 56))
        for sx in np.linspace(0.18, 0.82, 7):
            d.line([(int(w * sx), int(h * 0.50)), (int(w * sx), int(h * 0.60))], fill=(30, 26, 38, 255), width=max(2, w // 96))
        d.ellipse((int(w * 0.22), int(h * 0.33), int(w * 0.39), int(h * 0.49)), fill=(250, 204, 21, 255), outline=(20, 18, 28, 255), width=max(2, h // 85))
        d.ellipse((int(w * 0.61), int(h * 0.33), int(w * 0.78), int(h * 0.49)), fill=(56, 189, 248, 255), outline=(20, 18, 28, 255), width=max(2, h // 85))
        d.arc((int(w * 0.30), int(h * 0.62), int(w * 0.70), int(h * 0.80)), start=10, end=170, fill=(24, 18, 28, 255), width=max(4, h // 50))

    return im


def decorate_atlas(atlas: Image.Image, extra: str | None) -> Image.Image:
    if not extra:
        return atlas
    im = atlas.copy()
    w, h = im.size
    d = ImageDraw.Draw(im)
    if extra == "ren_hoodie":
        # Crimson hoodie collar strip across upper torso + gold button
        d.rectangle((int(w * 0.12), int(h * 0.10), int(w * 0.52), int(h * 0.24)), fill=(220, 38, 38, 255))
        d.ellipse((int(w * 0.30), int(h * 0.26), int(w * 0.35), int(h * 0.31)), fill=(250, 204, 21, 255))
    elif extra == "ryomen_marks":
        # Bold black Sukuna torso/arm cursed bands + crimson aura glint
        for y_f in (0.20, 0.36, 0.56, 0.74):
            d.rectangle((int(w * 0.05), int(h * y_f), int(w * 0.95), int(h * (y_f + 0.032))), fill=(14, 10, 18, 235))
        d.ellipse((int(w * 0.26), int(h * 0.24), int(w * 0.36), int(h * 0.34)), fill=(255, 30, 66, 200))
    elif extra == "hollow_core":
        # Glowing magenta chest core on Hollow Shrine Curse
        d.ellipse((int(w * 0.25), int(h * 0.26), int(w * 0.39), int(h * 0.40)), fill=(244, 63, 198, 255), outline=(255, 224, 250, 255), width=max(2, w // 128))
    return im


CHARACTERS = [
    # 1. Ren Itadori — Protagonist (Null Vessel, 0.0 Cursed Energy)
    dict(
        name="ren_itadori",
        height=1.02,
        skin="#F5CEB2",
        donors=[("kai", 78195816190825, "#F47272", 0.88, 1.18)],
        outfit=dict(
            top=dict(style="trench_chrono", color="#151D30", trim="#DC2626", inner="#B91C1C"),
            bottom=dict(style="greaves", color="#111827", shoes="#DC2626", sole="#F8FAFC"),
        ),
        face_mode=None,
        atlas_extra="ren_hoodie",
    ),
    # 2. Ren Ryomen — Awakened Vessel Form
    dict(
        name="ren_ryomen",
        height=1.04,
        skin="#F0C2A4",
        donors=[("kai", 78195816190825, "#FF6E7A", 0.90, 1.22)],
        outfit=dict(
            top=dict(style="haori", color="#141118", trim="#FF1E42", inner="#F0C2A4"),
            bottom=dict(style="greaves", color="#0F1118", shoes="#DC2626", sole="#18181B"),
        ),
        face_mode="ryomen",
        atlas_extra="ryomen_marks",
    ),
    # 3. Master Satoru — Blindfolded Special-Grade Mentor
    dict(
        name="satoru_master",
        height=1.10,
        skin="#F8DCC8",
        donors=[("doctor", 11111488248, "#F8FAFC", 0.92, 1.28)],
        outfit=dict(
            top=dict(style="trench_chrono", color="#15192B", trim="#38BDF8", inner="#0B0F1A"),
            bottom=dict(style="greaves", color="#111626", shoes="#1E293B", sole="#38BDF8"),
        ),
        face_mode="blindfold",
        atlas_extra=None,
    ),
    # 4. Master Satoru Unsealed — Six-Eyes Climax / Dawn
    dict(
        name="satoru_unsealed",
        height=1.10,
        skin="#F8DCC8",
        donors=[("doctor", 11111488248, "#F8FAFC", 0.92, 1.30)],
        outfit=dict(
            top=dict(style="trench_chrono", color="#181F36", trim="#7DD3FC", inner="#0C1426"),
            bottom=dict(style="greaves", color="#111626", shoes="#1E293B", sole="#7DD3FC"),
        ),
        face_mode="six_eyes",
        atlas_extra=None,
    ),
    # 5. Kaito Shadow — Jade Shadow Wolf Prodigy
    dict(
        name="kaito_shadow",
        height=1.04,
        skin="#F3CCB0",
        donors=[("milo", 15069727041, "#111A2B", 0.90, 0.90)],
        outfit=dict(
            top=dict(style="mage_coat", color="#111827", trim="#10B981", inner="#0B1320"),
            bottom=dict(style="greaves", color="#0B111C", shoes="#1F2937", sole="#10B981"),
        ),
        face_mode=None,
        atlas_extra=None,
    ),
    # 6. Sora Talisman — Iron Hammer & Resonance Nails
    dict(
        name="sora_talisman",
        height=0.99,
        skin="#F8D8C2",
        donors=[("tess", 74692916709346, "#B45309", 0.86, 1.08)],
        outfit=dict(
            top=dict(style="mage_coat", color="#1C2438", trim="#38BDF8", inner="#78350F"),
            bottom=dict(style="greaves", color="#1F2433", shoes="#5A3622", sole="#38BDF8"),
        ),
        face_mode=None,
        atlas_extra=None,
    ),
    # 7. Aoi Friend — Kyoto First-Year Exorcist
    dict(
        name="aoi_friend",
        height=0.98,
        skin="#F9DAC6",
        donors=[("nora", 10154313766, "#8B5CF6", 0.86, 1.12)],
        outfit=dict(
            top=dict(style="mage_coat", color="#1E2238", trim="#FDE047", inner="#F8FAFC"),
            bottom=dict(style="greaves", color="#1E1B4B", shoes="#312E81", sole="#FDE047"),
        ),
        face_mode=None,
        atlas_extra=None,
    ),
    # 8. Grandfather Wasuke — Opening Vow Elder
    dict(
        name="gramps_wasuke",
        height=0.96,
        skin="#EAC4A8",
        donors=[
            ("ben", 119537025570923, "#CBD5E1", 0.88, 1.08),
            ("santa", 9343077757, "#94A3B8", 0.72, 0.96),
        ],
        outfit=dict(
            top=dict(style="haori", color="#475569", trim="#E2E8F0", inner="#CBD5E1"),
            bottom=dict(style="greaves", color="#334155", shoes="#44403C", sole="#94A3B8"),
        ),
        face_mode=None,
        atlas_extra=None,
    ),
    # 9. Head Exorcist Vance — Corrupt Ceremonial Mastermind
    dict(
        name="vance_headmaster",
        height=1.12,
        skin="#EAC0A2",
        donors=[
            ("ben", 119537025570923, "#E2E8F0", 0.86, 1.12),
            ("skye", 13395037201, "#FACC15", 0.70, 1.12),
        ],
        outfit=dict(
            top=dict(style="haori", color="#7F1D1D", trim="#FACC15", inner="#1F1218"),
            bottom=dict(style="greaves", color="#231217", shoes="#450A0A", sole="#FACC15"),
        ),
        face_mode=None,
        atlas_extra=None,
    ),
    # 10. Hollow Shrine Curse — Special-Grade Vault Boss
    dict(
        name="hollow_shrine_curse",
        height=1.36,
        skin="#E5E0D8",
        donors=[
            ("jax", 14603381296, "#1E1624", 0.90, 0.88),
            ("teacher", 14921100234, "#D6D3D1", 0.90, 1.12),
        ],
        outfit=dict(
            top=dict(style="armor_plate", color="#DDD8CF", trim="#EC4899", inner="#1F1624"),
            bottom=dict(style="greaves", color="#27202E", shoes="#DDD8CF", sole="#EC4899"),
        ),
        face_mode="hollow_curse",
        atlas_extra="hollow_core",
    ),
    # 11. Mask Bearer Curse — Porcelain Noh-Mask Torii Boss
    dict(
        name="mask_bearer_curse",
        height=1.22,
        skin="#EDEBF2",
        donors=[("noel", 139952763739095, "#2E1065", 0.90, 0.92)],
        outfit=dict(
            top=dict(style="haori", color="#2E1047", trim="#C084FC", inner="#0F0718"),
            bottom=dict(style="greaves", color="#1A0B29", shoes="#2E1047", sole="#C084FC"),
        ),
        face_mode="noh_mask",
        atlas_extra=None,
    ),
    # 12. Malakor Soul Curse — Stitched Special-Grade Mastermind
    dict(
        name="malakor_soul_curse",
        height=1.18,
        skin="#DCE0E8",
        donors=[
            ("milo", 15069727041, "#94B8D8", 0.88, 1.12),
            ("teacher", 14921100234, "#38BDF8", 0.82, 1.08),
        ],
        outfit=dict(
            top=dict(style="trench_chrono", color="#1C2029", trim="#38BDF8", inner="#0F1118"),
            bottom=dict(style="greaves", color="#111318", shoes="#1E293B", sole="#38BDF8"),
        ),
        face_mode="malakor_stitch",
        atlas_extra=None,
    ),
    # 13-16. Crowd / Thralls / Kyoto Barrier Wardens
    dict(
        name="curse_thrall_a",
        height=1.08,
        skin="#A89EC2",
        donors=[("teacher", 14921100234, "#DC2626", 0.90, 1.06)],
        outfit=dict(
            top=dict(style="armor_plate", color="#1A1020", trim="#EF4444", inner="#0B0710"),
            bottom=dict(style="greaves", color="#0F0814", shoes="#261018", sole="#EF4444"),
        ),
        face_mode="hollow_curse",
        atlas_extra=None,
    ),
    dict(
        name="curse_thrall_b",
        height=1.06,
        skin="#9FA8C8",
        donors=[("noel", 139952763739095, "#312E81", 0.90, 0.90)],
        outfit=dict(
            top=dict(style="armor_plate", color="#18122E", trim="#A855F7", inner="#0C0818"),
            bottom=dict(style="greaves", color="#0D0A1C", shoes="#1E1338", sole="#A855F7"),
        ),
        face_mode="noh_mask",
        atlas_extra=None,
    ),
    dict(
        name="exorcist_warden_a",
        height=1.05,
        skin="#F2CBB0",
        donors=[("red", 10376960504, "#1E293B", 0.86, 0.94)],
        outfit=dict(
            top=dict(style="haori", color="#1E293B", trim="#F8FAFC", inner="#0F172A"),
            bottom=dict(style="greaves", color="#0F172A", shoes="#334155", sole="#F8FAFC"),
        ),
        face_mode=None,
        atlas_extra=None,
    ),
    dict(
        name="exorcist_warden_b",
        height=1.04,
        skin="#F4CEB2",
        donors=[("theo", 106533599599015, "#27272A", 0.86, 0.94)],
        outfit=dict(
            top=dict(style="haori", color="#1E2233", trim="#FACC15", inner="#0F172A"),
            bottom=dict(style="greaves", color="#111827", shoes="#334155", sole="#FACC15"),
        ),
        face_mode=None,
        atlas_extra=None,
    ),
]


def main() -> None:
    base_rig = json.loads((CLASSIC_DIR / "milo" / "avatar.json").read_text(encoding="utf-8"))
    gen_face = ENGINE / "assets" / "generated" / "faces" / "neutral.png"
    face_src = gen_face if gen_face.exists() else (CLASSIC_DIR / "milo" / "face.png")

    for spec in CHARACTERS:
        nm = spec["name"]
        parts = copy.deepcopy(base_rig["parts"])
        parts["Head"]["color"] = hex_rgb01(spec["skin"])
        atlas = outfit.paint_atlas(dict(spec["outfit"], skin=spec["skin"]), scale=2)
        atlas = decorate_atlas(atlas, spec.get("atlas_extra"))
        face_im = paint_custom_face(face_src, spec.get("face_mode"))

        for root_dir in (CLASSIC_DIR, AVATAR_DIR):
            out = root_dir / nm
            out.mkdir(parents=True, exist_ok=True)
            atlas.save(out / "body.png")
            face_im.save(out / "face.png")

            accs = []
            for donor_name, aid, tint_hex, strength, bright in spec["donors"]:
                donor_dir = CLASSIC_DIR / donor_name
                donor_data = json.loads((donor_dir / "avatar.json").read_text(encoding="utf-8"))
                matched = next((a for a in donor_data.get("accessories", []) if a.get("id") == aid), None)
                if matched is None:
                    raise RuntimeError(f"Accessory {aid} not found in {donor_name}")
                acc_copy = copy.deepcopy(matched)
                tex_name = acc_copy.get("texture")
                if tex_name and (donor_dir / tex_name).exists():
                    dst_tex = f"acc_{aid}.png"
                    tint_texture(donor_dir / tex_name, out / dst_tex, tint_hex, strength=strength, bright=bright)
                    acc_copy["texture"] = dst_tex
                    acc_copy["tint"] = [1.0, 1.0, 1.0]
                else:
                    acc_copy["tint"] = hex_rgb01(tint_hex)
                accs.append(acc_copy)

            av_json = dict(
                name=nm,
                rig="R6",
                height=float(spec["height"]),
                parts=parts,
                accessories=accs,
            )
            (out / "avatar.json").write_text(json.dumps(av_json, indent=2), encoding="utf-8")
        print(f"[build_jjk_avatars] OK: {nm:22s} (h={spec['height']:.2f}, face={spec.get('face_mode') or 'std'})")


if __name__ == "__main__":
    main()
