# 20. External References, Open-Source Repositories, Models & Asset Sources

> **Purpose:** Comprehensive, verified catalog of all upstream open-source repositories, voice/ASR AI models, external 3D CC0 asset packs, **50+ OpenGameArt CC0 music URLs**, Free Sounds Library / Kenney / BigSoundBank SFX, cloud GPU CLIs, and every module bundled inside **In This World Skill**—enabling any model or creator to reproduce or swap every tool cleanly.
> **Canonical Sources:** [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md), [`music_lib.py`](../studio/townvid/shared/music_lib.py), [`assets_sfx_LICENSES.md`](../studio/engine_overlay/town-story-engine/assets_sfx_LICENSES.md), and [`scripts/setup_studio.sh`](../scripts/setup_studio.sh).

---

## 1. Upstream GitHub Repositories, Engines & Cloud CLIs

| Resource / Tool | Verified Upstream URL / Reference | License | Role in `In This World Skill` |
|---|---|---|---|
| **Town Story Engine** *(Base Engine)* | https://github.com/CocajolaOffical/town-story-engine (pinned commit **`709befb`**) | **MIT License** | Cloned by `scripts/setup_studio.sh` into `$ITW_STUDIO/town-story-engine/` and overlaid with our v5 modules (`upstream_changes.diff`, `LICENSE.upstream-MIT`) |
| **Forma / `sculta`** *(Optional prop mesh gen)* | https://github.com/wrong-nebula/forma | **GNU GPL-3.0** | Optional external asset script for exporting `.glb` weapons into `assets/forma/` (**not vendored**; replaceable cleanly by pure Blender `.glb` exports) |
| **Blender `4.0.2` Headless Linux** | https://download.blender.org/release/Blender4.0/blender-4.0.2-linux-x64.tar.xz | **GNU GPL** | Downloaded automatically by `setup_studio.sh` (local) and `colab_blender.py` (Colab) to run `BLENDER_EEVEE` renders & `export_collide.py` |
| **`google-colab-cli`** | https://pypi.org/project/google-colab-cli/ (`uv tool install google-colab-cli`) | Open Source | Headless OAuth + persistent remote GPU shell used by [`colab_blender.py`](../studio/tools/colab_blender.py) |
| **`runpodctl` & RunPod API** | https://github.com/runpod/runpodctl / [`runpod_render.py`](../studio/townvid/tools/runpod_render.py) | Open Source | Optional paid RTX 4090 / A100 cloud GPU runner featuring GraphQL port lookup and `--max-usd` spend killswitch |
| **FFmpeg & ffprobe** | https://ffmpeg.org/ (`apt install ffmpeg`) | LGPL / GPL | Video encode (`libx264 High@L4.1`), Lanczos+unsharp upscale, `-14.0 LUFS` two-pass `loudnorm`, ASS subtitle burn-in |
| **GDrive CLI** (`gdrive`) | Connected VM plugin / CLI (`upload_folder_episode.py`) | Open Source | Automated upload of finished `.mp4`, `qa_*.jpg`, `contact_sheet.jpg`, `thumbnail.jpg`, and `qc_report.json` to Google Drive |

---

## 2. Narration Voice Models, Forced Aligners & Speech Repositories

### 2.1 Primary Ep26 GPU Voice Stack + Local CPU Alternatives (`$0`)

