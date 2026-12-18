# 12 — Natural Viral Narration, Zero-Shot Cloning & ASR Verification

The narrator voice carries the entire episode. Because word timestamps drive every beat duration, camera cut, impact VFX, and subtitle chunk, **voice synthesis MUST lock before final baking and GPU rendering**.

---

## 1. Default Production Pipeline (`colab_viral_voice.py`)

What Ep26 v5 used (achieving **mean ASR similarity `0.972`** across `1,356` words, `467.26 s` total):

```bash
cd "$ITW_STUDIO"
.venv/bin/python townvid/shared/colab_viral_voice.py --ep 026 --session blender
```

### How It Produces Authentic "In This World" Narration
1. **Multi-Character Reference Prompts (via Edge-TTS)**:
   - Synthesizes clean reference prompts (`CAV.REF_PROMPT_TEXT`) for each voice identity using `edge-tts`:
     - `narrator` & `hero`: `en-US-AndrewMultilingualNeural` (`-6Hz`, `+4%` — first-person narrator and protagonist share the same identity)
     - `heroine`: `en-US-AvaMultilingualNeural`
     - `rival`: `en-US-EricNeural`
     - `mentor`: `en-US-GuyNeural`
     - `villain`: `en-US-ChristopherNeural`
     - `system`: `en-US-JennyNeural`
2. **Chatterbox 500M (MIT) Zero-Shot Cloning on GPU**:
   - Clones each voice with per-act emotional prosody (`ACT_STYLE`: `exaggeration=0.45..0.70`, `cfg_weight=0.38..0.48`) and dialogue intensities (`DIALOGUE_STYLE`).
   - Splits long sentences cleanly (`split_sentences(..., max_words=26)`) and never sends `1–3` word crumbs alone (which cause neural TTS hallucinations).
3. **`_decap(tok)` ALL-CAPS Fix**:
   - Neural tokenizers spell out or garble ALL-CAPS words like `"ACHIEVED!"` → `"A-C-H-..."`.
   - `clean_say()` applies `_decap()` per token to title-case `>= 3`-letter all-caps words while keeping rank labels (`SSS-Rank`, `S-Rank`) intact and turning `[SYSTEM]` → `"System alert!"`.
4. **Closed-Loop `faster-whisper` ASR Verification**:
   - Every generated span is immediately transcribed by `WhisperModel("small.en")` on the same GPU.
   - **Critical Fix**: Audio is resampled to 16 kHz **in-memory `float32` numpy array** (`asr.transcribe(a16, ...)`), never passed as a file path, avoiding `PyAV` header crashes.
   - Retries with new random seeds (up to **4–6 tries**; **`min_sim = 0.90`** normally, **`0.96`** for `[SYSTEM]` lines) + speaking-rate sanity check (`8.5 <= cps <= 21.0` chars/s). Keeps the highest-scoring take.
5. **Viral Resample Lift & Pause Tidying**:
   - Applies classic sped-up viral narrator pitch+tempo lift (`1.12×` narrator/hero, `1.10×` rival, `1.06×` heroine, `1.05×` system, `1.04×` mentor, and `0.97×` for deep heavy villain weight).
6. **Splicing Licensed `"Huss!"` SFX & Forced Word Alignment**:
   - Never synthesizes `"Huss!"` via TTS — splices `huss_cc_0..2.wav` bursts at `HUSS_STEP = 0.23 s`.
   - Runs the local `pocketsphinx` forced aligner (`vo_prep`) to produce `timings.json` whose word sequence equals `script.txt` token-for-token.

> **Colab Dependency Trap**: If `chatterbox` fails on Colab with `RuntimeError: operator torchvision::nms does not exist`, run `pip uninstall -y torchvision` in the Colab runtime before launching `colab_viral_voice.py`. Also keep `librosa` / `VoiceEncoder` inputs cast to `float32` (already handled in `REMOTE_WORKER`).

---

## 2. Swapping Voice Engines (Local Free vs Paid)

Because downstream stages only read `clips/<CLIP>/audio/vo.wav` and `clips/<CLIP>/timings.json`, you can plug in any engine:

| Engine | Cost | Command / Notes | Trade-Off vs Default |
|---|---|---|---|
| ✅ **Chatterbox 500M + `faster-whisper` (Colab/Local GPU)** | Free (needs ~4 GB VRAM) | `colab_viral_voice.py --ep NNN --session blender` | Best human emotion, zero quota cost, ASR verified |
| **Kokoro-82M** (Apache-2.0) | Free (CPU OK) | `.venv/bin/python townvid/shared/kokoro_voice.py <clip_dir> --voice am_puck --speed 1.20 --pitch 1.03` → then `vo_prep` aligner | Very fast on CPU; single voice identity and slightly flatter dramatic emotion |
| **Edge-TTS Direct** (`kr_human_voice.py`) | Free (needs internet) | Generates spans via Microsoft Edge Neural voices directly, then lifts/aligns | No GPU needed, less raw grit/breath than Chatterbox |
| **ElevenLabs / OpenAI / Azure** | Paid API | Generate per-span WAVs using `$ELEVENLABS_API_KEY` (`xi-api-key` header) → resample/trim → run `vo_prep` alignment | High polish; **watch quota/cost** — 1,350-word scripts with multi-seed retries can burn paid tier credits rapidly |

**Hard Voice Contract**: After any voice tool finishes, verify that `[w.strip() for w in timings["words"]]` matches `script.txt.split()` length and tokens before running `build_epNNN.py`.
