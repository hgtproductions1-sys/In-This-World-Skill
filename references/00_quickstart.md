# 00. Quickstart — From Clean Clone to Final 16:9 Master MP4

> **Goal:** Take a completely fresh Linux workstation (or local VM + Google Colab T4) from cloning **In This World Skill** to a mastered, YouTube-ready **16:9 `1920×1080` `24 fps` H.264 anime episode** (`467.25 s`, `-14.0 LUFS`) matching the locked **Episode 26 v5 (*One Million Mortal Swings*)** standard—using **zero paid subscriptions (`$0`)** or optional paid APIs/GPUs.

---

## 1. System Prerequisites & Disk Budget

Verify your host workstation satisfies these baseline dependencies before bootstrapping:

| Requirement | Minimum | Recommended | Check Command |
|---|---|---|---|
| **OS** | Ubuntu 22.04 / Debian 12 / WSL2 | Ubuntu 24.04 x86_64 | `uname -a` |
| **Python** | `3.10+` | `3.12` | `python3 --version` |
| **FFmpeg / ffprobe** | `5.0+` (`libx264`, `loudnorm`) | `6.1+` | `ffmpeg -version && ffprobe -version` |
| **Blender** *(local or Colab)* | `4.0.2` (Colab & `setup_studio.sh` default) | `4.0.2` headless Linux x64 | `blender --version` |
| **RAM** | `8 GB` (with Colab T4 GPU) | `16–32 GB` | `free -h` |
| **Disk** | `18 GB` free (Blender + kits + renders) | `45 GB` SSD | `df -h .` |

---

## 2. Clean Bootstrap (`setup_studio.sh` + `check_env.py`)

### Step 2.1 — Install System Packages & Clone This Repository

```bash
sudo apt-get update && sudo apt-get install -y \
  ffmpeg python3-pip python3-venv git rsync curl xz-utils \
  libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libxkbcommon0 libsm6 libice6 libegl1

git clone https://github.com/hgtproductions1-sys/In-This-World-Skill.git
cd In-This-World-Skill
```

### Step 2.2 — Run `scripts/setup_studio.sh`

[`scripts/setup_studio.sh`](../scripts/setup_studio.sh) automates the entire `$ITW_STUDIO` layout deterministically:
- Clones upstream **`CocajolaOffical/town-story-engine`** at pinned commit **`709befb`** (MIT License) into `$ITW_STUDIO/town-story-engine/`
- Overlays all v5 fixes from [`studio/engine_overlay/town-story-engine/`](../studio/engine_overlay/town-story-engine/)
- Syncs `studio/townvid/`, `studio/tools/`, and `studio/colab/` into `$ITW_STUDIO/`
- Creates `$ITW_STUDIO/.venv` and installs core CPU/mastering packages (`numpy`, `scipy`, `pillow`, `opencv-python-headless`, `soundfile`, `pocketsphinx`, `edge-tts`, `faster-whisper`, `librosa`)
- Downloads headless **Blender `4.0.2`** into `$ITW_STUDIO/blender-4.0.2-linux-x64/blender`

```bash
# Full setup including Blender 4.0.2 and .venv:
bash scripts/setup_studio.sh

# Add --with-colab if driving a free Google Colab T4 session via uv + google-colab-cli:
bash scripts/setup_studio.sh --with-colab

# Optional flags when Blender or .venv already exist elsewhere:
# bash scripts/setup_studio.sh --skip-blender --skip-venv
```

### Step 2.3 — Export Environment Variables & Verify Health

Add these exports to `~/.bashrc` (zero hardcoded local paths inside episode code):

```bash
export ITW_STUDIO="${ITW_STUDIO:-$HOME/itw-studio}"
export ITW_OUT_DIR="${ITW_OUT_DIR:-$HOME/itw_out}"
export BLENDER_BIN="${BLENDER_BIN:-$ITW_STUDIO/blender-4.0.2-linux-x64/blender}"
export BOUNCE_FPS=24
export TSE_ASPECT=16:9
```

Run the bundled health diagnostic script ([`scripts/check_env.py`](../scripts/check_env.py)):

```bash
"$ITW_STUDIO/.venv/bin/python" scripts/check_env.py
# Or emit machine-readable JSON for CI/agent verification:
"$ITW_STUDIO/.venv/bin/python" scripts/check_env.py --json
```

Confirm `"ffmpeg"`, `"ffprobe"`, `"python_deps"`, and `"studio_layout"` pass cleanly (`"blender_4.0"` passes unless you rely exclusively on Colab GPU rendering).