| Resource | Upstream Link | License | Purpose in Pipeline |
|---|---|---|---|
| **Chatterbox TTS 500M** *(Resemble AI — Ep26 Default)* | https://github.com/resemble-ai/chatterbox | **MIT License** | Zero-shot multi-role cloning on Colab T4 GPU (`colab_viral_voice.py`: Ep26 achieved **`0.972` mean ASR**) |
| **`edge-tts`** *(Reference Prompts)* | https://github.com/rany2/edge-tts | **GPL-3.0 / Free** | Synthesizes clean role seed WAVs (`AndrewMultilingualNeural -6Hz` hero, `Ava`, `Eric`, `Guy`, `Christopher`, `Jenny`) |
| **Faster-Whisper** (`large-v3` / GPU) | https://github.com/SYSTRAN/faster-whisper | **MIT License** | Runs inside TTS retry loop (`<= 4` seeds until similarity `>= 0.90`, `System >= 0.96`) catching garbled tokens |
| **PocketSphinx** | https://github.com/cmusphinx/pocketsphinx | **BSD-like** | Produces exact forced word boundaries (`timings.json`) synced 1-to-1 with `script.txt` |
| **Kokoro-82M** & `kokoro` | https://huggingface.co/hexgrad/Kokoro-82M / https://github.com/hexgrad/kokoro | **Apache 2.0** | Fast offline CPU fallback (`kokoro_voice.py --voice bm_lewis`, `~20 s/ep`) |
| **Qwen3-TTS** / **F5-TTS** / **WhisperX** | https://huggingface.co/collections/Qwen/qwen3-tts-67930799a1b66c5f7b0a5e96 / https://github.com/SWivid/F5-TTS | Apache 2.0 / MIT / BSD | Alternate expressive TTS cloning and wav2vec2 alignment models |

### 2.2 Paid Hosted Voice APIs (Optional Drop-In Swap)

- **ElevenLabs API:** https://elevenlabs.io/ (`$ELEVENLABS_API_KEY`) — drop-in narrator replacement when paired with forced word alignment -> `timings.json`.
- **OpenAI TTS (`gpt-4o-mini-tts`) / Azure Neural:** https://platform.openai.com/docs/guides/text-to-speech (`$OPENAI_API_KEY`).

---

## 3. R6 Animation, Physics & External 3D CC0 Asset Kits

| Asset / Reference | Upstream Link | License | What It Supplies |
|---|---|---|---|
| **Roblox R6 & `Motor6D.Transform` Spec** | https://create.roblox.com/docs/characters/appearance | Reference Spec | `1` stud scale, 6-part rig offsets (`PARTS`), and `CFrame.Angles(raise, twist, swing)` → Blender `"XZY"` mapping ([`19_r6_rig_and_bounce_physics_bible.md`](./19_r6_rig_and_bounce_physics_bible.md)) |
| **Roblox Accessory Catalog (Donors)** | https://www.roblox.com/catalog | Catalog geometry | Source donor hair/hat/horn/visor geometry assembled & UV-recolored via [`build_kr_avatars.py`](../studio/townvid/shared/build_kr_avatars.py) (`15` verified IDs) |
| **Kenney 3D & Audio Kits** | https://kenney.nl/assets | **CC0 1.0 Universal** | Castle Kit, Holiday Kit (placed in `assets/fantasy_cc0/`), plus Impact Sounds, RPG Audio & Interface Sounds |
| **KayKit 3D Packs** *(Kay Lousberg)* | https://kaylousberg.itch.io | **CC0 1.0 Universal** | Dungeon, Medieval Builder, Forest Nature, Halloween, Adventurers & Skeletons architecture/prop packs |

---

## 4. Complete CC0 Music Library (`music_lib.py` — 50+ Verified OpenGameArt.org Tracks)

Every URL below is verified **CC0 1.0 Universal (`publicdomain/zero/1.0`)** on OpenGameArt.org and stored under `~/music_cc0/`.

### 4.1 Long-Form Action & Magical Anime Pack (`~/music_cc0/action_magic/` — Used in Ep26)

| Key | Track Title | Author | Verified OpenGameArt URL |
|---|---|---|---|
| `m_pursuit` | Determined Pursuit (epic orchestra loop) | Tozan | https://opengameart.org/content/determined-pursuit-epic-orchestra-loop |
| `m_orch_battle` | QaziJamJam (orchestral battle theme) | looneybits | https://opengameart.org/content/qazijamjam-orchestral-battle-theme |
| `m_battle_b` | Battle Theme B for RPG | cynicmusic | https://opengameart.org/content/battle-theme-b-for-rpg |
| `m_rising_moon` | Fantasy: Rising Moon | kicknbrit | https://opengameart.org/content/fantasy-rising-moon |
| `m_magic_town` | Magic Town | 53jxrl | https://opengameart.org/content/magic-town |
| `m_evil_approach` | Evil Approach | TheBlackSword | https://opengameart.org/content/evil-approach |
| `m_ghosts_heroes` | Ghosts & Heroes | odigoalves | https://opengameart.org/content/ghosts-heroes |
| `m_heavy_dungeon` | Heavy Dungeon | OpenGameArt CC0 Author | https://opengameart.org/content/heavy-dungeon |
| `m_the_rush` | The Rush | tebruno99 | https://opengameart.org/content/the-rush |
| `m_symph_metal` | Boss Battle #2 [Symphonic Metal] | AntumDeluge | https://opengameart.org/content/boss-battle-2-symphonic-metal |

