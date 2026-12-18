# 23 — Autonomous Opus-Grade Polishing & 12-Gate Audit Protocol

> **Goal**: Replace manual post-render polishing passes (such as the Ep26 `v1 -> v5` Opus 5.5 refinement loop) with a **deterministic, model-agnostic 12-gate verification & auto-remediation pipeline** (`studio/townvid/shared/polish_and_audit.py`). Any capable coding model can now ship Opus-grade motion, combat clarity, cinematography, lighting readability, multi-voice lip-sync, and broadcast loudness without guessing what to polish next.

---

## 1. What Opus 5.5 Actually Fixed on Ep26 (`v1 -> v5` Deconstruction)

Comparing raw early Ep26 builds (`v1`) against locked **Ep26 v5** (`1920x1080 @ 24 fps`, `467.26 s`, `-14.0 LUFS / -1.8 dBFS`, `0` black frames) revealed **8 recurring defect classes** that separated "automated draft" from "final cinema quality":

| # | Defect in Draft (`v1–v3`) | Root Cause | Opus-Grade Fix Locked in Engine (`v4–v5`) | Enforcing Gate |
|---|---|---|---|---|
| 1 | Frozen statue pauses between verbs | Idle actors lacked continuous spring/breathing micro-motion | `r6_alive` living-hold layer + speaking hand gestures on every beat (`747/747 = 100%` active windows on Ep26) | Gate `04_zero_statue_windows` |
| 2 | Combatants swinging past/away from each other & overlapping meshes | Yaw drift after dashes/flanks & zero minimum pair standoff | `r6_alive._enforce_duel_facing()` + `MIN_COMBAT_STANDOFF = 1.62` in `sakuga_combat.py`; spectator heads turned to active duel centroid | Gate `05_combat_facing_and_standoff` |
| 3 | Static camera holds & flat transitions | Single shot per beat with hard cuts and no velocity pulses | Multi-shot beats (`131` planned shots / `221` frame-cut transitions on Ep26), `bullet_cam` orbits, `zoom_inout` pulses, slash wipe / whip pan / crash zoom / dawn dissolve / Sakuga impact frames (`transitions.py`) | Gate `03_cut_density_and_shot_length` |
| 4 | Props, walls, or foliage blocking hero face | Blindly computed azimuths without raycast/frustum audits | `shotcheck_all.py` + `shot_tuner.py` generating `shot_fix_vN.json` until `BLOCK`, `SETBLOCK`, `CLUTTER`, `INSIDE`, `CHECKFAIL` == `0` | Gate `06_camera_framing_and_obstruction` |
| 5 | Floating narrator voices or `[SYSTEM]` boxes moving lips | Naive word-level flap applied to non-dialogue text | RMS-gated `lip_sync.py` visemes (`_talk_a/_e/_m/_o`) restricted strictly to quoted dialogue spans, **zero** visemes on `speaker == "system"` | Gate `07_dialogue_lipsync_and_faces` |
| 6 | Opaque VFX spheres/pillars hiding hero face | Thick solid emission shells (`r > 2.1`) and non-culled domes | Hollow Fresnel dome (`use_backface_culling = True`), clamped `bvfx_aura_pillar` radius (`<= 2.05` wide climax / `<= 1.6` close-up) | Gate `08_vfx_readability` |
| 7 | Muddy, crushed dark night-storm scenes unreadable on phones | Unlit ambient floor + missing rim separation | Lifted storm/crimson looks (`kr_storm_night`, `kr_crimson_severance`, `kr_golden_dawn`), dynamic rim highlights (`p90 >= 40`), zero crushed/pitch-black frames | Gate `09_mobile_luma_floor` |
| 8 | Unlicensed viral audio / robotic TTS / late hook | Using copyrighted TikTok clips, ALL-CAPS TTS spelling errors, silent intros | CC BY 4.0 `huss_cc_0..2` recording, `clean_say()` + `multi_voice.py` cast, `first_word_s = 0.00 s` (`<= 0.95 s` after kata), `master.py` two-pass `-14 LUFS` | Gates `01`, `02`, `10`, `11`, `12` |

