# 22 — "In This Town" 23-Video Reference Corpus Study & 7-Archetype Standard

> **Scope**: Empirical multimodal study of **23** viral `9:16` "In This Town" reference videos (11 creators, `720x1280 @ 30.0 fps`) synthesized alongside our **Ep26 v5** `16:9` flagship standard (`1920x1080 @ 24 fps`, `467.26 s`). Every number below was measured directly from frame cut detection, HSV luma/saturation, Farneback optical flow, `faster-whisper tiny.en` alignment, autocorrelation pitch `F0`, spectral centroid, BGM-vs-speech dB separation, and non-speech SFX transient detection.
>
> **Deep Forensics Update**: See [`24_rea_video_deep_forensics_23_refs.md`](24_rea_video_deep_forensics_23_refs.md) for the full `rea-video` pass (`UVR-MDX-NET`, `BandIt v2` isolated SFX, `SenseVoice` active `wps`, `pyannote/CAM++` diarization, `RapidOCR` exact hex/MarginV/font-height specs, transition taxonomy, and visual verification across all 11 creators).
>
> **Copyright Hygiene**: Zero third-party video clips or screenshots are stored in this repository. Only our original data infographic (`assets/guidelines/in_this_town_6_archetypes_chart.jpg`), code modules, and analytical specs live here.

---

## 1. Visual Overview

![In This Town / In This World 7-Archetype Production Atlas](../assets/guidelines/in_this_town_6_archetypes_chart.jpg)

Three **universal invariants** held across **100% (`23/23`)** of the reference corpus:

1. **Zero Dead Air (`first_word_s = 0.00 s` on `23/23` videos)** — Every single video opens with spoken narration on frame 0 (`t = 0.00 s`). No studio logo, no fade-in, no silent establishing shot.
2. **Tight Mobile Normalization (`-14.1` to `-14.5 LUFS`)** — Every video ships loud and consistent right on the Shorts/Reels/TikTok mobile loudness sweet spot (`-14.1 LUFS` median).
3. **Rule-First Contrast Hook** — Within the first sentence (`<= 22` words), the viewer learns **the single bizarre rule of the town**, **why status/currency matters**, and **the protagonist's extreme deficit or looming threat**.

---

## 2. Complete 23-Video Empirical Telemetry Matrix

All 23 videos were `720x1280 @ 30.0 fps`. Columns: `Dur` (seconds), `LUFS` (integrated), `WC` (words), `FW` (first word `s`), `WPM`, `F0 Hz` (median / IQR), `Cent` (spectral centroid Hz), `Gap dB` (background minus speech RMS), `SFX/10s` (non-speech transient hits), `Cuts/m`, `Med s` (median shot length), `H5` (cuts in first 5 s), `Luma` (`/255`), `Sat` (`/255`), `MAD` (frame motion magnitude), `BPM` (onset tempo estimate), `Box` (`1:1` letterboxed?).

