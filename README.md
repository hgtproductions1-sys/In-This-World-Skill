# In This World Skill

**The complete AI Agent Skill (`SKILL.md` + 27 stage manuals + [`LOCAL_GPU_HANDOFF.md`](LOCAL_GPU_HANDOFF.md)) and Blender 4.0.2 / Roblox-style 3D studio overlay for producing all 6 viral `9:16` *"In This Town"* archetypes plus long-form `16:9` *"In This World..."* action-fantasy stories — verified autonomously by the 12-gate `polish_and_audit.py` auditor, with turnkey Local-GPU (`local_gpu_voice.py`, `local_gpu_render.py`) and free Kaggle GPU T4 ×2 (`kaggle_gpu_render.py`) runners.**

Locked from the approved **Episode 26 v5 (*One Million Mortal Swings*)**, **Episode 27 (*Sky Eagle Town*, 9:16 2-min Short)**, and **Episode 28 (*The Zero-Energy Vessel*, 16:9 6m48s JJK/Cinetic v3)** production benchmarks — engineered so any human creator or AI coding agent can reproduce the exact same result on a **local NVIDIA GPU workstation** or using cloud/paid APIs/GPUs.

[![Thumbnail Showcase](assets/guidelines/ep26_thumbnail.jpg)](examples/ep26_one_million_mortal_swings/README.md)

> **Running locally on your own GPU (no Colab)?** Start with **[`LOCAL_GPU_HANDOFF.md`](LOCAL_GPU_HANDOFF.md)** (copy-paste first-turn AI prompt, full repo locator, OS-by-OS setup, VRAM scaling matrix, `rea-video` 23-ref laws, 25-entry troubleshooting bible, and 3 end-to-end playbooks).

---

## Measured Ep26 v5 Benchmark

| Metric | Standard Gate | Ep26 v5 Measured |
|---|---|---|
| **Format** | `1920x1080` (16:9), `24 fps`, H.264 `yuv420p` + AAC `320k` | ✅ `758.34 MB` |
| **Runtime & Structure** | `>= 330 s`, `64` single-sentence visible-verb beats | `467.25 s` (`7m 47s`), `64` beats, `1,356` words |
| **Cold Open Hook** | Licensed `"Huss! Huss! Huss!"` bursts `< 1.0 s` before `"In this world…"` | `0.07 / 0.30 / 0.53 s` before `"In"` (`0.885 s`) |
| **Narration Voice & ASR** | Natural first-person narrator, ASR verified (`>= 0.95`) | Chatterbox 500M GPU + faster-whisper **mean `0.972`** |
| **R6 Continuous Acting** | Zero standing still (`r6_alive` Potemer holds + word-locked gestures) | **`747 / 747` (`100%`)** active motion windows |
| **Fight Choreography** | Face-to-face (`dot >= 0.78`), standoff `>= 1.25 m`, spectator focus | Facing / standoff / spectator errors = **`0`** |
| **Lip Sync & Faces** | RMS-gated 4-viseme decals (`18` emotions × `6` states) + blinks | `29` dialogue beats, **`0`** errors |
| **Native 3D VFX** | Skill-scaled (`3.8 m` mortal → `35 m` finisher), faces stay readable | `156` `bvfx_*` effects, **`0`** errors |
| **Camera & Slow-Mo** | `>= 2` cuts/beat, `zoom_inout` pulses, `bullet_cam`, transitions | `16` slow-mo beats (`drift=0`), `32` post transitions |
| **Framing & Lighting** | Zero occlusion, hero beat graded luma `>= ~40 / 255` | `BLOCK 0`, `SETBLOCK 0`, `CLUTTER 0`, luma `45–100` |
| **Audio Mastering** | `-14.0 ± 1.0 LUFS`, true peak `<= -1.0 dBFS`, licensed audio only | **`-14.0 LUFS`**, **`-1.8 dBFS`**, `9` CC0 music phases, `324` SFX |

---

## Visual Guidelines & Proof Boards

