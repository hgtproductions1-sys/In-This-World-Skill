---
name: in-this-world-video
description: >-
  Standard operating procedure for producing long-form, 16:9, Roblox-style "In This World..." narrated 3D animated
  story videos (Korean light-novel / murim / hunter-system action-fantasy and similar genres) to the Episode 26
  "One Million Mortal Swings" benchmark: first-person viral narrator voice, word-locked R6 character acting and lip sync,
  readable face-to-face fight choreography, skill-scaled native Blender VFX, cinematic camera (zoom pulses, bullet-time
  slow motion, whip pans, crash zooms, transitions), CC0/CC BY music and SFX (including the "huss huss huss" cold
  open), GPU rendering (Colab T4, local GPU, RunPod or CPU), loudness mastering, automated QC gates and Drive delivery.
  Use this skill whenever the user wants to make, plan, script, stage, voice, render, polish, fix, QC or deliver an
  "In This World" / "In this town" style video, a Roblox story video, a narrated 3D anime-style fight video, or asks
  to "make the next episode", "use our standard", or recreate Ep26 quality - even if they do not name the skill.
---

# In This World — Episode Production Standard (v5)

This skill is the **locked production standard** for every future episode. It was reverse-engineered from the
final, approved Episode 26 (*One Million Mortal Swings*): `1920x1080`, `24 fps`, `64 beats`, `467.25 s`,
`11,214` frames, `-14.0 LUFS`, `0` black frames, all QC gates passed.

Read this file top to bottom once. Then open the `references/` file for the stage you are working on — each one is
the detailed, code-level manual for that stage. **Do not skip a gate.** Every gate below exists because skipping it
produced a visible defect in an earlier version (see `references/16_lessons_learned.md`).

---

## 0. What "done" looks like (the benchmark)

| Area | Standard (must meet) | Ep26 measured |
|---|---|---|
| Format | 16:9, 1920x1080, 24 fps, H.264 yuv420p + AAC 320k | ✅ |
| Length | 5.5–9 min (`MIN_DURATION = 330 s`), ~64 beats, ~1,350 words | 467.25 s, 64 beats, 1,356 words |
| Hook | "Huss! Huss! Huss!" (licensed SFX, not TTS) lands **before** "In this world…" (< 1 s) | hits 0.07 / 0.30 / 0.53 s, "In" at 0.885 s |
| Voice | Natural first-person narrator, every take ASR-verified | Chatterbox, ASR mean 0.972 |
| Motion | No character stands still while the narration is about them | motion windows 747 / 747 |
| Fights | Fighters always face each other, never overlap, spectators watch the duel | facing / standoff / spectator errors 0 |
| Lip sync | Every dialogue line drives mouth + face | 29 beats, 0 errors |
| VFX | Size proportional to skill rank; faces and blades stay readable | 156 native Blender VFX, 0 errors |
| Camera | Zoom in/out pulse on impacts, bullet-time slow-mo on key moments, transitions | 16 slow-mo beats, drift 0; 32 transitions |
| Framing | No blocked / set-blocked / cluttered shots | BLOCK 0, SETBLOCK 0, CLUTTER 0, CHECKFAIL 0 |
| Readability | Graded mean luma of every hero beat ≥ ~40 / 255 | crisis beats lifted from ~20–35 to ~45–100 |
| Audio | -14 LUFS integrated, ≤ -1.0 dBFS true peak, phrase-anchored music phases | -14.0 LUFS, -1.8 dBFS, 9 phases, 324 SFX |
| Licensing | Only CC0 / CC BY / MIT / Apache assets, all credited | ✅ `music_credits.md` |

---

## 1. Pipeline at a glance