| Video File (creator + ID) | Dur | LUFS | WC | FW | WPM | F0 Hz (IQR) | Cent | Gap dB | SFX/10s | Cuts/m | Med s | H5 | Luma | Sat | MAD | BPM | Box |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| `crazy_towns_DhEG14_xkxK` | 94.5 | -14.1 | 295 | 0.00 | 195.0 | 152.0 (68.8) | 1660 | -9.8 | 0.0 | 23.5 | 2.27 | 2 | 61.2 | 155.9 | 2.16 | 104.2 | No |
| `goopie.yt_Df11bKXtivN` | 112.5 | -14.1 | 375 | 0.00 | 200.6 | 192.1 (100.3) | 1844 | -9.1 | 1.1 | 41.6 | 0.93 | 0 | 88.9 | 151.9 | 11.49 | 117.2 | No |
| `goopie.yt_Dfo7jS8tXiK` | 136.2 | -14.2 | 440 | 0.00 | 195.5 | 206.8 (95.5) | 1753 | -9.5 | 0.7 | 43.2 | 1.20 | 1 | 143.5 | 126.4 | 9.48 | 104.2 | No |
| `goopie.yt_Dfu8zkytdKI` | 130.1 | -14.1 | 452 | 0.00 | 210.4 | 166.3 (87.4) | 1712 | -8.5 | 1.6 | 35.1 | 1.53 | 3 | 66.1 | 149.2 | 8.92 | n/a | No |
| `goopie.yt_DfuHiEztGQz` | 121.4 | -14.2 | 397 | 0.00 | 199.5 | 186.7 (104.8) | 1808 | -7.5 | 0.3 | 44.5 | 1.20 | 9 | 124.6 | 128.9 | 11.32 | n/a | No |
| `goopie.yt_DfxlNuoNyjp` | 141.3 | -14.2 | 439 | 0.00 | 189.5 | 201.9 (95.3) | 1854 | -9.7 | 0.4 | 33.5 | 1.30 | 3 | 138.8 | 142.4 | 10.08 | n/a | No |
| `goopie.yt_DgC3yVItnJw` *(anthology)* | 125.8 | -14.1 | 285 | 0.00 | 139.5 | 175.4 (93.8) | 1677 | -1.8 | 2.9 | 46.3 | 1.14 | 2 | 152.0 | 109.9 | 7.83 | 104.2 | No |
| `goopie.yt_DgF1swxtMdL` | 139.2 | -14.1 | 422 | 0.00 | 183.5 | 208.6 (100.4) | 1890 | -9.8 | 0.4 | 28.9 | 1.70 | 2 | 118.6 | 152.7 | 9.79 | n/a | No |
| `goopie.yt_DgLb6WotY0w` | 115.9 | -14.1 | 398 | 0.00 | 207.5 | 190.3 (104.6) | 1758 | -10.6 | 0.5 | 21.2 | 2.37 | 1 | 136.5 | 164.1 | 9.62 | n/a | No |
| `goopie.yt_DgOiLtgt3zV` | 124.8 | -14.1 | 385 | 0.00 | 188.8 | 171.9 (90.6) | 1639 | -9.8 | 1.0 | 26.5 | 2.07 | 0 | 127.0 | 111.5 | 8.38 | n/a | No |
| `goopie.yt_DgPnTZ_t-bX` | 127.2 | -14.2 | 360 | 0.00 | 171.8 | 197.6 (98.8) | 1828 | -9.8 | 0.6 | 35.4 | 1.53 | 2 | 155.1 | 134.9 | 10.51 | n/a | No |
| `idlemerchantrng_Dg8s0h3S2eH` | 106.4 | -14.1 | 325 | 0.00 | 185.9 | 144.8 (54.4) | 1261 | -3.3 | 0.7 | 32.2 | 1.60 | 3 | 94.6 | 122.4 | 11.20 | 170.5 | No |
| `idlemerchantrng_DhGCqd8pDxv` *(meta skit)* | 33.1 | -14.1 | 44 | 0.00 | 81.2 | 156.0 (96.5) | 1667 | -4.0 | 2.4 | 25.4 | 1.84 | 0 | 87.4 | 130.1 | 21.22 | 85.2 | No |
| `itskikoblox_DhCoT6Zt3YM` | 109.7 | -14.1 | 258 | 0.00 | 162.5 | 152.0 (74.1) | 1947 | +1.4 | 1.2 | 33.9 | 1.47 | 2 | 73.5 | 129.2 | 5.48 | 98.7 | No |
| `itskikoblox_DhE87bxN7Yb` | 126.8 | -14.1 | 312 | 0.00 | 168.2 | 144.5 (62.3) | 1460 | -9.2 | 1.0 | 45.9 | 1.13 | 5 | 80.6 | 123.7 | 10.93 | n/a | No |
| `jaynonimation_Dg-NOp1Okyu` | 99.2 | -14.2 | 348 | 0.00 | 211.6 | 144.3 (71.4) | 1362 | -5.2 | 0.5 | 6.7 | 5.53 | 1 | 61.3 | 96.5 | 6.34 | 98.7 | **1:1** |
| `jexarioo_DhEjOQdAPu` | 134.2 | -14.1 | 421 | 0.00 | 189.3 | 165.5 (82.2) | 1546 | -9.6 | 0.4 | 25.0 | 2.07 | 1 | 123.9 | 123.5 | 5.51 | 98.7 | No |
| `niko.xanimation_DhDiOcGO64T` | 168.1 | -14.5 | 550 | 0.00 | 197.7 | 152.0 (82.8) | 1668 | -7.2 | 0.0 | 9.3 | 4.20 | 0 | 57.6 | 111.7 | 6.48 | 125.0 | **1:1** |
| `reorlxoxo_DhDnPqzRhgO` | 45.1 | -14.2 | 192 | 0.00 | 258.5 | 176.9 (91.7) | 1888 | -9.0 | 0.7 | 58.5 | 0.87 | 5 | 117.3 | 115.6 | 14.12 | 117.2 | No |
| `tiktokstory421_DhC_iBhizhz` | 124.2 | -14.1 | 375 | 0.00 | 186.0 | 160.0 (88.2) | 1723 | -14.4 | 1.2 | 30.4 | 1.54 | 4 | 116.0 | 148.7 | 10.53 | 133.9 | No |
| `tiktokstory421_DhErY0Zi6fQ` | 88.0 | -14.1 | 287 | 0.00 | 196.2 | 191.3 (75.6) | 1817 | -10.9 | 0.2 | 33.4 | 1.50 | 2 | 92.4 | 150.2 | 9.14 | 133.9 | No |
| `venomx.blox_DgrbGwUspxD` | 140.2 | -14.1 | 502 | 0.00 | 218.4 | 146.9 (55.5) | 1685 | -5.8 | 0.0 | 18.0 | 1.70 | 2 | 126.7 | 108.1 | 16.85 | 125.0 | No |
| `voxelaura1_Dg6-s2NyrXu` | 112.0 | -14.2 | 425 | 0.00 | 228.2 | 188.8 (59.9) | 1863 | -5.9 | 0.4 | 25.7 | 1.60 | 6 | 68.8 | 114.5 | 8.59 | 133.9 | No |

### Key Outlier Interpretations (Do Not Misread Averages!)