### 4.2 Core Combat, Drama & Town Exploration (`~/music_cc0/`)

| Key | Track Title | Author | Verified OpenGameArt URL |
|---|---|---|---|
| `c_battleA` | Battle Theme A | cynicmusic | https://opengameart.org/content/battle-theme-a |
| `c_epicboss` | Boss Battle Music | Juhani Junkala (subspaceaudio) | https://opengameart.org/content/boss-battle-music |
| `c_cleyton` | Boss Battle Theme | cleytonkauffman | https://opengameart.org/content/boss-battle-theme |
| `c_fight` | Fast fight / battle music | bonsaiheldin | https://opengameart.org/content/fast-fight-battle-music |
| `c_storm` | Eye of the Storm | joth | https://opengameart.org/content/eye-of-the-storm |
| `d_tragic` | Tragic ambient main menu | haeldb | https://opengameart.org/content/tragic-ambient-main-menu |
| `d_bleed` | Bleeding out | haeldb | https://opengameart.org/content/bleeding-out |
| `d_next` | Next to You | joth | https://opengameart.org/content/next-to-you |
| `d_snow` | Snowfall | kistol | https://opengameart.org/content/snowfall |
| `d_breves` | Breves dies hominis | ceninan | https://opengameart.org/content/breves-dies-hominis |
| `s_town` | Town Theme RPG | cynicmusic | https://opengameart.org/content/town-theme-rpg |
| `s_bossa` | Bossa Nova | joth | https://opengameart.org/content/bossa-nova |
| `s_field` | The Field Of Dreams | pauliuw | https://opengameart.org/content/the-field-of-dreams |
| `s_menu` | Menu Music | mrpoly | https://opengameart.org/content/menu-music |
| `s_lofi` | Chill lofi inspired | omfgdude | https://opengameart.org/content/chill-lofi-inspired |
| `s_stage1` | Chiptune Adventures - 1. Stage 1 | Juhani Junkala (subspaceaudio) | https://opengameart.org/content/4-chiptunes-adventure |
| `s_stage2` | Chiptune Adventures - 2. Stage 2 | Juhani Junkala (subspaceaudio) | https://opengameart.org/content/4-chiptunes-adventure |
| `s_grass` | JRPG Pack 1 Exploration - Grasslands | Juhani Junkala (subspaceaudio) | https://opengameart.org/content/jrpg-pack-1-exploration |
| `s_island` | JRPG Pack 1 Exploration - Tropical Island | Juhani Junkala (subspaceaudio) | https://opengameart.org/content/jrpg-pack-1-exploration |

### 4.3 Yearning Romance Pack (`~/music_cc0/romance/`)

