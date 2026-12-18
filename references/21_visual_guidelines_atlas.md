# 21. Visual Guidelines Atlas (All 21 Reference Sheets, Archetype Chart & Ep26 v5 Proof Renders)

> **Purpose:** Visual engineering reference pairing all **21 curated artwork sheets, physics diagrams, Forma weapon catalogs, the 7-archetype telemetry chart, and Episode 26 v5 QA milestone frames** inside [`assets/guidelines/`](../assets/guidelines/) with exact measured pass metrics (`1920×1080`, `24 fps`, `467.25 s`, `11,214` frames, **`758.34 MB`**, hero graded luma **`45–100 / 255`**, **`156` VFX**, **`108` face decals**, **`0` blocking/overlap errors**, **`-14.0 LUFS` / `-1.8 dBFS`**).
> **Canonical Sources:** [`FUTURE_GUIDELINE_SPEC.md`](../studio/townvid/episodes/026/FUTURE_GUIDELINE_SPEC.md), [`examples/ep26_one_million_mortal_swings/README.md`](../examples/ep26_one_million_mortal_swings/README.md), [`22_in_this_town_reference_corpus_study.md`](./22_in_this_town_reference_corpus_study.md).

---

## 1. Core Engineering Guidelines (Physics, Combat, Camera, Faces & Luma Lift)

### 1.1 R6 Movement Guideline & Ep26 Motion Contact Proof

| Engineering Standard | Reference Board | Exact Passing Invariants |
|---|---|---|
| **R6 Locomotion & Bounce Curve Spec** | ![R6 Movement Guideline](../assets/guidelines/ep26_r6_movement_guideline.jpg) | `4 fr @ 24 fps` walk grid, `3 fr` combat run, `pitch_legs = 1.0`, `root.ground = 1.0`, `"XZY"` limb Eulers (`raise = -out` overhead), `amp_deg = 1.45` living breathing inside `_is_free ±0.06 s` guards |
| **Ep26 v2 Continuous Acting Proof** | ![R6 Motion Proof](../assets/guidelines/ep26_r6_motion_proof.jpg) | **Measured Ep26 Result:** **`747 / 747` (`100%`)** active motion windows—zero frozen statues while narration discusses a character (`Rule #3`) |

---

### 1.2 Duel Facing, Standoff Floor & Spectator Focus (Ep26 v4)

![Fight Facing & Standoff Guideline](../assets/guidelines/ep26_v4_fight_facing_guideline.jpg)

Pass/Fail gates audited cleanly by `audit_ep26.py`:
1. **Face-to-Face Lock:** Combatants lock `root.yaw` directly down opponent axis (**`dot >= 0.78`** audit floor, **`0.86`** continuous `0.08 s` solver snap) with single yaw ownership (`Rule #4`, `0` sawtooth turns in slow-mo).
2. **Standoff Floor (`>= 1.25` studs; engine `MIN_COMBAT_STANDOFF = 1.62`):** Prevents overlapping torsos or blades phasing sideways into ribs (`0` standoff errors).
3. **2-Frame Hitstop -> Damped Spring Recoil:** `nospring` freezes impact apex cleanly for `2` frames at `24 fps`, then rebounds with `(0.14, 0.36)` heavy springs (`Rule #5`).
4. **Spectator Awareness:** Every flanking citadel witness rotates toward duel midpoint and flinches dynamically on shockwaves (`0` spectator errors).

---

### 1.3 Cinematography Grammar, `bullet_cam` Slow-Mo & Optical Transitions (Ep26 v4)

| Engineering Standard | Reference Board | Measured Ep26 v5 Spec |
|---|---|---|
| **Anime Camera & Transition Grammar** | ![Cinematography Guideline](../assets/guidelines/ep26_v4_cinematography_guideline.jpg) | `>= 2` cuts per beat (`planlib.py`: `sakuga_clash`, `ots`, `low_hero`, `whip_to`, `fly_to`, `zolly_hero`, `bullet_cam`), head-locked lens shift (`top_y ~ 0.34`), `zoom_inout` pulses (`+0.44 / -0.28`) |
| **Live Ep26 Combat Cinematography** | ![Combat Cinematography Proof](../assets/guidelines/ep26_v4_combat_cinematography_proof.jpg) | **`16` slow-mo beats (`0.14–0.18×`, `drift_errs=[]`)**, **`32` post transitions** (`SLASH_WIPES`, `WHIP_PANS`, `CRASH_ZOOMS`, `DAWN_DISSOLVES`, `SAKUGA_IMPACT_BEATS`) + **`813` bullet-optic frames** |

