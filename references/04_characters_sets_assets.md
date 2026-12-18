# 04 — Characters, Avatars, Faces, Props & CC0 Kits

Strong silhouettes, readable faces, and distinct rank-coded weapons make R6 action-fantasy episodes look crafted rather than generic.

---

## 1. Cast Architecture (16 Roles Standard)

Every full-length action episode uses 7–8 named principals plus 7–8 extras so citadel assemblies, bridge battles, and cheering crowds feel populated without tanking render times:

| Role | Ep26 ID | Avatar | Rank Tag (`DEFAULT_TAGS`) | Weapon / Relic Prop |
|---|---|---|---|---|
| Protagonist (Narrator) | `seo_jin` | `seo_jin` | `0 MANA - NO SPONSOR` → `MORTAL SWORD SOVEREIGN` | `black_iron_greatsword` → `sovereign_hwandudaedo` |
| Loyal Heroine / Ally | `seo_yeon` | `seo_yeon` | `A-RANK SAINTESS` (`#38bdf8`) | `aegis_crystal_shield` |
| Arrogant Rival | `tae_min` | `tae_min` | `SSS - SUN APOSTLE` (`#fde047`) | `sun_apostle_spear` |
| Mentor / Commander | `kang` | `guildmaster_kang` | `SS - IRON VANGUARD` (`#f59e0b`) | `black_iron_greatsword` |
| S-Rank Peer A | `jin_woo` | `jin_woo` | `S - STORM LANCER` (`#2dd4bf`) | `sun_apostle_spear` |
| S-Rank Peer B | `yu_na` | `yu_na` | `S - STAR WEAVER` (`#e879f9`) | Staff / System windows |
| Myth Boss | `vaelkor` | `vaelkor_monarch` | `MYTH - ABYSS MONARCH` (`#ef4444`) | `abyssal_monarch_cleaver` |
| Boss Lieutenant | `kaelos` | `dread_knight` | `S - ABYSS KNIGHT` (`#a855f7`) | `astral_greatsword` |
| Guards / Crowd Extras | `van_a..b`, `hunt_a..c`, `cadet_a..b`, `abyss_g` | Matching KR rigs | `A/B/C-RANK` / `ABYSSAL VANGUARD` (`scale=0.74..0.84`) | Spears, shields, blades |

### Overhead 3D Rank Tags
`planlib.write_plan(..., default_tags=DEFAULT_TAGS, extra_tags=True)` attaches floating 3D rank plates over characters. Keep:
- `extra_tags=True` so crowd guards also carry rank identity (matching `"Constellation Rank floats in 3D above every hunter's head"`).
- A helper like `severed_tags(extra)` in `build_epNNN.py` that flips sponsored allies to `{"text": "ERROR: LINK SEVERED", "color": "#ef4444"}` during the crisis while leaving the protagonist's tag grey/untouched — giving instant visual proof of his curse immunity!

---

## 2. Building R6 Avatars (`build_kr_avatars.py`)

`studio/townvid/shared/build_kr_avatars.py` builds blocky R6 character packs into both `town-story-engine/assets/avatars_classic/<name>/` and `town-story-engine/assets/avatars/<name>/`:

- Uses `rbx/outfit.py` styles (`trench_chrono`, `armor_plate`, `mage_coat`, `greaves`) with custom hex palettes (`color`, `trim`, `inner`, `shoes`, `sole`).
- Clones and recolors Roblox donor hair/accessory meshes (`tint_texture`) using catalog asset IDs (`donors=[(base_name, asset_id, hex_color, strength, bright)]`).
- Sets per-character scale (`height=0.99` for heroine up to `1.14` for Guildmaster, `1.22+` for Myth Monarch boss) so bosses physically tower over mortals in 3/4 shots.

> **Prerequisite**: Running `build_kr_avatars.py` requires local donor accessory textures/meshes resolved by `rbx/outfit.py`. Once generated, every actor lives in `<name>/avatar.json` + PNG textures.

---

## 3. Expressive Face Decals (`build_expressive_faces.py`)