---

## 3. One-Time External Assets Setup

Download external assets cleanly into `$ITW_STUDIO` / `~/music_cc0/` (kept out of Git to respect upstream licenses and lightweight clones):

```bash
# 1. Build all 16 Korean Light Novel R6 character avatars (outfit UV atlases + tinted donor catalog accessories)
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/build_kr_avatars.py"

# 2. Build 18 emotions x 6 mouth states = 108 high-contrast R6 face decals
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/town-story-engine/tools/build_expressive_faces.py"

# 3. Build 14 Forma KR Light Novel weapons/hologram meshes (requires Blender 4.0.2 or pre-exported .glb in assets/forma/)
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/build_forma_kr_novel.py"

# 4. Generate pure copyright-free 48 kHz procedural SFX + ambience beds
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/build_kr_sfx.py"

# 5. Slice CC BY 4.0 Free Sounds Library "Huss Huss Huss Sound Effect" into crisp single bursts
#    Download source from https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/ -> ~/Downloads/huss_fsl.wav
(cd "$ITW_STUDIO/town-story-engine" && "$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/huss_cut.py" ~/Downloads/huss_fsl.wav)
```

Verify generated character and SFX assets exist:
```bash
ls "$ITW_STUDIO/town-story-engine/assets/avatars_classic/seo_jin/avatar.json"
ls "$ITW_STUDIO/town-story-engine/assets/generated/faces/determined_talk_a.png"
ls "$ITW_STUDIO/town-story-engine/assets/sfx/huss_cc_0.wav"
```

*(Also download the 9 OpenGameArt CC0 tracks defined in `ep_config.py` into `~/music_cc0/action_magic/`—exact URLs in [`20_external_references_repos_and_assets.md`](./20_external_references_repos_and_assets.md).)*

---

## 4. Scaffold & Produce a New Episode (`ep027`) or Run Ep26

### Step 4.1 — Copy Starter Templates & Generate Per-Episode Helper Scripts

```bash
mkdir -p "$ITW_STUDIO/townvid/episodes/027"
cp templates/script_template.md "$ITW_STUDIO/townvid/episodes/027/script.md"
cp templates/ep_config.py       "$ITW_STUDIO/townvid/episodes/027/ep_config.py"
cp templates/build_epNNN.py     "$ITW_STUDIO/townvid/episodes/027/build_ep027.py"

# Generate Colab/GPU prebake, upload, daemon & pull wrappers tuned to episode 027:
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/make_episode_scripts.py" \
  --ep 027 --clip ep027_my_story --nseg 64
```

Or run the locked benchmark Episode 26 directly (`$ITW_STUDIO/townvid/episodes/026/`).

### Step 4.2 — Voice Generation & Forced Word Alignment (`timings.json`)

**Option A — GPU Viral Narrator (Ep26 v5 Standard: Chatterbox 500M + faster-whisper + pocketsphinx):**
Ensure your warm Colab T4 session named `blender` is running (`colab login` / OAuth code configured), then:
```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/colab_viral_voice.py" \
  --ep 026 --session blender
```
This clones Edge-neural prompts per role (`narrator = AndrewMultilingualNeural -6Hz`), retries seeds until `faster-whisper` similarity `>= 0.90` (`System >= 0.96`, Ep26 mean `0.972`), applies viral speed/pitch lift (`1.04–1.12×`), splices `huss_cc_0..2.wav` (`0.23 s` step), and computes exact `timings.json`.

**Option B — 100% Local CPU Fallback (`$0`, no Colab needed for VO):**
```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/kokoro_voice.py" --ep 026
```

### Step 4.3 — Build 64-Beat Visual Plan & Pass Pre-Render Quality Gates

```bash
# 1. Compile beats -> plan.json, script.txt, story.py
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/episodes/026/build_ep26.py"

# 2. Run mandatory motion, duel facing, lip-sync, VFX & slow-mo audit
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/audit_ep26.py" --ep 026

# 3. Scan every camera shot across all 64 segments for walls, obstacles & backwards speakers
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/shotcheck_all.py"

# 4. If shotcheck flags any issues, auto-repair via greedy search -> shot_fix_v5.json, then rebuild
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/shot_tuner.py" 14 28 49
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/episodes/026/build_ep26.py"
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/shotcheck_all.py"
```

### Step 4.4 — Visual CPU Smoke Strip Verification (Before GPU Spend)

Render 6 single key milestone frames cleanly on local CPU (`~60–90 s`) and inspect them with your own eyes:

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/cpu_render.py" \
  --ep 026 --smoke 0,9,23,38,47,56
