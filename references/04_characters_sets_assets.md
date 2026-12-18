# 04. Characters, Expressive Faces, Weapon Props & Procedural 3D Sets

> **Purpose:** Complete asset pipeline manual covering the **16 Korean Light Novel R6 avatars** ([`build_kr_avatars.py`](../studio/townvid/shared/build_kr_avatars.py)), **108 high-contrast face decals (`18` emotions × `6` mouth states)** (`build_expressive_faces.py`), **Forma/Blender weapons & system windows** ([`build_forma_kr_novel.py`](../studio/townvid/shared/build_forma_kr_novel.py) + [`propinfo.py`](../studio/engine_overlay/town-story-engine/bounce/core/propinfo.py)), external **KayKit / Kenney `fantasy_cc0`** packs, and the **3 collidable KR sets** (`export_collide.py`).

![KR Light Novel Weapons & Props](../assets/guidelines/forma_kr_novel_sheet.jpg)
![Magic Arsenal Relics](../assets/guidelines/forma_magic_arsenal_sheet.jpg)
![Faces & Lip Sync Sheet](../assets/guidelines/ep26_v3_faces_lipsync_sheet.jpg)

---

## 1. Cast Roster & Accessory Tinting Math (`build_kr_avatars.py`)

Rather than scraping disparate incompatible 3D characters, **In This World Skill** synthesizes cohesive R6 block-anime casts cleanly by pairing:
1. **Procedural `2×` Outfit UV Atlases (`rbx/outfit.py`):** Renders sharp armor plates (`armor_plate`), trenches (`trench_chrono`), mage coats (`mage_coat`), sword robes (`haori`), and armored greaves (`greaves`) directly onto R6 UVs (`body.png`).
2. **Luminance-Preserving Donor Accessory Tinting:** Reads clean hat/hair/horn/visor meshes from Roblox catalog donors (`kai`, `belle`, `doctor`, `skye`, `ben`, `santa`, `milo`, `nora`, `jax`, `teacher`, `noel`, `red`, `theo`, `tess`) and shifts colors cleanly:

```python
def tint_texture(src_png, dst_png, target_hex, strength=0.86, bright=1.0):
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    shaded = np.clip((0.26 + 0.96 * lum) * bright, 0.0, 1.35)
    recolored = np.clip(shaded * hex_rgb01(target_hex), 0.0, 1.0)
    mixed = np.clip(rgb * (1.0 - strength) + recolored * strength, 0.0, 1.0)
```

### 1.1 Complete 16-Character Cast Specification (`Ep26`)

Notice the deliberate **silhouette height hierarchy**: `vaelkor_monarch` (`1.34×`) and `dread_knight` (`1.18×`) tower noticeably over regular fighters (`1.00–1.07×`), ensuring instant boss readability even in chaotic wide shots:

| Avatar Key | Height | Skin Hex | Outfit Top (`style`, `color`, `trim`) | Outfit Bottom (`shoes`, `sole`) | Donor Catalog IDs (`donor`: `id` -> `tint`, `str`, `bright`) |
|---|---:|---|---|---|---|
| `seo_jin` | `1.02` | `#F4CEB2` | `trench_chrono` `#151B28` / `#38BDF8` | `greaves` `#1E293B` / `#38BDF8` | `kai`: `78195816190825` → `#111622` (`0.90`, `0.92`) |
| `seo_yeon` | `1.00` | `#F9DAC4` | `armor_plate` `#F1F7FF` / `#38BDF8` | `greaves` `#F8FAFC` / `#FACC15` | `belle`: `76933646020995` → `#E2EEFF` (`0.86`, `1.16`) |
| `tae_min` | `1.07` | `#F2CBB0` | `armor_plate` `#991B1B` / `#FACC15` | `greaves` `#B91C1C` / `#FDE047` | `doctor`: `11111488248` → `#FACC15` (`0.86`, `1.16`), `skye`: `13395037201` → `#FDE047` (`0.70`, `1.12`) |
| `guildmaster_kang` | `1.14` | `#E9BE9E` | `armor_plate` `#1E293B` / `#EAB308` | `greaves` `#334155` / `#EAB308` | `ben`: `119537025570923` → `#CBD5E1` (`0.85`, `1.06`), `santa`: `9343077757` → `#94A3B8` (`0.72`, `0.96`) |
| `jin_woo` | `1.05` | `#F3CCB0` | `mage_coat` `#0F292E` / `#2DD4BF` | `greaves` `#115E59` / `#5EEAD4` | `milo`: `15069727041` → `#0D9488` (`0.86`, `1.06`) |
| `yu_na` | `0.99` | `#F8D6BE` | `mage_coat` `#2E1065` / `#F0ABFC` | `greaves` `#4C1D95` / `#E879F9` | `nora`: `10154313766` → `#C084FC` (`0.86`, `1.14`) |
| `vaelkor_monarch` | **`1.34`** | `#C8B6DC` | `armor_plate` `#09070F` / `#EF4444` | `greaves` `#1F0B18` / `#EF4444` | `jax`: `14603381296` → `#0B0814` (`0.92`, `0.82`), `teacher`: `14921100234` → `#DC2626` (`0.90`, `1.15`) |
| `dread_knight` | **`1.18`** | `#BFAFD4` | `armor_plate` `#160F29` / `#A855F7` | `greaves` `#1E1338` / `#C084FC` | `noel`: `139952763739095` → `#1E1233` (`0.90`, `0.88`), `teacher`: `14921100234` → `#A855F7` (`0.88`, `1.08`) |
| `kr_vanguard_a` | `1.06` | `#F1C8AC` | `armor_plate` `#334155` / `#93C5FD` | `greaves` `#475569` / `#93C5FD` | `red`: `10376960504` → `#1E293B` (`0.86`, `0.95`) |
| `kr_vanguard_b` | `1.08` | `#ECC2A4` | `armor_plate` `#44403C` / `#F59E0B` | `greaves` `#44403C` / `#F59E0B` | `theo`: `106533599599015` → `#3F2E21` (`0.84`, `0.95`) |
| `kr_hunter_a` | `1.02` | `#F3CCB0` | `trench_chrono` `#3B1219` / `#F87171` | `greaves` `#3B1219` / `#F87171` | `ben`: `119537025570923` → `#451A03` (`0.84`, `0.96`) |
| `kr_hunter_b` | `1.01` | `#F4CEB2` | `haori` `#1E3A2F` / `#6EE7B7` | `greaves` `#1E3A2F` / `#6EE7B7` | `skye`: `5645317235` → `#1E293B` (`0.86`, `0.98`) |
| `kr_hunter_c` | `1.02` | `#F7D5BC` | `mage_coat` `#1E1B4B` / `#818CF8` | `greaves` `#312E81` / `#818CF8` | `tess`: `74692916709346` → `#312E81` (`0.86`, `1.08`) |
| `kr_cadet_a` | `0.99` | `#F5D0B5` | `mage_coat` `#1E3A8A` / `#F8FAFC` | `greaves` `#1E3A8A` / `#93C5FD` | `kai`: `78195816190825` → `#27272A` (`0.86`, `0.96`) |
| `kr_cadet_b` | `0.98` | `#F9DAC4` | `mage_coat` `#1E3A8A` / `#FACC15` | `greaves` `#1E3A8A` / `#FACC15` | `belle`: `76933646020995` → `#3F2A1D` (`0.84`, `1.04`) |
| `kr_abyss_guard` | `1.15` | `#A89CC0` | `armor_plate` `#180D18` / `#DC2626` | `greaves` `#261019` / `#DC2626` | `teacher`: `14921100234` → `#991B1B` (`0.90`, `1.02`) |

Build command (populates both `assets/avatars_classic/<name>/` and `assets/avatars/<name>/` with `avatar.json`, `body.png`, `face.png`, and `acc_*.png`):
```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/build_kr_avatars.py"
```