| Contact Sheet (All 4 Acts) | Fight Facing & Standoff | v5 Lighting Readability Lift |
|---|---|---|
| ![Ep26 Contact Sheet](assets/guidelines/ep26_contact_sheet.jpg) | ![Fight Facing Guideline](assets/guidelines/ep26_v4_fight_facing_guideline.jpg) | ![Readability Lift](assets/guidelines/ep26_v5_readability_lift.jpg) |
| **Cinematography & Slow-Mo** | **18×6 Expressive Faces & Lip Sync** | **Native Blender Skill VFX** |
| ![Cinematography Guideline](assets/guidelines/ep26_v4_cinematography_guideline.jpg) | ![Faces & Lip Sync Sheet](assets/guidelines/ep26_v3_faces_lipsync_sheet.jpg) | ![Blender VFX Guideline](assets/guidelines/ep26_vfx_blender_guideline.jpg) |
| **KR Novel 18-Cast Turnaround** | **Magic & Weapons Arsenal** | **Unified VFX Library** |
| ![KR Novel 18-Cast Sheet](assets/guidelines/forma_kr_novel_sheet.jpg) | ![Magic Arsenal Sheet](assets/guidelines/forma_magic_arsenal_sheet.jpg) | ![VFX Library Sheet](assets/guidelines/forma_vfx_library_sheet.jpg) |

![In This Town / In This World 7-Archetype Production Atlas](assets/guidelines/in_this_town_6_archetypes_chart.jpg)

![rea-video Deep Forensics — 23 Reference Videos](assets/guidelines/rea_video_23_refs_forensics_chart.jpg)

---

## Choose Your Tool Stack (`$0 Local/Free` or `Paid`)

The pipeline uses strict file contracts (`script.txt`, `vo.wav`, `timings.json`, `plan.json`, `bake.json`, PNG sequences, `qc_report.json`). Mix and match any backend per row (full matrix in [`references/02_tool_choices.md`](references/02_tool_choices.md)):

| Job | Ep26 Benchmark Default | Free / Local Alternatives | Paid Alternatives |
|---|---|---|---|
| **Agent / Script Writer** | Any coding LLM agent | Local LLM (`Qwen2.5-Coder` / `Llama`) | Claude, Gemini, GPT |
| **Narration TTS** | **Chatterbox 500M** (MIT) zero-shot clone on GPU + Edge-TTS prompts | **Kokoro-82M** (Apache-2.0, CPU), Edge-TTS, F5-TTS, Piper | ElevenLabs (`$ELEVENLABS_API_KEY`), OpenAI TTS, Azure Neural |
| **ASR Verification & Timings** | **faster-whisper** (in-memory numpy) + **pocketsphinx** | WhisperX | Deepgram, AssemblyAI |
| **3D Engine & Renderer** | **Blender 4.0.2** EEVEE headless (`--samples 4 --dof 1`) | Blender Cycles (stills/thumbs) | — |
| **GPU Compute** | **Google Colab T4** (free/Pro, warm `blender` session) | Local NVIDIA GPU (`>= 8 GB`), Kaggle T4 | Colab Pro, RunPod (`runpod_render.py`), Vast.ai, Lambda |
| **Music & SFX** | **CC0 OpenGameArt** + `build_kr_sfx.py` + **Free Sounds Library huss (CC BY 4.0)** | Freesound (CC0/CC BY), Kenney (CC0) | Epidemic Sound, Artlist, Soundly |
| **Visual Reference Boards** | Image-gen guideline sheets (`assets/guidelines/`) | Local Stable Diffusion / Flux | Midjourney |
| **Post / Delivery** | OpenCV + `ffmpeg` (`-14 LUFS`) + `gdrive` CLI | Local disk / `rclone` | DaVinci Resolve + YouTube API |

---

## Quickstart

### 1. Use as an AI Agent Skill
Install this skill into your coding agent so future episodes automatically follow the locked standard:
```bash
# Via skills CLI:
npx skills add hgtproductions1-sys/In-This-World-Skill

# Or clone and symlink into your agent's skills directory (e.g. ~/.agents/skills/ or ~/.claude/skills/):
git clone https://github.com/hgtproductions1-sys/In-This-World-Skill.git
ln -s "$PWD/In-This-World-Skill" ~/.claude/skills/in-this-world-video
```
Then read [`SKILL.md`](SKILL.md) top to bottom.

