# 14. GPU & CPU Render Pipeline (Blender 4.0.2 EEVEE, Colab T4, RunPod & Local)

> **Purpose:** Complete orchestration guide for converting baked `segs_cpu/*.json` scenes into crisp `1280×720` EEVEE 4-sample plates—via **free warm Google Colab T4 daemons** (`prebake.py` + `upload_assets.py` + `colab_setup_start.py` + `ep26_v5_daemon.py` + detached **`loops.sh`** pulling `<= 35 MB` tarballs), targeted **luma pass-2 re-renders (`colab_pass2.py`)**, paid **RunPod RTX 4090 pods** (`runpod_render.py`), local GPUs, or **CPU smoke fallback (`cpu_render.py`)**.
> **Canonical Sources:** [`blender_render.py`](../studio/engine_overlay/town-story-engine/bounce/render/blender_render.py), [`colab_setup_start.py`](../studio/colab/colab_setup_start.py), [`loops.sh`](../studio/colab/loops.sh), [`runpod_render.py`](../studio/townvid/tools/runpod_render.py), [`cpu_render.py`](../studio/townvid/shared/cpu_render.py).

---

## 1. Per-Episode GPU Script Generation (`make_episode_scripts.py`)

Never hand-edit hardcoded paths when spinning up a new episode (`ep027`)! Run [`make_episode_scripts.py`](../studio/colab/make_episode_scripts.py) to generate custom `prebake`, `upload`, `daemon`, `pull`, and `loops.sh` wrappers pointing cleanly to your `CLIP_NAME` and beat count:

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/make_episode_scripts.py" \
  --ep 027 --clip ep027_my_story --nseg 64
```

---

## 2. Blender 4.0.2 Headless EEVEE CLI & Settings (`blender_render.py`)

[`blender_render.py`](../studio/engine_overlay/town-story-engine/bounce/render/blender_render.py) drives Blender `4.0.2` (`scene.render.engine = "BLENDER_EEVEE"`):

```bash
"$BLENDER_BIN" -b --python "$ITW_STUDIO/town-story-engine/bounce/render/blender_render.py" -- \
  <bake.json> <outdir> --res 1280x720 --samples 4 --blur 0.0 --dof 0 --quality final
```

| CLI Flag | Default | Valid Options & Exact Behavior |
|---|---|---|
| `--res` | `540x960` | Ep26 GPU plates use **`1280x720`** (then Lanczos+unsharp upscaled to `1920x1080` in `master.py`) |
| `--samples` | `16` | `2` (`CPU smoke`), **`4`** (Ep26 v5 T4 EEVEE HQ), `16–32` (Cycles / offline studio) |
| `--blur` | `0.5` | Ep26 sets `0.0` (razor-sharp action frames; optical blur injected selectively in `transitions.py`) |
| `--dof` | `0` | **`0`** auto from look (`~3 px` med / `~6 px` close day; `5/8.5/11 px` night); `>0` fixed f-stop (`1.22–1.35` on `bullet_cam`); `<0` off |
| `--quality` | `"auto"` | `"auto"` selects `"final"` when width `>= 1080` or samples `>= 32` (`use_raytracing`, `3` shadow rays, `12` steps, `shadow_resolution_scale=1.0`) |
| `--frames` | all | `"a-b"` (`1`-indexed single frame / slice for instant CPU look-dev probe) |
| `--look` | `None` | Overrides set look directly (`looks_v5.py` keys) without re-baking 480 Hz physics |

EEVEE compositing & I/O tunings baked into `blender_render.py`:
- `view_transform = "Standard"`, `look = "None"` (vibrant anime contrast instead of washed Filmic grey)
- Bloom: `use_bloom=True`, `threshold=1.18`, `intensity=0.044`, `radius=5.6`, `knee=0.5`, `clamp=2.2`
- Fast PNG compression: **`compression = 15`** whenever `GPU_HQ=1`, `CINEMA_HQ=1`, or `CPU_FAST=1`

---

## 3. Step-by-Step Colab T4 Warm-Daemon Pipeline (Ep26 v5 Default — `$0`)

### Step 3.1 — Pre-Bake Locally (`prebake.py`)

Always bake all `64` scenes on local CPU (`~20–40 s`) rather than transferring `story.py` physics workloads onto Colab:

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/prebake.py"
# Writes segs_cpu/seg_000..063.json + plan.json + bake_done
```

### Step 3.2 — Start Warm `"blender"` Session & Detached 3-Worker Daemon

**Rule #9 (`SKILL.md`) CRITICAL:** Agent terminal shells time out after `~10–25 min`. Always launch Colab upload/monitor loops inside detached **`setsid nohup ... & disown`** background sessions!