---

## 2. Expressive Face System (`18` Emotions × `6` States = `108` Decals)

[`build_expressive_faces.py`](../studio/engine_overlay/town-story-engine/tools/build_expressive_faces.py) draws sharp vector RGBA face textures saved into `town-story-engine/assets/generated/faces/<emotion>_<state>.png`:

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/town-story-engine/tools/build_expressive_faces.py"
```

- **18 Base Emotions:** `neutral`, `happy`, `joy`, `grin`, `smirk`, `sad`, `crying`, `worried`, `angry`, `furious`, `determined`, `grit`, `shock`, `terror`, `pain`, `awe`, `evil`, `tired`
- **6 Dynamic States per Emotion:**
  1. `rest` (default closed/subtle mouth, open eyes)
  2. `blink` (shut eyelashes, used automatically every `2.9–4.3 s` by `lip_sync.py`)
  3. `talk_m` (bilabial pressed lips for `m`/`b`/`p`)
  4. `talk_o` (rounded aperture for `o`/`u`/`oo`/`aw`)
  5. `talk_a` (wide open jaw drop for `a`/`huss`)
  6. `talk_e` (horizontal bright vowel spread for `e`/`i`/`y`)

---

## 3. Weapons, Shields & Forma Props (`propinfo.py` + `build_forma_kr_novel.py`)

Every weapon/prop equipped via `{"who": "seo_jin", "do": "hold", "item": "<name>", "at": 0.0}` looks up its exact right-arm offset `(gx, gy, gz)` and local Euler grip rotation `(rx, ry, rz)` inside [`propinfo.py`](../studio/engine_overlay/town-story-engine/bounce/core/propinfo.py):

### 3.1 Registered Handheld Weapons & Artifacts (`PROPS`)

| Prop Name | Bounding Box `(X × Y × Z studs)` | Grip Offset `(x, y, z)` | Hold Rotation `(deg)` | Visual Role |
|---|---:|---:|---:|---|
| `black_iron_greatsword` | `0.24 × 0.80 × 3.32` | `(0.0, -0.52, -1.52)` | `(-76, 0, 0)` | Seo Jin's notched mortal blade (Beats `00–38`) |
| `sovereign_hwandudaedo` | `0.32 × 1.62 × 3.48` | `(0.0, -0.56, -1.52)` | `(-76, 0, 0)` | Evolved golden-halo Korean ring-pommel greatsword (`38–63`) |
| `sun_apostle_spear` | `0.26 × 1.15 × 3.62` | `(0.0, -1.30, -1.52)` | `(-78, 0, 0)` | Baek Tae-Min's SSS solar long-spear |
| `abyssal_monarch_cleaver` | `0.30 × 1.70 × 3.73` | `(0.0, -0.58, -1.54)` | `(-74, 0, 0)` | Vaelkor's massive jagged abyssal greatsword |
| `aegis_crystal_shield` | `1.48 × 0.18 × 1.82` | `(0.0, -0.92, -1.66)` | `(-90, 0, 0)` | Seo Yeon's azure diamond kite shield |
| `astral_greatsword` | `0.33 × 1.64 × 3.37` | `(0.0, -0.48, -1.52)` | `(-76, 0, 0)` | Kaelos / high-rank glowing relic blade |
| `shadow_katana` | `0.56 × 0.56 × 3.11` | `(0.0, -0.38, -1.52)` | `(-78, 0, 0)` | Agile assassin katana |
| `rusty_katana` | `0.40 × 0.39 × 2.75` | `(0.0, -0.35, -1.52)` | `(-78, 0, 0)` | Worn starter katana |
| `elder_mana_staff` | `0.88 × 0.46 × 3.20` | `(0.0, -1.25, -1.52)` | `(-82, 0, 0)` | Yu-Na arch-mage catalyst staff |
| `spirit_shield` | `1.59 × 0.15 × 1.84` | `(0.0, -0.92, -1.68)` | `(-90, 0, 0)` | Semi-translucent barrier shield |
| `arcane_grimoire` | `1.16 × 0.95 × 0.97` | `(0.0, -0.10, -1.72)` | `(-90, 0, 0)` | Floating / handheld spellbook |

*Note on Forma/`sculta`:* `build_forma_kr_novel.py` can export `.glb` props using optional **Forma / `sculta`** (`github.com/wrong-nebula/forma`, GPL-3.0, **not vendored** in this repo), OR you can export pure standard Blender `.glb` weapons directly into `assets/forma/` without installing Forma. Note that for **active spell/slash VFX**, native Blender shader effects (`FX.bvfx_*` in `09_vfx_scale_guide.md`) replace static Forma FX props so translucency and faces remain razor sharp!

### 3.2 External CC0 Set Architecture Packs (`fantasy_cc0/`)

Large stone blocks, castle battlements, gothic lanterns, and props inside custom sets pull cleanly from two verified **CC0 1.0 Public Domain** packs:
- **Kenney Castle Kit / Holiday Kit** (`https://kenney.nl/assets`)
- **KayKit Dungeon, Medieval Builder, Forest Nature & Skeletons** (`https://kaylousberg.itch.io`)
Install into `$ITW_STUDIO/town-story-engine/assets/fantasy_cc0/` (`check_env.py` checks this folder automatically).

