# 13. SFX, Viral `"Huss!"` Cuts, 9-Phase CC0 Score & `-14.0 LUFS` Stereo Mix

> **Purpose:** Complete broadcast audio engineering specification covering the **Walter Murch 4-layer stereo hierarchy** (`stereo_mix.py`), surgical CC BY 4.0 **`"Huss!"` extraction** (`huss_cut.py`), all **17 procedural combat/system/weather WAVs** (`build_kr_sfx.py`), word-locked **9-phase CC0 orchestral/metal music beds** (`music_bed.py`), and two-pass **`-14.0 LUFS` / `-1.8 dBFS`** FFmpeg mastering (`Ep26`: `324` SFX events, `8` ambience beds, `9` music phases).
> **Canonical Sources:** [`stereo_mix.py`](../studio/townvid/shared/stereo_mix.py), [`huss_cut.py`](../studio/colab/huss_cut.py), [`build_kr_sfx.py`](../studio/townvid/shared/build_kr_sfx.py), [`music_bed.py`](../studio/townvid/shared/music_bed.py), [`music_lib.py`](../studio/townvid/shared/music_lib.py).

---

## 1. The 4-Layer Broadcast Stereo Hierarchy (`stereo_mix.py`)

Monophonic legacy mixes buried BGM `-22 dB` beneath narration and collapsed spatial depth. [`stereo_mix.py`](../studio/townvid/shared/stereo_mix.py) renders true **`SR = 48,000 Hz`** stereo stems separated into four strict priority tiers:

| Priority Tier | Source Input | Stereo Panning | Leveling & EQ Engineering |
|---:|---|---|---|
| **1 · Dry Lead Voice** | `audio/vo.wav` | Dead-center mono (`L == R`) | Anchor reference `vr = rms_db(vo_mono)` |
| **2 · Punctuation & Combat SFX** | `sfx.json` (`EXTRA_SFX` + engine foley) | Center impacts + `±8%` alternating `step_*` foley width | Scaled `vr + 4.5 dB` (`324` SFX events in Ep26) |
| **3 · Dynamic Music Score** | `audio/music.wav` (`9` CC0 phases) | Full native `2ch` stereo | `MUSIC_DB = 9.0 dB` (Ep26; `11.5 dB` default) + `-3.87 dB` lookahead duck + `-2.2 dB` `2.5 kHz` speech clarity pocket |
| **4 · Spatial Weather Beds** | `amb.json` (`amb_kr_*.wav`) | Seamless `14 s` `2ch` stereo loops | Auto-capped `<= 25.0 dB` under `vr` (`8` beds across Ep26 acts) |

---

## 2. Viral `"Huss!"` Audio: Licensed CC BY 4.0 vs Pure Procedural Klatt Synth

### 2.1 Path A — Licensed Free Sounds Library Cuts (`huss_cut.py`, CC BY 4.0)

Ep26 uses the **Free Sounds Library** recording (`https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/`) processed cleanly by [`huss_cut.py`](../studio/colab/huss_cut.py) **(never an unverified TikTok rip)**:

```bash
(cd "$ITW_STUDIO/town-story-engine" && \
  "$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/huss_cut.py" ~/Downloads/huss_fsl.wav)
```

Exact DSP pipeline inside `huss_cut.py`:
1. **Butterworth High-Pass (`380 Hz`, 4th-order `sosfiltfilt`):** Strips low drone/room rumble while keeping bright breath attack.
2. **Surgical Single Bursts:** Slices clean windows `[0.42–0.655 s]`, `[0.665–0.855 s]`, `[0.85–1.045 s]` into `huss_cc_0.wav`, `huss_cc_1.wav`, `huss_cc_2.wav`.
3. **Envelope Soft Noise Gate:** Attenuates sub-35th percentile background air (`0.15` floor), applies `6 ms` attack / `30 ms` release tapers, and peak-normalizes to `0.92`.
4. **Triple 3x Sequence (`huss_cc_3x.wav`):** Assembles bursts at crisp **`0.21 s` spacing** (`[0.92, 0.96, 1.04]` accent ramp)—used for fast katas, while [`colab_viral_voice.py`](../studio/townvid/shared/colab_viral_voice.py) places `huss_cc_0..2` at **`0.07 / 0.30 / 0.53 s`** cleanly before `"In"` (`0.885 s`).
5. **Mandatory License Rule:** Every video using `huss_cc_*` MUST include Free Sounds Library CC BY 4.0 credit in `music_credits.md` (`18_licensing.md`).

