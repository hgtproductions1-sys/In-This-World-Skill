# 11. Static Shot Validation (`shot_check.py`), Greedy Auto-Tuner & Smoke Strips

> **Purpose:** Automated quality-gate reference ensuring **zero occluded subjects, zero cameras clipping inside citadel walls, zero foreground character clutter, zero captions over eyes, and zero backwards speakers** before committing GPU render time (`Ep26`: `BLOCK 0`, `SETBLOCK 0`, `CLUTTER 0`, `CHECKFAIL 0`).
> **Canonical Sources:** [`shot_check.py`](../studio/engine_overlay/town-story-engine/bounce/tools/shot_check.py), [`shotcheck_all.py`](../studio/colab/shotcheck_all.py), [`shot_tuner.py`](../studio/colab/shot_tuner.py), [`picture_check.py`](../studio/engine_overlay/town-story-engine/bounce/tools/picture_check.py).

---

## 1. Why Every Segment Passes Through `shot_check.py` First

A 64-beat anime episode with `16` cast members and `3` complex architectural sets creates thousands of camera/character frustum pairs. Trying to eyeball every sub-second cut fails silently: an orbital `bullet_cam` swings cleanly through a sanctum column on beat 49 (`INSIDE`), a citadel pillar stands straight along the hero-to-camera ray (`SETBLOCK`), or an ally's cape covers `45%` of the speaker during an OTS cut (`CLUTTER`).

[`shotcheck_all.py`](../studio/colab/shotcheck_all.py) evaluates **every frame's posed AABBs and `<set>.collide.json` world boxes on CPU in under `20` seconds**.

---

## 2. Diagnostic Categories & Exact Penalty Scoring (`shot_tuner.py`)

`shot_check.py` returns timestamped warnings formatted `shot <t0>-<t1>s <KIND>: <message>`, scored automatically by [`shot_tuner.py`](../studio/colab/shot_tuner.py):

| Diagnostic Tag | Geometric Condition Triggered | Penalty Weight (Main Cast / `EXTRAS`) | How `shot_tuner.py` Fixes It |
|---|---|---:|---|
| **`INSIDE`** | Camera world `(x, y, z)` intersects solid geometry in `<set>.collide.json` | **`+5.0`** | Reverses or halves `bullet_time` orbit (`-orbit`, `*0.5`), raises `height="high"`, shifts `az` |
| **`SETBLOCK`** | Solid set architecture sits directly on line segment `cam_pos -> subject_head` | **`+3.0` / `+0.5`** | Sweeps `az` (`±20°..180°`) or raises `height="high"` (`30°` downward clearance) |
| **`BLOCK`** | Another character or opaque prop occludes primary focus actor | **`+2.0` / `+0.3`** | Nudges camera azimuth slightly sideways (`±20°..±40°`) around occluder |
| **`BACK`** | Speaker or primary actor faces away from camera (`>= 108°` or `>= 135°`) | **`+3.0`** (`>=135°`), **`+2.0`** (`>=108°`), `+0.35`/`+0.05` | Swings camera onto front `3/4` hemisphere |
| **`CLUTTER`** | Unfocused foreground body covers `pct%` of speaker screen bounding box | **`1.0 + 3 * pct/100`** / `+0.3` | Steps `wide -> medium -> close` or sweeps `az ±30°` cleanly past foreground |

*(Background actors `EXTRAS = {"van_a", "van_b", "hunt_a", "hunt_b", "hunt_c", "cadet_a", "cadet_b"}` incur minimal penalty so hero & boss framing always win.)*

---

## 3. Running `shotcheck_all.py` + `shot_tuner.py` End-to-End

### Step 3.1 — Scan All 64 Segments (`shotcheck_all.py`)

```bash
TSE_ASPECT=16:9 BOUNCE_FPS=24 \
  "$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/shotcheck_all.py"
```

Sample output (`shotcheck.json` written automatically):
```text
B00 0
...
B14 2 shot 0.40-2.10s SETBLOCK: pillar blocks seo_jin | shot 1.20-2.10s BACK: tae_min faces 142
...
TALLY {'SETBLOCK': 1, 'BACK': 1}
```

### Step 3.2 — Auto-Tune Only Flagged Beats (`shot_tuner.py`)