```bash
# 1. Allocate single warm Colab T4 session named "blender" (never stop while running),
#    auto-install Blender 4.0.2 if cold, upload light tarball + 3-worker daemon:
setsid nohup "$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/colab_setup_start.py" \
  > /tmp/colab_setup.log 2>&1 < /dev/null & disown

# 2. Launch detached loops.sh to pull completed segments in <= 35 MB tar batches & run pregrade.py live:
setsid nohup bash "$ITW_STUDIO/colab/loops.sh" \
  > /tmp/loops.log 2>&1 < /dev/null & disown
```

How `ep26_v5_daemon.py` + `loops.sh` maximize throughput & reliability:
- Spawns **`3` concurrent Blender processes** across the Colab T4 GPU (`16 GB` VRAM).
- Checks existing output archives before each segment so crashed/disconnected sessions resume mid-episode cleanly.
- Batches completed frames into **`<= 35 MB` chunked tarballs** pulled sequentially by `loops.sh`, keeping Colab network downloads immune to large-transfer timeouts while `pregrade.py` color-grades local plates in parallel!

### Step 3.3 — Targeted Pass-2 Look Re-Render (`colab_pass2.py`)

If Step 7 luma check (`looks_v5.py`) spots dark hero beats `< ~40 / 255`:
```bash
# Re-renders ONLY dark segment indices with updated looks_v5 lighting on the warm T4 session:
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/colab_pass2.py" --segs 23,28,33,47
```

---

## 4. Paid Cloud GPU (`runpod_render.py`), Local GPU & CPU Fallback

### 4.1 RunPod RTX 4090 / A100 (`--max-usd` Watchdog Guard)

```bash
export RUNPOD_API_KEY="rp_..."
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/tools/runpod_render.py" 026 \
  --gpu "NVIDIA GeForce RTX 4090" --max-usd 2.5
```
Provisions pod via GraphQL/SSH, downloads Blender `4.0.2`, renders all segments in `~6–10 min`, pulls PNGs, and **always terminates the pod inside `finally:`** plus halts automatically if billed spend nears `--max-usd`.

### 4.2 Local Workstation GPU or CPU Smoke/Range (`cpu_render.py`)

```bash
# Fast 6-frame CPU visual smoke strip (~60 s):
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/cpu_render.py" --ep 026 --smoke 0,9,23,38,47,56

# Resumable local GPU/CPU segment batch (pass GPU_HQ=1 on local NVIDIA):
GPU_HQ=1 "$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/cpu_render.py" --ep 026 --range 0-15 --no-join

# Post-join only after GPU tarballs are pulled & extracted into segs/:
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/cpu_render.py" --ep 026 --join-only
```

### 4.3 Free Kaggle GPU (`T4 ×2`, ~30 hrs/week — `kaggle_gpu_render.py`)

When you want **$0 headless cloud GPU** without Colab compute units, use [`kaggle_gpu_render.py`](../studio/townvid/shared/kaggle_gpu_render.py) (full guide in [`26_kaggle_free_gpu_rendering.md`](./26_kaggle_free_gpu_rendering.md)):

```bash
# 1. Verify token & check weekly quota (~30 GPU hrs/week on phone-verified accounts)
python3 "$ITW_STUDIO/townvid/shared/kaggle_gpu_render.py" --check-auth

# 2. Smoke test or full T4 x2 render (4 workers, chunked <=150 MB output tars, 11.2h checkpoint)
python3 "$ITW_STUDIO/townvid/shared/kaggle_gpu_render.py" --ep 028 --segs 0,14,24 --smoke
python3 "$ITW_STUDIO/townvid/shared/kaggle_gpu_render.py" --ep 028 --workers 4 --res 1280x720 --samples 4 --dof 0 --join
```

---

## 5. GPU Render Troubleshooting Matrix

| Error / Bottleneck | Cause | Remediation |
|---|---|---|
| `ERR_NO_CODE` / OAuth failure | Expired `$COLAB_OAUTH_CODE_V*` token | Refresh OAuth env var once & re-run `colab_setup_start.py` |
| Render stalls or slows down midway | `hide_render` used on custom VFX props | Verify `blender_vfx.py` uses `scale=(0,0,0)` keys (`use_persistent_data=True`) |
| Incomplete frame directories | Colab session preempted mid-segment | Re-run `colab_setup_start.py`; daemon skips finished archives cleanly |
| Colab tarball download hangs | Single batch tarball exceeded `50–100 MB` | Keep `loops.sh` batch size `<= 35 MB` per pull |

---

## 6. Exact Internals of the Detached Colab T4 Loop

### 6.1 3-Worker Longest-First Daemon (`ep26_v5_daemon.py`)