---

### 1.4 `18 × 6 = 108` Expressive Face Decals & Audio-Locked Lip-Sync (Ep26 v3)

![Faces & Lip Sync Sheet](../assets/guidelines/ep26_v3_faces_lipsync_sheet.jpg)

Verified on `29` Ep26 dialogue beats (`0` lip-sync errors):
- **`108` vector decals (`build_expressive_faces.py`):** `18` emotions × `6` states (`rest`, `blink`, `talk_m`, `talk_o`, `talk_a`, `talk_e`).
- **Pre-Reaction Anticipation:** Automatic `1`-frame `worried`/`determined` beat right before `"shock"` / `"furious"` snaps (`STYLE.md §8.2`).
- **Audio Gating (`lip_sync.py`):** Strictly animates `"quoted speech"` and martial `"huss"` breaths (`<= 40 ms` audio-visual offset), keeping `[SYSTEM]` text panels and narrator exposition closed cleanly.

---

### 1.5 v5 Dark-Set Readability Lighting Lift (`looks_v5.py` — `>= ~40 / 255` Luma Gate)

![Readability Lift Comparison](../assets/guidelines/ep26_v5_readability_lift.jpg)

Proof of **`Rule #7` (Lighting first, grading second)**:
- Lifts dark `kr_crimson_gate_bridge` (`kr_crimson_severance_v5`) and `kr_monarch_sanctum` (`kr_sovereign_gold_storm_v5`) via `exposure +0.42`, ambient `strength 1.15–1.25`, grazing sun azimuths, and targeted **`colab_pass2.py`** re-renders.
- Raised Ep26 dark crisis beats cleanly from blurry **`~20–35 / 255`** to sharp **`45–100 / 255`** hero luma after `vivid` grading!

---

## 2. Procedural Weapons, Magic Artifacts & Native Blender VFX Atlases

| Visual Sheet | Preview Board | Assets & Standards Documented |
|---|---|---|
| **KR Light Novel Arsenal & HUD** | ![Forma KR Novel Sheet](../assets/guidelines/forma_kr_novel_sheet.jpg) | `black_iron_greatsword` (`3.32`), `sovereign_hwandudaedo` (`3.48`), `sun_apostle_spear` (`3.62`), `abyssal_monarch_cleaver` (`3.73`), `aegis_crystal_shield` (`1.82`), holographic blue/gold/red windows, craters, spark cones |
| **Fantasy Magic Arsenal** | ![Forma Magic Arsenal Sheet](../assets/guidelines/forma_magic_arsenal_sheet.jpg) | `astral_greatsword`, `arcane_grimoire`, `blank_grimoire`, `elder_mana_staff`, `spirit_shield` (`propinfo.py` registered) |
| **Reusable VFX Library** | ![Forma VFX Library Sheet](../assets/guidelines/forma_vfx_library_sheet.jpg) | Modular rune circles, beams, slashes & shock-ring templates exportable via optional Forma (`sculta`) or pure Blender `.glb` |
| **Blender VFX Scale Tiers (`Rule #6`)** | ![Blender VFX Guideline](../assets/guidelines/ep26_vfx_blender_guideline.jpg) | Native `blender_vfx.py` builders scaling **`3.8 m` mortal -> `14–18 m` SSS -> `24–28 m` Myth -> `35 m` finisher**, keeping character aura pillars thin (`×0.62` radius) so faces stay crystal clear (`156` VFX, `0` errors) |
| **EEVEE Shader Look-Dev Grid** | ![VFX Look-Dev Grid](../assets/guidelines/ep26_vfx_lookdev_grid.jpg) | Multi-panel emission/Fresnel/noise verification (`glow_mat`, `plasma_mat`, `fresnel_dome_mat`, `no_haze=True`, `scale=(0,0,0)` persistent-cache bounds) |