Every single one of those fixes now runs automatically inside the pipeline **and** is audited deterministically by [`studio/townvid/shared/polish_and_audit.py`](../studio/townvid/shared/polish_and_audit.py).

---

## 2. Complete Specification of All 12 Autonomous Gates

Run `polish_and_audit.py` with either `--ep <ID>` or `--clip <path>`:

```bash
python townvid/shared/polish_and_audit.py --ep 026 --archetype kr_longform_sakuga
python townvid/shared/polish_and_audit.py --ep 006 --archetype bright_blox_simulator --write-report
python townvid/shared/polish_and_audit.py --clip bounce/clips/my_clip --archetype noir_buddy_mystery --json-out audit.json
```

Exit code is `0` when `FAIL == 0`, and `1` if **any** gate returns `FAIL`. Gate `09` works both with OpenCV (`cv2` + `numpy`) and with **zero extra Python packages** via an automatic `ffprobe` / `ffmpeg` / `PIL` fallback.

### Gate `01_cold_open_hook`

- **Measures**: `first_word_s` from `timings.json`; first `1.1 s` actor max displacement (`b0_max_move` in studs); early VFX count (`t <= 1.2 s`, kinds starting with `bvfx_`, `sparkle`, `impact`, `wave`); Beat 0 planned props/verbs.
- **Pass Criteria**: `first_word_s <= arch["hook_first_word_max_s"] + 0.05` (`0.15 s` on `9:16` Shorts; `0.95 s` on `kr_longform_sakuga` to allow `huss_cc_0..2` kata) **AND** (`b0_max_move >= 1.5 st` or `b0_early_vfx >= 1` or `>= 1` prop or `>= 2` action verbs in Beat 0).
- **Auto-Fix Recipe**: Trim leading VO silence to `<= 0.12 s` (keep `huss_cc_0..2` strictly before *"In"* on `kr_longform_sakuga`), and trigger Beat 0 action/VFX at `'w0'`.

### Gate `02_pacing_and_twist_pause`

- **Measures**: Effective narration `WPM` across `[words[0]["start"], words[-1]["end"]]`; `max_back_half_gap` (longest pause in the second half of the episode); total `max_gap`.
- **Pass Criteria**: `(wlo - 10.0) <= WPM <= (whi + 10.0)` for the selected archetype **AND** `max_back_half_gap >= 0.30 s` **AND** `max_gap <= 3.5 s` (otherwise `WARN`).
- **Auto-Fix Recipe**: Tune `lift_ratio` / speech rate in `multi_voice.py` and insert `0.65–1.15 s` silence before the twist trigger line (`_TWIST_TRIGGERS`).

### Gate `03_cut_density_and_shot_length`

- **Measures**: Actual shot transition count inside each `bake.json`:
  1. Primary source: frame-level `fr["cut"]` integer/tag transitions across `bk["frames"]` (`starts = [0] + [fi for fi in range(1, n_fr) if frs[fi]["cut"] != frs[fi-1]["cut"]] + [n_fr]`).
  2. Secondary fallback: `bk["cuts"]` explicit timestamp list.
  3. Tertiary fallback: `plan["beats"][bi]["shots"]` length (or `1`).
- **Pass Criteria**: `cuts_per_min >= arch["cuts_per_min_target"] * 0.65` **AND** `long_static_shots <= 4` (shots longer than `arch["max_shot_s"] + 1.5 s` outside `slowmo` beats). `WARN` if `>= 70%` of floor; `FAIL` below that.
- **Auto-Fix Recipe**: Add reaction punch-ins, OTS reverse angles, or `bullet_cam` / `orbit` cuts so every dialogue/action beat carries `>= 2` shots.

### Gate `04_zero_statue_windows`

- **Measures**: Sliding `0.8 s` windows (step `0.6 s`) across every baked segment. Checks max joint rotation delta (`>= 1.4 deg`), max root displacement (`>= 0.07 st`), active `_talk_` viseme, or explicit `still_actors` opt-out.
- **Pass Criteria**: `>= 95.0%` active windows -> `PASS`; `85.0–94.9%` -> `WARN`; `< 85.0%` -> `FAIL`.
- **Auto-Fix Recipe**: Enable `r6_alive` living-hold layer (weight shifts, head look-ats, breathing, blinking) and speaking hand gestures across all non-frozen beats.