---

## 4. The 3 Procedural KR Sets & Collidable Navmesh Rule (`setlib/`)

Every stage in `bounce/render/setlib/` ships three synchronized artifacts: `<set>.py` (procedural Blender geometry & materials), `<set>.json` (lights/horizons), and `<set>.collide.json` (world AABB walls used by `shot_check.py`):

| Set Key | Acts | Surface Anchors (`SURFACES`) | Seat Anchors (`SEATS`) |
|---|---|---|---|
| `kr_hunter_citadel` | `hook`, `world`, `ending` | `constellation_altar` `z=3.05` | `bench_l (-14.5, 2.2)`, `bench_r (14.5, 2.2)` |
| `kr_crimson_gate_bridge` | `crisis` | `vanguard_barricade` `z=2.65` | `bench_l (-13.5, 2.4)`, `bench_r (13.5, 2.4)` |
| `kr_monarch_sanctum` | `low`, `climax` | `monarch_dais` `z=3.15` | `throne (0.0, -16.0, yaw=0.0, h=2.40)` |

### CRITICAL: `export_collide.py` Must Run ONE Set Per Blender Process!

When exporting `.collide.json` after editing any `<set>.py` file, **always invoke a separate Blender process per set**—loading multiple sets sequentially inside one Blender Python process causes residual geometry names to pollute the second collider export:

```bash
for s in kr_hunter_citadel kr_crimson_gate_bridge kr_monarch_sanctum; do
  "$BLENDER_BIN" -b --python "$ITW_STUDIO/town-story-engine/bounce/tools/export_collide.py" -- "$s"
done
```

---

## 5. Exact Output Schemas & Reusable Asset Dictionaries

### 5.1 Compiled Character Spec (`assets/avatars_classic/<name>/avatar.json`)

Every character written by `build_kr_avatars.py` shares this identical JSON structure read by `blender/rbx_import.py`:

```json
{
  "name": "seo_jin",
  "rig": "R6",
  "height": 1.02,
  "parts": {
    "Head": {"color": [0.957, 0.808, 0.698]},
    "Torso": {"scale": [2, 2, 1]},
    "Left Arm": {}, "Right Arm": {}, "Left Leg": {}, "Right Leg": {}
  },
  "accessories": [
    {
      "id": 78195816190825,
      "name": "windswept_hair",
      "texture": "acc_78195816190825.png",
      "tint": [1.0, 1.0, 1.0]
    }
  ]
}
```

### 5.2 Supported `rbx/outfit.py` Top & Bottom Styles