Pass flagged beat indices to [`shot_tuner.py`](../studio/colab/shot_tuner.py):

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/shot_tuner.py" 14 28 49
```

Inside `shot_tuner.py`, each flagged shot window `(t0, t1)` with `score >= 1.0` searches candidate variants in order of **lowest artistic distortion penalty (`pen`)**:
1. **Azimuth + Elevation Grid (`variants`):** Tests `d in (0, 20, -20, 40, -40, 65, -65, 95, -95, 130, -130, 180)` wrapped to `[-180°, +180°]` paired with original `height` and `"high"`, penalized lightly by `|d|/180 * 0.6 + (0.15 if height flipped)`.
2. **`bullet_time` Safe Variants:** Tries negating orbit (`-angle`, `+0.05`), halving sweep (`*0.5`, `+0.1`), or locking orbit (`0.0`, `+0.5`).
3. **Framing Tightening:** Steps `wide -> medium -> close` across `±30°` (`+0.25`).
4. **Last-Resort Dynamic Drop:** Strips `"whip"` or `"fly_from"` only if camera swoops violently through geometry (`+0.8`).
5. **Commit Threshold (`best[0] < sk - 0.3`):** Saves winning patch keys (`az`, `height`, `bullet_time`, `size`, `drop`) to `shot_fix.json` / `shot_fix_v5.json`.

### Step 3.3 — Merge & Confirm Clean Pass

```bash
# Re-run builder (_apply_shot_fix merges shot_fix_v5.json) + re-check:
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/episodes/026/build_ep26.py"
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/shotcheck_all.py"
# Target: BLOCK 0, SETBLOCK 0, CLUTTER 0, CHECKFAIL 0!
```

Also ensure `reorient_combatants_after_declip()` (`r6_alive.py` line 701) executes inside segment baking so any actor de-clip shift keeps fighters locked eye-to-eye (`dot >= 0.86`).

---

## 4. `picture_check.py` & Pre-GPU Smoke Strip Verification

Before launching full GPU rendering:

### 4.1 Subtitle / HUD Safe Zone Audit (`picture_check.py`)
Validates `picture_words.json` overlay placements so lower-third `Montserrat ExtraBold` pop-ins (`MarginV=370` / safe `16:9` bottom) and top-safe `HUD_COUNTERS` never slice across character eyes or hero weapons.

### 4.2 Visual CPU Smoke Strip (`cpu_render.py --smoke`)
Render 6 key frames (`Hook`, `Setup`, `Betrayal`, `Awakening`, `Climax`, `Ending`) on local CPU in `~60 s` and **visually inspect the tiled strip**:

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/cpu_render.py" \
  --ep 026 --smoke 0,9,23,38,47,56
```

Open `$ITW_OUT_DIR/ep26_smoke_strip.jpg` and check:
- Zero torso clipping or floating weapons
- Clear separation between hero/villain silhouettes and background stone
- Translucent `bvfx_*` glow cores never washing out expressions

---

## 5. Exact Geometric Check Math Inside `shot_check.py`

Understanding the math inside [`shot_check.py`](../studio/engine_overlay/town-story-engine/bounce/tools/shot_check.py) (`lines 84–188`) explains *why* shots fail and how to position props cleanly:

### 5.1 Screen Framing, Edge & Back-Face Thresholds

Given camera pose `(pos, tgt, fov)` and `subj.bounds(t)`:
- **Normalized Head Screen Coords `(xv, yv)` (`-0.5..+0.5`):**
  - `abs(yv) > 0.47` or `abs(xv) > 0.47` → `"EDGE: head is out of frame"`
  - `abs(xv) > 0.36` → `"EDGE: head is at the frame edge"`
- **Screen Height Fraction (`frac`):** `span / (depth * 2 * tan(fov/2))`. Triggers `"TINY"` whenever `frac < 0.12` (unless actor `lying=True` with height `< 3.0`).
- **Back-of-Head Check (`ang > 70°`):** Dot product between head facing `[-sin(yaw), cos(yaw)]` and vector toward camera (`pos - head`). Exceeding `70°` hides R6 face decals cleanly into `"BACK"`, with `shot_tuner.py` weighting extreme angles (`>= 108°` `+2.0`, `>= 135°` `+3.0`) heavily!

### 5.2 Prop & Creature Occlusion Filtering (`_prop_boxes` & `contacts`)

- **Auto-Ignored Wearables (`lines 88–96`):** Wearable gear (`fx_*`, `santa_hat`, `winter_scarf`, `reindeer_antlers`, `dragon_crown`, `hunter_cloak`) and flat floor objects (`sz < 0.3`) never trigger false `BLOCK` errors.
- **Physical Contact Exemptions (`lines 166–177`):** OTS foreground shoulder actor (`info["fg"]` when `kind == "ots"`) and active `S.contacts` physical pairs (e.g., `tend_hands`, carries) are skipped cleanly so deliberate over-the-shoulder bokeh frames pass `BLOCK 0`.
- **Wall/Box Raycast (`_seg_box`):** Any solid set AABB (`<set>.collide.json`) or character bounding box (`hair=0.0`, shrunk `0.15` inner margin) intersected between `u in (0.02 .. 0.90)` triggers `BLOCK` or `SETBLOCK`.