---

## 3. Episode 26 Final Production Deliverables (`1920×1080` Benchmark)

### 3.1 Final Thumbnail (`THUMB`) & Full `64`-Beat Contact Sheet

| Deliverable | Proof Render | Visual Inspection Gate |
|---|---|---|
| **Ep26 `1920×1080` Thumbnail** | ![Ep26 Thumbnail](../assets/guidelines/ep26_thumbnail.jpg) | Diagonal hero confrontation (`sovereign_hwandudaedo` gold glow vs Vaelkor crimson abyssal flames), `THUMB_BADGE` & `THUMB_TITLE` clear of faces |
| **`64`-Beat `8×8` Contact Sheet** | ![Ep26 Contact Sheet](../assets/guidelines/ep26_contact_sheet.jpg) | End-to-end continuity verification across **`467.25 s` / `11,214` frames**: warm citadel -> storm night -> crimson bridge -> obsidian sanctum -> golden dawn |

### 3.2 All 6 Mandatory Milestone QA Stills (`QA` in `ep_config.py`)

Note that `transitions.py` shields **`±4` frames** around every `QA` and `THUMB` timestamp so high-contrast Sakuga impact flashes never corrupt stills:

| Milestone | Beat / Scene Role | QA Still | Acceptance Criteria |
|---|---|---|---|
| **01 · Hook** | Storm Kata (`< 1.0 s` `"Huss!"` intro) | ![QA 01 Hook](../assets/guidelines/ep26_qa_01_hook_storm_huss_kata.jpg) | Dynamic blade arc, `huss_cc_0..2` timing sync, hero clearly readable above `50 / 255` luma |
| **02 · Setup** | Citadel `18`-Cast Guild Trial | ![QA 02 Setup](../assets/guidelines/ep26_qa_02_citadel_18cast_trial.jpg) | Packed citadel courtyard + `18 m Solar Judgment` / hologram UI (`0` overlapped actors, `CLUTTER = 0`) |
| **03 · Betrayal** | Crimson Gate Bridge Severance | ![QA 03 Bridge](../assets/guidelines/ep26_qa_03_bridge_crimson_severance.jpg) | Distinct `kr_crimson_severance_v5` readability (`45–100` luma), clear fleeing rival vs isolated hero |
| **04 · Awakening** | `#1,000,000` Sovereign Evolution | ![QA 04 Awakening](../assets/guidelines/ep26_qa_04_millionth_swing_gold_awaken.jpg) | `16` orbiting `3.75 m` golden swords crown (`bvfx_sovereign_halo`), thin face-safe plasma vortex |
| **05 · Climax** | Sakuga Monarch Blade Clash | ![QA 05 Climax](../assets/guidelines/ep26_qa_05_sakuga_monarch_blade_clash.jpg) | Locked eye-to-eye duel alignment (`dot >= 0.86`), crisp `bvfx_clash_burst` sparks at exact blade cross |
| **06 · Ending** | Golden Dawn Citadel Epilogue | ![QA 06 Ending](../assets/guidelines/ep26_qa_06_ending_golden_dawn_citadel.jpg) | Warm sunrise fill, relaxed grounded boots, healed ally smiles (`"happy"`), clean loop setup |

---

## 4. Complete 20-File Asset Index (`assets/guidelines/`)

- **Physics, Combat & Facing:** `ep26_r6_movement_guideline.jpg`, `ep26_r6_motion_proof.jpg`, `ep26_v4_fight_facing_guideline.jpg`
- **Camera, Lighting & Faces:** `ep26_v4_cinematography_guideline.jpg`, `ep26_v4_combat_cinematography_proof.jpg`, `ep26_v3_faces_lipsync_sheet.jpg`, `ep26_v5_readability_lift.jpg`
- **VFX & Forma Sheets:** `ep26_vfx_blender_guideline.jpg`, `ep26_vfx_lookdev_grid.jpg`, `forma_kr_novel_sheet.jpg`, `forma_magic_arsenal_sheet.jpg`, `forma_vfx_library_sheet.jpg`
- **Ep26 v5 Master Deliverables:** `ep26_thumbnail.jpg`, `ep26_contact_sheet.jpg`, `ep26_qa_01_hook_storm_huss_kata.jpg`, `ep26_qa_02_citadel_18cast_trial.jpg`, `ep26_qa_03_bridge_crimson_severance.jpg`, `ep26_qa_04_millionth_swing_gold_awaken.jpg`, `ep26_qa_05_sakuga_monarch_blade_clash.jpg`, `ep26_qa_06_ending_golden_dawn_citadel.jpg`