```
IDEA ─► 1 SCRIPT (64 beats, script.txt)          references/03_story_and_script.md
     ─► 2 CAST / SETS / PROPS / FACES            references/04_characters_sets_assets.md, 10_sets_lighting_looks.md
     ─► 3 BEAT AUTHORING  build_epNNN.py         references/05_beat_dsl_and_staging.md
            place · do (acting) · vfx · shots · slowmo · emotions
     ─► 4 VOICE  (GPU TTS + ASR loop) ─► timings.json      references/12_voice_narration.md
     ─► 5 PLAN  plan.json (word anchors → frames)          references/05, 06, 07
     ─► 6 GATES  audit · shot_check · shot_tuner · smoke   references/07, 11
     ─► 7 PRE-BAKE ─► GPU RENDER (Blender EEVEE)           references/14_render_pipeline_gpu.md
     ─► 8 LUMA CHECK ─► targeted re-render if dark         references/10
     ─► 9 PULL · PRE-GRADE · JOIN · TRANSITIONS            references/08, 14
     ─► 10 MASTER  subs · HUD · SFX · music · -14 LUFS · QC gates   references/13, 15
     ─► 11 REVIEW (contact sheet, QA stills, watch) ─► DELIVER (Drive) ─► update guideline
```

Why voice comes before planning: the narration's real word timings decide every frame count. Actions, VFX and
camera moves are authored against **word anchors** (`"w0"`, `"w7"` = the 1st / 8th word of the beat's line), so
they stay locked to the spoken words even if the voice is regenerated.

---

## 2. Tool choices (pick one per row — local/free or paid)

Full matrix with install commands and trade-offs: `references/02_tool_choices.md`.

| Job | Default (what Ep26 used) | Local / free alternatives | Paid alternatives |
|---|---|---|---|
| Agent / writer | Any capable coding LLM agent | Local LLM (Qwen, Llama) for drafts | Claude, Gemini, GPT |
| Narration TTS | **Chatterbox 500M** (MIT) on GPU, zero-shot clone from a reference prompt | Kokoro-82M, Piper, F5-TTS, XTTS-v2, Edge-TTS (free, online) | ElevenLabs, Azure Neural, OpenAI TTS |
| ASR verify / timings | **faster-whisper** + pocketsphinx aligner | WhisperX | Deepgram, AssemblyAI |
| 3D / render | **Blender 4.0.2** EEVEE, headless | Blender Cycles (slower, nicer) | — |
| GPU | **Google Colab T4** (free tier works; session kept warm) | Local NVIDIA GPU, Kaggle T4 | Colab Pro, RunPod, Vast.ai, Lambda |
| CPU fallback | `cpu_render.py` (slow; fine for smoke tests) | — | — |
| Music | **CC0 OpenGameArt** tracks (`music_lib.py`) | Pixabay Music, Incompetech (CC BY) | Epidemic Sound, Artlist |
| SFX | Procedural `build_kr_sfx.py` + CC0 packs + **CC BY Free Sounds Library huss** | Freesound (CC0/CC BY), Kenney audio | Epidemic, Soundly |
| Reference images | Gemini / any image model for visual guideline boards | Stable Diffusion / Flux locally | Midjourney |
| Post / master | Python + OpenCV + ffmpeg (`transitions.py`, `master.py`) | — | DaVinci Resolve / Premiere for manual touch-ups |
| Delivery | Google Drive (`gdrive` CLI, `upload_folder_episode.py`) | Local disk / any S3 | YouTube Studio upload |

Rule: **the pipeline contract is files, not vendors.** Any TTS that produces per-line WAVs + a word-level
`timings.json` that matches `script.txt` word-for-word plugs in. Any machine that runs Blender 4.0.x with a GPU
renders the same frames.

---

## 3. Step-by-step standard operating procedure

### Step 0 — Environment (once)
1. Run `bash scripts/setup_studio.sh --local-gpu --bootstrap-assets` (clones the MIT upstream engine, applies `studio/engine_overlay`, syncs the `forma/*.glb` + `cc0_jjk/` vault, installs Python deps, downloads Blender 4.0.2, and prints local CUDA/TTS setup guidance). Then `python scripts/check_env.py`.
2. Export `ITW_STUDIO` (studio root), `ITW_OUT_DIR` (deliverables), `BLENDER_BIN`.
3. Choose your GPU path (`references/14_render_pipeline_gpu.md`, [`references/26_kaggle_free_gpu_rendering.md`](references/26_kaggle_free_gpu_rendering.md) for free **Kaggle GPU T4 ×2** via `kaggle_gpu_render.py`, or **[`LOCAL_GPU_HANDOFF.md`](LOCAL_GPU_HANDOFF.md)** for full local NVIDIA GPU workstation production with `local_gpu_voice.py` & `local_gpu_render.py`). For Colab: create **one** warm session named `blender` and never stop it while a job is running.

### Step 1 — Story & script → `references/03_story_and_script.md`
- Formula: **cold-open huss kata → "In this world, <rule>" → underdog with 0 of the thing the world values → public
  humiliation → catastrophe that removes everyone's borrowed power → the underdog's earned power is immune →
  awakening at a round-number milestone → two-phase boss fight → finisher → dawn resolution → loop line with huss.**
- 64 numbered beats, one sentence each (15–33 words, mean ≈ 21). Each beat names its set in `[brackets]`.
- Acts (`VOICE_ACTS`): hook 0–3 · world 4–16 · crisis 17–30 · low 31–37 · climax 38–56 · ending 57–63.
- **Every sentence must describe a visible action** (a verb someone can perform). If a line is pure exposition,
  rewrite it so a character does something while it is said.
- Freeze the text before voicing. Never change beat text after VO without re-voicing.

### Step 2 — Cast, sets, props, faces → `references/04_characters_sets_assets.md`
- One protagonist + rival + ally + mentor + boss + lieutenant + 6–12 extras (vanguards, hunters, cadets).
- Avatars are blocky R6 rigs built by `build_kr_avatars.py`; weapons/props in `proplib.py`.
- 2–3 sets per episode (e.g. `kr_hunter_citadel`, `kr_crimson_gate_bridge`, `kr_monarch_sanctum`), each with a
  collision JSON (`export_collide.py`, one set per process).
- Expressive faces: `build_expressive_faces.py` (angry, furious, determined, grin, smug, shock, pain, sad, joy…).

### Step 3 — Beat authoring → `references/05_beat_dsl_and_staging.md`, `06`, `07`, `08`, `09`
Copy `templates/build_epNNN.py`. For **each** beat write: `place` (x, y, yaw — use `_face()` so everyone faces the
focus), `focus`, `look`, `weather`, `emotions` (timed with word anchors), `do` (actions), `vfx`, `shots`, optional
`slowmo`, `speaker`/`dialogue_actor` for quoted lines.
Hard rules:
1. **Narration-accurate action.** The verb in the sentence happens on screen, on the word that says it.
2. **Nobody idles.** Every on-screen character has an action or acting layer in every beat (`r6_alive` fills gaps).
3. **Fights face-to-face.** Combatants face each other (dot ≥ 0.78), standoff ≥ 1.25 studs (engine min 1.56),
   spectators turn toward the duel midpoint.
4. **Two shots per beat minimum** (an establishing/move shot + a punch-in at the key word). Use `zoom_inout` on
   every impact, `bullet_cam` + `slowmo` (0.14–0.18×) only on the 12–16 most important moments.
5. **VFX scale with rank** (mortal 3.8–6.5 m → SSS 14–18 m → Myth 24–28 m → finisher 35 m) and never cover faces.

### Step 4 — Voice → `references/12_voice_narration.md`
`python studio/townvid/shared/colab_viral_voice.py --ep NNN --session blender` → per-line takes, ASR-verified
(retry ≤ 4–6 seeds until similarity ≥ 0.90, System lines ≥ 0.96), viral lift 1.04–1.12×, huss tokens replaced by
the licensed WAVs, `timings.json` aligned to `script.txt`. Gate: ASR mean ≥ 0.95, no word-list mismatch.

### Step 5 — Build plan & run gates → `references/07`, `11`
1. `python studio/townvid/episodes/NNN/build_epNNN.py` → `plan.json`, `script.txt`, `story.py`.
2. `python studio/townvid/shared/audit_ep26.py --ep NNN` → must exit 0 (motion 100 %, facing/standoff/spectator 0,
   lip errors 0, VFX errors 0, slow-mo drift empty).
3. `python studio/colab/shotcheck_all.py` → BLOCK / SETBLOCK / CLUTTER / CHECKFAIL must all be 0.
   If not: `python studio/colab/shot_tuner.py` → writes `shot_fix_vN.json`, re-run build (it auto-applies), re-check.
4. Smoke strip: `python studio/townvid/shared/cpu_render.py --ep NNN --smoke 0,9,23,38,47,56` and **look at it**.

### Step 6 — Render → `references/14_render_pipeline_gpu.md`
Pre-bake locally (`prebake.py`), upload the light tarball, start the detached daemon (3 workers, 1280x720,
samples 4, DOF on), pull in ≤ 35 MB batches with the detached `loops.sh`, pre-grade as frames arrive.

### Step 7 — Readability check → `references/10_sets_lighting_looks.md`
Compute graded mean luma per beat. Any hero beat < ~40/255 → raise the set **lighting/look** (exposure, ambient,
sun) and re-render only those segments (`colab_pass2.py`). Grading cannot rescue true-black pixels.

### Step 8 — Join, transitions, master → `references/08`, `13`, `15`
`cpu_render.py --ep NNN --join-only` (grade + transitions + foley `sfx.json`/`amb.json`), then
`master.py --ep NNN` (subtitles, HUD counters, EXTRA_SFX, music phases, -14 LUFS mix, encode, QC report,
contact sheet, thumbnail, QA stills). Gate: `qc_report.json` → `all_gates_passed: true`.

### Step 9 — Review & deliver → `references/15_master_qc_delivery.md`, `17_episode_checklist.md`
Open the contact sheet, thumbnail and every QA still; scrub the fights and slow-mo beats. Then
`upload_folder_episode.py --ep NNN` (Drive), and append a version section to the episode's
`FUTURE_GUIDELINE_SPEC.md` (what changed, measured numbers, new lessons).

---

## 4. Non-negotiable rules (learned the hard way)

1. Narration drives everything: script → VO → timings → frames. Never retime video to fit audio.
2. Word anchors, not seconds, for every action / VFX / shot / emotion that is tied to a spoken word.
3. No standing still. No back-to-camera fighters. No pass-through. No overlapping characters.
4. One stable `root.yaw` source per window — conflicting keys cause stutter and sawtooth turns in slow-mo.
5. Hitstop 2 frames at 24 fps on impacts, then a damped spring recoil — never a dead freeze.
6. Effects sized to the skill's rank; aura pillars thin (×0.62 radius, ×0.8 height) so faces read.
7. Lighting first, grading second. Keep hero beats ≥ ~40/255 mean luma after grade.
8. Only licensed audio. Credit every CC BY asset. The viral TikTok "huss" original is **not** used — use the CC BY
   4.0 Free Sounds Library recording (https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/).
9. Long jobs run detached (`setsid nohup … & disown`); agent shells get killed after ~10–25 min.
10. Keep the beat text identical between `script.txt`, VO and `timings.json` — a single word diff breaks sync.

## 5. Reference map

| File | Read when |
|---|---|
| `references/00_quickstart.md` | First time; shortest path from clone to first render |
| `references/01_pipeline_overview.md` | Understanding the architecture, folders and data files |
| `references/02_tool_choices.md` | Choosing local vs paid tools (voice, GPU, music, LLM) |
| `references/03_story_and_script.md` | Writing the 64-beat script |
| `references/04_characters_sets_assets.md` | Building cast, props, faces, asset kits |
| `references/05_beat_dsl_and_staging.md` | Authoring beats (`beat()` keys, placement) |
| `references/06_motion_acting_lipsync.md` | Actions (`do` verbs), acting layers, faces, lip sync |
| `references/07_fight_choreography.md` | Fight beats, facing, standoff, hitstop, audit |
| `references/08_cinematography_camera.md` | Shots, zoom pulses, slow-mo, transitions |
| `references/09_vfx_scale_guide.md` | Native Blender VFX and skill-size scaling |
| `references/10_sets_lighting_looks.md` | Sets, looks, weather, readability lighting |
| `references/11_shot_check_and_tuner.md` | Fixing blocked/cluttered shots automatically |
| `references/12_voice_narration.md` | Voice generation and verification |
| `references/13_sfx_music_mix.md` | SFX, huss, music phases, mix |
| `references/14_render_pipeline_gpu.md` | Rendering on Colab / GPU / CPU |
| `references/15_master_qc_delivery.md` | Mastering, QC gates, delivery |
| `references/16_lessons_learned.md` | Every error we hit and its fix |
| `references/17_episode_checklist.md` | Printable per-episode checklist |
| `references/18_licensing.md` | Licenses and attribution |
| `references/19_r6_rig_and_bounce_physics_bible.md` | Complete R6 rig offsets, XZY Euler inverse kinematics & Bounce spring bible |
| `references/20_external_references_repos_and_assets.md` | Upstream repos, AI voice/ASR models, CC0 kits, OpenGameArt tracks & inventory |
| `references/21_visual_guidelines_atlas.md` | All 21 guideline boards, 7-archetype chart & Ep26 v5 QA proof renders side-by-side |
| `references/22_in_this_town_reference_corpus_study.md` | 23-video "In This Town" corpus study, 7 archetypes, looks, grades, captions & multi-voice cast |
| `references/23_autonomous_opus_grade_polishing_protocol.md` | Opus 5.5 Ep26 v1->v5 breakdown & 12-gate autonomous `polish_and_audit.py` loop |
| `references/24_rea_video_deep_forensics_23_refs.md` | Full `rea-video` forensics across all 23 refs (UVR, BandIt v2 SFX, SenseVoice wps, CAM++ speakers, OCR hex/MarginV, transitions) |
| `references/25_local_gpu_workstation_handoff.md` | Exhaustive local NVIDIA GPU workstation handoff (first-turn prompt, repo locator, OS setup, VRAM matrix, `local_gpu_*` runners, 25-entry troubleshooting bible, 3 playbooks) |
| `references/26_kaggle_free_gpu_rendering.md` | Free Kaggle GPU (`NvidiaTeslaT4`, T4 ×2, ~30 hrs/week) headless Blender 4.0.2 rendering via `kaggle_gpu_render.py` + 2-tier private datasets + Kaggle skills |

## 6. Archetype selection & autonomous Opus-grade polishing

Before writing or rendering any episode, pick one of the **7 production presets** in `studio/townvid/shared/town_archetypes.py` (`bright_blox_simulator`, `aura_academy_awakening`, `noir_buddy_mystery`, `urban_power_thriller`, `poetic_sunset_drama`, `isekai_litrpg_builder`, or `kr_longform_sakuga`), validate the script (`--validate`), synthesize clean single- or multi-character dialogue with `studio/townvid/shared/multi_voice.py` (never leaving ALL-CAPS spelling bugs or `[SYSTEM]` lip-flaps), and enforce all **12 quality gates** via `studio/townvid/shared/polish_and_audit.py` (`FAIL == 0` required both pre-render and post-master).

- **New 3D Looks (`sets.py`)**: `bright_blox_goopie`, `aura_monochrome_blackout`, `kiko_noir_lantern`, `sunset_poetic_lake`, `urban_spark_night`.
- **New Color Grades (`grade.py`)**: `bright_blox`, `noir_cinema`, `poetic_sunset` (`vivid` preserved).
- **New Transitions (`transitions.py`)**: `apply_awakening_color_drain()`, `apply_cinema_letterbox(box_aspect=1.0)`, `apply_archetype_transitions()` (`flash`, `blur`, `whip`, `zoom`, `dissolve`, `red_peril`).
- **New Caption Styles (`master.py`)**: `goopie_pop` (`#e0f72a`, 122px, MV=572), `aura_white_pop` (`#fafbfc`, 98px, MV=593), `kiko_cinema` (`#f5d44a`, thick stroke, MV=560), `poetic_glow` (`#2351bb` glow), plus optional `TIME_CARDS` (`DAY 1`, `1 HOUR`, title overlays) — `classic` default preserved.
- **`rea-video` Audio & Pacing Rules**: Never force beat-synced cuts (`0/23` refs cut on beats); target `3.1–3.8 wps` active speech, `2.4–5.5` isolated SFX/10s aligned to text/cut pops, `-11 to -13 dB` story BGM gap, and deliberate silence drops.