---

## 6. `picture_check.py` Story-to-Stage Audit (`picture_words.json`)

Every word in a beat's spoken narration (`b["text"]`) that names a concrete visual noun/verb inside `bounce/core/picture_words.json` (`check_beat`) must be backed by matching stage evidence (`_evidence(b)` in [`picture_check.py`](../studio/engine_overlay/town-story-engine/bounce/tools/picture_check.py) `lines 21–90`):

| Narration Cue Example | Required Evidence Produced in `_evidence(b)` | Special Mapping Rules |
|---|---|---|
| Named location / set | `set:<set_name>` | Automatically satisfied by `b["set"]` |
| Prop / summon / weapon | `prop:<name>`, `model:<name>`, `held:<item>` | `do="hold"/"give"` adds `held:*`; `guard` satisfies `verb:slide` |
| Motion verbs | `verb:<name>` (`dash -> run/walk`, `kneel -> fall/sink/sit`) | Walking creatures (`astral_wisp`, `iron_drake`) satisfy `verb:walk`/`fly` |
| Facial states | `face:<emo>` (`sleep` implies `verb:lie` + `face:sleep`) | Explicit `not_shown: {"word": "why"}` prints auditable waivers |

---

## 7. Worked `shot_fix_v5.json` Patch & Smoke Strip Rubric

### 7.1 Format Generated by `shot_tuner.py`

```json
{
  "14": {
    "1.20": {
      "az": 152.0,
      "height": "high",
      "size": "medium"
    }
  },
  "49": {
    "0.80": {
      "bullet_time": -18.0
    }
  }
}
```

Keys map **`"<beat_idx>"` → `"<shot_start_sec:.2f>"`** with delta patches merged cleanly during `_apply_shot_fix()` inside `build_ep26.py`. Deleting `shot_fix_v5.json` or re-running `shot_tuner.py <idx>` lets you iterate single shots non-destructively.

### 7.2 6-Frame `--smoke` Strip Inspection Checklist (`cpu_render.py --smoke 0,9,23,38,47,56`)

| Beat Role | What Your Eyes Must Verify Before Launching Colab/RunPod |
|---|---|
| **`0` (Cold Open Kata)** | Greatsword in right hand (no chest clip), dynamic `huss_kata` trail visible, bright face |
| **`9` (First Rival Clash)** | Both fighters facing eye-to-eye, standoff gap visible between torsos |
| **`23` (Gate Betrayal)** | Basalt bridge silhouettes separated clearly from crimson arch (`luma >= 40`) |
| **`38` (Millionth Awaken)** | Thin `bvfx_aura_pillar` (`radius=0.88`) framing luminous face cleanly (`Rule #6`) |
| **`47` (Sanctum Clash)** | Obsidian stone columns pushed behind camera (`INSIDE 0`), 16 swords halo unclipped |
| **`56` (Golden Dawn Finale)** | Warm morning exposure lifted cleanly, survivors happy & unoccluded |

---

## 8. Creature Bounds Checking & Fast Proof Workflows (`shot_check.py` + `cpu_render.py`)

### 8.1 Moving Creature & Path-Animated Prop Colliders (`shot_check.py` Lines 59–128)

Props and flying creatures (`astral_wisp`, `iron_drake`, `turkey`) frequently follow piecewise-linear `path` keys rather than static coordinates:
- `_prop_at(p, t)` interpolates `[t, x, y, yaw(, z)]` along `path` linearly, automatically swapping `(sx, sy)` bounding footprints whenever yaw shifts ~`90°`.
- `_creatures(S, t)` respects time-gated `vis` toggles (`[[t_on, True], ...]`) and computes `±1.1 * sc` by `3.2 * sc` height boxes so flying companions never block speaker faces mid-flight!

### 8.2 How `--smoke` & `smoke_ep26_v2.py` Keep Pre-GPU Iteration Under `60 s`

