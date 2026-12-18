# 01. Pipeline Overview, Folder Layout & Data Contracts

> **Purpose:** Structural blueprint of the **In This World** multi-stage video compiler: how `script.md` and Python staging blueprints compile through forced alignment, 480 Hz rigid/spring simulation, geometric visibility gating, GPU Blender rendering, OpenCV optical transitions, and FFmpeg mastering into `1920×1080` `24 fps` masters.
> **Canonical Sources:** [`SKILL.md`](../SKILL.md), [`scripts/setup_studio.sh`](../scripts/setup_studio.sh), [`planlib.py`](../studio/townvid/shared/planlib.py), [`master.py`](../studio/townvid/shared/master.py).

---

## 1. End-to-End 11-Stage Architecture Flowchart

```mermaid
flowchart TD
    S["1. script.md + ep_config.py<br/>(64 Beats, 6 Voice Acts, 17 HUD, 9 Music Phases)"] --> V["2. Voice & Forced Alignment<br/>colab_viral_voice.py (Chatterbox 500M + faster-whisper)<br/>+ pocketsphinx -> timings.json"]
    V --> P["3. Beat Plan Compiler<br/>build_epNNN.py -> plan.json + script.txt + story.py"]
    P --> A["4. Pre-Render Audits & Auto-Repair<br/>audit_ep26.py + shotcheck_all.py + shot_tuner.py<br/>-> shot_fix_v5.json (0 overlap, 0 BLOCK)"]
    A -- Tuned Overrides --> P
    A -- Clean --> B["5. Local 480 Hz Physics Prebake & Smoke<br/>prebake.py -> segs_cpu/*.json<br/>cpu_render.py --smoke -> smoke_strip.jpg"]
    B --> R{"6. Blender 4.0.2 EEVEE GPU Render<br/>(1280x720, --samples 4, --dof 0/1)"}
    R -- Free GPU --> RC["Google Colab T4 Warm 'blender' Session<br/>ep26_v5_daemon.py (3 workers) + loops.sh"]
    R -- Cloud GPU --> RR["RunPod RTX 4090 / A100<br/>runpod_render.py (--max-usd guard)"]
    R -- Local Machine --> RL["Local GPU / CPU Fallback<br/>cpu_render.py"]
    RC --> L["7. Luma Check & Pass-2 Lift<br/>looks_v5.py (hero >= 40/255) -> colab_pass2.py"]
    RR --> L
    RL --> L
    L --> J["8. Grade, Transitions & Foley<br/>cpu_render.py --join-only<br/>grade.py (vivid) + transitions.py + sfx.json/amb.json"]
    J --> M["9. Final Broadcast Master<br/>master.py (550 ASS subs, 17 HUD, stereo_mix -14 LUFS,<br/>1920x1080 Lanczos+unsharp, qc_report.json)"]
    M --> D["10. Review & Delivery<br/>64-Tile Contact Sheet + 6 QA Stills + Thumbnail<br/>-> upload_folder_episode.py (Google Drive)"]
```

---

## 2. Installed Runtime Layout (`$ITW_STUDIO` vs Skill Repository)

Running `bash scripts/setup_studio.sh` builds a deterministic separation between **the immutable skill repository** and **the writable `$ITW_STUDIO` runtime workspace**:

```text
In-This-World-Skill/                   # Git repository (skills, templates, references, overlay sources)
├── SKILL.md                           # Master AI agent SOP & 10 non-negotiable rules
├── README.md                          # Overview, Ep26 v5 benchmarks & quickstart
├── THIRD_PARTY_NOTICES.md             # Legal notices for TSE, Chatterbox, Kokoro, Blender, Forma, CC0/CC-BY
├── assets/guidelines/                 # 20 curated visual reference sheets (17 ep26_* + 3 forma_*)
├── references/                        # 22 exhaustive stage manuals (00 through 21)
├── scripts/                           # setup_studio.sh & check_env.py
├── templates/                         # Starter ep_config.py, build_epNNN.py, script_template.md
├── examples/ep26_one_million_mortal_swings/
└── studio/
    ├── engine_overlay/town-story-engine/   # Diffs + overlays synced atop TSE commit 709befb
    ├── townvid/shared/                     # planlib, fxkit, audit_ep26, colab_viral_voice, cpu_render, master, etc.
    ├── townvid/episodes/026/               # Reference episode (build_ep26.py, ep_config.py, script.md, shot_fix_v5.json)
    ├── townvid/tools/                      # runpod_engine.py, runpod_render.py
    ├── tools/colab_blender.py              # Warm Colab T4 session upload/exec/pull bridge
    └── colab/                              # prebake, upload_assets, loops.sh, shotcheck_all, shot_tuner, looks_v5

$ITW_STUDIO/                           # Active workspace created by scripts/setup_studio.sh (default ~/itw-studio)
├── .venv/                             # Isolated Python 3.x virtualenv
├── blender-4.0.2-linux-x64/blender    # Headless Linux x64 Blender 4.0.2 binary
├── town-story-engine/                 # CocajolaOffical/town-story-engine @ 709befb + v5 overlay
│   ├── assets/
│   │   ├── avatars_classic/<name>/    # Build outputs from build_kr_avatars.py
│   │   ├── fantasy_cc0/               # External CC0 Kenney & KayKit 3D props
│   │   ├── generated/faces/           # 108 face decals (18 emotions x 6 states)
│   │   ├── generated/sfx_kr/          # Procedural 48 kHz WAV combat/system/weather SFX
│   │   └── sfx/                       # Kenney CC0 + BigSoundBank + CC BY 4.0 huss_cc_*.wav
│   └── bounce/
│       ├── core/{anim,propinfo,picture_words.json}
│       ├── camera/shots.py
│       ├── moves/{r6_alive,sakuga_combat,lip_sync,crowd}.py
│       ├── render/{sets,blender_render,blender_vfx,proplib,creatures,world_vista}.py
│       ├── render/setlib/*.{py,json,.collide.json}
│       └── clips/<clip_name>/         # EpXX runtime clip artifacts (script.txt, timings.json, plan.json, segs_cpu/)
├── townvid/                           # Copied from repo studio/townvid/
├── tools/                             # Copied colab_blender.py
└── colab/                             # Copied Colab daemons & per-episode generated scripts
```

---

## 3. Canonical Data Contracts Between Pipeline Stages

Every stage communicates strictly through documented on-disk contracts—never implicit in-memory state—so **any voice engine, LLM, or GPU provider can be swapped independently**.

### 3.1 `script.md` & `script.txt` (Token-Frozen Narrative Text)
- `script.md` holds `64` numbered single-sentence visible-verb beats (`00..63`) grouped under `[set_name]` location headers.
- Running `build_epNNN.py` concatenates the exact `b["text"]` strings (stripping metadata headers) into `script.txt` **and** asserts word-for-word equality:
  ```python
  if script_words != plan_words:
      raise SystemExit(f"script/plan mismatch at word {i}: script={a!r} plan={b!r}")
  ```

### 3.2 `timings.json` (Word-Level Alignment Record)
Produced by [`colab_viral_voice.py`](../studio/townvid/shared/colab_viral_voice.py) (Chatterbox 500M + faster-whisper + pocketsphinx) or `kokoro_voice.py`:
```json
{
  "duration": 467.25,
  "words": ["Huss!", "Huss!", "Huss!", "In", "this", "world,", "..."],
  "times": [[0.07, 0.24], [0.30, 0.47], [0.53, 0.72], [0.885, 1.02], [1.02, 1.18]],
  "asr_mean": 0.972
}
```
> **Rule #1 (`SKILL.md`):** Narration drives everything (`script -> VO -> timings -> frames`). Never alter a single word in `plan.json` after voicing without re-running voice generation!

### 3.3 `plan.json` (Staging & VFX Blueprint)
Emitted by `P.write_plan()` inside `build_epNNN.py`:
- Top-level keys: `cast` (`role -> avatar`), `belly` (`false`), `default_tags` (3D overhead nametags), `default_weather`, `extra_tags`, `r6_alive` (`true`), `beats` (`64` dicts).
- Each beat dict supports: `text`, `set`, `place`, `do`, `shots`, `vfx` (native `FX.bvfx_*`), `props` (Forma props / creatures), `slowmo`, `emotions`, `look`, `weather`, `mode`, `focus`, `speaker`, `dialogue_actor`, `life`.

