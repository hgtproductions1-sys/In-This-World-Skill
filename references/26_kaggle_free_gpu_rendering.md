# 26. Free Kaggle GPU Rendering (`GPU T4 ×2`, Headless Blender 4.0.2 EEVEE)

> **Purpose:** Complete guide for rendering In-This-World episodes on **Kaggle's free `NvidiaTeslaT4` (`GPU T4 ×2`, ~30 hrs/week, 12 h max session)** using the turnkey orchestrator [`kaggle_gpu_render.py`](../studio/townvid/shared/kaggle_gpu_render.py) and official Kaggle agent skills — zero Colab compute units required.
> **Canonical Sources:** [`kaggle_gpu_render.py`](../studio/townvid/shared/kaggle_gpu_render.py), [`blender_render.py`](../studio/engine_overlay/town-story-engine/bounce/render/blender_render.py), [`upload_assets.py`](../studio/colab/upload_assets.py), [`14_render_pipeline_gpu.md`](./14_render_pipeline_gpu.md).

---

## 1. Account Prerequisites & Authentication

1. **Phone-verified Kaggle account:** Kaggle requires mobile phone verification before enabling **GPU** (`NvidiaTeslaT4`) and **Internet** access in batch kernels. Note that Kaggle retired the legacy `NvidiaTeslaP100` on September 15, 2026 — requests for `P100` silently route to **`GPU T4 ×2` (`NvidiaTeslaT4`)**.
2. **Generate an API token:** Visit <https://www.kaggle.com/settings/api> → **API** → **Generate New Token** (copies a `KGAT_<32-hex>` token). Legacy `kaggle.json` (`{"username":"...","key":"..."}`) also remains supported.
3. **Weekly Quota:** Free accounts receive ~30 GPU hours/week. Inspect your remaining balance anytime with:
   ```bash
   kaggle quota
   # or via our orchestrator (verifies auth + CLI + active username):
   python3 studio/townvid/shared/kaggle_gpu_render.py --check-auth
   ```
4. **Auth modes supported by `kaggle_gpu_render.py`** (never prints or logs secret values):
   - `KAGGLE_API_TOKEN` env var (`KGAT_<32-hex>`) — recommended for remote/headless containers.
   - `~/.kaggle/access_token` (`chmod 600`).
   - `KAGGLE_USERNAME` + `KAGGLE_KEY` or `~/.kaggle/kaggle.json` (`chmod 600`).
   - Legacy JSON (`{"username":"...","key":"..."}`) or `username:key` pasted into `KAGGLE_API_TOKEN` — auto-normalized safely in-memory and written to `~/.kaggle/kaggle.json` (`0600`) so `kaggle 2.2.5` never rejects it.
   - OAuth (`kaggle auth login` → `~/.kaggle/credentials.json`).

---

## 2. Installed CLI & Agent Skills

Install via `setup_studio.sh --with-kaggle` (or manually with `uv`):

```bash
# 1. CLI + SDK (note: `six` is required alongside kaggle==2.2.5)
uv pip install --python "$ITW_STUDIO/.venv/bin/python" -U "kaggle>=2.2.5" "kagglehub>=1.0.3" six
uv tool install "kaggle>=2.2.5" --with six --force
mkdir -p -m 700 ~/.kaggle

# 2. Recommended agent skills from skills.sh
npx --yes skills add Kaggle/kaggle-cli@kaggle-cli -g -y     # Official Kaggle CLI 2.2.5 skill
npx --yes skills add shepsci/kaggle-skill@kaggle -g -y       # Unified workflow wrapper (doctor, datasets, notebooks)
```

---

## 3. Architecture: 2-Tier Private Kaggle Datasets + `/tmp/itw_work` Kernel

| Layer | Kaggle Slug (Private) | Typical Size | Contents |
|---|---|---|---|
| **Tier 1 (reusable)** | `<user>/itw-tse-assets` | ~180–250 MB | Smart `setlib/*.py` + `world_vista.py` `fantasy_cc0` filter, `assets/forma`, `assets/cc0_jjk`, `assets/avatars_classic`, `assets/avatars`, `assets/generated`, `assets/fonts`, `assets/kenney_holiday`, `assets/models`, `assets/textures`, `blender`, `bounce/` |
| **Tier 2 (per run)** | `<user>/itw-ep<NNN>-bakes` | ~2–5 MB | Latest `bounce/{core,moves,camera,render,tools}` code (overrides Tier 1!), `plan.json`, `story.py`, `timings.json`, target `bake.json` files, `job_spec.json` (`already_cached_frames`) |
| **Kernel** | `<user>/itw-blender-render-ep<NNN>` | ~15 KB | `kaggle_blender_worker.py` + `kernel-metadata.json` (`is_private: true`, `enable_gpu: true`, `enable_internet: true`, `machine_shape: "NvidiaTeslaT4"`) |

