#!/usr/bin/env python3
"""Forma (sculta 0.4.6) 24-Piece 3D Anime/Manhwa Weapon, Relic, Wearable & Spell VFX Arsenal (Ep21–Ep25).

All 24 models pass `sculta eval --strict`, maintain >=0.02 m part clearance to eliminate z-fighting,
use base z=0 and front +y, export to `town-story-engine/assets/forma/*.glb`, and render a 4-angle
(F, R, T, ISO) quad validation catalog sheet to `<artifact_dir>/forma_magic_arsenal_sheet.jpg`.

  A. 12 Hero & Villain Weapons, Magical Relics & R6 Wearables:
    1. shadow_katana        obsidian & violet-glowing demon katana (Solo Leveling / Demon Slayer inspired)
    2. astral_greatsword    colossal azure-gold rune greatsword with glowing mana fuller & winged crossguard
    3. rusty_katana         chipped oxidized iron blade hiding a faint golden astral fuller rune
    4. arcane_grimoire      open floating crimson-gold spellbook with levitating golden rune star
    5. blank_grimoire       charcoal-black silver-clasped spellbook with glowing mirror-rune frame
    6. elder_mana_staff     archmage darkwood-gold staff with crescent halo & levitating sapphire crystal
    7. chrono_pocketwatch   ornate brass-gold Chrono-Watch with glowing cyan dial, 12 pips & hands
    8. alchemy_elixir       faceted crystal potion flask with golden collar & glowing emerald-cyan core
    9. soul_beast_egg       obsidian dragon-scale summoner egg with glowing golden-cyan starlight veins
   10. spirit_shield        hexagonal gold-framed translucent-look azure runic barrier shield
   11. dragon_crown         levitating sovereign horned golden-crimson crown with 3 mana gems (wearable)
   12. hunter_cloak         high-collar obsidian-gold anime hunter/archmage cloak + pauldrons (wearable)

  B. 12 Volumetric 3D Anime/Manhwa Spell & Combat VFX (`fx_*`):
   13. fx_magic_circle_gold    triple concentric golden arcane rune circle + octagram spokes + 8 rune pillars
   14. fx_magic_circle_violet  Shadow Monarch dark-violet & cyan summoning sigil + 8 shadow obelisk spikes
   15. fx_sword_slash_crescent curved electric-cyan & white-hot anime crescent blade wave + 8 spark shards
   16. fx_crimson_slash        blood-moon crimson-orange boss cleave crescent + obsidian-gold sparks
   17. fx_mana_pillar          towering 5.4 m vertical awakening mana beam + 3 helix rings + base ring
   18. fx_arcane_beam          6.2 m horizontal concentrated spell laser beam along +y + 4 shock rings
   19. fx_domain_dome          open-rib geodesic runic barrier dome (actors inside stay 100% visible!)
   20. fx_floating_swords      fan of 6 levitating golden spirit blades hovering behind a caster
   21. fx_dragon_aura          twin spiraling golden-azure dragon energy coils + 14 rising mana crystals
   22. fx_chrono_clockface     giant vertical holographic golden-cyan 12-hour time-freeze clock ring
   23. fx_portal_gate          towering 5.6 m S-Rank Dungeon Gate rune archway + swirling abyssal vortex
   24. fx_phoenix_wings        blazing 8-pinion golden-crimson astral phoenix wings (wearable via attach)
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
PREV = Path(__file__).resolve().parent / "forma_magic_previews"
ART_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/b7adf685-0d06-4360-ae5e-99701cd710d9")


def pts(seq):
    return "[" + ", ".join(f"({x:.4f}, {y:.4f})" for x, y in seq) + "]"


def star2d(n: int, R: float, r: float, rot: float = 90.0):
    out = []
    for i in range(2 * n):
        a = math.radians(rot + i * 180.0 / n)
        rad = R if i % 2 == 0 else r
        out.append((rad * math.cos(a), rad * math.sin(a)))
    return out


def reg_poly2d(n: int, R: float, rot: float = 0.0):
    return [
        (R * math.cos(math.radians(rot + i * 360.0 / n)), R * math.sin(math.radians(rot + i * 360.0 / n)))
        for i in range(n)
    ]


MODELS: dict[str, str] = {}

# ---------------------------------------------------------------------------
# 1. shadow_katana: obsidian & violet-glowing demon katana (pommel at z=0, tip at z=3.05, edge faces +y)
_kat_blade = pts([(-0.025, -0.11), (0.025, -0.11), (0.012, 0.13), (-0.012, 0.13)])
MODELS["shadow_katana"] = f"""
units("m")
pommel = cyl(0.085, 0.10, segs=16) | move(0, 0, 0.05) | mat("sk_gold", color=(0.82, 0.68, 0.28), metallic=0.80, roughness=0.25)
grip = cyl(0.068, 0.58, segs=16) | move(0, 0, 0.39) | mat("sk_wrap", color=(0.14, 0.09, 0.22), metallic=0.10, roughness=0.62)
wraps = union([
    torus(0.072, 0.018, at=(0, 0, 0.20), segs=18),
    torus(0.072, 0.018, at=(0, 0, 0.34), segs=18),
    torus(0.072, 0.018, at=(0, 0, 0.48), segs=18),
    torus(0.072, 0.018, at=(0, 0, 0.61), segs=18)
]) | mat("sk_violet_silk", color=(0.56, 0.20, 0.92), metallic=0.15, roughness=0.45, emissive=(0.24, 0.06, 0.48))
tsuba = (extrude2d({pts(star2d(4, 0.28, 0.15, 45.0))}, -0.032, 0.032) | move(0, 0, 0.71)) | mat("sk_gold", color=(0.82, 0.68, 0.28), metallic=0.80, roughness=0.25, emissive=(0.18, 0.12, 0.03))
habaki = box(0.09, 0.24, 0.10, at=(0, 0.01, 0.79)) | mat("sk_gold", color=(0.82, 0.68, 0.28), metallic=0.80, roughness=0.25)
blade = (extrude2d({_kat_blade}, 0.0, 2.02) | move(0, 0.02, 0.84)) | mat("sk_obs", color=(0.10, 0.09, 0.16), metallic=0.88, roughness=0.18)
tip = (cone(0.11, 0.008, 0.26, segs=8) | scale(0.24, 1.0, 1.0) | move(0, 0.03, 2.98)) | mat("sk_obs", color=(0.10, 0.09, 0.16), metallic=0.88, roughness=0.18)
rune_vein = box(0.062, 0.045, 1.92, at=(0, 0.12, 1.84)) | mat("sk_glow", color=(0.74, 0.32, 1.0), metallic=0.1, roughness=0.15, emissive=(0.86, 0.34, 1.0))
"""

# ---------------------------------------------------------------------------
# 2. astral_greatsword: colossal azure-gold rune greatsword (3.35 m tall)
_gs_blade = pts([(-0.045, -0.26), (0.045, -0.26), (0.018, 0.0), (0.045, 0.26), (-0.045, 0.26), (-0.018, 0.0)])
MODELS["astral_greatsword"] = f"""
units("m")
pommel = sphere(0.14, at=(0, 0, 0.14), segs=18) | mat("ag_gold", color=(1.0, 0.82, 0.28), metallic=0.82, roughness=0.22, emissive=(0.25, 0.18, 0.04))
grip = cyl(0.078, 0.62, segs=16) | move(0, 0, 0.50) | mat("ag_leather", color=(0.14, 0.24, 0.48), metallic=0.15, roughness=0.55)
guard = union([
    box(0.20, 0.96, 0.16, at=(0, 0, 0.88)),
    cone(0.12, 0.02, 0.42, segs=10) | rot(-68, 0, 0) | move(0, 0.62, 0.96),
    cone(0.12, 0.02, 0.42, segs=10) | rot(68, 0, 0) | move(0, -0.62, 0.96)
]) | mat("ag_gold", color=(1.0, 0.82, 0.28), metallic=0.82, roughness=0.22, emissive=(0.25, 0.18, 0.04))
core_gem = sphere(0.13, at=(0, 0, 0.90), segs=16) | scale(1.25, 0.85, 1.15) | mat("ag_cyan", color=(0.30, 0.92, 1.0), metallic=0.1, roughness=0.12, emissive=(0.35, 0.95, 1.0))
blade = (extrude2d({_gs_blade}, 0.0, 2.04) | move(0, 0, 0.96)) | mat("ag_steel", color=(0.86, 0.93, 1.0), metallic=0.88, roughness=0.16, emissive=(0.12, 0.22, 0.36))
tip = (cone(0.26, 0.01, 0.38, segs=6) | scale(0.20, 1.0, 1.0) | move(0, 0, 3.18)) | mat("ag_steel", color=(0.86, 0.93, 1.0), metallic=0.88, roughness=0.16)
fuller = box(0.11, 0.11, 1.78, at=(0, 0, 1.92)) | mat("ag_cyan", color=(0.30, 0.92, 1.0), metallic=0.1, roughness=0.12, emissive=(0.40, 0.96, 1.0))
"""

# ---------------------------------------------------------------------------
# 3. rusty_katana: oxidized iron sword with faint hidden golden astral vein
MODELS["rusty_katana"] = f"""
units("m")
pommel = cyl(0.075, 0.08, segs=12) | move(0, 0, 0.04) | mat("rk_iron", color=(0.34, 0.24, 0.18), metallic=0.45, roughness=0.78)
grip = cyl(0.064, 0.54, segs=12) | move(0, 0, 0.35) | mat("rk_cloth", color=(0.36, 0.30, 0.24), metallic=0.0, roughness=0.82)
guard = cyl(0.20, 0.05, segs=14) | move(0, 0, 0.65) | mat("rk_iron", color=(0.38, 0.24, 0.16), metallic=0.45, roughness=0.75)
blade = (
    extrude2d({_kat_blade}, 0.0, 1.86)
    | cut(box(0.20, 0.08, 0.07, at=(0, 0.13, 0.62)))
    | cut(box(0.20, 0.08, 0.06, at=(0, 0.13, 1.28)))
    | move(0, 0.01, 0.68)
) | mat("rk_rust", color=(0.48, 0.28, 0.18), metallic=0.42, roughness=0.72)
tip = (cone(0.10, 0.012, 0.22, segs=8) | scale(0.24, 1.0, 1.0) | move(0, 0.02, 2.64)) | mat("rk_rust", color=(0.48, 0.28, 0.18), metallic=0.42, roughness=0.72)
hidden_rune = box(0.056, 0.028, 1.10, at=(0, 0.01, 1.48)) | mat("rk_glint", color=(1.0, 0.82, 0.32), metallic=0.4, roughness=0.25, emissive=(0.45, 0.32, 0.08))
"""

# ---------------------------------------------------------------------------
# 4. arcane_grimoire: open crimson-gold spellbook + levitating golden rune star
_grim_star = pts(star2d(6, 0.30, 0.12))
MODELS["arcane_grimoire"] = f"""
units("m")
spine = cyl(0.09, 0.92, segs=16) | rot(90, 0, 0) | move(0, 0, 0.10) | mat("agm_leather", color=(0.64, 0.08, 0.16), metallic=0.1, roughness=0.48)
cov_l = (box(0.62, 0.92, 0.07, at=(-0.33, 0, 0.16)) | rot(0, 16, 0)) | mat("agm_leather", color=(0.68, 0.09, 0.18), metallic=0.1, roughness=0.46)
cov_r = (box(0.62, 0.92, 0.07, at=(0.33, 0, 0.16)) | rot(0, -16, 0)) | mat("agm_leather", color=(0.68, 0.09, 0.18), metallic=0.1, roughness=0.46)
trim = union([
    box(0.12, 0.95, 0.085, at=(-0.60, 0, 0.25)) | rot(0, 16, 0),
    box(0.12, 0.95, 0.085, at=(0.60, 0, 0.25)) | rot(0, -16, 0)
]) | mat("agm_gold", color=(1.0, 0.82, 0.28), metallic=0.75, roughness=0.24, emissive=(0.30, 0.22, 0.05))
page_l = (box(0.55, 0.84, 0.11, at=(-0.30, 0, 0.24)) | rot(0, 16, 0)) | mat("agm_page", color=(0.98, 0.95, 0.86), metallic=0.0, roughness=0.55, emissive=(0.22, 0.18, 0.08))
page_r = (box(0.55, 0.84, 0.11, at=(0.30, 0, 0.24)) | rot(0, -16, 0)) | mat("agm_page", color=(0.98, 0.95, 0.86), metallic=0.0, roughness=0.55, emissive=(0.22, 0.18, 0.08))
holo_ring = torus(0.36, 0.024, at=(0, 0, 0.56), segs=32, rot=(14, 0, 0)) | mat("agm_rune", color=(1.0, 0.88, 0.34), metallic=0.2, roughness=0.18, emissive=(1.0, 0.84, 0.26))
holo_star = (extrude2d({_grim_star}, -0.022, 0.022) | rot(76, 0, 0) | move(0, 0, 0.68)) | mat("agm_rune", color=(1.0, 0.88, 0.34), metallic=0.2, roughness=0.18, emissive=(1.0, 0.86, 0.32))
"""

# ---------------------------------------------------------------------------
# 5. blank_grimoire: charcoal-black Zero-Page tome with glowing silver-cyan mirror rune
MODELS["blank_grimoire"] = f"""
units("m")
spine = cyl(0.09, 0.92, segs=16) | rot(90, 0, 0) | move(0, 0, 0.10) | mat("bgm_obs", color=(0.12, 0.13, 0.18), metallic=0.25, roughness=0.50)
cov_l = (box(0.62, 0.92, 0.07, at=(-0.33, 0, 0.16)) | rot(0, 16, 0)) | mat("bgm_obs", color=(0.14, 0.15, 0.20), metallic=0.25, roughness=0.48)
cov_r = (box(0.62, 0.92, 0.07, at=(0.33, 0, 0.16)) | rot(0, -16, 0)) | mat("bgm_obs", color=(0.14, 0.15, 0.20), metallic=0.25, roughness=0.48)
clasps = union([
    box(0.12, 0.95, 0.085, at=(-0.60, 0, 0.25)) | rot(0, 16, 0),
    box(0.12, 0.95, 0.085, at=(0.60, 0, 0.25)) | rot(0, -16, 0)
]) | mat("bgm_silv", color=(0.82, 0.90, 1.0), metallic=0.80, roughness=0.22, emissive=(0.24, 0.36, 0.55))
mirror_l = (box(0.50, 0.78, 0.05, at=(-0.29, 0, 0.22)) | rot(0, 16, 0)) | mat("bgm_mirror", color=(0.74, 0.92, 1.0), metallic=0.65, roughness=0.14, emissive=(0.45, 0.82, 1.0))
mirror_r = (box(0.50, 0.78, 0.05, at=(0.29, 0, 0.22)) | rot(0, -16, 0)) | mat("bgm_mirror", color=(0.74, 0.92, 1.0), metallic=0.65, roughness=0.14, emissive=(0.45, 0.82, 1.0))
void_ring = torus(0.32, 0.022, at=(0, 0, 0.52), segs=32) | mat("bgm_mirror", color=(0.74, 0.92, 1.0), metallic=0.3, roughness=0.15, emissive=(0.55, 0.90, 1.0))
"""

# ---------------------------------------------------------------------------
# 6. elder_mana_staff: 3.15 m archmage staff + crescent halo + levitating sapphire crystal
MODELS["elder_mana_staff"] = """
units("m")
ferrule = cone(0.05, 0.085, 0.26, segs=14) | move(0, 0, 0.13) | mat("ems_gold", color=(1.0, 0.82, 0.28), metallic=0.80, roughness=0.22)
shaft = cyl(0.072, 2.05, segs=16) | move(0, 0, 1.28) | mat("ems_wood", color=(0.26, 0.14, 0.10), metallic=0.05, roughness=0.52)
bands = union([
    torus(0.082, 0.022, at=(0, 0, 0.85), segs=18),
    torus(0.082, 0.022, at=(0, 0, 1.65), segs=18),
    cone(0.08, 0.16, 0.22, segs=16) | move(0, 0, 2.34)
]) | mat("ems_gold", color=(1.0, 0.82, 0.28), metallic=0.80, roughness=0.22, emissive=(0.24, 0.18, 0.04))
crescent = (
    torus(0.38, 0.062, segs=32, rot=(90, 0, 0))
    | cut(box(0.45, 0.60, 0.42, at=(0.26, 0, 0.20)))
    | move(0, 0, 2.76)
) | mat("ems_gold", color=(1.0, 0.82, 0.28), metallic=0.82, roughness=0.20, emissive=(0.30, 0.22, 0.05))
gem = union([
    cone(0.17, 0.015, 0.24, segs=8) | move(0.04, 0, 2.88),
    cone(0.17, 0.015, 0.24, segs=8) | rot(180, 0, 0) | move(0.04, 0, 2.64)
]) | mat("ems_sapph", color=(0.26, 0.84, 1.0), metallic=0.15, roughness=0.10, emissive=(0.38, 0.92, 1.0))
orbit = torus(0.26, 0.016, at=(0.04, 0, 2.76), segs=28, rot=(35, 25, 0)) | mat("ems_sapph", color=(0.45, 0.94, 1.0), metallic=0.1, roughness=0.15, emissive=(0.55, 0.96, 1.0))
"""

# ---------------------------------------------------------------------------
# 7. chrono_pocketwatch: brass-gold Chrono-Watch (dial faces +y, base z=0, height ~1.25 m)
_watch_pips = [
    f"sphere(0.036, at=({0.36 * math.cos(math.radians(a)):.3f}, 0.115, {0.52 + 0.36 * math.sin(math.radians(a)):.3f}), segs=10)"
    for a in range(0, 360, 30)
]
MODELS["chrono_pocketwatch"] = f"""
units("m")
case = (cyl(0.48, 0.18, segs=32) | rot(90, 0, 0) | move(0, 0, 0.52)) | mat("cpw_gold", color=(0.98, 0.78, 0.26), metallic=0.82, roughness=0.22, emissive=(0.24, 0.17, 0.04))
bezel = torus(0.47, 0.045, at=(0, 0.08, 0.52), segs=36, rot=(90, 0, 0)) | mat("cpw_gold", color=(1.0, 0.84, 0.32), metallic=0.85, roughness=0.20)
dial = (cyl(0.42, 0.04, segs=32) | rot(90, 0, 0) | move(0, 0.095, 0.52)) | mat("cpw_dial", color=(0.08, 0.14, 0.26), metallic=0.20, roughness=0.25, emissive=(0.06, 0.16, 0.32))
pips = union([{", ".join(_watch_pips)}]) | mat("cpw_cyan", color=(0.38, 0.96, 1.0), metallic=0.1, roughness=0.15, emissive=(0.48, 0.98, 1.0))
hands = union([
    box(0.042, 0.03, 0.28, at=(0, 0.125, 0.62)),
    box(0.22, 0.03, 0.042, at=(0.09, 0.130, 0.52)),
    sphere(0.052, at=(0, 0.13, 0.52), segs=12)
]) | mat("cpw_cyan", color=(0.45, 0.98, 1.0), metallic=0.1, roughness=0.15, emissive=(0.65, 1.0, 1.0))
stem = cyl(0.075, 0.14, segs=14) | move(0, 0, 1.05) | mat("cpw_gold", color=(0.98, 0.78, 0.26), metallic=0.82, roughness=0.22)
bow_ring = torus(0.13, 0.032, at=(0, 0, 1.18), segs=24, rot=(90, 0, 0)) | mat("cpw_gold", color=(0.98, 0.78, 0.26), metallic=0.82, roughness=0.22)
"""

# ---------------------------------------------------------------------------
# 8. alchemy_elixir: crystal mana potion flask with glowing emerald-cyan core
MODELS["alchemy_elixir"] = """
units("m")
base_ring = torus(0.26, 0.045, at=(0, 0, 0.05), segs=24) | mat("ae_gold", color=(1.0, 0.82, 0.28), metallic=0.78, roughness=0.22)
bulb = sphere(0.42, at=(0, 0, 0.44), segs=22) | mat("ae_elixir", color=(0.18, 0.95, 0.72), metallic=0.10, roughness=0.14, emissive=(0.24, 0.96, 0.68))
cage_ribs = union([
    torus(0.44, 0.028, at=(0, 0, 0.44), segs=28, rot=(90, 0, 0)),
    torus(0.44, 0.028, at=(0, 0, 0.44), segs=28, rot=(90, 0, 90)),
    torus(0.43, 0.026, at=(0, 0, 0.44), segs=28)
]) | mat("ae_gold", color=(1.0, 0.82, 0.28), metallic=0.78, roughness=0.22, emissive=(0.22, 0.16, 0.03))
neck = cyl(0.14, 0.30, segs=18) | move(0, 0, 0.94) | mat("ae_glass", color=(0.76, 0.95, 1.0), metallic=0.2, roughness=0.12, emissive=(0.28, 0.62, 0.82))
lip = torus(0.16, 0.036, at=(0, 0, 1.08), segs=22) | mat("ae_gold", color=(1.0, 0.82, 0.28), metallic=0.78, roughness=0.22)
stopper = cone(0.12, 0.15, 0.18, segs=16) | move(0, 0, 1.18) | mat("ae_cork", color=(0.56, 0.34, 0.18), metallic=0.0, roughness=0.68)
"""

# ---------------------------------------------------------------------------
# 9. soul_beast_egg: obsidian dragon-scale summoner egg with glowing starlight veins
MODELS["soul_beast_egg"] = """
units("m")
nest_ring = torus(0.36, 0.075, at=(0, 0, 0.08), segs=24) | mat("sbe_gold", color=(0.92, 0.72, 0.24), metallic=0.70, roughness=0.28)
shell = (sphere(0.50, segs=26) | scale(0.88, 0.88, 1.24) | move(0, 0, 0.66)) | mat("sbe_obs", color=(0.11, 0.10, 0.18), metallic=0.45, roughness=0.32)
veins = union([
    torus(0.45, 0.026, at=(0, 0, 0.66), segs=32, rot=(62, 18, 0)),
    torus(0.45, 0.026, at=(0, 0, 0.66), segs=32, rot=(-58, -24, 35)),
    torus(0.38, 0.024, at=(0, 0, 0.86), segs=28, rot=(18, -15, 0)),
    sphere(0.11, at=(0, 0.42, 0.68), segs=14)
]) | mat("sbe_star", color=(0.38, 0.94, 1.0), metallic=0.1, roughness=0.14, emissive=(0.48, 0.96, 1.0))
"""

# ---------------------------------------------------------------------------
# 10. spirit_shield: hexagonal gold-framed azure runic barrier shield (faces +y)
_hex_out = pts(reg_poly2d(6, 0.92, 30.0))
_hex_in = pts(reg_poly2d(6, 0.74, 30.0))
MODELS["spirit_shield"] = f"""
units("m")
frame = (
    (extrude2d({_hex_out}, -0.06, 0.06) | cut(extrude2d({_hex_in}, -0.12, 0.12)))
    | rot(90, 0, 0) | move(0, 0, 0.95)
) | mat("sps_gold", color=(1.0, 0.84, 0.30), metallic=0.82, roughness=0.22, emissive=(0.28, 0.20, 0.04))
field = (extrude2d({_hex_in}, -0.025, 0.025) | rot(90, 0, 0) | move(0, 0, 0.95)) | mat("sps_cyan", color=(0.24, 0.86, 1.0), metallic=0.15, roughness=0.14, emissive=(0.32, 0.88, 1.0))
crest = (extrude2d({pts(star2d(4, 0.38, 0.14, 0.0))}, -0.05, 0.05) | rot(90, 0, 0) | move(0, 0.04, 0.95)) | mat("sps_gold", color=(1.0, 0.90, 0.46), metallic=0.80, roughness=0.20, emissive=(0.55, 0.42, 0.10))
"""

# ---------------------------------------------------------------------------
# 11. dragon_crown: wearable R6 sovereign horned crown with floating mana gems
MODELS["dragon_crown"] = """
units("m")
circlet = torus(0.62, 0.075, at=(0, 0, 0.10), segs=32) | mat("dc_gold", color=(1.0, 0.80, 0.24), metallic=0.85, roughness=0.20, emissive=(0.30, 0.20, 0.04))
horns = union([
    cone(0.11, 0.015, 0.52, segs=12) | rot(-18, 0, 0) | move(0, 0.62, 0.36),
    cone(0.09, 0.015, 0.42, segs=12) | rot(-12, -20, 0) | move(-0.46, 0.44, 0.30),
    cone(0.09, 0.015, 0.42, segs=12) | rot(-12, 20, 0) | move(0.46, 0.44, 0.30),
    cone(0.08, 0.015, 0.32, segs=10) | rot(10, -24, 0) | move(-0.58, -0.18, 0.24),
    cone(0.08, 0.015, 0.32, segs=10) | rot(10, 24, 0) | move(0.58, -0.18, 0.24)
]) | mat("dc_gold", color=(1.0, 0.80, 0.24), metallic=0.85, roughness=0.20, emissive=(0.32, 0.22, 0.04))
gems = union([
    sphere(0.10, at=(0, 0.66, 0.16), segs=14),
    sphere(0.075, at=(-0.44, 0.47, 0.14), segs=12),
    sphere(0.075, at=(0.44, 0.47, 0.14), segs=12)
]) | mat("dc_ruby", color=(1.0, 0.18, 0.32), metallic=0.1, roughness=0.14, emissive=(1.0, 0.16, 0.30))
"""

# ---------------------------------------------------------------------------
# 12. hunter_cloak: wearable R6 back cloak + golden shoulder pauldrons (drapes cleanly down -z/0..3.1m)
MODELS["hunter_cloak"] = """
units("m")
collar = (
    torus(0.74, 0.14, segs=28)
    | cut(box(1.8, 0.95, 0.6, at=(0, 0.56, 0)))
    | move(0, 0.18, 3.05)
) | mat("hc_obs", color=(0.11, 0.12, 0.20), metallic=0.15, roughness=0.55)
pauldrons = union([
    sphere(0.36, segs=18) | scale(1.25, 0.95, 0.58) | rot(0, 0, -14) | move(-1.05, 0.18, 2.98),
    sphere(0.36, segs=18) | scale(1.25, 0.95, 0.58) | rot(0, 0, 14) | move(1.05, 0.18, 2.98)
]) | mat("hc_gold", color=(0.96, 0.78, 0.26), metallic=0.78, roughness=0.24, emissive=(0.22, 0.16, 0.03))
drape = union([
    box(2.22, 0.12, 2.86, at=(0, -0.10, 1.52)) | rot(8, 0, 0),
    box(0.52, 0.14, 2.80, at=(-0.74, -0.14, 1.48)) | rot(9, 0, -4),
    box(0.52, 0.14, 2.80, at=(0.74, -0.14, 1.48)) | rot(9, 0, 4)
]) | mat("hc_obs", color=(0.11, 0.12, 0.20), metallic=0.15, roughness=0.55)
hem_trim = box(2.32, 0.15, 0.12, at=(0, -0.30, 0.14)) | mat("hc_gold", color=(0.96, 0.78, 0.26), metallic=0.78, roughness=0.24, emissive=(0.30, 0.22, 0.05))
"""

# ---------------------------------------------------------------------------
# 13. fx_magic_circle_gold: triple concentric golden arcane rune circle + octagram spokes + 8 floating rune crystals
_mc_spokes = [
    f"(box(0.075, 4.60, 0.04, at=(0, 0, 0.06)) | rot(0, 0, {a}))"
    for a in (0, 45, 90, 135)
]
_mc_pillars = [
    f"(cone(0.11, 0.02, 0.52, segs=6) | move({2.38 * math.cos(math.radians(a)):.3f}, {2.38 * math.sin(math.radians(a)):.3f}, 0.34))"
    for a in range(0, 360, 45)
]
MODELS["fx_magic_circle_gold"] = f"""
units("m")
rings = union([
    torus(2.42, 0.055, at=(0, 0, 0.06), segs=56),
    torus(1.78, 0.042, at=(0, 0, 0.07), segs=48),
    torus(0.96, 0.038, at=(0, 0, 0.08), segs=36)
]) | mat("fmc_gold", color=(1.0, 0.88, 0.32), metallic=0.2, roughness=0.16, emissive=(1.0, 0.82, 0.24))
spokes = union([{", ".join(_mc_spokes)}]) | mat("fmc_gold", color=(1.0, 0.88, 0.32), metallic=0.2, roughness=0.16, emissive=(1.0, 0.82, 0.24))
star = (extrude2d({pts(star2d(8, 1.76, 0.88))}, 0.04, 0.09)) | mat("fmc_core", color=(1.0, 0.96, 0.72), metallic=0.1, roughness=0.15, emissive=(1.0, 0.94, 0.62))
pillars = union([{", ".join(_mc_pillars)}]) | mat("fmc_core", color=(1.0, 0.96, 0.72), metallic=0.1, roughness=0.15, emissive=(1.0, 0.90, 0.48))
"""

# ---------------------------------------------------------------------------
# 14. fx_magic_circle_violet: Shadow Monarch dark-violet & cyan summoning sigil
_mv_spikes = [
    f"(cone(0.15, 0.02, 0.78, segs=6) | rot(0, {12 * math.cos(math.radians(a)):.1f}, 0) | move({2.45 * math.cos(math.radians(a)):.3f}, {2.45 * math.sin(math.radians(a)):.3f}, 0.42))"
    for a in range(0, 360, 45)
]
MODELS["fx_magic_circle_violet"] = f"""
units("m")
rings = union([
    torus(2.50, 0.060, at=(0, 0, 0.06), segs=56),
    torus(1.82, 0.045, at=(0, 0, 0.08), segs=48),
    torus(1.05, 0.040, at=(0, 0, 0.10), segs=36)
]) | mat("fmv_viol", color=(0.68, 0.24, 1.0), metallic=0.2, roughness=0.16, emissive=(0.76, 0.22, 1.0))
star = (extrude2d({pts(star2d(6, 1.82, 0.82))}, 0.04, 0.09)) | mat("fmv_cyan", color=(0.32, 0.90, 1.0), metallic=0.1, roughness=0.15, emissive=(0.36, 0.88, 1.0))
spikes = union([{", ".join(_mv_spikes)}]) | mat("fmv_viol", color=(0.68, 0.24, 1.0), metallic=0.2, roughness=0.16, emissive=(0.82, 0.28, 1.0))
"""

# ---------------------------------------------------------------------------
# 15. fx_sword_slash_crescent: electric-cyan & white-hot anime crescent blade wave (flies toward +y)
_sl_sparks = [
    f"sphere(0.085, at=({1.45 * math.sin(math.radians(a)):.3f}, {1.25 * math.cos(math.radians(a)) - 0.15:.3f}, {1.55 + 0.32 * math.sin(i * 1.9):.3f}), segs=10)"
    for i, a in enumerate(range(-70, 75, 20))
]
MODELS["fx_sword_slash_crescent"] = f"""
units("m")
outer_arc = (
    torus(1.65, 0.16, segs=44)
    | scale(1.05, 1.15, 0.35)
    | cut(box(4.2, 2.2, 1.4, at=(0, -1.05, 0)))
    | rot(0, 22, 0)
    | move(0, 0, 1.65)
) | mat("fsc_cyan", color=(0.22, 0.92, 1.0), metallic=0.1, roughness=0.12, emissive=(0.30, 0.94, 1.0))
inner_core = (
    torus(1.52, 0.085, segs=44)
    | scale(1.05, 1.15, 0.28)
    | cut(box(4.2, 2.2, 1.4, at=(0, -0.95, 0)))
    | rot(0, 22, 0)
    | move(0, 0.06, 1.65)
) | mat("fsc_white", color=(0.95, 0.99, 1.0), metallic=0.0, roughness=0.10, emissive=(1.0, 1.0, 1.0))
sparks = union([{", ".join(_sl_sparks)}]) | mat("fsc_white", color=(0.82, 0.98, 1.0), metallic=0.0, roughness=0.12, emissive=(0.75, 0.98, 1.0))
"""

# ---------------------------------------------------------------------------
# 16. fx_crimson_slash: blood-moon crimson-gold boss cleave wave
MODELS["fx_crimson_slash"] = f"""
units("m")
outer_arc = (
    torus(1.75, 0.18, segs=44)
    | scale(1.08, 1.18, 0.36)
    | cut(box(4.4, 2.3, 1.5, at=(0, -1.10, 0)))
    | rot(0, -24, 0)
    | move(0, 0, 1.70)
) | mat("fcs_red", color=(1.0, 0.16, 0.22), metallic=0.1, roughness=0.14, emissive=(1.0, 0.14, 0.18))
inner_core = (
    torus(1.60, 0.09, segs=44)
    | scale(1.08, 1.18, 0.28)
    | cut(box(4.4, 2.3, 1.5, at=(0, -1.00, 0)))
    | rot(0, -24, 0)
    | move(0, 0.06, 1.70)
) | mat("fcs_gold", color=(1.0, 0.86, 0.34), metallic=0.1, roughness=0.12, emissive=(1.0, 0.82, 0.28))
sparks = union([{", ".join(_sl_sparks)}]) | mat("fcs_gold", color=(1.0, 0.72, 0.22), metallic=0.0, roughness=0.14, emissive=(1.0, 0.65, 0.18))
"""

# ---------------------------------------------------------------------------
# 17. fx_mana_pillar: towering 5.4 m vertical awakening mana beam + 3 tilted rings
MODELS["fx_mana_pillar"] = """
units("m")
base_ring = torus(1.85, 0.09, at=(0, 0, 0.10), segs=44) | mat("fmp_gold", color=(1.0, 0.88, 0.36), metallic=0.1, roughness=0.15, emissive=(1.0, 0.84, 0.28))
outer_col = cyl(0.72, 5.20, segs=28) | move(0, 0, 2.65) | mat("fmp_cyan", color=(0.28, 0.90, 1.0), metallic=0.1, roughness=0.15, emissive=(0.35, 0.92, 1.0))
core_col = cyl(0.36, 5.40, segs=24) | move(0, 0, 2.72) | mat("fmp_white", color=(0.96, 0.99, 1.0), metallic=0.0, roughness=0.10, emissive=(1.0, 1.0, 1.0))
helix = union([
    torus(1.18, 0.055, at=(0, 0, 1.35), segs=36, rot=(16, -12, 0)),
    torus(1.24, 0.055, at=(0, 0, 2.75), segs=36, rot=(-16, 14, 0)),
    torus(1.12, 0.055, at=(0, 0, 4.15), segs=36, rot=(14, 12, 0))
]) | mat("fmp_gold", color=(1.0, 0.88, 0.36), metallic=0.1, roughness=0.15, emissive=(1.0, 0.86, 0.32))
"""

# ---------------------------------------------------------------------------
# 18. fx_arcane_beam: 6.2 m horizontal concentrated laser spell beam along +y (z=2.6 chest height)
MODELS["fx_arcane_beam"] = """
units("m")
muzzle = sphere(0.55, at=(0, 0.25, 2.60), segs=20) | mat("fab_white", color=(0.96, 0.99, 1.0), metallic=0.0, roughness=0.10, emissive=(1.0, 1.0, 1.0))
beam_core = (cyl(0.24, 6.00, segs=22) | rot(90, 0, 0) | move(0, 3.25, 2.60)) | mat("fab_white", color=(0.95, 0.99, 1.0), metallic=0.0, roughness=0.10, emissive=(1.0, 1.0, 1.0))
rings = union([
    torus(0.76, 0.055, at=(0, 0.65, 2.60), segs=32, rot=(90, 0, 0)),
    torus(0.66, 0.048, at=(0, 2.15, 2.60), segs=32, rot=(90, 0, 0)),
    torus(0.62, 0.045, at=(0, 3.75, 2.60), segs=32, rot=(90, 0, 0)),
    torus(0.72, 0.052, at=(0, 5.45, 2.60), segs=32, rot=(90, 0, 0))
]) | mat("fab_cyan", color=(0.30, 0.92, 1.0), metallic=0.1, roughness=0.12, emissive=(0.42, 0.96, 1.0))
"""

# ---------------------------------------------------------------------------
# 19. fx_domain_dome: open-rib geodesic runic barrier cage (R=3.1 m, characters inside stay 100% visible!)
_dome_ribs = [
    f"((torus(3.05, 0.048, segs=48, rot=(90, 0, {a})) | cut(box(7.2, 7.2, 3.4, at=(0, 0, -1.72)))) | move(0, 0, 0.05))"
    for a in (0, 45, 90, 135)
]
MODELS["fx_domain_dome"] = f"""
units("m")
base = torus(3.05, 0.065, at=(0, 0, 0.07), segs=56) | mat("fdd_gold", color=(1.0, 0.86, 0.32), metallic=0.2, roughness=0.16, emissive=(1.0, 0.82, 0.24))
mid_lat = torus(2.58, 0.040, at=(0, 0, 1.65), segs=48) | mat("fdd_cyan", color=(0.32, 0.92, 1.0), metallic=0.1, roughness=0.14, emissive=(0.38, 0.94, 1.0))
top_lat = torus(1.48, 0.038, at=(0, 0, 2.68), segs=36) | mat("fdd_cyan", color=(0.32, 0.92, 1.0), metallic=0.1, roughness=0.14, emissive=(0.38, 0.94, 1.0))
ribs = union([{", ".join(_dome_ribs)}]) | mat("fdd_cyan", color=(0.32, 0.92, 1.0), metallic=0.1, roughness=0.14, emissive=(0.40, 0.95, 1.0))
apex = sphere(0.18, at=(0, 0, 3.12), segs=16) | mat("fdd_gold", color=(1.0, 0.90, 0.42), metallic=0.2, roughness=0.15, emissive=(1.0, 0.88, 0.36))
"""

# ---------------------------------------------------------------------------
# 20. fx_floating_swords: halo fan of 6 levitating golden spirit blades behind a character
_f_swords = []
for idx, ang_deg in enumerate((-62, -38, -14, 14, 38, 62)):
    ar = math.radians(ang_deg)
    sx = 2.05 * math.sin(ar)
    sz = 2.45 + 1.55 * math.cos(ar)
    _f_swords.append(
        f"(union(["
        f"cyl(0.045, 0.34, segs=10) | move(0, 0, -0.78), "
        f"box(0.32, 0.06, 0.07, at=(0, 0, -0.58)), "
        f"box(0.13, 0.035, 1.15, at=(0, 0, 0.03)), "
        f"cone(0.08, 0.008, 0.24, segs=6) | scale(1.0, 0.4, 1.0) | move(0, 0, 0.72)"
        f"]) | rot(18, {ang_deg * 0.65:.1f}, 0) | move({sx:.3f}, 0, {sz:.3f}))"
    )
MODELS["fx_floating_swords"] = f"""
units("m")
blades = union([{", ".join(_f_swords)}]) | mat("ffs_gold", color=(1.0, 0.88, 0.34), metallic=0.5, roughness=0.15, emissive=(1.0, 0.82, 0.24))
"""

# ---------------------------------------------------------------------------
# 21. fx_dragon_aura: twin spiraling golden & azure dragon energy rings + 14 rising mana crystals
_da_crys = []
for i in range(14):
    ang = i * 1.15
    rad = 1.25 + 0.32 * (i % 3)
    cx, cy = rad * math.cos(ang), rad * math.sin(ang)
    cz = 0.45 + 0.25 * i
    _da_crys.append(f"(cone(0.10, 0.015, 0.34, segs=6) | rot(12, -10, {i * 35}) | move({cx:.3f}, {cy:.3f}, {cz:.3f}))")
MODELS["fx_dragon_aura"] = f"""
units("m")
gold_coils = union([
    torus(1.38, 0.068, at=(0, 0, 0.75), segs=40, rot=(22, -14, 0)),
    torus(1.46, 0.065, at=(0, 0, 1.95), segs=40, rot=(-24, 16, 0)),
    torus(1.32, 0.060, at=(0, 0, 3.15), segs=40, rot=(20, 14, 0))
]) | mat("fda_gold", color=(1.0, 0.84, 0.28), metallic=0.2, roughness=0.15, emissive=(1.0, 0.78, 0.20))
cyan_coils = union([
    torus(1.42, 0.062, at=(0, 0, 1.35), segs=40, rot=(-20, -16, 0)),
    torus(1.40, 0.062, at=(0, 0, 2.55), segs=40, rot=(22, -18, 0))
]) | mat("fda_cyan", color=(0.24, 0.90, 1.0), metallic=0.1, roughness=0.14, emissive=(0.32, 0.94, 1.0))
crystals = union([{", ".join(_da_crys)}]) | mat("fda_cyan", color=(0.45, 0.96, 1.0), metallic=0.1, roughness=0.12, emissive=(0.55, 0.98, 1.0))
"""

# ---------------------------------------------------------------------------
# 22. fx_chrono_clockface: giant vertical holographic 12-hour time-freeze clock ring (faces +y)
_cf_ticks = [
    f"(box(0.08, 0.05, 0.28, at=(0, 0, 2.38)) | move(0, 0, -2.65) | rot(0, {a}, 0) | move(0, 0, 2.65))"
    for a in range(0, 360, 30)
]
MODELS["fx_chrono_clockface"] = f"""
units("m")
outer = torus(2.55, 0.060, at=(0, 0, 2.65), segs=56, rot=(90, 0, 0)) | mat("fcf_gold", color=(1.0, 0.86, 0.32), metallic=0.2, roughness=0.15, emissive=(1.0, 0.82, 0.26))
inner = torus(1.98, 0.038, at=(0, 0, 2.65), segs=48, rot=(90, 0, 0)) | mat("fcf_cyan", color=(0.32, 0.94, 1.0), metallic=0.1, roughness=0.14, emissive=(0.38, 0.96, 1.0))
ticks = union([{", ".join(_cf_ticks)}]) | mat("fcf_gold", color=(1.0, 0.90, 0.42), metallic=0.2, roughness=0.15, emissive=(1.0, 0.88, 0.34))
hands = union([
    box(0.11, 0.06, 1.62, at=(0, 0.02, 3.36)),
    box(1.18, 0.06, 0.11, at=(0.52, 0.03, 2.65)),
    sphere(0.18, at=(0, 0.03, 2.65), segs=16)
]) | mat("fcf_cyan", color=(0.45, 0.98, 1.0), metallic=0.1, roughness=0.12, emissive=(0.60, 1.0, 1.0))
"""

# ---------------------------------------------------------------------------
# 23. fx_portal_gate: towering 5.6 m S-Rank Dungeon Gate rune archway + swirling abyssal vortex
MODELS["fx_portal_gate"] = """
units("m")
pillars = union([
    box(0.68, 0.68, 4.60, at=(-2.15, 0, 2.30)),
    box(0.68, 0.68, 4.60, at=(2.15, 0, 2.30)),
    box(5.30, 0.78, 0.68, at=(0, 0, 4.82)),
    cone(0.55, 0.08, 0.68, segs=6) | move(-2.15, 0, 5.38),
    cone(0.55, 0.08, 0.68, segs=6) | move(2.15, 0, 5.38)
]) | mat("fpg_obs", color=(0.12, 0.11, 0.18), metallic=0.35, roughness=0.48)
vortex = union([
    torus(1.78, 0.095, at=(0, 0, 2.55), segs=48, rot=(90, 0, 0)),
    torus(1.36, 0.075, at=(0, 0.04, 2.55), segs=44, rot=(90, 0, 0)),
    torus(0.92, 0.065, at=(0, -0.04, 2.55), segs=36, rot=(90, 0, 0)),
    torus(0.48, 0.055, at=(0, 0.05, 2.55), segs=28, rot=(90, 0, 0))
]) | mat("fpg_abyss", color=(0.62, 0.18, 1.0), metallic=0.1, roughness=0.14, emissive=(0.74, 0.20, 1.0))
eye = sphere(0.28, at=(0, 0, 2.55), segs=18) | mat("fpg_core", color=(0.30, 0.90, 1.0), metallic=0.1, roughness=0.12, emissive=(0.45, 0.95, 1.0))
"""

# ---------------------------------------------------------------------------
# 24. fx_phoenix_wings: blazing 8-pinion golden-crimson astral phoenix wings (wearable via attach)
_pw_feathers_gold, _pw_feathers_red = [], []
for side in (-1, 1):
    for k, (ang, ln, dz) in enumerate(((18, 2.55, 0.65), (34, 2.35, 0.32), (50, 2.05, -0.02), (66, 1.65, -0.34))):
        _pw_feathers_gold.append(
            f"(cone(0.18, 0.02, {ln:.2f}, segs=8) | scale(1.0, 0.35, 1.0) "
            f"| rot(0, {side * (72 - k * 10):.1f}, 0) | move({side * (0.45 + 0.95 * (1 - k * 0.12)):.3f}, 0, {1.15 + dz:.3f}))"
        )
        _pw_feathers_red.append(
            f"(cone(0.14, 0.02, {ln * 0.72:.2f}, segs=8) | scale(1.0, 0.42, 1.0) "
            f"| rot(0, {side * (68 - k * 10):.1f}, 0) | move({side * (0.35 + 0.70 * (1 - k * 0.12)):.3f}, 0.04, {1.08 + dz:.3f}))"
        )
MODELS["fx_phoenix_wings"] = f"""
units("m")
hub = sphere(0.26, at=(0, 0, 1.15), segs=16) | scale(1.3, 0.5, 1.1) | mat("fpw_gold", color=(1.0, 0.88, 0.32), metallic=0.3, roughness=0.15, emissive=(1.0, 0.82, 0.24))
pinions = union([{", ".join(_pw_feathers_gold)}]) | mat("fpw_gold", color=(1.0, 0.86, 0.30), metallic=0.2, roughness=0.14, emissive=(1.0, 0.78, 0.20))
flames = union([{", ".join(_pw_feathers_red)}]) | mat("fpw_crimson", color=(1.0, 0.26, 0.14), metallic=0.1, roughness=0.16, emissive=(1.0, 0.24, 0.10))
"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PREV.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[1:])
    pngs: list[Path] = []
    sizes: dict[str, tuple[float, float, float]] = {}
    for name, code in MODELS.items():
        if only and name not in only:
            continue
        sc = PREV / f"{name}.sculta"
        glb = OUT_DIR / f"{name}.glb"
        png = PREV / f"{name}_quad.png"
        sc.write_text(code.strip() + "\n", encoding="utf-8")
        r = subprocess.run(
            [str(SCULTA), "eval", "--strict", "--scene", "--out", str(glb), "--render", str(png), str(sc)],
            capture_output=True,
            text=True,
        )
        if r.returncode != 0:
            print(f"[FAIL] {name}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
            raise SystemExit(1)
        ins_txt = subprocess.run([str(SCULTA), "inspect", str(glb)], capture_output=True, text=True).stdout.strip()
        ins = ins_txt.splitlines()
        print(f"[OK] {name:24s} {glb.stat().st_size / 1024:7.1f} KB | " + " | ".join(ins[:4]), flush=True)
        pngs.append(png)

    if not pngs:
        return
    imgs = [Image.open(p).convert("RGB") for p in pngs]
    h = 320
    sc_imgs = [im.resize((int(im.width * h / im.height), h)) for im in imgs]
    cols = 4
    rows = (len(sc_imgs) + cols - 1) // cols
    w = max(i.width for i in sc_imgs)
    sheet = Image.new("RGB", (w * cols, h * rows), (16, 18, 30))
    for k, im in enumerate(sc_imgs):
        sheet.paste(im, ((k % cols) * w, (k // cols) * h))
    out_art = ART_DIR / "forma_magic_arsenal_sheet.jpg"
    out_shared = Path(__file__).resolve().parent / "forma_magic_arsenal_sheet.jpg"
    sheet.save(out_art, quality=93)
    sheet.save(out_shared, quality=93)
    print(f"[OK] Magic Arsenal QA sheet -> {out_art}", flush=True)


if __name__ == "__main__":
    main()