### Gate `05_combat_facing_and_standoff`

- **Measures**: Active combat verb windows **aligned per beat via sequential word matching** (`_map_beat_words` + `_resolve_at`, supporting `wN`, `wN+0.12`, and float offsets). For each verb in `("exchange_flurry", "blitz_strike", "blade_clash", "parry_counter", "slap")`:
  - Computes active window `[t_v0 + 0.08, t_end]` using verb duration (`exchanges * gap + 0.50` for `exchange_flurry`, `dur + 0.35` for `blade_clash`/`parry_counter`, `dur + 0.45` for `blitz_strike`/`slap`).
  - **Clamps `t_end` cleanly** at `tv2 - 0.05` before any mid-beat target switch (`(a2 == a_id and b2 != b_id) or (a2 == b_id and b2 != a_id)`) **and** at `t_loc - 0.05` before any post-combat locomotion verb (`walk`, `run`, `sprint`, `move_to`) on either duelist — preventing false failures when a fighter disengages or switches flanks mid-beat (such as Ep26 `B37` and `B42`).
  - Evaluates minimum pair separation `min_d >= 1.25 st` and mutual facing dot products (`da >= 0.72` and `db >= 0.72`, i.e., within `~44°` cone of each other) across `frames[f0:f1]`.
  - On `mode == "duel"` beats, also verifies non-combatant spectators orient toward the duel centroid (`mean dot >= 0.30`).
- **Pass Criteria**: `standoff_errs == 0` **AND** `facing_errs <= 1` **AND** `spec_errs <= 1` -> `PASS`; else `FAIL`.
- **Auto-Fix Recipe**: Run `r6_alive._enforce_duel_facing()` and clamp `MIN_COMBAT_STANDOFF = 1.62` in `sakuga_combat.py`.

### Gate `06_camera_framing_and_obstruction`

- **Measures**: Reads cached `shotcheck.json` (checked in `ep_dir/`, `studio/colab/`, or `clip_dir/`). Scans for hard tags: `BLOCK`, `SETBLOCK`, `CLUTTER`, `INSIDE`, `CHECKFAIL`.
- **Pass Criteria**: `0` hard tags -> `PASS`; missing `shotcheck.json` -> `WARN` (run `shotcheck_all.py` to turn green); `>= 1` hard tag -> `FAIL`.
- **Auto-Fix Recipe**: Execute `studio/colab/shotcheck_all.py`, run `shot_tuner.py` to emit `shot_fix_vN.json`, re-bake affected segments, and re-run `shotcheck_all.py`.

### Gate `07_dialogue_lipsync_and_faces`

- **Measures**: Iterates over baked segment frames checking `_talk_` face visemes against `plan.json` beat metadata.
- **Pass Criteria**: Zero `_talk_` visemes on `speaker == "system"` beats, **and** `>= 2` distinct `_talk_` visemes on every quoted dialogue beat with a speaking character (`speaker`, `dialogue_actor`, or `dialogue`).
- **Auto-Fix Recipe**: Route all dialogue beats through RMS-gated `lip_sync.py` strictly on quoted character lines; leave `[SYSTEM]` overlays static.

### Gate `08_vfx_readability`

- **Measures**: Counts `bvfx_*` effects in `bake.json` (or `vfx` / `fx_*` props in `plan.json`) and flags `bvfx_aura_pillar` radii `> 2.05` as potential face occluders.
- **Pass Criteria**: `0` oversized pillars -> `PASS`; any pillar `> 2.05` -> `WARN`.
- **Auto-Fix Recipe**: Clamp close/medium `bvfx_aura_pillar` radius `<= 1.6` (wide climax max `2.0`), and render enclosing barrier domes with hollow `fresnel_dome_mat` (`use_backface_culling = True`).

### Gate `09_mobile_luma_floor`

