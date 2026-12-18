# 02. Tool Choices — Free Local vs Paid Cloud Stack

> **Philosophy:** **The pipeline contract is files, not vendors.** Every stage reads and writes plain open formats (`script.txt`, `vo.wav`, `timings.json`, `plan.json`, `segs_cpu/*.json`, `PNG` frames, `qc_report.json`). You can run Episode 26's full stack for **`$0` out-of-pocket** or swap single stages to paid cloud APIs without rewriting choreography.
> **Canonical Sources:** [`SKILL.md`](../SKILL.md), [`README.md`](../README.md), [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md).

---

## 1. Stage-by-Stage Backend Comparison Matrices

### 1.1 Story Writer & Director LLM (Stage 1 & 3)

| Backend | Cost | Context / Capability | When to Choose |
|---|---|---|---|
| **Frontier Coding Agent** *(Claude, Gemini, GPT/Codex)* | API / Subscription | Reads 2,400-line `build_epXX.py` + runs `audit_ep26.py` & `shotcheck_all.py` directly | Full automated 64-beat staging, combat fixes & multi-step orchestration |
| **Local Open LLM** *(Qwen2.5-Coder-32B, Llama-3.3)* | **`$0`** (Local GPU) | Strong script drafting & JSON beat formatting via Ollama / vLLM | Drafting beat prose (`script.md`) & initial dialogue structure offline |

---

### 1.2 Narration Voice Synthesis (Stage 2)

| Backend | License & Cost | Hardware Req | Quality & Style Fit | Pipeline Module / Switch |
|---|---|---|---|---|
| **ChatterboxTTS 500M + Edge-Neural Prompts** *(Ep26 Benchmark)* | **MIT (`$0`)** | Colab Free T4 (`16 GB` VRAM) or Local `8+ GB` GPU | Zero-shot multi-role cloning (`AndrewMultilingual` `-6Hz` hero/narrator, per-act `exaggeration`, `1.04–1.12×` viral pitch/tempo lift); **ASR mean `0.972`** | [`colab_viral_voice.py`](../studio/townvid/shared/colab_viral_voice.py) (`--ep NNN --session blender`) |
| **Kokoro-82M (`bm_lewis` / `kokoro-onnx`)** | **Apache 2.0 (`$0`)** | Any laptop CPU (`~20 s/ep`) or GPU (`~3 s`) | Snappy crisp British `"In this world..."` cadence out-of-the-box with zero GPU needed | [`kokoro_voice.py`](../studio/townvid/shared/kokoro_voice.py) |
| **Edge-TTS (`edge-tts`) / Piper / F5-TTS / XTTS-v2** | MIT / Free Tier (`$0`) | CPU (`edge-tts` / `Piper`) or GPU (`F5-TTS` / `XTTS`) | `edge-tts` gives fast zero-VRAM neural takes; `F5-TTS` clones custom creator voices offline | Drop-in WAV exporter feeding `timings.json` |
| **ElevenLabs API** (`$ELEVENLABS_API_KEY`) | Paid (`~$0.30–$1.20 / ep`) | Any CPU + Network | Broadcast anime-trailer dramatic gravitas & emotional nuance | Adapter outputting per-line WAVs + Whisper alignment |
| **OpenAI TTS (`gpt-4o-mini-tts`) / Azure Neural** | Paid (`~$0.09 / ep`) | Any CPU + Network | Steerable intonation prompts (`"fast intense anime recap"`) + clean crisp consonants | Adapter outputting per-line WAVs + Whisper alignment |

> **Contract Law:** Whichever TTS you pick MUST still run through **Whisper + PocketSphinx alignment** to emit a `timings.json` matching `script.txt` **word-for-word**. Never estimate timings by word count after editing VO!

---

### 1.3 ASR Verification & Word-Level Alignment

