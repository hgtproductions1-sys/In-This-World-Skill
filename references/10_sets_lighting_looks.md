# 10 — Sets, Weather, Lighting Looks & The v5 Readability Lift

Lighting happens **inside Blender before rendering**. Post-production grading (`grade.py`) can boost punch and saturation, **but it cannot recover shadowed detail clipped near pure black (`0..20/255`)**. Lifting the Crisis and Sanctum look lighting in v5 fixed dark muddy shots cleanly (`assets/guidelines/ep26_v5_readability_lift.jpg`).

---

## 1. Set Library & Per-Set Collision Export

Every episode uses **2–3 distinct 3D sets** under `town-story-engine/bounce/render/setlib/`:
- **Korean Fantasy Sets**: `kr_hunter_citadel`, `kr_crimson_gate_bridge`, `kr_monarch_sanctum`.
- **General / Magic / Contemporary Sets**: `boss_throne_hall`, `dungeon_gate_plaza`, `forbidden_library`, `magic_academy`, `sky_sanctuary`, `clockwork_tower`, `north_pole`, `xmas_driveway`, `xmas_living_room`, `xmas_school_courtyard`, `xmas_town_square`.
- Distant silhouettes and city/mountain rings are rendered via `bounce/render/world_vista.py`.

### Mandatory Collision Cache (`export_collide.py`)
Whenever you create or modify a set in `setlib/`, export its world AABB collision file (`setlib/<set>.collide.json`) so `shot_check.py` and `shot_tuner.py` detect walls and pillars blocking cameras:

```bash
cd "$ITW_STUDIO/town-story-engine"
# CRITICAL: Run ONE set per Blender process! Running multiple sets in one process can cross-contaminate scene state.
for s in kr_hunter_citadel kr_crimson_gate_bridge kr_monarch_sanctum; do
  "$BLENDER_BIN" -b --factory-startup --python bounce/tools/export_collide.py -- "$s"
done
```

---

## 2. Weather & Look Presets (`sets.py`)

`bounce/render/sets.py` pairs `LOOKS` (exposure, sat, contrast, lift, bloom, distance haze, DOF curve, sun key, sky ambient) with `weather` (`storm_rain`, `crimson_tempest`, `abyss_ash`, `golden_dawn`).

### Ep26 Active Looks (Including v5 Readability Overrides)

| Look Key | Used On | Key Parameters (`sets.py`) | Target Mood & Brightness |
|---|---|---|---|
| `kr_storm_night` | Cold-open & Citadel courtyard beats | `exposure` `0.30` (`_v5`), cool steel-blue storm sky, high contrast | Dramatic wet stone & sparkling raindrops; hero blades & grey tags pop |
| `kr_crimson_severance` *(maps to `_v5`)* | Bridge gate-break & Severance Crisis | `exposure=0.42`, `lift=(0.026, 0.008, 0.018)`, `sun.energy=4.3` (`#ff9a86`), `ambient=1.25` (`#a86a9a`), `haze.max=0.70` | Crimson apocalypse sky while preserving **clear face & armor detail (`luma 45–100`)** |
| `kr_sovereign_gold_storm` *(maps to `_v5`)* | Monarch Sanctum Climax & 16-Sword Finale | `exposure=0.42`, `lift=(0.022, 0.018, 0.028)`, `sun.energy=4.1` (`#ffe9b4`), `ambient=1.15` (`#8a9ce4`), `haze.max=0.66` | High-stakes night storm where dark obsidian & gold both read sharply |
| `kr_golden_dawn` | Ending Resolution (B57–B63) | Warm sunrise sun, bright ambient fill, crisp clear haze | Cathartic warm gold morning celebration |

> **Important Code Caveat**: `bounce/render/sets.py` executes `import bpy` at module top level, so it **cannot be imported cleanly in standard Python outside Blender**. Inspect or patch `LOOKS` as text / via `colab_patch_looks.py`, and execute look checks through headless Blender (`blender -b --python ...`).

---

## 3. The Hero-Beat Luma Standard (`>= ~40 / 255` After Grade)

After v4 rendered, dark crisis and sanctum scenes measured only **20–35 / 255** mean luma after `"vivid"` grading. Applying `looks_v5.py` raised those beats to **45–100 / 255**:

1. **Always Probe Single Frames First (`studio/colab/colab_looktest.py`)**:
   Before launching a full 64-beat GPU batch on a new look or custom set, render 1–2 mid-beat test frames on GPU, run `grade.grade(rgb_float01, "vivid")` (remember: **`grade()` expects `float32` `0..1` RGB**, not `uint8` `0..255`!), and print `arr.mean()` (`* 255`).
2. **Gate Threshold**: Every hero beat's graded mean luminance MUST sit at **`>= ~40 / 255`** (ideally `45–110` for stormy/dark fights, `110–170` for daylight/dawn).
3. **Tune Lighting, Not Heavy Post**: If any test frame scores `< 40`, raise `ambient.strength`, `sun.energy`, `exposure`, or shadow `lift` in `LOOKS` inside `sets.py` until raw EEVEE shadows hold color detail.
4. **Targeted Pass-2 Re-Render (`colab_pass2.py`)**: If you discover dark beats mid-run, patch `sets.py`, push the tiny `bounce/render/sets.py` update to your GPU worker, and re-render **only those beat indices** (`colab_pass2.py`) rather than throwing away the whole episode!
