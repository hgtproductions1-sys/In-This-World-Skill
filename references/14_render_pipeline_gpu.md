# 14 — Pre-Bake & Headless Blender 4.0.2 GPU Render Pipeline

Render settings are standardized across all backends: **`1280x720`** (upscaled to `1920x1080` at master), **`24 fps`**, **Blender 4.0.2 EEVEE**, `--samples 4`, `--dof 1`, `--blur 0.0`, `--quality preview`, with `BOUNCE_FPS=24 TSE_ASPECT=16:9 GPU_HQ=1 CINEMA_HQ=1`.

> **Critical Rule**: Always pin Blender to **4.0.2** locally and on the GPU worker. Changing Blender minor versions alters EEVEE bloom, shadow softness, and compositor output.

---

## 1. Generate Per-Episode Render Scripts

Do NOT edit Ep26 script paths by hand. Run the generator first:

```bash
cd "$ITW_STUDIO"
.venv/bin/python colab/make_episode_scripts.py --ep 027 --clip ep27_my_story --nseg 64
# Writes $ITW_STUDIO/colab/ep027/{prebake,colab_setup_start,ep027_run_daemon,pull_colab_ep027,pregrade,colab_pass2,colab_looktest,colab_proof,shotcheck_all,shot_tuner,upload_assets}.py + loops.sh
```

Inspect `colab_pass2.py` and `colab_looktest.py` after generating if your episode uses custom look names.

---

## 2. Backend A — Google Colab T4 (Default, Free or Pro)

Uses **`google-colab-cli`** (`uv tool install google-colab-cli` → `colab`) bridged via `studio/tools/colab_blender.py`. Keep **one warm session** named `blender` (`colab new -s blender --gpu T4`), and never stop it mid-job.

### Step-by-Step Colab Execution
```bash
cd "$ITW_STUDIO"

# 1. Pre-bake all 64 segments locally -> segs_cpu/<i>/bake.json + /tmp/ep027_code_bakes.tar.gz (~4-5 MB)
OMP_NUM_THREADS=1 .venv/bin/python colab/ep027/prebake.py

# 2. Pack engine + CC0 kits + avatars + Forma GLBs (/tmp/tse_assets.tar) & unpack on /content/tse (cold VM only)
.venv/bin/python colab/ep027/upload_assets.py

# 3. Verify Blender 4.0.2 on GPU, upload code+bakes, start 3-worker detached daemon
.venv/bin/python colab/ep027/colab_setup_start.py
```

On Colab, `ep26_v5_daemon.py` / `ep027_run_daemon.py` sorts segments longest-first, exports NVIDIA EGL variables (`__EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json`, `LD_LIBRARY_PATH=/usr/lib64-nvidia:...`), and runs **3 parallel Blender processes** with up to 3 automatic retries per segment.

### Detached Pull + Rolling Pre-Grade (`loops.sh`)
Agent/host shells commonly kill background tasks after ~`10–25` minutes, and grading all `11,000+` PNGs at the end takes over `600 s`. Solve both by running `loops.sh` completely detached:

```bash
cd "$ITW_STUDIO"
setsid nohup bash colab/ep027/loops.sh 027 ep27_my_story 64 > /tmp/itw_loops.log 2>&1 & disown
```

What `loops.sh` does every cycle:
1. Calls `pull_colab_ep027.py`, which checks daemon health (`pgrep -f '[e]p027_run_daemon'`) and downloads completed 4-segment chunks in **split tar parts `<= 35 MB`** (safe against Colab download timeouts).
2. Runs `OMP_NUM_THREADS=1 timeout 900 .venv/bin/python pregrade.py ... --max 2600` to vivid-grade frames into `frames_cpu/` **while the GPU is still rendering the remaining segments**, cutting final `--join-only` down to `~1.9 min`.
3. Prints `LOOPS_ALL_DONE` once `DONE_ALL=True` (`64 / 64` segments verified locally) and all `frames_cpu/` PNGs are graded.

### Recovery If Colab Session Expires or Looks Need Tweaking
- **Session Expired**: Open/allocate session `blender` again and run `colab_setup_start.py` (`HAVE_ASSETS` check skips `/content/tse` rebuild if disk survived, or re-run `upload_assets.py` + `colab_setup_start.py`).
- **Dark Beats Found (`luma < 40`)**: Patch `sets.py`, run `colab_pass2.py` to upload the updated `sets.py` and re-render **only** the affected segment numbers, then re-pull/pre-grade those segments.

---

## 3. Backend B — Local NVIDIA GPU (≥ 8 GB VRAM)

Skip Colab tarballs completely and run 2–3 local headless workers directly over `segs_cpu/<i>/bake.json`:

```bash
cd "$ITW_STUDIO/town-story-engine"
OMP_NUM_THREADS=1 ../.venv/bin/python ../colab/ep027/prebake.py
BOUNCE_FPS=24 TSE_ASPECT=16:9 GPU_HQ=1 CINEMA_HQ=1 \
  "$BLENDER_BIN" -b --factory-startup -noaudio \
  --python bounce/render/blender_render.py -- \
  bounce/clips/ep27_my_story/segs_cpu/0/bake.json \
  bounce/clips/ep27_my_story/segs_cpu/0/frames \
  --res 1280x720 --samples 4 --frames 1-<N> --blur 0.0 --dof 1 --quality preview
```
Run `pregrade.py` afterwards to grade `segs_cpu/<i>/frames` → `frames_cpu/`.

---

## 4. Backend C — Paid Cloud GPU (RunPod / Vast.ai / Lambda)

A reference automation pattern sits in `studio/townvid/tools/runpod_engine.py` and `studio/townvid/tools/runpod_render.py` (reads `RUNPOD_API_KEY`, installs Blender 4.0.2 on a Linux GPU pod, renders frames, pulls results, and always calls pod termination inside `finally:` plus a spend cap).
- **Important Note**: `runpod_render.py` was originally authored for the older 9:16 `v2` pipeline (`shot_plan.json`). To use RunPod on the 16:9 v5 pipeline, adapt its upload step to send `/tmp/tse_assets.tar` + `/tmp/epNNN_code_bakes.tar.gz`, invoke `epNNN_run_daemon.py` (`--samples 4 --dof 1`), pull rendered frames, and terminate the pod immediately.

---

## 5. Backend D — CPU Fallback (`cpu_render.py`)

Use `cpu_render.py` for **fast 6-beat smoke strips** (`--smoke 0,9,23,38,47,56`) and single-segment hotfixes (`--range 56-56 --no-join`). A full 11,000-frame episode on CPU is `10–30×` slower than T4 GPU.

---

## 6. Disk Hygiene (`ENOSPC` Prevention)

11,214 raw `1280x720` PNG frames + 11,214 graded PNG frames consume several GB. Once `frames_cpu/` is complete and `final.mp4` passes all QC gates, remove temporary `segs_cpu/*/frames/*.png` and `/tmp/*.tar*` archives while keeping `bake.json` and `final.mp4`.
