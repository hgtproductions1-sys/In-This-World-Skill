# 12. Narration Voice Synthesis, Viral Lift, ASR Loop & Forced Word Alignment

> **Purpose:** Complete vocal pipeline specification covering Episode 26's **Chatterbox 500M GPU voice cloning pipeline** (`colab_viral_voice.py`: **mean ASR `0.972`**), `faster-whisper` retry gating, Edge-neural persona prompts, **`_decap` / `clean_say`** text sanitization, **`1.04–1.12×` viral pitch+tempo lift**, licensed CC BY 4.0 **`"Huss!"` splicing (`0.07 / 0.30 / 0.53 s`)**, **PocketSphinx** word-level alignment (`timings.json`), and local CPU/paid fallbacks (`kokoro_voice.py`, ElevenLabs, OpenAI).
> **Canonical Sources:** [`colab_viral_voice.py`](../studio/townvid/shared/colab_viral_voice.py), [`colab_alive_voice.py`](../studio/townvid/shared/colab_alive_voice.py), [`kokoro_voice.py`](../studio/townvid/shared/kokoro_voice.py), and [`vo_prep.py`](../studio/engine_overlay/town-story-engine/bounce/tools/vo_prep.py).

---

## 1. Ep26 v5 Default Pipeline: Chatterbox 500M GPU (`colab_viral_voice.py`)

Run against your warm Google Colab T4 session named `blender` (`colab_setup_start.py` / `google-colab-cli`):

```bash
# Full generation, Whisper retry verification, viral resample lift, huss splice & PocketSphinx align:
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/colab_viral_voice.py" \
  --ep 026 --session blender

# Re-assemble cached takes cleanly after tweaking gap/huss constants (no GPU re-synthesis!):
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/colab_viral_voice.py" \
  --ep 026 --session blender --assemble
```

### 1.1 Edge-Neural Reference Prompts & First-Person Identity Lock

[`colab_viral_voice.py`](../studio/townvid/shared/colab_viral_voice.py) synthesizes clean neutral reference WAVs via `edge-tts` and feeds them as zero-shot cloning targets into **ChatterboxTTS 500M** (MIT License) on CUDA:
- **Narrator & Hero Share One Identity (`REF_OF_ROLE`):** Because *In This World* stories are told in intense first-person voice, `"narrator"` and `"hero"` clone from the identical deep prompt (`ROLE_EDGE_VOICE["narrator"] = ("en-US-AndrewMultilingualNeural", "-6Hz", "+4%")`).
- **Distinct Cast Prompts:** `heroine` (`AvaMultilingual`), `rival` (`EricNeural`), `mentor` (`GuyNeural`), `villain` (`ChristopherNeural`), `ally`, `mage_ally`, and `system` (`JennyNeural`).

### 1.2 Per-Act Expressiveness & Viral Resample Lift (`ACT_STYLE`, `DIALOGUE_STYLE`, `LIFT`)

| Act / Role Key | `exaggeration` | `cfg_weight` | Inter / Intra Gap (`s`) | Viral `resample_poly` Lift (`pitch + tempo`) |
|---|---:|---:|---|---:|
| `hook` (`0–3`) | `0.62` | `0.42` | `0.10 s / 0.07 s` | `1.12×` (narrator/hero) |
| `world` (`4–16`) | `0.50` | `0.45` | `0.16 s / 0.08 s` | `1.12×` |
| `crisis` (`17–30`) | `0.60` | `0.42` | `0.12 s / 0.07 s` | `1.12×` |
| `low` (`31–37`) | `0.45` | `0.48` | `0.24 s / 0.12 s` | `1.12×` |
| `climax` (`38–56`) | `0.70` | `0.38` | `0.10 s / 0.06 s` | `1.12×` |
| `ending` (`57–63`) | `0.52` | `0.45` | `0.20 s / 0.10 s` | `1.12×` |
| *Dialogue — `rival`* | `0.80` | `0.33` | Quote span | `1.10×` |
| *Dialogue — `heroine`* | `0.70` | `0.38` | Quote span | `1.06×` |
| *Dialogue — `villain`* | `0.55` | `0.50` | Quote span | **`0.97×`** *(lowered slightly for heavy intimidation!)* |
| *Dialogue — `system`* | `0.40` | `0.50` | Quote span | `1.05×` |

