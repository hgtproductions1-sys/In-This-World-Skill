# In This World — Local-GPU Master Handoff & Complete Reproduction Guide

**Target:** Transferring full end-to-end production from remote Colab/sandbox execution to a **local NVIDIA GPU workstation** (Linux, WSL2 Ubuntu, Native Windows, or macOS fallback).  
**Repository:** `https://github.com/hgtproductions1-sys/In-This-World-Skill`  
**Benchmarks Locked:** **Ep26 v5** (*One Million Mortal Swings*, 16:9 7m47s, `PASS=12 WARN=0 FAIL=0`) · **Ep27** (*Sky Eagle Town*, 9:16 2m09s, 4-pillar short, `12/12` gates) · **Ep28** (*The Zero-Energy Vessel*, 16:9 6m48s, JJK/Cinetic v3, `PASS=12 WARN=0 FAIL=0`, `0` twitches) · **`rea-video` 23-Ref Study** (11 creators, 44.3 min).  
**Turnkey Local Runners:** `studio/townvid/shared/local_gpu_voice.py` (`Qwen3-TTS 1.7B` / `Chatterbox` / `Kokoro` / `Edge` / `ElevenLabs` + `faster-whisper`) & `studio/townvid/shared/local_gpu_render.py` (Blender `4.0.2` EEVEE multi-worker local GPU renderer with longest-first `bake.json` scheduling and `>1024 B` per-frame resume).

