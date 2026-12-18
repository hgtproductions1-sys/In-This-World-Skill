# 00 — Quickstart: From Clone to Final Master

This is the shortest end-to-end path to set up `$ITW_STUDIO`, inspect the Episode 26 v5 benchmark, and produce a new episode (`ep027`).

> **Important**: All scripts below resolve paths relative to `$ITW_STUDIO` (`~/itw-studio` by default) and read `$ITW_STUDIO/.venv/bin/python` rather than system `python3`.

---

## 1. Prerequisites

| Tool / Package | Requirement | Purpose |
|---|---|---|
| OS | Linux x86_64 (Ubuntu 22.04/24.04 recommended) or macOS/WSL | Runs Blender headless + Python toolchain |
| Python | 3.10–3.12 (`python3-venv`) | Studio scripts & local pre-baking |
| `ffmpeg` + `ffprobe` | System binary on `PATH` (with `libass`) | ASS subtitle burn-in, EBU R128 loudnorm, H.264 encode |
| Blender | **4.0.2** exact (`setup_studio.sh` downloads Linux x64) | Headless EEVEE 3D rendering (`blender_vfx.py`) |
| Git + rsync + curl | Standard system packages | Upstream engine clone + overlay sync |
| GPU (pick one) | Google Colab T4, local NVIDIA ≥ 8 GB, RunPod/Vast, or CPU | Voice cloning (`Chatterbox 500M`) + EEVEE rendering |

---

## 2. Step 0 — Install the Studio (Once)

Clone this repository and run `scripts/setup_studio.sh`:

```bash
git clone https://github.com/hgtproductions1-sys/In-This-World-Skill.git
cd In-This-World-Skill

# Configures $ITW_STUDIO (default ~/itw-studio), clones upstream TSE @ 709befb,
# overlays our v5 studio modules, creates .venv, and installs Blender 4.0.2.
bash scripts/setup_studio.sh
```

Export the runtime environment variables in your shell (add to `~/.bashrc` for persistence):

```bash
export ITW_STUDIO="${ITW_STUDIO:-$HOME/itw-studio}"
export ITW_OUT_DIR="${ITW_OUT_DIR:-$HOME/itw_out}"
export BLENDER_BIN="${BLENDER_BIN:-$ITW_STUDIO/blender-4.0.2-linux-x64/blender}"
mkdir -p "$ITW_OUT_DIR"
```

Verify the installation:

```bash
"$ITW_STUDIO/.venv/bin/python" scripts/check_env.py
```

---

## 3. Download External Licensed Assets (Once)

To keep this repository clean (~9 MB) and licensing transparent, bulk 3D kits, CC0 music, and Blender binaries are installed locally rather than vendored:

1. **CC0 3D Fantasy Kits** → `$ITW_STUDIO/town-story-engine/assets/fantasy_cc0/`  
   (`castle_kit`, `kaykit_dungeon`, `kaykit_medieval`, `crystals`, `kaykit_halloween`, `kaykit_adventurers`, `kaykit_skeletons`) and `assets/kenney_holiday`. See `references/04_characters_sets_assets.md` and `references/18_licensing.md`.
2. **CC0 Music Tracks** → `~/music_cc0/` (paths mapped in `studio/townvid/shared/music_lib.py`).
3. **"Huss Huss Huss" SFX (CC BY 4.0)**:
   - Download `"Huss Huss Huss Sound Effect"` from [Free Sounds Library](https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/).
   - Slice it into `huss_cc_0.wav`, `huss_cc_1.wav`, `huss_cc_2.wav`, and `huss_cc_3x.wav`:
     ```bash
     cd "$ITW_STUDIO"
     .venv/bin/python colab/huss_cut.py /path/to/huss_source.wav
     ```
4. **Procedural SFX, Avatars & Face Decals**:
   ```bash
   cd "$ITW_STUDIO"
   .venv/bin/python townvid/shared/build_kr_sfx.py
   .venv/bin/python townvid/shared/build_kr_avatars.py
   .venv/bin/python town-story-engine/tools/build_expressive_faces.py
   ```
