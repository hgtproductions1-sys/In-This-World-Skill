# 13 — Huss SFX, Procedural Foley, 9-Phase Music & Loudness Mix

Audio gives 24 fps Blender renders theatrical punch. Ep26 v5 masters **324 SFX events**, **8 weather ambience beds**, and **9 phrase-anchored music phases** into `-14.0 LUFS` / `-1.8 dBFS`.

---

## 1. The `< 1.0 s` Cold-Open `"Huss! Huss! Huss!"` Hook

Do NOT synthesize "huss" with TTS, and NEVER extract copyright-restricted TikTok viral audio.

1. Download `"Huss Huss Huss Sound Effect"` from [Free Sounds Library](https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/) (**CC BY 4.0**, attribution required).
2. Slice the recording with `studio/colab/huss_cut.py`:
   ```bash
   cd "$ITW_STUDIO"
   .venv/bin/python colab/huss_cut.py /path/to/huss_source.wav
   ```
   This applies a `380 Hz` 4th-order high-pass filter + soft envelope noise gate and outputs `town-story-engine/assets/sfx/huss_cc_0.wav`, `huss_cc_1.wav`, `huss_cc_2.wav`, and `huss_cc_3x.wav`.
3. In Beat `0`:
   - `colab_viral_voice.py` places the 3 bursts at **`0.07 s / 0.30 s / 0.53 s`**, landing **before** `"In"` at `0.885 s`.
   - `build_ep26.py` triggers `huss_kata` with `strike_times=["w0", "w1", "w2"]` and `sfx="huss_blade_shear"`.
   - `ep_config.py` fires `trailer_braaam_hit` right at `["in", "this", "world"]` (`offset=-0.02`) and drops the cold-open rush music cleanly (`cold_open_drop=["in", "this", "world"]`).

---

## 2. Three Layers of Sound Effects

1. **Engine & Transition Foley (`foley.py` + `transitions.py` → `sfx.json` & `amb.json`)**:
   - Footsteps (`step_*`), punches/impacts, dust skids, slash wipes (`whoosh_0`/`whoosh_1`), Sakuga flashes, and spatial set weather beds (`storm_rain`, `crimson_tempest`, `abyss_ash`, `golden_dawn`) generated automatically during `cpu_render.py --join-only`.
2. **Procedural Action & Korean `[SYSTEM]` SFX (`build_kr_sfx.py`)**:
   - Builds copyright-free WAVs under `town-story-engine/assets/sfx/`:
     - `kr_system_open`, `kr_system_error`, `kr_sovereign_awaken`, `rune_chime`
     - `trailer_braaam_hit`, `tension_riser_cut`, `heartbeat_double`, `barrier_shatter`
     - `solar_pillar_blast`, `calamity_beam_roar`, `heaven_sever_cleave`, `earth_crater_slam`, `heavy_iron_clash`, `storm_thunder_crack`, `huss_blade_shear`, `huss_strike`, `huss_heavy`
     - Weather ambience WAVs (`amb_kr_storm_rain`, `amb_kr_crimson_rift`, `amb_kr_monarch_sanctum`, `amb_kr_golden_dawn`).
3. **Phrase-Locked Story Cues (`EXTRA_SFX` in `ep_config.py`)**:
   - Format: `(phrase_tokens, sfx_name, gain)` or `(phrase_tokens, sfx_name, gain, offset_sec)`.
   - **Pro Technique — Negative-Offset Tension Risers**: Schedule `tension_riser_cut` at `-1.33 s` and `heartbeat_double` at `-0.68 s` relative to major twist phrases (`["one", "millionth", "mortal", "swing"]`, `["crimson", "lightning", "split"]`, `["sixteen", "orbiting", "blades"]`) so the riser crests into brief silence right before the drop!

---

## 3. Phrase-Anchored 9-Phase CC0 Music (`music_lib.py`, `music_bed.py`)

`music_longform(sections, cold_open_drop=...)` in `studio/townvid/shared/music_lib.py` builds a continuous multi-act score from CC0 OpenGameArt tracks (`~/music_cc0/`):

| Phase | Mood / Role | Ep26 Track Key (`Author`) | Transition Mode |
|---|---|---|---|
| 1 (`hook`) | Cold-open adrenaline | `m_the_rush` (`tebruno99`) | `cold_open_drop` slam |
| 2 (`world`) | Citadel assembly | `m_rising_moon` (`kicknbrit`) | `xfade: 1.2` |
| 3 (`trial`) | SSS-Rank showcase | `m_orch_battle` (`looneybits`) | `xfade: 0.45` |
| 4 (`ally`) | Tender bandaged hands | `r_first_light` (`Yoiyami`) | `xfade: 1.5` |
| 5 (`crisis`) | Gate break & Severance | `m_evil_approach` (`TheBlackSword`) | `silence_drop: 0.55` |
| 6 (`low`) | Shattered shield resolve | `r_rain_tears` (`ShggothSlave`) | `xfade: 1.3` |
| 7 (`awaken`) | Swing #1,000,000 Sovereign | `m_pursuit` (`Tozan`) | `silence_drop: 0.70` |
| 8 (`climax`) | 16-Sword Ultimate Finale | `m_symph_metal` (`AntumDeluge`) | `silence_drop: 0.60` |
| 9 (`dawn`) | Golden sunrise resolution | `r_at_home` (`Wolfgang_`) | `xfade: 1.6` |

- Always tag `at` with clean 3–4 word lowercase lists matching `timings.json`.
- Paid alternatives (Epidemic Sound, Artlist) work seamlessly by putting local downloaded `.wav`/`.mp3` paths in `music_lib.TRACKS` and logging license IDs in `music_credits.md`.

---

## 4. Stereo Mix & Two-Pass EBU R128 Mastering

`master.py` invokes `music_bed.py` + `stereo_mix.py` (with `MUSIC_DB=9.0` ducking under narration), then applies dynamic smoothing and two-pass loudnorm in `ffmpeg`:
- Compressor (`threshold=-18dB:ratio=2.8:attack=6:release=90`)
- Linear two-pass `loudnorm=I=-14.0:TP=-1.8:LRA=9` + `alimiter=limit=0.83` → `48 kHz` stereo `audio_master.wav`.
- Final gate in `measure_qc`: `-15.5 <= LUFS <= -12.5` (target **`-14.0`**) and `true_peak_dbfs <= -0.8` (target **`<= -1.0 dBFS`**).