> **Companion copies:** `LOCAL_GPU_HANDOFF.md` (repo root) · `references/25_local_gpu_workstation_handoff.md` (manual #26)

---

## Table of Contents

1. [Part 1 — First-Turn Local Agent Prompt & Complete GitHub Locator Map](#part-1--first-turn-local-agent-prompt--complete-github-locator-map)
2. [Part 2 — Local GPU Workstation Setup](#part-2--local-gpu-workstation-setup)
3. [Part 3 — Storytelling, Local GPU Voice & 3D Assets](#part-3-storytelling-local-gpu-voice--3d-assets)
4. [Part 4 — Staging, Fight Physics, Cinetic Cinematography & Local GPU Rendering](#part-4-staging-fight-physics-cinetic-cinematography--local-gpu-rendering)
5. [Part 5 — Post-Production, `rea-video` 23-Ref Laws, QC Audits, Remotion Shorts & Troubleshooting Bible](#part-5--post-production-rea-video-23-ref-laws-qc-audits-remotion-shorts--troubleshooting-bible)
6. [Part 6 — Copy-Paste Local-GPU Production Playbooks](#part-6--copy-paste-local-gpu-production-playbooks)

---

## End-to-End Local-GPU Architecture

```mermaid
flowchart TD
    A["Clone In-This-World-Skill & run setup_studio.sh --local-gpu --bootstrap-assets"] --> B["Verify environment with check_env.py"]
    B --> C["Write 4-pillar script (Stake -> Big Question -> Fake-Out -> Re-Hook) & pick archetype"]
    C --> D["local_gpu_voice.py: Qwen3-TTS fp16 sdpa / Chatterbox + faster-whisper ASR + CC BY huss"]
    D --> E["vo.wav + 1:1 word-exact timings.json (3.1-3.85 wps, median 3.4)"]
    E --> F["Build episode plan.json + custom GLBs/R6 avatars/setlib collide triples"]
    F --> G["Pre-render gates: audit_ep26 + shot_check/shot_tuner + verify_frames --fix"]
    G --> H["local_gpu_render.py --smoke & --proof-grid (inspect all_scenes_proof.jpg)"]
    H --> I["local_gpu_render.py full GPU render (Blender 4.0.2, --samples 4, --dof 0)"]
    I --> J["Luma report check -> pass-2 --segs if needed -> --join to raw.mp4"]
    J --> K["Post: grade.py + zero-drift transitions.py / cinetic_post + master.py (-14.0 LUFS)"]
    K --> L["polish_and_audit.py (target: PASS=12 WARN=0 FAIL=0) + cinetic_review"]
    L --> M["Publish 16:9 / 9:16 master OR slice 4x 9:16 Remotion Poster Shorts"]
```

---

## Visual Reference Atlas

### 1. Seven Production Archetypes (*In This Town* / *In This World*)
![In This Town / In This World 7-Archetype Production Atlas](../assets/guidelines/in_this_town_6_archetypes_chart.jpg)

### 2. `rea-video` Deep Forensics Across All 23 Reference Videos (11 Creators, 44.3 min)
![rea-video Deep Forensics Chart](../assets/guidelines/rea_video_23_refs_forensics_chart.jpg)

---

# Part 1 — First-Turn Local Agent Prompt & Complete GitHub Locator Map

> **Target Repo:** `https://github.com/hgtproductions1-sys/In-This-World-Skill`
> **Companion Studio Repo (optional upstream source):** `faceless-video-studio` (contains historical episodes `001`–`028`, legacy sets, and large local asset packs)
> **Scope:** Copy-paste prompt for kicking off a brand-new episode on a **local GPU workstation**, plus an audited, file-by-file locator map of the entire repository, external dependencies, and excluded local assets.

---

## 1. Copy-Paste First-Turn Master Prompt (Local AI Coding Agent)

Paste the block below verbatim into your local coding agent (**Claude Code, Cursor, Codex, or Antigravity**) running directly on your GPU workstation, replacing the `<...>` placeholders first.

```markdown
You are an autonomous 3D Roblox-style "In This World / In This Town" video production engineer running locally on my GPU workstation.

### Episode Brief
- **Episode Title**: `<EP_TITLE>`
- **Format**: `<FORMAT: 9:16 2min | 16:9 7min>`
- **Archetype** (`town_archetypes.py`): `<ARCHETYPE>`
  *(one of: `bright_blox_simulator`, `aura_academy_awakening`, `noir_buddy_mystery`, `urban_power_thriller`, `poetic_sunset_drama`, `isekai_litrpg_builder`, `kr_longform_sakuga`)*
- **Premise**: `<PREMISE>`
- **Narrator Voice Reference WAV** (optional for `qwen3`/`chatterbox` cloning): `<VOICE_REF_WAV>`
- **Local GPU VRAM**: `<LOCAL_GPU_VRAM>` *(e.g. `8 GB RTX 3060`, `12 GB RTX 4070`, `16 GB RTX 4080`, `24 GB RTX 4090`, or `CPU-only`)*

### Step 1 — Clone & Bootstrap Locally (NO Colab / NO Remote GPU)
1. Clone `https://github.com/hgtproductions1-sys/In-This-World-Skill` into a fast local directory (on Windows WSL2, keep everything inside `~/`, NEVER `/mnt/c/`).
2. Run:
   ```bash
   bash scripts/setup_studio.sh --local-gpu --bootstrap-assets
   ```
   This clones upstream `CocajolaOffical/town-story-engine` @ `709befb`, applies `studio/engine_overlay/town-story-engine/`, copies `studio/townvid`, `studio/tools`, and `studio/colab`, copies the 102 bespoke `.glb` props (`assets/models_3d/forma/*.glb` -> `$TSE_DIR/assets/forma/`) and `cc0_jjk/` (`Lantern.glb` -> `$TSE_DIR/assets/cc0_jjk/`), creates `$ITW_STUDIO/.venv`, and sets up Blender **4.0.2** (pinned — do NOT upgrade to 4.2+!).
3. Verify environment integrity before touching any episode code:
   ```bash
   ITW_STUDIO="${ITW_STUDIO:-$HOME/itw-studio}" "$ITW_STUDIO/.venv/bin/python" scripts/check_env.py
   ```
   Confirm `python`, `ffmpeg`, `ffprobe`, `blender_4.0`, `python_deps`, `studio_layout`, `forma_glb_vault`, `local_gpu_runners`, and `torch_cuda` (or note CPU fallback) pass.

### Step 2 — Read the Canonical Spec Before Writing Any Code
Read these files first:
- `SKILL.md` (locked v5 standard & non-negotiable rules)
- `LOCAL_GPU_HANDOFF.md` (local-GPU end-to-end orchestration guide)
- `references/25_local_gpu_workstation_handoff.md`
- `references/03_story_and_script.md`, `references/05_beat_dsl_and_staging.md`, `references/07_fight_choreography.md`
- `references/09_vfx_scale_guide.md`, `references/10_sets_lighting_looks.md`, `references/14_render_pipeline_gpu.md`
- `references/23_autonomous_opus_grade_polishing_protocol.md` & `references/24_rea_video_deep_forensics_23_refs.md`
- Closest example episode: `examples/ep27_sky_eagle_town/` (`9:16` 2-min) or `examples/ep28_the_zero_energy_vessel/` (`16:9` 7-min)

### Step 3 — Use Local GPU Runners (Never Colab / RunPod)
- **Voice Synthesis & Word Alignment**: use `studio/townvid/shared/local_gpu_voice.py` (default `--engine qwen3` using `Qwen/Qwen3-TTS-12Hz-1.7B-Base` in `fp16` + `sdpa`, or `--engine chatterbox` / `kokoro` / `edge` / `elevenlabs` depending on `<LOCAL_GPU_VRAM>`). Pass `--ref-wav "<VOICE_REF_WAV>"` when cloning a custom speaker. Output must be `vo.wav` + 1:1 word-exact `timings.json`.
- **Rendering**: use `studio/townvid/shared/local_gpu_render.py` (NOT `colab_setup_start.py` / `ep26_v5_daemon.py` / `runpod_render.py`). Scale `--workers` and `--res` strictly to `<LOCAL_GPU_VRAM>`. Always run `--smoke` and `--proof-grid` first before launching full segment renders, then `--join` when complete.

### Step 4 — Mandatory Non-Negotiable Quality Laws
Enforce every law below automatically and fix failures before advancing:
1. **4 Storytelling Pillars**: Structure the script around (1) **The Stake**, (2) **The Big Question**, (3) **The Fakeout / Reversal**, and (4) **The Re-Hook / Climax + Cliffhanger / Loop Callback**. Every sentence must contain a visible physical action (no pure exposition), and Beat 00 opens with licensed CC BY 4.0 `"Huss! Huss! Huss!"` (`huss_cc_0..2.wav`) before `"In this world..."` (< 1 s).
2. **Active Speech Rate (`3.1–3.85 wps`, median `3.4`)**: Calibrated from 23-ref `rea-video` forensics (`SenseVoice`). Do NOT rush scripts to legacy `4.3 wps`. Insert a deliberate `0.65–1.15 s` silence notch before the major twist/reveal.
3. **`BeatSync = False`**: Never force cuts onto music beats (`0 / 23` viral refs do). Cut to spoken words, prop reveals, reaction close-ups, and visual gags. Align crisp SFX (`2.4–5.5` isolated SFX/10s) within `±50 ms` of cuts, `TIME_CARDS`, and pop-ins.
4. **Broadcast Loudness `-14.0 LUFS`**: Integrated loudness `-14.0 LUFS`, true peak `<= -1.0 dBFS`, `0` black frames, music bed `-11 to -13 dB` below vocals on story beats (plus intentional silence drops).
5. **Fight Facing `dot >= 0.78`**: Combatants must face each other (`dot >= 0.78` audit gate; solver re-snaps at `dot < 0.86`), standoff `>= 1.25` studs (engine min `1.56`), spectators face the duel midpoint. Never overlap or fight back-to-camera.
6. **Single `root.yaw` Source per Window**: Never layer conflicting `root.yaw` keys inside the same time window (causes stutter and sawtooth turns in slow-mo). Use `2`-frame hitstop at `24 fps` + damped spring recoil on impacts.
7. **Auto-DOF (`--dof 0`)**: Always pass `--dof 0` (auto-DOF from the look preset, avoiding Ep26's legacy `--dof 1` f/1.0 extreme blur; use `--dof -1` only if disabling DOF entirely).
8. **Glow Guard (`es.default_value > 0.05`)**: Keep the `proplib.py` Forma GLB emission guard active (`es.default_value > 0.05 and sum(ec.default_value[:3]) > 0.08`) so non-emissive black/dark surfaces never blow out into neon white blocks under EEVEE bloom. Keep VFX sized to rank and faces readable (`>= ~40/255` mean luma after grade).
9. **Pre-Render Proof Grid**: Before any full multi-hour/multi-minute GPU render, run `local_gpu_render.py --smoke` and `--proof-grid` to generate `all_scenes_proof.jpg`. Inspect EVERY tile visually for framing, dark lighting, missing props, or blocked shots — fix before full render!
10. **12-Gate Autonomous Audit (`PASS=12 WARN=0 FAIL=0`)**: Run `polish_and_audit.py` both **pre-render** and **post-master** until `summary` reads **`PASS=12 WARN=0 FAIL=0`**. Never skip or weaken a gate.
11. **Zero Secret Leaks & Licensed Audio Only**: Never print/commit API keys. Credit all CC BY 4.0 assets (`huss_cc_0..2.wav`) in `music_credits.md`.

### Step 5 — Deliverables
Produce and verify:
- `script.txt`, `script.md`, `ep_config.py`, `build_epNNN.py`
- `vo.wav` + 1:1 word-exact `timings.json`
- `all_scenes_proof.jpg` (inspected pre-render)
- `final.mp4` (`H.264 High@L4.1 yuv420p`, `AAC 320k`, `-14.0 LUFS`, `0` black frames)
- `contact_sheet.jpg`, `thumbnail.jpg`, `qa/*.jpg`
- `qc_report.json` (`all_gates_passed: true`) & `polish_report.json` (`PASS=12 WARN=0 FAIL=0`)
- `music_credits.md`

Start now by cloning the repo, running bootstrap + `check_env.py`, reading the required specs, and reporting your hardware detection + episode plan before generating assets.
```

---

## 2. Complete GitHub Repository Locator Map (`In-This-World-Skill`)

> **Repo URL:** `https://github.com/hgtproductions1-sys/In-This-World-Skill`
> **Note on concurrent sync:** At audit time, `studio/townvid/shared/` holds **39** `.py` files (37 synced from `faceless-video-studio` + `local_gpu_render.py` + `local_gpu_voice.py`), `studio/tools/` holds **4** files (including the 3 Remotion 9:16 Shorts tools), `examples/ep27_sky_eagle_town/` is populated, and `studio/engine_overlay/town-story-engine/bounce/render/setlib/` holds **19** `.py` sets (**46** total files including `.json`/`.collide.json`). `scripts/setup_studio.sh`, `scripts/check_env.py`, `LOCAL_GPU_HANDOFF.md`, and `references/25_local_gpu_workstation_handoff.md` are part of the local-GPU handoff release set (verify after `git pull`).

### 2.1 Top-Level Structure & Documentation

| Path | Role |
|---|---|
| `README.md` | Project overview, benchmark table, quickstart summary |
| `SKILL.md` | Locked **v5 production standard** (Ep26 benchmark, 10 non-negotiable rules, 7 archetypes, reference index) |
| `LOCAL_GPU_HANDOFF.md` | *(Handoff release root doc)* Turnkey local-GPU operator guide |
| `LICENSE` | Repository license |
| `THIRD_PARTY_NOTICES.md` | Attribution ledger for upstream MIT engine, CC0 packs, CC BY 4.0 `"Huss!"` SFX, Blender, etc. |
| `scripts/setup_studio.sh` | One-shot bootstrap script (`--skip-blender`, `--skip-venv`, `--with-colab`, plus handoff flags `--local-gpu`, `--bootstrap-assets`) |
| `scripts/check_env.py` | Environment verification CLI (`--json`; checks tools, deps, studio layout, assets, GPU backend; upgraded with `forma_glb_vault`, `local_gpu_runners`, `torch_cuda`) |
| `templates/build_epNNN.py` | Starter episode choreographer template |
| `templates/ep_config.py` | Starter episode config (`CLIP`, `TITLE`, `VOICE_ACTS`, `HUD_COUNTERS`, `EXTRA_SFX`, `QA`, `THUMB`, `MUSIC`, `VOICE_CREDIT`) |
| `templates/script_template.md` | Starter 64-beat visible-verb script template |
| `references/` | All **26** stage manuals (`00`–`24` currently on disk + `25_local_gpu_workstation_handoff.md`) |
| `studio/` | Runtime overlay, shared Python modules, Remotion Shorts tools, legacy Colab scripts, Ep26 & Ep28 JJK sources |
| `assets/` | `models_3d/` (102 bespoke `.glb`s + `cc0_jjk/Lantern.glb`) and `guidelines/` (26 JPEG visual boards) |
| `examples/` | 3 full reference episodes: Ep26 (16:9 v5), Ep27 (9:16 2-min), Ep28 (16:9 7-min JJK + Cinetic) |

---

### 2.2 Complete Table of All 26 Stage Manuals (`references/00` – `25`)

| # | Exact Filename | Manual Title / Stage Focus | Status |
|---|---|---|---|
| 00 | `references/00_quickstart.md` | Quickstart — From Clean Clone to Final 16:9 Master MP4 | On disk |
| 01 | `references/01_pipeline_overview.md` | Pipeline Overview, Folder Layout & Data Contracts | On disk |
| 02 | `references/02_tool_choices.md` | Tool Choices — Free Local vs Paid Cloud Stack | On disk |
| 03 | `references/03_story_and_script.md` | Story Architecture, Visible-Verb Script Writing & `ep_config.py` | On disk |
| 04 | `references/04_characters_sets_assets.md` | Characters, Expressive Faces, Weapon Props & Procedural 3D Sets | On disk |
| 05 | `references/05_beat_dsl_and_staging.md` | Beat DSL & Stage Layout (`planlib.py` + `templates/build_epNNN.py`) | On disk |
| 06 | `references/06_motion_acting_lipsync.md` | Motion Verbs, `r6_alive` Acting Layers, Faces & Lip-Sync | On disk |
| 07 | `references/07_fight_choreography.md` | Fight Choreography & Sakuga Combat State Machines | On disk |
| 08 | `references/08_cinematography_camera.md` | Cinematography, `planlib` Camera Helpers, Slow-Mo & Post Transitions | On disk |
| 09 | `references/09_vfx_scale_guide.md` | Native Blender VFX & Rank-Scaled Magic Guide (`blender_vfx.py` + `fxkit.py`) | On disk |
| 10 | `references/10_sets_lighting_looks.md` | Sets, Lighting Looks, Luma Readability Lift & Color Grading | On disk |
| 11 | `references/11_shot_check_and_tuner.md` | Static Shot Validation (`shot_check.py`), Greedy Auto-Tuner & Smoke Strips | On disk |
| 12 | `references/12_voice_narration.md` | Narration Voice Synthesis, Viral Lift, ASR Loop & Forced Word Alignment | On disk |
| 13 | `references/13_sfx_music_mix.md` | SFX, Viral `"Huss!"` Cuts, 9-Phase CC0 Score & `-14.0 LUFS` Stereo Mix | On disk |
| 14 | `references/14_render_pipeline_gpu.md` | GPU & CPU Render Pipeline (Blender 4.0.2 EEVEE, Colab T4, RunPod & Local) | On disk |
| 15 | `references/15_master_qc_delivery.md` | Mastering (`master.py`), `qc_report.json` Gates & Delivery | On disk |
| 16 | `references/16_lessons_learned.md` | Lessons Learned — Ep26 v1→v5 Changelog & 21 Concrete Bug-to-Fix Entries | On disk |
| 17 | `references/17_episode_checklist.md` | Printable Per-Episode Production Checklist (EpXX Playbook) | On disk |
| 18 | `references/18_licensing.md` | Licensing, Copyright Safety & Mandatory Attribution Guide | On disk |
| 19 | `references/19_r6_rig_and_bounce_physics_bible.md` | R6 Rig Geometry & Bounce Physics Bible | On disk |
| 20 | `references/20_external_references_repos_and_assets.md` | External References, Open-Source Repositories, Models & Asset Sources | On disk |
| 21 | `references/21_visual_guidelines_atlas.md` | Visual Guidelines Atlas (Reference Sheets, Archetype Chart & Ep26 v5 Proof Renders) | On disk |
| 22 | `references/22_in_this_town_reference_corpus_study.md` | "In This Town" 23-Video Reference Corpus Study & 7-Archetype Standard | On disk |
| 23 | `references/23_autonomous_opus_grade_polishing_protocol.md` | Autonomous Opus-Grade Polishing & 12-Gate Audit Protocol | On disk |
| 24 | `references/24_rea_video_deep_forensics_23_refs.md` | `rea-video` Deep Forensics: All 23 Reference Videos (11 Creators) | On disk |
| 25 | `references/25_local_gpu_workstation_handoff.md` | Local-GPU Workstation Master Handoff (complete compiled Parts 1–N) | Handoff release |

---

### 2.3 Engine Overlay Map (`studio/engine_overlay/town-story-engine/`)

Overlaid onto upstream `CocajolaOffical/town-story-engine` @ `709befb` by `scripts/setup_studio.sh`:

#### Non-`setlib` Overlay Files
- **Meta & Licenses**: `LICENSE.upstream-MIT`, `assets_sfx_LICENSES.md`, `studio/engine_overlay/upstream_changes.diff`
- **Sample Avatar Definitions**: `avatars/noel.json`, `avatars_classic/noel.json`
- **Roblox Outfit Helper**: `rbx/outfit.py`
- **Face Builder**: `tools/build_expressive_faces.py`
- **Ep26 Clip Reference**: `bounce/clips/ep26_mortal_sovereign/{script.txt, story.py}`
- **`bounce/core/`**: `anim.py`, `propinfo.py`, `picture_words.json`
- **`bounce/camera/`**: `shots.py`
- **`bounce/moves/`**: `crowd.py`, `lip_sync.py`, `r6_alive.py`, `sakuga_combat.py`
- **`bounce/render/`**: `blender_render.py`, `blender_vfx.py`, `creatures.py`, `proplib.py`, `sets.py`, `world_vista.py`
- **`bounce/tools/`**: `export_collide.py`, `foley.py`, `grade.py`, `picture_check.py`, `plan_story.py`, `shot_check.py`, `vo_prep.py`

#### Complete `setlib/` Inventory (19 Sets in `SKILL` + 9 Legacy FVS-Only = **28 Sets Total**)

| Set Stem | Location | `.json` | `.collide.json` | Description |
|---|---|:---:|:---:|---|
| `boss_throne_hall` | `SKILL` + `FVS` | Yes | No | Widescreen 16:9 underground Abyssal Sovereign throne chamber |
| `clockwork_tower` | `SKILL` + `FVS` | Yes | No | Widescreen 16:9 Chrono-Arcane clock tower plaza & time boulevard |
| `dungeon_gate_plaza` | `SKILL` + `FVS` | Yes | No | Widescreen 16:9 shattered castle gate plaza & S-Rank rift |
| `forbidden_library` | `SKILL` + `FVS` | Yes | No | Widescreen 16:9 towering grimoire sanctum & arcane archive |
| `jjk_domain_purgatory` | `SKILL` + `FVS` | Yes | Yes | Ep28 Domain Expansion — Iron Coffin Purgatory (open `+Y` fourth wall) |
| `jjk_exorcist_courtyard` | `SKILL` + `FVS` | Yes | Yes | Ep28 Kyoto Crimson Exorcist Academy courtyard (open `+Y` fourth wall) |
| `jjk_weeping_torii_womb` | `SKILL` + `FVS` | Yes | Yes | Ep28 Cursed Womb vermilion torii shrine corridor (open `+Y` fourth wall) |
| `kr_crimson_gate_bridge` | `SKILL` + `FVS` | Yes | Yes | Ep26 16:9 dimensional abyssal gate fortress bridge & chasm |
| `kr_hunter_citadel` | `SKILL` + `FVS` | Yes | Yes | Ep26 flagship 16:9 Imperial Hunter Citadel & constellation arena |
| `kr_monarch_sanctum` | `SKILL` + `FVS` | Yes | Yes | Ep26 ruined sky-cathedral & Abyssal Monarch boss battlefield |
| `magic_academy` | `SKILL` + `FVS` | Yes | No | Widescreen 16:9 Royal Arcane Academy duel courtyard & rune arena |
| `north_pole` | `SKILL` + `FVS` | Yes | No | Snowy plaza in front of Santa's Workshop |
| `sky_eagle_town` | `SKILL` + `FVS` | Yes | Yes | Ep27 classic Roblox town strapped to a colossal flying Golden Eagle |
| `sky_eagle_wingtip` | `SKILL` + `FVS` | Yes | Yes | Ep27 Milo's cottage & brass sky-winch on Primary Feather Nine |
| `sky_sanctuary` | `SKILL` + `FVS` | Yes | No | Widescreen 16:9 floating celestial cloud shrine & soul-sword altar |
| `xmas_driveway` | `SKILL` + `FVS` | Yes | No | Snow-blanketed suburban Maple Hill house, driveway & bus stop |
| `xmas_living_room` | `SKILL` + `FVS` | Yes | No | Cozy cutaway Christmas Eve living room with brick fireplace |
| `xmas_school_courtyard` | `SKILL` + `FVS` | Yes | No | Snowy Maple Hill school courtyard before Winter Break |
| `xmas_town_square` | `SKILL` + `FVS` | Yes | No | Snowy Maple Hill Christmas market plaza & giant tree |
| `dining_room` | `FVS`-only | Yes | No | Legacy Thanksgiving dining room + kitchen counter |
| `doctor_office` | `FVS`-only | Yes | No | Legacy kid's doctor exam room |
| `map_room` | `FVS`-only | Yes | No | Legacy Runners' map room |
| `maze_aerial` | `FVS`-only | Yes | No | Legacy aerial town + maze ring vista |
| `maze_deadend` | `FVS`-only | Yes | No | Legacy dead end at outer maze wall |
| `maze_exit` | `FVS`-only | Yes | No | Legacy sunrise outside maze exit door |
| `maze_gate` | `FVS`-only | Yes | No | Legacy town square in front of maze great gate |
| `maze_hall` | `FVS`-only | Yes | No | Legacy interior stone maze hall |
| `playground` | `FVS`-only | Yes | No | Legacy park playground at night |

> **Count check:** `SKILL` `setlib/` has **19 `.py` + 19 `.json` + 8 `.collide.json` = 46 files**. `FVS` `setlib/` has **28 `.py` + 28 `.json` + 8 `.collide.json` = 64 files** (+1 metadata file = 65 total entries).

---

### 2.4 Complete Map of `studio/townvid/shared/*.py` (All 39 Modules, Categorized)

#### A. Voice Synthesis, Multi-Speaker & Audio/SFX (11 modules)
| Module | Purpose |
|---|---|
| `local_gpu_voice.py` | **Primary local-GPU runner** (`qwen3` / `chatterbox` / `kokoro` / `edge` / `elevenlabs`, `faster-whisper` ASR loop, `huss_cc_0..2` splice, `timings.json`) |
| `multi_voice.py` | Unified single-storyteller & multi-character dialogue TTS pipeline (`clean_say()` normalizer) |
| `kokoro_voice.py` | Fast offline CPU narration via Kokoro-82M (`kokoro-onnx`, e.g. `am_puck` / `bm_lewis`) |
| `kr_human_voice.py` | Natural emotional local multi-character voice acting pipeline (Ep26+) |
| `magic_voice.py` | 5-act multi-character emotional voice pipeline (Ep21–Ep25) |
| `xmas_voice.py` | 4-act expressive storyteller voice pipeline for winter/holiday stories (Ep16+) |
| `colab_viral_voice.py` | Legacy Colab T4 Chatterbox 500M viral narrator pipeline (Ep26 v5) |
| `colab_alive_voice.py` | Legacy Colab 350M Chatterbox-Turbo multi-character pipeline (Ep26 v2) |
| `build_kr_sfx.py` | Procedural 48 kHz combat/system WAVs + stereo weather beds + Klatt DSP `"Huss!"` |
| `build_jjk_sfx.py` | Synthesizes 7 bespoke non-copyrighted Ep28 JJK anime SFX WAVs (48 kHz mono PCM) |
| `build_eagle_sfx.py` | Procedural 24 kHz Sky-Eagle SFX WAVs for Ep27 |
| `build_magic_sfx.py` | Builds/installs 22 anime/manhwa action, magic & spatial ambience beds (Ep21–Ep25) |
| `build_xmas_sfx.py` | Tactile Christmas & winter romance foley, SFX, and ambience beds (Ep16+) |

*(Note: 13 total audio/voice modules above.)*

#### B. Assets, 3D Props (`.glb`) & Custom R6 Avatars (10 modules)
| Module | Purpose |
|---|---|
| `build_forma_kr_novel.py` | 14-piece KR light novel weapons, 3D system windows & sakuga VFX `.glb` builder |
| `build_forma_jjk.py` | 12 bespoke Ep28 JJK props & shrine structures `.glb` builder (headless Blender) |
| `build_forma_eagle.py` | 6 classic-Roblox beveled 3D props for Ep27 (*Sky-Eagle Town*) |
| `build_forma_magic.py` | 24-piece anime/manhwa weapon, relic, wearable & spell VFX `.glb` builder |
| `build_forma_christmas.py` | Christmas VFX, wearable R6 accessories & holiday props `.glb` builder |
| `build_forma_romance.py` | Romantic VFX & story prop `.glb` builder (Ep11+) |
| `build_forma_vfx.py` | Shared `fx_*.glb` VFX library builder (Ep06+) |
| `build_kr_avatars.py` | 16-character Korean light-novel R6 cast builder (Ep26+) |
| `build_jjk_avatars.py` | 16-character Ep28 JJK-inspired anime R6 cast builder |
| `build_magic_avatars.py` | Offline anime/manhwa custom R6 cast builder (Ep21–Ep25) |

#### C. Staging, Archetypes, Choreography & VFX Placement (3 modules)
| Module | Purpose |
|---|---|
| `planlib.py` | Shared beat DSL helpers: `beat()`, `one()`, `two()`, `az_for()`, camera presets |
| `town_archetypes.py` | 7 empirically calibrated archetypes (`bright_blox_simulator`, `aura_academy_awakening`, `noir_buddy_mystery`, `urban_power_thriller`, `poetic_sunset_drama`, `isekai_litrpg_builder`, `kr_longform_sakuga`) |
| `fxkit.py` | Places Forma `assets/forma/fx_*.glb` VFX models cleanly into beats |

#### D. Rendering — Local GPU, CPU Fallback & Lookdev (3 modules)
| Module | Purpose |
|---|---|
| `local_gpu_render.py` | **Primary local-GPU Blender 4.0.2 EEVEE runner** (longest-first by `bake.json`, per-frame resume, conditional Linux EGL, `--smoke`, `--proof-grid`, `--segs`, `--join`, `--cpu`) |
| `cpu_render.py` | Shared resumable CPU/local Blender renderer & `--join-only` assembler |
| `render_ep28_lookdev.py` | Renders 8-panel Ep28 3D lookdev QA sheet (cast, 12 GLBs, 3 sets, JJK `bvfx` shaders) |

#### E. Post-Production, Transitions, Music Mixing & Mastering (5 modules)
| Module | Purpose |
|---|---|
| `master.py` | Broadcast master assembler (ASS subs incl. `goopie_pop`/`aura_white_pop`/`kiko_cinema`/`poetic_glow`/`classic`, `TIME_CARDS`, HUD counters, `-14.0 LUFS` encode, `qc_report.json`) |
| `transitions.py` | Zero-drift OpenCV cinema transitions, sakuga impact frames, bullet-time optics & `apply_archetype_transitions()` |
| `music_lib.py` | Verified catalog of 50+ OpenGameArt CC0 tracks across `action_magic/`, core, `romance/`, `christmas/` |
| `music_bed.py` | 3-act / multi-phase CC0 music bed builder (`START -> SAD -> CLIMAX -> REPRISE`) |
| `stereo_mix.py` | True-stereo Walter Murch 4-layer broadcast film sound mixer |

#### F. QC, Auditing, Smoke Tests, Packaging & Delivery (5 modules)
| Module | Purpose |
|---|---|
| `polish_and_audit.py` | **12-gate autonomous Opus-grade auditor** (pre-render & post-master; gate target `PASS=12 WARN=0 FAIL=0`) |
| `audit_ep26.py` | Quantitative bake, continuous-motion, fight-facing (`dot>=0.78`), lip-sync, VFX & phrase-cue auditor |
| `smoke_ep26_v2.py` | VFX peak lookdev grid + 24 fps consecutive acting/lip-sync/slow-mo proof strip |
| `zip_episode.py` | Packages a finished episode into a zip archive (with optional Drive upload) |
| `upload_folder_episode.py` | Direct un-zipped Google Drive folder uploader for long-form episodes |

*(Total: 13 + 10 + 3 + 3 + 5 + 5 = **39** `.py` files in `studio/townvid/shared/`.)*

---

### 2.5 Other `studio/` Subdirectories

| Directory | Files | Role |
|---|---|---|
| `studio/tools/` | `prepare_ep26_shorts.py`, `finalize_ep26_shorts.py`, `upload_ep26_shorts.py`, `colab_blender.py` | **Remotion `4.0.484` 9:16 Shorts slicer/finalizer/uploader** (`1080×1920 @ 24fps`, `-14.0 LUFS`) + legacy Colab Blender CLI wrapper |
| `studio/townvid/tools/` | `runpod_engine.py`, `runpod_render.py` | Optional paid RunPod RTX 4090 / A100 cloud GPU runner with `--max-usd` spend killswitch |
| `studio/colab/` *(16 legacy remote/Colab files)* | `colab_setup_start.py`, `ep26_v5_daemon.py`, `pull_colab_ep26_v5.py`, `loops.sh`, `make_episode_scripts.py`, `prebake.py`, `pregrade.py`, `upload_assets.py`, `colab_looktest.py`, `colab_pass2.py`, `colab_patch_looks.py`, `colab_proof.py`, `looks_v5.py`, `shotcheck_all.py`, `shot_tuner.py`, `huss_cut.py` | Legacy Colab T4 warm-daemon pipeline. **Still useful locally:** `prebake.py`, `pregrade.py`, `shotcheck_all.py`, `shot_tuner.py`, `huss_cut.py`, `looks_v5.py`! |
| `studio/ep28_jjk/` | `blender_vfx.py`, `build_forma_jjk.py`, `build_jjk_avatars.py`, `build_jjk_sfx.py`, `jjk_domain_purgatory.py`, `jjk_exorcist_courtyard.py`, `proplib.py`, `sets.py`, `setlib/jjk_{domain_purgatory,exorcist_courtyard,weeping_torii_womb}.{py,json,collide.json}` | Standalone snapshot of Ep28 JJK custom engine, props, avatars, SFX & 3 open-fourth-wall sets |
| `studio/townvid/episodes/026/` | `build_ep26.py`, `ep_config.py`, `FUTURE_GUIDELINE_SPEC.md`, `music_credits.md`, `music_sections.json`, `script.md`, `script.txt`, `shot_fix_v5.json` | Complete Ep26 v5 source episode |

---

### 2.6 `assets/` Map

| Path | Count / Size | Contents |
|---|---|---|
| `assets/models_3d/README.md` | 1 index | Full table of all 102 bespoke `.glb` stems, stud dimensions, hand-held flags & licenses |
| `assets/models_3d/forma/*.glb` | **102 `.glb` files** | Bespoke stylized weapons, FX meshes, relics, holiday/romance props, Ep27 eagle/blimp props & Ep28 JJK shrines/halberds (`abysmal_monarch_cleaver`..`winter_scarf`, 100% matching `FVS/town-story-engine/assets/forma/`) |
| `assets/models_3d/cc0_jjk/` | `Lantern.glb` (`9.2 MB`) + `LICENSES.md` | Khronos `glTF-Sample-Assets` CC0-1.0 street lantern |
| `assets/guidelines/*.jpg` | **22 root JPEGs** | Ep26 contact sheet, thumbnail, 6 QA stills, R6 motion/movement/lipsync/cinematography/facing/readability/VFX boards, Forma sheets (`kr_novel`, `magic_arsenal`, `vfx_library`), `in_this_town_6_archetypes_chart.jpg`, `rea_video_23_refs_forensics_chart.jpg` |
| `assets/guidelines/ep28/*.jpg` | **4 Ep28 JPEGs** | `ep28_3d_assets_and_sets_qa.jpg`, `ep28_cinetic_fight_domain_guideline_*.jpg`, `ep28_jjk_cast_guideline_*.jpg`, `ep28_jjk_weapons_assets_guideline_*.jpg` |

*(Total visual guideline boards: **26 `.jpg` files**.)*

---

### 2.7 `examples/` Map (3 Complete Reference Episodes)

| Directory | Format / Benchmark | Files Included |
|---|---|---|
| `examples/ep26_one_million_mortal_swings/` | `1920×1080` (`16:9`), `24 fps`, `467.25 s`, `64` beats, `11,214` fr, `-14.0 LUFS` / `-1.8 dBFS`, `758.34 MB` | `README.md` *(source code lives in `studio/townvid/episodes/026/`)* |
| `examples/ep27_sky_eagle_town/` | `1080×1920` (`9:16`), `30 fps`, `129.133 s` (`2.15 min`), `36` baked segs / `3,874` fr, `bright_blox_simulator`, `-14.0 LUFS` / `-1.6 dBFS`, `239.28 MB`, **`PASS=12 WARN=0 FAIL=0`** | `apply_transitions_ep27.py`, `bake_and_check_ep27.py`, `build_ep27.py`, `build_voice_ep27.py`, `ep_config.py`, `script.md`, `script.txt`, `music_credits.md`, `music_sections.json`, `polish_report.json`, `qc_report.json`, `contact_sheet.jpg` |
| `examples/ep28_the_zero_energy_vessel/` | `1920×1080` (`16:9`), `24 fps`, `408.485 s` (`6.8 min`), `61` baked segs, `kr_longform_sakuga` + JJK + Cinetic v3, `-14.0 LUFS` / `-1.7 dBFS`, `663.71 MB`, **`PASS=12 WARN=0 FAIL=0`** | `build_ep28.py`, `cinetic_beats.json`, `cinetic_post_ep28.py`, `cinetic_review_ep28.py`, `cinetic_review.json`, `ep_config.py`, `frame_twitch_report.json`, `polish_report.json`, `qc_report.json`, `script.txt`, `verify_frames_ep28.py`, `ep28_all_60_scenes_proof_{1,2}.jpg`, `ep28_contact_sheet.jpg`, `ep28_frame_by_frame_motion_proof.jpg`, `ep28_thumbnail.jpg` |

---

## 3. External GitHub Repositories & Asset Vaults (Verified URLs Only)

Every URL below was verified inside `references/20_external_references_repos_and_assets.md`, `references/24_rea_video_deep_forensics_23_refs.md`, `references/18_licensing.md`, or `assets/models_3d/cc0_jjk/LICENSES.md`.

| Category | Resource | Verified URL / Reference | License | Role |
|---|---|---|---|---|
| **Base 3D Engine** | `CocajolaOffical/town-story-engine` (commit `709befb`) | https://github.com/CocajolaOffical/town-story-engine | MIT | Upstream R6 Blender story engine cloned by `setup_studio.sh` |
| **3D Renderer** | Blender `4.0.2` (Linux x64) | https://download.blender.org/release/Blender4.0/blender-4.0.2-linux-x64.tar.xz | GPL | Pinned headless `BLENDER_EEVEE` renderer |
| **Video Forensics** | `JuneYaooo/rea-video` | https://github.com/JuneYaooo/rea-video | Open Source | Neural stem separation, `BandIt v2` SFX, `SenseVoice` wps & `RapidOCR` analysis |
| **Post Rules** | `Leonxlnx/cinetic` *(referenced by repo slug in `cinetic_post_ep28.py`; verify URL manually before cloning)* | *(repo slug: `Leonxlnx/cinetic`)* | — | Source of Ep28 zero-drift cinematography/review rules |
| **Optional Prop Gen** | `wrong-nebula/forma` (`sculta`) | https://github.com/wrong-nebula/forma | GPL-3.0 | Optional external prop exporter (not vendored; 102 `.glb`s already bundled!) |
| **Shorts Engine** | Remotion `4.0.484` *(referenced in `studio/tools/finalize_ep26_shorts.py`)* | *(npm package: `remotion`)* | — | Vertical `1080×1920` Shorts cliffhanger card renderer |
| **TTS — Primary** | Qwen3-TTS (`Qwen/Qwen3-TTS-12Hz-1.7B-Base`) | https://huggingface.co/collections/Qwen/qwen3-tts-67930799a1b66c5f7b0a5e96 | Apache 2.0 | Zero-shot multi-role cloning (`fp16`, `sdpa`) in `local_gpu_voice.py` |
| **TTS — Primary Alt** | Chatterbox TTS 500M (Resemble AI) | https://github.com/resemble-ai/chatterbox | MIT | Ep26 benchmark zero-shot cloning (`0.972` mean ASR) |
| **TTS — Fast CPU** | Kokoro-82M / `kokoro` | https://huggingface.co/hexgrad/Kokoro-82M & https://github.com/hexgrad/kokoro | Apache 2.0 | Offline CPU narrator (`~20 s/ep`) |
| **TTS — Seed Prompts** | `edge-tts` | https://github.com/rany2/edge-tts | GPL-3.0 | Free online neural role seed prompts |
| **TTS — Alt Clone** | F5-TTS | https://github.com/SWivid/F5-TTS | MIT | Alternate open-source voice cloning |
| **TTS — Paid Opt.** | ElevenLabs / OpenAI TTS | https://elevenlabs.io/ & https://platform.openai.com/docs/guides/text-to-speech | Paid API | Optional drop-in voice APIs |
| **ASR & Align** | `faster-whisper` | https://github.com/SYSTRAN/faster-whisper | MIT | In-loop ASR verification (`>= 0.88–0.90` similarity) |
| **ASR & Align** | PocketSphinx | https://github.com/cmusphinx/pocketsphinx | BSD-like | Forced word-boundary alignment to `timings.json` |
| **Media Engine** | FFmpeg / ffprobe | https://ffmpeg.org/ | LGPL / GPL | `libx264 High@L4.1`, Lanczos, `-14.0 LUFS` loudnorm, ASS subs |
| **CC0 3D Packs** | Khronos `glTF-Sample-Assets` (`Lantern.glb`) | https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Lantern | CC0-1.0 | Already bundled in `assets/models_3d/cc0_jjk/` |
| **CC0 3D + Audio** | Kenney Kits & Audio | https://kenney.nl/assets | CC0-1.0 | Castle Kit, Holiday Kit, Impact/RPG/UI SFX |
| **CC0 3D Packs** | KayKit 3D Packs (Kay Lousberg) | https://kaylousberg.itch.io | CC0-1.0 | Dungeon, Medieval, Halloween, Adventurers & Skeletons packs |
| **CC0 Music** | OpenGameArt.org (50+ verified tracks) | Full URL table in `references/20_external_references_repos_and_assets.md` | CC0-1.0 | Action/magic, combat, drama, romance & winter music beds |
| **SFX (`"Huss!"`)** | Free Sounds Library — *Huss Huss Huss* | https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/ | CC BY 4.0 | Mandatory cold-open SFX (credit in `music_credits.md`) |
| **SFX Foley** | BigSoundBank (Joseph Sardin) | https://bigsoundbank.com/ | Royalty-Free | Commercial mix OK; never redistribute standalone raw files |
| **R6 Spec / Donors** | Roblox Avatar Docs & Catalog | https://create.roblox.com/docs/characters/appearance & https://www.roblox.com/catalog | Spec / Catalog | R6 offsets & donor accessory geometry |
| **Legacy Cloud GPU** | `google-colab-cli` & `runpodctl` | https://pypi.org/project/google-colab-cli/ & https://github.com/runpod/runpodctl | Open Source | Optional cloud fallback when no local GPU is available |

---

## 4. What Is Intentionally NOT in GitHub & How to Reconstruct Locally

| Excluded Item | Reason Excluded | How to Reconstruct Locally |
|---|---|---|
| **Third-party reference `.mp4` videos & frames** (`IN THIS TOWN REFERENCE VID` corpus) | Copyright safety & repo size (`638+ MB`) | Never commit third-party media. All aggregated telemetry is already preserved in `references/22_*.md` and `references/24_*.md`. |
| **Rendered episode `.mp4`, raw PNGs, `.wav`, `voice_cache/`, `segs_cpu/`** | Multi-GB binary artifacts | Regenerate locally with `local_gpu_voice.py`, `prebake.py`, `local_gpu_render.py`, and `master.py`. |
| **API Keys & OAuth Secrets** (`$ELEVENLABS_API_KEY`, `$RUNPOD_API_KEY`, `$COLAB_OAUTH_*`) | Security | Export only in your local shell environment or `.env` (gitignored). Local GPU + `qwen3`/`chatterbox`/`kokoro` need **zero** API keys. |
| **`fantasy_cc0/`** (`~220 MB` in `FVS/town-story-engine/assets/`) | Large third-party CC0 binary pack | Copy from your local `faceless-video-studio` clone, or download Kenney Castle Kit (`https://kenney.nl/assets`) + KayKit Dungeon/Medieval/Halloween/Adventurers/Skeletons (`https://kaylousberg.itch.io`). |
| **`kenney_holiday/`** (`~16 MB` in `FVS`) | Large CC0 binary pack | Copy from `FVS` or download Kenney Holiday Kit (`https://kenney.nl/assets`). |
| **`avatars/` (`~114 MB`) & `avatars_classic/` (`~178 MB`)** | Large R6 avatar caches | Copy from `FVS` or rebuild via `build_kr_avatars.py`, `build_jjk_avatars.py`, and `build_magic_avatars.py`. |
| **`sfx/` (`~60 MB`) & `huss_cc_0..2.wav`** | Large WAVs & CC BY redistribution hygiene | Run `build_kr_sfx.py`, `build_jjk_sfx.py`, `build_eagle_sfx.py`, `build_magic_sfx.py`, `build_xmas_sfx.py`; download CC BY 4.0 *Huss Huss Huss* from Free Sounds Library and slice with `studio/colab/huss_cut.py`. |
| **`~/music_cc0/`** (`action_magic/`, core, `romance/`, `christmas/`) | Multi-hundred-MB MP3/OGG library | Download verified CC0 tracks listed in `references/20_external_references_repos_and_assets.md` (Section 4) into `~/music_cc0/`. |
| **`fonts/Montserrat-ExtraBold.ttf`** | Font binary | Download Google Fonts `Montserrat-ExtraBold.ttf` into `$ITW_STUDIO/fonts/` (required by `master.py` ASS styling & thumbnails). |
| **`models/` (`~8.9 MB`), `textures/` (`~8.3 MB`), `anims/` (`~8.4 MB`)** | Local engine caches | Supplied/cached in `FVS/town-story-engine/assets/` or generated by engine/asset scripts. |
| **9 Legacy FVS-only sets** (`dining_room`, `doctor_office`, `map_room`, `maze_*`, `playground`) | Pre-Ep26 legacy sets not used by modern presets | Copy from `faceless-video-studio/town-story-engine/bounce/render/setlib/` only if revisiting old episodes. |
| **Kokoro / Qwen3 / Chatterbox / Faster-Whisper model weights** | Multi-GB HuggingFace caches | Auto-downloaded on first run into `~/.cache/huggingface/` or `~/.cache/kokoro/`. |

---

# Part 2 — Local GPU Workstation Setup

> **Goal:** Get a fresh local workstation (Linux, Windows 11 + WSL2, Native Windows, or macOS Apple Silicon) running **Blender 4.0.2 EEVEE**, **CUDA PyTorch**, **local TTS/ASR (`qwen3` / `chatterbox` / `kokoro` / `faster-whisper`)**, **`rea-video[ocr,asr]`**, **FFmpeg**, and **Node.js/Remotion** with zero cloud GPU dependencies.
> **Verified Against:** `scripts/setup_studio.sh`, `scripts/check_env.py`, `studio/townvid/shared/local_gpu_render.py`, `studio/townvid/shared/local_gpu_voice.py`, and `studio/engine_overlay/town-story-engine/bounce/render/{blender_render.py,blender_vfx.py,proplib.py,sets.py}`.

---

## 1. OS-by-OS Step-by-Step Setup Guides

### 1.1 Linux — Ubuntu 22.04 / 24.04 (Recommended Native Path)

```bash
# 1. Verify NVIDIA driver & CUDA compatibility
nvidia-smi

# 2. Install system packages (Python 3.12/3.11 venv, FFmpeg with libx264+libass, headless GL/EGL libs, build tools)
sudo apt-get update && sudo apt-get install -y \
  git curl rsync xz-utils unzip build-essential pkg-config \
  python3 python3-venv python3-pip python3-dev \
  ffmpeg \
  libgl1 libegl1 libgles2 libglvnd0 libglib2.0-0 libsm6 libxext6 libxrender1 \
  libxi6 libxkbcommon0 libxfixes3 libxxf86vm1 libdbus-1-3 \
  xvfb libasound2t64 || sudo apt-get install -y libasound2

# 3. Clone In-This-World-Skill & run one-shot bootstrap
git clone https://github.com/hgtproductions1-sys/In-This-World-Skill.git ~/In-This-World-Skill
cd ~/In-This-World-Skill
bash scripts/setup_studio.sh --local-gpu --bootstrap-assets

# 4. Install CUDA PyTorch + Qwen3-TTS (see Section 3 for optional Chatterbox / Kokoro / rea-video)
"$HOME/itw-studio/.venv/bin/pip" install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
"$HOME/itw-studio/.venv/bin/pip" install qwen-tts transformers accelerate

# 5. Export environment variables (append to ~/.bashrc)
cat >> ~/.bashrc <<'EOF'
export ITW_STUDIO="$HOME/itw-studio"
export ITW_OUT_DIR="$HOME/itw_out"
export TSE_DIR="$ITW_STUDIO/town-story-engine"
export BLENDER_BIN="$ITW_STUDIO/blender-4.0.2-linux-x64/blender"
EOF
source ~/.bashrc

# 6. Verify
"$ITW_STUDIO/.venv/bin/python" scripts/check_env.py
```

#### Arch Linux Equivalent (System Packages)

```bash
sudo pacman -S --needed \
  git curl rsync xz unzip base-devel \
  python python-pip python-virtualenv \
  ffmpeg \
  mesa libglvnd libxi libxkbcommon libxfixes libxxf86vm libsm libxext libxrender \
  xorg-server-xvfb alsa-lib \
  nvidia-utils

# Then run steps 3–6 from Ubuntu above unchanged.
```

> **Arch tip:** Do NOT install system `blender` (`4.2+` / `4.3+`) for this pipeline — let `setup_studio.sh` download the pinned **Blender `4.0.2`** tarball into `$ITW_STUDIO/blender-4.0.2-linux-x64/`.

---

### 1.2 Windows 11 + WSL2 Ubuntu (Recommended for Windows Users)

WSL2 gives you native Linux headless EGL/CUDA speed, clean `bash` scripts, and full compatibility with `setup_studio.sh` and `local_gpu_render.py`.

```powershell
# Run in Administrator PowerShell (once):
wsl --install -d Ubuntu-24.04
wsl --update
# Reboot if prompted, and ensure you have the latest Windows NVIDIA Game Ready / Studio driver installed on Windows
# (do NOT install a separate Linux display driver inside WSL2!).
```

Inside your **Ubuntu-24.04 WSL2** terminal:

```bash
# 1. Confirm Windows GPU passthrough & WSLg
nvidia-smi
ls -la /usr/lib/wsl/lib/libcuda.so* /dev/dxg

# 2. Follow Ubuntu steps 2–6 above EXACTLY!
#    CRITICAL FILESYSTEM PERFORMANCE WARNING:
#    Keep BOTH ~/In-This-World-Skill AND ~/itw-studio INSIDE the WSL2 Linux filesystem ($HOME),
#    NEVER under /mnt/c/ — /mnt/c/ 9P I/O is 5–20x slower for thousands of PNG frames and bake.json reads!

# 3. Optional: add /usr/lib/wsl/lib to LD_LIBRARY_PATH if CUDA libs aren't resolved automatically
echo 'export LD_LIBRARY_PATH="/usr/lib/wsl/lib:${LD_LIBRARY_PATH:-}"' >> ~/.bashrc
source ~/.bashrc
```

---

### 1.3 Native Windows (PowerShell, No WSL2)

If you prefer native Windows without WSL2:

```powershell
# 1. Install Git, Python 3.12, FFmpeg, Node.js LTS, and uv via winget
winget install -e --id Git.Git
winget install -e --id Python.Python.3.12
winget install -e --id Gyan.FFmpeg
winget install -e --id OpenJS.NodeJS.LTS
winget install -e --id astral-sh.uv

# 2. Download & extract Blender 4.0.2 Windows x64 zip (DO NOT use 4.2+!)
#    URL: https://download.blender.org/release/Blender4.0/blender-4.0.2-windows-x64.zip
New-Item -ItemType Directory -Force "$HOME\itw-studio" | Out-Null
Invoke-WebRequest `
  -Uri "https://download.blender.org/release/Blender4.0/blender-4.0.2-windows-x64.zip" `
  -OutFile "$env:TEMP\blender-4.0.2-windows-x64.zip"
Expand-Archive "$env:TEMP\blender-4.0.2-windows-x64.zip" -DestinationPath "$HOME\itw-studio" -Force

# 3. Clone both repos
git clone https://github.com/hgtproductions1-sys/In-This-World-Skill.git "$HOME\In-This-World-Skill"
git clone https://github.com/CocajolaOffical/town-story-engine.git "$HOME\itw-studio\town-story-engine"
git -C "$HOME\itw-studio\town-story-engine" checkout 709befb

# 4. Apply overlay + studio code + GLB vaults
Copy-Item -Recurse -Force "$HOME\In-This-World-Skill\studio\engine_overlay\town-story-engine\*" "$HOME\itw-studio\town-story-engine\"
Copy-Item -Recurse -Force "$HOME\In-This-World-Skill\studio\townvid" "$HOME\itw-studio\townvid"
Copy-Item -Recurse -Force "$HOME\In-This-World-Skill\studio\tools" "$HOME\itw-studio\tools"
Copy-Item -Recurse -Force "$HOME\In-This-World-Skill\studio\colab" "$HOME\itw-studio\colab"
New-Item -ItemType Directory -Force "$HOME\itw-studio\town-story-engine\assets\forma" | Out-Null
Copy-Item -Force "$HOME\In-This-World-Skill\assets\models_3d\forma\*.glb" "$HOME\itw-studio\town-story-engine\assets\forma\"
New-Item -ItemType Directory -Force "$HOME\itw-studio\town-story-engine\assets\cc0_jjk" | Out-Null
Copy-Item -Force "$HOME\In-This-World-Skill\assets\models_3d\cc0_jjk\*" "$HOME\itw-studio\town-story-engine\assets\cc0_jjk\"

# 5. Create venv & install core + CUDA PyTorch + Qwen3-TTS
python -m venv "$HOME\itw-studio\.venv"
& "$HOME\itw-studio\.venv\Scripts\python.exe" -m pip install --upgrade pip
& "$HOME\itw-studio\.venv\Scripts\pip.exe" install `
  numpy scipy pillow opencv-python-headless soundfile `
  pocketsphinx edge-tts faster-whisper librosa
& "$HOME\itw-studio\.venv\Scripts\pip.exe" install `
  torch torchaudio --index-url https://download.pytorch.org/whl/cu121
& "$HOME\itw-studio\.venv\Scripts\pip.exe" install qwen-tts transformers accelerate

# 6. Set environment variables for current session (use [Environment]::SetEnvironmentVariable for permanent)
$env:ITW_STUDIO  = "$HOME\itw-studio"
$env:ITW_OUT_DIR = "$HOME\itw_out"
$env:TSE_DIR     = "$HOME\itw-studio\town-story-engine"
$env:BLENDER_BIN = "$HOME\itw-studio\blender-4.0.2-windows-x64\blender.exe"

# 7. Check environment
& "$HOME\itw-studio\.venv\Scripts\python.exe" "$HOME\In-This-World-Skill\scripts\check_env.py"
```

> **Windows Blender note:** `local_gpu_render.py` automatically skips Linux `__EGL_VENDOR_LIBRARY_FILENAMES` and `LD_LIBRARY_PATH` overrides when `platform.system() != "Linux"`. Headless `blender.exe --background` uses Windows' native GPU driver/OpenGL context directly.

---

### 1.4 macOS (Apple Silicon — Metal/MPS Fallback)

Apple Silicon Macs do **not** support CUDA. Use this path for scripting, `prebake.py`, `planlib`, `audit_ep26.py`, `polish_and_audit.py`, `kokoro`/`edge` TTS, smoke renders, and mastering (`master.py`), or short EEVEE renders via Metal/OpenGL fallback:

```bash
# 1. Install Homebrew prerequisites
brew install git ffmpeg rsync python@3.12 node

# 2. Download Blender 4.0.2 macOS ARM64 dmg manually from:
#    https://download.blender.org/release/Blender4.0/blender-4.0.2-macos-arm64.dmg
#    Drag Blender.app -> /Applications/Blender.app

# 3. Bootstrap studio (skip Linux Blender tarball download!)
git clone https://github.com/hgtproductions1-sys/In-This-World-Skill.git ~/In-This-World-Skill
cd ~/In-This-World-Skill
bash scripts/setup_studio.sh --skip-blender --bootstrap-assets

# 4. Install CPU/MPS-compatible Python packages (PyTorch MPS is built into standard macOS arm64 wheel)
"$HOME/itw-studio/.venv/bin/pip" install torch torchaudio

# 5. Export env vars (append to ~/.zshrc)
export ITW_STUDIO="$HOME/itw-studio"
export ITW_OUT_DIR="$HOME/itw_out"
export TSE_DIR="$ITW_STUDIO/town-story-engine"
export BLENDER_BIN="/Applications/Blender.app/Contents/MacOS/Blender"

# 6. Verify
"$ITW_STUDIO/.venv/bin/python" scripts/check_env.py
```

**macOS Caveats:**
- **No CUDA:** `faster-whisper` runs on CPU (`compute_type="int8"` via `CTranslate2`); `onnxruntime-gpu` is unavailable (use CPU `onnxruntime`).
- **TTS:** Prefer `--engine kokoro` (fast offline CPU) or `--engine edge` / `elevenlabs`. `qwen3` on `--device mps` can be attempted in `float16`/`float32`, but expect slower throughput than RTX CUDA.
- **Blender 4.0.2 EEVEE:** Runs over OpenGL/Metal compatibility layer (deprecated OpenGL on macOS still renders Blender 4.0.2 EEVEE in most cases, slower than Linux EGL/RTX). If headless EEVEE fails, pass `--cpu` or render final plates on a Linux/Windows GPU box.

---

## 2. Why Blender `4.0.2` Is Pinned (Do Not Upgrade to `4.2+`)

Every render script in `studio/engine_overlay/town-story-engine/bounce/render/` is authored specifically for the **Blender `4.0.x` API**. Upgrading to Blender `4.2+` (or `4.3+` / `5.x`) breaks or silently degrades renders in five concrete ways verified directly in our codebase:

| Subsystem | Blender `4.0.2` (Pinned & Tested) | Blender `4.2+` Breaking Change | Exact File(s) Affected |
|---|---|---|---|
| **Render Engine ID** | `scene.render.engine = "BLENDER_EEVEE"` | Renamed/replaced by `"BLENDER_EEVEE_NEXT"` (different GI/shadow/DOF pipeline) | `blender_render.py:60` |
| **Bloom Controls** | Built-in `ee.use_bloom = True`, `bloom_threshold = 1.18`, `bloom_intensity = 0.044`, `bloom_radius = 5.6`, `bloom_knee = 0.5`, `bloom_clamp = 2.2` | Legacy EEVEE Bloom properties removed (replaced by compositor Glare node) — silently swallowed by `try/except`, killing anime glow | `blender_render.py:75-76` |
| **Shadow & Material API** | `ee.shadow_cube_size` / `ee.shadow_cascade_size = "1024"`, `ee.use_gtao`, `mat.shadow_method = "NONE"`, `mat.blend_method = "BLEND"` | Removed/changed in EEVEE Next (`raytraced` shadows, different transparency/shadow flags) — breaks translucent VFX shadow suppression | `blender_render.py:71-73, 102-103`, `blender_vfx.py:9, 39` |
| **`Principled BSDF` Sockets** | Uses Blender 4.0 socket names: `"Specular IOR Level"`, `"Emission Color"`, `"Emission Strength"` *(note: 3.x used `"Specular"` & `"Emission"`!)* | 4.0 is the exact match for these socket lookups (`es.default_value > 0.05` glow guard!) | `sets.py:408, 412-413, 586, 623, 677`, `proplib.py:742-746` |
| **glTF Importer Operator** | `bpy.ops.import_scene.gltf(filepath=...)` | Older/newer API differences require fallback guard to `bpy.ops.wm.gltf_import(filepath=...)` | `proplib.py:675-678` *(guarded, tested on 4.0.2)* |
| **Persistent Cache & Actions** | `scene.render.use_persistent_data = True` & classic `ad.action.fcurves` | Blender 5 introduces layered actions (fallback stub in `blender_render.py:1206-1216`, untested on 5.x) | `blender_render.py:1196-1219` |

**Quick version check:**
```bash
"$BLENDER_BIN" --version   # Must print: Blender 4.0.2
```

---

## 3. CUDA PyTorch, TTS, ASR, `rea-video[ocr,asr]`, FFmpeg & Remotion

Run all installs inside `$ITW_STUDIO/.venv` so dependencies stay isolated from system Python.

### 3.1 Compatible CUDA PyTorch (`torch` + `torchaudio`)

```bash
PY="$ITW_STUDIO/.venv/bin/python"
PIP="$ITW_STUDIO/.venv/bin/pip"

# CUDA 12.1 wheels (works with NVIDIA driver >= 530 on RTX 20/30/40 series & T4)
# For RTX 50-series (Blackwell, sm_120) use cu128 index URL if required by your driver.
"$PIP" install --upgrade pip
"$PIP" install torch torchaudio --index-url https://download.pytorch.org/whl/cu121

# Verify CUDA + GPU visibility
"$PY" -c "import torch; print('torch:', torch.__version__, 'cuda:', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'NONE')"
```

### 3.2 Voice Synthesis Backends (`local_gpu_voice.py`)

Install only the engine(s) you need — `local_gpu_voice.py` uses **lazy imports** so missing optional engines never break `--help` or other engines:

```bash
# Primary recommended local GPU clone engine (Ep28 benchmark: Qwen/Qwen3-TTS-12Hz-1.7B-Base)
# Loaded with dtype=torch.float16, attn_implementation="sdpa" — Turing/RTX-safe, NO flash_attention_2 needed!
"$PIP" install qwen-tts transformers accelerate soundfile scipy librosa

# Alternative MIT zero-shot clone engine (Ep26 benchmark: Chatterbox 500M)
"$PIP" install chatterbox-tts

# Fast offline CPU fallback (Kokoro-82M)
"$PIP" install kokoro-onnx soundfile
# (On first run kokoro_voice.py expects ~/.cache/kokoro/kokoro-v1.0.onnx + voices-v1.0.bin)

# Free online seed prompts + mandatory ASR & alignment tools (already installed by setup_studio.sh)
"$PIP" install edge-tts faster-whisper pocketsphinx
```

> **Note on `faster-whisper` + PyAV:** `build_voice_ep28_colab.py` passes **16 kHz `float32` NumPy arrays** directly to `asr.transcribe(...)` to avoid a PyAV `decode_audio` `metadata_errors` bug. `local_gpu_voice.py` preserves that clean NumPy path.
> **Note on `sdpa` vs `flash_attention_2`:** `flash_attention_2` often fails to compile on consumer Windows/WSL2/Turing (`sm_75`) GPUs. Both `build_voice_ep28_colab.py` and `local_gpu_voice.py` deliberately pin `attn_implementation="sdpa"` and `dtype=torch.float16`.

### 3.3 Local `rea-video[ocr,asr]` Forensics (Optional — For Analyzing New Reference Clips)

Install `rea-video` in a **separate virtualenv** (`~/rea-venv`) so its ONNX/OpenCV pins never collide with `$ITW_STUDIO/.venv`:

```bash
python3 -m venv ~/rea-venv
~/rea-venv/bin/pip install --upgrade pip
~/rea-venv/bin/pip install "rea-video[ocr,asr]"

# FIX 1: Ensure GPU acceleration via onnxruntime-gpu (remove CPU-only onnxruntime first!)
~/rea-venv/bin/pip uninstall -y onnxruntime
~/rea-venv/bin/pip install onnxruntime-gpu

# FIX 2: Resolve OpenCV GUI vs headless conflict (duplicate cv2 wheels break Qt/headless servers)
~/rea-venv/bin/pip uninstall -y opencv-python opencv-contrib-python
~/rea-venv/bin/pip install opencv-python-headless

# Verify CUDAExecutionProvider is active
~/rea-venv/bin/python -c "import onnxruntime as ort; print(ort.get_available_providers())"
```

### 3.4 FFmpeg (`libx264`, `libass`, `loudnorm`, Optional `nvenc`)

Verify your `ffmpeg` build supports every codec/filter required by `master.py`:

```bash
ffmpeg -hide_banner -encoders | grep -E "libx264|h264_nvenc|aac"
ffmpeg -hide_banner -filters  | grep -E "loudnorm|ass|subtitles|scale"
```

Expected:
- `libx264` *(required for broadcast `H.264 High@L4.1 yuv420p` masters)*
- `aac` *(required for `320 kbps` audio)*
- `loudnorm` *(required for two-pass `-14.0 LUFS` / `<= -1.0 dBFS`)*
- `ass` / `subtitles` *(required for `goopie_pop`, `aura_white_pop`, `kiko_cinema`, `poetic_glow`, `classic`, and `TIME_CARDS`)*
- `h264_nvenc` *(optional — speeds up preview encodes; keep `libx264` for final archival masters)*

### 3.5 Node.js + Remotion `4.0.484` (For `9:16` Cliffhanger Shorts Only)

Needed only when running `studio/tools/{prepare,finalize,upload}_ep26_shorts.py` to wrap `16:9` episodes into vertical `1080×1920 @ 24fps` Shorts:

```bash
# Ubuntu (NodeSource 22 LTS) — skip if node >= 20 already installed
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt-get install -y nodejs

node --version && npm --version
# Inside your Remotion shorts project directory:
npm install remotion@4.0.484 @remotion/cli@4.0.484
```

---

## 4. One-Shot Studio Bootstrap & `check_env.py` Reference

### 4.1 Running `setup_studio.sh`

```bash
# Standard local-GPU bootstrap (clones upstream @ 709befb, applies overlay, syncs studio + 102 Forma GLBs + cc0_jjk, creates .venv, downloads Blender 4.0.2)
bash scripts/setup_studio.sh --local-gpu --bootstrap-assets

# Supported flags:
#   --local-gpu          Prints GPU diagnostics (nvidia-smi), installs faster-whisper/soundfile/scipy, prints CUDA torch/qwen-tts commands
#   --bootstrap-assets   Copies assets/models_3d/forma/*.glb -> $TSE_DIR/assets/forma/ and assets/models_3d/cc0_jjk/* -> $TSE_DIR/assets/cc0_jjk/
#   --force              Overwrite existing GLB files during asset bootstrap
#   --skip-blender       Skip Linux Blender 4.0.2 download (use on macOS / preinstalled BLENDER_BIN)
#   --skip-venv          Skip virtualenv creation & pip installs
#   --with-colab         Optional legacy google-colab-cli install via uv
```

### 4.2 Verifying With `check_env.py`

```bash
ITW_STUDIO="$HOME/itw-studio" "$HOME/itw-studio/.venv/bin/python" scripts/check_env.py
# Machine-readable output:
ITW_STUDIO="$HOME/itw-studio" "$HOME/itw-studio/.venv/bin/python" scripts/check_env.py --json
```

### 4.3 Every `check_env.py` Check Explained & How to Fix

| Check Name | Level | What It Verifies | Fix If Not `OK` |
|---|---|---|---|
| `python` | `FAIL` | Python `>= 3.10` | Activate `$ITW_STUDIO/.venv` or install Python 3.12 |
| `ffmpeg` | `FAIL` | `ffmpeg` binary on `PATH` | `sudo apt install ffmpeg` / `winget install Gyan.FFmpeg` / `brew install ffmpeg` |
| `ffprobe` | `FAIL` | `ffprobe` binary on `PATH` | Bundled with `ffmpeg` |
| `blender_4.0` | `WARN` | `BLENDER_BIN` or `$ITW_STUDIO/blender-4.0.2-linux-x64/blender` reports `4.0.` | Re-run `setup_studio.sh` (without `--skip-blender`) or set `BLENDER_BIN` to Blender `4.0.2` |
| `python_deps` | `FAIL` | `numpy`, `scipy`, `PIL`, `cv2`, `soundfile`, `pocketsphinx`, `edge_tts`, `faster_whisper`, `librosa` | Run `$ITW_STUDIO/.venv/bin/pip install ...` (or re-run `setup_studio.sh` without `--skip-venv`) |
| `studio_layout` | `WARN` | `blender_vfx.py`, `sakuga_combat.py`, `r6_alive.py`, `master.py`, `planlib.py`, `colab_blender.py`, `make_episode_scripts.py` | Re-run `bash scripts/setup_studio.sh` to sync overlay & `studio/` |
| `out_dir` | `WARN` | `$ITW_OUT_DIR` exists | `mkdir -p "$ITW_OUT_DIR"` |
| `cc0_fantasy_kits` | `WARN` | `$TSE_DIR/assets/fantasy_cc0/` exists | Copy from `faceless-video-studio` or download Kenney/KayKit CC0 packs (`references/20_*.md`) |
| `forma_glb_vault` | `WARN` | Counts `.glb` files in `$TSE_DIR/assets/forma/` (target: `102`) & checks `$TSE_DIR/assets/cc0_jjk/` | Run `bash scripts/setup_studio.sh --bootstrap-assets` (add `--force` to refresh) |
| `face_decals` | `WARN` | `$TSE_DIR/assets/generated/faces/determined_talk_a.png` exists | Run `python3 "$TSE_DIR/tools/build_expressive_faces.py"` |
| `huss_cc_sfx` | `WARN` | `$TSE_DIR/assets/sfx/huss_cc_0.wav` exists | Download CC BY 4.0 *Huss Huss Huss* WAV from Free Sounds Library & slice via `colab/huss_cut.py` |
| `music_cc0` | `WARN` | `~/music_cc0` exists | Download verified OpenGameArt CC0 tracks (`references/20_*.md` Section 4) into `~/music_cc0/` |
| `local_gpu_runners` | `WARN` | `local_gpu_render.py` & `local_gpu_voice.py` exist & parse cleanly | Re-run `setup_studio.sh` (or pull latest `In-This-World-Skill` & re-sync `studio/townvid/shared/`) |
| `torch_cuda` | `WARN` | `torch` importable + `torch.cuda.is_available()` + GPU name & VRAM GB | Install CUDA wheel: `pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121` |
| `gpu_backend` | `WARN` | Detects `nvidia-smi`, optional `colab` CLI, or `RUNPOD_API_KEY` | Install NVIDIA drivers (`nvidia-smi` working) for local GPU |

*(Only `FAIL` checks exit non-zero; `WARN` checks flag missing optional packs or GPU readiness so CPU/smoke setups stay clean.)*

---

## 5. Local GPU VRAM & Worker Scaling Matrix

> **Note:** Render throughput and runtime figures below are **planning estimates** calibrated against the verified Ep26 v5 Colab T4 (`16 GB` VRAM, 3 workers, `1280×720`, `samples=4`, `11,214` frames) benchmark. Actual wall-clock time varies by GPU architecture (Turing vs Ampere vs Ada), CPU decode speed, scene prop density, and NVMe vs HDD I/O.

| GPU VRAM Tier | Example GPUs | `--workers` | Recommended `--res` | `--samples` | TTS Engine (`local_gpu_voice.py`) | `rea-video` Batching | Estimated Speed *(7-min / ~10k fr)* |
|---|---|---:|---|---:|---|---|---|
| **CPU-only fallback** | No NVIDIA GPU / Mac M-series | `1–2` (`--cpu`) | `960×540` *(smoke)* | `2` | `kokoro` (CPU) or `edge` | CPU `onnxruntime`, `1` video at a time | *Est.* ~6–14 h full *(use for `--smoke` only!)* |
| **6 GB VRAM** | RTX 2060 / GTX 1660 Ti / RTX 3050 | `1` | `1280×720` (`720×1280`) | `4` | `qwen3` `fp16` *(tight; close Blender first!)* or `kokoro`/`edge` | `1` stem/video sequential; ASR `base.en` `int8` CPU | *Est.* ~45–75 min |
| **8 GB VRAM** | RTX 3060 Ti / RTX 3070 / RTX 4060 | `1–2` | `1280×720` (`720×1280`) | `4` | `qwen3` (`sdpa`, `fp16`) or `chatterbox` | `1` video at a time; GPU `onnxruntime-gpu` | *Est.* ~25–45 min |
| **12 GB VRAM** | RTX 3060 12G / RTX 4070 / 4070 Super | `2–3` | `1280×720` (`720×1280`) | `4` *(or `8` lookdev)* | `qwen3` (1.7B) or `chatterbox` | `1–2` videos sequential | *Est.* ~15–28 min |
| **16 GB VRAM** | RTX 4080 / T4 / L4 / A4000 | `3` *(matches T4)* | `1280×720` (`1080×1920` for 2m) | `4–8` | `qwen3` (1.7B) + `faster-whisper` GPU | Comfortable full neural stack | *Est.* ~12–35 min *(T4 ref: ~25–38 min)* |
| **24+ GB VRAM** | RTX 3090 / RTX 4090 / RTX 5090 / A100 | `4–6` | `1280×720` or native `1920×1080` | `4–16` | `qwen3` (1.7B) or `chatterbox` + `large-v3` ASR | Parallel multi-stem extraction | *Est.* ~5–14 min *(4090 ref: ~5–9 min)* |

> **Golden Rule:** Never run `qwen3` / `chatterbox` **at the same time** as multi-worker Blender rendering on `<= 12 GB` VRAM GPUs — run `local_gpu_voice.py` first, let it exit (freeing VRAM), then run `local_gpu_render.py`.

### 5.1 Headless Rendering Mechanics by OS

| Platform | How Headless Blender Renders | Key Env Vars / Fallback |
|---|---|---|
| **Linux (Ubuntu / Arch)** | Uses **NVIDIA EGL** automatically when `local_gpu_render.py` detects `/usr/share/glvnd/egl_vendor.d/10_nvidia.json` | Conditionally sets `__EGL_VENDOR_LIBRARY_FILENAMES` & prepends `/usr/lib64-nvidia` or `/usr/lib/x86_64-linux-gnu/nvidia` to `LD_LIBRARY_PATH`. If EGL fails (no vendor JSON / headless container), wrap with **`xvfb-run -a`** (`sudo apt install xvfb`). |
| **Windows 11 + WSL2** | Uses **WSLg** + Windows NVIDIA driver (`/dev/dxg`) | `local_gpu_render.py` checks `Path(...).is_file()` before injecting NVIDIA EGL vars. If headless EEVEE fails to create a GL context, confirm `ls /dev/dxg` and try `xvfb-run -a`. |
| **Native Windows** | Runs `blender.exe --background --factory-startup -noaudio` directly against Windows OpenGL/NVIDIA driver | No EGL env vars injected (`platform.system() != "Linux"`). Ensure Windows Graphics Settings pin `blender.exe` to **High Performance (NVIDIA GPU)**. |
| **macOS** | `Blender -b` via macOS OpenGL/Metal compatibility layer | No CUDA/EGL. Use `--cpu` fallback if headless GL context fails. |

### 5.2 Standard Local Render & Voice Invocation Examples

```bash
PY="$ITW_STUDIO/.venv/bin/python"

# 1. Local GPU Voice (Ep28 example, 16:9 sakuga, Qwen3-TTS 1.7B)
"$PY" "$ITW_STUDIO/townvid/shared/local_gpu_voice.py" \
  --ep 028 --archetype kr_longform_sakuga --engine qwen3 \
  --ref-wav ~/voices/narrator_ref.wav --ref-text "Exact transcript of ref wav." \
  --target-wps 3.4 --asr-model base.en --min-sim 0.88

# 2. Smoke + Proof Grid BEFORE full render (always inspect all_scenes_proof.jpg!)
"$PY" "$ITW_STUDIO/townvid/shared/local_gpu_render.py" \
  --ep 028 --res 1280x720 --samples 4 --dof 0 --smoke --proof-grid

# 3. Full Local GPU Render (longest-first by bake.json, per-frame resume) + Join
"$PY" "$ITW_STUDIO/townvid/shared/local_gpu_render.py" \
  --ep 028 --workers 3 --res 1280x720 --samples 4 --blur 0.0 --dof 0 --quality preview --join

# 4. Targeted Pass-2 Re-Render (dark beats or framing tweaks only)
"$PY" "$ITW_STUDIO/townvid/shared/local_gpu_render.py" \
  --ep 028 --segs 23,28,33-35 --workers 2 --dof 0 --join
```

---

## 6. Directory Layout & Environment Variables Reference

### 6.1 Canonical Local Directory Layout

```text
~/In-This-World-Skill/                 (Cloned git repo — keep clean!)
├── SKILL.md, LOCAL_GPU_HANDOFF.md, README.md
├── references/00..25_*.md             (26 stage manuals)
├── assets/models_3d/{forma,cc0_jjk}/  (102 bespoke GLBs + Lantern.glb)
├── assets/guidelines/                 (26 JPEG visual boards)
├── examples/{ep26_*,ep27_*,ep28_*}/
├── scripts/{setup_studio.sh,check_env.py}
├── templates/
└── studio/{engine_overlay,townvid,tools,colab,ep28_jjk}/

$ITW_STUDIO/                           (Default: $HOME/itw-studio — runtime workspace)
├── .venv/                             (Python venv: core + CUDA torch + TTS + ASR)
├── blender-4.0.2-linux-x64/           (Pinned Blender 4.0.2 binary)
├── fonts/Montserrat-ExtraBold.ttf     (ASS subtitle & thumbnail font)
├── town-story-engine/                 ($TSE_DIR — upstream @ 709befb + v5 overlay)
│   ├── assets/{forma,cc0_jjk,fantasy_cc0,avatars,avatars_classic,sfx,generated/faces}/
│   └── bounce/{core,moves,camera,render/setlib,tools,clips/<CLIP>/}/
├── townvid/{shared,tools,episodes}/   (Includes local_gpu_render.py & local_gpu_voice.py)
├── tools/                             (Remotion Shorts tools + colab_blender.py)
└── colab/                             (prebake.py, pregrade.py, shotcheck_all.py, shot_tuner.py, huss_cut.py, ...)

$ITW_OUT_DIR/                          (Default: $HOME/itw_out — final deliverables)
~/music_cc0/                           (OpenGameArt CC0 tracks: action_magic/, core, romance/, christmas/)
~/rea-venv/                            (Optional isolated venv for rea-video[ocr,asr])
```

### 6.2 Complete Environment Variables Reference

| Variable | Default / Example | Used By | Purpose |
|---|---|---|---|
| `ITW_STUDIO` | `$HOME/itw-studio` | `setup_studio.sh`, `check_env.py`, scripts | Root directory of runtime studio installation |
| `ITW_OUT_DIR` | `$HOME/itw_out` | `setup_studio.sh`, `check_env.py`, `master.py` | Output directory for final deliverables |
| `TSE_DIR` | `$ITW_STUDIO/town-story-engine` | `setup_studio.sh`, `local_gpu_render.py` | Path to overlaid `town-story-engine` clone |
| `BLENDER_BIN` | `$ITW_STUDIO/blender-4.0.2-linux-x64/blender` | `check_env.py`, `local_gpu_render.py`, `cpu_render.py` | Exact path to pinned **Blender `4.0.2`** executable |
| `GPU_HQ` | `1` (GPU) / `0` (`--cpu`) | `local_gpu_render.py`, `blender_render.py` | Enables full compositor/grade/PNG fast-compression (`15`) GPU path |
| `CINEMA_HQ` | `1` | `local_gpu_render.py`, `blender_render.py`, `prebake.py` | Enables `FILTER_16` anisotropic filtering & higher world noise detail |
| `PAINTED` | `1` | `local_gpu_render.py`, `blender_render.py` | Selects `assets/avatars/<name>` painted rigs over `avatars_classic/` |
| `CPU_FAST` | unset (`1` for CPU smoke) | `blender_render.py` | Drops to `FILTER_2`, `shadow_cascade_size="1024"`, disables `use_gtao` |
| `BOUNCE_FPS` | `24` (or `ep_config.RENDER_FPS`, e.g. `30` for Ep27) | `local_gpu_render.py`, `prebake.py` | Frame rate for physics bake & Blender render |
| `TSE_ASPECT` | `16:9` or `9:16` | `local_gpu_render.py`, `prebake.py` | Aspect ratio (`1280×720` vs `720×1280` / `1080×1920`) |
| `SEG` | `<int>` | `local_gpu_render.py`, Blender | Current segment index injected per worker process |
| `LP_NUM_THREADS` / `OMP_NUM_THREADS` | `2` (`--cpu`) / `1` (`prebake.py`, `pregrade.py`) | `local_gpu_render.py`, `prebake.py`, `loops.sh` | Prevents CPU thread oversubscription across parallel workers |
| `__EGL_VENDOR_LIBRARY_FILENAMES` | `/usr/share/glvnd/egl_vendor.d/10_nvidia.json` | `local_gpu_render.py` *(Linux, conditional)* | Forces headless Blender EEVEE onto NVIDIA EGL ICD |
| `ELEVENLABS_API_KEY` | *(optional, never commit)* | `local_gpu_voice.py --engine elevenlabs` | Optional hosted TTS API key (not needed for local `qwen3`/`chatterbox`/`kokoro`) |
| `RUNPOD_API_KEY` | *(optional, never commit)* | `check_env.py`, `runpod_render.py` | Optional RunPod cloud fallback API key |

---

# Part 3: Storytelling, Local GPU Voice & 3D Assets

> Every identifier, dict key, function name, constant, file path, and metric in this part is verified directly against the live code in `faceless-video-studio` (`$FVS`) and `In-This-World-Skill` (`$SKILL`). Nothing is invented.

---

## 3.1 4-Pillar Storytelling Architecture

Every *"In This World"* episode—whether a **9:16 2-minute Short** or a **16:9 7-minute Longform**—follows the **4-Pillar Narrative Spine**:

```text
[1. STAKE]  --->  [2. BIG QUESTION]  --->  [3. FAKE-OUT]  --->  [4. RE-HOOK + LOOP/CLIFFHANGER]
  0% - 19%          19% - 42%                42% - 70%            70% - 100%
  Rule + zero       Anomaly / sabotage /     False victory or     Silence drop -> real threat ->
  status + vow      "why is this happening?" premature relief     escalation -> echo shot 1
```

### 3.1.1 Format Templates: 9:16 Short (Ep27) vs 16:9 Longform (Ep28)

| Dimension | 9:16 Portrait Short (Ep27 *Sky-Eagle Town*) | 16:9 Widescreen Longform (Ep28 *The Zero-Energy Vessel*) |
|---|---|---|
| **Script path** | `townvid/episodes/027/script.txt` | `townvid/episodes/028/script.txt` |
| **Word count** | **433 words** (target band: **380–460 words**) | **1,252 words** (target band: **1,250–1,450 words**) |
| **Beat count** | **36 beats** (1 line = 1 beat) | **61 beats** (1 line = 1 beat, `assert len(LINES) == 61`) |
| **Final duration** | **129.133 s** (~2.15 min, `qc_report.json`) | **408.485 s** (~6.81 min, `qc_report.json`) |
| **Render FPS / Res** | `30/1` fps, `1080x1920` | `24/1` fps, `1920x1080` (rendered `1280x720` upscaled) |
| **Caption style** | `goopie_pop` (`433` subtitle chunks) | `classic` (`482` subtitle chunks) |
| **HUD / SFX density** | `18` `HUD_COUNTERS`, `187` total SFX (`33` extra story) | `16` `HUD_COUNTERS`, `234` total SFX (`39` extra story) |
| **Pillar 1 — Stake** | **B00–B06**: 30,000 ft Golden Eagle rule; zero coins = Feather #9 wingtip edge | **B00–B13**: Kyoto barrier rule; `0.0` Cursed Energy Null Vessel; Wasuke's dawn vow; Vance rips crest |
| **Pillar 2 — Big Question** | **B07–B14**: Eagle drops 500 ft; Sterling locks Crown Gate & doubles taxes; *"why is she sinking?"* | **B14–B27**: Midnight vault breach; Ren swallows Finger #1 & cages Ryomen; Satoru freezes 12 spears — *who carved the insider key?* |
| **Pillar 3 — Fake-Out** | **B15–B23**: Sneak past gate; find gold blimp + chained anchor; Milo smashes shackle (`+2,000 FT` false win!) | **B28–B43**: Weeping Torii mission; 3-way combo shatters Mask Bearer; Finger #2 sealed (`2 / 20`, squad cheers — *"Kyoto is safe!"*) |
| **Pillar 4 — Re-Hook** | **B24–B35**: `0.75 s` silence drop → chain was a **BRAKE**! Poacher cages Baby Eaglet → 300 MPH dive → winch saves town | **B44–B59**: `0.85 s` silence drop → Vance's blood-binding crest on bone seam → Malakor ambush → `0.75 s` drop → *Iron Coffin Purgatory* Domain (`30m`) → Null-Vessel immunity → 4-hit Divergent Black-Flash shatters Domain |
| **Ending rule** | **B35 Loop**: 40,000 ft sunrise + `Huss! Huss! Huss!` callback | **B60 Cliffhanger Loop**: 18 red beacons ignite worldwide, *"Two down, eighteen to go,"* exact midnight storm stance + `Huss! Huss! Huss!` |

### 3.1.2 Mandatory Hook, Rhythm, Voice Cast & Loop Rules

1. **Opening Hook (0.0 s Rule)**:
   - Action-oriented / `kr_longform_sakuga` episodes **must** open with the cold-open kata trigger before the world rule:
     ```text
     Huss! Huss! Huss! In this world, [concrete world rule + lethal stake].
     ```
     - Ep27 B00: *"Huss! Huss! Huss! In this world, our town lives strapped to a two-mile Golden Eagle flying thirty thousand feet up!"*
     - Ep28 B00: *"Huss! Huss! Huss! In this world, every child inside Kyoto's crimson barrier awakens Cursed Resonance at sixteen — or gets cast outside to burn coffin ash."*
   - `town_archetypes.validate_script_for_archetype()` enforces this with regex `r"^(huss!?\s+)*(in this (town|world)|at (sunrise|sunset)|ever since|i was reincarnated|the first time)"`, checks `len(first_words) <= 26` (tighten `<= 22`), requires concrete numbers (`\d|million|billion|hundred|thousand|first|zero`) for non-poetic archetypes, and requires `>= 2` quoted `"..."` dialogue lines whenever `voice_mode == "multi_character_cinema"`.
2. **Concrete Numeric Stakes**: Always quantify tiers, scores, and countdowns (`0.0`, `1 / 20`, `2 / 20`, `30,000 FT`, `500 FT`, `50 GOLD`, `18 beacons`, `60 seconds`). These drive `HUD_COUNTERS` directly.
3. **One Sentence/Beat Per Line in `script.txt`**: Both `build_ep27.py` and `build_ep28.py` split `script.txt` strictly on non-empty lines, so `len(LINES)` equals segment count (`36` in Ep27, `61` in Ep28). Never wrap long lines across newlines inside a single beat.
4. **Character Voice Differentiation**: Keep spoken dialogue concise and wrapped in ASCII double quotes `"..."` so `multi_voice.parse_script_spans()` automatically splits dialogue out of narration and tags the correct speaker role (`hero_young`, `rival_arrogant`, `king_authority`, `buddy_gruff`, `elder_warm`, `heroine`, `system_ai`). Keep `[SYSTEM]` cues unquoted so `lip_sync.py` never flaps a human character's lips on hologram text.
5. **Loop / Cliffhanger Rule**: End every episode by mirroring shot 1's visual grammar or repeating the `Huss! Huss! Huss!` trigger while planting either a **visual callback** (Shorts) or a **numbered escalation** (Longform: `Two down, eighteen to go`).

### 3.1.3 Empirical Pacing Laws (`rea-video` 23-Reference Forensics)

From `references/24_rea_video_deep_forensics_23_refs.md` (full neural stem decomposition across **23 viral shorts**, 11 creators, **44.3 min** using `UVR-MDX-NET-Inst_HQ_3.onnx`, `bandit-v2-multi.onnx`, `SenseVoice-small-int8`, `pyannote-segmentation-3.0 + CAM++`, and `RapidOCR`):

- **True active speaking rate is `3.1–3.85 wps` (median `3.4 wps`), NOT legacy `4.3 wps` (`258 WPM`)!**
  - `aura_academy_awakening`: `3.15 wps`
  - `bright_blox_simulator`: `3.35 wps`
  - `poetic_sunset_drama`: `3.60 wps`
  - `urban_power_thriller`: `3.70 wps`
  - `isekai_litrpg_builder`: `3.80 wps`
  - `noir_buddy_mystery`: `3.85 wps`
  - *(Only the 45 s `reorlxoxo` promo hit `4.25 wps`.)*
- **`BeatSync = False` on `23 / 23` videos (100%)**: Viral *"In This Town"* videos **never** cut to music beats. Cuts are locked strictly to **spoken words, prop reveals, reaction close-ups, and visual gags**.
- **Isolated SFX density (`BandIt v2`) is `2.44–5.50 / 10 s`** (`urban_power_thriller = 5.50`, `bright_blox_simulator = 3.54`, `aura_academy_awakening = 3.48`, `isekai_litrpg_builder = 3.33`, `noir_buddy_mystery = 2.44`). Align crisp SFX within `±50 ms` of cuts, prop reveals, and `TIME_CARDS`.
- **Music-minus-vocals sweet spot**: `-11.9 dB` median on bright story shorts (`bright_blox_simulator`), `-12.0 dB` on `aura_academy`, `-9.2 dB` on `poetic_sunset`, `-6.7 dB` on `urban_thriller`, `-3.6 dB` on `isekai_litrpg`, `+0.3 dB` on `noir_buddy` (with 86% silence before the climax drop in `itskikoblox`).
- **Hard-cut caption entrances dominate**: `87%` hard cuts on `goopie_pop`, `89%` on `aura_white_pop`. Drop bouncy overshoot on every word and reserve animation for punch words.

### 3.1.4 All Town & Flagship Archetypes (`townvid/shared/town_archetypes.py`)

`ARCHETYPES` in `townvid/shared/town_archetypes.py` defines **6 short-form `9:16` town archetypes** plus **1 long-form `16:9` flagship archetype** (`kr_longform_sakuga`, 7 total):

| Archetype Key | Aspect / FPS / Letterbox | Duration (s) | WPM Target (Range) | Rate (`wps`) | Cuts/min (`max_shot_s`) | Pre-Twist Pause / Mute (`s`) | Default / Twist Look | Caption Style / Hex / `MarginV` (1920) | SFX/10s (`isolated`) | Voice Mode (`speakers`, `F0`, `lift`) |
|---|---|---:|---:|---:|---:|---:|---|---|---:|---|
| `bright_blox_simulator` | `9:16` / `30` / `None` | `95–145` (fast `42–60`) | `196` (`172–265`) | `3.35` | `41.8` (`2.4`) | `0.65` / `0.65` | `bright_blox_goopie` → `night` | `goopie_pop` / `#e0f72a` / `572` (`6.48%`) | `6.2` (`3.54`) | `single_storyteller` (`1–3`, `205 Hz`, `1.09×`) |
| `aura_academy_awakening` | `9:16` / `30` / `None` | `85–130` | `198` (`165–235`) | `3.15` | `33.4` (`2.8`) | `1.00` / `1.00` | `anime_day` → `aura_monochrome_blackout` | `aura_white_pop` / `#fafbfc` / `593` (`5.12%`) | `5.5` (`3.48`) | `multi_character_cinema` (`1–4`, `182 Hz`, `1.06×`) |
| `noir_buddy_mystery` | `9:16` / `30` / `None` | `100–135` | `166` (`145–185`) | `3.85` | `46.2` (`2.3`) | `1.35` / `0.85` | `kiko_noir_lantern` → `xmas_night` | `kiko_cinema` / `#f5d44a` / `560` (`3.92%`) | `9.3` (`2.44`) | `multi_character_cinema` (`3–5`, `148 Hz`, `1.00×`) |
| `urban_power_thriller` | `9:16` / `30` / `None` | `110–150` | `218` (`195–238`) | `3.70` | `11.0` (`14.2`) | `0.55` / `0.50` | `urban_spark_night` → `dusk` | `aura_white_pop` / `#f8f9fb` / `576` (`5.08%`) | `6.0` (`5.50`) | `multi_character_cinema` (`1–2`, `152 Hz`, `1.02×`) |
| `poetic_sunset_drama` | `9:16` / `30` / `"1:1"` | `90–175` | `195` (`175–210`) | `3.60` | `30.4` (`5.2`) | `1.15` / `0.90` | `sunset_poetic_lake` → `xmas_night` | `poetic_glow` / `#f4fafc` / `585` (`3.59%`) | `4.0` (`1.55`) | `multi_character_cinema` (`1–2`, `171 Hz`, `1.00×`) |
| `isekai_litrpg_builder` | `9:16` / `30` / `"1:1"` | `90–125` | `212` (`190–232`) | `3.80` | `30.9` (`4.8`) | `0.75` / `0.60` | `dusk` → `anime_day` | `kiko_cinema` / `#f1fafe` / `575` (`3.90%`) | `5.5` (`3.33`) | `multi_character_cinema` (`2–3`, `142 Hz`, `1.01×`) |
| `kr_longform_sakuga` *(7th, flagship)* | `16:9` / `24` / `None` | `330–600` | `175` (`155–200`) | *(Ep28: `183.9 WPM`)* | `16.5` (`4.2`) | `0.70` / `0.55` | `kr_storm_night` → `kr_crimson_severance` | `classic` | `6.5` | `multi_character_cinema` (`160 Hz`, `1.12×`) |

**Key `ARCHETYPES[key]` dict fields**:
`label`, `reference_creators`, `aspect`, `fps`, `letterbox`, `duration_range_s`, `wpm_target`, `wpm_range`, `cuts_per_min_target`, `max_shot_s`, `hook_first_word_max_s`, `pre_twist_pause_s`, `pre_twist_music_mute_s`, `look_default`, `look_twist_override`, `grade_preset`, `luma_floor`, `world_3d_counters`, `color_drain_beat`, `cold_open_kata`, `caption_style`, `bgm_gap_db`, `bgm_speech_duck_db`, `sfx_per_10s_target`, `voice_mode`, `f0_target_hz`, `lift_ratio`, `providers`, `beat_phases`. (The 6 short-form archetypes also define `sfx_isolated_target`, `music_minus_vocals_db`, `rate_wps_target`, `speaker_count_target`, `beat_synced_cuts`, `non_cut_ratio_target`, `transition_mix`, `caption_hex`, `caption_height_pct`, `caption_margin_v_1920`, `caption_anim_primary`, `top_cards_enabled`; `bright_blox_simulator` also defines `fast_variant_s`.)

**Inspect & validate scripts before generating voice**:

```bash
python3 townvid/shared/town_archetypes.py --list
python3 townvid/shared/town_archetypes.py --blueprint bright_blox_simulator --duration 120
python3 townvid/shared/town_archetypes.py --validate townvid/episodes/027/script.txt --archetype bright_blox_simulator --duration 129
python3 townvid/shared/town_archetypes.py --validate townvid/episodes/028/script.txt --archetype kr_longform_sakuga --duration 420
```

---

## 3.2 Local GPU Voice Pipeline (`local_gpu_voice.py` Deep Dive)

`studio/townvid/shared/local_gpu_voice.py` (mirrored identically to `faceless-video-studio/townvid/shared/local_gpu_voice.py`) is the turnkey local-GPU / multi-engine voice builder generalized from Ep28's `build_voice_ep28_colab.py` and `multi_voice.py`. All heavy ML/GPU imports are lazy so `--help` runs on any machine.

### 3.2.1 Engine Selection Matrix

| `--engine` Flag | Model / Backend | Hardware | Voice Cloning | Key Implementation Details |
|---|---|---|---|---|
| `qwen3` *(default)* | `Qwen/Qwen3-TTS-12Hz-1.7B-Base` (`qwen-tts`, Apache-2.0) | Local CUDA GPU (`fp16`) | Yes (`--ref-wav` + `--ref-text`) | Uses `dtype=torch.float16`, `attn_implementation="sdpa"` (**RTX/Turing `sm_75` safe** — no `flash_attention_2` required!). Dynamically inspects `inspect.signature(model.create_voice_clone_prompt)` (sets `x_vector_only_mode=False` if accepted) and `inspect.signature(model.generate_voice_clone)` (passes `voice_clone_prompt`, `temperature`, `top_p` only when supported). |
| `chatterbox` | `ChatterboxTTS` (`chatterbox-tts`, MIT) | Local CUDA GPU | Yes (`--ref-wav`) | Calls `ChatterboxTTS.from_pretrained(device=device)` with `exaggeration=0.55` on attempt 0 and `0.45` on retry, optional `audio_prompt_path=ref_wav`. |
| `kokoro` | `kokoro-onnx` (`kokoro-v1.0.onnx` + `voices-v1.0.bin` in `~/.cache/kokoro`) | Local CPU | Presets (`VOICE_CAST_PRESETS`) | Delegates to `multi_voice._synth_kokoro()`. Free, fast, offline fallback. |
| `edge` | `edge-tts` (`en-US-AndrewMultilingualNeural`, etc.) | CPU + Internet | Presets (`VOICE_CAST_PRESETS`) | Delegates to `multi_voice._synth_edge()`. Free Microsoft neural voices with pitch/rate offsets. |
| `elevenlabs` | ElevenLabs API (`eleven_multilingual_v2`) | Cloud API (paid, optional) | Preset voice IDs | Delegates to `multi_voice._synth_elevenlabs()`. Reads `ELEVENLABS_XI_API_KEY`, `ELEVENLABS_DIRECT_KEY`, or `ELEVENLABS_API_KEY` from environment (**never logs API keys**). |

### 3.2.2 Text Normalization (`multi_voice.clean_say()`)

Before synthesis, every span passes through `multi_voice.clean_say()` (`townvid/shared/multi_voice.py` lines 103–129) to eliminate letter-by-letter spelling bugs and TTS stumbles:

- Replaces em-dash `\u2014` and `--` with `", "` and ellipsis `\u2026` with `"..."`.
- Expands `[SYSTEM]` → `"System alert!"` and strips stray `[` and `]`.
- Expands `\b3D\b` → `"three-D"` and `\bLv\.?\s*(\d+)\b` → `"Level \1"`.
- Expands currency: `\$10B` → `"10 billion dollars"`, `\$10M` → `"10 million dollars"`, `\$10K` → `"10 thousand dollars"`.
- Calls `_decap_token()` to convert shouted ALL-CAPS words (`>= 3` letters, e.g., `ACHIEVED` → `Achieved`, `NULL VESSEL` → `Null Vessel`) so TTS pronounces them normally instead of spelling letters, **while preserving**:
  - `_PRESERVE_UPPER = {"SSS", "SS", "UI", "AI", "TV", "OK", "ID", "VIP", "DNA", "DJ", "FBI"}`
  - Rank tokens matching `r"[SFEDCBA]-?RANK"` (e.g., `S-RANK`, `F-RANK`)
  - Repeated `"S"` tokens (`SSS`, `SS`)

### 3.2.3 Multi-Role `role_shifts` (Zero-Shot Single-Reference Character Differentiation)

Rather than requiring 9 separate reference recordings, both `build_voice_ep28_colab.py` and `local_gpu_voice.py` derive distinct role clone prompts from **one clean narrator reference WAV** using FFmpeg `asetrate` + `aresample` + chained `atempo` (`pitch_shift_bytes()` / `_pitch_shift_wav()`):

| Ep28 Role (`build_voice_ep28_colab.py`) | `(semitones, speed)` | Turnkey Role (`local_gpu_voice.py`) | `(semitones, speed)` |
|---|---:|---|---:|
| `narrator` | `(0.0, 1.04)` | `narrator` / `narrator_goopie` | `(0.0, 1.04)` |
| `ren` | `(1.1, 1.05)` | `hero_young` / `ren` | `(1.1, 1.05)` |
| `satoru` | `(-0.6, 1.00)` | `rival_arrogant` | `(-1.5, 1.02)` |
| `ryomen` | `(-4.2, 0.90)` | `king_authority` | `(-3.6, 0.94)` |
| `kaito` | `(-1.5, 1.02)` | `buddy_gruff` | `(-2.4, 0.94)` |
| `sora` | `(4.0, 1.06)` | `elder_warm` | `(-2.0, 0.94)` |
| `vance` | `(-3.0, 0.94)` | `heroine` | `(3.8, 1.05)` |
| `wasuke` | `(-2.4, 0.92)` | `system_ai` | `(0.6, 1.08)` |
| `malakor` | `(-3.6, 0.95)` | *(unknown roles)* | `(0.0, 1.00)` |

*Retry safety*: On attempt `2` (3rd try), `local_gpu_voice.py` falls back from the shifted role prompt to `prompts["narrator"]` to guarantee clean intelligibility when a heavily shifted clone struggles.

### 3.2.4 `faster-whisper` ASR Verification Loop & PyAV Workaround

Every generated span is immediately verified in memory by `faster-whisper` (`WhisperModel(asr_model, device="cpu", compute_type="int8")`, default `base.en`):

1. Resample generated span to **16 kHz float32 NumPy array** via `scipy.signal.resample_poly` (`_to_16k` / `to_16k`) — passing the raw NumPy array directly **bypasses the PyAV `decode_audio` `metadata_errors` crash**.
2. Transcribe with `beam_size=1, vad_filter=False` and compute normalized `SequenceMatcher` similarity (`_norm_txt` strips punctuation & lowercases).
3. Accept immediately when `sim >= min_sim` (`0.86` in `build_voice_ep28_colab.py`, default **`0.88`** in `local_gpu_voice.py`).
4. Otherwise retry up to **3 attempts** with deterministic seed offsets (`2800 + idx * 17 + attempt * 101`), tightening `temperature` from `0.72` (attempt 0) → `0.58` (attempts 1–2), `top_p = 0.90`. Keep the highest-similarity candidate.
5. Cache accepted span WAVs on disk (`sp_{idx:03d}_{role}.wav`) so interrupted runs resume immediately; pass `--redo` to force regeneration.

### 3.2.5 CC BY 4.0 `huss_cc_0..2.wav` Splicing & Mandatory Credit

Authentic martial shout bursts live in `town-story-engine/assets/sfx/`:

| File | Sample Rate | Channels | Duration |
|---|---:|---:|---:|
| `huss_cc_0.wav` | `48000 Hz` | `1` (mono) | `0.235 s` |
| `huss_cc_1.wav` | `48000 Hz` | `1` (mono) | `0.190 s` |
| `huss_cc_2.wav` | `48000 Hz` | `1` (mono) | `0.195 s` |
| `huss_cc_3x.wav` | `48000 Hz` | `1` (mono) | `0.695 s` |

- **Splicing logic** (`load_huss_burst()` / `_load_huss_burst()`): resamples each `huss_cc_0..2.wav` to `24000 Hz`, trims silence (`thresh=0.015, pad_s=0.02`), concatenates with **`0.055 s`** inter-burst silence gaps, and peak-normalizes to **`0.88`** (`-1.1 dBFS`).
- `local_gpu_voice.py` automatically detects inline leading `Huss! Huss! Huss!` bursts via regex and splits them into a dedicated `kind="huss"` span with `post_gap=0.10 s`.
- **Mandatory CC BY 4.0 attribution** (required in every video description using these WAVs, from `THIRD_PARTY_NOTICES.md`):
  > *"Huss Huss Huss Sound Effect" — Free Sounds Library (https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Modified: sliced first triple into single bursts (`huss_cc_0..2.wav`), 380 Hz high-pass filter, envelope noise gate.*

### 3.2.6 Archetype Pre-Twist Silence Drop Rules

Silence drops create the loudest emotional contrast in *"In This World"* videos:

- **Ep28 actual drops** (`build_voice_ep28_colab.py`): **`0.85 s`** before Re-Hook beat 44 (Vance's blood-binding crest reveal) and **`0.75 s`** before Domain Expansion beat 52.
- **Ep27 actual drop** (`build_voice_ep27.py`): **`0.75 s`** before Re-Hook beat 24 (*"Wait. Nothing calmed down..."*).
- **Archetype table values** (`town_archetypes.py` exact keys `pre_twist_pause_s` / `pre_twist_music_mute_s`):
  - `bright_blox_simulator`: `0.65 s` / `0.65 s`
  - `aura_academy_awakening`: `1.00 s` / `1.00 s`
  - `noir_buddy_mystery`: `1.35 s` / `0.85 s`
  - `urban_power_thriller`: `0.55 s` / `0.50 s`
  - `poetic_sunset_drama`: `1.15 s` / `0.90 s`
  - `isekai_litrpg_builder`: `0.75 s` / `0.60 s`
  - `kr_longform_sakuga`: `0.70 s` / `0.55 s`
- **Automatic detection**: `multi_voice.parse_script_spans()` inserts `twist_pause_s` before spans matching `_TWIST_TRIGGERS` (`Behind me,`, `Suddenly,`, `That's when I understood/realized`, `Nothing happened.`, `Even the birds`, `Wait, no, don't scroll`, `[SYSTEM]`).
- **Automatic archetype lookup**: `local_gpu_voice.py`'s `_get_twist_pause()` reads `pre_twist_pause_s` directly from `town_archetypes.py` (with fallbacks for `twist_pause_s` / `pre_twist_silence_s` / `silence_drop_s`, defaulting to `0.78 s` only if omitted), and honors explicit per-span `pre_gap` overrides in `voice_manifest.json`.

### 3.2.7 Output Contract: `vo.wav` + 1:1 Word-Exact `timings.json`

After assembling spans into `vo_raw.wav`, the pipeline applies FFmpeg mastering (`highpass=f=75,acompressor=threshold=-18dB:ratio=2.8:attack=8:release=110:makeup=2.5dB,alimiter=limit=0.92`, plus `atempo` pace lift) → mono **48 kHz `vo.wav`**, then runs `faster-whisper` (`word_timestamps=True, beam_size=2, vad_filter=False`) to produce `timings.json`:

```json
{
  "duration": 408.485,
  "model": "Qwen/Qwen3-TTS-12Hz-1.7B-Base",
  "engine": "qwen3",
  "archetype": "kr_longform_sakuga",
  "tempo": 1.07,
  "target_wps": 3.4,
  "raw_wps": 3.06,
  "wpm": 183.9,
  "words": ["Huss!", "Huss!", "Huss!", "In", "this", "world,"],
  "times": [[0.0, 0.24], [0.24, 0.48], [0.48, 0.72], [0.72, 0.9], [0.9, 1.08], [1.08, 1.32]]
}
```

- `build_voice_ep28_colab.py` writes the core subset: `duration`, `model`, `tempo`, `wpm`, `words`, `times` (verified on Ep28: `duration=408.485`, `tempo=1.07`, `wpm=183.9`).
- `local_gpu_voice.py` adds `engine`, `archetype`, `target_wps`, `raw_wps` while preserving the exact `words` / `times` 1:1 parallel arrays (`[start_s, end_s]`).

### 3.2.8 Copy-Paste CLI Invocations (`local_gpu_voice.py`)

```bash
# 1. Local GPU Qwen3-TTS (Ep28 longform with voice cloning & ASR verification)
python3 studio/townvid/shared/local_gpu_voice.py \
  --ep 028 \
  --archetype kr_longform_sakuga \
  --engine qwen3 \
  --ref-wav /path/to/clean_narrator_ref.wav \
  --ref-text "Exact transcript of the reference audio clip." \
  --device cuda:0 \
  --target-wps 3.4 \
  --asr-model base.en \
  --min-sim 0.88

# 2. Force-regenerate all cached spans with explicit script & output clip dir
python3 studio/townvid/shared/local_gpu_voice.py \
  --script townvid/episodes/027/script.txt \
  --clip town-story-engine/bounce/clips/ep27_sky_eagle \
  --archetype bright_blox_simulator \
  --engine qwen3 \
  --ref-wav /path/to/clean_narrator_ref.wav \
  --ref-text "Exact transcript of the reference audio clip." \
  --device cuda:0 \
  --target-wps 3.4 \
  --asr-model base.en \
  --min-sim 0.88 \
  --redo

# 3. Alternate local GPU engine (Chatterbox) or fast CPU fallback (Kokoro / Edge)
python3 studio/townvid/shared/local_gpu_voice.py --ep 028 --engine chatterbox --ref-wav /path/to/ref.wav --device cuda:0
python3 studio/townvid/shared/local_gpu_voice.py --ep 027 --engine kokoro --target-wps 3.35
python3 studio/townvid/shared/local_gpu_voice.py --ep 027 --engine edge --target-wps 3.35
```

---

## 3.3 Custom 3D Assets, R6 Avatars, Face Decals & Sets

### 3.3.1 Procedural / Custom `.glb` Asset Builders (`102` GLBs in Vault)

All 7 procedural `.glb` builders live in `townvid/shared/` and export into `town-story-engine/assets/forma/*.glb` (mirrored into `In-This-World-Skill/assets/models_3d/forma/` — **102 `.glb` files**):

| Builder Script | Purpose / Notable Exports |
|---|---|
| `build_forma_kr_novel.py` | 14 KR Light Novel weapons, shields & system windows (`sovereign_hwandudaedo.glb`, `sun_apostle_spear.glb`, `abyssal_monarch_cleaver.glb`, `aegis_crystal_shield.glb`, `black_iron_greatsword.glb`, `fx_kr_system_window_{blue,gold,red}.glb`, etc.; uses optional Forma/`sculta` GPL-3.0, not vendored) |
| `build_forma_jjk.py` | **12 JJK Ep28 assets**: `cursed_finger_relic.glb`, `talisman_seal_box.glb`, `slaughter_cursed_dagger.glb`, `exorcist_iron_hammer.glb`, `cursed_resonance_nail.glb`, `inverted_heaven_halberd.glb`, `jade_shadow_wolf.glb`, `vermilion_torii_gate.glb`, `stone_toro_lantern.glb`, `malevolent_skull_shrine.glb`, `floating_ofuda_pillar.glb`, `eighteen_relic_holo_map.glb` |
| `build_forma_eagle.py` | **6 Ep27 Sky-Eagle assets**: `brass_wrench.glb`, `brass_compass.glb`, `gold_ingot_crate.glb`, `wing_shackle_chain.glb`, `mini_gold_blimp.glb`, `baby_golden_eaglet.glb` |
| `build_forma_magic.py` | Magic academy arsenal (`elder_mana_staff.glb`, `arcane_grimoire.glb`, `spirit_shield.glb`, etc.) |
| `build_forma_vfx.py` | Static VFX `.glb` meshes (`fx_impact_star.glb`, `fx_lightning.glb`, `fx_shockwave.glb`, `fx_slash_arc_*.glb`, etc. — note: replaced by native `FX.bvfx_*` shaders for active combat/domes) |
| `build_forma_christmas.py` | Holiday props (`gift_box_gold.glb`, `santa_hat.glb`, `reindeer_antlers.glb`, `snow_globe.glb`, `holiday_lantern.glb`, etc.) |
| `build_forma_romance.py` | Drama props (`love_letter.glb`, `rose_bouquet.glb`, `red_umbrella.glb`, `music_box.glb`, etc.) |

Every handheld weapon/prop must also be registered in `bounce/core/propinfo.py` (`PROPS`) with bounding box `(X × Y × Z studs)`, right-arm grip offset `(gx, gy, gz)`, and hold rotation `(rx, ry, rz)`.

### 3.3.2 Critical `proplib.py` glTF White-Glow Guard (`es.default_value > 0.05`)

**WHY this guard exists**: Blender's glTF exporter/importer defaults `Emission Strength` to `1.0` (or leaves `Emission Color` nonzero on white/unlit meshes or zeroed black-tinted materials). Under EEVEE bloom + `CINEMA_HQ=1` grading, clamping blindly or boosting zero-emission materials causes **blown-out glowing white statues/props** across the entire frame.

Exact guard verbatim from `town-story-engine/bounce/render/proplib.py` (lines 724–755):

```python
def _build_forma_glb(name, parent=None):
    import os
    glb = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "forma", name + ".glb"))
    is_fx = name.startswith("fx_")
    is_magic = name in MAGIC_GLOW_PROPS

    def _init_forma(added):
        seen_mats = set()
        for o in added:
            if (is_fx or is_magic) and getattr(o, "type", None) == "MESH":
                for slot in o.material_slots:
                    m = slot.material
                    if m and m not in seen_mats:
                        seen_mats.add(m)
                        if is_fx:
                            m["no_haze"] = True
                        if m.use_nodes and m.node_tree:
                            for nd in m.node_tree.nodes:
                                if nd.type == "BSDF_PRINCIPLED":
                                    ec = nd.inputs.get("Emission Color")
                                    es = nd.inputs.get("Emission Strength")
                                    if ec and es and es.default_value > 0.05 and sum(ec.default_value[:3]) > 0.08:
                                        es.default_value = 2.25 if is_fx else 1.75

    root, clones = _clone_glb_cached(glb, "prop_" + name, post_init_fn=_init_forma)
    if is_fx:
        for c in clones:
            if getattr(c, "type", None) == "MESH":
                c.visible_shadow = False
    if parent is not None:
        root.parent = parent
    return root
```

Key protections in this snippet:
1. Checks **both** `es.default_value > 0.05` AND `sum(ec.default_value[:3]) > 0.08` so non-emissive or pure-black materials are **never** accidentally lit up.
2. Caps active emission strictly to **`2.25`** (`fx_*`) or **`1.75`** (`MAGIC_GLOW_PROPS`) — readable under bloom without white washout.
3. Sets `m["no_haze"] = True` and `c.visible_shadow = False` on `fx_*` meshes so translucent VFX never cast muddy dark shadows or turn milky in distance haze.

### 3.3.3 R6 Roblox Avatar Builders (`assets/avatars_classic/` — 82 Dirs / 286 PNGs)

All cast builders live in `townvid/shared/` and output `avatar.json`, `body.png`, `face.png`, and `acc_*.png` into `assets/avatars_classic/<name>/` (and `assets/avatars/<name>/`):

- **Technique**: Procedural `2×` outfit UV atlases (`rbx/outfit.py` — `armor_plate`, `trench_chrono`, `mage_coat`, `haori`, `greaves`) + luminance-preserving donor accessory tinting:
  ```python
  lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
  shaded = np.clip((0.26 + 0.96 * lum) * bright, 0.0, 1.35)
  recolored = np.clip(shaded * hex_rgb01(target_hex), 0.0, 1.0)
  mixed = np.clip(rgb * (1.0 - strength) + recolored * strength, 0.0, 1.0)
  ```
- **Height hierarchy**: Scale villains/bosses taller than heroes so silhouettes read instantly in wides (e.g., `vaelkor_monarch = 1.34×`, `dread_knight = 1.18×`, `guildmaster_kang = 1.14×`, `tae_min = 1.07×`, `seo_jin = 1.02×`, `seo_yeon = 1.00×`).
- **3 dedicated cast builders**:
  - `build_kr_avatars.py` (16 avatars): `seo_jin`, `seo_yeon`, `tae_min`, `guildmaster_kang`, `jin_woo`, `yu_na`, `vaelkor_monarch`, `dread_knight`, `kr_vanguard_a/b`, `kr_hunter_a/b/c`, `kr_cadet_a/b`, `kr_abyss_guard`.
  - `build_jjk_avatars.py` (16 avatars): `ren_itadori`, `ren_ryomen`, `satoru_master`, `satoru_unsealed`, `kaito_shadow`, `sora_talisman`, `aoi_friend`, `gramps_wasuke`, `vance_headmaster`, `hollow_shrine_curse`, `mask_bearer_curse`, `malakor_soul_curse`, `curse_thrall_a/b`, `exorcist_warden_a/b`.
  - `build_magic_avatars.py` (13 avatars): `ren_mage`, `seraphina`, `varian`, `kael`, `malakor`, `sora_blade`, `elder_rowan`, `chronos_kid`, `mira`, `zephyr`, `ash_tamer`, `lyra`, `raiden`.

### 3.3.4 Expressive Face Decals (`18 × 6 = 108` Procedural Decals)

`town-story-engine/tools/build_expressive_faces.py` generates `1024x1024` RGBA decals into `town-story-engine/assets/generated/faces/` (**118 PNGs total** on disk, comprising the **108 core `18 × 6` decals** plus extra static states such as `blank.png`, `blushing.png`, `sleep.png`):

- **18 Base Emotions (`lip_sync.SUPPORTED_EMOS`)**: `neutral`, `determined`, `angry`, `furious`, `grit`, `smug`, `grin`, `happy`, `joy`, `sad`, `worried`, `pain`, `shock`, `terror`, `teary`, `cry`, `evil`, `awe` *(note: `references/04_characters_sets_assets.md` also lists `smirk`, `crying`, `tired` in its naming overview; `lip_sync.py` normalizes aliases via `EMO_ALIAS`: `love→awe`, `blushing→happy`, `sob→cry`, `scream→furious`, `sus→smug`, `talk→neutral`, `dizzy→pain`)*.
- **6 Dynamic States per Emotion**:
  - `<emo>.png` (rest / closed mouth, open eyes)
  - `<emo>_blink.png` (shut eyes, inserted every `2.9–4.3 s` for `2` frames)
  - `<emo>_talk_m.png` (bilabial pressed lips: `m`, `b`, `p`)
  - `<emo>_talk_o.png` (rounded aperture: `o`, `u`, `w`)
  - `<emo>_talk_e.png` (horizontal spread: `e`, `i`, `y`)
  - `<emo>_talk_a.png` (wide open jaw: `a`, `huss`)

### 3.3.5 `setlib/` Architecture & Collision Export (`export_collide.py`)

Every stage in `town-story-engine/bounce/render/setlib/` ships as a **synchronized triple**:
- `<set>.py` — procedural Blender geometry, materials, props, `SURFACES`, `SEATS`
- `<set>.json` — look/lighting/horizon metadata
- `<set>.collide.json` — coarse world AABBs `{"set": "<name>", "boxes": [[x0, y0, z0, x1, y1, z1], ...]}` used by `shot_check.py` for line-of-sight & foreground-clutter checks

**Key Production Sets with Verified `.collide.json` Triples**:

| Episode Family | Set Keys |
|---|---|
| **Ep28 (JJK)** | `jjk_domain_purgatory`, `jjk_exorcist_courtyard`, `jjk_weeping_torii_womb` |
| **Ep27 (Sky-Eagle)** | `sky_eagle_town`, `sky_eagle_wingtip` |
| **Ep26 (KR Action)** | `kr_crimson_gate_bridge`, `kr_hunter_citadel`, `kr_monarch_sanctum` |
| **Other Built-In Sets** | `boss_throne_hall`, `clockwork_tower`, `dining_room`, `doctor_office`, `dungeon_gate_plaza`, `forbidden_library`, `magic_academy`, `map_room`, `maze_aerial`, `maze_deadend`, `maze_exit`, `maze_gate`, `maze_hall`, `north_pole`, `playground`, `sky_sanctuary`, `xmas_driveway`, `xmas_living_room`, `xmas_school_courtyard`, `xmas_town_square` |

**`export_collide.py` Filtering Rules** (`bounce/tools/export_collide.py`):
- `REACH = 48.0` studs from stage center.
- Drops floors/rugs/decals (`hi[2] < 0.9 or sz < 0.35`), huge ground slabs (`max(sx, sy) > 30.0 and lo[2] < 0.3 and sz < 4.0`), tiny trim/studs (`max(sx, sy, sz) < 0.45`), and objects named with `sky`, `vista`, `cloud`, `rain`, `fog`, `haze`, `star`, `ground`, `floor`, `water`.
- **CRITICAL: Run ONE set per Blender process** (residual geometry names can pollute subsequent exports if chained in one session):

```bash
for s in jjk_domain_purgatory jjk_exorcist_courtyard jjk_weeping_torii_womb; do
  blender -b --factory-startup --python town-story-engine/bounce/tools/export_collide.py -- "$s"
done
```

### 3.3.6 Visual Guidance Workflow: Reference Turnarounds Before Blender Modeling

Before writing procedural Blender geometry (`build_forma_*.py`, `build_*_avatars.py`, `setlib/*.py`), generate cohesive **visual turnaround/style sheets** (e.g., via Gemini / `generate_image`) so silhouettes, palette contrast, weapon scale, and set composition are locked before coding. Stored Ep28 examples in `In-This-World-Skill/assets/guidelines/ep28/`:
- `ep28_jjk_cast_guideline_1797785457593.jpg` — cast silhouettes & height ratios
- `ep28_jjk_weapons_assets_guideline_1797785455236.jpg` — weapon/relic shape language & emissive accents
- `ep28_cinetic_fight_domain_guideline_1797785473224.jpg` — Domain lighting, crimson rim, Black-Flash framing
- `ep28_3d_assets_and_sets_qa.jpg` — post-build lookdev verification of the real Blender assets & sets

### 3.3.7 Free CC0 External 3D, SFX & Music Asset Guidelines

From `THIRD_PARTY_NOTICES.md` and `assets/models_3d/cc0_jjk/LICENSES.md`:

- **Khronos `glTF-Sample-Assets`**: `Lantern.glb` in `assets/models_3d/cc0_jjk/` (**CC0-1.0 Universal**).
- **Kenney 3D & Audio Kits** (`kenney.nl` — Castle Kit, Holiday Kit via `proplib.kenney_holiday()`, Impact Sounds, RPG Audio, Interface Sounds): **CC0-1.0**.
- **KayKit 3D Packs** (`kaylousberg.itch.io` — Dungeon, Medieval Builder, Forest Nature, Halloween, Adventurers, Skeletons): **CC0-1.0**. Install into `town-story-engine/assets/fantasy_cc0/`.
- **OpenGameArt Music** (`townvid/shared/music_lib.py`): **CC0-1.0**. Always generate/keep `music_credits.md` per episode.
- **BigSoundBank Foley** (`bigsoundbank.com`): **Royalty-Free Commercial Use** — do **not** redistribute standalone raw samples.
- **Normalization rules for any imported external `.glb`**:
  1. Normalize scale to Roblox R6 stud scale (`~5.0` studs character height; handheld weapons `~2.75–3.73` studs Z).
  2. Orient front-facing `+Y` (Blender world forward) and ground pivot at `z = 0.0` (or grip center for held props).
  3. Inspect `Emission Strength` & `Emission Color` so the `proplib.py` guard never triggers white washouts.
  4. Record source URL and license in `LICENSES.md` / `music_credits.md`.

---

# Part 4: Staging, Fight Physics, Cinetic Cinematography & Local GPU Rendering

> Every identifier, constant, dict key, CLI flag, file path, and metric below is verified directly against live code in `faceless-video-studio` (`$FVS`) and `In-This-World-Skill` (`$SKILL`). Nothing is invented.

---

## 4.1 Beat DSL & Living Character Motion

### 4.1.1 Episode Scene Structure (`build_ep27.py`, `build_ep28.py`, `ep_config.py`, `planlib.py`)

Each episode directory (`townvid/episodes/<NNN>/`) pairs three core Python files:

1. **`ep_config.py`** — episode metadata & mastering tables:
   - Core constants: `EP_NUM`, `ARCHETYPE`, `ASPECT` (`"16:9"` or `"9:16"`), `CINEMA_HQ`, `GRADE_PRESET`, `CAPTION_STYLE`, `RENDER_FPS` (`24` or `30`), `RENDER_RES`, `RENDER_SAMPLES`, `MIN_DURATION`, `CLIP`, `SLUG`, `TITLE`, `MUSIC_DB`, `VOICE_CREDIT`.
   - Timing/overlay lists: `VOICE_ACTS`, `PROPER_NOUNS` (Ep27), `GOLD_WORDS`, `GREEN_WORDS`, `RED_WORDS`, `HUD_COUNTERS` (`[phrase_words, label, color, size]`), `EXTRA_SFX` (`[phrase_words, sfx_name, gain, (optional_offset_s)]`).
2. **`build_ep<NN>.py`** — emits `bounce/clips/<CLIP>/plan.json`, `script.txt` (verbatim copy), and `story.py` stub (plus `cinetic_beats.json` in Ep28):
   - Uses `townvid/shared/planlib.py` (`beat()`, `write_plan()`, camera helpers) and `townvid/shared/fxkit.py` (`FX.bvfx_*`).
   - Maps short scene aliases to avatar folder names via `CAST` (e.g., `"ren": "ren_itadori"`, `"satoru": "satoru_master"`).
   - Declares overhead RPG tags in `DEFAULT_TAGS` (`{"text": ..., "color": ..., "scale": ...}`). Ep27 skips 3D MMO tags in favor of 2D `HUD_COUNTERS`.
   - Uses diagonal 3/4 staging helpers from `build_ep28.py` so **both fighters read clearly to `+Y` fourth-wall cameras**:
     ```python
     def _face(x: float, y: float, tx: float, ty: float) -> list[float]:
         return [round(x, 2), round(y, 2), round(math.degrees(math.atan2(-(tx - x), (ty - y))), 1)]

     def _pair_3q(cx: float = 0.0, cy: float = -1.6, sep: float = 2.8, tilt_deg: float = 18.0):
         dx = math.cos(math.radians(tilt_deg)) * sep * 0.5
         dy = math.sin(math.radians(tilt_deg)) * sep * 0.5
         ax, ay = cx - dx, cy - dy
         bx, by = cx + dx, cy + dy
         return _face(ax, ay, bx, by), _face(bx, by, ax, ay)
     ```
   - Sets `pdata["r6_alive"] = True` inside `plan.json` (in `build_ep28.py`).
3. **`build_ep27.py` (9:16 Portrait difference)**: Uses its local `_s(at, on, size="medium", height="chest", az=14, move="push", amount=0.26, roll=0.55)` helper and `_auto_pulses()` to attach word-locked micro-pulses (`"pulses": ["w1", "w4", ...]`) plus continuous flight sway (`handheld: True, handheld_roll: 0.55` cruise / `1.25` dive).

### 4.1.2 `r6_alive.py` Motion Engine & Stray Walker Guard (`life=[0, 0]`)

`town-story-engine/bounce/moves/r6_alive.py` eliminates robotic pose roulette, scissor-legs, bobblehead rocking, and ice-skating:

- **Potemer Moving Hold** (`living_hold_layer(a, t0, t1, amp_deg=1.5, still_only=False)`): subtle **`1.5°`** incommensurate `47/71/89`-frame waves so held poses always breathe without drifting.
- **Honest Pelvis Counter-Twist**: `lleg.twist = +0.60 * torso.twist`, `rleg.twist = -0.60 * torso.twist` so R6 block legs never cross into an X and planted feet stay grounded.
- **Weapon Guard Stances** (`weapon_guard_pose(item, variant)`): dedicated balanced stances for:
  - `GREATSWORD_ITEMS = {"black_iron_greatsword", "sovereign_hwandudaedo", "astral_greatsword", "abyssal_monarch_cleaver"}`
  - `SPEAR_ITEMS = {"sun_apostle_spear"}`
  - `SHIELD_ITEMS = {"aegis_crystal_shield"}`
- **Clause-Locked Speed Contrast**: `2.5`-frame fast gesture travel → spring settle → `1.0–1.6 s` clean hold for speakers; coiled weapon guards for fighters; motionless authority for `still_actors`.
- **Stray Walker Guard (`life=[0, 0]`)**: Always pass **`life=[0, 0]`** on focused narrative, kata, dialogue, and combat beats (e.g., `build_ep28.py` lines 150, 181, 201, 225, 249, 271, 293, 313, 333) so background extras never randomly wander across the camera axis or photobomb tight shots.

### 4.1.3 Rule #4: Single `root.yaw` Ownership

> **Rule #4 (`references/07_fight_choreography.md` & `references/16_lessons_learned.md` Bug #02)**: **Only ONE system may own an actor's `root.yaw` during any time window `[t0..t1]`.**

- **Failure mode**: Mixing `turn`, dialogue facing, `r6_alive` body-sways, and `exchange_flurry` / `sakuga_combat` over overlapping windows writes competing keys into `a.ch["root.yaw"]`. During `slowmo`, that produces violent **sawtooth rotational flicker / spinning**.
- **Required fix**:
  1. Reserve `occupied` intervals and check `_is_free ±0.06 s` before adding ambient turns in `r6_alive.py`.
  2. Always unwrap target angles via `_unwrap_yaw(cur_deg, tgt_deg)` (shortest arc, never spinning `350°` across `±180°`).
  3. Run `verify_frames_ep28.py` post-bake to confirm `yaw_sawtooth == 0`.

### 4.1.4 RMS-Gated Lip-Sync & Natural Blinking (`bounce/moves/lip_sync.py`)

`lip_sync.py` drives `Actor.face_keys` directly against the actual rendered `audio/vo.wav` waveform and exact word timestamps (`_wspans`):

- **24 Hz RMS Gate** (`_get_vo_rms_envelope(clip_dir, hop_fps=24)`): normalizes frame RMS against the 92nd percentile of speech energy (`nonzero = rms[rms > 0.004]`). Open visemes close immediately during pauses, breaths, and silence drops.
- **Syllable-to-Viseme Mapping** (`_syllable_visemes(word_raw)`):
  - `m / b / p` → `_talk_m`
  - `o / u / w` → `_talk_o`
  - `e / i / y` → `_talk_e`
  - `a` → `_talk_a`
- **Decal Resolver** (`resolve_viseme_decal(emo, vis)`): maps to `<emo>_talk_<vis>`, `<emo>_blink`, or `<emo>` (falling back safely to `neutral_talk_<vis>` or `neutral` if missing).
- **Natural Blinks**: `2`-frame `<emo>_blink` intervals every **`2.9–4.3 s`** when eyes are open and calm/attentive.
- **1-Frame Pre-Reaction Anticipation**: triggers 1 frame before sudden `shock` / `terror` / `pain` swaps.
- **Non-Human Guard**: beats tagged `speaker="system"` (e.g., Ep28 B07) suppress human lip-flap entirely.
- **Speaker Role Map**: `SPEAKER_ROLE_MAP` (`hero→seo_jin`, `heroine→seo_yeon`, `rival→tae_min`, `mentor→kang`, `villain→vaelkor`, `ally→jin_woo`, `mage_ally→yu_na`) + `CHAR_DEFAULT_EMO`.

---

## 4.2 Combat & Fight Scene Choreography (`bounce/moves/sakuga_combat.py`)

### 4.2.1 Constants, Facing Guarantee & Standoff Spacing

| Constant / Check | Exact Value | Source | Purpose |
|---|---:|---|---|
| `F` | `anim.F30` (`1/30 s`) | `sakuga_combat.py:22` | Base timing quantum for windups, strikes, and recoil |
| `MIN_COMBAT_STANDOFF` | **`1.56` studs** | `sakuga_combat.py:23` | Hard clamp inside `_lunge_step()` so lunges never pass through opponents |
| `blitz_strike` default `standoff` | **`1.62` studs** | `sakuga_combat.py:311` | Clamped via `max(MIN_COMBAT_STANDOFF, float(standoff))` |
| `exchange_flurry` separation | **`1.68` studs** (`half_st = 0.84`) | `sakuga_combat.py:268` | Blade-to-blade alternating exchange spacing |
| `blade_clash` separation | **`1.84` studs** (`half = 0.92`) | `sakuga_combat.py:390` | Locked weapon-cross standoff with 16 Hz strain tremor |
| Duel mutual-facing audit floor | **`dot >= 0.78`** (`>= 90%` of frames) | `audit_ep26.py:156-158` | Both fighters' forward vectors must face opponent — zero slashing at air |
| Continuous solver snap threshold | **`dot < 0.86`** (sampled `0.08 s`) | `references/16_lessons_learned.md:54` | Re-keys `root.yaw = atan2(-dx, dy)` and resets `head.turn = 0.0` |
| Spectator duel-facing floor | **`mean_dot >= 0.35`** | `audit_ep26.py:213` | Spectators watch the duel instead of staring away |

### 4.2.2 Physics Impact Cycle (Telegraph → Hitstop → Recoil → Skid → Recovery)

Every strike in `sakuga_combat.py` executes the exact 6-stage animation physics cycle (zero cumulative `@a.layer` XY position drift — all root translation uses `_key_root_move()`):

1. **Telegraph / Windup**: `1.1–2.2 * F` coiled torso pitch/twist pullback (`A.pose(..., face="furious")`).
2. **Strike**: `1.5–2.0 * F` snap forward + ballistic COM lean + `_lunge_step()` clamped to `MIN_COMBAT_STANDOFF` + automatic `_emit_blade_smear()` (`bvfx_slash_wave`, `dur=0.22 s`, `tier="crimson"` auto-selected for `vaelkor`/`kaelos`/`abyss`).
3. **Contact Hitstop** (2-frame freeze): `a.nospring(["torso", "rarm", "larm"], ts, ts + 0.075..0.09)` (`~2.2 * F`).
4. **Follow-Through & Spring Recoil**: `a.spring_at(t_release, ["torso", "rarm", "larm"], (0.14–0.16, 0.36–0.38))`.
5. **Coulomb-Friction Knockback Skid** (`knockback_skid()`): decelerates along **`1 - (1 - u)^2.4`** (`power=2.4`, `6` linear steps) while keeping defender facing `attacker`, spawning 3 ground dust bursts at `0.06`, `0.46`, `0.88`.
6. **Recovery**: `5–6 * F` transition into poised guard (`face="determined"`), restoring `"std"` spring.

### 4.2.3 Public Choreography API (`bounce/moves/sakuga_combat.py`)

| Function | Signature / Defaults | Choreography |
|---|---|---|
| `huss_kata` | `(S, a, t0, strikes=3, gap=0.52, lunge=0.55, sfx="huss_strike", face="furious", strike_times=None)` | 3-strike greatsword kata (overhead cleave → spinning horizontal sweep → rising diagonal cut) with word-synced `strike_times` |
| `exchange_flurry` | `(S, a, b, t0, exchanges=3, gap=0.46, sfx="sword_clash")` | 4-angle `EXCHANGE_BANK` alternating attacker/defender clashes (`1.68` studs apart) with `bvfx_clash_burst` + blade smears |
| `blitz_strike` | `(S, a, target, t_hit, approach_dur=0.26, standoff=1.62, recoil=2.4, face="furious", sfx="huss_heavy")` | High-speed dash to strict face-to-face standoff, `0.085 s` hitstop, `knockback_skid` recoil |
| `blade_clash` | `(S, a, b, t_clash, hold_dur=0.85, sfx="heavy_iron_clash")` | Locks both fighters `1.84` studs apart with `16.0 Hz` strain vibration layer (`rarm.swing ±2.4°`, `torso.pitch ±1.4°`) |
| `parry_counter` | `(S, defender, attacker, t_parry, counter_delay=0.34, recoil=2.6)` | Lateral deflection → spinning counter-slash → knockback skid |
| `aerial_cleave` | `(S, a, to_xy, t_land, jump_dur=0.58, apex=3.8, sfx="earth_crater_slam")` | Parabolic sky leap (`root.z = 4 * apex * u * (1-u)`) → overhead `heaven_sever` crater slam |
| `vanguard_stance` | `(a, t, style="ready", face=None)` | Styles: `"ready"`, `"shield_wall"`, `"awe"`, `"cheer"`, `"flinch"` |
| `knockback_skid` | `(S, a, t0, dist=3.0, dur=0.44, face="shock", attacker=None)` | Hitstop + Coulomb skid + 3 dust bursts while maintaining facing |

---

## 4.3 VFX Scaling & Domain Effects (`bounce/render/blender_vfx.py`)

Active combat and domain effects use **11 native procedural EEVEE shader generators** (never opaque `.glb` meshes that block faces or break BVH caching), built from `glow_mat()`, `plasma_mat()`, and `fresnel_dome_mat()`:

### 4.3.1 All 11 Native `bvfx_*` Generators

| VFX `kind` | Key Role | Notes / Hard Bounds |
|---|---|---|
| `bvfx_slash_wave` | 3D translucent crescent blade-arc smear | `pitch_up = -48°` for `tier="heaven_sever"`; particle spawn Z capped **`min(3.5, z_h * 0.8)`** (line 616) |
| `bvfx_solar_judgment` | Towering SSS solar spear / pillar blast | Golden rank ceremony & sky strikes |
| `bvfx_severance_dome` | Ep26 Fresnel barrier dome | Crimson severance world-shift dome |
| `bvfx_calamity_beam` | Long-range boss energy beam | Boss clash / climax energy beam |
| `bvfx_sovereign_halo` | Awakening golden halo + orbiting swords | Ring-pommel evolution climax |
| `bvfx_system_holo` | Floating translucent `[SYSTEM]` hologram | Non-human alert displays |
| `bvfx_clash_burst` | Radial spark/impact shockwave burst | Triggered at weapon clashes & `exchange_flurry` hits |
| `bvfx_aura_pillar` | Vertical energy surge column | Rank awakenings / power bursts |
| `bvfx_black_flash` | Spatial-distortion jagged crimson-black lightning | Light pulse peak `220.0 W` (line 1119), `#ff1e42` rim |
| `bvfx_cursed_aura` | Hollow Fresnel cylinder + 2 counter-rotating helices + base ring | **HEIGHT CAP `h_m = min(3.5, ...)` & RADIUS CAP `r_m = min(1.25, ...)`** (lines 1125–1126) |
| `bvfx_domain_barrier` | Hemispherical Domain Expansion shell + 2 spinning ground rings | **RADIUS FLOOR `hem_rad = max(rad, 48.0)`** (line 1166) |

### 4.3.2 Ep28 Hard VFX Caps (Preventing Washouts & Camera Clipping)

Exact lines from `town-story-engine/bounce/render/blender_vfx.py`:

```python
# Line 1122-1126: bvfx_cursed_aura — prevents blinding vertical whiteout columns
h_m = min(3.5, float(e.get("height", 3.5)))
r_m = min(1.25, float(e.get("radius", 1.15)))
# Fresnel shell strength=2.2 (center_alpha=0.0, rim_alpha=0.38), helix strength=2.8, ring strength=2.8

# Line 1163-1166: bvfx_domain_barrier — prevents camera clipping outside the dome shell!
rad = float(e.get("radius", 30.0))
hem_rad = max(rad, 48.0)
# Dome Fresnel strength=2.0 (center_alpha=0.0, rim_alpha=0.35), inner rings r=10.6-11.3 & 15.6-16.5
```

- **Why `h_m <= 3.5`**: Uncapped auras (e.g., `4.8+` studs tall inside narrow medium shots) wash faces into blinding white columns under bloom. `center_alpha=0.0` keeps characters 100% crisp inside the rim-lit shell.
- **Why `hem_rad >= 48.0`**: Wide crane/establishing shots pull cameras back `20–40` studs; a `30.0`-stud hemisphere clips right through the lens and renders half-dome walls. Setting `hem_rad = max(rad, 48.0)` keeps every camera cleanly inside the dome interior.

---

## 4.4 Cinetic Cinematography (`Leonxlnx/cinetic` Integration)

### 4.4.1 `planlib.py` Shot Grammar (`townvid/shared/planlib.py`)

| Helper | Purpose | Typical Use |
|---|---|---|
| `one(at, who, size="medium", az=0.0, **kw)` | Actor-relative solo framing (`az_for(yaw)`) | Reaction, dialogue, exposition |
| `two(at, pair, size="medium", az=0.0, **kw)` | World-compass two/group shot (`world_az=True`) | Rivals, guild lineups |
| `ots(at, on, over, side="right", size=0.72, fov=52.0, move="push", amount=0.14)` | Over-the-shoulder depth framing | Threats, dialogue turns |
| `low_hero(at, who, size="medium", az=0.0, move="push", amount=0.22)` | Ground-level hero up-angle | Pillar/awakening reveals |
| `crane_wide(at, pair, az=0.0, move="pull", amount=0.16)` | High wide (`height="high", world_az=True`) | Arena establishing / isolation |
| `orbit_two(at, pair, size="medium", az=0.0)` | Dynamic orbital arc around combat pair | Standoffs & clashes |
| `sakuga_clash(at, pair, size="medium", az=0.0, dutch=6.5)` | Dutch tilt + impact shake/flash/zoom_inout | Peak combat strikes |
| `whip_to(at, who, size="medium", az=0.0, direction="auto")` | Whip-pan transition cut | Fast threat reveals |
| `fly_to(at, from_actor, to_actor, size="medium", az=12.0)` | Camera fly-through between actors | Aerial/blitz transit |
| `zolly_hero(at, who, zolly_at=None, dur=1.15, fov_delta=0.38)` | Vertigo dolly-zoom | Twist / re-hook shock |
| `bullet_cam(at, who, sm_start=None, sm_dur=0.80, orbit_deg=26.0, zoom=0.22, fstop=1.35)` | Slow-mo orbital hero camera | Flagship 12–16 climax beats |
| `snap_close(at, who, zoom_at=None, amount=0.34, az=10.0)` | Rapid punch-in zoom | Word-anchored punchlines |

### 4.4.2 Cinetic v3 Zero-Drift Post-Compositor (Ep28)

Three scripts in `townvid/episodes/028/` apply `Leonxlnx/cinetic` transitions **atomically in-place** (`tmp → os.replace`) with **`0.000 s` audio sync drift** and **`±6` frame protection** around every `QA` and `THUMB` frame:

1. `make_cinetic_manifest_ep28.py`: reads `cinetic_beats.json` + `timings.json` + `segs_cpu/*/bake.json` → emits `ep28_cinetic_manifest.json` with exact global frame indices & `protected_frames`.
2. `cinetic_post_ep28.py`: implements 5 Cinetic turns directly over `frames_cpu/0001.png..NNNN.png`:
   - `carried_cut` (Velocity Hand-Off: outgoing 4-frame push accel + incoming 4-frame landing carry)
   - `advancing_matte_domain` (`dir="expand"` / `"collapse"`, radial crimson-obsidian sweep with `#ff1e42` glowing front edge)
   - `dimensional_seam_cleave` (diagonal slash cleave revealing crimson-violet light seam)
   - `black_flash_spill` (sRGB→linear inverse-square crimson-black lightning spill + 1-frame Sakuga impact accent + pressure vignette)
   - `crimson_dawn_dissolve` (warm golden-crimson optical dissolve exiting shattered Domain)
3. `cinetic_review_ep28.py <final.mp4>`: verifies `ffprobe` PTS frame cadence (`1/24 s`, tolerance `0.004 s`) and `ffmpeg blackdetect=d=0.1:pix_th=0.05`.

### 4.4.3 Pacing & Aspect Ratio Rules (`16:9` vs `9:16`)

| Parameter | 9:16 Shorts (`build_ep27.py`) | 16:9 Longform (`build_ep28.py`) |
|---|---|---|
| **Cuts per beat** | **3–4 cuts/beat** (~54 cuts/min, `~1.05 s` median) | **2–3 cuts/beat** (~22 cuts/min, `148+` shots) |
| **Word-level motion** | Auto word-locked `pulses` every 2–3 words + `handheld_roll=0.55`/`1.25` | Breathing room on exposition, **20+ slow-mo beats** on Black-Flash / Domain shatter |
| **Render resolution** | `720x1280` (upscaled `1080x1920`) | `1280x720` (upscaled `1920x1080`) |
| **Caption safe zone** | `MarginV = 560–593` (lower-middle inside 1920 px tall frame, clear of UI bottom chrome) | Lower-third safe strip (`classic` style, clean upper sky for `HUD_COUNTERS`) |
| **Framing** | Vertical headroom tight; prioritize centered single/stacked subjects | Diagonal 3/4 two-shots (`_pair_3q`), wide architectural Domain context |

### 4.4.4 Critical `--dof 0` Guard (`blender_render.py` Exact Behavior)

Always pass **`--dof 0`** (the default in `ep28_render_daemon.py` and `local_gpu_render.py`) — **never `--dof 1`!**

Exact semantics in `town-story-engine/bounce/render/blender_render.py` (lines 10–12, 44, 629–633):

```python
DOF = float(opt("--dof", 0))  # 0 = auto from LOOK["dof"], >0 fixed f-stop, <0 off
dof_table = LOOK.get("dof")
use_dof = DOF > 0 or (DOF == 0 and bool(dof_table))
cam.data.dof.use_dof = use_dof
if DOF > 0:
    cam.data.dof.aperture_fstop = DOF
```

- **`--dof 0`** *(required Ep28 standard)*: Uses `LOOK["dof"]` automatically — **wides stay razor-sharp**, mediums apply subtle ~3 px bokeh, close-ups apply ~6 px bokeh.
- **`--dof 1`** *(bug trap!)*: Forces a **fixed physical `f/1.0` ultra-shallow aperture** across every shot, severely blurring wide combat, crowds, and backgrounds!
- **`--dof -1`**: Disables depth of field **completely** (useful if a specific shot still softens or for pure diagnostic renders).

---

## 4.5 Pre-Render Gate Loop & Local GPU Render Workflow

Never launch a multi-thousand-frame full render blind. Run these **8 deterministic gates in exact order**:

### Step 1 — Static, Facing & Anti-Twitch Audit

```bash
# A. Duel facing (dot >= 0.78), spectator facing (mean_dot >= 0.35), standoff, SFX timing
python3 studio/townvid/shared/audit_ep26.py

# B. Bake segments into segs_cpu/<i>/bake.json (16:9 @ 24fps, 4 workers)
python3 townvid/episodes/028/bake_ep28.py

# C. Surgical frame-by-frame anti-twitch check & iterative C2 auto-smoother
python3 townvid/episodes/028/verify_frames_ep28.py --fix
```

*Real Ep28 verified output (`frame_twitch_report.json`)*: `61` segments, `9,804` frames — **`initial_twitches: 350` → `total_twitches: 0`** (`root_spike: 0`, `yaw_sawtooth: 0`, `joint_snapback: 0`, `joint_1fr_pop: 0`, `face_flicker: 0`, `cam_kick: 0`).

### Step 2 — Shot Geometry & Framing Tuner (`shot_check.py` / `shot_tuner_ep28.py`)

Evaluates every beat against `<set>.collide.json` AABBs for `BLOCK`, `SETBLOCK`, `CLUTTER`, `INSIDE`, and `BACK` (face turned `> 80°` away from lens). Automatically tests `az` / `height="high"` / `size` / `bullet_time` sign-flip variants for any shot scoring `>= 1.0` and writes `shot_fix.json`:

```bash
python3 townvid/episodes/028/shot_tuner_ep28.py
# Rebuild plan.json applying shot_fix.json overrides, then re-bake modified segments:
python3 townvid/episodes/028/build_ep28.py
python3 townvid/episodes/028/bake_ep28.py
```

### Step 3 — `--smoke` Single Mid-Frame Render Test

Render 1 mid-frame per selected segment to verify Blender 4.0 GPU/EGL, shaders, textures, and lighting fast:

```bash
python3 studio/townvid/shared/local_gpu_render.py \
  --ep 028 \
  --workers 3 \
  --res 1280x720 \
  --samples 4 \
  --blur 0.0 \
  --dof 0 \
  --quality preview \
  --smoke \
  --segs 0,14,23,41,52,58,60
```

### Step 4 — `--proof-grid` All-Scenes Visual Inspection

Generate mid-frames across **ALL** scenes and assemble `all_scenes_proof.jpg` (inspect visually tile-by-tile for overlaps, facing flips, white glows, dome clipping, or dark frames!). For Ep28-style 12-frame consecutive fight motion strips (`B00`, `B23`, `B41`, `B58`), use `ep28_proof_colab.py` (writes `ep28_all_60_scenes_proof_1.jpg`, `_2.jpg`, `ep28_frame_by_frame_motion_proof.jpg`, and `luma_report.json`):

```bash
python3 studio/townvid/shared/local_gpu_render.py \
  --ep 028 \
  --workers 3 \
  --res 1280x720 \
  --samples 4 \
  --dof 0 \
  --smoke \
  --proof-grid
```

### Step 5 — Full Local GPU Render (`local_gpu_render.py`)

`studio/townvid/shared/local_gpu_render.py` (mirrored to `FVS/townvid/shared/local_gpu_render.py`) handles:
- **Longest-first scheduling**: sorts selected segments by `-bake.json` byte size so heavy fight beats start first and workers finish evenly.
- **Per-frame resume**: skips any existing frame `> 1024 B`; retries failed segments up to `--retries 3` with error logs in `<clip>/render_logs/render_err_XXX.txt`.
- **Automatic studio env vars**: exports `SEG`, `BOUNCE_FPS`, `TSE_ASPECT` (`16:9`/`9:16`), `GPU_HQ=1` (`0` with `--cpu`), `CINEMA_HQ=1`, `PAINTED=1`.
- **Conditional Linux NVIDIA EGL setup**: sets `__EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json` and prepends `/usr/lib64-nvidia` / `/usr/lib/x86_64-linux-gnu/nvidia` to `LD_LIBRARY_PATH` **only on Linux when those exact paths exist**.
- **Graceful Ctrl+C**: traps `SIGINT`/`SIGTERM` and terminates active Blender child processes cleanly.

**Complete CLI Flag Reference**:
`--ep`, `--clip`, `--workers` (default `3`), `--res` (default `720x1280` for `9:16`, `1280x720` for `16:9`), `--samples` (default `4`), `--blur` (default `0.0`), `--dof` (default `0`; `0`=auto, `>0`=fixed f-stop, `-1`=off), `--quality` (default `preview`), `--blender` (fallback `BLENDER_BIN` or `PATH`), `--fps` (default `ep_config.RENDER_FPS` or `24`), `--smoke`, `--proof-grid`, `--segs` (e.g. `0,4,12-15`), `--join`, `--cpu`, `--retries` (default `3`), `--dry-run`.

```bash
# Dry-run check first (prints exact commands without launching Blender)
python3 studio/townvid/shared/local_gpu_render.py --ep 028 --workers 3 --res 1280x720 --samples 4 --dof 0 --dry-run

# Full 16:9 Longform Local GPU render
python3 studio/townvid/shared/local_gpu_render.py \
  --ep 028 \
  --workers 3 \
  --res 1280x720 \
  --samples 4 \
  --blur 0.0 \
  --dof 0 \
  --quality preview \
  --proof-grid

# Full 9:16 Short Local GPU render (Ep27)
python3 studio/townvid/shared/local_gpu_render.py \
  --ep 027 \
  --workers 3 \
  --res 720x1280 \
  --samples 4 \
  --blur 0.0 \
  --dof 0 \
  --fps 30 \
  --proof-grid

# CPU fallback (no CUDA/EGL GPU required)
python3 studio/townvid/shared/local_gpu_render.py --ep 027 --cpu --workers 2 --res 720x1280 --samples 4 --dof 0
```

### Step 6 — Post-Render Luma Check & Targeted Pass-2 Re-Render (`--segs`)

Check `luma_report.json` (flagged in `ep28_proof_colab.py` whenever **`mean_luma < 44.0`** — dark/black frames or overly crushed night scenes, or blown-out frames near white). Fix lighting/framing/VFX on only the offending beats, re-bake them, delete their old PNGs, and run a fast **pass-2 targeted re-render**:

```bash
# Re-render only flagged segments (e.g., 12, 13, 14, 52) after fixing looks/shots
python3 townvid/episodes/028/bake_ep28.py 12 13 14 52
rm -f town-story-engine/bounce/clips/ep28_cursed_vessel/segs_cpu/{12,13,14,52}/frames/*.png
python3 studio/townvid/shared/local_gpu_render.py \
  --ep 028 \
  --segs 12-14,52 \
  --workers 3 \
  --res 1280x720 \
  --samples 4 \
  --dof 0 \
  --proof-grid
```

### Step 7 — Join Segments (`--join` → `raw.mp4`)

Concatenates all segment `seg.mp4` files (stream-copy) or falls back to `frames/*.png` (`libx264 -preset medium -crf 18 -pix_fmt yuv420p` at CFR `fps`) into `<clip>/raw.mp4`:

```bash
python3 studio/townvid/shared/local_gpu_render.py --ep 028 --join
```

### Step 8 — Cinetic Post-Pass, Master & Final QC Verification

```bash
python3 townvid/episodes/028/make_cinetic_manifest_ep28.py
python3 townvid/episodes/028/cinetic_post_ep28.py
python3 townvid/episodes/028/cinetic_review_ep28.py townvid/episodes/028/final.mp4
```

**Verified Gold-Standard Reference Metrics (`qc_report.json`)**:

| Metric | Ep27 (*Sky-Eagle Town*, `9:16`) | Ep28 (*The Zero-Energy Vessel*, `16:9`) |
|---|---|---|
| Resolution / FPS / Codec | `1080x1920`, `30/1 fps`, `h264`/`yuv420p`, `aac` | `1920x1080`, `24/1 fps`, `h264`/`yuv420p`, `aac` |
| Duration / Size | `129.133 s`, `239.28 MB` | `408.485 s`, `663.71 MB` |
| Loudness / True Peak | **`-14.0 LUFS`**, **`-1.6 dBFS`** | **`-14.0 LUFS`**, **`-1.7 dBFS`** |
| Black Frames / Gates | **`0`**, `all_gates_passed: true` | **`0`**, `all_gates_passed: true` |

---

# Part 5 — Post-Production, `rea-video` 23-Ref Laws, QC Audits, Remotion Shorts & Troubleshooting Bible

> **Empirical Sources Verified on Disk:**
> - `SKILL` = `In-This-World-Skill` (`references/24_rea_video_deep_forensics_23_refs.md`, `references/16_lessons_learned.md`, `references/18_licensing.md`)
> - `FVS` = `faceless-video-studio` (`town-story-engine/bounce/tools/grade.py`, `townvid/shared/{master,transitions,polish_and_audit,town_archetypes}.py`, `townvid/episodes/{026,027,028}/*`, `tools/{prepare,finalize,upload}_ep26_shorts.py`, `src/compositions/Ep26PosterShort.tsx`)
> - No third-party copyrighted frames, videos, or secrets are included anywhere in this document.

---

## 1. Color Grading & Zero-Drift Transitions

### 1.1 Post-Render Color Grading (`grade.py` & Ep26 v5 / Ep28 Readability Lift)

Rendering stays slightly conservative in Blender linear space so highlights never clip; final punch is applied in display (`sRGB`) space by `town-story-engine/bounce/tools/grade.py` (4-step pipeline: 1/4-scale local-contrast clarity → S-curve contrast + black point + `cv2.LUT` gamma → vibrance/saturation with green damp/warmth → non-sky warmth + optional deep-shadow cooling).

Exact `PRESETS` dictionary verified from `town-story-engine/bounce/tools/grade.py:20-32`:

| Preset | `clarity` | `clarity_sigma` | `contrast` | `black` | `gamma` | `vibrance` | `sat` | `warm` | `shadow_cool` | `green_damp` | `green_warm` | Primary Use |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`vivid`** *(default, Ep26 v5 & Ep28)* | `0.35` | `0.022` | `0.30` | `0.012` | `0.93` | `0.55` | `1.05` | `0.04` | `0.00` | `0.30` | `0.10` | `kr_longform_sakuga`, `aura_academy_awakening`, `isekai_litrpg_builder` |
| **`vivid_v1`** *(legacy)* | `0.45` | `0.022` | `0.42` | `0.025` | `1.00` | `0.75` | `1.12` | `0.05` | `0.00` | `0.30` | `0.10` | Legacy high-contrast reference |
| **`bright_blox`** *(Ep27)* | `0.32` | `0.022` | `0.28` | `0.008` | `0.88` | `0.68` | `1.12` | `0.05` | `0.00` | `0.22` | `0.08` | `bright_blox_simulator` |
| **`noir_cinema`** | `0.42` | `0.020` | `0.34` | `0.014` | `0.95` | `0.42` | `1.02` | `0.05` | `0.06` | `0.25` | `0.05` | `noir_buddy_mystery`, `urban_power_thriller` |
| **`poetic_sunset`** | `0.22` | `0.024` | `0.22` | `0.008` | `0.94` | `0.52` | `1.06` | `0.08` | `0.04` | `0.20` | `0.10` | `poetic_sunset_drama` |

**Standalone CLI (parallel multi-core, atomic `.tmp.png` → `os.replace`, skips fresh outputs > 1024 B):**
```bash
python3 "$TSE_DIR/bounce/tools/grade.py" "$CLIP/frames_raw" "$CLIP/frames_cpu" --preset vivid --jobs 8
```

**Ep26 v5 Readability Lift (Why Dark Renders Must Be Fixed at Look-Time, Not Just Graded):**
Grading cannot recover true-black crushed frames. In `studio/colab/looks_v5.py:3-22`, dark crisis looks were lifted directly in Blender EEVEE before re-rendering:
- `kr_crimson_severance_v5` (aliased onto `kr_crimson_severance`): `exposure=0.42`, `lift=(0.026, 0.008, 0.018)`, `ambient=dict(color="#a86a9a", strength=1.25)`.
- `kr_sovereign_gold_storm_v5` (aliased onto `kr_sovereign_gold_storm`): `exposure=0.42`, `lift=(0.022, 0.018, 0.028)`, `ambient=dict(color="#8a9ce4", strength=1.15)`.
- Baseline storm accent look (`looks_v5.py:16-18`): `exposure=0.30`, `lift=(0.010, 0.016, 0.030)`, `ambient=dict(color="#6a82d4", strength=0.85)`.
- **Measured result:**
  - Ep26 v5 crisis/sanctum beats rose from **`20–35 / 255` → `45–100 / 255`** graded mean luma (`v5_readability_lift.jpg`).
  - Ep28 (`kr_longform_sakuga`, floor `40.0`): **`min_luma=21.9`, `median_luma=61.5`, `true_black=0`, `crushed=0`** (moody night/storm beats allowed when `p90 >= 40.0` and `<= 30%` of samples).
  - Ep27 (`bright_blox_simulator`, floor `75.0`): **`min_luma=88.9`, `median_luma=142.6`, `true_black=0`, `crushed=0`, `below_floor=[]`**.

---

### 1.2 Zero-Drift In-Place Transitions (`transitions.py` & `cinetic_post_ep28.py`)

Both post-compositors modify sequential PNG frames **in-place using atomic temp-file replacement** (`.tmp.png` → `os.replace`) so that:
- **Exact total frame count NEVER changes** (`assert frames_after == n_total` in `transitions.py:529`).
- **Audio & subtitle sync drift is strictly `0.000 s`** against `vo.wav`, `audio_master.wav`, `timings.json`, and `overlays.ass` (unlike NLE `xfade` overlaps, which shrink video duration by transition length and silently desync every word timestamp and SFX cue after cut #1).
- **Protected QA & Thumbnail frames are untouched:**
  - `transitions.py:_load_protected_frames(clip_dir, fps, ep=None)` protects **`±4` frames** around every `ep_config.QA` and `ep_config.THUMB` timestamp (parameterized `ep=ep` instead of hardcoding `"026"`).
  - `cinetic_post_ep28.py` protects **`±6` frames** around every `protected_frames` entry in `ep28_cinetic_manifest.json`.
  - `apply_transitions_ep27.py` protects **`±5` frames** around every `ep_config.QA` timestamp and guarantees bright-blox luma stays `>= 75/255`.

#### Verified Functions in `studio/townvid/shared/transitions.py`

| Function | Signature / Role | Mechanics |
|---|---|---|
| `_load_protected_frames` | `(clip_dir: Path, fps: int, ep: str \| None = None) -> set[int]` | Loads `episodes/<ep or "026">/ep_config.py` `QA` + `THUMB`, resolves phrase timestamps via `timings.json`, protects `±4` frames around each timestamp. |
| `_apply_slash_wipe` | `(frames, cut_idx, theme, half=3) -> set[int]` | Diagonal katana wipe (`diag = 0.72*xn + 0.28*yn`), themes `crimson`, `azure_gold`, `gold`; outer + core additive energy beam. |
| `_apply_whip_pan` | `(frames, cut_idx, half=3) -> set[int]` | Horizontal ±14% `warpAffine` sweep + directional box blur (`klen` up to `37`) + chromatic aberration (`ca` up to `14 px`). |
| `_apply_crash_zoom` | `(frames, cut_idx, half=3) -> set[int]` | 4-tap radial zoom blur ramp (`1.0→1.14×` in, `1.12→1.0×` out) + subtle edge vignette at impact apex. |
| `_apply_dawn_dissolve` | `(frames, cut_idx, half=5) -> set[int]` | Smoothstep cross-dissolve + `sigma=7.0` soft bloom + warm BGR tint `(-4, 16, 28)`. |
| `_apply_sakuga_impact` | `(frames, imp_fr, protected) -> set[int]` | **2-frame** high-contrast CLAHE obsidian/white/gold silhouette + **32 radial speed lines** (`0.36/0.64` mix) followed by 1.022× golden chromatic shockwave reverb. Skips if any of `(-1, 0, +1, +2)` is protected. |
| `_apply_bullet_time_optic` | `(frames, f_idx) -> None` | Radial lens edge vignette (`14%`) + `2 px` chromatic border across `bake.json` `"slowmo"` ranges. |
| `apply_ep26_transitions` | `(clip_dir, joined_dir, fps=24) -> list[list]` | Runs Ep26 cut maps (`SLASH_WIPES`, `WHIP_PANS`, `CRASH_ZOOMS`, `DAWN_DISSOLVES`, `SAKUGA_IMPACT_BEATS`, slow-mo optics) and returns `extra_sfx` cues (`huss_blade_shear`, `whoosh_0/1`, `rune_chime`). |
| `apply_awakening_color_drain` | `(frames_dir, f_start, f_end, ramp_frames=8, keep_sat_boost=1.25, bg_sat=0.14) -> int` | Desaturates background geometry to `14%` sat while boosting high-chroma/luminous aura regions to `125%` sat (`sat > 0.42` / `val > 0.72`). |
| `apply_cinema_letterbox` | `(frames_dir, box_aspect=1.0) -> int` | Matte black top/bottom bars (e.g., `1:1` square inside `9:16` portrait for `poetic_sunset_drama` / `isekai_litrpg_builder`). |
| **`_apply_flash_cut`** | `(frames, cut_idx, tint_bgr=(235, 252, 255), half=2) -> set[int]` | `rea-video` calibrated golden/white portal flash (`alpha <= 0.92`, `goopie.yt` `2.8%` of cuts). |
| **`_apply_blur_cut`** | `(frames, cut_idx, half=3) -> set[int]` | Fast Gaussian defocus transition (`k` up to `29` odd kernel, `goopie.yt` & `itskikoblox`). |
| **`_apply_red_peril_tint`** | `(frames, f0, f1, strength=0.42) -> set[int]` | Brief crimson shock reaction wash (`BGR=(28, 32, 235)`, calibrated from `tiktokstory421` shot #30 `"appeared"`). |
| **`apply_archetype_transitions`** | `(joined_dir, clip_dir, fps=30, archetype="bright_blox_simulator", ep=None, cut_boundaries=None) -> list[list]` | Reusable archetype-driven dispatcher using empirically tuned palettes (`step=6` for `urban_power_thriller`/`isekai_litrpg_builder`, `step=9` otherwise). |

**Archetype Transition Palettes in `apply_archetype_transitions()` (`transitions.py:695-702`):**
- `bright_blox_simulator`: `["flash", "blur", "zoom", "whip"]` (`step=9`)
- `aura_academy_awakening`: `["flash", "zoom", "dissolve"]` (`step=9`)
- `noir_buddy_mystery`: `["blur", "zoom", "flash"]` (`step=9`)
- `urban_power_thriller`: `["whip", "zoom", "flash"]` (`step=6`)
- `poetic_sunset_drama`: `["dissolve", "blur"]` (`step=9`)
- `isekai_litrpg_builder`: `["whip", "flash", "zoom"]` (`step=6`)

#### Verified Cinetic v3 Turns in `townvid/episodes/028/cinetic_post_ep28.py`

Reads `ep28_cinetic_manifest.json` and operates atomically (`0.000 s` drift, `±6` protected frames, linear-light `gamma=2.2` compositing):
1. `_apply_carried_cut(cut_f, protected)` (`carried_cut`): outgoing 4 frames accelerate (`1.000 → 1.042×`), incoming 4 frames carry `55%` velocity decaying `0.62^n` (`1.030× → 1.007×`).
2. `_apply_advancing_matte_domain(cut_f, protected, radius_dir="expand")` (`advancing_matte_domain`): 9-frame radial crimson-obsidian Domain sweep (`#ff1e42` glowing front edge + `16%` interior barrier darkening).
3. `_apply_open_a_seam(center_f, protected)` (`dimensional_seam_cleave`): 6-frame diagonal slash seam (`(y/h) - (1 - x/w)`) with glowing crimson-violet linear core.
4. `_apply_black_flash_spill(center_f, protected)` (`black_flash_spill`): 6-frame sRGB→linear inverse-square crimson light spill (`1 / (0.18 + 2.4*r²)`) + 1-frame high-contrast Sakuga accent at `off == 0` + radial dark pressure vignette.
5. `_apply_dawn_dissolve(cut_f, protected)` (`crimson_dawn_dissolve`): 11-frame Gaussian optical bloom (`sigma² = 10`) in linear light (`+0.36 R, +0.20 G, +0.10 B`).

---

## 2. `rea-video` 23-Reference Empirical Laws

> Source: `SKILL/references/24_rea_video_deep_forensics_23_refs.md` — **23 MP4 files**, **11 creators**, **638.4 MB**, **2,656.1 s (44.3 min)**, `720×1280 @ 30.0 fps`.
> Neural decomposition stack: `UVR-MDX-NET-Inst_HQ_3.onnx` + `bandit-v2-multi.onnx` + `SenseVoice-small-int8` + `pyannote-segmentation-3.0 / 3D-Speaker CAM++` + `RapidOCR` (`en_PP-OCRv4_rec_mobile.onnx`) + **mandatory by-eye review of all 11/11 creators** (`22/23` are 100% 3D Roblox captures; `1/23` `reorlxoxo_DhDnPqzRhgO_1` is hybrid 3D + City Bus Manager gameplay).

### 2.1 Five Universal Production Laws

1. **`BeatSync = False` on `23 / 23` reference videos (`0%` cut to beats).**
   Every viral video cuts on **spoken words, prop reveals, reaction close-ups, and visual gags** — never on a musical beat grid. Music is emotional punctuation, and **silence** is the loudest transition.
2. **Active `SenseVoice` Speech Rate: `3.1–3.85 wps`, median `3.4 wps` (NOT `4.3 wps`).**
   Legacy `4.3 wps` (`258 WPM`) was far too rushed. Measured medians by archetype: `aura_academy 3.15`, `bright_blox 3.35`, `poetic_sunset 3.60`, `urban_thriller 3.70`, `isekai_litrpg 3.80`, `noir_buddy 3.85` (only the 45 s `reorlxoxo` promo hit `4.25 wps`).
3. **`BandIt v2` Isolated SFX Density: `2.44–5.50 / 10s` (`22 / 23` active; `3×–5×` higher than silence-gap detection).**
   SFX land **within `±50 ms`** of cuts, prop reveals, text/sticker pops, and twist lines (`venomx.blox`: `46/62` aligned to pops; `tiktokstory421`: `15/19`; `jaynonimation`: `11/26`; `bright_blox`: `294` aligned).
4. **UVR `music − vocals` Balance & Silence Notches.**
   - **`bright_blox_simulator` sweet spot (`9/9` story vids):** **`-9.6` to `-13.0 dB`**, median **`-11.9 dB`**.
   - **`itskikoblox` (`noir_buddy_mystery`):** music completely silent for first `94 s` (`86%`), drops orchestral score at climax with `0.3–0.6 s` cuts.
   - **`jaynonimation` (`isekai_litrpg_builder`):** drops completely silent during `46–64 s` city-build montage so hammer/rumble/ding SFX carry rhythm.
   - **`idlemerchantrng` (`aura_academy_awakening`):** 3 waveform-floor silence notches (`39.5 s`, `80.5 s`, `98 s`) right before twists.
   - **`tiktokstory421`:** music only in `0–12 s` hook, then pure voice + SFX booms through showdown.
5. **Loudness Master Target: `-14.0 LUFS` / `-1.7 dBFS` True Peak (Ep28 verified).**
   - `master.py:335-352` runs two-pass EBU R128 `loudnorm=I=-14.0:TP=-1.8:LRA=9:linear=true` preceded by `acompressor=threshold=-18dB:ratio=2.8:attack=6:release=90` and followed by `alimiter=limit=0.83:level=false`.
   - Measured verified masters: Ep28 = **`-14.0 LUFS / -1.7 dBFS`**, Ep27 = **`-14.0 LUFS / -1.6 dBFS`**, Ep26 Shorts (all 4 parts) = **`-14.05` to `-14.06 LUFS / -1.57` to `-1.92 dBFS`**.

### 2.2 `BandIt v2` Isolated SFX Density by Archetype (from `references/24_*`)

| Archetype | Reference Creator(s) | Isolated SFX/10s | `Effects − Vocals` (dB) | `Music − Vocals` (dB) | Notes |
|---|---|---:|---:|---:|---|
| `urban_power_thriller` | `venomx.blox` (`n=1`) | **`5.50`** | `-10.0` | `-6.7` | 62 events; 46/62 directly on text/sticker pops |
| `bright_blox_simulator` | `goopie.yt`, `jexarioo`, `reorlxoxo` (`n=12`) | **`3.54`** median (`0.73–5.70`) | `-24.9` | **`-11.9`** (`-9.6` to `-13.0` story vids) | 294 events aligned to text pops |
| `aura_academy_awakening` | `idlemerchantrng`, `tiktokstory421`, `voxelaura1` (`n=5`) | **`3.48`** median (`0.36–4.55`) | `-16.2` | `-12.0` | 3 waveform-floor silence notches in `idlemerchantrng` |
| `isekai_litrpg_builder` | `jaynonimation` (`n=1`) | **`3.33`** | `-19.7` | `-3.6` | 11/26 aligned to subtitle pops; silent `46–64 s` build |
| `poetic_sunset_drama` | `niko.xanimation` / `crazy_towns` (`n=2`) | **`3.10` / `0.00`** | `-17.4` / `-63.7` | `-9.2` (`-7.2` / `-11.3`) | Ambient harbor/bell/wind foley vs pure score |
| `noir_buddy_mystery` | `itskikoblox` (`n=2`) | **`2.44`** (`2.28–2.61`) | `-14.4` (`-10.1` / `-18.7`) | `+0.3` *(climax burst)* | Silent first 86%; punchiest hits in corpus |

### 2.3 Complete Calibrated `CAPTION_STYLE` Table (Verified from `master.py:140-255` & `references/24_*`)

| `CAPTION_STYLE` | Aspect | Primary Hex (ASS BGR) | Outline Hex | Font & Size (`px`) | Stroke / Outline (`px` & ratio) | `MarginV` (`px`) | Words / Case | Entrance Animation |
|---|---|---|---|---:|---:|---:|---|---|
| **`goopie_pop`** | `9:16` | **`#e0f72a`** (`&H002AF7E0&`) | `#040608` (`&H00080604&`) | `Fredoka` / `Montserrat ExtraBold`, **`122 px`** *(6.48% of 1920)* | `10 px` *(ref ratio `0.035`)* | **`572`** *(7/10 refs at `569–575`)* | `1` word, `lowercase` *(keeps `I`, `$`, digits, `PROPER_NOUNS`)* | **87% cut-in** (`1315/1511`); pop only if `POP_ANIM=True` |
| **`goopie_pop`** | `16:9` | `#e0f72a` (`&H002AF7E0&`) | `#040608` | `68 px` | `6 px` | `72` | `1` word, `lowercase` | Cut-in (opt-in `POP_ANIM`) |
| **`aura_white_pop`** | `9:16` | **`#fafbfc`** (`&H00FCFBFA&`) | `#050505` (`&H00050505&`) | `Montserrat ExtraBold`, **`98 px`** *(5.12% of 1920)* | `9 px` *(ref ratio `0.040`)* | **`593`** | `1` word, `lowercase` | **89% cut-in**; pop only if `POP_ANIM=True` |
| **`aura_white_pop`** | `16:9` | `#fafbfc` (`&H00FCFBFA&`) | `#050505` | `60 px` | `6 px` | `68` | `1` word, `lowercase` | Cut-in (opt-in `POP_ANIM`) |
| **`kiko_cinema`** | `9:16` | **`#f5d44a`** (`&H004AD4F5&`) | `#0e060a` (`&H000A060E&`) | `Montserrat ExtraBold`, **`84 px`** *(ref 3.92%)* | **`12 px`** *(ref ratio **`0.080`**, 2.3× thicker!)* | **`560`** | `1–3` words (`max_chars=18`), `UPPERCASE` *(longest word accented `&H0042B9F5&`)* | Subtle scale pop (`82%→108%→100%`) |
| **`kiko_cinema`** | `16:9` | `#f5d44a` (`&H004AD4F5&`) | `#0e060a` | `62 px` | `7 px` | `66` | `1–3` words (`max_chars=24`), `UPPERCASE` | Subtle scale pop (`88%→105%→100%`) |
| **`poetic_glow`** | `9:16` | **`#f4fafc`** (`&H00FCFAF4&`) | **`#2351bb`** (`&H00BB5123&` cobalt glow) | `Montserrat ExtraBold`, **`78 px`** | `6 px` | **`585`** (`LETTERBOX="1:1"`) / **`294`** (full frame) | `1` word, `lowercase` | Soft glow fade (`\blur2\fscx92→100\fad(35,45)`) |
| **`poetic_glow`** | `16:9` | `#f4fafc` | `#2351bb` glow | `58 px` | `6 px` | `66` | `1` word, `lowercase` | Soft glow fade |
| **`classic`** | `16:9` | `#ffffff` (`&H00FFFFFF&`) + Gold/Green/Red keywords | `#000000` | `Montserrat ExtraBold`, **`62 px`** | `6 px` | **`66`** | `1–3` words (`max_chars=24`), `UPPERCASE` | Scale pop (`88%→105%→100%`, `0–70–125 ms`) |
| **`classic`** | `9:16` | `#ffffff` + keyword colors | `#000000` | `Montserrat ExtraBold`, **`96 px`** | `9 px` | **`370`** | `1–2` words (`max_chars=14`), `UPPERCASE` | Scale pop (`82%→108%→100%`, `0–80–135 ms`) |

*Keyword override colors in `master.py:37-54`: `GOLD=&H0000D4FF&`, `GREEN=&H005BFF2E&`, `RED=&H003B3BFF&`, `WHITE=&H00FFFFFF&`, `CYAN=&H00FFDF38&`. `goopie_pop` keeps green/red on `+$`/`-$` & keyword hits, defaulting to `#e0f72a`.*

### 2.4 `TIME_CARDS` Top-Band Callout Styling (`master.py:56, 277-289`)

Configured per episode via `TIME_CARDS` list in `ep_config.py` as tuples `(phrase_tokens, label, duration_s=1.6, ass_hex="&H0051F8F8&")`:
- Default color: **`#f8f851`** bold yellow (`&H0051F8F8&` ASS BGR) with `#080808` border (`\bord10\shad4`), matching `goopie.yt` `DAY 1`, `DAY 2`, `DAY 3`, `6 YEARS`, `1 WEEK LATER`, `1 HOUR`, `2 HOURS` and `idlemerchantrng` frame-0 sky title cards (`phrase_tokens=[]` anchors at `t=0.0 s`).
- Placement (`\an8` top-center, `Layer 3`, `HudStat` style):
  - **`16:9` (`1920×1080`):** `fs=76`, `pos(960, 64)`, `\fad(0,180)`
  - **`9:16` (`1080×1920`):** `fs=128`, `pos(540, 160)`, `\fad(0,180)`

### 2.5 All 7 Archetypes in `town_archetypes.py` (6 `rea-video` 9:16 Archetypes + `kr_longform_sakuga` 16:9 Flagship)

`studio/townvid/shared/town_archetypes.py` exposes `ARCHETYPES` (7 keys total — **note:** 6 empirically measured `9:16` reference archetypes plus the `16:9` `kr_longform_sakuga` flagship benchmark). `polish_and_audit.py` reads the archetype to set thresholds across Gates 01–12; `master.py` consumes `ASPECT`, `CAPTION_STYLE`, `LETTERBOX`, `MUSIC_DB`, `TIME_CARDS`, and `POP_ANIM` via `ep_config.py`.

| Archetype Key | Aspect / FPS / Letterbox | Target WPM (`wps_ref`) | Cuts/min (`max_shot_s`) | `luma_floor` | `sfx_per_10s` (`BandIt_ref`) | `music−vocals` dB | `caption_style` (`MarginV`) | `look_default` | Speakers |
|---|---|---|---|---:|---:|---:|---|---|---|
| `bright_blox_simulator` | `9:16` / `30` / `None` | `196.0` (`3.35`) | `41.8` (`2.4 s`) | `75.0` | `6.2` (`3.54`) | `-11.9` | `goopie_pop` (`572`) | `bright_blox_goopie` | `1–3` |
| `aura_academy_awakening` | `9:16` / `30` / `None` | `198.0` (`3.15`) | `33.4` (`2.8 s`) | `48.0` | `5.5` (`3.48`) | `-12.0` | `aura_white_pop` (`593`) | `anime_day` | `1–4` |
| `noir_buddy_mystery` | `9:16` / `30` / `None` | `166.0` (`3.85`) | `46.2` (`2.3 s`) | `42.0` | `9.3` (`2.44`) | `+0.3` *(climax)* | `kiko_cinema` (`560`) | `kiko_noir_lantern` | `3–5` |
| `urban_power_thriller` | `9:16` / `30` / `None` | `218.0` (`3.70`) | `11.0` (`14.2 s`) | `45.0` | `6.0` (`5.50`) | `-6.7` | `aura_white_pop` (`576`) | `urban_spark_night` | `1–2` |
| `poetic_sunset_drama` | `9:16` / `30` / `"1:1"` | `195.0` (`3.60`) | `30.4` (`5.2 s`) | `42.0` | `4.0` (`1.55`) | `-9.2` | `poetic_glow` (`585`) | `sunset_poetic_lake` | `1–2` |
| `isekai_litrpg_builder` | `9:16` / `30` / `"1:1"` | `212.0` (`3.80`) | `30.9` (`4.8 s`) | `45.0` | `5.5` (`3.33`) | `-3.6` | `kiko_cinema` (`575`) | `dusk` | `2–3` |
| **`kr_longform_sakuga`** *(Ep26/Ep28)* | `16:9` / `24` / `None` | `175.0` (`n/a`) | `16.5` (`4.2 s`) | `40.0` | `6.5` (`n/a`) | `-9.0` (`bgm_gap_db`) | `classic` (`66`) | `kr_storm_night` | multi-cast |

CLI helper: `python3 townvid/shared/town_archetypes.py --list` | `--blueprint <arch> --duration 120` | `--validate script.txt --archetype <arch>`.

---

## 3. Frame-by-Frame Verification & All 12 `polish_and_audit.py` Gates

### 3.1 `verify_frames_ep28.py --fix` (Pre-Render Anti-Twitch Gate)

Scans **every consecutive triplet `(f-1, f, f+1)`** across all `segs_cpu/*/bake.json` files for **6 glitch classes** (`townvid/episodes/028/verify_frames_ep28.py:4-12`):
1. `root_spike` — 1-frame root teleport (`> 0.22 st` off midpoint while `dist(p0, p2) < 0.14 st`). Fixed to linear midpoint.
2. `yaw_sawtooth` — unwrapped yaw reversal `> 8°` both into and out of frame `f`. Fixed to neighbor average.
3. `joint_snapback` — true 1-frame limb pop-and-return `> 16°` both ways. Smoothed `0.25*v0 + 0.50*v1 + 0.25*v2`.
4. `joint_1fr_pop` — instant `> 68°` single-frame pose snap outside camera cuts (`dist(cam_pos) > 1.8`). Spread across 3 frames (`0.70/0.30` and `0.30/0.70`).
5. `face_flicker` — 1-frame face/viseme decal flicker (`f0 == f2 != f1`). Snapped to `f0`.
6. `cam_kick` — intra-shot camera position spike (`> 0.35 st` off midpoint while `dist(p0, p2) < 0.45 st`, excluding cut frames). Fixed to midpoint.

With `--fix`, runs **up to 8 atomic smoothing passes** (`.json.tmp` → `replace`) until `TOTAL_TWITCHES == 0`.
- **Verified Ep28 result (`frame_twitch_report.json`):** `61` segments, `9,804` frames, `initial_twitches=350` → **`TOTAL_TWITCHES=0`** across all 6 categories.

### 3.2 `cinetic_review_ep28.py` (Final MP4 Cadence, Black-Frame & Stream Sanity)

Runs `ffprobe` + `ffmpeg blackdetect=d=0.1:pix_th=0.05` against `final.mp4` and writes `cinetic_review.json`:
- **Trailing CSV comma fix (`cinetic_review_ep28.py:23`):** newer `ffprobe -of csv=p=0` emits trailing commas on frame rows (`"0.041667,"`), so lines are parsed via:
  ```python
  pts = [float(ln.strip().rstrip(",")) for ln in pr.stdout.splitlines() if ln.strip().rstrip(",") and ln.strip().rstrip(",") != "N/A"]
  ```
- Fails (`exit 1`) if `cadence_errs > 0` (`|Δpts - 1/24| > 0.004 s`) or `black_intervals > 0`.
- **Verified Ep28 result (`cinetic_review.json`):** `1920x1080`, `24/1`, `408.485s`, `frames_probed=9803`, **`cadence_errs=0`**, **`black_intervals=0`**, `audio_sr=48000`, `audio_ch=2`, `695.95 MB`.

### 3.3 Complete Verbatim Table of All 12 `polish_and_audit.py` Gates

Verified directly from `FVS/townvid/shared/polish_and_audit.py:111-658`. **Target exit state: `PASS=12 WARN=0 FAIL=0` (exit code `0`).**

| # | Exact Gate Name | Metric & Source | Exact `PASS` Threshold | `WARN` / `FAIL` Behavior | Auto-Fix Recipe |
|---:|---|---|---|---|---|
| 01 | `01_cold_open_hook` | `first_word_s`, `b0_max_move`, `b0_early_vfx` (`timings.json`, `bake 0`, `plan.json`) | `first_word_s <= hook_first_word_max_s + 0.05` **AND** (`b0_max_move >= 1.5` or `b0_early_vfx >= 1` or `>=1` prop or `>=2` `do` actions) | Either true → `WARN`; neither → `FAIL` | Trim leading VO silence `<= 0.12 s` (or splice `huss_cc_0..2` before `"In"`) + fire Beat 0 action/VFX at `w0`. |
| 02 | `02_pacing_and_twist_pause` | `WPM`, **`wps_ref`**, `max_back_half_gap`, `max_gap`, `dur` (`timings.json`) | `wpm_lo - 10 <= WPM <= wpm_hi + 10` **AND** `max_back_half_gap >= 0.30 s` **AND** `max_gap <= 3.5 s` | Outside → `WARN` (`<5` words → `FAIL`) | Adjust resample lift / speech rate toward `wps_ref` and insert `0.65–1.15 s` pause before twist. |
| 03 | `03_cut_density_and_shot_length` | `cuts`, `cuts/min`, `long_static_shots` (`bakes` / `plan.json`) | `cpm >= 0.65 * cuts_per_min_target` **AND** `len(long_shots) <= 4` *(shot `> max_shot_s + 1.5` without `slowmo`)* | `>= 0.7 * min_cpm` → `WARN`; lower → `FAIL` | Add reaction punch-ins / OTS cuts so every beat has `>= 2` shots or continuous dolly/orbit. |
| 04 | `04_zero_statue_windows` | `0.8 s` rolling windows (`step 0.6 s`) checking joint/yaw `>= 1.4°`, disp `>= 0.07 st`, `_talk_`, or `still_actors` | `active_pct >= 95.0%` | `85.0–94.9%` → `WARN`; `< 85.0%` → `FAIL` | Enable `r6_alive.living_hold_layer` + speaking gestures across all beats. |
| 05 | `05_combat_facing_and_standoff` | Combat verbs (`exchange_flurry`, `blitz_strike`, `blade_clash`, `parry_counter`, `slap`): pair distance & forward dot | `bad_standoff == 0` (`min_d >= 1.25 st`), `facing_errs <= 1` (`da>=0.72 & db>=0.72` on `>=80%` frames), `spec_errs <= 1` (duel spectators avg dot `>= 0.30`) | Exceeding → `FAIL` | Run `r6_alive._enforce_duel_facing()` and clamp `MIN_COMBAT_STANDOFF = 1.62` in `sakuga_combat.py`. |
| 06 | `06_camera_framing_and_obstruction` | `shotcheck.json` (`ep_dir`, `studio/colab`, or `clip_dir`) | `0` hard tags: `BLOCK`, `SETBLOCK`, `CLUTTER`, `INSIDE`, `CHECKFAIL` *(benign `MILD BACK/TINY` ignored)* | Missing file → `WARN`; any hard tag → `FAIL` | Run `shot_tuner.py` → `shot_fix_vN.json`, rebuild episode, re-run `shotcheck_all.py`. |
| 07 | `07_dialogue_lipsync_and_faces` | `_talk_` visemes on quoted `"..."` dialogue beats & `[SYSTEM]` beats | `[SYSTEM]` has `0` visemes; every voiced quoted beat has `>= 2` distinct `_talk_` visemes | No bakes → `WARN`; any error → `FAIL` | Apply `lip_sync.py` RMS-gated visemes strictly on quoted spans (never `[SYSTEM]`). |
| 08 | `08_vfx_readability` | Count of `bvfx_*` effects & `bvfx_aura_pillar` `radius` | `0` oversized pillars (`radius <= 2.05`) | Any `radius > 2.05` → `WARN` | Clamp aura pillar radius `<= 1.6–2.0`, use hollow `fresnel_dome_mat` (`use_backface_culling=True`). |
| 09 | `09_mobile_luma_floor` | Up to 64 sampled frames (`frames_cpu`/`frames` or `final.mp4`/`out.mp4`): `min_luma`, `median_luma`, `p90` | `true_black == 0` (`m<3`), `crushed == 0` (`m<14 & p90<35`), `med_luma >= floor`, and either `0` below floor OR (`floor <= 50`, all below-floor have `p90 >= 40`, `dark_ratio <= 0.30`) | Soft breach (`med >= 0.85*floor`, `dark_ratio <= 0.35`, `crushed <= 1`) → `WARN`; else `FAIL` | Lift set exposure/ambient in `looks_v5.py`/`sets.py` and re-render dark segments via pass-2 `--segs`. |
| 10 | `10_sfx_density_and_music_dynamics` | `sfx.json` count/10s vs `sfx_per_10s_target` (also prints **`BandIt_ref`**) + music configured | `per_10s >= 0.60 * sfx_per_10s_target` **AND** `has_music == True` | Otherwise → `WARN` | Add transition/impact/UI cues to `EXTRA_SFX` + configure music phases & `silence_drop` in `ep_config.py`. |
| 11 | `11_captions_safe_zone` | `overlays.ass`: `SubPop` `MarginV` (prints **`ref`** = `caption_margin_v_1920`) & `Dialogue: 1,` count | `margin_v >= min_mv` (`50` for `16:9`, `320` for `9:16`) **AND** `dlg_lines >= 10` | Missing ASS → `WARN`; breach → `FAIL` | Run `master.py` `build_ass()` with safe `MarginV` (`>= 66` wide / `>= 370` portrait; calibrated `560–593`). |
| 12 | `12_broadcast_master_qc` | `qc_report.json` from `master.py` | `all_gates_passed == True` **AND** `black_frames == 0` **AND** `-15.5 <= integrated_lufs <= -12.5` | Missing JSON → `WARN`; breach → `FAIL` | Re-run `master.py` two-pass `loudnorm` and inspect dark/black frames. |

> **Verified Ep28 & Ep27 Outputs:** Both episodes achieved **`SUMMARY: PASS=12 WARN=0 FAIL=0`**. Note that `polish_and_audit.py` displays the `rea-video` reference tags `wps_ref`, `BandIt_ref`, and `MarginV ref` in Gates 02, 10, and 11 for direct human/agent comparison.

---

## 4. Remotion 9:16 Black Poster Shorts Pipeline

Converts a single `16:9` longform episode (`final.mp4` + baked `segs_cpu/*/bake.json`) into **4× `1080×1920` `9:16` OLED-black Mondo poster Shorts** with Episode/Part numbering, live HUD telemetry, 4-part progress pills, and staggered cliffhanger end cards.

**Real Tools (synced to `SKILL/studio/tools/` from `FVS/tools/`):**
1. `prepare_ep26_shorts.py` — slices `final.mp4` at exact baked beat frame boundaries into `public/ep26_shorts/part{1..4}_source.mp4` (`1080×608` Lanczos, `24 fps`, `-crf 15 -g 24`, micro `afade` `0.015 s` in / `0.015–0.035 s` out), verifies exact `nb_frames` with `ffprobe`, and writes `src/data/ep26-shorts.json`.
2. **Remotion Render** (`src/compositions/Ep26PosterShort.tsx`, Remotion `4.0.484`, via `scripts/render-remotion.mjs` with headless `--gl=swangle` auto-config on Linux without `DISPLAY`).
3. `finalize_ep26_shorts.py` — runs two-pass EBU R128 **`loudnorm=I=-14.0:TP=-1.5:LRA=11:linear=true`** (`-c:v copy`, AAC `192k`, `48 kHz`), enforces strict QC (`1080×1920`, `24/1`, `h264`/`aac`, `dur_diff <= 0.10 s`, `-14.6 <= LUFS <= -13.4`, `TP <= -1.0`), builds a 3×4 **12-panel contact sheet** (`ep26_shorts_9x16_contact_sheet.jpg`: Start / Mid / Cliff), writes `shorts_post_copy.md` (titles, hashtags, 6–12 h cadence, **CC BY 4.0 credit block**), and saves `qc_shorts_report.json`.
4. `upload_ep26_shorts.py` — idempotent `gdrive` upsert of all 4 MP4s + contact sheet + post copy + QC JSON into `Shorts_9x16_4Parts` Drive subfolder, writing `drive_upload_shorts.json`.

**Verified `Ep26PosterShort.tsx` Layout & Safe-Zone Spec (`1080×1920 @ 24 fps`):**
- **Background:** `#000000` OLED black + breathing act-tinted radial glow + `14 px` halftone dot matrix (`rgba(255,255,255,0.055)`) + 14 deterministic SVG drifting embers.
- **Outer Poster Frame:** `top: 204`, `left: 16`, `right: 16`, `bottom: 400` (`borderRadius: 22`).
- **Top Safe-Zone Masthead:** `top: 228`, `height: 356` (`y >= 220` clears Shorts/TikTok/Reels top chrome) — bold Episode & Part numbering + chapter label (`ArchivoBlack`, `InstrumentSerifItalic`, `JetBrainsMonoVar`, `InterVar`).
- **Center 16:9 Cinema Viewport:** `1040×585` at `top: 608`, `left: 20` framed by 4 corner L-brackets (`36×36 px`, `4 px` accent stroke).
- **Lower Telemetry HUD & 4-Part Tracker:** `top: 1226`, `height: 262` (`y <= 1488`, `x <= 924` clears right-side Shorts buttons & bottom description UI) — live beat-synced status rows + 4-part `PT 1..PT 4` progress strip that crossfades into the **final `3.8 s` cliffhanger CTA banner**.
- **Verified Ep26 Shorts Output (`qc_shorts_report.json`):**
  - Part 1: `124.97 s` (`2998` fr), `58.8 MB`, `-14.05 LUFS / -1.68 dBFS` (`PASS`)
  - Part 2: `110.805 s` (`2658` fr), `53.87 MB`, `-14.05 LUFS / -1.77 dBFS` (`PASS`)
  - Part 3: `129.728 s` (`3112` fr), `71.62 MB`, `-14.06 LUFS / -1.92 dBFS` (`PASS`)
  - Part 4: `101.952 s` (`2446` fr), `55.24 MB`, `-14.05 LUFS / -1.57 dBFS` (`PASS`)

---

## 5. Running `rea-video` Locally on CUDA GPU

No Colab session is required when you have a local NVIDIA GPU. Run `JuneYaooo/rea-video` in its **own isolated venv** (never mix with Blender or TTS venvs!) so `opencv` and `onnxruntime-gpu` versions never collide.

```bash
# 1. Create isolated rea-video venv OUTSIDE the git repos
mkdir -p ~/rea_work/refs ~/rea_work/out
python3 -m venv ~/rea_work/.venv
source ~/rea_work/.venv/bin/activate

# 2. Install rea-video + CUDA ONNX Runtime + headless OpenCV fix
git clone https://github.com/JuneYaooo/rea-video ~/rea_work/rea-video
pip install --upgrade pip
pip install -e "~/rea_work/rea-video[ocr,asr]"
pip uninstall -y opencv-python opencv-contrib-python || true
pip install --force-reinstall opencv-python-headless onnxruntime-gpu

# 3. Verify GPU provider & cv2.cvtColor
python3 -c "import cv2, onnxruntime as ort; assert hasattr(cv2,'cvtColor'); print('ORT:', ort.get_available_providers())"
```

**Full Neural Stack Enabled Locally:**
- `UVR-MDX-NET-Inst_HQ_3.onnx` (`vocals.wav` & `music.wav` separation)
- `bandit-v2-multi.onnx` (`effects.wav` isolated SFX + pop alignment `dt`)
- `SenseVoice-small-int8` (`sherpa-onnx` ASR + active `rate` wps, `F0`, `range_st`)
- `pyannote-segmentation-3.0 + 3D-Speaker CAM++` (speaker count, turns, overlaps)
- `RapidOCR` (`en_PP-OCRv4_rec_mobile.onnx`) — **CRITICAL:** enable GPU acceleration (`EngineConfig.onnxruntime.use_cuda=True`) to avoid the **9.5 min/video CPU bottleneck**!

**Mandatory Parsing Fix for `aggregate_rea.py`:**
In newer `rea-video` JSON outputs, `summary["production_mix"]` can be a **`list` of dicts** (e.g. `[{"label": "cg_3d", "share": 0.91}, ...]`) rather than a `{label: share}` dict. Always guard against `AttributeError: 'list' object has no attribute 'items'`:
```python
pm = summary.get("production_mix") or {}
if isinstance(pm, list):
    pm = {item.get("method") or item.get("label"): item.get("ratio") or item.get("share", 0.0) for item in pm if isinstance(item, dict)}
```

**Git Hygiene:** Keep all downloaded third-party reference `.mp4` files, extracted `storyboard.jpg`, `audio.png`, and neural stems **strictly in `~/rea_work/` (outside all git repos)** — commit only aggregated telemetry markdown tables and original summary charts!

---

## 6. 25-Entry Bug-to-Fix Troubleshooting Bible

| # | Bug / Failure | Symptom | Root Cause | Exact Fix (File / Command) |
|---:|---|---|---|---|
| **01** | `proplib.py` glTF white-glow washout | Non-emissive `.glb` props blow out into solid white glowing blobs | Boosting Principled BSDF `Emission Strength` unconditionally hits materials with default `0.0` strength / black emission | Guard verified in `bounce/render/proplib.py:745`: `if ec and es and es.default_value > 0.05 and sum(ec.default_value[:3]) > 0.08: es.default_value = 2.25 if is_fx else 1.75` |
| **02** | `--dof 1` accidental extreme blur | Every wide and medium shot renders heavily blurred / out of focus | In `blender_render.py:44`, `DOF = float(opt("--dof", 0))`: `0` = auto from look, `> 0` = **fixed f-stop** (so `--dof 1` forces f/1.0!), `< 0` = off | Always pass **`--dof 0`** (auto per shot size from look) or `--dof -1` (completely off) in `local_gpu_render.py` / `blender_render.py` |
| **03** | `blender_vfx.py` aura height washout | Character disappears inside towering glowing aura tube | Oversized aura height (`> 3.5 m`) & radius (`> 1.25 m`) wash out face/torso silhouettes | Clamp in `bounce/render/blender_vfx.py:1125-1126`: `h_m = min(3.5, float(e.get("height", 3.5)))`, `r_m = min(1.25, float(e.get("radius", 1.15)))`, `center_alpha=0.0` |
| **04** | `blender_vfx.py` domain hemisphere edge clipping | Camera pans expose dark seam / flat edge clipping inside Domain Expansion | Domain hemisphere radius `< 48.0` collides with wide-angle orbit cameras | Clamp in `bounce/render/blender_vfx.py:1166`: `hem_rad = max(rad, 48.0)` and `m.use_backface_culling = True` (`line 193`) |
| **05** | `cinetic_review_ep28.py` trailing CSV comma parse error | `ValueError: could not convert string to float: '0.041667,'` | Newer `ffprobe -of csv=p=0` appends trailing commas on frame timestamp rows | Strip commas in `cinetic_review_ep28.py:23`: `ln.strip().rstrip(",")` and skip `"N/A"` |
| **06** | Stray background walkers photobombing close-ups | Random town NPCs wander through solemn JJK/duel beats | Default ambient crowd life enabled on dramatic/interior/duel beats | Explicitly set **`life=[0, 0]`** on beat specs in `build_ep28.py` (`lines 150, 181, 201, ...`) |
| **07** | Competing `root.yaw` writers (Rule #4) | Characters twitch, sawtooth, or spin 358° during slow-mo orbits | Dialogue facing, `turn`, and combat solver all write conflicting keys to `root.yaw` | Enforce single `root.yaw` owner via `_is_free(occ, t_a, t_b)` in `r6_alive.py` + shortest-arc `_unwrap_yaw()` in `sakuga_combat.py` |
| **08** | Fighters swinging at empty air (`dot < 0.78`) | Melee slashes miss opponent sideways after dashes/recoils | Yaw not re-locked to opponent's updated `(tx, ty)` position | Run `r6_alive._enforce_duel_facing()` every `0.08 s` (`dot < 0.86` snaps `atan2(-dx, dy)` + resets `head.turn = 0.0`); verify Gate `05` |
| **09** | Character torso/blade clipping in melee | Attackers phase through defenders (`0.4 st` overlap) | Unclamped lunge travel distance | Clamp **`MIN_COMBAT_STANDOFF = 1.62`** (`1.68` flurry, `1.84` clash, `>= 1.25` audit floor) in `sakuga_combat.py` + `reorient_combatants_after_declip()` |
| **10** | `rea-video` `cv2` missing `cvtColor` | `AttributeError: module 'cv2' has no attribute 'cvtColor'` | Multiple `opencv-python` / `opencv-python-headless` / `contrib` wheels overwrite each other's namespace | `pip uninstall -y opencv-python opencv-contrib-python && pip install --force-reinstall opencv-python-headless` inside isolated `~/rea_work/.venv` |
| **11** | `rea-video` RapidOCR CPU bottleneck (9.5 min/vid) | Batching 23 videos takes hours on CPU | RapidOCR defaults to `CPUExecutionProvider` even on CUDA hosts | Install `onnxruntime-gpu` and pass **`EngineConfig.onnxruntime.use_cuda=True`** (verify `CUDAExecutionProvider` in `ort.get_available_providers()`) |
| **12** | `aggregate_rea.py` `production_mix` `AttributeError` | `'list' object has no attribute 'items'` | Newer `rea-video` emits `summary.production_mix` as a list of dicts rather than a dict | Normalize `if isinstance(pm, list): pm = {d.get("method") or d.get("label"): ...}` before iterating |
| **13** | `Qwen3-TTS` `flash_attention_2` crash on Turing/RTX | `ImportError: flash_attn` or unsupported `sm_75` kernel crash | T4 / RTX 20-series / systems without compiled `flash_attn` cannot use FA2 | Load with **`dtype=torch.float16, attn_implementation="sdpa"`** (verified in `build_voice_ep28_colab.py:122-127`) |
| **14** | `create_voice_clone_prompt()` signature mismatch | `TypeError: unexpected keyword argument 'x_vector_only_mode'` | API differs across `qwen-tts` versions | Dynamically inspect with `inspect.signature(model.create_voice_clone_prompt)` (`build_voice_ep28_colab.py:143-151`) and `generate_voice_clone` (`line 128`) |
| **15** | TTS hallucination / truncation / skipped words | Garbled acronyms (`"ACHIEVED"` → `"Akeyved"`), dropped words, or PyAV `metadata_errors` crash | Neural TTS misreads ALL-CAPS or gets stuck on bad seeds; PyAV crashes decoding WAV files | Normalize via `clean_say()` / `_decap()`, run **`faster-whisper` (`base.en`) retry loop** (`<= 3–4` seeds, `sim >= 0.86–0.88`, pass **16 kHz float32 NumPy array** directly to bypass PyAV bug!) |
| **16** | Copyrighted viral `"huss"` TikTok rip strike | Automated/manual copyright claim on opening kata | Scraping third-party creator-owned `"huss"` audio | Use verified **CC BY 4.0** `huss_cc_0..2.wav` (`Free Sounds Library`, sliced via `huss_cut.py` + mandatory description credit) OR pure procedural `build_kr_sfx.py` (`huss_strike_0..2.wav`) |
| **17** | `BeatSync=True` ruining narrative flow | Cuts feel mechanical and disconnected from punchlines/reveals | `0/23` viral *"In This Town"* refs cut to music beats | Set `beat_synced_cuts = False`; cut strictly to **spoken words, prop reveals, reaction close-ups, and visual gags** |
| **18** | Over-fast `4.3 wps` narration | Voice sounds rushed, breathless, and loses dramatic beats | Legacy `town-story-scripts` guideline prescribed `4.3 wps` (`258 WPM`) | Target empirical `SenseVoice` active rate **`3.1–3.85 wps` (median `3.4 wps`)** via `--target-wps 3.4` + twist pauses (`0.65–1.15 s`) |
| **19** | BGM drowning narration vocals | Dialogue muddy on phone speakers | Flat loud bed overpowering speech frequencies | Mix UVR `music − vocals` at **`-9.6` to `-13.0 dB` (median `-11.9 dB`)** (`MUSIC_DB`), with `0.55–1.00 s` pre-twist silence notches |
| **20** | Transitions drifting audio & subtitle sync | Captions and SFX drift progressively late after every cut | Overlapping NLE `xfade` cuts shorten video duration | Use **zero-drift in-place OpenCV/PIL transitions** (`transitions.py`, `cinetic_post_ep28.py`) with atomic `.tmp.png → os.replace` (`assert frames_after == n_total`) |
| **21** | Blender 4.2+ breaking EEVEE / bloom / BSDF | `TypeError: 'BLENDER_EEVEE' not found`, missing `use_bloom`, changed Principled BSDF sockets | Blender 4.2 replaced `BLENDER_EEVEE` with `BLENDER_EEVEE_NEXT` and removed legacy bloom/socket names | **Pin Blender `4.0.2`** (`blender-4.0.2-linux-x64.tar.xz` / `.exe`); export `BLENDER_BIN` pointing to `4.0.2` |
| **22** | Headless Linux missing NVIDIA EGL ICD / black frames | `EGL initialization failed` or silent CPU fallback / black PNGs | `libEGL` cannot locate `10_nvidia.json` or `/usr/lib64-nvidia` inside headless container/server | Conditionally export `__EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json` and `LD_LIBRARY_PATH` *only if those files exist* (or `xvfb-run -a` fallback) |
| **23** | WSL2 `/mnt/c/` slow disk I/O | Baking, frame PNG writes, and `git status` run `5–15×` slower | Cross-filesystem 9P translation overhead between WSL2 and NTFS | Clone repos and store `frames_cpu/` **inside Linux ext4 (`~/...`)**, never `/mnt/c/...` |
| **24** | Corrupt / 0-byte partial PNGs after crash | `ffmpeg` aborts mid-encode or dark flash frame appears | Power loss / OOM kill leaves truncated `.png` file on disk | Per-frame resume checks **`os.path.getsize(png) > 1024`** (`local_gpu_render.py`, `ep28_render_daemon.py`, `pull_and_grade_ep28.py`) + atomic `.tmp.png` writes |
| **25** | Pillow 14 `Image.getdata` deprecation warning | `DeprecationWarning: Image.getdata() is deprecated...` at `polish_and_audit.py:495` | Fallback path (when `cv2` isn't installed) calls `px = sorted(im.getdata())` | **Harmless** (zero effect on audit scores). Install `opencv-python-headless` to take the fast `cv2` branch (`line 488`), or replace `im.getdata()` with `im.get_flattened_data()` on Pillow 14+ |

---

# Part 6 — Copy-Paste Local-GPU Production Playbooks

> **Three complete, turnkey end-to-end recipes** replacing Colab/remote VMs with your local NVIDIA RTX workstation.
> - **All timings labeled `~est.`** are rough local-workstation planning estimates (actual speed depends on VRAM, CPU cores, SSD, and NVMe throughput).
> - Replace placeholder paths (`$ITW_STUDIO`, `$EP`, `$REF_WAV`) with your local directories. Keep repos on Linux ext4 (`~/...`) — never `/mnt/c/`.

---

## Shared Environment Setup (Run Once Per Terminal)

```bash
export ITW_SKILL="$HOME/In-This-World-Skill"
export ITW_STUDIO="$HOME/faceless-video-studio"   # or your local studio root
export TSE_DIR="$ITW_STUDIO/town-story-engine"
export BLENDER_BIN="${BLENDER_BIN:-$HOME/blender-4.0.2-linux-x64/blender}"
export GPU_HQ=1
export CINEMA_HQ=1
export PAINTED=1

# Verify workstation readiness (Blender 4.0.2, forma_glb_vault, local_gpu_runners, torch_cuda)
ITW_STUDIO="$ITW_STUDIO" python3 "$ITW_SKILL/scripts/check_env.py"
```

*(If running on Windows PowerShell, set equivalents with `$env:ITW_STUDIO = "..."`, etc.; WSL2 Ubuntu is strongly recommended.)*

---

## Playbook A — 16:9 ~7-Minute Longform Anime/JJK Sakuga Video

**Modeled on Episode 28 (*The Zero-Energy Vessel*):**
- Archetype: **`kr_longform_sakuga`** (`16:9`, **`24 fps`**, `~6.8 min / 408 s`, `61` beats, `~1,252` words, `9,804` frames)
- Draft render: `1280×720`, `--samples 4`, `--dof 0` (auto from look), `--blur 0.0`, `--quality preview` → mastered & upscaled cleanly to **`1920×1080` @ `24 fps`**, H.264 High@L4.1 `-crf 19`, AAC `320k`, **`-14.0 LUFS / -1.7 dBFS`**.

```bash
# ── 0. Episode variables ─────────────────────────────────────────────────────
export EP="028"
export CLIP_NAME="ep28_cursed_vessel"
export EP_DIR="$ITW_STUDIO/townvid/episodes/$EP"
export CLIP="$TSE_DIR/bounce/clips/$CLIP_NAME"
export TSE_ASPECT="16:9"
export BOUNCE_FPS="24"
export REF_WAV="$HOME/voices/narrator_ref.wav"
export REF_TEXT="In this world, every warrior is judged before they ever lift a blade."

# ── 1. Validate 4-pillar script (hook, stakes, twist pause, callback) ────────
# Ep28 benchmark: 61 lines, 1,252 words (~184 WPM, ~408s w/ pauses + huss bursts)
python3 "$ITW_STUDIO/townvid/shared/town_archetypes.py" \
  --validate "$EP_DIR/script.txt" \
  --archetype kr_longform_sakuga \
  --duration 410

# ── 2. Build SFX & optional lookdev avatars/props (first run / new genre) ────
python3 "$ITW_STUDIO/townvid/shared/build_jjk_sfx.py"
# python3 "$ITW_STUDIO/townvid/shared/build_forma_jjk.py"
# python3 "$ITW_STUDIO/townvid/shared/build_jjk_avatars.py"
# python3 "$ITW_STUDIO/townvid/shared/render_ep28_lookdev.py"   # optional shader lookdev check

# ── 3. Local-GPU multi-role narration (Qwen3-TTS 1.7B, fp16, sdpa) ───────────
# Uses faster-whisper ASR retry (<=3 seeds, min-sim 0.88), clean_say(),
# CC BY 4.0 huss_cc_0..2.wav splice, and pre-twist silence drop.
python3 "$ITW_STUDIO/townvid/shared/local_gpu_voice.py" \
  --ep "$EP" \
  --script "$EP_DIR/script.txt" \
  --clip "$CLIP" \
  --archetype kr_longform_sakuga \
  --engine qwen3 \
  --ref-wav "$REF_WAV" \
  --ref-text "$REF_TEXT" \
  --device cuda:0 \
  --target-wps 3.4 \
  --asr-model base.en \
  --min-sim 0.88
# Outputs: $CLIP/vo.wav, $CLIP/timings.json (exact 1:1 word timestamps!)

# ── 4. Build story.py / plan.json & bake all 61 segments ─────────────────────
python3 "$EP_DIR/build_ep28.py"
python3 "$EP_DIR/bake_ep28.py"

# ── 5. Frame-by-frame anti-twitch check & iterative C2 auto-fix ──────────────
python3 "$EP_DIR/verify_frames_ep28.py" --clip "$CLIP" --fix \
  --report "$EP_DIR/frame_twitch_report.json"
# Target: TOTAL_TWITCHES=0 (Ep28: init=350 -> 0 across 9,804 frames)

# ── 6. Pre-render audit (Gates 01–08) + camera obstruction check ─────────────
python3 "$ITW_STUDIO/townvid/shared/polish_and_audit.py" \
  --ep "$EP" --archetype kr_longform_sakuga --write-report
# If Gate 06 reports BLOCK/SETBLOCK/CLUTTER, run shot_tuner.py & re-bake.

# ── 7. Pre-render proof grid (1 mid-frame per scene -> visual eyeball check!) ─
python3 "$ITW_STUDIO/townvid/shared/local_gpu_render.py" \
  --ep "$EP" --clip "$CLIP" \
  --res 1280x720 --samples 4 --blur 0.0 --dof 0 --quality preview \
  --workers 3 --blender "$BLENDER_BIN" \
  --proof-grid
# Inspect: $CLIP/all_scenes_proof.jpg  (fix dark scenes in looks_v5.py BEFORE full render!)

# ── 8. Full local-GPU EEVEE render (longest-first by bake.json, >1024 B resume)
python3 "$ITW_STUDIO/townvid/shared/local_gpu_render.py" \
  --ep "$EP" --clip "$CLIP" \
  --res 1280x720 --samples 4 --blur 0.0 --dof 0 --quality preview \
  --workers 3 --blender "$BLENDER_BIN"
# Tip: use --workers 2 on 8 GB VRAM, 3 on 12–16 GB, 4–6 on 24+ GB RTX 4090/3090.

# ── 9. Pass-2 targeted re-render (only dark/tweaked segments, if needed) ─────
# python3 "$ITW_STUDIO/townvid/shared/local_gpu_render.py" \
#   --ep "$EP" --clip "$CLIP" --segs 29,38,39,41,44 \
#   --res 1280x720 --samples 4 --blur 0.0 --dof 0 --workers 3 --blender "$BLENDER_BIN"

# ── 10. Assemble global frames_cpu/0001.png..NNNN.png & apply vivid grade ────
python3 "$ITW_STUDIO/townvid/shared/local_gpu_render.py" \
  --ep "$EP" --clip "$CLIP" --join
python3 "$TSE_DIR/bounce/tools/grade.py" "$CLIP/frames_cpu" "$CLIP/frames_cpu" \
  --preset vivid --jobs 8

# ── 11. Zero-drift transitions & Cinetic v3 linear-light effects (0.000s drift)
python3 "$EP_DIR/cinetic_post_ep28.py"
# (Or reusable archetype dispatcher for new episodes:)
# python3 -c "import sys; sys.path.insert(0, '$ITW_STUDIO/townvid/shared'); \
#   import transitions as tr; tr.apply_archetype_transitions('$CLIP/frames_cpu', '$CLIP', fps=24, archetype='kr_longform_sakuga', ep='$EP')"

# ── 12. Master audio (-14.0 LUFS), burn ASS captions, upscale 1920x1080, QA ──
python3 "$ITW_STUDIO/townvid/shared/master.py" --ep "$EP"
# Outputs: $EP_DIR/final.mp4, audio_master.wav, overlays.ass, thumbnail.jpg,
#          contact_sheet.jpg, qa/*.jpg, qc_report.json

# ── 13. Final cadence/black-frame review + 12-Gate Opus-Grade Audit ──────────
python3 "$EP_DIR/cinetic_review_ep28.py" "$EP_DIR/final.mp4"
python3 "$ITW_STUDIO/townvid/shared/polish_and_audit.py" \
  --ep "$EP" --archetype kr_longform_sakuga --write-report
# MUST print: SUMMARY: PASS=12 WARN=0 FAIL=0

# ── 14. Archive locally / optionally zip + upload to Google Drive ────────────
python3 "$ITW_STUDIO/townvid/shared/zip_episode.py" --ep "$EP"
# Optional Drive upload (only when gdrive CLI is connected):
# python3 "$ITW_STUDIO/townvid/shared/upload_folder_episode.py" --ep "$EP"
```

> **Note on Ep28 Native 1080p vs 720p Draft:** On a `16–24+ GB` RTX GPU, you can pass `--res 1920x1080` directly in Step 8 to skip upscaling in `master.py` (`~2×` render time). Ep28 was verified at `1280×720` EEVEE render → crisp Lanczos/bicubic + `unsharp=3:3:0.55` master upscale to `1920×1080`.

### Expected Artifacts & Approximate Local RTX Timings *(estimates)*

| Step | Key Output Artifact | ~est. RTX 3060 (12 GB) | ~est. RTX 4090 (24 GB) |
|---|---|---:|---:|
| Voice (`qwen3` 1.7B + Whisper) | `vo.wav`, `timings.json` | ~8–15 min | ~3–6 min |
| Bake + `verify_frames --fix` | `segs_cpu/*/bake.json`, `frame_twitch_report.json` | ~1–2 min (CPU) | ~1 min (CPU) |
| Proof Grid (61 mid-frames) | `all_scenes_proof.jpg` | ~2–4 min | ~1–2 min |
| Full EEVEE Render (`9,804` fr @ `720p`, `4 spp`) | `segs_cpu/*/frames/*.png` | ~45–75 min *(3w)* | ~18–30 min *(4–6w)* |
| Grade + Cinetic Post + `master.py` | `final.mp4` (~660–700 MB), `qc_report.json`, `thumbnail.jpg` | ~5–10 min | ~3–6 min |
| `cinetic_review` + `polish_and_audit` | `cinetic_review.json`, `polish_report.json` (`12/0/0`) | ~30 s | ~20 s |

---

## Playbook B — 9:16 2-Minute Portrait "In This World" Short

**Modeled on Episode 27 (*Sky-Eagle Town*):**
- Archetype: **`bright_blox_simulator`** (`9:16`, **`30 fps`**, `~2.1 min / 129 s`, `36` beats, `433` words, `~3,874` frames, `51.6 cuts/min` — fast every-second/every-word camera cut pacing!)
- Caption Style: **`goopie_pop`** (`#e0f72a`, `122 px`, `MarginV=572`, 87% hard-cut), OR swap to:
  - **`aura_white_pop`** (`#fafbfc`, `98 px`, `MarginV=593`) for `aura_academy_awakening` / `urban_power_thriller`
  - **`kiko_cinema`** (`#f5d44a`, `84 px`, `MarginV=560`, thick `12 px` stroke) for `noir_buddy_mystery` / `isekai_litrpg_builder`
  - **`poetic_glow`** (`#f4fafc` + `#2351bb` glow, `MarginV=585` `1:1` / `294` full) for `poetic_sunset_drama`
- **Classic R6 flag:** Unset `PAINTED` (`unset PAINTED`) for classic Roblox R6 look (`bright_blox_simulator`), matching `bake_and_check_ep27.py:15`.

```bash
# ── 0. Portrait episode variables ────────────────────────────────────────────
export EP="027"
export CLIP_NAME="ep27_sky_eagle"
export EP_DIR="$ITW_STUDIO/townvid/episodes/$EP"
export CLIP="$TSE_DIR/bounce/clips/$CLIP_NAME"
export TSE_ASPECT="9:16"
export BOUNCE_FPS="30"
unset PAINTED                 # Classic Roblox R6 avatars for bright_blox_simulator!
export ARCH="bright_blox_simulator"

# ── 1. Validate fast 9:16 script (36 lines, ~433 words, ~3.35 wps active) ────
python3 "$ITW_STUDIO/townvid/shared/town_archetypes.py" \
  --validate "$EP_DIR/script.txt" \
  --archetype "$ARCH" \
  --duration 125

# ── 2. Custom SFX & voice generation (single energetic narrator or 2–3 roles) ─
python3 "$ITW_STUDIO/townvid/shared/build_eagle_sfx.py"
# Note: use --engine kokoro or edge for ultra-fast bright simulator voice,
# or --engine qwen3 for cloned timbre:
python3 "$ITW_STUDIO/townvid/shared/local_gpu_voice.py" \
  --ep "$EP" \
  --script "$EP_DIR/script.txt" \
  --clip "$CLIP" \
  --archetype "$ARCH" \
  --engine qwen3 \
  --ref-wav "$HOME/voices/energetic_ref.wav" \
  --ref-text "In this town, everyone lives on the back of a giant sky eagle." \
  --device cuda:0 \
  --target-wps 3.35 \
  --asr-model base.en \
  --min-sim 0.88

# ── 3. Build story, bake all 36 segments (30 fps) & run shot_check ───────────
python3 "$EP_DIR/build_ep27.py"
python3 "$EP_DIR/bake_and_check_ep27.py"
# Writes $CLIP/shotcheck.json; check BLOCK/SETBLOCK/CLUTTER == 0

# ── 4. Pre-render proof grid (verify bright luma >= 75/255!) ─────────────────
python3 "$ITW_STUDIO/townvid/shared/local_gpu_render.py" \
  --ep "$EP" --clip "$CLIP" \
  --res 720x1280 --samples 4 --blur 0.0 --dof 0 --quality preview \
  --workers 3 --blender "$BLENDER_BIN" \
  --proof-grid

# ── 5. Full 9:16 portrait render (720x1280 draft -> 1080x1920 master) ────────
# (For native 1080x1920 on 12–24+ GB RTX, pass --res 1080x1920 directly.)
python3 "$ITW_STUDIO/townvid/shared/local_gpu_render.py" \
  --ep "$EP" --clip "$CLIP" \
  --res 720x1280 --samples 4 --blur 0.0 --dof 0 --quality preview \
  --workers 3 --blender "$BLENDER_BIN"

# ── 6. Join frames + apply bright_blox grade (gamma 0.88, vivid sky pop) ─────
python3 "$ITW_STUDIO/townvid/shared/local_gpu_render.py" \
  --ep "$EP" --clip "$CLIP" --join
python3 "$TSE_DIR/bounce/tools/grade.py" "$CLIP/frames_cpu" "$CLIP/frames_cpu" \
  --preset bright_blox --jobs 8

# ── 7. Zero-drift transitions (whip-pans, crash-zooms, golden flash dissolve) ─
python3 "$EP_DIR/apply_transitions_ep27.py"
# (Or reusable archetype dispatcher for any new 9:16 episode:)
# python3 -c "import sys; sys.path.insert(0, '$ITW_STUDIO/townvid/shared'); \
#   import transitions as tr; tr.apply_archetype_transitions('$CLIP/frames_cpu', '$CLIP', fps=30, archetype='$ARCH', ep='$EP')"

# ── 8. Master 1080x1920 @ 30fps (-14.0 LUFS), goopie_pop MV=572, TIME_CARDS ──
# Set CAPTION_STYLE="goopie_pop" (or "aura_white_pop"/"kiko_cinema"/"poetic_glow")
# and optional TIME_CARDS = [([], "DAY 1", 1.5)] in $EP_DIR/ep_config.py
python3 "$ITW_STUDIO/townvid/shared/master.py" --ep "$EP"

# ── 9. Verify 12/12 gates (PASS=12 WARN=0 FAIL=0) ────────────────────────────
python3 "$ITW_STUDIO/townvid/shared/polish_and_audit.py" \
  --ep "$EP" --archetype "$ARCH" --write-report
```

### Expected Artifacts & Approximate Local RTX Timings *(estimates)*

| Step | Key Output Artifact | ~est. RTX 3060 (12 GB) | ~est. RTX 4090 (24 GB) |
|---|---|---:|---:|
| Voice (`qwen3` / `kokoro`) | `vo.wav`, `timings.json` (`~129 s`) | ~2–5 min (`kokoro` < 30 s) | ~1–2 min |
| Bake + `shot_check` (`36` segs) | `segs_cpu/*/bake.json`, `shotcheck.json` | ~45 s | ~30 s |
| Proof Grid + Full Render (`3,874` fr @ `720×1280`) | `all_scenes_proof.jpg`, `segs_cpu/*/frames/*.png` | ~15–25 min *(3w)* | ~6–12 min *(4–6w)* |
| Grade + Transitions + `master.py` | `final.mp4` (`1080×1920 @ 30fps`), `contact_sheet.jpg`, `qc_report.json` | ~2–4 min | ~1–2 min |
| `polish_and_audit.py` | `polish_report.json` (`PASS=12 WARN=0 FAIL=0`) | ~15 s | ~10 s |

---

## Playbook C — Cut 16:9 Longform Into 4× 9:16 Remotion Poster Shorts + Local `rea-video` Reference Analysis

### C1. 4-Part 9:16 OLED-Black Mondo Poster Shorts Pipeline

Runs inside `$ITW_STUDIO` (where `src/compositions/Ep26PosterShort.tsx`, `src/data/ep26-shorts.json`, `public/fonts/`, and `node_modules/` live). Copy scripts from `$ITW_SKILL/studio/tools/` if running in a fresh studio clone.

```bash
cd "$ITW_STUDIO"   # (adjust paths inside prepare/finalize/upload_ep26_shorts.py for new episodes)

# ── 1. Slice 16:9 master into 4 exact beat-locked 1080x608 clips + manifest ──
python3 tools/prepare_ep26_shorts.py
# Outputs: public/ep26_shorts/part{1..4}_source.mp4 + src/data/ep26-shorts.json
# Verifies exact nb_frames via ffprobe (zero drift!)

# ── 2. Render all 4 Remotion 1080x1920 @ 24fps Black Poster compositions ─────
mkdir -p out/ep26_shorts
for PART in 1 2 3 4; do
  node scripts/render-remotion.mjs "Ep26ShortPart${PART}" "out/ep26_shorts/raw_part${PART}.mp4"
done
# Note: on Linux with a desktop DISPLAY or GPU Chromium, remove --gl=swangle for faster WebGL rendering.

# ── 3. EBU R128 loudnorm (-14.0 LUFS), QC gate, 12-panel contact sheet & copy ─
python3 tools/finalize_ep26_shorts.py
# Outputs in townvid/episodes/026/shorts_9x16/:
#   Ep26_Part{1..4}_of_4_9x16.mp4     (~54–72 MB each, -14.05 LUFS, 1080x1920 @ 24/1)
#   ep26_shorts_9x16_contact_sheet.jpg (3x4 Start / Mid / Cliff QC grid)
#   shorts_post_copy.md                (titles, hashtags, posting cadence, CC BY 4.0 credits)
#   qc_shorts_report.json              (all_passed: true)

# ── 4. Optional Drive upload (idempotent upsert into Shorts_9x16_4Parts) ─────
python3 tools/upload_ep26_shorts.py
# Outputs: drive_upload_shorts.json
```

*Approximate local timings (~est.):* `prepare` ~30 s · 4× Remotion renders ~8–18 min total (`swangle` CPU) or ~3–6 min (GPU/desktop Chromium) · `finalize` ~1 min.

### C2. Local CUDA `rea-video` Reference Analysis (Zero Colab Required)

Use this whenever you want to reverse-engineer **new** viral reference videos into exact pacing, SFX density, UVR mix balance, caption hex/`MarginV`, and transition taxonomies — keeping all third-party `.mp4` and storyboard files **strictly outside git**!

```bash
# ── 1. Activate isolated rea-video venv ──────────────────────────────────────
source "$HOME/rea_work/.venv/bin/activate"
mkdir -p "$HOME/rea_work/refs" "$HOME/rea_work/out"
# Drop reference MP4s into ~/rea_work/refs/ (NEVER inside any git repo!)

# ── 2. Confirm CUDA ONNXRuntime & headless OpenCV (no cvtColor conflict) ─────
python3 -c "import cv2, onnxruntime as ort; \
  assert hasattr(cv2, 'cvtColor'), 'Fix cv2 with opencv-python-headless!'; \
  print('Providers:', ort.get_available_providers())"

# ── 3. Run full neural decomposition per video (CUDA RapidOCR + UVR + BandIt + SenseVoice + CAM++) ─
# Check exact CLI entry point/flags in your clone of JuneYaooo/rea-video first:
python3 -m rea_video --help 2>/dev/null || python3 ~/rea_work/rea-video/scripts/analyze.py --help 2>/dev/null || true

# In your Python runner / wrapper around rea-video, explicitly enable CUDA for RapidOCR
# to avoid the ~9.5 min/video CPU bottleneck:
#   from rapidocr import EngineConfig   # (or rea-video's RapidOCR init)
#   engine_cfg.onnxruntime.use_cuda = True
# Run against every MP4 in ~/rea_work/refs/ and write outputs into ~/rea_work/out/<name>/

# ── 4. Mandatory by-eye visual review (override offline AI_VIDEO mislabels!) ─
# Open storyboard.jpg + audio.png for every creator before trusting production_mix.
# Guard summary["production_mix"] against list-of-dicts format before aggregating.

# ── 5. Apply calibrated parameters back to your episode ──────────────────────
# Update town_archetypes.py / master.py / ep_config.py (CAPTION_STYLE, TIME_CARDS,
# MUSIC_DB, EXTRA_SFX) and re-run polish_and_audit.py.
```

---

## Final Pre-Publish Sign-Off Checklist

Run this gate before publishing ANY longform episode, 9:16 Short, or 4-part Remotion poster pack:

- [ ] **`polish_and_audit.py` exit `0`:** `SUMMARY: PASS=12 WARN=0 FAIL=0` (with `polish_report.json` saved).
- [ ] **Loudness & Peaks:** Integrated loudness **`-14.0 LUFS`** (acceptable `-14.6` to `-13.4`), True Peak **`<= -1.5 dBFS`** (`-1.7 dBFS` Ep28 target, hard ceiling `-1.0 dBFS` / `-0.8 dBFS`).
- [ ] **Zero Motion Glitches:** `verify_frames_ep28.py` reports **`TOTAL_TWITCHES=0`** (0 root spikes, 0 yaw sawtooth, 0 snap-backs, 0 1-fr pops, 0 face flickers, 0 cam kicks).
- [ ] **Zero Cadence / Black Drops:** `cinetic_review_ep28.py` reports **`cadence_errs=0`** and **`black_intervals=0`**.
- [ ] **Visual Spot-Check Completed:** Manually inspected `all_scenes_proof.jpg`, `contact_sheet.jpg`, `qa/*.jpg`, and `thumbnail.jpg` (readable hero lighting, faces clear inside VFX domes, captions inside safe zones).
- [ ] **Narrative & Audio Craft Verified:** `BeatSync=False` (cut to words/meaning), active rate **`3.1–3.85 wps`** (median `3.4`), pre-twist silence drop audible, UVR `music − vocals` near `-11.9 dB` (no BGM drowning speech).
- [ ] **Mandatory Legal Credits Included:** `music_credits.md` / video description contains the **Free Sounds Library CC BY 4.0 credit** (if using `huss_cc_0..2.wav`), CC0 OpenGameArt track credits, and Khronos/CC0 asset credits.
- [ ] **Security & Repo Cleanliness Verified:** Zero API keys/tokens printed or committed, zero third-party reference `.mp4`/storyboards inside git, zero stray `.mp4`/`.wav`/`voice_cache` files committed to `In-This-World-Skill`.