Inside the kernel:
- Unpacks assets + bakes and downloads official **Blender `4.0.2`** into **`/tmp/itw_work/`** (keeping `/kaggle/working/` strictly clean for rendered outputs!).
- Auto-discovers `libEGL_nvidia.so.0` and writes `/usr/share/glvnd/egl_vendor.d/10_nvidia.json` if needed, then logs `nvidia-smi` + `gpu.platform` vendor/renderer.
- Sorts segments longest-first by `bake.json` byte size and runs `4` concurrent Blender workers pinned round-robin across both T4 GPUs (`CUDA_VISIBLE_DEVICES = slot % n_gpus`, `GPU_HQ=1`, `CINEMA_HQ=1`, `PAINTED=1`, `--dof 0`).
- Skips frames already rendered locally (`already_cached_frames`), retries failed segments up to 3×, and checkpoints gracefully at `--max-hours 11.2` before Kaggle's 12 h limit.
- Outputs chunked tarballs `frames_batch_000.tar` (`<= 150 MB` each), `all_scenes_proof.jpg`, `luma_report.json` (flags `< 40.0` mean luma), `render_summary.json`, and `render.log` inside `/kaggle/working/`.

---

## 4. Complete Turnkey Workflow (`kaggle_gpu_render.py`)

```bash
export ITW_STUDIO="${ITW_STUDIO:-$HOME/itw-studio}"
KR="$ITW_STUDIO/townvid/shared/kaggle_gpu_render.py"

# 1. Verify credentials & check weekly GPU quota (~30h/week)
python3 "$KR" --check-auth

# 2. Local dry-run (zero API calls): stages datasets + kernel in /tmp/itw_kaggle_ep028/
python3 "$KR" --ep 028 --segs 0,1 --smoke --dry-run

# 3. Live GPU T4 x2 smoke test (1 mid-frame per selected segment + proof grid + luma report)
python3 "$KR" --ep 028 --segs 0,14,24 --smoke

# 4. Full episode render on T4 x2 (4 workers, auto-pulls frames & joins raw.mp4)
python3 "$KR" --ep 028 --workers 4 --res 1280x720 --samples 4 --dof 0 --join

# 5. Targeted Pass-2 re-render for any dark segments (<40.0 luma) after updating looks
python3 "$KR" --ep 028 --segs 29,38,39,41,44 --update-assets

# 6. Non-blocking lifecycle commands (if launched with --no-wait)
python3 "$KR" --ep 028 --status
python3 "$KR" --ep 028 --logs
python3 "$KR" --ep 028 --pull --join
```

---

## 5. Kaggle-Specific Pitfalls & Built-In Guards

| Pitfall | Symptom | Fix Built into `kaggle_gpu_render.py` |
|---|---|---|
| `/kaggle/working/` 20 GB cap | Downloading Blender + unpacked assets fills output quota | Stages Blender + assets in `/tmp/itw_work/`; only tar batches & JSON/JPG reports go into `/kaggle/working/` |
| Output file pagination limit | `kaggle kernels output` struggles with 10,000+ loose PNGs | Packs rendered PNGs into `<= 150 MB` `frames_batch_NNN.tar` archives and safely unpacks locally |
| Kernel `title` ≠ `slug` | Pushing fails or creates wrong kernel URL | Forces `title` to match `_slugify(kernel_slug)` in `kernel-metadata.json` |
| Dataset still processing | Kernel push fails with "dataset not found" immediately after create/version | Polls `kaggle datasets status <user>/<slug>` until `ready` before pushing kernel |
| 12 h hard session timeout | Kernel dies without committing output files | `--max-hours 11.2` stops starting new segments early so completed batches commit cleanly |
| Missing NVIDIA EGL ICD | Black frames or software fallback in headless EEVEE | Auto-discovers `libEGL_nvidia.so.0`, writes `10_nvidia.json`, runs `ldconfig`, logs `gpu.platform` probe |
| `kaggle==2.2.5` missing `six` | `ModuleNotFoundError: No module named 'six'` on import | `setup_studio.sh --with-kaggle` explicitly installs `six` alongside `kaggle>=2.2.5` & `kagglehub>=1.0.3` |
| JSON pasted into `KAGGLE_API_TOKEN` | `kaggle 2.2.5` rejects non-`KGAT_` string | `_prepare_kaggle_auth()` converts JSON or `username:key` to `~/.kaggle/kaggle.json` (`0600`) and pops `KAGGLE_API_TOKEN` |
| Transient `403`/`404` after `datasets create` | Eventual consistency makes `getdatasetstatus` briefly return `403` | `_wait_dataset_ready()` retries transient `403/404` up to 12× (`6 s` apart) |
| Kaggle auto-unpacks `.tar.gz` datasets | `/kaggle/input/<slug>/` holds extracted dirs instead of `.tar.gz` | Worker supports both raw `.tar.gz` archives and auto-unpacked dirs via `overlay_tree()` |
| `kaggle kernels push` exits `0` on error | Prints `Kernel push error: ...` (e.g. concurrent batch cap `1`) with `rc=0` | Orchestrator scans stdout/stderr for `Kernel push error:` and raises cleanly |

---

→ Next: see [`14_render_pipeline_gpu.md`](./14_render_pipeline_gpu.md) for local GPU, Colab T4, and RunPod comparison, or [`15_master_qc_delivery.md`](./15_master_qc_delivery.md) to grade, transition, master (`-14.0 LUFS`), and run the 12-gate `polish_and_audit.py` suite.