Why **resample lift (`1.04–1.12×`)** matters: standard speed-stretched TTS leaves flat formants, whereas `scipy.signal.resample_poly` shifts both tempo AND pitch gently upward, producing the crisp, snappy viral `"In this world..."` narrator pacing across 7+ minutes.

---

## 2. Text Sanitization (`clean_say` & `_decap`) — Preventing Garbled Words

Notice `colab_viral_voice.py` lines 85–100: neural tokenizers spell out or halluncinate uppercase English words (e.g. `"ACHIEVED"` -> `"Akeyved"`). `clean_say()` strips dangerous artifacts *for TTS synthesis only* while preserving exact visual spelling in `script.txt`:

```python
def _decap(tok: str) -> str:
    letters = "".join(c for c in tok if c.isalpha())
    if len(letters) >= 3 and tok.isupper() and set(letters) != {"S"}:  # keeps "SSS" intact!
        return "-".join(part.capitalize() for part in tok.split("-"))
    return tok

def clean_say(s: str) -> str:
    say = s.replace("\u2014", ", ").replace("--", ", ").replace("\u2026", "...")
    say = re.sub(r"\[SYSTEM\]", "System alert!", say, flags=re.IGNORECASE)
    say = say.replace("[", "").replace("]", "")
    say = re.sub(r"\b3D\b", "three-D", say)
    say = " ".join(_decap(t) for t in say.split())
    return re.sub(r"\s+", " ", say).strip()
```

---

## 3. Mandatory GPU `faster-whisper` Retry Loop & `pocketsphinx` Alignment

**Rule #4 & #10 (`SKILL.md`):** Never trust an unverified AI voice generation! `colab_viral_voice.py` automates three rigid gates:
1. **Per-Span Whisper Retry (`<= 4` seeds):** Transcribes every synthesized span on CUDA with `faster-whisper`. Any take below **`0.90` similarity** (`>= 0.96` for `[SYSTEM]` alert lines) or implausible speaking WPM automatically retries with a fresh seed—retaining the highest-scoring take (Ep26 v5 achieved **`0.972` mean similarity across 64 beats**).
2. **Cold-Open `"Huss!"` Substitution (`huss_cc_0..2.wav`):** Replaces `"Huss!"` tokens with sliced **Free Sounds Library CC BY 4.0** martial bursts spaced at **`HUSS_STEP = 0.23 s`**—landing cleanly at **`0.07 s`, `0.30 s`, and `0.53 s`** *before* `"In"` hits at **`0.885 s`**!
3. **Forced Word Alignment (`pocketsphinx`):** Maps exact word start/end pairs `[t0, t1]` into `timings.json`, enforcing exact 1-to-1 length equality (`words == script.txt.split()`).

---

## 4. Free CPU & Paid API Alternatives (`kokoro_voice.py`, ElevenLabs, OpenAI)

### 4.1 Local CPU Free Alternative — Kokoro-82M (`kokoro_voice.py`)

When developing completely offline without a Colab T4 GPU session:
```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/kokoro_voice.py" \
  --ep 026 --voice bm_lewis --speed 1.0
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/town-story-engine/bounce/tools/vo_prep.py" \
  "$ITW_STUDIO/townvid/episodes/026"
```
- Uses **Kokoro-82M** (`Apache 2.0`) speaker **`bm_lewis`** (`~20 s` CPU runtime for a 6–7 min episode).

### 4.2 Paid Studio Upgrade (ElevenLabs / OpenAI TTS)

Generate per-line WAVs cleanly via ElevenLabs (`$ELEVENLABS_API_KEY`) or OpenAI `gpt-4o-mini-tts` (`$OPENAI_API_KEY`), splice `huss_cc_0..2.wav` before `"In"` (`< 1.0 s`), run `vo_prep.py` + `pocketsphinx` to emit `timings.json` matching `script.txt` word-for-word, and proceed straight to Step 5 (`build_epNNN.py`).

---

## 5. Voice QC Gate Checklist Before Proceeding to `build_epNNN.py`

1. Verify `timings.json` `asr_mean >= 0.95` and `len(words) == len(open("script.txt").read().split())`.
2. Verify `duration >= MIN_DURATION` (`330.0 s`; Ep26 = `467.25 s`).
3. Verify cold-open `"In"` timestamp `< 1.0 s` (`0.885 s`) preceded cleanly by `huss_cc_0..2`.
4. Spot-check every phrase inside `ep_config.py` (`GOLD_WORDS`, `HUD_COUNTERS`, `EXTRA_SFX`, `MUSIC`, `QA`, `THUMB`) against `timings.json["words"]` so `find_phrase_time()` finds `100%` of cues cleanly.