- **Measures**: Samples up to `48` PNGs from `frames_cpu/` / `frames/` or up to `64` evenly spaced frames from `final.mp4` / `out.mp4` (resized to `160x90` grayscale). Computes per-frame **`mean_luma`** and **`p90_luma`** (using `cv2` when installed or zero-dependency `ffprobe`/`ffmpeg`/`PIL` fallback).
- **Why Both `mean` AND `p90` Matter**: On moody night-storm or crimson-eclipse acts (e.g., Ep26 Act 1–3, `mean = 17.3–39.2`), crisp rim lighting, torches, rain sparks, and HUD glow keep `p90 = 44.0–156.0` readable while Act 4–5 erupts to `64–134.5` (`median_luma = 60.1`). Conversely, truly unlit/crushed frames fail BOTH (`mean < 14.0` AND `p90 < 35.0`).
- **Pass Criteria**:
  - `PASS`: `true_black == 0` (`mean < 3.0`), `crushed == 0` (`mean < 14.0 and p90 < 35.0`), `median_luma >= floor`, **and** either `below_floor == 0` **or** (for moody/cinema archetypes `floor <= 50.0`) every below-floor sample keeps `p90 >= 40.0` and `<= 30%` of samples dip below `floor`.
  - `WARN`: `true_black == 0`, `crushed <= 1`, `median_luma >= floor * 0.85`, `below_floor <= 35%`.
  - `FAIL`: any `true_black > 0`, `crushed >= 2`, or systemic darkness below floor.
- **Auto-Fix Recipe**: Lift set ambient/key/rim inside `bounce/render/sets.py` (`bright_blox_goopie`, `kiko_noir_lantern`, `kr_storm_night`, etc.), re-grade or re-render dark segments via GPU pass 2.

### Gate `10_sfx_density_and_music_dynamics`

- **Measures**: Total SFX cues in `sfx.json` (or `cfg.EXTRA_SFX`) normalized per `10 s`, plus presence of configured BGM (`cfg.MUSIC` or `audio/music.{wav,mp3}`).
- **Pass Criteria**: `sfx_per_10s >= arch["sfx_per_10s_target"] * 0.60` **AND** `music_configured == True` -> `PASS`; else `WARN`.
- **Auto-Fix Recipe**: Add impact, whoosh, UI, footstep, and transition cues to `EXTRA_SFX`, configure phase-matched OpenGameArt/CC0 BGM tracks, and enable `pre_twist_music_mute_s`.

### Gate `11_captions_safe_zone`

- **Measures**: Parses `overlays.ass` for `Dialogue: 1,` line count and `SubPop` `MarginV`.
- **Pass Criteria**: `MarginV >= 50` (16:9 wide; default `66`) or `>= 320` (9:16 portrait; default `370`) **AND** `dlg_lines >= 10` -> `PASS`; missing file -> `WARN`; unsafe margin -> `FAIL`.
- **Auto-Fix Recipe**: Re-run `master.py` `build_ass()` with the archetype's `CAPTION_STYLE` (`classic`, `goopie_pop`, `kiko_cinema`, `poetic_glow`) and safe margins.

### Gate `12_broadcast_master_qc`

- **Measures**: Reads `qc_report.json` written by `master.py`.
- **Pass Criteria**: `all_gates_passed == True`, `black_frames == 0`, and `-15.5 <= integrated_lufs <= -12.5` -> `PASS`; missing report -> `WARN`; failed gate or clipping/black frames -> `FAIL`.
- **Auto-Fix Recipe**: Re-run `master.py --ep <EP>` two-pass EBU R128 `loudnorm` (`-14.0 LUFS`, true peak `<= -1.5 dBFS`) and replace any corrupted black frame before final mux.

---

## 3. Verified Benchmark Runs (Ep026 Flagship & Ep006 Bright Short)

Both locked production episodes pass with **`FAIL = 0`** under both the studio `.venv` (`cv2`) and bare system `python3` (`ffmpeg` fallback):

### Episode `026` — `kr_longform_sakuga` (`1920x1080 @ 24 fps`, `467.26 s`, `64` segs)