- **`goopie.yt_DgC3yVItnJw` (`139.5 WPM`)**: The global WPM is artificially lowered by **three 7.9–10.1 s creator promo / gag gaps** (`at 7.66 s: 10.07 s`, `at 34.97 s: 7.93 s`, `at 63.88 s: 9.68 s`). Active narration stays right around `~195 WPM` like the rest of the `goopie.yt` series.
- **`idlemerchantrng_DhGCqd8pDxv` (`33.1 s`, `81.2 WPM`, `MAD = 21.22`)**: A comedic fourth-wall behind-the-scenes skit (`44` words, `11.41 s` physical comedy gap) — high motion, almost pure visual slapstick. Useful for bonus community clips, not main story episodes.
- **`goopie.yt_Dfu8zkytdKI` (`Luma = 66.1`)**: Intentional dark heist setting proving that even `bright_blox_simulator` creators dip to `~66` luma *only* when neon/emissive saturation stays high (`sat = 149.2`).
- **Optical Flow (`task-10051` sample)**: Fast camera push-in creators measured high radial zoom (`itskikoblox_DhCoT6Zt3YM` `radial_zoom = 1.792`, `goopie.yt_DgC3yVItnJw` `1.289`, `jaynonimation` `0.887`, `idlemerchantrng_Dg8s0h3S2eH` `0.863`), while high lateral action (`reorlxoxo` `flow_mag = 3.94`, `idlemerchantrng` `3.11`, `jaynonimation` `2.72`) proved why camera motion must pair with actor motion rather than static talking heads.
- **Note on SFX/10s measurement**: The automated non-speech transient detector (`nonspeech_sfx_per_10s` = `0.0–2.9`) only catches *isolated* SFX during silence gaps (it masks SFX layered *under* continuous voiceover). Per-frame audit of mixed tracks shows active Shorts layer `4.0–9.5` cues/10 s (pops, whooshes, coins, footsteps, door creaks, sword clashes, UI pings).

---

## 3. Deep Engineering Breakdown of All 7 Archetypes

Every archetype is encoded as a typed preset in [`studio/townvid/shared/town_archetypes.py`](../studio/townvid/shared/town_archetypes.py).

### Archetype A — `bright_blox_simulator` (`goopie.yt`, `jexarioo`, `reorlxoxo`)

- **Specs**: `9:16`, `30 fps`, Full frame (`letterbox: null`), `95–145 s` (fast sprint variant: `42–60 s`), target `196 WPM` (`172–265`), `36.0 cuts/min`, `max_shot_s = 2.4 s`, `luma_floor = 75.0`.
- **Storytelling Flow (7 phases)**:
  1. `hook_rule_demo` (`0–8%`): State rule at `0.0 s` + *"See that guy?"* sight gag with instant payoff.
  2. `name_and_tier_ladder` (`8–24%`): First-person protagonist + 3-rung resource/status ladder (`10 -> 100 -> 10,000`).
  3. `town_obsession_grandma` (`24–42%`): Whole town grinding the rule + absurd OP Grandma stunt.
  4. `underdog_and_mascot` (`42–56%`): Rank-0 hero + pathetic 1-coin/day companion.
  5. `grind_and_jackpot` (`56–78%`): Relentless montage -> rare golden item -> false-victory coin rain.
  6. `cosmic_meta_twist` (`78–94%`): `0.65 s` silence + look switch to `night` -> giant silhouette or 4th-wall reversal.
  7. `callback_button` (`94–100%`): Zoom reveal echoing shot 1 + hard final ding.
- **Voice**: `single_storyteller` (`narrator_goopie`), bright high energy (`F0 ~ 205 Hz`, `lift_ratio = 1.09`).
- **Look / Grade / Captions**: `look_default = "bright_blox_goopie"`, `look_twist_override = "night"`, `grade_preset = "bright_blox"`, `world_3d_counters = true`, `caption_style = "goopie_pop"` (`MarginV = 370`).
- **Audio**: `bgm_gap_db = -6.0`, `bgm_speech_duck_db = 18.0`, `sfx_per_10s_target = 6.2`, `pre_twist_music_mute_s = 0.65`.

### Archetype B — `aura_academy_awakening` (`idlemerchantrng`, `tiktokstory421`, `voxelaura1`)

- **Specs**: `9:16`, `30 fps`, Full frame, `85–130 s`, target `198 WPM` (`165–235`), `32.0 cuts/min`, `max_shot_s = 2.8 s`, `luma_floor = 48.0`.
- **Storytelling Flow (7 phases)**: Rank rule & fateful twist -> Poor/low-rank loophole prep -> Rival flex ceremony (`solar_pillar_blast`) -> Public humiliation (`10 s` dead stone) -> **`1.0 s` silence blackout + monochrome color drain** -> Sovereign subjugation -> Matching eye-glow status reversal button.
- **Signature VFX**: `color_drain_beat = true`! Uses `apply_awakening_color_drain()` in [`transitions.py`](../studio/townvid/shared/transitions.py) so *"All the color drained out of the square. Only I kept my color."* plays visually by draining world saturation while preserving warm/vivid hero hue + bright emissive cracks.
- **Look / Grade / Captions**: `look_default = "anime_day"`, `look_twist_override = "aura_monochrome_blackout"`, `grade_preset = "vivid"`, `caption_style = "kiko_cinema"`.
- **Voice / Audio**: `multi_character_cinema` (`F0 ~ 182 Hz`, `lift_ratio = 1.06`), `bgm_gap_db = -5.5`, `bgm_speech_duck_db = 14.0`, `sfx_per_10s_target = 5.5`, `pre_twist_music_mute_s = 1.00`.