| Backend | License & Cost | Speed (`467 s` ep) | Unique Role |
|---|---|---|---|
| **faster-whisper + pocketsphinx** *(Ep26 Default)* | **MIT / BSD (`$0`)** | `~25 s` on T4 / CPU align `~8 s` | `faster-whisper` runs in-memory on GPU inside retry loop (`<= 4` seeds until similarity `>= 0.90`); `pocketsphinx` aligns exact word boundaries cleanly |
| **WhisperX** | **BSD-4-Clause (`$0`)** | `~35 s` | Phoneme forced-alignment via wav2vec2 if troubleshooting non-English loanwords |
| **Deepgram / AssemblyAI** | Paid API (`~$0.03 / ep`) | `< 10 s` | Fast hosted fallback when no local Torch/CTranslate2 wheel exists |

---

### 1.4 3D GPU Rendering (Stage 6 — `8,364–11,214` Frames @ `1280×720` EEVEE)

`setup_studio.sh` pins **Blender `4.0.2`** (`BLENDER_EEVEE`, `taa_render_samples=4`, `--dof 0/1`) because its persistent scene cache (`use_persistent_data=True`) renders high-bloom anime EEVEE plates in fraction of Cycles' frame cost:

| GPU Backend | Cost | Wall Time (`64` segs @ `1280×720`) | Strengths & Constraints | Exact Orchestration Path |
|---|---|---|---|---|
| **Google Colab Free T4** *(Ep26 Default)* | **`$0`** | `~25–38 min` (`3` workers) | Persistent warm `"blender"` session; pull `<= 35 MB` tarballs safely via `loops.sh` (`setsid nohup`) | [`colab_setup_start.py`](../studio/colab/colab_setup_start.py) + [`ep26_v5_daemon.py`](../studio/colab/ep26_v5_daemon.py) + [`loops.sh`](../studio/colab/loops.sh) |
| **Colab Pro (L4 / A100)** | `$9.99/mo` (`~$0.20–$0.50/ep`) | `~7–14 min` | Larger VRAM & higher idle timeouts; supports `--samples 8–16` cleanly | Same `colab_blender.py` bridge |
| **Kaggle T4 ×2** | **`$0`** | `~20–30 min` | Weekly free `30 h` T4 quota fallback if Colab quota hits cooldown | Manual notebook running `blender_render.py` |
| **RunPod Community (`RTX 4090`)** | `~$0.15–$0.40 / ep` | `~5–9 min` | Automatic SSH deployment + **`--max-usd` spend killswitch** + `finally:` pod termination | [`runpod_render.py`](../studio/townvid/tools/runpod_render.py) (`--gpu "NVIDIA GeForce RTX 4090" --max-usd 2.5`) |
| **Local NVIDIA RTX 3060 / 4070+** | **`$0`** (power) | `~10–24 min` | Zero upload overhead, instant iterative look-dev (`colab_pass2` unnecessary locally) | [`cpu_render.py`](../studio/townvid/shared/cpu_render.py) (`GPU_HQ=1`) |
| **Local CPU Only** | **`$0`** | `~10 s/frame` (`smoke`), `6–14 h` full | **Use ONLY for `--smoke 0,9,23,38,47,56` strips & `1`-frame look-dev checks** | `cpu_render.py --smoke ...` |

---

### 1.5 Music, SFX, 3D Prop Kits & Visual Guidelines

