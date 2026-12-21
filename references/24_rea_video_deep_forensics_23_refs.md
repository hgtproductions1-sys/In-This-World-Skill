# 24 — `rea-video` Deep Forensics: All 23 Reference Videos (11 Creators)

> **Tooling**: Decomposed with [`JuneYaooo/rea-video`](https://github.com/JuneYaooo/rea-video) across all **23** MP4 files (`638.4 MB`, `2,656.1 s / 44.3 min`, `720x1280 @ 30.0 fps`) in the `IN THIS TOWN REFERENCE VID` reference corpus using **full neural stem & OCR extraction**:
> - `UVR-MDX-NET-Inst_HQ_3.onnx` (separate `vocals.wav` & `music.wav`)
> - `bandit-v2-multi.onnx` (isolated `effects.wav` SFX events + exact visual-event sync `dt`)
> - `SenseVoice-small-int8` (`sherpa-onnx` ASR + per-line active `rate` wps, `F0`, pitch `range_st`)
> - `pyannote-segmentation-3.0 + 3D-Speaker CAM++` (speaker count, turns, overlaps, per-speaker F0)
> - `RapidOCR` (`en_PP-OCRv4_rec_mobile.onnx` @ `0.5 s` + `10 fps` dense tracking -> hex fill, stroke ratio, `line_h`, `MarginV`, animations, stickers, top callout cards)
> - **Visual Review Override (`rea-video` SKILL.md rule)**: Representative `storyboard.jpg` and `audio.png` plots were inspected **by eye for all `11 / 11` creators** (`14` full videos inspected directly). Zero third-party videos or screenshots are stored in this repository — only aggregated telemetry, code, and our original chart below.

---

## 1. Visual Forensics Summary

![rea-video 23-Reference Deep Forensics Chart](../assets/guidelines/rea_video_23_refs_forensics_chart.jpg)

---

## 2. Top 8 Breakthrough Discoveries (Updating Study 22 & Existing Studio)

1. **Offline Production-Method Override (Why Eye Inspection Is Mandatory)**
   - Without a VLM API, `rea-video`'s pixel heuristic frequently mislabeled richly lit 3D Roblox captures as `ai_video` (`tiktokstory421_DhErY0` = `93%`, `idlemerchantrng` = `90%`, `itskikoblox #2` = `90%`) or slow holds as `still_motion`/`code_render` (`crazy_towns` = `42%`/`18%`), succeeding cleanly only on `jaynonimation` (`91% cg_3d`) and `goopie.yt_Dfo7` (`82% cg_3d`).
   - **Verified ground truth across all 11 creators**: **`22 / 23` videos are 100% 3D Roblox engine captures** + 2D overlays/transitions. **`1 / 23` (`reorlxoxo_DhDnPqzRhgO_1`)** is a hybrid **3D Roblox + City Bus Manager gameplay capture** with yellow-pill top callout banners and a persistent top-right logo.

2. **`BeatSync = False` on `23 / 23` Videos (100%)**
   - Not a single viral *"In This Town"* video in the corpus cuts to music beats. Every creator cuts to **spoken words, prop reveals, reaction close-ups, and visual gags**. Treat music as dynamic emotional punctuation (and **silence** as your loudest transition!).

3. **Real `BandIt v2` SFX Density Is `3x–5x` Higher Than Silence-Gap Detection**
   - Study 22's silence-gap transient detector missed SFX layered underneath continuous narration (`venomx.blox = 0.0`, `niko.xanimation = 0.0`, `goopie.yt ≈ 0.7/10s`).
   - **`BandIt v2` neural isolation (`effects.wav`) revealed active SFX on `22 / 23` videos**:
     - `urban_power_thriller` (`venomx.blox`): **`5.50`/10s** (`62` isolated events, `46/62` landing directly on text/sticker pops!)
     - `bright_blox_simulator` (`n=12`): **`3.54`/10s** median (`0.73–5.70`, `294` aligned to text pops; `effects` `-24.9 dB` vs vocals)
     - `aura_academy_awakening` (`n=5`): **`3.48`/10s** median (`0.36–4.55`; `effects` `-16.2 dB` vs vocals)
     - `isekai_litrpg_builder` (`jaynonimation`): **`3.33`/10s** (`11/26` on subtitle pops)
     - `poetic_sunset_drama`: `niko.xanimation` **`3.10`/10s** ambient harbor/bell/wind foley; `crazy_towns` genuinely `0.00`/10s
     - `noir_buddy_mystery` (`itskikoblox`, `n=2`): **`2.44`/10s** (`effects` `-14.4 dB` vs vocals — punchiest hits!)

4. **Dynamic Music Drops & Silence Notches (`UVR-MDX-NET` Verified)**
   - **Story bed sweet spot (`bright_blox_simulator`, `9/9` story vids)**: `music - vocals = -9.6` to **`-13.0 dB`** (median **`-11.9 dB`**).
   - **`itskikoblox` (`noir_buddy_mystery`)**: Holds music **completely silent for the first 94 s (`86%`)** in `DhCoT6Zt3YM`, carried by dialogue + `BandIt` SFX + diegetic clue props, then **drops the orchestral score at 94 s** alongside rapid `0.3–0.6 s` climax cuts!
   - **`jaynonimation` (`isekai_litrpg_builder`)**: Steady score `0–46 s`, **drops completely silent during the `46–64 s` city-build montage** so hammer/rumble/ding SFX carry the rhythm, then swells back for prosperity/carriage arrival.
   - **`idlemerchantrng` (`aura_academy_awakening`)**: **Three literal waveform-floor silence notches** (`39.5 s`, `80.5 s`, `98 s`) synced to *"Every sound stopped"*, *"She whispered"*, and the dragon ownership twist.
   - **`tiktokstory421`**: Music runs **only during the `0–12 s` hook**, then pure voice + SFX booms through the arena showdown.

5. **Exact RapidOCR Pixel-Level Caption Calibration (Upgraded in `master.py`)**
   - **`goopie_pop` (`bright_blox_simulator`, `n=12`)**: **Electric lime-yellow `#e0f72a`** (`&H002AF7E0&`, upgraded from warm `#ffe135`!), `#070d0c` outline (`stroke_ratio = 0.035`), **`6.48%` height (`122–124 px` @ `1080×1920`, up from `104 px`)**, **`MarginV = 572 px`** (`7/10` `goopie.yt` within `569–575 px`!), `1` word `lowercase`, **`87%` hard-cut entrances (`1315/1511`)** — drop mandatory bouncy pop overshoot on every syllable!
   - **`aura_white_pop` (NEW style in `master.py` for `aura_academy` + `urban_thriller`)**: Pure crisp white **`#fafbfc`**, `#050505` stroke (`0.040`), **`5.12%` height (`98 px`)**, **`MarginV = 593 px`**, `1` word `lowercase`, **`89%` hard-cut entrances**!
   - **`kiko_cinema` (`noir_buddy_mystery`, `n=2`)**: **Warm cinema gold `#f5d44a`** (`&H004AD4F5&`), **`stroke_ratio = 0.080` (`2.3x` thicker dark outline** for lantern-lit contrast!), `1–2` words `UPPERCASE`, `MarginV ≈ 560 px`.
   - **`poetic_glow` (`poetic_sunset_drama`, `n=2`)**: Soft white `#f4fafc` with cobalt-blue outer glow **`#2351bb` (`&H00BB5123&`)**, `MarginV = 585 px` inside `1:1` letterbox (`niko.xanimation`) or `294 px` full-frame (`crazy_towns`).

6. **True `SenseVoice` Active Speaking Rate (`3.1–4.0 wps`, NOT `4.3 wps`)**
   - Legacy `town-story-scripts/SKILL.md` prescribed `4.3 wps` (`258 WPM`). Measured median active line-by-line rate across all 23 videos is **`3.4 wps`** (`bright_blox 3.35`, `aura_academy 3.15`, `poetic_sunset 3.60`, `urban_thriller 3.70`, `isekai_litrpg 3.80`, `noir_buddy 3.85`). Only the `45 s` `reorlxoxo` promo hits `4.25 wps`.

7. **Multi-Speaker Audio Drama Casting (`pyannote + CAM++`)**
   - `itskikoblox`: **`3–5` speakers / `23–44` turns** (true ensemble mystery drama!).
   - `idlemerchantrng`: **`3–4` speakers / `6–7` turns**.
   - `goopie.yt`: **`5 / 10` videos use `2–3` distinct speaker turns** (`5–13` turns) for dialogue gags/twists — not strictly mono-voice!
   - `jaynonimation`: `2` speakers / `9` turns; `venomx.blox`: `2` speakers / `2` turns.

8. **Transition Taxonomy & Creator Signature Visual Devices**
   - Pooled non-cut transition shares: **`bright_blox` `8.1%`** (dominated by **`flash` golden/whiteout portal cuts** + `jump` + `blur`!), **`aura_academy` `9.5%`** (`jump` + `flash` + `zoom` + **`tiktokstory421` 1-shot red peril tint** + **`idlemerchantrng` B&W radial manga impact frame**!), **`noir_buddy` `3.8%`** (diegetic clue props: wanted poster, sepia photo, newspaper, transfer order, wax seal + macro eye close-up!), **`urban_thriller` `24.0%`** (only `10.7` cuts/min — long `10–18 s` unbroken kinetic tracks kept alive by `whip`/`slide`/`zoom` + `5.5` SFX/10s!), **`isekai_litrpg` `25.5%`** (`jump` city-upgrade time-lapses!), **`poetic_sunset` `11.4%`** (gentle fades/dissolves raising `niko`'s true scene transitions from `9.3` to `29.6`/min).
   - **Top-Band Time-Skip / Callout Cards (`TIME_CARDS` now built into `master.py`)**: `#f8f851` bold yellow `DAY 1`, `DAY 2`, `DAY 3`, `6 YEARS`, `1 WEEK LATER`, `1 HOUR`, `2 HOURS` (`goopie.yt`), yellow-pill callout banners (`reorlxoxo`), and frame-0 top-sky episode title card (`MY AURA BROKE THE STONE` — `idlemerchantrng`).

---

## 3. Complete 23-Video `rea-video` Telemetry Matrix

| Video | Archetype | Dur (s) | Shots | Cuts/m | NonCut% | Top Non-Cut Transitions | WPM | Rate (wps) | Spk/Turns | Mus−Voc (dB) | Eff−Voc (dB) | BandIt SFX/10s | Sub (w/case/hex) | H% / MV1920 | Raw `rea-video` Call *(pre-review)* |
|---|---|---:|---:|---:|---:|---|---:|---:|---|---:|---:|---:|---|---|---|
| `crazy_towns_DhEG14_xkxK_1` | `poetic_sunset_drama` | 94.4 | 50 | 31.1 | 12% | jump:5, wipe:1 | 185.0 | 3.4 | 1/1 | -11.3 | -63.7 | **0.0** | 5.0 / Sente / `#f6f7f9` | 3.05% / `294` | still_motion 42% |
| `goopie.yt_Df11bKXtivN_1` | `bright_blox_simulator` | 112.4 | 85 | 44.8 | 16% | jump:4, flash:4, blur:3, zoom:2 | 197.0 | 3.4 | 1/1 | -13.0 | -28.8 | **1.96** | 1.0 / lower / `#e2f72b` | 6.48% / `572` | ai_video 45% |
| `goopie.yt_Dfo7jS8tXiK_1` | `bright_blox_simulator` | 136.1 | 107 | 46.7 | 8% | whip:4, jump:2, blur:1, slide:1 | 194.0 | 3.35 | 1/1 | -12.8 | -34.5 | **0.73** | 1.0 / lower / `#ddf72d` | 6.64% / `468` | cg_3d 82% |
| `goopie.yt_Dfu8zkytdKI_1` | `bright_blox_simulator` | 130.0 | 104 | 47.6 | 7% | flash:4, jump:3 | 203.6 | 3.5 | 2/5 | -12.2 | -24.9 | **2.92** | 1.0 / lower / `#e2f72f` | 6.09% / `575` | ai_video 56% |
| `goopie.yt_DfuHiEztGQz_1` | `bright_blox_simulator` | 121.3 | 69 | 33.6 | 12% | jump:5, dissolve:1, blur:1, spin:1 | 193.4 | 3.3 | 2/8 | -11.0 | -13.8 | **4.45** | 1.0 / lower / `#e0f32e` | 6.41% / `571` | ai_video 71% |
| `goopie.yt_DfxlNuoNyjp_1` | `bright_blox_simulator` | 141.2 | 92 | 38.7 | 7% | jump:3, dissolve:2, wipe:1 | 186.5 | 3.2 | 1/1 | -11.9 | -23.1 | **5.24** | 1.0 / lower / `#e2f72f` | 6.56% / `570` | ai_video 51% |
| `goopie.yt_DgC3yVItnJw_1` | `bright_blox_simulator` | 125.7 | 112 | 53.0 | 24% | flash:20, jump:7 | 132.7 | 3.4 | 3/13 | -1.9 | -26.2 | **3.74** | 1.0 / lower / `#dce725` | 6.56% / `767` | ai_video 54% |
| `goopie.yt_DgF1swxtMdL_1` | `bright_blox_simulator` | 139.1 | 91 | 38.8 | 6% | blur:3, slide:1, jump:1 | 179.5 | 3.1 | 1/2 | -11.9 | -23.4 | **4.03** | 1.0 / lower / `#e0f631` | 6.48% / `572` | cg_3d 69% |
| `goopie.yt_DgLb6WotY0w_1` | `bright_blox_simulator` | 115.7 | 73 | 37.3 | 6% | jump:4 | 204.8 | 3.7 | 1/1 | -12.4 | -24.7 | **5.7** | 1.0 / lower / `#e3f827` | 6.64% / `569` | ai_video 46% |
| `goopie.yt_DgOiLtgt3zV_1` | `bright_blox_simulator` | 124.6 | 67 | 31.8 | 4% | fade:1, zoom:1, jump:1 | 180.5 | 3.2 | 1/4 | -11.1 | -25.8 | **2.41** | 1.0 / UPPER / `#859663` | 1.76% / `1193` | ai_video 61% |
| `goopie.yt_DgPnTZ_t-bX_1` | `bright_blox_simulator` | 127.1 | 98 | 45.8 | 1% | jump:1 | 169.5 | 3.1 | 2/7 | -11.1 | -22.5 | **4.33** | 1.0 / lower / `#dff52b` | 6.33% / `573` | ai_video 83% |
| `idlemerchantrng_Dg8s0h3S2eH_1` | `aura_academy_awakening` | 106.2 | 66 | 36.7 | 15% | flash:3, wipe:2, zoom:2, jump:2, spi | 181.3 | 3.4 | 4/7 | -0.9 | -13.2 | **3.48** | 2.0 / UPPER / `#fafbfc` | 3.67% / `593` | ai_video 77% |
| `idlemerchantrng_DhGCqd8pDxv_1` | `aura_academy_awakening` | 33.0 | 7 | 10.9 | 33% | zoom:1, flash:1 | 78.2 | 2.8 | 3/6 | 1.1 | -6.9 | **4.55** | 2.0 / Sente / `#d8e2ee` | 8.26% / `377` | ai_video 98% |
| `itskikoblox_DhCoT6Zt3YM_1` | `noir_buddy_mystery` | 109.6 | 76 | 41.1 | 9% | zoom:2, flash:2, blur:2, jump:1 | 138.5 | 3.7 | 3/23 | 0.3 | -10.1 | **2.28** | 1.0 / UPPER / `#1b1b28` | 2.73% / `897` | cg_3d 59% |
| `itskikoblox_DhE87bxN7Yb_1` | `noir_buddy_mystery` | 126.7 | 109 | 51.2 | 0% | pure cuts | 145.9 | 4.0 | 5/44 | 5.4 | -18.7 | **2.61** | 2.0 / UPPER / `#f5d44a` | 5.11% / `452` | ai_video 75% |
| `jaynonimation_Dg-NOp1Okyu_1` | `isekai_litrpg_builder` | 99.0 | 52 | 30.9 | 26% | jump:11, whip:1, wipe:1 | 200.6 | 3.8 | 2/9 | -3.6 | -19.7 | **3.33** | 1.0 / Sente / `#99b5de` | 2.42% / `1301` | cg_3d 91% |
| `jexarioo_DhEjOQdAPu_1` | `bright_blox_simulator` | 134.1 | 64 | 28.2 | 2% | glitch:1 | 187.4 | 3.35 | 1/1 | -9.6 | -31.4 | **2.24** | 1.0 / lower / `#e0f72a` | 6.95% / `426` | ai_video 72% |
| `niko.xanimation_DhDiOcGO64T_1` | `poetic_sunset_drama` | 168.0 | 84 | 29.6 | 11% | jump:4, whip:1, wipe:1, slide:1, zoo | 193.3 | 3.8 | 1/15 | -7.2 | -17.4 | **3.1** | 1.0 / lower / `#f2fafc` | 4.14% / `585` | cg_3d 77% |
| `reorlxoxo_DhDnPqzRhgO_1` | `bright_blox_simulator` | 45.0 | 52 | 68.0 | 2% | jump:1 | 247.8 | 4.25 | 1/1 | -16.4 | -24.8 | **3.33** | 1.0 / lower / `#fbfcfd` | 5.39% / `565` | ai_video 40% |
| `tiktokstory421_DhC_iBhizhz_1` | `aura_academy_awakening` | 124.1 | 66 | 31.4 | 8% | jump:5 | 180.3 | 3.1 | 1/1 | -12.3 | -16.8 | **4.51** | 1.0 / lower / `#fafbfc` | 5.08% / `730` | ai_video 66% |
| `tiktokstory421_DhErY0Zi6fQ_1` | `aura_academy_awakening` | 87.9 | 50 | 33.4 | 0% | pure cuts | 195.1 | 3.15 | 1/1 | -12.0 | -16.2 | **2.62** | 1.0 / lower / `#fbfcfd` | 5.16% / `728` | ai_video 93% |
| `venomx.blox_DgrbGwUspxD_1` | `urban_power_thriller` | 140.1 | 26 | 10.7 | 24% | whip:2, jump:2, slide:1, zoom:1 | 215.9 | 3.7 | 2/2 | -6.7 | -10.0 | **5.5** | 1.0 / lower / `#f8f9fb` | 5.08% / `576` | ai_video 56% |
| `voxelaura1_Dg6-s2NyrXu_1` | `aura_academy_awakening` | 111.9 | 69 | 36.5 | 12% | jump:5, dissolve:2, flash:1 | 222.5 | 3.7 | 1/1 | -14.3 | -36.3 | **0.36** | 1.0 / lower / `#f7f8fa` | 5.62% / `519` | cg_3d 46% |

> **Outlier Notes**:
> - `goopie.yt_DgOiLtgt3zV_1` (`H%=1.76%`, `MV=1193`): OCR latched onto diegetic yellow `60`/`100` spiral-tower door signs; visual inspection confirms standard `goopie_pop` yellow 1-word captions.
> - `jaynonimation_Dg-NOp1Okyu_1` (`MV=1301`): OCR latched onto the top `SKILL WINDOW` RPG panel inside the `1:1` letterbox; visual inspection confirms centered captions inside the lower edge of the `1:1` frame (`~560–585 px`).
> - `goopie.yt_DgC3yVItnJw_1` (`132.7 WPM`, `-1.9 dB` Mus−Voc): Anthology clip with promo/gag music interludes (active narration remains `3.4 wps`).
> - `idlemerchantrng_DhGCqd8pDxv_1` (`33.0 s`, `78.2 WPM`): Fourth-wall slapstick meta skit featuring a **B&W manga radial speed-line impact frame** (`22.0–26.9 s`).

---

## 4. Upgraded Code Modules (Mirrored in Both Repos)

| Module | Upgrade Driven by `rea-video` Findings |
|---|---|
| [`studio/townvid/shared/town_archetypes.py`](../studio/townvid/shared/town_archetypes.py) | Added `sfx_isolated_target`, `music_minus_vocals_db`, `rate_wps_target`, `speaker_count_target`, `beat_synced_cuts: False`, `non_cut_ratio_target`, `transition_mix`, `caption_hex`, `caption_height_pct`, `caption_margin_v_1920`, `caption_anim_primary`, `top_cards_enabled`; updated `urban_power_thriller` (`cuts_per_min_target = 11.0`, `max_shot_s = 14.2`) and `aura_academy` / `urban_thriller` default `caption_style = "aura_white_pop"`. |
| [`studio/townvid/shared/master.py`](../studio/townvid/shared/master.py) | Calibrated `goopie_pop` (`#e0f72a`, `122 px`, `MarginV=572`, cut-first; opt-in `POP_ANIM=True`), `kiko_cinema` (`#f5d44a`, `0.080`-equivalent thicker outline, `MarginV=560`), `poetic_glow` (`#2351bb` glow, `585` for `1:1` / `294` full-frame); added **`aura_white_pop`** (`#fafbfc`, `98 px`, `MarginV=593`) and optional **`TIME_CARDS`** (`DAY 1`, `1 HOUR`, title overlays). |
| [`studio/townvid/shared/transitions.py`](../studio/townvid/shared/transitions.py) | Parameterized `_load_protected_frames(..., ep=ep)` (removing `"026"`-only hardcode); added `_apply_flash_cut()` (portal flash), `_apply_blur_cut()`, `_apply_red_peril_tint()`, and reusable **`apply_archetype_transitions()`** driven by empirical archetype palettes. |
| [`studio/townvid/shared/polish_and_audit.py`](../studio/townvid/shared/polish_and_audit.py) | Surfaces `wps_ref`, `BandIt_ref`, and `MarginV ref` in Gates 02, 10, and 11 while staying 100% backward-compatible (**Ep28 verified: `PASS=12 WARN=0 FAIL=0`**). |

---

## 5. Actionable Rules for Future Episodes (vs Ep26–Ep28)

1. **Shorts (`9:16`) Caption Precision**: Match the archetype's exact measured style (`goopie_pop` lime-yellow `#e0f72a` @ `122 px / MV 572`, `aura_white_pop` `#fafbfc` @ `98 px / MV 593`, `kiko_cinema` gold `#f5d44a` @ `84 px / MV 560` thick outline, `poetic_glow` `#f4fafc` + `#2351bb` glow). Default to **hard-cut entrances** unless highlighting a punch word.
2. **Design SFX to Text/Sticker Pops (`2.5–5.5` isolated SFX/10s)**: Place crisp `ding`, `whoosh`, `click`, or bass hits **within `±50 ms`** of cuts, prop reveals, `TIME_CARDS`, and twist lines — just as `BandIt v2` caught on `venomx.blox` (`46/62`) and `tiktokstory421` (`15/19`).
3. **Weaponize Music Silence**: Don't run a flat score from `0.0` to end. Try:
   - `noir_buddy` style: silent tension until the final `15–20%` climax drop.
   - `isekai_litrpg` style: drop music during rhythmic build/training montages so SFX carry the beat.
   - `aura_academy` style: insert `0.6–1.0 s` hard-floor silence notches right before major reversals.
4. **Use `TIME_CARDS` & Diegetic Clues**: Top-sky yellow time-skip cards (`DAY 1`, `1 HOUR`, `1 WEEK LATER`) anchor fast montages; diegetic papers/notes/wanted posters double retention during mystery/dialogue holds.
5. **Unbroken Kinetic Tracking vs Rapid Cuts**: In `urban_power_thriller`, `10–14 s` unbroken tracks work *when* continuous camera motion + prop clues + `4–5.5` SFX/10s + `1`-word captions keep visual momentum alive. In `bright_blox`/`noir_buddy`, stick to `38–46` cuts/min punctuated by `flash`/`blur`/`zoom` cuts (`4–10%` of cuts).
6. **Target `3.1–3.8 wps` Active Speech Rate & Multi-Speaker Turns**: Stop rushing scripts to `4.3 wps`. Cast `2–5` distinct voices on mystery/academy/dialogue beats and `1–3` on bright simulator gags.