5. **Precompute Set Collision Boxes** (one set per Blender process!):
   ```bash
   cd "$ITW_STUDIO/town-story-engine"
   for s in kr_hunter_citadel kr_crimson_gate_bridge kr_monarch_sanctum; do
     "$BLENDER_BIN" -b --factory-startup --python bounce/tools/export_collide.py -- "$s"
   done
   ```

---

## 4. Build & Verify Your Episode (`ep027` Example)

Scaffold a new episode from `templates/`:

```bash
mkdir -p "$ITW_STUDIO/townvid/episodes/027"
cp templates/ep_config.py "$ITW_STUDIO/townvid/episodes/027/ep_config.py"
cp templates/build_epNNN.py "$ITW_STUDIO/townvid/episodes/027/build_ep027.py"
cp templates/script_template.md "$ITW_STUDIO/townvid/episodes/027/script.md"
```

Generate episode-specific GPU/Colab helper scripts:

```bash
cd "$ITW_STUDIO"
.venv/bin/python colab/make_episode_scripts.py --ep 027 --clip ep27_my_story --nseg 64
```

Then run the 8 core production commands in order:

```bash
cd "$ITW_STUDIO"

# 1. Generate initial plan.json, script.txt, and story.py stub
.venv/bin/python townvid/episodes/027/build_ep027.py

# 2. Voice generation + ASR verification + huss splice + word alignment -> timings.json
#    (Default: Chatterbox 500M on Colab T4; swap with kokoro_voice.py for CPU local)
.venv/bin/python townvid/shared/colab_viral_voice.py --ep 027 --session blender

# 3. Rebuild plan.json locked to real spoken timings.json
.venv/bin/python townvid/episodes/027/build_ep027.py

# 4. Pre-render quantitative audit (motion=100%, facing/standoff/spectator/lip/VFX errors=0)
.venv/bin/python townvid/shared/audit_ep26.py --ep 027

# 5. Camera collision check + automatic shot tuner (repeat build after copying shot_fix.json -> shot_fix_v5.json)
.venv/bin/python colab/ep027/shotcheck_all.py
# If BLOCK/SETBLOCK/CLUTTER > 0:
# .venv/bin/python colab/ep027/shot_tuner.py 0 1 ... 63
# cp colab/ep027/shot_fix.json townvid/episodes/027/shot_fix_v5.json && .venv/bin/python townvid/episodes/027/build_ep027.py

# 6. Visual 6-frame smoke strip on CPU & inspect $ITW_OUT_DIR/ep27_smoke_strip.jpg
.venv/bin/python townvid/shared/cpu_render.py --ep 027 --smoke 0,9,23,38,47,56

# 7. GPU Render (Colab T4 flow: prebake -> upload_assets -> colab_setup_start -> detached loops.sh)
.venv/bin/python colab/ep027/prebake.py
.venv/bin/python colab/ep027/upload_assets.py
.venv/bin/python colab/ep027/colab_setup_start.py
setsid nohup bash colab/ep027/loops.sh 027 ep27_my_story 64 > /tmp/itw_loops.log 2>&1 & disown

# 8. After LOOPS_ALL_DONE: join + transitions + master + QC + Drive delivery
.venv/bin/python townvid/shared/cpu_render.py --ep 027 --join-only
.venv/bin/python townvid/shared/master.py --ep 027
.venv/bin/python townvid/shared/upload_folder_episode.py --ep 027
```

---

## 5. Re-Running or Inspecting Ep26 (`026`)

All Episode 26 scripts, 64-beat script, `ep_config.py`, `shot_fix_v5.json`, and guideline visuals are already included in `studio/townvid/episodes/026/` and `assets/guidelines/`. See `examples/ep26_one_million_mortal_swings/README.md` for a full tour.