### Quick Pre-GPU Smoke Strip Verification (`Step 5` of `SKILL.md`)

Always generate and inspect a 6-tile CPU smoke strip *before* launching Colab GPU workers:
```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/cpu_render.py" \
  --ep 027 --smoke 0,9,23,38,47,56
# Inspect $ITW_OUT_DIR/ep27_smoke_strip.jpg — confirm zero black silhouettes, clean facing, and legible faces!
```

---

## 5. Per-Category Visual QC Inspection Rubric (Pass vs Fail → Fix Manual)

Use this visual inspection checklist whenever reviewing `epNN_smoke_strip.jpg`, `epNN_qa_*.jpg`, `epNN_contact_sheet.jpg`, or `epNN_thumbnail.jpg`:

| Visual Category (`assets/guidelines/`) | Pass Appearance | Common Visual Defect | Target Manual & Exact Fix |
|---|---|---|---|
| **R6 Gait & Motion** (`ep26_r6_movement_guideline.jpg`, `ep26_r6_motion_proof.jpg`) | Feet lift cleanly per step on `4 fr` walk / `3 fr` run grids; `100%` breathing movement | Ice-skating sliding boots, bent-back overhead shoulders, frozen bystanders | [`06_motion_acting_lipsync.md`](./06_motion_acting_lipsync.md) & [`19_r6_rig_and_bounce_physics_bible.md`](./19_r6_rig_and_bounce_physics_bible.md) (`pitch_legs=1`, `"XZY"`) |
| **Duel Facing & Standoff** (`ep26_v4_fight_facing_guideline.jpg`, `ep26_qa_05_*`) | Swords cross accurately across `1.62–1.84` stud separation; zero chest intersections | Fighters slashing past empty air (`dot < 0.78`), sawtooth slow-mo yaw flips | [`07_fight_choreography.md`](./07_fight_choreography.md) (`_enforce_duel_facing`, single `root.yaw` owner) |
| **Camera & Transitions** (`ep26_v4_cinematography_guideline.jpg`, `ep26_v4_combat_cinematography_proof.jpg`) | Faces stay in upper-third (`top_y ~ 0.34`); slash wipes & Sakuga impact flashes punctuate hits | Sliced foreheads during pushes, flash frame ruining QA screenshot | [`08_cinematography_camera.md`](./08_cinematography_camera.md) (`shots.py` lens shift, `±4` QA guard) |
| **Faces & Lip-Sync** (`ep26_v3_faces_lipsync_sheet.jpg`) | Sharp cartoon linework above ASS captions; mouth open matches vowel & closes on pauses | Flapping mouth on silent `[SYSTEM]` hologram lines or narrator exposition | [`06_motion_acting_lipsync.md`](./06_motion_acting_lipsync.md) (`24 Hz` RMS gate, `_extract_dialogue_spans`) |
| **VFX & Forma Weapons** (`ep26_vfx_blender_guideline.jpg`, `forma_*.jpg`) | Hollow Fresnel barrier rims + thin `radius=0.88` aura pillars keep eyes 100% clear | Solid matte glowing balls hiding characters; props floating off palm grip | [`09_vfx_scale_guide.md`](./09_vfx_scale_guide.md) (`fresnel_dome_mat`, `propinfo.py` grip offset) |
| **Dark-Set Luma Lift** (`ep26_v5_readability_lift.jpg`, `ep26_qa_03_*`) | Crisis basalt & Sanctum obsidian keep crisp edge highlights (`45–100 / 255` mean luma) | Crushed charcoal `#151B28` hero blobs melting invisibly into bridge walls (`< 35`) | [`10_sets_lighting_looks.md`](./10_sets_lighting_looks.md) (`looks_v5.py` exposure `+0.42` + `colab_pass2.py`) |
| **Final Delivery & Thumbnail** (`ep26_contact_sheet.jpg`, `ep26_thumbnail.jpg`) | Rich color curve across all 64 beats; thumbnail text crisp above bottom vignette | Dark muddy tile, pill badge overlapping hero eye, washed Filmic contrast | [`15_master_qc_delivery.md`](./15_master_qc_delivery.md) (`view_transform="Standard"`, `build_thumbnail()`) |