| Key | Track Title | Author | Verified OpenGameArt URL |
|---|---|---|---|
| `r_serenade` | Serenade Guitar | Pro Sensory | https://opengameart.org/content/serenade-guitar |
| `r_schoolday` | School day / Rain / Sun / Loop | KiluaBoy | https://opengameart.org/content/school-day-rain-sun-loop |
| `r_forgetmenot` | Forget Me Not | Kistol | https://opengameart.org/content/forget-me-not |
| `r_daisy` | Daisy | Kistol | https://opengameart.org/content/daisy |
| `r_sunset_walk` | Sunset Walk / Ambient / Quiet / Sweet / Loop | KiluaBoy | https://opengameart.org/content/sunset-walk-ambient-quiet-sweet-loop |
| `r_regret` | Regret - Short Emotional Piano | Wolfgang_ | https://opengameart.org/content/regret-short-emotional-piano |
| `r_moonlit` | Moonlit Lullaby for the Lost | Tsorthan Grove | https://opengameart.org/content/moonlit-lullaby-for-the-lost |
| `r_emo101` | Piano Emotional 101 | Tozan | https://opengameart.org/content/piano-emotional-101 |
| `r_sad_ballade` | Sad ballade | ShggothSlave | https://opengameart.org/content/sad-ballade |
| `r_what_is_left` | Sad Scene Music (What is Left) | SeKa | https://opengameart.org/content/sad-scene-music-what-is-left |
| `r_rain_tears` | A rain of tears in the soul | ShggothSlave | https://opengameart.org/content/a-rain-of-tears-in-the-soul |
| `r_just_you_me` | Just you and me Guitar | Pro Sensory | https://opengameart.org/content/just-you-and-me-guitar |
| `r_first_light` | First Light Particles - Atmospheric Piano | Yoiyami | https://opengameart.org/content/first-light-particles-%E2%80%93-cc0-atmospheric-pianoambient-track |
| `r_promise` | Promise | hothxcc | https://opengameart.org/content/promise |
| `r_together` | Together | hothxcc | https://opengameart.org/content/together |
| `r_at_home` | At Home - Orchestral | Wolfgang_ | https://opengameart.org/content/at-home-orchestral |

### 4.4 Winter & Holiday Pack (`~/music_cc0/christmas/`)

| Key | Track Title | Author | Verified OpenGameArt URL |
|---|---|---|---|
| `x_snowglobe` | Snow Globe | Bobjt | https://opengameart.org/content/snow-globe |
| `x_cheerful` | Cheerful Christmas Time | Tarush Singhal | https://opengameart.org/content/cheerful-christmas-time |
| `x_early_xmas` | Merry Early Christmas | Pro Sensory | https://opengameart.org/content/merry-early-christmas |
| `x_xmas_guitar` | Christmas Special 4 (Guitar) | Pro Sensory | https://opengameart.org/content/christmas-special-4-guitar |
| `x_jingle` | Jingle Bells | ChristmasSongs | https://opengameart.org/content/jingle-bells |
| `x_village_snow` | Village of Snow | zesona | https://opengameart.org/content/village-of-snow |
| `x_ice_bells` | Ice Shine Bells | hc | https://opengameart.org/content/ice-shine-bells |
| `x_chilly_bells` | Chilly Bells | Pro Sensory | https://opengameart.org/content/chilly-bells |
| `x_fireplace_gtr` | Calm fireplace guitar song | ShggothSlave | https://opengameart.org/content/calm-fireplace-guitar-song |
| `x_dec_fest` | December Festival | Pro Sensory | https://opengameart.org/content/december-festival |
| `x_winter_loop` | Short Loop: winter theme | yd | https://opengameart.org/content/short-loop-winter-theme |
| `x_first_snow` | First Snow | Tsorthan Grove | https://opengameart.org/content/first-snow-1 |
| `x_long_winter_home` | A Long Winter at Home (Classical) | FAINOD | https://opengameart.org/content/a-long-winter-at-home-classical-fainod |
| `x_winter_court` | winter courtyard | Bobjt | https://opengameart.org/content/winter-courtyard |
| `x_sleep_snow` | Sleep & Snow | Tsorthan Grove | https://opengameart.org/content/sleep-snow |
| `x_goodbye_lullaby` | Goodbye Lullaby - Day 4 | Zane Little Music | https://opengameart.org/content/goodbye-lullaby-day-4 |
| `x_slow_piano` | Slow Piano Intermission | Spring Spring | https://opengameart.org/content/slow-piano-intermission |
| `x_frost_winter` | Frost in the Northern Winter | The Oracle | https://opengameart.org/content/frost-in-the-northern-winter |
| `x_love_song` | Love Song [instrumental] | nene | https://opengameart.org/content/love-song-instrumental |
| `x_happy_lullaby` | Happy Lullaby (song17) | cynicmusic | https://opengameart.org/content/happy-lullaby-song17 |

---

## 5. Sound Effects & Procedural Audio Sources

