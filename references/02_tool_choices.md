# 02 — Tool Choices: Local/Free vs Paid (pick per row)

The pipeline is **file-contract based**: each stage reads and writes plain files (`script.txt`, per-line WAVs,
`timings.json`, `plan.json`, `bake.json`, PNG frames, `sfx.json`, `final.mp4`). Any tool that honours the contract
can replace the default. This page lists, for each job, what Ep26 used, the free/local options, the paid options,
and exactly what each must output.

> Legend: ✅ = what the Ep26 v5 benchmark used. 💻 = runs locally/free. 💳 = paid / metered.

---

## 1. The agent / writer (LLM)

| Option | Type | Notes |
|---|---|---|
| ✅ Any strong coding agent (Gemini, Claude, GPT class) | 💳 or included in a plan | Needs shell + file tools. Writes the script, `build_epNNN.py`, runs every gate. |
| Local LLM (Qwen2.5-Coder 32B, Llama 3.x 70B, DeepSeek-Coder) via Ollama / LM Studio | 💻 | Fine for drafting the 64-beat script; weaker at the 2,000-line beat file. Pair with a human reviewer. |

Contract: produce `studio/townvid/episodes/NNN/script.md` (numbered beats with `[set]`) and `build_epNNN.py`.

---

## 2. Narration voice (TTS) — the biggest quality lever

| Option | Type | Quality for "In this world" narration | How it plugs in |
|---|---|---|---|
| ✅ **Chatterbox 500M** (Resemble AI, MIT) | 💻 GPU (Colab T4 OK, ~4 GB VRAM) | Very natural, emotional, zero-shot cloning from a 5–15 s reference; `exaggeration` + `cfg_weight` per act | `studio/townvid/shared/colab_viral_voice.py` (+ `colab_alive_voice.py` helpers) |
| Kokoro-82M (Apache-2.0) | 💻 CPU OK | Clean, fast, less emotional; good fallback | `studio/townvid/shared/kokoro_voice.py` |
| Edge-TTS neural voices (`en-US-AndrewMultilingualNeural`, `…AvaMultilingual`, `…Christopher`, `…Guy`, `…Eric`, `…Jenny`) | 💻 free, needs internet | Good clarity; used as the **reference prompts** that Chatterbox clones | `studio/townvid/shared/kr_human_voice.py`; `edge-tts` pip package |
| F5-TTS / XTTS-v2 / StyleTTS2 | 💻 GPU | Comparable cloning quality; check each model's license (XTTS = CPML, non-commercial) | Write per-line WAVs, then reuse the alignment step |
| Piper (`en_US-joe-medium`, CC0 voices) | 💻 CPU | Robotic; only for drafts | — |
| ElevenLabs | 💳 | Excellent; header is `xi-api-key: $ELEVENLABS_API_KEY`; long-form gets expensive and hits quotas (why Ep26 switched to Chatterbox) | Generate per line → same alignment |
| Azure Neural / Google Cloud TTS / OpenAI TTS | 💳 | Solid, predictable; less "viral" character | Same |

**Voice contract (any engine):**
1. One WAV per beat span (narrator and quoted dialogue may be separate spans), 24 kHz+ mono.
2. A word-level `timings.json` in the clip folder whose word list equals `script.txt` **exactly** (same tokens,
   same order). The engine's `plan_story.load()` maps `"wN"` anchors to these timings.
3. "Huss!" tokens are **never** synthesized — they are replaced by the licensed huss WAV bursts.
4. Verify every take with ASR (faster-whisper); retry with a new seed below similarity 0.90 (0.96 for System lines).

Style target ("viral In this world narrator"): deep, slightly fast first-person male voice, short dramatic pauses
before reveals, pitch+tempo lift of 1.04–1.12× (classic sped-up AI narrator feel, moderate for long form).

---

## 3. ASR / word timing

| Option | Type | Notes |
|---|---|---|
| ✅ faster-whisper (`small`/`medium`, CUDA) | 💻 | Used to verify each take. **Pass numpy arrays**, not file paths, to avoid the PyAV metadata error. |
| ✅ pocketsphinx forced aligner | 💻 CPU | Produces exact per-word times for the known script text. |
| WhisperX | 💻 GPU | Alternative aligner with word timestamps. |
| Deepgram / AssemblyAI | 💳 | Word timestamps via API. |

---

## 4. 3D engine & renderer

| Option | Type | Notes |
|---|---|---|
| ✅ **Blender 4.0.2** (headless, EEVEE) via `bounce/render/blender_render.py` | 💻 | Same version locally and on the GPU box — version drift changes shading. `--samples 4 --dof 1 --res 1280x720`, upscaled at master. |
| Blender Cycles | 💻 GPU | Prettier, 5–20× slower. Only for thumbnails/hero stills. |
| Forma / sculta (GPL-3.0) | 💻 | Used once to model the 14 KR weapons/System-window props as GLB (`build_forma_kr_novel.py`). Optional — you can model props in Blender and export GLB with the same names. |