---

## 6. Quick Automated Frame Luma & Contact-Sheet Diagnostic Snippet

Before committing to a final encode—or right after pulling dark bridge/sanctum segments via `loops.sh`—measure frame-by-frame graded brightness directly on your local CPU:

```python
import glob, numpy as np
from PIL import Image

# Measure Rec.709-like grayscale mean luma per beat folder under frames_cpu/:
for idx in (0, 9, 23, 28, 38, 47, 55):
    p = sorted(glob.glob(f"segs_cpu/{idx}/frames/*.png"))
    if p:
        arr = np.asarray(Image.open(p[len(p) // 2]).convert("L"), dtype=np.float32)
        print(f"seg={idx:02d} mid={p[len(p)//2]} raw_mean_luma={arr.mean():.1f}/255")
```

Target threshold: **every dark crisis/sanctum hero shot measures `>= ~40 / 255` after `vivid` grading (`looks_v5.py` Ep26 benchmark: `45–100 / 255`)**. Whenever a shot measures below threshold, adjust light energy/ambient inside `looks_v5.py` first—never over-crank contrast inside `grade.py`.

---

## 7. Multi-Panel Proof Sheet Generators in Code

You do not hand-stitch guideline boards in Photoshop—every board in `assets/guidelines/` is generated deterministically from Python proof harnesses:

### 7.1 `2×5` VFX Look-Dev & Cinematography Grid (`smoke_ep26_v2.py` Lines 183–200)

[`smoke_ep26_v2.py`](../studio/townvid/shared/smoke_ep26_v2.py) renders `10` peak keyframes (`B00`, `B07`, `B09`, `B23`, `B33`, `B38`, `B46`, `B49`, `B53`, `B55`) at `960×540 --samples 2`, resizes each to `640×360`, stamps crisp yellow-on-obsidian titles (`(253, 224, 71)` on `(10, 14, 24)`), and stitches the `2×5` board (`1280×1800`). Pass `--only 23,49` to refresh only edited segments!

### 7.2 24-Tile GPU Lighting Contact Sheet (`colab_proof.py`)

Before triggering a full `64`-segment Colab T4 run, [`colab_proof.py`](../studio/colab/colab_proof.py) renders `2` sample timestamps (`38%` and `80%` duration) across `12` milestone beats (`[0, 7, 16, 17, 23, 31, 33, 40, 47, 49, 55, 56]`) at `640×360 --samples 4` using `3` GPU workers, stamping `B<idx> f<frame>` tags onto a `4×6` sheet (`/content/proof_v5.jpg`).

### 7.3 14-Piece Forma Asset Validation Catalog (`build_forma_kr_novel.py`)

[`build_forma_kr_novel.py`](../studio/townvid/shared/build_forma_kr_novel.py) validates every `.glb` mesh via strict watertight evaluation (`sculta eval --strict`) and stitches all `14` models (`black_iron_greatsword`, `sovereign_hwandudaedo`, `sun_apostle_spear`, `abyssal_monarch_cleaver`, `aegis_crystal_shield`, `3` hologram windows, and `6` VFX prototypes) into `forma_kr_novel_sheet.jpg` (`assets/guidelines/`). Use this board before equipping any weapon in `build_epNNN.py` to confirm handle orientation (`+Y` edge forward) and proportion!

---

## 8. Visual Guideline Workflow for New Episodes (`Ep027+`)