### Archetype C — `noir_buddy_mystery` (`itskikoblox`)

- **Specs**: `9:16`, `30 fps`, Full frame, `100–135 s`, target `166 WPM` (`145–185`), `39.0 cuts/min`, `max_shot_s = 2.3 s`, `luma_floor = 42.0`.
- **Storytelling Flow (6 phases)**: In-media-res bounty/poster hook -> Sepia archive/evidence macro -> Grizzled partner banter flashback (`1.4–2.5 s` dramatic pauses) -> Night convoy / gear-mechanism heist infiltration -> Betrayal standoff at torch gate -> Deadpan defiant one-liner cut to black.
- **Cinematography & Acting**: Heavy foreground occlusion (wagon wheels, cell bars), warm lantern key vs cold alley shadow, tight lip-synced close-ups with `1.35 s` pre-twist pause.
- **Look / Grade / Captions**: `look_default = "kiko_noir_lantern"`, `look_twist_override = "xmas_night"`, `grade_preset = "noir_cinema"`, `caption_style = "kiko_cinema"`.
- **Voice / Audio**: `multi_character_cinema` (`narrator_noir` + `buddy_gruff`, `F0 ~ 148 Hz`, `lift_ratio = 1.00`), highest SFX density in corpus (`sfx_per_10s_target = 9.3`), `bgm_gap_db = -5.6`, `pre_twist_music_mute_s = 0.85`.

### Archetype D — `urban_power_thriller` (`venomx.blox`)

- **Specs**: `9:16`, `30 fps`, Full frame, `110–150 s`, target `218 WPM` (`195–238`), `24.0 cuts/min`, `max_shot_s = 3.0 s`, `luma_floor = 45.0`.
- **Storytelling Flow (5 phases)**: Power-transfer rule while #1 Hero looms outside window -> False mentorship & 3-hour ticking clock -> Lightning transit through street power lines -> Underground subway lab survivors & Subject Photo -> Dawn betrayal overheard as orange morning breaks.
- **Motion & Lighting**: Highest motion energy among narrative drama (`venomx.blox MAD = 16.85`), electric arc emissives against wet asphalt night (`urban_spark_night`), shifting to `dusk` on dawn betrayal.
- **Look / Grade / Captions**: `look_default = "urban_spark_night"`, `grade_preset = "noir_cinema"`, `caption_style = "goopie_pop"`.
- **Voice / Audio**: `multi_character_cinema` (`F0 ~ 152 Hz`, `lift_ratio = 1.02`), `bgm_gap_db = -3.5`, `bgm_speech_duck_db = 13.5`, `sfx_per_10s_target = 6.0`, `pre_twist_music_mute_s = 0.50`.

### Archetype E — `poetic_sunset_drama` (`niko.xanimation`, `crazy_towns`)

- **Specs**: `9:16`, `30 fps`, **`letterbox = "1:1"`**, `90–175 s`, target `195 WPM` (`175–210`), `16.0 cuts/min`, `max_shot_s = 5.2 s`, `luma_floor = 42.0`.
- **Storytelling Flow (5 phases)**: Symmetrical poetic duality (*"At sunrise, the night people fade. At sunset, we do."*) -> Folklore warning & scarred elder -> Secret twilight meetings with exact numeric motif (`"212 trades, 212 minutes"`) -> Deadline decision holding hands past sunset -> **`1.15 s` pause** + stars bloom + asymmetric swap twist.
- **Cinematography**: Uses `apply_cinema_letterbox(frames_dir, box_aspect=1.0)` inside [`transitions.py`](../studio/townvid/shared/transitions.py) to center a painterly `1:1` golden-hour frame inside `9:16` dark bars, letting silhouettes and boardwalk shimmer breathe for `4.2–5.2 s`.
- **Look / Grade / Captions**: `look_default = "sunset_poetic_lake"`, `look_twist_override = "xmas_night"`, `grade_preset = "poetic_sunset"`, `caption_style = "poetic_glow"`.
- **Voice / Audio**: `multi_character_cinema` (`narrator_poetic`, `F0 ~ 171 Hz`, `lift_ratio = 1.00`), gentle sparse mix (`sfx_per_10s_target = 4.0`, `bgm_gap_db = -6.5`, `bgm_speech_duck_db = 15.0`, `pre_twist_music_mute_s = 0.90`).

### Archetype F — `isekai_litrpg_builder` (`jaynonimation`)