---

## 5. GPU for rendering (and TTS)

| Option | Type | Throughput (Ep26, 11,214 frames, 1280x720, samples 4) | Notes |
|---|---|---|---|
| ✅ **Google Colab T4** (session name `blender`, kept warm) | 💻 free tier / 💳 Pro | ~3 parallel Blender workers; full episode in a few hours | Driven by `studio/tools/colab_blender.py` + `studio/colab/*` (needs a Colab CLI/session bridge; see `14_render_pipeline_gpu.md`). Never stop the session mid-job. |
| Local NVIDIA GPU (≥ 8 GB) | 💻 | Usually faster than T4 | Run the same daemon logic locally: `blender -b --python bounce/render/blender_render.py -- bake.json outdir --res 1280x720 --samples 4 --dof 1` per segment. |
| Kaggle T4 ×2 | 💻 free (weekly quota) | Similar to Colab | Same daemon script, adjust `/content` paths. |
| RunPod / Vast.ai / Lambda (RTX 4090 / A5000) | 💳 ~\$0.3–0.8/h | 2–4× T4 | Pattern in `studio/townvid/tools/runpod_render.py` (create pod → install Blender 4.0.2 → render → pull → always terminate; needs `RUNPOD_API_KEY`). It was written for the older 9:16 pipeline — adapt it to upload `bake.json` tarballs like the Colab flow. |
| CPU only (`cpu_render.py`) | 💻 | 10–30× slower | Use for smoke strips and single-segment fixes. |

---

## 6. Music

| Option | Type | Notes |
|---|---|---|
| ✅ **CC0 OpenGameArt** catalogue in `music_lib.py` (`~/music_cc0/…`) | 💻 free | 9 phrase-anchored phases per episode; every page's license field must read CC0. |
| Pixabay Music | 💻 free (Pixabay license) | Check per-track terms; keep the download page URL in credits. |
| Incompetech (Kevin MacLeod, CC BY 4.0) | 💻 free w/ credit | Must credit exactly as the site specifies. |
| Epidemic Sound / Artlist / Musicbed | 💳 subscription | Safest for monetized channels; keep license IDs. |

Never use commercial songs, anime OSTs or TikTok trending audio.

---

## 7. Sound effects

| Option | Type | Notes |
|---|---|---|
| ✅ Procedural library `build_kr_sfx.py` (whooshes, braaam, risers, heartbeat, System open/error, weather beds) | 💻 original | No license risk. |
| ✅ **"Huss Huss Huss" – Free Sounds Library, CC BY 4.0** (https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/) | 💻 free w/ credit | Cut into 3 bursts by `studio/colab/huss_cut.py`. The creator-owned TikTok original is **not** used. |
| ✅ OpenGameArt CC0 RPG / sword / magic packs, Kenney audio (CC0) | 💻 | Foley for hits, clashes, footsteps. |
| Freesound.org (filter CC0 / CC BY) | 💻 | Credit CC BY authors. |
| Epidemic / Soundly / Boom Library | 💳 | Licensed packs. |

---

## 8. Visual guideline images (pre-production boards)

| Option | Type | Notes |
|---|---|---|
| ✅ Gemini image generation | 💳/included | Used for movement, fight-facing, cinematography and VFX guideline boards (see `assets/guidelines/`). They are **references for staging**, never composited into the video. |
| Stable Diffusion XL / Flux (ComfyUI) | 💻 GPU | Same purpose. |
| Midjourney | 💳 | Same purpose. |

---

## 9. Post, mastering, delivery

| Job | Default | Alternatives |
|---|---|---|
| Grade | `bounce/tools/grade.py` "vivid" (float 0..1 RGB in/out) | DaVinci Resolve LUT pass |
| Transitions | `studio/townvid/shared/transitions.py` (OpenCV, frame-count preserving) | Resolve / Premiere (must preserve frame count) |
| Mix & master | `master.py` (ffmpeg loudnorm to -14 LUFS, true peak ≤ -1 dBFS) | iZotope Ozone, Audition |
| Subtitles / HUD | `master.py` ASS overlays (gold/green/red keyword colours) | CapCut / Resolve for manual caption styling |
| Delivery | Google Drive via `gdrive` CLI (`upload_folder_episode.py`) | rclone to any cloud, YouTube upload API |

---

## 10. Recommended bundles

| Budget | Bundle |
|---|---|
| **\$0** | Local LLM or free agent tier · Chatterbox on Colab free T4 · faster-whisper · Blender 4.0.2 on Colab · CC0 music/SFX · Drive |
| **Low** (~\$10–20/mo) | Colab Pro (faster, longer T4/L4 sessions) · everything else free |
| **Pro** | Paid agent · ElevenLabs (narrator) + Chatterbox (crowd/dialogue) · RunPod 4090 · Epidemic Sound · manual Resolve pass on the master |