[`ep26_v5_daemon.py`](../studio/colab/ep26_v5_daemon.py) runs directly inside the warm Colab runtime (`/content/ep26_v5_gpu.log`) with 3 concurrent threads:
- **Longest-Segment-First Packing:** Sorts segments descending by `os.path.getsize("bake.json")` so heavy climax scenes start on Idle Workers 0–2 immediately instead of blocking the tail end of the batch!
- **Per-Frame Resume (`s .. n`):** Scans existing `%04d.png` (`size > 1024 B`) inside `segs_cpu/<i>/frames/`, passing `--frames {s}-{n}` to Blender `4.0.2` so preempted segments resume mid-shot without re-rendering completed frames.
- **Headless NVIDIA EGL Environment:** Injects `LD_LIBRARY_PATH=/usr/lib64-nvidia:...`, `__EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json`, `GPU_HQ=1`, `CINEMA_HQ=1`, `BOUNCE_FPS=24`, `TSE_ASPECT=16:9` across up to 3 automatic retries (`--res 1280x720 --samples 4 --blur 0.0 --dof 1 --quality preview`).

### 6.2 Bounded `<= 35 MB` Puller & Rolling Pre-Grade (`pull_colab_ep26_v5.py` + `loops.sh`)

Large single archives drop Colab's HTTP proxy connection. [`pull_colab_ep26_v5.py`](../studio/colab/pull_colab_ep26_v5.py) and [`loops.sh`](../studio/colab/loops.sh) solve this cleanly:

```bash
# Exact detached execution loop inside studio/colab/loops.sh (60 iterations max):
for k in $(seq 1 60); do
  timeout 590 .venv/bin/python $A/pull_colab_ep26_v5.py > /tmp/itw_pull_$k.log 2>&1
  grep -hE "Extracted|DONE_ALL|Error|error" /tmp/itw_pull_$k.log | tail -3
  OMP_NUM_THREADS=1 timeout 900 .venv/bin/python $A/pregrade.py $ALL --max 2600 2>&1 | grep -E "TODO|LEFT|Traceback" | tail -2
  grep -q "DONE_ALL=True" /tmp/itw_pull_$k.log && { echo LOOP_PULL_DONE; break; }
  sleep 10
done
```

Key reliability features in `pull_colab_ep26_v5.py`:
- **4-Segment Batches Split at `35M`:** Packs `4` completed segments at a time via `tar -cf - ... | split -a 4 -b 35M -d - /content/ep26_batch_{batch}_p_`.
- **Byte-Exact 2-Worker Fetch:** Verifies `lpart.stat().st_size == rsz` with up to 4 retries per part before streaming `cat ... | tar -xf - -C $ENGINE`.
- **Time-Budget Checkpoints (`390 s`):** Exits cleanly with `DONE_ALL=False checkpoint` before hitting shell timeouts so the next `loops.sh` iteration resumes seamlessly and runs rolling `pregrade.py` (`--max 2600`) in parallel!

### 6.3 Exact Files Generated by `make_episode_scripts.py`

Running `python studio/colab/make_episode_scripts.py --ep NNN --clip epNNN_slug --nseg 64` instantiates `12` isolated episode scripts under `studio/colab/epNNN/` (`prebake.py`, `colab_setup_start.py`, `epNNN_run_daemon.py`, `pull_colab_epNNN.py`, `pregrade.py`, `colab_pass2.py`, `colab_looktest.py`, `colab_proof.py`, `shotcheck_all.py`, `shot_tuner.py`, `upload_assets.py`, `loops.sh` chmod `+x`). Always inspect `epNNN/colab_pass2.py` to match your episode's dark look keys (`LOOKS` names) before executing Pass 2.

---

## 7. Pre-Bake Packaging (`prebake.py`), Asset Bundling (`upload_assets.py`) & Resume Integrity

### 7.1 Dual-Worker Pre-Bake Archive (`/tmp/epXX_v5_code_bakes.tar.gz`)

[`prebake.py`](../studio/colab/prebake.py) enforces `TSE_ASPECT="16:9"`, `BOUNCE_FPS="24"`, `CINEMA_HQ="1"`, `OMP_NUM_THREADS="1"`, bakes all `64` segments via `ProcessPoolExecutor(2)`, and bundles strictly the Python runtime + scene JSONs (`bounce/core`, `moves`, `camera`, `tools`, `render`, `plan.json`, `story.py`, `timings.json`, and all `segs_cpu/*/bake.json` excluding `__pycache__`):

```bash
# Re-package code + bakes only (skips re-baking when bake.json files are already fresh):
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/prebake.py" --tar
```

### 7.2 Selective `fantasy_cc0` Upload (`upload_assets.py` Lines 14–45)