1. **`cpu_render.py --smoke 0,9,23,38,47,56` (`lines 76–112`):** Sets `CPU_FAST=1` (unless `CINEMA_HQ=1`), renders strictly the middle frame (`mid = len(frames)//2`) at `SAMPLES=2`, and concatenates all panels horizontally into `$ITW_OUT_DIR/epNN_smoke_strip.jpg`.
2. **`smoke_ep26_v2.py` (`lines 102–200`):** Groups consecutive frame indices into contiguous Blender `--frames r0-r1` calls (avoiding scene reload overhead per frame), runs `2` parallel CPU threads at `960×540 --samples 2 --dof 0`, and stitches both **`2×5` VFX Lookdev Grids** and **`24 fps` consecutive motion proof strips** (`--only 14,33` regenerates single segments in `< 20 s`)!

### 8.3 Common Pre-Render Warning Fixes

- **`EDGE: head is at the frame edge`:** Reduce `zoom` punch slightly or switch `size="close"` → `size="medium"` in `planlib`.
- **`TINY: actor fills 8%`:** Use `snap_close()` or switch establishing `crane_wide` to `two(..., size="medium")` during spoken dialogue.
- **`CLIP: extras overlap cast`:** Keep `EXTRAS` spacing >= `1.6` studs from hero walkways inside `build_epNNN.py` placement coordinates.

### 8.4 Ep26 v5 De-Clip Tolerances & Finisher Restaging Case Study (`FUTURE_GUIDELINE_SPEC.md`)

In Episode 26 v5 (`all_gates_passed: true`), `plan_story.py`, `shot_tuner.py`, and `build_ep26.py` locked three structural rules that eliminated false-positive warnings while keeping action readable:
1. **Combatant-Anchored Declipping Distances:** `plan_story.py` anchors `combat_actors` against spectators during AABB depenetration, using explicit root spacing floors **`d_root >= 1.38`** studs for active `combat_pairs` (allowing tight crossed blades without chest overlap) and **`d_root >= 1.72`** studs for non-combat cast pairs—followed automatically by `r6_alive.reorient_combatants_after_declip()`.
2. **Permitted Mild Profile Angles (`< 108°`):** Inside `shotcheck_all.py`, dramatic three-quarter swordsmen poses routinely turn `75–100°` across slashes. Treat **`BLOCK=0, SETBLOCK=0, CLUTTER=0, CHECKFAIL=0`** as mandatory hard zero-tolerance gates while ensuring any residual mild `BACK` angles remain strictly **`< 108°`** (never true back-of-head `>= 135°`).
3. **Beat 56 Two-Single Restaging Rule:** When an awkward wide two-shot fails repeatedly in `shot_tuner.py` because characters stand far apart across a ruined sanctum, split the single crowded beat into **two crisp single shots** (`B56` dawn aftermath lesson in `FUTURE_GUIDELINE_SPEC.md`), dropping clutter permanently to `0`!

---

## 9. Worked Shot-Tuning Walkthrough (`INSIDE` / `SETBLOCK` / `BACK`)

Suppose `shotcheck_all.py` catches architectural clipping during an orbital Sanctum finisher (`Seg 49`) and an occluded bridge speaker (`Seg 24`). Follow this exact `4`-step resolution cycle:

```bash
# 1. Identify failing segment indices cleanly:
TSE_ASPECT=16:9 BOUNCE_FPS=24 \
  "$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/shotcheck_all.py"
# Sample failure output:
#   B24 1 shot 0.00-2.40s SETBLOCK: pillar blocks seo_yeon
#   B49 1 shot 0.80-3.10s INSIDE: camera inside sanctum column during orbit
#   TALLY {'SETBLOCK': 1, 'INSIDE': 1}

# 2. Run greedy minimum-distortion search ONLY on beats 24 and 49:
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/shot_tuner.py" 24 49
# Writes minimal angular/elevation/orbit overrides to shot_fix_v5.json!

# 3. Rebuild beat scripts (merging shot_fix_v5.json via _apply_shot_fix) and re-audit:
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/episodes/NNN/build_epNNN.py"
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/audit_ep26.py" --ep NNN --wipe-segs
TSE_ASPECT=16:9 BOUNCE_FPS=24 "$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/shotcheck_all.py"
```

Expected clean confirmation once `shot_fix_v5.json` resolves every geometry collision:
```text
TALLY {}
CHECK_ALL PASS: BLOCK=0 SETBLOCK=0 CLUTTER=0 CHECKFAIL=0
```

Only proceed to `cpu_render.py --smoke` and Colab `prebake.py` after both `audit_ep26.py` and `shotcheck_all.py` exit clean!

→ Next: read [`12_voice_narration.md`](./12_voice_narration.md) for the viral Chatterbox 500M / Kokoro-82M voice pipeline and Whisper + PocketSphinx forced word alignment.