1. Generate your `build_epNNN.py` + `audit_ep26.py` (`0` errors) + `shotcheck_all.py` (`0` warnings).
2. Run `cpu_render.py --ep NNN --smoke 0,9,23,38,47,56` (`~60 s`) and compare directly against Section 5's Pass vs Fail table above.
3. Run `colab_proof.py` (or `colab_looktest.py`) on Colab T4 to verify dark set exposure (`>= 40/255`) before queueing full-length workers.
4. After `master.py --ep NNN`, inspect all `4×4` tiles (`contact_sheet.jpg`), all `6` `qa_*.jpg` frames, and `thumbnail.jpg` before calling `upload_folder_episode.py`.

---

## 9. Inside `ep26_r6_motion_proof.jpg` — The `3×6` `24 fps` Frame-Sequence Proof (`smoke_ep26_v2.py`)

Single-frame contact sheets can hide sliding boots or dead-stiff pauses between cuts. To verify true frame-to-frame fluidity at `24 fps`, [`smoke_ep26_v2.py`](../studio/townvid/shared/smoke_ep26_v2.py) (`lines 208–252`) stitches an `18`-panel (`3×6`, `420×236` tiles = `2520×708`) consecutive-frame progression sheet (`ep26_v2_motion_proof.jpg`):

| Row | Beats & Frames Rendered (`24 fps`) | Specific Motion/Acting Failure Rule Verified |
|---|---|---|
| **Row 1 (6 panels)** | `Beat 0` (`f3, f7, f11, f15, f19, f24` — `HUSS kata`) | Overhead swing arc continuity, blade smear placement, & bullet-time transition |
| **Row 2 (6 panels)** | `Beat 2 f88`, `Beat 7 f72`, `Beat 14 f56/60/64/68` | Shield -> kneel tag gaze, still Tae-Min guard + 4-frame `tend_hands` lip-sync talk cycle |
| **Row 3 (6 panels)** | `Beat 33 f46/52/58`, `Beat 46 f18/30/42` | Slow-mo blade catch orbital wrap (`dot >= 0.86`) & `exchange_flurry` multi-angle standoff |

### Locked Ep26 v5 Benchmark Summary (Copy Into Future `FUTURE_GUIDELINE_SPEC.md`)

| Metric | Ep26 v5 Locked Standard |
|---|---|
| **Output Video** | `1920×1080` (`16:9`), `24 fps`, `467.25 s` (`11,214` frames), `758.34 MB` |
| **Audio Mix** | `-14.0 LUFS`, `-1.8 dBFS`, `1,356` words (`0.972` ASR), `324` SFX, `8` ambience beds, `9` CC0 tracks |
| **Visual / Audit Gates** | `747/747` active motion (`100%`), `0` facing/standoff/spectator/lip/VFX errs, `BLOCK/SETBLOCK/CLUTTER 0`, crisis luma `45–100 / 255` |

---

## 10. Quick File-by-File Lookup Table (`assets/guidelines/*.jpg` → Stage Manual)