---

## 6. Exact Internals of `colab_viral_voice.py`

### 6.1 Colab CUDA Float32 Patches & `faster-whisper` Retry Gate (`Lines 132–227`)

Vanilla Chatterbox on mixed T4 GPU kernels occasionally raises `Double` vs `Float` dtype mismatches inside `librosa.filters.mel`, `VoiceEncoder`, and `S3Tokenizer`. [`colab_viral_voice.py`](../studio/townvid/shared/colab_viral_voice.py) patches them cleanly in memory and scores every take:

```python
# Automatic quality gate inside Colab worker per span:
sim = difflib.SequenceMatcher(None, norm(j["say"]), norm(hyp)).ratio()
cps = len(norm(j["say"]).replace(" ", "")) / dur   # active speech chars/sec
pen = 0.0 if 8.5 <= cps <= 21.0 else 0.25          # rejects rushed/slurred/padded takes!
sc = sim - pen
# Defaults: min_sim = 0.90 (4 tries); [SYSTEM] dialogue enforces min_sim = 0.96 (6 tries)
```

Before sending spans to GPU, `split_sentences(text, max_words=26)` slices long narrator sentences at commas nearest the midpoint and merges any tiny `< 4`-word fragment cleanly so Chatterbox never rushes short clauses.

### 6.2 `resample_poly` Viral Lift, Villain Chest Boost & Broadcast EQ (`Lines 319–480`)

When `--assemble` or full synthesis finishes downloading cached takes from `/content/vv_output.tar.gz`, the local CPU assembler shapes each character voice:

```python
def lift(a: np.ndarray, factor: float) -> np.ndarray:
    if abs(factor - 1.0) < 1e-3:
        return a
    down = int(round(100 * factor))
    return resample_poly(a, 100, down).astype(np.float32)

# Per-role loudness & villain bass weight (lines 418–423):
a = CAV.trim_speech(CAV.load_mono_24k(take_cache / fn), SR)
a = lift(a, LIFT.get(role, 1.10))
a = CAV.rms_match(a, target_rms=0.150 if role != "narrator" else 0.145)
if role == "villain" and len(a) > 32:
    lb = np.convolve(a, np.ones(26, np.float32) / 26.0, mode="same")
    a = np.clip(a + 0.22 * lb, -0.97, 0.97).astype(np.float32)
```

And the stitched `vo_dry.wav` passes through FFmpeg's vocal broadcast chain (`-ar 48000 -ac 1`) into `audio/vo.wav`:
```text
highpass=f=70,
equalizer=f=120:t=q:w=1.0:g=2.0,equalizer=f=320:t=q:w=1.2:g=-2.0,
equalizer=f=3200:t=q:w=1.2:g=2.4,equalizer=f=7000:t=q:w=2.0:g=-1.6,equalizer=f=11000:t=q:w=1.0:g=1.2,
acompressor=threshold=-21dB:ratio=2.6:attack=7:release=110:makeup=2.0,alimiter=limit=0.94
```

### 6.3 Forced Alignment (`N.aligner()`) & Strict Token Equality (`Lines 446–480`)

1. Cold-open `huss_cc_0..2.wav` (`build_huss`) assigns exact sub-second `[t_on, t_off]` timestamps directly without needing ASR.
2. PocketSphinx aligns middle speech tokens against `st["mid"]`, filling any unaligned spans smoothly (`N.fill`) and clamping monotonic progression (`times[i][0] >= times[i-1][0] + 0.03`, `dur >= 0.02 s`).
3. Asserts exact equality `words == script_words` before writing `timings.json` (`words`, `times`, `duration`).

### 6.4 Sample `timings.json` Excerpt (Ep26 Cold Open)

```json
{
  "words": ["Huss!", "Huss!", "Huss!", "In", "this", "world,", "a", "glowing", "..."],
  "times": [
    [0.07, 0.29], [0.30, 0.52], [0.53, 0.76],
    [0.885, 1.04], [1.05, 1.24], [1.25, 1.62]
  ],
  "duration": 467.25
}
```