| Stage Asset | Free / Procedural Default (`$0`) | Paid / Studio Upgrades |
|---|---|---|
| **9-Phase Action Score** | **OpenGameArt CC0** (`50+` verified tracks in [`music_lib.py`](../studio/townvid/shared/music_lib.py)), Pixabay Music, Incompetech (CC BY) | Epidemic Sound, Artlist, custom orchestral composer |
| **Viral `"Huss!"` Hook SFX** | **Free Sounds Library** (CC BY 4.0) sliced via [`huss_cut.py`](../studio/colab/huss_cut.py) **OR** Klatt DSP [`build_kr_sfx.py`](../studio/townvid/shared/build_kr_sfx.py) (zero-attribution MIT) | Custom hired martial-arts voice actor studio stem |
| **Sword, UI & Weather SFX** | [`build_kr_sfx.py`](../studio/townvid/shared/build_kr_sfx.py) (`17+` `48 kHz` WAVs) + **Kenney** (CC0) + **BigSoundBank** (Royalty-Free) | Boom Library, Soundly Pro |
| **3D Weapon & Prop Meshes** | Native Blender `build_forma_kr_novel.py` + **KayKit / Kenney `fantasy_cc0`** packs + optional **Forma/`sculta`** (GPL-3.0 external tool) | Sketchfab Pro / custom Blender `.glb` commissions |
| **Guideline Reference Boards** | Gemini Image Gen / local Flux / SDXL sheets (`assets/guidelines/*.jpg`) | Midjourney / studio concept artist sheets |
| **Post, Captions & Delivery** | OpenCV (`transitions.py`), NumPy (`grade.py`), FFmpeg (`master.py` `-14 LUFS`), `gdrive` CLI (`upload_folder_episode.py`) | DaVinci Resolve Studio / Adobe Premiere / S3 / YouTube API |

---

## 2. Three Turnkey Budget Profiles

### Profile 1 — Strict `$0` Zero-Budget Cloud Stack *(Reproduces Ep26 v5)*
- **Voice:** Colab T4 running **Chatterbox 500M** (`colab_viral_voice.py`) + **faster-whisper** + **pocketsphinx** (`$0`) — or local CPU **Kokoro-82M** (`kokoro_voice.py`, `$0`).
- **3D & Props:** `build_kr_avatars.py` + `build_expressive_faces.py` + `build_forma_kr_novel.py` + Kenney/KayKit CC0 + `blender_vfx.py` (`$0`).
- **Audio:** OpenGameArt CC0 `9` phases (`music_lib.py`) + `build_kr_sfx.py` + Free Sounds Library CC BY 4.0 `huss_cut.py` (`$0`).
- **Render:** Free Google Colab warm `"blender"` T4 (`~30 min`, `$0`).
- **Cost:** **`$0.00 / episode`**.

### Profile 2 — `$0.25–$0.90/ep` Express Cloud Stack *(No Colab Timeouts)*
- **Voice:** ElevenLabs (`$ELEVENLABS_API_KEY`) or Chatterbox 500M (`$0`) -> forced `timings.json` check.
- **Render:** `runpod_render.py --gpu "NVIDIA GeForce RTX 4090" --max-usd 1.5` (`~7 min`, zero session disconnects).
- **Post & Delivery:** Automated `master.py` -> `upload_folder_episode.py`.

### Profile 3 — Local Workstation GPU Stack *(Zero Cloud Upload)*
- Requires Ubuntu + NVIDIA RTX 3070/4080 (`>= 8 GB` VRAM) + Blender `4.0.2`.
- Eliminates all tar bundling, Colab OAuth maintenance, and `loops.sh` transfers (`< 15 min` total end-to-end).

---

## 3. Swapping Backends Cleanly Without Touching Choreography

To test a new voice model (e.g., swapping **Kokoro-82M** for **ElevenLabs** on final cut):
1. Generate per-line WAVs (`line_00..63.wav`), keep exact word tokens matching `script.txt`.
2. Stitch normalized audio (`48 kHz`) and write `timings.json` via `faster-whisper` + `pocketsphinx`.
3. Re-run `build_epNNN.py` -> `prebake.py` -> render. Every sword clash, camera `zoom_inout`, slow-mo apex, and 4-viseme mouth open automatically re-anchors to the new speech timestamps with zero hand edits to `build_epNNN.py`!

---

## 4. Exact CLI Flags & Invocation Recipes per Backend

### 4.1 Local CPU Neural Voice (`kokoro_voice.py` — Zero GPU)