- **Specs**: `9:16`, `30 fps`, **`letterbox = "1:1"`**, `90–125 s`, target `212 WPM` (`190–232`), `18.0 cuts/min`, `max_shot_s = 4.8 s`, `luma_floor = 45.0`.
- **Storytelling Flow (4 phases)**: Exile & worthless class banishment -> Secret second UI tab (`SKILL WINDOW`) -> Tactile rhythmic city-upgrade montage (*"Clack clack clack... Ding! City Lv. 1 -> 2 -> 3"*) -> Loot tax prosperity & silver-haired carriage cliffhanger.
- **World VFX**: `world_3d_counters = true` paired with `1:1` letterbox so overhead `City Lv. N` panels remain readable beside rising cottages/walls.
- **Look / Grade / Captions**: `look_default = "dusk"`, `look_twist_override = "anime_day"`, `grade_preset = "vivid"`, `caption_style = "kiko_cinema"`.
- **Voice / Audio**: `multi_character_cinema` (`F0 ~ 142 Hz`, `lift_ratio = 1.01`), `bgm_gap_db = -3.0`, `bgm_speech_duck_db = 13.5`, `sfx_per_10s_target = 5.5`, `pre_twist_music_mute_s = 0.60`.

### Archetype G — `kr_longform_sakuga` (Ep26 v5 `16:9` Flagship Benchmark)

- **Specs**: `16:9`, `24 fps`, Full frame, `330–600 s` (Ep26 = `467.26 s`), target `175 WPM` (`155–200`; Ep26 = `174.4`), `16.5 cuts/min` (`max_shot_s = 4.2 s`; Ep26 actual frame-cut transitions = `221` / `28.4/min`), `luma_floor = 40.0`, `hook_first_word_max_s = 0.95 s` (allows CC BY 4.0 `huss_cc_0..2` blade kata before *"In this world..."*).
- **Storytelling Flow (6 phases)**: Cold-open 286-BPM `Huss!` kata -> Citadel 18-cast trial & humiliation -> Myth-Rank Crimson Gate severance & betrayal -> Swing `#1,000,000` Sovereign Awakening -> Two-phase Sakuga boss duel (lieutenant + monarch) -> Golden Dawn reprise & `#1,000,001` loop callback.
- **Look / Grade / Captions**: `look_default = "kr_storm_night"`, `look_twist_override = "kr_crimson_severance"`, climax `kr_golden_dawn`, `grade_preset = "vivid"`, `caption_style = "classic"` (`MarginV = 66`), `cold_open_kata = true`.
- **Audio Hygiene**: Uses **only** the licensed CC BY 4.0 Free Sounds Library recording (`huss_cc_0..2`), **never** the copyrighted viral TikTok "huss" clip. `bgm_gap_db = -9.0`, `sfx_per_10s_target = 6.5` (Ep26 = `6.9/10 s`).

---

## 4. Engine Modules Mapping Every Learning Into Code

### 4.1 `sets.py` — 5 New Calibrated Lighting Looks

Added to `LOOKS` inside `studio/engine_overlay/town-story-engine/bounce/render/sets.py` (while preserving all 24 prior looks including `kr_storm_night`, `kr_crimson_severance`, `kr_golden_dawn`, `anime_day`, `dusk`, `night`, `xmas_night`):

| Look Preset | Target Archetype(s) | Intent |
|---|---|---|
| `bright_blox_goopie` | `bright_blox_simulator` | High-key crisp daylight sky, saturated grass/props (`luma >= 115`) |
| `aura_monochrome_blackout` | `aura_academy_awakening` | Desaturated courtyard blackout spotlighting glowing eyes & cracks |
| `kiko_noir_lantern` | `noir_buddy_mystery` | Warm amber lantern practicals contrasting cool slate-blue shadows |
| `sunset_poetic_lake` | `poetic_sunset_drama` | Painterly golden-hour low sun, warm rim haze, reflective twilight |
| `urban_spark_night` | `urban_power_thriller` | Wet night asphalt, crisp moonlight rim, electric cyan/gold practicals |

### 4.2 `grade.py` — 3 New Color-Grading Presets

Added to `PRESETS` inside `studio/engine_overlay/town-story-engine/bounce/tools/grade.py` (`vivid` left 100% untouched):

- `bright_blox` — Punchy simulator brightness & saturation lift for `goopie.yt` daytime energy.
- `noir_cinema` — Tightened cool shadows + controlled warm amber midtones for `itskikoblox` / `venomx.blox`.
- `poetic_sunset` — Golden-hour highlight warmth + soft twilight shadow rolloff for `niko.xanimation`.

### 4.3 `transitions.py` — Color Drain & `1:1` Cinema Letterbox

Added to [`studio/townvid/shared/transitions.py`](../studio/townvid/shared/transitions.py):

- `apply_awakening_color_drain(...)` — Smoothly drains background saturation toward monochrome during silence-drop awakening beats while retaining saturated hero/VFX accent hues.
- `apply_cinema_letterbox(frames_dir, box_aspect=1.0)` — Centers an exact `1:1` cinema window inside `9:16` portrait frames for `poetic_sunset_drama` and `isekai_litrpg_builder`.

### 4.4 `master.py` — Safe-Zone Caption Styles

Added `CAPTION_STYLE` and `PROPER_NOUNS` config hooks in [`studio/townvid/shared/master.py`](../studio/townvid/shared/master.py) (default remains `"classic"` for full backward compatibility):