---

## 7. External Voice Aligner (`vo_prep.py`) & Deterministic Take Caching

### 7.1 Using `vo_prep.py` With ElevenLabs / OpenAI TTS / Human Recordings

If you synthesize narration outside `colab_viral_voice.py` (dropping raw audio into `<clip_dir>/audio/vo_raw.wav` or `.mp3`), [`vo_prep.py`](../studio/engine_overlay/town-story-engine/bounce/tools/vo_prep.py) runs a `4`-step deterministic preparation pass:

```bash
"$ITW_STUDIO/.venv/bin/python" \
  "$ITW_STUDIO/town-story-engine/bounce/tools/vo_prep.py" \
  "$ITW_STUDIO/town-story-engine/bounce/clips/ep027_slug" \
  "$ITW_STUDIO/town-story-engine/bounce/clips/ep027_slug/script.txt" \
  440.0 0.22
```

1. Converts source audio cleanly to mono PCM (`N.SR`).
2. Compresses inter-sentence silence to `max_pause = 0.22 s` (`N.tidy(a, SR, maxp)`).
3. Applies bounded `atempo = clamp(d0 / target, 1.0, 1.25)` → `48000 Hz` mono `audio/vo.wav`.
4. Executes PocketSphinx `N.aligner()` against `script.txt.split()`, interpolates any `None` gaps smoothly via `N.fill(T, toks, dur)`, and writes millisecond-rounded `timings.json`.

### 7.2 SHA1 Cache Keying & Cold-Open Accent Ramp (`colab_viral_voice.py`)

- Every remote span hashes `(CB_TAG, ref, ex, cw, say)` (`sha1[:14]`) inside `audio/voice_cache_v5/takes/`. Editing Beat `42`'s emotional emphasis (`ex`) re-synthesizes **strictly that beat**, completing `--assemble` across all `64` beats in `< 10 s` on CPU!
- `build_huss()` (`lines 493–508`) layers `huss_cc_0..2` with rising gain weights **`(0.80, 0.86, 0.94)`** and adds a `0.16 s` breath pad on Beat `0` (`cold_open=True`) before `"In"` launches.

---

## 8. Offline Multi-Character Emotion Blending (`kr_human_voice.py`)

When running 100% locally without Chatterbox CUDA (`cloud quota cooldown` or offline dev box), [`kr_human_voice.py`](../studio/townvid/shared/kr_human_voice.py) replaces flat single-speaker TTS with **Kokoro-82M v1.0 StyleTTS2 voice vector blends** (`0.91x – 1.04x` speed, zero `asetrate` chipmunk stretch):

| Act Key | StyleTTS2 Voice Vector Mix (`kr_human_voice.py`) | Speed | Inter / Intra Gap |
|---|---|---:|---|
| `hook` (`0–5 s`) | `0.62 * am_liam + 0.38 * am_fenrir` | `1.02×` | `0.16 s / 0.09 s` |
| `world` (`Act 1`) | `0.70 * am_liam + 0.20 * am_michael + 0.10 * af_heart` | `0.98×` | `0.24 s / 0.12 s` |
| `crisis` (`Act 2`) | `0.64 * am_liam + 0.36 * am_fenrir` | `1.03×` | `0.19 s / 0.10 s` |
| `low` (`Act 3`) | `0.70 * am_liam + 0.30 * af_heart` + `make_soft_breath()` | `0.91×` | `0.34 s / 0.18 s` |
| `climax` (`Act 4`) | `0.56 * am_liam + 0.44 * am_fenrir` | `1.04×` | `0.18 s / 0.10 s` |
| `ending` (`Act 5`) | `0.72 * am_liam + 0.18 * am_michael + 0.10 * af_heart` | `0.95×` | `0.28 s / 0.15 s` |

Notice how `make_soft_breath(dur=0.13, gain=0.032)` synthesizes a smooth vocal-tract bandpass (`500–2400 Hz`) sine-enveloped inhalation before quiet `"low"` beat confessionals, avoiding robotic dead air while Ep26 v5's GPU Chatterbox pipeline locked **`1,356` words** at **`0.972` mean ASR** across `467.25 s`.

→ Next: read [`13_sfx_music_mix.md`](./13_sfx_music_mix.md) to layer `324` SFX events, `8` ambience beds, and `9` CC0 music phases to `-14.0 LUFS`.