Never ship default/legacy blocky faces without mouth visemes. Run:

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/town-story-engine/tools/build_expressive_faces.py"
```

This generates **108 crisp 1024×1024 RGBA decals** (`18 emotions × 6 states`) under `town-story-engine/assets/generated/faces/`:

- **18 Emotions** (`SUPPORTED_EMOS` in `lip_sync.py`):  
  `neutral`, `determined`, `angry`, `furious`, `grit`, `smug`, `grin`, `happy`, `joy`, `sad`, `worried`, `pain`, `shock`, `terror`, `teary`, `cry`, `evil`, `awe`.
- **6 States per Emotion**:  
  `<emo>.png` (rest), `<emo>_blink.png`, `<emo>_talk_a.png`, `<emo>_talk_o.png`, `<emo>_talk_e.png`, `<emo>_talk_m.png`.
- Check the contact sheet (`assets/guidelines/ep26_v3_faces_lipsync_sheet.jpg`) to verify brow slant direction (`angry`/`furious` slant inward down `\ /`, `sad`/`worried` slant outward down `/ \`).

---

## 4. Weapons & Custom Props (`proplib.py`, Forma vs Blender)

Weapon geometry filenames expected by `proplib.py` / `propinfo.py` live in `town-story-engine/assets/forma/*.glb`:

- **Ep26 Arsenal**: `black_iron_greatsword.glb`, `sovereign_hwandudaedo.glb`, `sun_apostle_spear.glb`, `aegis_crystal_shield.glb`, `abyssal_monarch_cleaver.glb`, `astral_greatsword.glb`, plus translucent 3D hologram panels (`fx_kr_system_window_blue/gold/red.glb`).

You have **two clean ways** to build new custom weapons for future episodes:

| Option | How | Licensing Note |
|---|---|---|
| **A. Forma / `sculta` (Optional)** | Adapt `studio/townvid/shared/build_forma_kr_novel.py` (`github.com/wrong-nebula/forma`) to procedurally generate watertight GLBs | Forma is **GPL-3.0** and is **not** vendored in this repo. Treat exported `.glb` files as output assets. |
| **B. Direct Blender GLB Export (Zero extra tools)** | Model the weapon centered at origin (`+Z` blade length, grip at `(0,0,0)`), export binary `.glb` (`assets/forma/<prop_name>.glb`), and register grip/dimensions in `propinfo.py` / `proplib.py` | Clean MIT/CC0 workflow with Blender 4.0.2 alone. |

Verify any new prop name in `bounce/core/propinfo.py` and `bounce/render/proplib.py` before referencing it in `{"do": "hold", "item": "..."}`. Also check `r6_alive.py` `GREATSWORD_ITEMS` / `SPEAR_ITEMS` / `SHIELD_ITEMS` so characters automatically hold new weapon IDs in an authentic two-handed or spear guard stance!

---

## 5. CC0 3D Environment Kits (`assets/fantasy_cc0/`)

Sets in `bounce/render/setlib/*.py` and `studio/colab/upload_assets.py` reference GLTF/GLB assets from verified **CC0 1.0** creators under `town-story-engine/assets/`:

- **`assets/fantasy_cc0/castle_kit/`** — Kenney Castle Kit (`kenney.nl`)
- **`assets/kenney_holiday/`** — Kenney Holiday Kit (`kenney.nl`)
- **`assets/fantasy_cc0/kaykit_dungeon/`**, **`kaykit_medieval/`**, **`kaykit_halloween/`**, **`kaykit_adventurers/`**, **`kaykit_skeletons/`** — KayKit packs by Kay Lousberg (`kaylousberg.itch.io`, CC0 1.0)
- **`assets/fantasy_cc0/crystals/`** — CC0 crystal clusters for sanctum/mana veins

Keep the folder names identical under `$ITW_STUDIO/town-story-engine/assets/fantasy_cc0/` so `upload_assets.py`'s regex scanner packs every referenced `.gltf`, `.bin`, and `.png` automatically for Colab GPU renders.