### 2. Set Up the 3D Studio Environment (`$ITW_STUDIO`)
```bash
cd In-This-World-Skill
bash scripts/setup_studio.sh --local-gpu --bootstrap-assets
```
This clones `CocajolaOffical/town-story-engine` at pinned commit `709befb`, overlays [`studio/engine_overlay/`](studio/engine_overlay/), syncs the `forma/*.glb` + `cc0_jjk/` 3D asset vault, installs `townvid/` + `tools/` + `colab/` side-by-side in `$ITW_STUDIO` (default `~/itw-studio`), creates `.venv`, downloads headless **Blender 4.0.2**, and checks your local NVIDIA GPU / prints CUDA TTS setup guidance. (Omit flags for minimal default setup.)

Export the workspace paths and run diagnostics:
```bash
export ITW_STUDIO="${ITW_STUDIO:-$HOME/itw-studio}"
export ITW_OUT_DIR="${ITW_OUT_DIR:-$HOME/itw_out}"
export BLENDER_BIN="${BLENDER_BIN:-$ITW_STUDIO/blender-4.0.2-linux-x64/blender}"

"$ITW_STUDIO/.venv/bin/python" scripts/check_env.py
```

### 3. Scaffold & Produce a New Episode (`ep027`)
Follow the 8-command workflow in [`references/00_quickstart.md`](references/00_quickstart.md):
1. Copy [`templates/ep_config.py`](templates/ep_config.py), [`templates/build_epNNN.py`](templates/build_epNNN.py), and [`templates/script_template.md`](templates/script_template.md) into `$ITW_STUDIO/townvid/episodes/027/`.
2. Generate per-episode GPU/Colab helpers with `python colab/make_episode_scripts.py --ep 027 --clip ep27_my_story --nseg 64`.
3. Synthesize + ASR-verify voice (`colab_viral_voice.py`), rebuild `plan.json` locked to real word timings, pass `audit_ep26.py` + `shotcheck_all.py` + smoke strip, render on GPU, pre-grade & join transitions (`cpu_render.py --join-only`), master (`master.py`), inspect QA stills, and deliver!

---

## Repository Map & Reference Manuals