| `CAPTION_STYLE` | Inspired By | Visual Role |
|---|---|---|
| `classic` | Ep01–Ep26 flagship | Bold high-contrast keyword pop (`MarginV = 66` wide / `370` portrait) |
| `goopie_pop` | `goopie.yt`, `reorlxoxo` | Crisp bright simulator pop typography with color-coded numeric stakes |
| `kiko_cinema` | `itskikoblox`, `jaynonimation` | Clean cinematic yellow/white dialogue emphasis for multi-voice drama |
| `poetic_glow` | `niko.xanimation` | Soft atmospheric twilight glow tuned inside `1:1` lower margin |

### 4.5 `multi_voice.py` — 10-Role Voice Cast & TTS Sanitizer

[`studio/townvid/shared/multi_voice.py`](../studio/townvid/shared/multi_voice.py) removes manual voice tweaking across all 7 archetypes:

| Role Key | Kokoro (Local Free) | Edge TTS (Cloud Free) | ElevenLabs (Paid) | Lift |
|---|---|---|---|---:|
| `narrator_goopie` | `am_puck` (1.12) | `en-US-AndrewMultilingualNeural` (`+4Hz`, `+8%`) | `TX3LPaxmHKxFdv7VOQHJ` | 1.09 |
| `narrator_noir` | `am_adam` (1.02) | `en-US-ChristopherNeural` (`-4Hz`, `+0%`) | `pNInz6obpgDQGcFmaJgB` | 1.00 |
| `narrator_poetic` | `am_michael` (1.00) | `en-US-BrianNeural` (`-2Hz`, `+2%`) | `ErXwobaYiN019PkySvjV` | 1.00 |
| `hero_young` | `am_puck` (1.10) | `en-US-AndrewNeural` (`+2Hz`, `+6%`) | `TX3LPaxmHKxFdv7VOQHJ` | 1.08 |
| `rival_arrogant` | `am_fenrir` (1.08) | `en-US-EricNeural` (`+4Hz`, `+8%`) | `VR6AewLTigWG4xSOukaG` | 1.08 |
| `king_authority` | `bm_george` (0.96) | `en-GB-RyanNeural` (`-6Hz`, `-2%`) | `pqHfZKP75CvOlQylNhV4` | 0.97 |
| `buddy_gruff` | `am_onyx` (1.02) | `en-US-GuyNeural` (`-5Hz`, `+2%`) | `yoZ06aMxZJJ28mfd3POQ` | 0.99 |
| `elder_warm` | `af_bella` (0.98) | `en-US-AvaMultilingualNeural` (`-2Hz`, `+0%`) | `EXAVITQu4vr4xnSDxMaL` | 1.03 |
| `heroine` | `af_heart` (1.04) | `en-US-JennyNeural` (`+3Hz`, `+4%`) | `21m00Tcm4TlvDq8ikWAM` | 1.06 |
| `system_ai` | `af_nicole` (1.06) | `en-US-AriaNeural` (`+2Hz`, `+6%`) | `XB0fDUnXU5powFXDhCwa` | 1.05 |

Key built-in safeguards:
- `clean_say(text)` — Converts accidental ALL-CAPS words (`"ACHIEVED"` -> `"Achieved"`) so TTS never spells letters aloud, preserves acronyms (`SSS`, `SS`, `UI`, `AI`, `TV`, `OK`, `ID`, `VIP`, `DNA`, `DJ`, `FBI`), and expands `"3D"`, `"Lv. 2"`, `"$10B/$10M"`.
- `parse_script_spans(text, default_role=...)` — Splits narration, quoted `"..."` dialogue, and `[SYSTEM]` cues while auto-injecting `0.65–1.15 s` dramatic pauses before twist triggers (`Behind me,`, `Suddenly,`, `That's when I understood`, `Nothing happened.`, `Even the birds`, `[SYSTEM]`).
- `synthesize_spans(...)` — Walks provider fallback chain (`kokoro` -> `edge` -> `elevenlabs`), trims dead head/tail silence (`< -42 dBFS`), applies `_apply_lift()`, smooths 8 ms click-free fades, and writes a single sample-accurate WAV + timestamped span metadata JSON.

---

## 5. Runnable CLI & Workflow Examples

### Inspect All Archetypes & Build Beat Blueprint

```bash
# List all 7 presets
python townvid/shared/town_archetypes.py --list

# Generate a scaled beat timeline for a 120s Bright Blox Short
python townvid/shared/town_archetypes.py --blueprint bright_blox_simulator --duration 120

# Validate a draft script.txt before VO generation (exits 1 if warnings found)
python townvid/shared/town_archetypes.py \
  --validate townvid/episodes/027/script.txt \
  --archetype aura_academy_awakening \
  --duration 110
```

### Parse & Synthesize Multi-Voice Dialogue

```bash
# Inspect parsed narrator / dialogue / [SYSTEM] spans and auto twist pauses
python townvid/shared/multi_voice.py \
  --parse townvid/episodes/027/script.txt \
  --default-role narrator_noir

# Synthesize locally with Kokoro (free), or switch to --provider edge / elevenlabs
python townvid/shared/multi_voice.py \
  --parse townvid/episodes/027/script.txt \
  --default-role narrator_noir \
  --provider kokoro \
  --synth townvid/episodes/027/vo_raw.wav
```

### Configure `ep_config.py` for a New Reference-Grade Episode