### 2.2 Path B — 100% Zero-Attribution Klatt Exhale Synth (`build_kr_sfx.py`)

If avoiding CC BY attribution altogether, [`build_kr_sfx.py`](../studio/townvid/shared/build_kr_sfx.py) (`synth_authentic_huss_tokens`) generates pure procedural `"HUSS!"` tokens via 19-harmonic Rosenberg glottal pulse (`138→108 Hz`), parallel 2-pole formants (**`F1=715 Hz`, `F2=1615 Hz`, `F3=2240 Hz`**), `4.85 / 6.95 kHz` sibilant jets (`ZCR ~7.6 kHz`), `1850 Hz` gi-sleeve impulse, and `tanh(2.15*x)` FET saturation.

---

## 3. Complete `build_kr_sfx.py` Synthesized SFX & Ambience Catalog

Run once per studio setup (`"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/build_kr_sfx.py"`):

| Output WAV (`sfx_kr/`) | Synthesis / DSP Signature | Dramatic Event |
|---|---|---|
| `huss_strike_0..2.wav` + `huss_strike.wav` | Aspirated Klatt `"HUSS!"` (`0.0 s`) + `0.018 s` steel air-shear | Basic kata & blade slashes |
| `huss_heavy.wav` | Deep chest `"HUSS!"` (`132→100 Hz`) + `0.68 s` heavy greatsword cleave | Crushing breaker strikes |
| `huss_combo_3x.wav` | `286 BPM` (`0.0, 0.21, 0.42 s`) rising 3-hit kata flurry | Multi-strike flurry combos |
| `heavy_iron_clash.wav` | CC0 sword clang + `175→42 Hz` anvil sub + `17 Hz` spark chatter | Deadlocked blade struggles |
| `kr_system_open.wav` | Ascending stereo arpeggio (`C6–G6–C7–G7`) + holo zip | `[SYSTEM]` blue/gold HUD spawn |
| `kr_system_error.wav` | Discordant saturated warning pulses + `440→42 Hz` bass drop | `[SYSTEM] ERROR: LINK SEVERED` |
| `kr_sovereign_awaken.wav` | 9-voice wide D-major shimmer chord + `118→36 Hz` sub-boom | Beat `38–42`: `1,000,000`th awakening |
| `trailer_braaam_hit.wav` | Saturated brass (`D1 36.7 Hz / D2 73.4 Hz / A2 110 Hz`) + taiko crack | `"In this world..."` drop & Gate break |
| `tension_riser_cut.wav` | Exponential `95 Hz × 12^(u^2.2)` sweep cutting **dead silent at `1.31 s`** | Pre-climax breath buildup (`-1.34 s`) |
| `heartbeat_double.wav` | Systolic (`78→38 Hz`) + diastolic (`92→42 Hz` `+0.24 s`) lub-dub | Pre-awakening silence gap (`-0.68 s`) |
| `solar_pillar_blast.wav` | `160→42 Hz` plasma thump + `D5/A5/D6` chord + `19 Hz` roar | SSS Sun Apostle `18 m` pillar |
| `calamity_beam_roar.wav` | Distorted `G1/D2` wave + `14 Hz` FM wobble + `24 Hz` plasma jet | Myth-Rank `24 m` crimson beam |
| `heaven_sever_cleave.wav` | Ring-pommel `A6/E7` chime + supersonic sky sub + D-major choir | Beat `55`: `35 m` sky-splitting finisher |
| `earth_crater_slam.wav` | `145→32 Hz` seismic impact + `45 Hz` rubble debris crackle | `aerial_cleave` crater impact |
| `storm_thunder_crack.wav` | Sharp lightning bolt transient + `3.4 Hz` echoing stereo thunder | Citadel storm atmosphere |
| `amb_kr_*.wav` (`4` files) | `14.0 s` stereo beds (`storm_rain`, `crimson_rift`, `monarch_sanctum`, `golden_dawn`) | Continuous act ambient underlay |

---

## 4. Word-Locked 9-Phase CC0 Score (`music_bed.py` + `music_lib.py`)