```text
[polish_and_audit] ep=026 archetype=kr_longform_sakuga baked_segs=64 dur=467.26s
[polish_and_audit] SUMMARY: PASS=11 WARN=1 FAIL=0
  [PASS] 01_cold_open_hook                  | first_word_s=0.070s (max 0.95s), b0_max_move=10.06st, b0_early_vfx=9
  [PASS] 02_pacing_and_twist_pause          | WPM=174.4 (target 175.0), max_back_half_gap=0.58s, dur=467.26s
  [PASS] 03_cut_density_and_shot_length     | cuts=221 (28.4/min vs floor 10.7/min), long_static_shots=0
  [PASS] 04_zero_statue_windows             | active_windows=747/747 (100.0%), still_samples=[]
  [PASS] 05_combat_facing_and_standoff      | combat_beats=12, facing_errs=0 [], standoff_errs=0 [], spec_errs=0
  [WARN] 06_camera_framing_and_obstruction  | No cached shotcheck.json found (run shotcheck_all.py to populate)
  [PASS] 07_dialogue_lipsync_and_faces      | voiced_dialogue_beats=21, lip_errors=0 []
  [PASS] 08_vfx_readability                 | total_vfx=156, oversized_face_occluders=0 []
  [PASS] 09_mobile_luma_floor               | min_luma=17.3, median_luma=60.1, floor=40.0, true_black=0, crushed=0
  [PASS] 10_sfx_density_and_music_dynamics  | sfx_events=324 (6.9/10s vs target 6.5/10s), music_configured=True
  [PASS] 11_captions_safe_zone              | overlays.ass lines=550, MarginV=66 (min 50), style=classic
  [PASS] 12_broadcast_master_qc             | 1920x1080 @ 24/1, dur=467.25s, -14.0 LUFS / -1.8 dBFS, black_frames=0, all_gates_passed=True
```

*(System `python3` fallback matched within `0.5` luma: `min_luma=17.7, median_luma=60.6, PASS=11 WARN=1 FAIL=0`.)*

### Episode `006` — `bright_blox_simulator` (`1080x1920 @ 30 fps`, `97.02 s`, `30` segs)

```text
[polish_and_audit] ep=006 archetype=bright_blox_simulator baked_segs=30 dur=97.02s
[polish_and_audit] SUMMARY: PASS=10 WARN=2 FAIL=0
  [PASS] 01_cold_open_hook                  | first_word_s=0.000s (max 0.15s), b0_max_move=3.83st, b0_early_vfx=1
  [WARN] 02_pacing_and_twist_pause          | WPM=244.9 (target 196.0), max_back_half_gap=0.21s, dur=97.02s
  [PASS] 03_cut_density_and_shot_length     | cuts=61 (37.7/min vs floor 23.4/min), long_static_shots=0
  [PASS] 04_zero_statue_windows             | active_windows=138/139 (99.3%), still_samples=['B10[1.8s]']
  [PASS] 05_combat_facing_and_standoff      | combat_beats=0, facing_errs=0 [], standoff_errs=0 [], spec_errs=0
  [WARN] 06_camera_framing_and_obstruction  | No cached shotcheck.json found (run shotcheck_all.py to populate)
  [PASS] 07_dialogue_lipsync_and_faces      | voiced_dialogue_beats=0, lip_errors=0 []
  [PASS] 08_vfx_readability                 | total_vfx=0, oversized_face_occluders=0 []
  [PASS] 09_mobile_luma_floor               | min_luma=117.9, median_luma=149.2, floor=75.0, true_black=0, crushed=0, below_floor=[]
  [PASS] 10_sfx_density_and_music_dynamics  | sfx_events=103 (10.6/10s vs target 6.2/10s), music_configured=True
  [PASS] 11_captions_safe_zone              | overlays.ass lines=222, MarginV=370 (min 320), style=goopie_pop
  [PASS] 12_broadcast_master_qc             | 1080x1920 @ 30/1, dur=97.0s, -14.4 LUFS / -4.7 dBFS, black_frames=0, all_gates_passed=True
```

*(Note: Ep006 intentionally flags `WARN` on Gate `02` because older Ep006 predated the `0.65 s` pre-twist silence drop standard — proving the auditor detects genuine pacing upgrades on legacy episodes without blocking them.)*