[`kokoro_voice.py`](../studio/townvid/shared/kokoro_voice.py) reads `$HOME/.cache/kokoro/kokoro-v1.0.onnx` + `voices-v1.0.bin`, synthesizes sentence-by-sentence (`24000 Hz` raw), applies an energetic `FFmpeg` tonal/dynamics chain, and outputs mono `44100 Hz` `audio/vo_raw.wav`:

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/kokoro_voice.py" \
  "$ITW_STUDIO/town-story-engine/bounce/clips/ep027" \
  --voice am_puck \
  --speed 1.20 \
  --sad "24-31" \
  --sad-speed 1.02 \
  --pitch 1.03 \
  --gap 0.06
```

- **Mood & Punctuation Scaling:** Sentences inside `--sad` use `--sad-speed` (`1.02`) and wider `0.22 s` pauses (`--gap` `0.06 s` elsewhere); lines ending in `"!"` automatically get `+0.04` speed; loop endings (`:`) convert cleanly to commas so prosody stays lifted into Beat 0.
- **Exact FFmpeg Filtering Applied Automatically:**
  ```text
  asetrate=24720,aresample=24000,atempo=0.97087,
  highpass=f=85,equalizer=f=250:t=q:w=1.0:g=-2,
  equalizer=f=3200:t=q:w=1.2:g=3.5,equalizer=f=9000:t=q:w=1.0:g=2,
  acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,alimiter=limit=0.95
  ```

### 4.2 Cloud GPU Render via Google Colab (`colab_blender.py` — `$0`)

[`colab_blender.py`](../studio/tools/colab_blender.py) exposes four subcommands, reuses a persistent warm session (`--session blender` or auto-detected `colab_w1`), and packs finished segments into `<= 45 MB` gzip-1 tar chunks downloaded across 2 parallel workers:

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/tools/colab_blender.py" render-townvid \
  --session blender \
  --keep-alive \
  --eps 026 \
  --workers 3 \
  --res auto \
  --samples 6 \
  --seg-range 0-15,58-63 \
  --require-gpu \
  --download
```

| Subcommand / Flag | Default | Exact Behavior (`colab_blender.py`) |
|---|---|---|
| `render-blend <file.blend>` | `--engine CYCLES`, `--samples 64`, `--frame 1` | Single `.blend` test frame via `--out` |
| `render-script <script.py>` | `--engine ""`, `--samples 0` | Arbitrary Blender Python verification render |
| `render-townvid --eps ...` | `--workers 3`, `--res auto`, `--samples 6` | `--res auto` selects `1280x720` (`16:9`) or `720x1280` (`9:16`) |
| `--seg-range A-B,C-D` | `""` (all segments) | Restricts Colab GPU execution to targeted beats |
| `--force` | `False` | Ignores existing remote segment PNGs and re-renders |
| `--require-gpu` | `False` | Aborts cleanly instead of falling back to slow Colab CPU if GPU quota is cooling down |
| `--keep-alive` / `--stop` | `--keep-alive` (`True`) | Keeps `/content/tse` & `/tmp/tse_assets.tar` warm across passes |

### 4.3 On-Demand Dedicated Cloud GPU (`runpod_render.py` — Paid)

When Colab T4 quotas enter cooldown or `> 16`-sample renders are desired, [`runpod_render.py`](../studio/townvid/tools/runpod_render.py) provisions an RTX 4090 pod over `runpodctl` + `SSH`, enforces hard spend & minute caps, and tears down the pod inside its `finally:` block:

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/tools/runpod_render.py" \
  026 \
  --gpu "NVIDIA GeForce RTX 4090" \
  --cloud SECURE,COMMUNITY \
  --max-usd 2.5 \
  --max-minutes 100 \
  --provision-minutes 30