| Asset / Tool | Verified Link / Module | License | Details |
|---|---|---|---|
| **Free Sounds Library — "Huss Huss Huss"** (`huss_cc_0..2`, `huss_cc_3x`) | https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/ | **CC BY 4.0** | Sliced & filtered via [`huss_cut.py`](../studio/colab/huss_cut.py); mandatory description attribution in `music_credits.md` |
| **BigSoundBank Foley** (`bodyfall_*`, `whoosh_*`, `bird_*`, `amb_*`) | https://bigsoundbank.com/ (Joseph Sardin) | **Royalty-Free** | Commercial use OK in mixes; never redistribute standalone raw files |
| **Kenney Foley** (`step_*`, `hit_*`, `punch*`, `metal*`, `ui_*`) | https://kenney.nl/assets | **CC0 1.0** | Public domain foley impacts |
| **Procedural Synth Engine** | [`build_kr_sfx.py`](../studio/townvid/shared/build_kr_sfx.py) | **MIT** | Generates `17+` combat/system WAVs + `4` `14 s` stereo weather beds cleanly offline |

---

## 6. Complete Repository Code Inventory

| Directory | Contents & Scripts |
|---|---|
| `scripts/` | [`setup_studio.sh`](../scripts/setup_studio.sh), [`check_env.py`](../scripts/check_env.py) |
| `templates/` | [`ep_config.py`](../templates/ep_config.py), [`build_epNNN.py`](../templates/build_epNNN.py), [`script_template.md`](../templates/script_template.md) |
| `studio/townvid/shared/` | `planlib.py`, `fxkit.py`, `audit_ep26.py`, `colab_viral_voice.py`, `colab_alive_voice.py`, `kokoro_voice.py`, `kr_human_voice.py`, `build_kr_avatars.py`, `build_forma_kr_novel.py`, `build_kr_sfx.py`, `music_lib.py`, `music_bed.py`, `stereo_mix.py`, `transitions.py`, `cpu_render.py`, `master.py`, `smoke_ep26_v2.py`, `zip_episode.py`, `upload_folder_episode.py` |
| `studio/colab/` | `make_episode_scripts.py`, `prebake.py`, `upload_assets.py`, `colab_setup_start.py`, `ep26_v5_daemon.py`, `pull_colab_ep26_v5.py`, `loops.sh`, `shotcheck_all.py`, `shot_tuner.py`, `looks_v5.py`, `colab_looktest.py`, `colab_patch_looks.py`, `colab_pass2.py`, `colab_proof.py`, `pregrade.py`, `huss_cut.py` |
| `studio/tools/` & `studio/townvid/tools/` | `colab_blender.py`, `runpod_engine.py`, `runpod_render.py` |
| `studio/engine_overlay/town-story-engine/` | `bounce/core/{anim,propinfo,picture_words.json}`, `bounce/camera/shots.py`, `bounce/moves/{r6_alive,sakuga_combat,lip_sync,crowd}.py`, `bounce/render/{sets,blender_render,blender_vfx,proplib,creatures,world_vista}.py`, `bounce/render/setlib/*`, `bounce/tools/{plan_story,shot_check,export_collide,grade,vo_prep,foley,picture_check}.py`, `rbx/outfit.py`, `tools/build_expressive_faces.py` |
| `examples/` & `assets/guidelines/` | [`ep26_one_million_mortal_swings`](../examples/ep26_one_million_mortal_swings/README.md) + `20` curated `.jpg` reference boards & proof stills |

---

## 7. How `scripts/setup_studio.sh` Wires Upstream + Overlay Cleanly

When bootstrapping a fresh workstation or remote VM, `bash scripts/setup_studio.sh [--with-colab]` creates the directory layout without polluting this Git repo with megabytes of binaries:

```text
$ITW_STUDIO/                          (default: $HOME/itw-studio)
├── .venv/                            Python 3.12 virtualenv (numpy, scipy, opencv, Pillow, faster-whisper, kokoro-onnx, pocketsphinx)
├── blender-4.0.2-linux-x64/          Official Blender 4.0.2 headless Linux tarball (BLENDER_BIN)
├── fonts/                            Montserrat-ExtraBold.ttf (required by master.py ASS styling & build_thumbnail)
├── town-story-engine/                Shallow clone of CocajolaOffical/town-story-engine @ 709befb + studio/engine_overlay/ synced in
│   └── bounce/{core,moves,camera,render,tools,clips}/
└── townvid/                          Overlay link/copy of studio/townvid/{shared,tools,episodes}
```

### Checking Installation Integrity (`scripts/check_env.py`)

Run `check_env.py` right after `setup_studio.sh`:
- Confirms `python`, `ffmpeg`, `ffprobe`, OpenCV (`cv2`), `numpy`, `scipy`, `PIL`, `BLENDER_BIN` version `4.0.2`, and `Montserrat-ExtraBold.ttf` availability.
- Verifies clean isolation between MIT overlay code and optional external binaries (`blender`, `forma`/`sculta`, `kokoro-onnx` weights).

---

## 8. Starter Templates Contract (`templates/`)

| Template File | Key Symbols & Contract Required for New Episodes |
|---|---|
| **[`script_template.md`](../templates/script_template.md)** | `64` single-sentence numbered beats across Acts 1–6 (`01..64`), `[set_plaza]`/`[set_bridge]`/`[set_sanctum]` tags, visible verb in every beat, Beat `01` opens `"Huss! Huss! Huss! In this world..."`, Beat `64` callbacks to loop |
| **[`ep_config.py`](../templates/ep_config.py)** | Defines `CLIP`, `TITLE`, `SLUG`, `MIN_DURATION` (`330.0`), `VOICE_ACTS`, `GOLD_WORDS`/`GREEN_WORDS`/`RED_WORDS`, `HUD_COUNTERS` (`<= 17` 4-tuples), `EXTRA_SFX` (with negative pre-lap offsets), `QA` (`6` stills), `THUMB`, `MUSIC_DB` (`9.0`), `MUSIC` (`music_longform()`), `VOICE_CREDIT` |
| **[`build_epNNN.py`](../templates/build_epNNN.py)** | Loads `timings.json` word bounds, merges `shot_fix_v5.json` (`_apply_shot_fix`), configures `plan_story` beats using `planlib` shots + `FX.bvfx_*` VFX + `sakuga_combat` verbs + `r6_alive = True` |

---

## 9. Act-to-CC0 Track Mood Pairing Cheat Sheet (`~/music_cc0/`)

Pick keys directly from [`music_lib.py`](../studio/townvid/shared/music_lib.py) (`action_magic/`, core, `romance/`, or `christmas/` packs) matching your 6-Act pacing:

| Narrative Emotional Beat | Recommended CC0 Keys (`music_lib.py`) | Recommended Gain & `silence_drop` |
|---|---|---|
| **Cold Open Training / Kata** | `m_pursuit`, `c_storm` | `gain_db = 0.0`, `cold_open_drop=["in","this","world"]` |
| **Citadel / Guild Exhibition** | `m_magic_town`, `s_town`, `m_ghosts_heroes` | `gain_db = -1.5 .. +0.5`, `xfade = 1.2` |
| **Red Rift & Betrayal Escalation** | `m_evil_approach`, `m_heavy_dungeon` | `silence_drop = 0.45` before betrayal reveal |
| **Hero Ally Bandage / Quiet Tears** | `r_what_is_left`, `d_bleed`, `r_first_light` | `gain_db = -1.5`, `xfade = 1.4` |
| **#1,000,000 Sovereign Awakening** | `m_the_rush` | `silence_drop = 0.65`, `gain_db = +1.0` |
| **Myth-Rank Final Duel Climax** | `m_orch_battle`, `m_symph_metal`, `c_epicboss` | `gain_db = +1.8`, tight `xfade = 0.4` |
| **Dawn Reunion & Loop Callback** | `m_rising_moon`, `s_field`, `r_together` | `gain_db = -0.5`, smooth `xfade = 1.6` |

→ Next: inspect every visual sheet side-by-side inside [`21_visual_guidelines_atlas.md`](./21_visual_guidelines_atlas.md).