### 3.4 `segs_cpu/seg_XX.json` (Baked 480 Hz Physics Timeline)
Produced locally by `prebake.py` (`480 Hz` spring integration sampled onto `BOUNCE_FPS = 24`):
- Contains exact per-frame actor transforms (`loc`, `yaw`, 6-part `eul`, `face`, `visible`), camera matrices (`pos`, `target`, `fov`, `roll`, `sx`, `sy`, `fstop`), dynamic `t_act` warps for slow-mo VFX scaling, and timed `effects` lists ready for Blender 4.0.2.

### 3.5 `shot_fix_v5.json` (Non-Destructive Camera Tuner Overrides)
Written by [`shot_tuner.py`](../studio/colab/shot_tuner.py) mapping `{"<beat_idx>": {"<shot_idx>": {"az": ..., "height": ..., "size": ..., "bullet_time": ..., "drop": [...]}}}` and merged non-destructively at build time by `_apply_shot_fix()`.

### 3.6 `qc_report.json` (Release Acceptance Verdict)
Emitted by [`master.py`](../studio/townvid/shared/master.py) alongside the final MP4:
- Records `duration_sec`, `frame_count`, `black_frames`, `lufs_integrated`, `true_peak_db`, `video_codec`, `resolution`, `hud_matched`, `sfx_matched`, `music_phases_matched`, and top-level boolean **`all_gates_passed`**.

---

## 4. Six-Act Story & Beat Rhythm (`VOICE_ACTS`)

Every 64-beat episode maps cleanly onto six dramatic chapters (`templates/ep_config.py`):

| Act Key | Beat Range (`0`-based) | Runtime Window (Ep26 `467.25 s`) | Mood / Voice Delivery (`ACT_STYLE`) | Visual Staging Characteristics |
|---|---:|---|---|---|
| `hook` | `0–3` | `0:00 – 0:28` | Crisp explosive hook (`exag 0.62`, gap `0.10 s`) | `huss_cc_0..2` < `1.0 s`, cold-open `huss_kata`, world rule banner |
| `world` | `4–16` | `0:28 – 1:55` | Measured setup (`exag 0.50`, gap `0.16 s`) | Full citadel cast (`16`), SSS Solar pillar showcase, blue/gold holograms |
| `crisis` | `17–30` | `1:55 – 3:40` | Urgent betrayal (`exag 0.60`, gap `0.12 s`) | `kr_crimson_gate_bridge`, `28 m` severance dome, `crimson_tempest`, ally flee |
| `low` | `31–37` | `3:40 – 4:25` | Somber isolated weight (`exag 0.45`, gap `0.24 s`) | Quiet dread inside Sanctum, `heartbeat_double`, counter approaches `999,999` |
| `climax` | `38–56` | `4:25 – 6:50` | Maximum Sakuga heat (`exag 0.70`, gap `0.10 s`) | `1,000,000`th awakening (`16` orbiting swords), Monarch clash, `35 m` finisher |
| `ending` | `57–63` | `6:50 – 7:47` | Warm sunrise catharsis (`exag 0.52`, gap `0.20 s`) | `kr_hunter_citadel` dawn, healed smiles, symmetrical closing loop line |

---

## 5. Idempotency & Path Portability Environment Variables

All core scripts resolve directories dynamically relative to `Path(__file__).resolve()` and honor these overrides cleanly:

| Variable | Default | Purpose |
|---|---|---|
| `ITW_STUDIO` | `~/itw-studio` | Root workspace created by `scripts/setup_studio.sh` |
| `ITW_OUT_DIR` | `~/itw_out` | Destination for rendered tarballs, smoke strips, final `.mp4`, QA stills, and `qc_report.json` |
| `BLENDER_BIN` | `$ITW_STUDIO/blender-4.0.2-linux-x64/blender` | Explicit path to Blender `4.0.2` binary |
| `BOUNCE_FPS` | `24` | Target frame rate (`24 fps` locked across prebake, render & FFmpeg mux) |
| `TSE_ASPECT` | `16:9` | Controls `shots.py` aspect ratio (`16/9` vs portrait `9/16`) |
| `MUSIC_DB` | `9.0` (Ep26) / `11.5` default | Target music RMS dB below active narration stem |
| `GPU_HQ` / `CINEMA_HQ` | `1` / `1` | Switches fast PNG compression (`15`) and full EEVEE shadow/bloom fidelity |
| `CPU_FAST` | `0` (`1` local debug) | Drops sample count for `1`-frame CPU look-dev smoke tests |