```

- **Automated Safety Mechanisms:**
  - Enforces `--max-usd` (default `$2.50`) and `--max-minutes` (`100`) wall-clock termination so an unattended crash never bills overnight.
  - Polls SSH port `22` up to `54` attempts (`~9 min`); if a bad host never exposes SSH, immediately destroys the pod before idle billing accumulates.
  - Verifies `shot_plan.json["render_profile"]["name"] == "gpu_hd"` before bundling (`exit 2` otherwise).

### 4.4 Drop-In Commercial TTS Adapter Contract (ElevenLabs / OpenAI TTS)

Any paid TTS script plugs cleanly ahead of Stage 2 alignment by implementing a 3-step file contract:

```python
# Conceptual drop-in adapter contract for commercial TTS providers:
# 1. Read script lines from clip_dir / "script.txt" (zero word edits allowed)
# 2. Write per-line speech or stitched 48 kHz mono PCM to clip_dir / "audio" / "vo.wav"
# 3. Execute whisper + pocketsphinx forced alignment to emit clip_dir / "timings.json"
#    schema: {"duration": float, "words": [{"word": str, "start": float, "end": float}, ...]}
```

Once `audio/vo.wav` and `timings.json` verify cleanly against `script.txt` (`similarity >= 0.90`), zero changes are needed in `build_epNNN.py`, `planlib.py`, `lip_sync.py`, or `audit_ep26.py`.

---

## 5. Fast Decision & Troubleshooting Guide

| Symptom | Root Cause | Exact Fix |
|---|---|---|
| `Colab T4 GPU allocation failed (--require-gpu set)` | Free T4 quota on cooldown | Drop `--require-gpu` for temporary check, wait cooldown, or switch to `runpod_render.py` |
| `OAuth authentication failed` (`COLAB_OAUTH_CODE_V6`) | Stale PKCE auth code or revoked token | Re-mint PKCE auth code for VM verifier (`~/.config/colab-cli/pkce_verifier.txt`) and update `COLAB_OAUTH_CODE_V6` |
| Kokoro sounds flat or clipped | Missing `highpass=f=85` / limiter | Run via `kokoro_voice.py` (never raw `k.create` output without FFmpeg normalizing chain) |
| Paid TTS causes `missing_phrases` in `audit_ep26.py` | Provider normalized `"1,000,000th"` differently than Whisper | Keep `timings.json` tokens mapped to `script.txt` tokens or inspect exact spelling via `audit_ep26.py` |

### 5.1 Alternative Full-Engine Pod Runner (`runpod_engine.py`)

When running end-to-end previews directly via `town-story-engine/make_video.py` instead of `ep_config.py` / `build_epNNN.py`:

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/tools/runpod_engine.py" \
  ep03_pizza --gpu "NVIDIA GeForce RTX 4090" --cloud SECURE --max-usd 2.0 --max-minutes 130
```

- Automatically bundles `$ITW_STUDIO/town-story-engine` excluding `.git`, `__pycache__`, `segs`, `frames`, `keys.env`, and unrelated clips (`bundle()`).
- Pulls a mid-run preview pack into `<clip>/runpod_preview/`, pauses cleanly for `<clip>/RUNPOD_SIGNAL` (`GO` re-uploads fixed `clip/` scenes, `STOP` tears down the pod safely), and enforces hard cost/minute killswitches.

### 5.2 Optimizing Colab Upload Size (`upload_assets.py`)

Notice how [`upload_assets.py`](../studio/colab/upload_assets.py) keeps `/tmp/tse_assets.tar` compact by scanning every `setlib/*.py` and `world_vista.py` with regex (`re.findall`) so ONLY the `fantasy_cc0/` models, `.bin` buffers, and PNG textures actually referenced by your sets get tarred into `/content/tse` (caching cleanly on `/tmp/tse_assets.tar` unless `--rebuild` is passed).

→ Next: read [`03_story_and_script.md`](./03_story_and_script.md) to write 64-beat single-sentence visible-verb scripts synced to `ep_config.py`.