Using [`music_lib.music_longform()`](../studio/townvid/shared/music_lib.py), [`music_bed.py`](../studio/townvid/shared/music_bed.py) stitches `9` OpenGameArt CC0 tracks anchored directly to Whisper phrase timestamps (`phrase_time(words, times, target)`), strips leading silence (`> 1e-3`), RMS-normalizes sections (`base_db = -18.0 + gain_db`), and injects clean **silence drops** before massive narrative reveals:

```python
MUSIC, MUSIC_CREDITS = music_longform([
    {"role": "act1_kata",     "key": "m_pursuit",       "at": None,                        "gain_db": 0.0,  "xfade": 0.8},
    {"role": "citadel",       "key": "m_magic_town",    "at": ["silver", "floating"],      "gain_db": -1.5, "xfade": 1.2},
    {"role": "apostle",       "key": "m_ghosts_heroes", "at": ["sun", "apostle"],          "gain_db": 0.5,  "xfade": 1.0},
    {"role": "crimson_gate",  "key": "m_evil_approach", "at": ["crimson", "gate"],         "gain_db": 0.0,  "xfade": 1.2, "silence_drop": 0.45},
    {"role": "bridge_betray", "key": "m_heavy_dungeon", "at": ["severed", "bridge"],       "gain_db": 0.5,  "xfade": 0.6},
    {"role": "awakening",     "key": "m_the_rush",      "at": ["one", "million"],          "gain_db": 1.0,  "xfade": 0.4, "silence_drop": 0.65},
    {"role": "sanctum",       "key": "m_orch_battle",   "at": ["abyssal", "sanctum"],      "gain_db": 0.5,  "xfade": 1.0},
    {"role": "climax_metal",  "key": "m_symph_metal",   "at": ["monarch", "vaelkor"],      "gain_db": 1.8,  "xfade": 0.4},
    {"role": "dawn_finale",   "key": "m_rising_moon",   "at": ["golden", "dawn"],          "gain_db": -0.5, "xfade": 1.6},
], cold_open_drop=["in", "this", "world"])
```

---

## 5. Lookahead Sidechain Ducking & Broadcast Loudness (`stereo_mix.py`)

Inside `stereo_mix.py` lines 217–238:
```python
env_vo = smooth_1d(np.abs(vo_mono), int(0.24 * SR))  # 240 ms smooth speech follower
norm_env = np.clip(env_vo / (np.percentile(env_vo[env_vo > 1e-4], 75) + 1e-9), 0.0, 1.0)
norm_env = smooth_1d(norm_env, int(0.18 * SR))       # 180 ms smooth swell back up
duck = (1.0 - 0.36 * norm_env)[:, None]              # -3.87 dB duck during dialogue!
mus *= 10.0 ** ((vr - music_db - rms_db(mus)) / 20.0)
mus *= duck
```
- During narration: music dips smoothly `-3.87 dB` (`-2.2 dB` speech clarity pocket at `2.5 kHz`) so every syllable stays crisp.
- During breaths & pauses: music swells seamlessly back to full level.
- Output mixes cleanly under `0.92` (`-0.7 dBFS`) headroom before `master.py`'s two-pass FFmpeg EBU R128 `loudnorm` hits **`-14.0 LUFS` / `-1.8 dBFS`**.

---

## 6. Exact Audio DSP Internals & Stem Placement

### 6.1 `huss_cut.py` Surgical Filtering & Triple Assembly

[`huss_cut.py`](../studio/colab/huss_cut.py) cleans field recordings into punchy mono/stereo katas via `scipy.signal`:

```python
# Butterworth 4th-order zero-phase high-pass at 380 Hz (SR = 48000 / 44100 Hz)
# Slices [0.420..0.655], [0.665..0.855], [0.850..1.045] into huss_cc_0..2.wav
# Soft noise gate: sub-35th percentile envelope * 0.15 floor + 6ms/30ms fades
# Peak normalized cleanly to 0.92; huss_cc_3x.wav spaces jabs at 0.21s * [0.92, 0.96, 1.04]
```

### 6.2 `build_kr_sfx.py` 2-Pole Klatt Formant Filter (`Lines 60–96`)

Pure procedural speech/breath exhalations require zero external sound downloads and work identically in offline environments:

```python
def resonator_2p(x: np.ndarray, freq_hz: float, bw_hz: float, sr: int = 48000) -> np.ndarray:
    """True 2-pole digital vocal-tract resonator (F1=710, F2=1610, F3=2240 Hz)."""
    r = math.exp(-math.pi * bw_hz / sr)
    theta = 2.0 * math.pi * freq_hz / sr
    a1, a2, b0 = 2.0 * r * math.cos(theta), -(r * r), 1.0 - r
    y = np.zeros(len(x), dtype=np.float64)
    y0 = y1 = 0.0
    for i in range(len(x)):
        yi = b0 * x[i] + a1 * y0 + a2 * y1
        y[i], y1, y0 = yi, y0, yi
    return y.astype(np.float32)
```

Also note `load_cc0(rel, max_dur=2.0)` strips leading silence (`> 2e-3`), adds a clean `45 ms` exponential tail taper, and normalizes CC0 raw foley cleanly to `0.88` peak before mixing.

### 6.3 `stereo_mix.py` Music Clarifying EQ, Aliasing & Foley Width (`Lines 120–160`)

Before mixing onto the master bus, [`stereo_mix.py`](../studio/townvid/shared/stereo_mix.py) shapes the stereo music stem automatically with FFmpeg:
- **Music Clarity Pocket:** `equalizer=f=110:t=q:w=0.8:g=1.2,equalizer=f=2500:t=q:w=1.1:g=-2.2` (+1.2 dB sub warmth while scooping `-2.2 dB` right where R6 dialogue consonants sit!).
- **Automatic Foley Fallback Aliases:** `{"thud": "hit_soft", "pop": "ui_pop", "tick": "ui_toggle", "whoosh": "whoosh"}` — guarantees zero silent cues if an episode requests generic verbs; falls back cleanly to built-in FM synthesis waves (`_ENV["thud"]`, `"rise"`, `"fall"`, `"tick"`) if any WAV file is missing.
- **Zero Duplicate Cue Stacking:** `master.py` deduplicates `(round(t_ev, 2), sfx_name)` between `sfx.json` (baked footsteps/impacts) and `EXTRA_SFX` (phrase-triggered stings) and caps sustained alarms (`fire_alarm` capped to `0.55 s`).

---

## 7. Audio Mix Troubleshooting Matrix

| Audio Issue | Root Cause | Exact Fix |
|---|---|---|
| Dialogue buried behind BGM | `MUSIC_DB` too hot (`< 7.5 dB`) or vocal gain low | Keep `MUSIC_DB = 9.0` (action) or `11.5` (default) so `stereo_mix.py` ducks cleanly `-3.87 dB` |
| Cold-open `"Huss!"` clips narrator `"In"` | `huss_cc_0..2` gap too wide or `lead_pad` too late | Keep `HUSS_STEP = 0.23 s` (`0.07 / 0.30 / 0.53 s`), leaving `0.35 s` breathing room before `0.885 s` |
| `SFX` sounds off-time from impact frame | Positive `EXTRA_SFX` offset ignores human anticipation | Use negative pre-lap offsets (`-0.06` to `-0.12 s` for blades/wooshes, `-1.34 s` for `tension_riser_cut`) |
| `music_bed.py` missing track key | `~/music_cc0/` not synced or invalid key string | Check `music_lib.py` registry (`20_external_references_repos_and_assets.md`) & download missing `.ogg`/`.mp3` |
| Final MP4 rejects LUFS gate (`master.py`) | `mix.wav` clipped past `0.95` before two-pass `loudnorm` | Verify `stereo_mix` ceiling (`<= 0.92`) and let `master.py` run `acompressor` + linear two-pass `loudnorm` (`I=-14.0:TP=-1.8`) |

---

## 8. Automated Spatial Foley & Weather Ambience Engine (`foley.py`)

Before `EXTRA_SFX` is merged in `master.py`, [`cpu_render.py --join-only`](../studio/townvid/shared/cpu_render.py) runs [`foley.segment(bake, base, set_name, prev_set)`](../studio/engine_overlay/town-story-engine/bounce/tools/foley.py) over every baked scene frame-by-frame:

### 8.1 Distance Attenuation & Surface Material Lookup (`foley.py` Lines 27–83)