| Path | Contents |
|---|---|
| [`SKILL.md`](SKILL.md) | Master skill entrypoint: benchmark, pipeline diagram, tool choices, Step 0–9 SOP, 10 rules |
| [`references/00_quickstart.md`](references/00_quickstart.md) | Shortest path from clone to finished episode |
| [`references/01_pipeline_overview.md`](references/01_pipeline_overview.md) | Architecture, `$ITW_STUDIO` layout, file contracts, env vars |
| [`references/02_tool_choices.md`](references/02_tool_choices.md) | Local/free vs paid options per pipeline stage |
| [`references/03_story_and_script.md`](references/03_story_and_script.md) | 64-beat story formula, `VOICE_ACTS`, visible-verb rule, `ep_config` anchors |
| [`references/04_characters_sets_assets.md`](references/04_characters_sets_assets.md) | 16-role cast, R6 avatars, `108` face decals, weapons (`Forma` vs Blender), CC0 kits |
| [`references/05_beat_dsl_and_staging.md`](references/05_beat_dsl_and_staging.md) | `planlib.beat()` keys, `_face()`, word anchors (`"wN"`), spatial staging |
| [`references/06_motion_acting_lipsync.md`](references/06_motion_acting_lipsync.md) | `r6_alive` Potemer holds, pelvis counter-twist, `do` verbs, RMS lip sync |
| [`references/07_fight_choreography.md`](references/07_fight_choreography.md) | `sakuga_combat.py` facing physics, standoff clamp, hitstop, `audit_ep26.py` |
| [`references/08_cinematography_camera.md`](references/08_cinematography_camera.md) | Camera helpers, `world_az`, `zoom_inout`, `bullet_cam` slow-mo, `transitions.py` |
| [`references/09_vfx_scale_guide.md`](references/09_vfx_scale_guide.md) | Native `blender_vfx.py` builders & rank-to-meter scaling + readability |
| [`references/10_sets_lighting_looks.md`](references/10_sets_lighting_looks.md) | Sets, `export_collide.py` rule, weather, **luma `>= 40` readability lift** |
| [`references/11_shot_check_and_tuner.md`](references/11_shot_check_and_tuner.md) | Automated framing checks (`shot_check.py`) & post-motion `shot_tuner.py` |
| [`references/12_voice_narration.md`](references/12_voice_narration.md) | Chatterbox + `faster-whisper` ASR retry loop, `_decap`, `"Huss!"` splicing |
| [`references/13_sfx_music_mix.md`](references/13_sfx_music_mix.md) | CC BY 4.0 huss slicing, procedural SFX, `EXTRA_SFX`, 9-phase CC0 score, `-14 LUFS` |
| [`references/14_render_pipeline_gpu.md`](references/14_render_pipeline_gpu.md) | Pre-bake, Colab T4 daemon, detached `loops.sh`, Local GPU, RunPod & CPU fallback |
| [`references/15_master_qc_delivery.md`](references/15_master_qc_delivery.md) | `--join-only`, `master.py` ASS/loudnorm/thumbs, `qc_report.json`, Drive upload |
| [`references/16_lessons_learned.md`](references/16_lessons_learned.md) | v1→v5 iteration history & 26 concrete bug-to-fix troubleshooting entries |
| [`references/17_episode_checklist.md`](references/17_episode_checklist.md) | Printable gate-by-gate checklist from setup to delivery |
| [`references/18_licensing.md`](references/18_licensing.md) | Software/media licenses & copy-paste YouTube attribution blocks |
| [`references/19_r6_rig_and_bounce_physics_bible.md`](references/19_r6_rig_and_bounce_physics_bible.md) | R6 hierarchy, joint math, squash-and-stretch, secondary spring & physics bible |
| [`references/20_external_references_repos_and_assets.md`](references/20_external_references_repos_and_assets.md) | Catalog of external GitHub repos, CC0 audio sources, fonts, and skills used |
| [`references/21_visual_guidelines_atlas.md`](references/21_visual_guidelines_atlas.md) | Annotated atlas of all 21 visual guideline, 7-archetype chart & lookdev sheets in `assets/guidelines/` |
| [`references/22_in_this_town_reference_corpus_study.md`](references/22_in_this_town_reference_corpus_study.md) | 23-video *"In This Town"* telemetry study, 7 archetypes, 5 looks, 3 grades, 4 caption styles & 10-role cast |
| [`references/23_autonomous_opus_grade_polishing_protocol.md`](references/23_autonomous_opus_grade_polishing_protocol.md) | Ep26 v1->v5 Opus 5.5 defect deconstruction & 12-gate autonomous `polish_and_audit.py` workflow |
| [`references/24_rea_video_deep_forensics_23_refs.md`](references/24_rea_video_deep_forensics_23_refs.md) | Full `rea-video` forensics (UVR, BandIt v2 SFX, SenseVoice, CAM++, RapidOCR pixels, transitions, visual review of all 11 creators) |
| [`references/25_local_gpu_workstation_handoff.md`](references/25_local_gpu_workstation_handoff.md) | Exhaustive local NVIDIA GPU workstation handoff (also at repo root [`LOCAL_GPU_HANDOFF.md`](LOCAL_GPU_HANDOFF.md)) |
| [`references/26_kaggle_free_gpu_rendering.md`](references/26_kaggle_free_gpu_rendering.md) | Free Kaggle GPU (`NvidiaTeslaT4`, T4 ×2, ~30 hrs/week) headless Blender 4.0.2 rendering & 2-tier private datasets |
| [`LOCAL_GPU_HANDOFF.md`](LOCAL_GPU_HANDOFF.md) | Top-level Local-GPU Master Handoff (first-turn prompt, repo locator, OS setup, VRAM matrix, 25-bug bible, 3 playbooks) |
| [`studio/`](studio/) | Clean v5 engine overlay (`town-story-engine` incl. `jjk_*` & `sky_eagle_*` sets), shared modules, `studio/tools/` (Remotion 9:16 Shorts), `studio/ep28_jjk/`, Colab/RunPod scripts |
| [`scripts/`](scripts/) | [`setup_studio.sh`](scripts/setup_studio.sh) (`--local-gpu --bootstrap-assets --with-kaggle`) & [`check_env.py`](scripts/check_env.py) |
| [`templates/`](templates/) | Starter `build_epNNN.py`, `ep_config.py`, and `script_template.md` |
| [`examples/`](examples/) | [`ep26_one_million_mortal_swings`](examples/ep26_one_million_mortal_swings/README.md) · [`ep27_sky_eagle_town`](examples/ep27_sky_eagle_town/README.md) · [`ep28_the_zero_energy_vessel`](examples/ep28_the_zero_energy_vessel/README.md) |