| Filename (`assets/guidelines/`) | Primary Stage Manual | What to Inspect When Debugging |
|---|---|---|
| `ep26_r6_movement_guideline.jpg` | [`19_r6_rig_and_bounce_physics_bible.md`](./19_r6_rig_and_bounce_physics_bible.md) | `4 fr` walk / `3 fr` run cadence, `"XZY"` shoulders & floor contact |
| `ep26_r6_motion_proof.jpg` | [`06_motion_acting_lipsync.md`](./06_motion_acting_lipsync.md) | `18`-panel consecutive motion arcs & zero frozen pauses (`747/747`) |
| `ep26_v4_fight_facing_guideline.jpg` | [`07_fight_choreography.md`](./07_fight_choreography.md) | Mutual eye-to-eye lock (`dot >= 0.78`) & `>= 1.62` stud standoff |
| `ep26_v4_cinematography_guideline.jpg` | [`08_cinematography_camera.md`](./08_cinematography_camera.md) | Lens-shifted framing (`top_y`), `zoom_inout`, whip & slash transitions |
| `ep26_v4_combat_cinematography_proof.jpg` | [`08_cinematography_camera.md`](./08_cinematography_camera.md) | Multi-beat `bullet_cam` slow-mo orbits (`0.14–0.18×`) |
| `ep26_v3_faces_lipsync_sheet.jpg` | [`06_motion_acting_lipsync.md`](./06_motion_acting_lipsync.md) | `18 × 6 = 108` expression decals & RMS-gated `m/o/a/e` mouth shapes |
| `ep26_v5_readability_lift.jpg` | [`10_sets_lighting_looks.md`](./10_sets_lighting_looks.md) | Dark crisis lighting lift (`~20–35` -> `45–100 / 255` mean luma) |
| `ep26_vfx_blender_guideline.jpg` | [`09_vfx_scale_guide.md`](./09_vfx_scale_guide.md) | `3.8 m` -> `35.0 m` rank scaling & transparent `bvfx_*` domes |
| `ep26_vfx_lookdev_grid.jpg` | [`09_vfx_scale_guide.md`](./09_vfx_scale_guide.md) | `glow_mat` / `plasma_mat` / `fresnel_dome_mat` emission balance |
| `forma_kr_novel_sheet.jpg` | [`04_characters_sets_assets.md`](./04_characters_sets_assets.md) | `14`-piece KR weapons, hologram UI panels & `sculta` eval props |
| `forma_magic_arsenal_sheet.jpg` | [`04_characters_sets_assets.md`](./04_characters_sets_assets.md) | Reusable fantasy swords, staves, grimoires & shields (`propinfo.py`) |
| `forma_vfx_library_sheet.jpg` | [`09_vfx_scale_guide.md`](./09_vfx_scale_guide.md) | Modular runes, shock rings & external Forma `.glb` prop templates |
| `ep26_contact_sheet.jpg` | [`15_master_qc_delivery.md`](./15_master_qc_delivery.md) | Full-episode palette progression across Acts 1–6 |
| `ep26_thumbnail.jpg` | [`15_master_qc_delivery.md`](./15_master_qc_delivery.md) | `1920×1080` `THUMB_BADGE` & contrast-scored hero composition |
| `ep26_qa_01_hook_storm_huss_kata.jpg` | [`01_pipeline_overview.md`](./01_pipeline_overview.md) | Beat `0` `< 1.0 s` `"Huss!"` katana storm hook readability |
| `ep26_qa_02_citadel_18cast_trial.jpg` | [`11_shot_check_and_tuner.md`](./11_shot_check_and_tuner.md) | `18`-actor guild assembly (`CLUTTER 0`) + `18 m Solar Judgment` |
| `ep26_qa_03_bridge_crimson_severance.jpg` | [`10_sets_lighting_looks.md`](./10_sets_lighting_looks.md) | `kr_crimson_severance_v5` basalt bridge contrast & rim highlights |
| `ep26_qa_04_millionth_swing_gold_awaken.jpg` | [`09_vfx_scale_guide.md`](./09_vfx_scale_guide.md) | `#1,000,000` Sovereign Awakening `16`-sword crown & thin aura pillar |
| `ep26_qa_05_sakuga_monarch_blade_clash.jpg` | [`07_fight_choreography.md`](./07_fight_choreography.md) | Boss duel alignment (`dot >= 0.86`) & clash spark positioning |
| `ep26_qa_06_ending_golden_dawn_citadel.jpg` | [`10_sets_lighting_looks.md`](./10_sets_lighting_looks.md) | Warm sunrise `golden_dawn` fill & healed cast epilogue (`B63`) |
| `in_this_town_6_archetypes_chart.jpg` | [`22_in_this_town_reference_corpus_study.md`](./22_in_this_town_reference_corpus_study.md) | Original 7-archetype telemetry chart synthesized from 23 reference videos (`WPM`, `cuts/min`, `luma_floor`, `SFX/10s`, 5-Act flow & 12-gate bar) |

### 21st Asset Preview — 7-Archetype Telemetry Atlas

![In This Town / In This World 7-Archetype Production Atlas](../assets/guidelines/in_this_town_6_archetypes_chart.jpg)

→ Return to [`SKILL.md`](../SKILL.md) or review [`15_master_qc_delivery.md`](./15_master_qc_delivery.md).