```python
ARCHETYPE = "noir_buddy_mystery"
ASPECT = "9:16"
RENDER_FPS = 30
CAPTION_STYLE = "kiko_cinema"
GRADE_PRESET = "noir_cinema"
PROPER_NOUNS = {"Vex", "Archive", "Commander"}
# First word ALWAYS at 0.00s; insert >= 0.85s mute before betrayal standoff!
```

### Apply Color Drain or `1:1` Letterbox in Post

```python
from townvid.shared.transitions import apply_awakening_color_drain, apply_cinema_letterbox

# Aura Academy monochrome twist beat (frames 900..1080)
apply_awakening_color_drain(frames_dir="bounce/clips/ep27/frames", start_f=900, end_f=1080)

# Poetic Sunset / Isekai LitRPG centered 1:1 cinema crop inside 9:16
apply_cinema_letterbox(frames_dir="bounce/clips/ep28/frames", box_aspect=1.0)
```

---

## 6. Cross-References

- Autonomous 12-Gate Audit replacing manual Opus polishing: [`23_autonomous_opus_grade_polishing_protocol.md`](23_autonomous_opus_grade_polishing_protocol.md)
- Master Visual Guidelines Atlas (`21` assets): [`21_visual_guidelines_atlas.md`](21_visual_guidelines_atlas.md)
- R6 Kinematics & Bounce Physics Bible: [`19_r6_rig_and_bounce_physics_bible.md`](19_r6_rig_and_bounce_physics_bible.md)
- Voice & Audio Licensing Pipeline: [`12_voice_narration.md`](12_voice_narration.md), [`13_sfx_music_mix.md`](13_sfx_music_mix.md), and [`18_licensing.md`](18_licensing.md)

---

## 7. Creator-by-Creator Directing, Movement & Sound Playbook

Each creator family in the 23-video corpus solved a distinct retention problem. Use this translation table when authoring `plan.json` beats, camera rigs, and sound stems.

### 7.1 `goopie.yt` (10 Videos — Bright Simulator Economy Benchmark)

- **Hook Grammar**: Immediate visible absurdity inside 1.5 s (giant floating number, absurd vehicle/pet, OP Grandma) paired with first-person status deficit (*"Everyone gets X. I got 1."*).
- **Cut Discipline**: Median shot `0.93–2.37 s` (`21.2–46.3 cuts/min`). Never leave a narrator line on a single camera for > 2.4 s; alternate `medium` speaker -> `wide` crowd reaction -> `close` 3D counter punch-in.
- **Movement Signature**: High full-body kinetic comedy (`MAD = 7.83–11.49`), exaggerated jumps, arm-wave reactions, rapid montage sprints across 3 distinct tier locations.
- **Lighting & Palette**: Keep `luma_mean >= 118` and saturation `126–164` on daylight comedy beats (`bright_blox_goopie` + `bright_blox` grade). Reserve dark low-key `night` (`luma ~ 66`, `Dfu8zkytdKI`) strictly for heist or final cosmic twist acts where neon props pop.
- **Audio Fingerprint**: High-pitch bright storyteller (`F0 = 166–209 Hz`, median `192–207 Hz`, IQR `95–105 Hz` for expressive inflection), tight `-9.5` to `-10.6 dB` speech-over-music separation, crisp pop/coin/ding SFX punctuating every numeric jump.

### 7.2 `reorlxoxo` (45 s Hyper-Sprint Economy Variant)

- **When to Use**: Short promo/teaser episodes (`42–60 s`) testing a new premise or mechanic.
- **Specs**: `258.5 WPM`, `58.5 cuts/min`, `0.87 s` median shot, `5` cuts in the first `5 s`, zero pauses > `0.36 s`. Use `bright_blox_simulator` with `fast_variant_s = (42.0, 60.0)` and `goopie_pop` single-word kinetic captions.

### 7.3 `idlemerchantrng` & `tiktokstory421` & `voxelaura1` (Rank Ceremony & Color Drain)

- **Signature Visual Transition**: Before revealing the protagonist's hidden power (`62–78%` runtime), mute BGM for **`0.9–1.0 s`**, freeze background ambient motion, and trigger `apply_awakening_color_drain()` while shifting set lighting to `aura_monochrome_blackout`. Only the protagonist (and emissive cracks/eyes) stays saturated.
- **Contrast Pairing**: Pair an arrogant rival's bright gold `solar_pillar_blast` (`anime_day`) against 10 s of dead grey humiliation, then invert the screen contrast completely on awakening.
- **Fourth-Wall Bonus Format**: `idlemerchantrng_DhGCqd8pDxv` (`33.1 s`, `MAD = 21.22`, `44` words) proves behind-the-scenes meta skits between episodes work with pure physical comedy + 2.4 isolated SFX/10 s.

### 7.4 `itskikoblox` (Noir Buddy Mystery & Heist Cinema)