Sending an entire uncompressed 3D kit library over Colab wastes gigabytes of upload bandwidth. [`upload_assets.py`](../studio/colab/upload_assets.py) parses `bounce/render/setlib/*.py` and `world_vista.py` using regex to collect ONLY the referenced subpaths across `castle_kit`, `kaykit_dungeon`, `kaykit_medieval`, `crystals`, `kaykit_halloween`, `kaykit_adventurers`, and `kaykit_skeletons` (alongside matching `.bin` buffers & sibling `.png` textures), builds `/tmp/tse_assets.tar` once (skipping rebuild unless `--rebuild`), and verifies `UNPACK_OK` on `/content/tse` after unpacking.

### 7.3 Frame-Level Corruption Recovery (`cpu_render.py` Lines 136–160 & 222–258)

- **Minimum PNG Sanity Floor (`1024` Bytes):** Both `ep26_v5_daemon.py` and `cpu_render.py` delete/overwrite any partial `%04d.png` smaller than `1024` bytes and resume strictly from `start_fr .. expected`.
- **Clean Join Normalization (`cpu_render.py --join-only`):**
  1. Iterates `story.SEGMENTS[0..63]`, padding rare missing trailing tail frames cleanly (`while len(src) < need: src.append(src[-1])`), and strips orphan PNGs inside `frames_cpu/`.
  2. Executes `grade.grade_files(pairs, "vivid")` (skipping already-pregraded timestamps from `loops.sh`!).
  3. Invokes `transitions.apply_ep26_transitions(CLIP, joined_dir, fps=24)` in-place across all `11,214` PNGs (`0` frame drift) and captures appended audio cues straight into `sfx.json` + `amb.json`.

---

## 8. Inside `blender_render.py` (`Lines 101–183`) & Measured Ep26 Timings

### 8.1 Scene Quality Settings & Handheld Prop Parenting

1. **Texture Crispness (`lines 101–108`):** Standard quality enables `FILTER_16` anisotropic texture filtering (`FILTER_2` on fast preview) and disables `film_transparent` so distant citadel studs remain razor-sharp down to the horizon.
2. **Vertical Sensor Lock (`lines 111–118`):** Pins camera `sensor_fit = "VERTICAL"`, `sensor_height = 24.0`, `clip_start = 0.1`, `clip_end = 5000`, and `rotation_mode = "QUATERNION"` so `shots.py` projection equations match Blender pixels sub-pixel accurately across `16:9` AND `9:16`.
3. **Classic Avatar Textures & `Right Arm` Props (`lines 128–183`):** Imports `assets/avatars_classic/` (`body.png`, `face.png`, accessories), enables mesh shadows, and attaches `HELD` items directly beneath `"Right Arm"` using `propinfo.grip(kind)` transforms (special-casing `phone` + glowing screen and `camera` lens/flash rigs).

### 8.2 Verified Episode 26 v5 End-to-End Runtime Profile (`FUTURE_GUIDELINE_SPEC.md`)

| Stage | Infrastructure Used | Measured Ep26 v5 Metrics |
|---|---|---|
| Local Pre-Bake (`prebake.py`) | Dual-worker CPU | `64 / 64` segments baked → **`4.61 MB` `.tar.gz`** (`~30 s`) |
| Detached Colab T4 GPU | `3` concurrent Blender `4.0.2` workers | **`11,214` frames** @ `1280×720`, `samples=4`, `--dof 1` |
| Bounded Transfer + Pre-Grade | `loops.sh` (`<= 35 MB` parts + `pregrade.py`) | **`1.9 min` local final join** + `32` transitions (`813` optic fr) |

### 8.3 Live Colab GPU Monitoring & Preemption Recovery Commands

Once `colab_setup_start.py` and `loops.sh` are running detached under `setsid nohup ... & disown`, monitor progress safely without interrupting workers or restarting the warm `"blender"` session:

```bash
# 1. Watch live download + rolling vivid-grade progress:
tail -n 25 /tmp/itw_loops.log

# 2. Check latest 35 MB split-tar pull batch status:
ls -t /tmp/itw_pull_*.log | head -n 1 | xargs tail -n 15

# 3. Verify how many final 0001..11214.png plates are pre-graded locally:
ls -1 "$ITW_STUDIO/town-story-engine/bounce/clips/ep26_mortal_sovereign/frames_cpu"/*.png | wc -l

# 4. If a Colab T4 session disconnected mid-run after 42/64 segments:
#    Re-launch colab_setup_start.py (skips already-completed segments in segs_cpu/<i>/frames) + loops.sh!
setsid nohup "$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/colab_setup_start.py" > /tmp/colab_resume.log 2>&1 < /dev/null & disown
setsid nohup bash "$ITW_STUDIO/colab/loops.sh" 026 ep26_mortal_sovereign 64 > /tmp/itw_loops.log 2>&1 < /dev/null & disown
```

→ Next: read [`15_master_qc_delivery.md`](./15_master_qc_delivery.md) to run `--join-only`, `master.py`, inspect `qc_report.json`, and upload final deliverables to Drive.