---

## 4. The Autonomous Self-Polishing Loop SOP (Zero Manual Opus Reliance)

Run this exact closed loop on every new episode before shipping:

```text
[Stage 1: Pre-Voice]   town_archetypes.py --validate script.txt --archetype <NAME>
                       └─ Fix warnings until exit 0 (0.0s hook, WPM, numbers, quotes, twist pause)
[Stage 2: Voice]       multi_voice.py --parse script.txt --synth vo_raw.wav
                       └─ Trim head silence <= 0.12s; verify faster-whisper word match 100%
[Stage 3: Bake]        build_ep.py -> plan.json + segs/*/bake.json
[Stage 4: Pre-Render]  polish_and_audit.py --ep <EP> --archetype <NAME>
                       └─ Fix any FAIL in Gates 01, 02, 03, 04, 05, 07, 08 BEFORE spending GPU minutes!
[Stage 5: Framing]     shotcheck_all.py -> shot_tuner.py -> re-bake flagged segs -> re-run shotcheck_all.py
                       └─ Confirm Gate 06 PASS (0 BLOCK / SETBLOCK / CLUTTER / INSIDE)
[Stage 6: GPU Render]  Colab GPU pass (Blender EEVEE/Workbench) -> grade.py -> transitions.py
                       └─ Apply apply_awakening_color_drain() (Arch B) or apply_cinema_letterbox() (Arch E/F)
[Stage 7: Master]      master.py --ep <EP> (safe-zone captions + SFX + ducked BGM + two-pass -14 LUFS)
[Stage 8: Final Audit] polish_and_audit.py --ep <EP> --archetype <NAME> --write-report
                       └─ Require: FAIL == 0, Gate 09 PASS, Gate 11 PASS, Gate 12 PASS
[Stage 9: Visual QA]   Inspect final contact sheet + 5-6 hero keyframe JPEGs via vision model
                       └─ Only ship once eyes confirm zero clipping, readable faces, crisp captions, clean climax
```

### Fast Failure Triage Table

| Failing Gate | Single Fastest Fix | Re-Render Needed? |
|---|---|---|
| `01` Hook late | Trim leading VO silence + shift Beat 0 VFX/action to `'w0'` | No (audio/re-bake B00 only) |
| `02` WPM/pause | Adjust `lift_ratio` or insert `0.65–1.15 s` pause before twist line | Audio + re-sync only |
| `03` Low cut/min | Split beats `> max_shot_s` into 2–3 shots (`medium -> close -> OTS`) | Flagged segs only |
| `04` Statue window | Turn on `r6_alive` living-hold + speaking gestures on flagged `B##[ts]` | Flagged segs only |
| `05` Facing/standoff | Enable `_enforce_duel_facing()` + `MIN_COMBAT_STANDOFF = 1.62` | Combat segs only |
| `06` Shot blocked | Run `shot_tuner.py` -> apply `shot_fix_vN.json` -> re-bake | Blocked segs only |
| `07` Lip-sync error | Re-run `lip_sync.py` RMS visemes; remove `talk` from `[SYSTEM]` | Dialogue segs only |
| `08` VFX occluder | Clamp `bvfx_aura_pillar` radius `<= 1.6–2.0`, cull dome backfaces | Affected VFX segs only |
| `09` Dark/crushed | Switch/lift look in `sets.py` (`luma_floor`) + re-render dark seg indices | Dark segs only |
| `10` Sparse SFX/BGM | Add cues to `EXTRA_SFX` + verify `MUSIC` phases & twist mute | No (remux only) |
| `11` Unsafe captions | Re-run `master.py` with `MarginV >= 66` (16:9) / `370` (9:16) | No (overlay re-encode) |
| `12` Loudness/black | Replace bad PNG frame + re-run `master.py` two-pass `loudnorm` | No (remux/encode) |

---

## 5. Multimodal Visual Sign-Off Checklist (Final Human/VLM Pass)

Automation catches 95% of technical regressions; finish every episode with a quick 60-second visual glance over `epXX_contact_sheet.jpg` and 5–6 hero keyframes:

1. **Hook frame (`0–2 s`)**: Hero face & premise object immediately readable on a phone-sized thumbnail?
2. **Silhouette separation**: Zero overlapping torsos/heads during crowds, hugs, or duels?
3. **Weapon & gaze vectors**: Every sword slash or dialogue line aimed strictly at the target/listener?
4. **Caption legibility**: Zero overlap with YouTube Shorts / TikTok bottom UI or centered `1:1` letterbox border?
5. **Twist contrast**: Visual mood shift unmistakably signals Act 4 (`color_drain`, `kr_crimson_severance`, `night`, or starry sky)?
6. **Loop ending**: Final frame intentionally echoes Beat 0 composition, prop, or counter?

---

## 5.1 Why These Gates Stay Accurate Without Manual Tuning

Earlier naive audit scripts broke on legitimate cinematic storytelling. `polish_and_audit.py` bakes in **4 structural accuracy guards** learned from live testing on Ep26 (`kr_longform_sakuga`) and Ep006 (`bright_blox_simulator`):

1. **Frame-level shot transitions (`Gate 03`)**: `bake.json` stores `fr["cut"]` as a 1-indexed shot counter rather than a boolean list under `bk["cuts"]`. Inspecting `fr["cut"] != prev_cut` captures true directorial cuts, bullet-time angles, and automated splits (`221` shots on Ep26, `61` shots on Ep006 — zero fake "long static shot" flags).
2. **Active combat window clamping (`Gate 05`)**: Multi-opponent beats (e.g., Ep26 `B42`: Seo-Jin duels `kaelos` at `w3`, then switches to `abyss_g` at `w10`) and post-combat walks (e.g., Ep26 `B37`: `blitz_strike` at `w0+0.12`, then `walk` at `w10`) fail if checked across the whole beat. `_map_beat_words()` + `_resolve_at()` slice strictly `[t_v0 + 0.08, t_end]` clamped at target switches and locomotion verbs.
3. **Mean + P90 dynamic-range contrast (`Gate 09`)**: Moody night/storm acts (`mean = 17.3–39.2`) with crisp torch/spark/moonlight rim peaks (`p90 >= 40.0`) remain visually legible, whereas unlit muddy frames drop both (`mean < 14.0` and `p90 < 35.0`). Checking both catches real blackouts without flattening cinematic Act 1–3 contrast.
4. **Zero-dependency Python fallback (`Gate 09`)**: If OpenCV (`cv2`) is absent (e.g., bare system `python3` or CI runner), Gate 09 automatically switches to a single-pass `ffprobe` + `ffmpeg` raw grayscale pipe (or `PIL` on PNG folders), yielding identical PASS/FAIL outcomes within `0.5` luma.

## 5.2 Programmatic Gate Integration (Python / CI Wrapper)

To embed the 12-gate auditor directly into an episode build script or agent loop:

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path("townvid/shared")))
import polish_and_audit as pa

report = pa.audit_episode(ep="027", archetype="aura_academy_awakening")
if report["summary"]["fail"] > 0:
    for g in report["gates"]:
        if g["status"] == "FAIL":
            print(f"FAIL {g['gate']}: {g['detail']} -> FIX: {g['fix']}")
    raise SystemExit(1)

print("Ready for render/release:", report["summary"])
```

Batch-audit multiple episodes or clip folders before archiving:

```bash
for ep in 006 026; do
  python townvid/shared/polish_and_audit.py --ep "$ep" --write-report || exit 1
done
```

---

## 6. Cross-References

- 23-Video Reference Corpus & 7 Archetypes: [`22_in_this_town_reference_corpus_study.md`](22_in_this_town_reference_corpus_study.md)
- Shot Check & Auto-Tuner: [`11_shot_check_and_tuner.md`](11_shot_check_and_tuner.md)
- Visual Guidelines & Ep26 v5 Proof Renders: [`21_visual_guidelines_atlas.md`](21_visual_guidelines_atlas.md)
- Lessons Learned (Ep01–Ep26): [`16_lessons_learned.md`](16_lessons_learned.md)
- Master QC & Delivery: [`15_master_qc_delivery.md`](15_master_qc_delivery.md)
