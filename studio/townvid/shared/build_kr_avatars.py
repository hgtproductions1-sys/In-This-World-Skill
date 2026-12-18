#!/usr/bin/env python3
"""Korean Light Novel Fantasy Action 16-Character Custom R6 Cast Builder (Ep26+ Benchmark).

Generates 8 Named Korean Novel Characters + 8 Citadel Vanguard Knights, Guild Hunters,
Academy Cadets & Abyssal Guards into BOTH:
  - town-story-engine/assets/avatars_classic/<name>/
  - town-story-engine/assets/avatars/<name>/
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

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


CHARACTERS = [
    # 1. Kang Seo-Jin: Protagonist ([0 MANA • NO SPONSOR] -> [MORTAL SWORD SOVEREIGN])
    dict(
        name="seo_jin",
        height=1.02,
        skin="#F4CEB2",
        donors=[("kai", 78195816190825, "#111622", 0.90, 0.92)],  # jet-black windswept Korean hunter hair
        outfit=dict(
            top=dict(style="trench_chrono", color="#151B28", trim="#38BDF8", inner="#0B0F19"),
            bottom=dict(style="greaves", color="#0B0F17", shoes="#1E293B", sole="#38BDF8"),
        ),
    ),
    # 2. Han Seo-Yeon: Loyal Childhood Friend ([A-RANK: AEGIS SAINTESS])
    dict(
        name="seo_yeon",
        height=1.00,
        skin="#F9DAC4",
        donors=[("belle", 76933646020995, "#E2EEFF", 0.86, 1.16)],  # silver-ice Valkyrie/Saintess ponytail
        outfit=dict(
            top=dict(style="armor_plate", color="#F1F7FF", trim="#38BDF8", inner="#DBEAFE"),
            bottom=dict(style="greaves", color="#1E3A8A", shoes="#F8FAFC", sole="#FACC15"),
        ),
    ),
    # 3. Baek Tae-Min: Arrogant Guild Heir ([SSS-RANK: SUN APOSTLE])
    dict(
        name="tae_min",
        height=1.07,
        skin="#F2CBB0",
        donors=[
            ("doctor", 11111488248, "#FACC15", 0.86, 1.16),  # blazing golden aristocrat hair
            ("skye", 13395037201, "#FDE047", 0.70, 1.12),    # golden Constellation visor rim
        ],
        outfit=dict(
            top=dict(style="armor_plate", color="#991B1B", trim="#FACC15", inner="#FEF08A"),
            bottom=dict(style="greaves", color="#450A0A", shoes="#B91C1C", sole="#FDE047"),
        ),
    ),
    # 4. Guildmaster Kang Dae-Ho: Grizzled Citadel Commander ([SS-RANK: IRON VANGUARD])
    dict(
        name="guildmaster_kang",
        height=1.14,
        skin="#E9BE9E",
        donors=[
            ("ben", 119537025570923, "#CBD5E1", 0.85, 1.06),  # steel-silver veteran hair
            ("santa", 9343077757, "#94A3B8", 0.72, 0.96),     # iron-grey commander beard
        ],
        outfit=dict(
            top=dict(style="armor_plate", color="#1E293B", trim="#EAB308", inner="#0F172A"),
            bottom=dict(style="greaves", color="#0F172A", shoes="#334155", sole="#EAB308"),
        ),
    ),
    # 5. Vice-Captain Park Jin-Woo ([S-RANK: STORM LANCER])
    dict(
        name="jin_woo",
        height=1.05,
        skin="#F3CCB0",
        donors=[("milo", 15069727041, "#0D9488", 0.86, 1.06)],
        outfit=dict(
            top=dict(style="mage_coat", color="#0F292E", trim="#2DD4BF", inner="#134E4A"),
            bottom=dict(style="greaves", color="#09151A", shoes="#115E59", sole="#5EEAD4"),
        ),
    ),
    # 6. Arch-Mage Choi Yu-Na ([S-RANK: STARLIGHT WEAVER])
    dict(
        name="yu_na",
        height=0.99,
        skin="#F8D6BE",
        donors=[("nora", 10154313766, "#C084FC", 0.86, 1.14)],
        outfit=dict(
            top=dict(style="mage_coat", color="#2E1065", trim="#F0ABFC", inner="#FAF5FF"),
            bottom=dict(style="greaves", color="#1E1B4B", shoes="#4C1D95", sole="#E879F9"),
        ),
    ),
    # 7. Abyssal Monarch Vaelkor ([MYTH-RANK: ABYSSAL MONARCH])
    dict(
        name="vaelkor_monarch",
        height=1.34,
        skin="#C8B6DC",
        donors=[
            ("jax", 14603381296, "#0B0814", 0.92, 0.82),
            ("teacher", 14921100234, "#DC2626", 0.90, 1.15),  # molten blood-crimson Monarch horns
        ],
        outfit=dict(
            top=dict(style="armor_plate", color="#09070F", trim="#EF4444", inner="#450A0A"),
            bottom=dict(style="greaves", color="#05040A", shoes="#1F0B18", sole="#EF4444"),
        ),
    ),
    # 8. Abyssal Gate Commander Kaelos ([S-RANK: ABYSSAL KNIGHT])
    dict(
        name="dread_knight",
        height=1.18,
        skin="#BFAFD4",
        donors=[
            ("noel", 139952763739095, "#1E1233", 0.90, 0.88),
            ("teacher", 14921100234, "#A855F7", 0.88, 1.08),
        ],
        outfit=dict(
            top=dict(style="armor_plate", color="#160F29", trim="#A855F7", inner="#2E1065"),
            bottom=dict(style="greaves", color="#0B0716", shoes="#1E1338", sole="#C084FC"),
        ),
    ),
    # 9–16. Citadel Vanguard Knights, Guild Raid Hunters, Academy Cadets & Abyssal Minions
    dict(
        name="kr_vanguard_a",
        height=1.06,
        skin="#F1C8AC",
        donors=[("red", 10376960504, "#1E293B", 0.86, 0.95)],
        outfit=dict(
            top=dict(style="armor_plate", color="#334155", trim="#93C5FD", inner="#1E293B"),
            bottom=dict(style="greaves", color="#1E293B", shoes="#475569", sole="#93C5FD"),
        ),
    ),
    dict(
        name="kr_vanguard_b",
        height=1.08,
        skin="#ECC2A4",
        donors=[("theo", 106533599599015, "#3F2E21", 0.84, 0.95)],
        outfit=dict(
            top=dict(style="armor_plate", color="#44403C", trim="#F59E0B", inner="#292524"),
            bottom=dict(style="greaves", color="#1C1917", shoes="#44403C", sole="#F59E0B"),
        ),
    ),
    dict(
        name="kr_hunter_a",
        height=1.02,
        skin="#F3CCB0",
        donors=[("ben", 119537025570923, "#451A03", 0.84, 0.96)],
        outfit=dict(
            top=dict(style="trench_chrono", color="#3B1219", trim="#F87171", inner="#1F1218"),
            bottom=dict(style="greaves", color="#181216", shoes="#3B1219", sole="#F87171"),
        ),
    ),
    dict(
        name="kr_hunter_b",
        height=1.01,
        skin="#F4CEB2",
        donors=[("skye", 5645317235, "#1E293B", 0.86, 0.98)],
        outfit=dict(
            top=dict(style="haori", color="#1E3A2F", trim="#6EE7B7", inner="#0F172A"),
            bottom=dict(style="greaves", color="#0F172A", shoes="#1E3A2F", sole="#6EE7B7"),
        ),
    ),
    dict(
        name="kr_hunter_c",
        height=1.02,
        skin="#F7D5BC",
        donors=[("tess", 74692916709346, "#312E81", 0.86, 1.08)],
        outfit=dict(
            top=dict(style="mage_coat", color="#1E1B4B", trim="#818CF8", inner="#E0E7FF"),
            bottom=dict(style="greaves", color="#0F172A", shoes="#312E81", sole="#818CF8"),
        ),
    ),
    dict(
        name="kr_cadet_a",
        height=0.99,
        skin="#F5D0B5",
        donors=[("kai", 78195816190825, "#27272A", 0.86, 0.96)],
        outfit=dict(
            top=dict(style="mage_coat", color="#1E3A8A", trim="#F8FAFC", inner="#EFF6FF"),
            bottom=dict(style="greaves", color="#0F172A", shoes="#1E3A8A", sole="#93C5FD"),
        ),
    ),
    dict(
        name="kr_cadet_b",
        height=0.98,
        skin="#F9DAC4",
        donors=[("belle", 76933646020995, "#3F2A1D", 0.84, 1.04)],
        outfit=dict(
            top=dict(style="mage_coat", color="#1E3A8A", trim="#FACC15", inner="#EFF6FF"),
            bottom=dict(style="greaves", color="#0F172A", shoes="#1E3A8A", sole="#FACC15"),
        ),
    ),
    dict(
        name="kr_abyss_guard",
        height=1.15,
        skin="#A89CC0",
        donors=[("teacher", 14921100234, "#991B1B", 0.90, 1.02)],
        outfit=dict(
            top=dict(style="armor_plate", color="#180D18", trim="#DC2626", inner="#2D0F16"),
            bottom=dict(style="greaves", color="#0D080E", shoes="#261019", sole="#DC2626"),
        ),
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

        for root_dir in (CLASSIC_DIR, AVATAR_DIR):
            out = root_dir / nm
            out.mkdir(parents=True, exist_ok=True)
            atlas.save(out / "body.png")
            Image.open(face_src).convert("RGBA").save(out / "face.png")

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
            (out / "avatar.json").write_text(json.dumps(av_json), encoding="utf-8")
        print(f"[OK] Built Korean Light Novel R6 character: {nm:18s} (h={spec['height']:.2f}, {len(spec['donors'])} accs)")


if __name__ == "__main__":
    main()