### Autonomous Reference, Local/Cloud-GPU & Polish Modules (`studio/townvid/shared/`)

- [`kaggle_gpu_render.py`](studio/townvid/shared/kaggle_gpu_render.py) — Turnkey free Kaggle GPU (`T4 ×2`, ~30 hrs/week) headless Blender `4.0.2` orchestrator (auth normalizer, 2-tier private datasets, `/tmp/itw_work` staging, chunked `<=150 MB` output tars, 11.2 h checkpoint, proof grid & luma report).
- [`local_gpu_render.py`](studio/townvid/shared/local_gpu_render.py) — Turnkey multi-worker Blender `4.0.2` local GPU renderer (longest-first `bake.json` scheduling, `>1024 B` per-frame resume, `--smoke`, `--proof-grid`, `--segs`, `--join`, conditional Linux EGL).
- [`local_gpu_voice.py`](studio/townvid/shared/local_gpu_voice.py) — Turnkey local GPU TTS + ASR runner (`qwen3` fp16/`sdpa`, `chatterbox`, `kokoro`, `edge`, `elevenlabs`, `faster-whisper`, CC BY 4.0 `huss` splicing, archetype silence drops).
- [`town_archetypes.py`](studio/townvid/shared/town_archetypes.py) — Typed registry for all 7 production archetypes (`--list`, `--blueprint`, `--validate`).
- [`multi_voice.py`](studio/townvid/shared/multi_voice.py) — TTS sanitizer (`clean_say`), 10-role voice presets (`kokoro` / `edge` / `elevenlabs`), and automatic pre-twist silence pauses.
- [`polish_and_audit.py`](studio/townvid/shared/polish_and_audit.py) — 12-gate pre-render & post-master auditor (`FAIL == 0` required; OpenCV + zero-dependency `ffmpeg` fallback).

---

## External Downloads & Licensing Notes

- External bulk downloads required once locally (not vendored to keep this repo clean and small):
  - **Blender 4.0.2** (installed automatically by `scripts/setup_studio.sh` on Linux x64)
  - **Kenney Castle / Holiday & KayKit CC0 3D kits** → `$ITW_STUDIO/town-story-engine/assets/fantasy_cc0/`
  - **CC0 OpenGameArt Music Tracks** → `~/music_cc0/` (per [`music_lib.py`](studio/townvid/shared/music_lib.py))
  - **`"Huss Huss Huss Sound Effect"` (Free Sounds Library, CC BY 4.0)**: `https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/` → sliced with [`studio/colab/huss_cut.py`](studio/colab/huss_cut.py). **Attribution required in every published video description.** (Never use the creator-owned TikTok original.)
  - **Forma / `sculta`** is optional (`GPL-3.0`, not vendored); you may export custom `.glb` weapons directly from Blender instead.

Code and documentation in this repository are released under the [**MIT License**](LICENSE). See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) and [`references/18_licensing.md`](references/18_licensing.md) for upstream and third-party attributions.
