#!/usr/bin/env python3
"""Offline Anime/Manhwa Custom R6 Character Builder (Ep21–Ep25).

Generates 13 distinct anime/manhwa R6 characters into BOTH:
  - town-story-engine/assets/avatars_classic/<name>/
  - town-story-engine/assets/avatars/<name>/

Uses rbx.outfit.paint_atlas (scale=2, 2048x1024) with our new anime styles
(mage_coat, haori, armor_plate, trench_chrono, greaves) + real cached Roblox R6
hair/beard/horn/glasses meshes re-tinted to crisp anime palettes + custom R6 heights.
"""
from __future__ import annotations

import copy
import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

STUDIO = Path(__file__).resolve().parents[2]
ENGINE = STUDIO / "town-story-engine"
sys.path.insert(0, str(ENGINE))

from rbx import composite, outfit  # noqa: E402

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
    # Preserve shading contrast across hair strands while shifting hue/color cleanly
    shaded = np.clip((0.28 + 0.95 * lum) * bright, 0.0, 1.35)
    tgt = np.array(hex_rgb01(target_hex), dtype=np.float32).reshape((1, 1, 3))
    recolored = np.clip(shaded * tgt, 0.0, 1.0)
    mixed = np.clip(rgb * (1.0 - strength) + recolored * strength, 0.0, 1.0)
    out = np.concatenate([mixed, alpha], axis=-1)
    Image.fromarray((out * 255.0).astype(np.uint8), mode="RGBA").save(dst_png)