- **Why It Holds Retention Without Bright Colors**: Despite darker `luma = 73.5–80.6`, it runs **fast edit cadence (`33.9–45.9 cuts/min`, `1.13–1.47 s` shots)**, warm lantern highlights (`kiko_noir_lantern`), and **voiced multi-character dialogue** (`buddy_gruff` vs `narrator_noir` vs `king_authority`).
- **Sound Design Priority**: Highest micro-SFX density in the corpus (footsteps, chains, gears, paper rustles, breath, muffled knocks). Always pair dialogue pauses (`1.4–2.5 s`) with environmental foley rather than dead silence unless triggering the twist mute.
- **Foreground Framing Rule**: Place partial foreground silhouettes (wagon wheel spokes, iron cell bars, doorframe shoulder) across `15–25%` of frame width on investigation and stealth shots to create instant cinema depth on mobile screens.

### 7.5 `venomx.blox` (Urban Power-Inheritance Thriller)

- **Motion & Momentum**: `218.4 WPM` + `MAD = 16.85` (highest sustained story motion). Use lightning/dash transit beats (`power_line_transit`) with rapid camera tracking so exposition about conspiracies feels like a chase scene.
- **Color Storytelling**: Cool electric night (`urban_spark_night`) throughout escalation -> harsh orange dawn window wash (`dusk`) on the final betrayal overhead eavesdrop.

### 7.6 `niko.xanimation` & `crazy_towns` (Poetic Sunset & Folklore Drama)

- **Pacing Exception Rule**: Long shot holds (`4.2–5.2 s`, `9.3–16.0 cuts/min`) ONLY succeed when paired with:
  1. `1:1` centered letterbox framing (`apply_cinema_letterbox(box_aspect=1.0)`),
  2. Rich painterly horizon/water reflections (`sunset_poetic_lake` + `poetic_sunset` grade),
  3. Foreground grass/foliage depth framing, and
  4. A strict `1.15 s` silence drop before the asymmetric emotional twist.
- **Exact Numeric Motif**: Anchor poetic longing to a concrete counter (*"212 trades, 212 minutes"*) so the final empty-hand reversal lands with mathematical finality.

### 7.7 `jaynonimation` (Isekai LitRPG Town Builder)

- **Diegetic World UI Rule**: Place translucent RPG cards (`SKILL WINDOW`, `City Lv. 1 -> 2 -> 3`) **in world space beside the character**, never pasted flush across the subtitle safe zone.
- **Rhythmic Construction Montage**: Alternate rapid tactile sound verbs (*"Clack, clack, clack... Ding!"*) with wide time-lapse rising architecture shots so progression feels earned and hypnotic inside `99 s`.

---

## 8. Pre-Production Archetype Selection & Scene Authoring Checklist

### 8.1 Quick Decision Tree

```text
What is the video format and core emotional hook?
├─ 16:9 Long-Form Action Fantasy (5–10 min, Korean web-novel / sword sakuga)
│    └─ Use: kr_longform_sakuga (Ep26 v5 standard, 24fps, classic captions)
└─ 9:16 Vertical Short (45–175 s, 30fps)
     ├─ Funny absurd economy / leveling ladder / OP Grandma?
     │    └─ Use: bright_blox_simulator (goopie_pop, luma >= 75, single storyteller)
     ├─ Public rank stone / egg awakening + rival humiliation?
     │    └─ Use: aura_academy_awakening (color drain twist, kiko_cinema, multi-voice)
     ├─ Conspiracy, wanted poster, buddy heist, interrogation?
     │    └─ Use: noir_buddy_mystery (kiko_noir_lantern, 9.3 SFX/10s, multi-voice)
     ├─ Modern city superpowers, ticking deadline, underground lab?
     │    └─ Use: urban_power_thriller (urban_spark_night, 218 WPM, fast transit)
     ├─ Bittersweet golden-hour romance / folklore duality?
     │    └─ Use: poetic_sunset_drama (1:1 letterbox, poetic_glow, 1.15s pause)
     └─ Banished noble / worthless builder class / City Lv. progression?
          └─ Use: isekai_litrpg_builder (1:1 letterbox, 3D SKILL WINDOW, kiko_cinema)
```

### 8.2 Pre-Bake Script & Audio Sign-Off Checklist

- [ ] First spoken word starts at `0.00 s` (`9:16`) or immediately after `huss_cc_0..2` cold-open kata (`<= 0.95 s` for `kr_longform_sakuga`).
- [ ] `town_archetypes.py --validate script.txt --archetype <NAME>` exits `0` with zero warnings.
- [ ] Opening sentence (`<= 22` words) states the world rule + stakes + concrete number.
- [ ] Multi-voice archetypes include `>= 2` quoted `"..."` character dialogue lines with distinct `VOICE_CAST_PRESETS` roles and zero `[SYSTEM]` lip-flap.
- [ ] Twist cue has a pre-written silence drop (`0.50–1.15 s`) and matching `pre_twist_music_mute_s` fade-to-zero in `ep_config.py`.
- [ ] Every beat lists `>= 2` camera shots (or deliberate `1:1` painterly dolly/push-in for `poetic_sunset_drama` / `isekai_litrpg_builder`).
- [ ] Final frame echoes Beat 0 prop, pose, or exact counter (`#1,000,001` callback or shot-1 reveal) for seamless loop replay.
- [ ] All audio assets are CC0 / CC BY 4.0 credited (`18_licensing.md`); **never** use copyrighted TikTok viral audio clips.