```

Open `$ITW_OUT_DIR/ep26_smoke_strip.jpg` and check silhouettes, duel facing, weapon grips, and VFX transparency!

---

## 5. Pre-Bake & Render (`1280×720` EEVEE 4-Sample Plates)

### Step 5.1 — Local 480 Hz Pre-Bake (`prebake.py`)

Pre-simulate all 64 segments at `480 Hz` damped springs locally (`~20–40 s` multi-core CPU) so GPU nodes spend zero cycles on Python math:

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/prebake.py"
```

### Step 5.2 — Dispatch Full GPU Render

| Render Backend | Command | Time (`64` segs) | Notes |
|---|---|---|---|
| **Google Colab T4** *(Default `$0`)* | `setsid nohup "$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/colab_setup_start.py" > /tmp/colab_start.log 2>&1 &`<br>`setsid nohup bash "$ITW_STUDIO/colab/loops.sh" > /tmp/loops.log 2>&1 &` | `~25–35 min` | `ep26_v5_daemon.py` runs 3 parallel Blender workers; `loops.sh` pulls `<= 35 MB` tarballs & runs live `pregrade.py` |
| **RunPod RTX 4090** | `"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/tools/runpod_render.py" 026 --gpu "NVIDIA GeForce RTX 4090" --max-usd 2.5` | `~6–10 min` | Enforces `--max-usd` spend guard & terminates pod automatically |
| **Local NVIDIA GPU / CPU Batch** | `"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/cpu_render.py" --ep 026 --range 0-9 --no-join` | Variable | Resumable segment ranges (`GPU_HQ=1` accelerates local CUDA/EEVEE) |

### Step 5.3 — Luma Readability Check & Targeted Pass-2 Fix

Inspect graded mean luma per beat; if any dark Sanctum or Bridge crisis beat reads `< ~40 / 255`:
1. Lift look ambient/sun/exposure inside `looks_v5.py` / `sets.py`.
2. Re-render **only** those dark segments cleanly via `colab_pass2.py` (never wipe all 64 segments!).

---

## 6. Post-Production, Mastering & Delivery

```bash
# 1. Pre-grade raw 1280x720 frames (vivid LUT), inject 32 OpenCV cinema transitions + 813 bullet-optic frames, & compile foley
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/cpu_render.py" --ep 026 --join-only

# 2. Render lower-third ASS pop-in captions (550 chunks), 17 top HUD banners, 9-phase CC0 music + EXTRA_SFX,
#    two-pass EBU R128 -14.0 LUFS mix, Lanczos+unsharp 1920x1080 encode, 6 QA stills, contact sheet & thumbnail
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/master.py" --ep 026

# 3. Verify all_gates_passed == true
cat "$ITW_OUT_DIR/ep26/qc_report.json"

# 4. Deliver final folder to Google Drive (optional) or bundle clean zip
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/upload_folder_episode.py" --ep 026
```

Final deliverables under `$ITW_OUT_DIR/ep26/`:
- `ep26_One_Million_Mortal_Swings.mp4` (`1920×1080`, `24 fps`, `H.264 High@L4.1`, `AAC 320k`, `-14.0 LUFS`, `0` black frames)
- `ep26_contact_sheet.jpg`, `ep26_thumbnail.jpg`, `ep26_qa_01..06_*.jpg`, `qc_report.json`, and `music_credits.md`.

---

## 7. Quick Troubleshooting Matrix

| Symptom | Root Cause | Fix |
|---|---|---|
| `check_env.py` says `blender_4.0` warning | Blender missing from `$ITW_STUDIO` | Run `bash scripts/setup_studio.sh` or set `export BLENDER_BIN=/path/to/blender` |
| `script/plan mismatch at word N` | Edited prose in `build_epXX.py` without syncing `script.txt` | Keep `write_plan()` source strings locked & re-run `colab_viral_voice.py` |
| Agent shell killed during Colab pull | Long foreground process exceeded terminal timeout | Wrap `colab_setup_start.py` and `loops.sh` in `setsid nohup ... & disown` |
| Dark Sanctum armor silhouettes vanish | Crisp shadows crushed below `40 / 255` | Apply `looks_v5.py` lift & run `colab_pass2.py` on affected segments |
| Colab session OAuth failure | Expired token cookie | Refresh `$COLAB_OAUTH_CODE_V*` once & re-run `colab_setup_start.py` |

→ Next: read [`01_pipeline_overview.md`](./01_pipeline_overview.md) for the exact folder architecture, file contracts, and environment variables.