---

## 6. Full Wire Format Examples (`segs_cpu/seg_000.json` & `qc_report.json`)

Inspecting exact serialized JSON structures helps when debugging failed audits or building custom plugins.

### 6.1 Sample Baked Frame Inside `segs_cpu/seg_000.json`

Each `prebake.py` output file (`00..63`) stores `fps`, `set`, `look`, `weather`, `joint_order`, `effects`, and a sequential `frames` array sampled cleanly at `1/24 s`:

```json
{
  "fps": 24,
  "set": "kr_hunter_citadel",
  "look": "kr_storm_night",
  "weather": "storm_rain",
  "joint_order": {
    "Torso": "XYZ",
    "Head": "XYZ",
    "Left Arm": "XZY",
    "Right Arm": "XZY",
    "Left Leg": "XZY",
    "Right Leg": "XZY"
  },
  "frames": [
    {
      "t": 0.0,
      "t_act": 0.0,
      "cam": {
        "pos": [-2.41, 6.82, 1.95],
        "target": [0.0, -1.80, 4.48],
        "roll": 6.0,
        "fov": 50.0,
        "sx": 0.0,
        "sy": 0.14,
        "fstop": 2.8
      },
      "actors": {
        "seo_jin": {
          "loc": [0.0, -1.80, 0.0],
          "yaw": 0.0,
          "face": "furious_talk_a",
          "visible": true,
          "eul": {
            "Torso": [-0.31, 0.0, -0.45],
            "Head": [0.08, 0.0, 0.0],
            "Right Arm": [2.72, -0.38, 0.0],
            "Left Arm": [-0.42, 0.24, 0.0],
            "Right Leg": [0.48, 0.0, 0.0],
            "Left Leg": [-0.38, 0.0, 0.0]
          }
        }
      }
    }
  ]
}
```

### 6.2 Healthy Diagnostic Output From `scripts/check_env.py --json`

```json
{
  "checks": [
    {"name": "python", "ok": true, "level": "FAIL", "detail": "3.12.3 (...)"},
    {"name": "ffmpeg", "ok": true, "level": "FAIL", "detail": "ffmpeg version 6.1.1"},
    {"name": "ffprobe", "ok": true, "level": "FAIL", "detail": "ffprobe version 6.1.1"},
    {"name": "blender_4.0", "ok": true, "level": "PASS", "detail": "Blender 4.0.2"},
    {"name": "python_deps", "ok": true, "level": "FAIL", "detail": "all installed"},
    {"name": "studio_layout", "ok": true, "level": "WARN", "detail": "ok at ~/itw-studio"},
    {"name": "face_decals", "ok": true, "level": "WARN", "detail": "108 decals verified"},
    {"name": "huss_cc_sfx", "ok": true, "level": "WARN", "detail": "huss_cc_0..2 ready"}
  ]
}
```

---

## 7. Stage-to-Stage Integrity Rules (Quick Reference)

1. **Token Lock (`script.txt` == `timings.json` == `plan.json`):** `build_epNNN.py` halts immediately if a single punctuation mark or word differs between prose files.
2. **Physics Isolation (`prebake.py`):** Run physics ODEs once locally before GPU uploads; Colab T4 workers only read static `segs_cpu/*.json`.
3. **Resumable Chunking (`loops.sh`):** Pull rendered tarballs in `<= 35 MB` chunks so mid-run disconnects never corrupt finished beats.
4. **Zero Frame-Count Drift (`transitions.py`):** Optical transitions overwrite PNG plates in-place via `.tmp.png -> os.replace()`, preserving frame count `11,214 == 467.25 s × 24`.

→ Next: read [`02_tool_choices.md`](./02_tool_choices.md) to pick the free local or paid cloud backend for every pipeline stage.