1. **9-Stud Camera Attenuation Curve (`_att`):**
   ```python
   d = math.dist(loc, cam_pos)
   atten = max(0.15, min(1.0, 9.0 / max(1e-3, d)))
   # Background extras prefixed "x<N>" receive an extra 0.40x scale so foreground duels stay punchy
   ```
2. **Surface Footprint Step Gains (`STEP_GAIN`):**
   - `run`: `0.22` | `stagger`: `0.16` | `walk` / `carry`: `0.14` | `scurry`: `0.11`
   - Resolves material cleanly beneath `(x, y)` via `setinfo.surface(set_name, loc[0], loc[1])` (`grass`, `concrete`, `tile`, `wood`, `carpet`), dropping steps below `0.04` gain to prevent background fuzz.
3. **Physics Impact Mapping:**
   - `impact` (`what != "butt"`): fires **`bodyfall` (`0.85 * g`) + `punch_light` (`0.25 * g`)**.
   - `land` / `takeoff`: layers **`step_<surf>` (`0.35 * g * heavy`) + `hit_soft_light` + `cloth`**.
   - `prev_set -> set_name` place transition: fires a clean cut **`whoosh` (`0.20` gain)** *strictly when location changes*, never spamming every reverse angle!

### 8.2 Automatic Weather Ambience Routing (`foley.py` Lines 85–97)

| Segment `weather` Flag | Selected 14 s Stereo Ambience Bed | Relative Level (`db_under_voice`) | Adjacent Segment Merging |
|---|---|---:|---|
| `"storm_rain"` | `amb_kr_storm_rain` | `-21 dB` | Merged smoothly across cuts sharing same bed (`abs(t1 - t0) < 0.25`) |
| `"crimson_tempest"` | `amb_kr_crimson_rift` | `-21 dB` | Prevents audible fade seams across bridge action |
| `"abyss_ash"` | `amb_kr_monarch_sanctum` | `-22 dB` | Dark resonant cathedral drone |
| `"golden_dawn"` | `amb_kr_golden_dawn` | `-23 dB` | Soft sunrise uplift over Epilogue |

*(And `stereo_mix.py` enforces an additional floor capping ambience at `<= 25.0 dB` under `vr` so dialogue intelligibility always dominates.)*

---

## 9. Ep26 v5 Audio Telemetry Ledger & Fallback Procedural Synths

### 9.1 Final Ep26 v5 Mix Composition (`FUTURE_GUIDELINE_SPEC.md`)

| Audio Component | Ep26 v5 Count / Value | Generating Module |
|---|---|---|
| **Lead Voice Bus (`48 kHz` mono)** | **`1,356` words / `467.25 s`** (`0.972` ASR) | `colab_viral_voice.py` (Chatterbox 500M + `huss_cc_0..2`) |
| **Total Merged SFX Events (`sfx.json`)** | **`324` events** | `foley.segment()` + `transitions.py` (`23` cut cues) + `EXTRA_SFX` |
| **Merged Ambience Beds (`amb.json`)** | **`8` spatial stereo beds** | `foley.py` weather router (`storm_rain`, `crimson_tempest`, `abyss_ash`, `golden_dawn`) |
| **Word-Locked CC0 Score Phases** | **`9` cross-faded tracks** (`MUSIC_DB = 9.0`) | `music_bed.py` + `music_lib.py` (`-3.87 dB` lookahead duck + `2.5 kHz` pocket) |
| **Master EBU R128 Output** | **`-14.0 LUFS` / `-1.8 dBFS`**, `AAC 320k` | `master.py` (`acompressor` + 2-pass `loudnorm` + `alimiter=0.83`) |

### 9.2 Built-In Procedural SFX Fallbacks (`stereo_mix.py` Lines 100–113)

Even on completely bare test environments missing external CC0 WAV packs, `stereo_mix.py` includes emergency `48 kHz` procedural waveform generators (`"thud"`, `"sad"`, `"rise"`, `"fall"`, `"tick"`) alongside alias fallbacks (`hit_soft`, `ui_pop`, `ui_toggle`) so automated test runs never crash on missing `.wav` handles.

→ Next: read [`14_render_pipeline_gpu.md`](./14_render_pipeline_gpu.md) to execute fast pre-baking and multi-worker EEVEE GPU rendering across Colab, RunPod, or local machines.