CHARACTERS = [
    # Ep21: The Zero-Page Grimoire
    dict(
        name="ren_mage",
        height=1.00,
        skin="#F6D3B8",
        donors=[("theo", 106533599599015, "#DCE8FA", 0.88, 1.15)],  # silver-ice tousled anime hair
        outfit=dict(
            top=dict(style="mage_coat", color="#16203A", trim="#67E8F9", inner="#F1F5F9"),
            bottom=dict(style="greaves", color="#0F172A", shoes="#1E293B", sole="#38BDF8"),
        ),
    ),
    dict(
        name="seraphina",
        height=1.00,
        skin="#F8D8C0",
        donors=[("nora", 10154313766, "#E9D5FF", 0.86, 1.15)],  # lavender-silver archmage hair
        outfit=dict(
            top=dict(style="mage_coat", color="#4C1D95", trim="#FACC15", inner="#FAF5FF"),
            bottom=dict(style="greaves", color="#2E1065", shoes="#4C1D95", sole="#FACC15"),
        ),
    ),
    dict(
        name="varian",
        height=1.18,
        skin="#F1C9AC",
        donors=[("doctor", 11111488248, "#FEF08A", 0.85, 1.18)],  # Grand Inquisitor platinum-gold hair
        outfit=dict(
            top=dict(style="armor_plate", color="#F8FAFC", trim="#EAB308", inner="#FFFFFF"),
            bottom=dict(style="greaves", color="#E2E8F0", shoes="#F8FAFC", sole="#CA8A04"),
        ),
    ),
    # Ep22: The Shadow Sync Raid
    dict(
        name="kael",
        height=1.03,
        skin="#F3CEB2",
        donors=[("kai", 78195816190825, "#1E1B38", 0.88, 0.95)],  # midnight-indigo shadow hunter hair
        outfit=dict(
            top=dict(style="mage_coat", color="#11111D", trim="#A855F7", inner="#1E1B4B"),
            bottom=dict(style="greaves", color="#090910", shoes="#181828", sole="#C084FC"),
        ),
    ),
    dict(
        name="malakor",
        height=1.24,
        skin="#D8C4E8",
        donors=[
            ("jax", 14603381296, "#181024", 0.90, 0.85),
            ("teacher", 14921100234, "#EF4444", 0.88, 1.10),  # blazing crimson demon horns!
        ],
        outfit=dict(
            top=dict(style="armor_plate", color="#140F23", trim="#EF4444", inner="#27173A"),
            bottom=dict(style="greaves", color="#0C0916", shoes="#1F132E", sole="#EF4444"),
        ),
    ),
    # Ep23: The Rusted Sky Blade
    dict(
        name="sora_blade",
        height=1.00,
        skin="#F5D0B4",
        donors=[("milo", 15069727041, "#7F1D1D", 0.88, 1.05)],  # dark-crimson spiky anime swordsman hair
        outfit=dict(
            top=dict(style="haori", color="#991B1B", trim="#FACC15", inner="#1E293B"),
            bottom=dict(style="greaves", color="#111827", shoes="#7F1D1D", sole="#FDE047"),
        ),
    ),
    dict(
        name="elder_rowan",
        height=1.15,
        skin="#ECC2A2",
        donors=[
            ("santa", 115390884320053, "#F1F5F9", 0.65, 1.08),
            ("santa", 9343077757, "#F8FAFC", 0.55, 1.08),  # Kami Whitebeard!
        ],
        outfit=dict(
            top=dict(style="haori", color="#1E3A8A", trim="#F8FAFC", inner="#0F172A"),
            bottom=dict(style="slacks", color="#0F172A", shoes="#334155", sole="#E2E8F0"),
        ),
    ),
    # Ep24: Forty-Seven Seconds Left
    dict(
        name="chronos_kid",
        height=1.00,
        skin="#F5CFB2",
        donors=[("red", 10376960504, "#92400E", 0.82, 1.08)],  # warm chestnut-amber messy courier hair
        outfit=dict(
            top=dict(style="trench_chrono", color="#78350F", trim="#38BDF8", inner="#FEF3C7"),
            bottom=dict(style="greaves", color="#1C1917", shoes="#451A03", sole="#38BDF8"),
        ),
    ),
    dict(
        name="mira",
        height=0.95,
        skin="#F9DAC4",
        donors=[("tess", 74692916709346, "#F472B6", 0.84, 1.16)],  # sakura-pink anime bob hair
        outfit=dict(
            top=dict(style="haori", color="#FDF2F8", trim="#EC4899", inner="#FCE7F3"),
            bottom=dict(style="skirt", color="#BE185D", shoes="#9D174D", sole="#FDF2F8"),
        ),
    ),
    dict(
        name="zephyr",
        height=1.14,
        skin="#EED0BC",
        donors=[
            ("skye", 5645317235, "#38BDF8", 0.88, 1.18),  # electric-cyan swept hair
            ("skye", 13395037201, "#FACC15", 0.65, 1.10),  # gold-rimmed chrono visor glasses
        ],
        outfit=dict(
            top=dict(style="trench_chrono", color="#0F172A", trim="#FACC15", inner="#0284C7"),
            bottom=dict(style="greaves", color="#090D16", shoes="#0F172A", sole="#FACC15"),
        ),
    ),
    # Ep25: The Star-Eater Familiar
    dict(
        name="ash_tamer",
        height=1.00,
        skin="#F4CEB0",
        donors=[("noel", 139952763739095, "#065F46", 0.86, 1.05)],  # deep-emerald spiky summoner hair
        outfit=dict(
            top=dict(style="mage_coat", color="#064E3B", trim="#FACC15", inner="#ECFDF5"),
            bottom=dict(style="greaves", color="#0F172A", shoes="#065F46", sole="#FACC15"),
        ),
    ),
    dict(
        name="lyra",
        height=1.02,
        skin="#F8D6BC",
        donors=[("belle", 76933646020995, "#FDE047", 0.80, 1.12)],  # golden Valkyrie ponytail
        outfit=dict(
            top=dict(style="armor_plate", color="#EFF6FF", trim="#38BDF8", inner="#FFFFFF"),
            bottom=dict(style="greaves", color="#1E3A8A", shoes="#F8FAFC", sole="#FACC15"),
        ),
    ),
    # Shared High-Rank Academy / Guild Rival
    dict(
        name="raiden",
        height=1.06,
        skin="#F3CCB0",
        donors=[("ben", 119537025570923, "#F59E0B", 0.88, 1.15)],  # blazing amber-gold rival hair
        outfit=dict(
            top=dict(style="armor_plate", color="#7F1D1D", trim="#FACC15", inner="#1E293B"),
            bottom=dict(style="greaves", color="#111827", shoes="#7F1D1D", sole="#FACC15"),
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
        print(f"[OK] Built custom anime R6 character: {nm:14s} (h={spec['height']:.2f}, {len(spec['donors'])} accs)")


if __name__ == "__main__":
    main()
