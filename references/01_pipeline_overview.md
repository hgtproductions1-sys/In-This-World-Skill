# 01 — Pipeline Overview, Folder Layout & Data Contracts

This manual explains how the **skill repository** maps onto the **runtime studio (`$ITW_STUDIO`)**, how every stage passes data to the next via plain files, and why every directory sits where it does.

---

## 1. End-to-End Architecture

```mermaid
flowchart TD
    S["1. Script (script.md, 64 beats)"] --> B1["2. Build Stub (build_epNNN.py -> script.txt, story.py)"]
    B1 --> V["3. Voice + ASR Loop (Chatterbox/Kokoro/ElevenLabs + faster-whisper -> audio/vo.wav, timings.json)"]
    V --> B2["4. Re-bake Plan Locked to Word Timings (plan.json, r6_alive=true)"]
    B2 --> G1["5a. audit_ep26.py (100% motion, fight facing, lip-sync, VFX, slowmo drift)"]
    G1 --> G2["5b. shotcheck_all.py + shot_tuner.py -> shot_fix_v5.json"]
    G2 --> SM["5c. cpu_render.py --smoke -> inspect epNN_smoke_strip.jpg"]
    SM --> PB["6. prebake.py -> segs_cpu/i/bake.json + code_bakes.tar.gz"]
    PB --> GPU["7. GPU Render (Blender 4.0.2 EEVEE 1280x720, samples=4, dof=1)"]
    GPU --> PR["8. loops.sh: batched pull <=35MB + rolling pregrade.py + luma >=40 check"]
    PR --> JN["9. cpu_render.py --join-only (transitions.py + foley.py -> sfx.json, amb.json)"]
    JN --> MS["10. master.py (overlays.ass + 9-phase music + -14 LUFS + H.264 1080p + qc_report.json)"]
    MS --> DL["11. Visual Review + upload_folder_episode.py -> Drive + FUTURE_GUIDELINE_SPEC.md"]
```

---

## 2. Repository vs Runtime Studio Layout

Shared studio scripts (`cpu_render.py`, `master.py`, `audit_ep26.py`, `colab_viral_voice.py`, `upload_folder_episode.py`) locate the engine root with:

```python
STUDIO = Path(__file__).resolve().parents[2]
ENGINE = STUDIO / "town-story-engine"
```

Because of `parents[2]`, your **runtime `$ITW_STUDIO`** directory MUST place `townvid/`, `tools/`, `colab/`, `town-story-engine/`, and `.venv/` side-by-side:

```text
$ITW_STUDIO/                          # Default: ~/itw-studio
├── .venv/                            # Python 3.10-3.12 virtualenv
├── blender-4.0.2-linux-x64/          # Headless Blender 4.0.2
├── colab/                            # Copied from repo studio/colab/ (+ colab/epNNN/ per episode)
├── tools/
│   └── colab_blender.py              # Colab GPU bridge
├── townvid/
│   ├── shared/                       # Shared pipeline (planlib, fxkit, master, cpu_render, voices, music)
│   ├── tools/                        # Reference RunPod scripts (runpod_engine.py, runpod_render.py)
│   └── episodes/
│       └── 026/                      # Per-episode build_epNNN.py, ep_config.py, shot_fix_v5.json, outputs
└── town-story-engine/                # Upstream CocajolaOffical/town-story-engine @ 709befb + overlay
    ├── assets/
    │   ├── avatars/ & avatars_classic/
    │   ├── fantasy_cc0/              # Kenney & KayKit CC0 kits (downloaded locally)
    │   ├── forma/                    # GLB weapons & System holos
    │   ├── generated/faces/          # 1024x1024 RGBA face/viseme/blink decals
    │   └── sfx/                      # huss_cc_0..2.wav + procedural/CC0 SFX
    ├── bounce/
    │   ├── camera/shots.py           # Camera framing, zoom_inout, bullet_time, whip, fly
    │   ├── core/anim.py, propinfo.py
    │   ├── moves/                    # r6_alive.py, sakuga_combat.py, lip_sync.py, crowd.py
    │   ├── render/                   # blender_render.py, blender_vfx.py, sets.py, proplib.py, setlib/
    │   ├── tools/                    # plan_story.py, shot_check.py, export_collide.py, grade.py, foley.py
    │   └── clips/<CLIP>/             # Per-clip runtime state (plan.json, timings.json, segs_cpu/, frames_cpu/)
    └── rbx/outfit.py
```

`scripts/setup_studio.sh` builds this exact directory layout automatically.

---

## 3. File Contracts Between Stages

Because every stage communicates strictly through files, you can swap any vendor (TTS, GPU host, image generator) without touching downstream code:

| File | Producer | Consumer | Key Contents / Invariants |
|---|---|---|---|
| `episodes/NNN/script.md` | Author / LLM | Human review + Drive | 64 numbered lines, each tagged with `[set_name]` |
| `episodes/NNN/script.txt` & `clips/<CLIP>/script.txt` | `build_epNNN.py` | Voice TTS & `write_plan()` | Exact 64 plain-text lines (one beat per line) |
| `clips/<CLIP>/audio/vo.wav` (+ span WAVs) | `colab_viral_voice.py` (or alt TTS) | Aligner, `lip_sync.py`, `stereo_mix.py` | Clean mono narration + spliced licensed `huss_cc_*` bursts |
| `clips/<CLIP>/timings.json` | Voice pipeline (`pocketsphinx` / aligner) | `plan_story.load()`, `master.py`, `transitions.py` | `{"words": [...], "times": [[t0, t1], ...], "duration": sec}`. **`words` must match `script.txt.split()` word-for-word.** |
| `clips/<CLIP>/plan.json` | `planlib.write_plan()` in `build_epNNN.py` | `plan_story.build_beat()`, `audit_ep26.py` | `cast`, `default_tags`, `default_weather`, `extra_tags`, `r6_alive: true`, `beats[0..63]` |
| `clips/<CLIP>/story.py` | `build_epNNN.py` | `cpu_render.py`, `prebake.py`, `shot_check` | 4-line stub importing `FPS, SEGMENTS, frames_of, build = plan_story.load(...)` |
| `clips/<CLIP>/segs_cpu/<i>/bake.json` | `prebake.py` / `cpu_render.py` | `blender_render.py`, `foley.py` | Per-beat baked transforms, face decals, camera cuts, slowmo clock, `bvfx_*` events |
| `clips/<CLIP>/segs_cpu/<i>/frames/%04d.png` | Blender 4.0.2 EEVEE (GPU or CPU) | `pregrade.py` / `cpu_render.py --join-only` | 1280×720 ungraded RGBA/RGB renders, 1-indexed per beat |
| `clips/<CLIP>/frames_cpu/%04d.png` (`%06d`) | `pregrade.py` / `--join-only` + `transitions.py` | `master.py` | Continuous episode frames graded with `vivid`; total frames **must** stay locked to `timings.json` duration × 24 fps |
| `clips/<CLIP>/sfx.json` & `amb.json` | `--join-only` (`foley.py` + `transitions.py`) | `master.py` (`stereo_mix.py`) | `[time_s, sfx_name, gain, dur]` events + `[t0, t1, amb_name]` weather beds |
| `episodes/NNN/overlays.ass` | `master.py` (`build_ass`) | `ffmpeg` libass filter | Lower-third 4-color keyword captions + top-center HUD banners |
| `episodes/NNN/audio_master.wav` | `master.py` (`master_audio`) | `ffmpeg` final encode | 48 kHz stereo mix, two-pass `loudnorm` at `-14.0 LUFS`, true peak `<= -1.0 dBFS` |
| `episodes/NNN/final.mp4` (+ copy in `$ITW_OUT_DIR`) | `master.py` | `measure_qc()`, `extract_qa_stills()`, Drive | `1920x1080`, `24 fps`, `H.264 High@L4.1 yuv420p` + `AAC 320k` |
| `episodes/NNN/qc_report.json` | `master.py` (`measure_qc`) | Final release gate | Machine-verified dimensions, fps, duration, black frames (`0`), LUFS, true peak, `all_gates_passed` |
| `episodes/NNN/shot_fix_v5.json` | `shot_tuner.py` (copied from `shot_fix.json`) | `build_epNNN._apply_shot_fix()` | Per-beat/shot overrides (`az`, `height`, `size`, `bullet_time`, `drop`) |

---

## 4. Environment Variables

| Variable | Default | Used By |
|---|---|---|
| `ITW_STUDIO` | `~/itw-studio` | `colab/*`, `setup_studio.sh`, `check_env.py` |
| `ITW_OUT_DIR` | `~/itw_out` | `cpu_render.py`, `master.py`, `build_expressive_faces.py`, `upload_folder_episode.py` |
| `BLENDER_BIN` | `blender` (or `blender-4.0.2-linux-x64/blender`) | `cpu_render.py`, `colab_looktest.py` |
| `TSE_ASPECT` | `"16:9"` | `anim.py`, `shots.py`, `shot_check.py`, `blender_render.py` |
| `BOUNCE_FPS` | `"24"` | `plan_story.py`, `cpu_render.py`, `prebake.py` |
| `CINEMA_HQ` | `"1"` | `cpu_render.py`, `ep26_v5_daemon.py` |
| `GPU_HQ` | `"1"` | `ep26_v5_daemon.py`, `blender_render.py` |
| `OMP_NUM_THREADS` | `"1"` | `pregrade.py`, `prebake.py`, `shot_tuner.py` (prevents thread thrashing) |
| `RUNPOD_API_KEY` | — | Optional `townvid/tools/runpod_render.py` (never commit to git) |
| `ELEVENLABS_API_KEY` | — | Optional ElevenLabs TTS integration (pass via `xi-api-key` header; never print/commit) |