| Top Style Key | Visual Silhouette | Bottom Style Key | Matching Notes |
|---|---|---|---|
| `"trench_chrono"` | High-collar long hunter coat + neon trim lines | `"greaves"` | Ideal for protagonists (`seo_jin`) & scouts (`kr_hunter_a`) |
| `"armor_plate"` | Segmented chest pauldrons + metallic crest bevels | `"greaves"` | Knights, guildmasters, SSS prodigies, monarchs |
| `"mage_coat"` | Open lapelled scholar/arch-mage robes | `"greaves"` | Mages (`yu_na`, `jin_woo`, cadets) |
| `"haori"` | Diagonal kimono/eastern swordsman jacket | `"greaves"` | Martial rangers (`kr_hunter_b`) |

### 5.3 Verbatim Surface & Seat Anchor Dictionary (`propinfo.py`)

Snap props onto furniture tops (`{"prop": "arcane_grimoire", "on": "constellation_altar"}`) or seat actors cleanly (`{"who": "vaelkor", "do": "sit", "on": "throne"}`) using these verified coordinates:

```python
# SURFACES: set_name -> {anchor_name: (x0, y0, x1, y1, z_top)}
SURFACES = {
    "kr_hunter_citadel":      {"constellation_altar": (-2.6, -8.2, 2.6, -5.6, 3.05)},
    "kr_crimson_gate_bridge": {"vanguard_barricade":  (-3.0, -7.6, 3.0, -5.2, 2.65)},
    "kr_monarch_sanctum":     {"monarch_dais":        (-3.4, -10.2, 3.4, -7.4, 3.15)},
}

# SEATS: set_name -> {seat_name: (x, y, yaw_deg, seat_height_z)}
SEATS = {
    "kr_hunter_citadel":      {"bench_l": (-14.5, 2.2, 0.0, 1.50), "bench_r": (14.5, 2.2, 0.0, 1.50)},
    "kr_crimson_gate_bridge": {"bench_l": (-13.5, 2.4, 0.0, 1.45), "bench_r": (13.5, 2.4, 0.0, 1.45)},
    "kr_monarch_sanctum":     {"throne":  (  0.0,-16.0, 0.0, 2.40)},
}
```

### 5.4 Collider Navmesh Output (`<set>.collide.json`)

Exported cleanly per process by `bounce/tools/export_collide.py`:
```json
{
  "set": "kr_monarch_sanctum",
  "boxes": [
    {"name": "Pillar_L1", "min": [-14.2, -10.5, 0.0], "max": [-11.8, -8.1, 18.0]},
    {"name": "Monarch_Throne", "min": [-2.8, -18.5, 0.0], "max": [2.8, -14.2, 9.5]}
  ]
}
```

### 5.5 108-File Expressive Face Naming Matrix (`assets/generated/faces/`)

Verify all `18` emotions × `6` states exist after running `build_expressive_faces.py`:
```text
<emotion>_rest.png      # Default closed/subtle expression
<emotion>_blink.png     # Eye blink state (auto-inserted every 2.9-4.3s)
<emotion>_talk_m.png    # Pressed lips (m/b/p phoneme)
<emotion>_talk_o.png    # Rounded vowel (o/u/oo/aw)
<emotion>_talk_a.png    # Open jaw drop (a / martial "huss")
<emotion>_talk_e.png    # Wide horizontal spread (e/i/y)
```
where `<emotion>` spans `neutral`, `happy`, `joy`, `grin`, `smirk`, `sad`, `crying`, `worried`, `angry`, `furious`, `determined`, `grit`, `shock`, `terror`, `pain`, `awe`, `evil`, `tired`.

→ Next: read [`05_beat_dsl_and_staging.md`](./05_beat_dsl_and_staging.md) to compose beats cleanly using `planlib.beat()`, `_face()`, overhead rank `DEFAULT_TAGS`, weapon holds, and `FX.bvfx_*` triggers.
