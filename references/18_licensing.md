# 18 — Licensing, IP Hygiene & Attribution Templates

Every script, 3D kit, voice model, music track, and sound effect in this workflow uses **clear open-source or permissive media licenses**. Follow these rules strictly to avoid copyright strikes or demonetization.

---

## 1. Software & Code Licenses

| Component | License | Location / Notes |
|---|---|---|
| **In This World Skill** (our templates, docs, shared scripts, studio overlay code) | **MIT License** | Repository root [`LICENSE`](../LICENSE) |
| **Town Story Engine** (`CocajolaOffical/town-story-engine` @ `709befb`) | **MIT License** | Upstream license preserved in `studio/engine_overlay/town-story-engine/LICENSE.upstream-MIT` |
| **Blender 4.0.2** | **GNU GPL** | Downloaded externally by `setup_studio.sh` as a standalone binary; not vendored |
| **Forma / `sculta`** (`wrong-nebula/forma`) | **GPL-3.0** | **Optional external tool — NOT vendored in this repo.** Only its generated `.glb` mesh outputs (`assets/forma/*.glb`) are loaded by `proplib.py`, or you can model `.glb` props directly in Blender |
| **Chatterbox 500M** (Resemble AI) | **MIT License** | Open-weights commercial-friendly TTS model |
| **Kokoro-82M** (`kokoro-onnx`) | **Apache-2.0** | Open-weights local CPU TTS option |
| **XTTS-v2** *(if chosen manually)* | **CPML (Non-Commercial)** | Only use on non-commercial tests unless separately licensed by Coqui |

---

## 2. 3D Kits, Music & Sound Effects (Strict Attribution Rules)

| Asset Category | Source | License | Rule |
|---|---|---|---|
| **Roblox-Style Castle / Holiday Kits** | Kenney (`kenney.nl`) | **CC0 1.0 Public Domain** | Free commercial use, no credit legally required (keep in credits for transparency) |
| **Dungeon / Medieval / Adventurers / Skeletons / Nature Kits** | KayKit by Kay Lousberg (`kaylousberg.itch.io`) | **CC0 1.0 Public Domain** | Keep clean download links |
| **Background Score (`~/music_cc0/`)** | OpenGameArt.org (catalogue in `studio/townvid/shared/music_lib.py`) | **CC0 1.0 Universal** | **Verify every track page's license field reads `CC0` before adding** |
| **Kenney SFX** (`step_*`, `hit_*`, `punch*`, `metal*`, `ui_*`) | Kenney (`kenney.nl`) | **CC0 1.0 Public Domain** | Bundled list in `assets_sfx_LICENSES.md` |
| **BigSoundBank Foley** (`bodyfall_*`, `whoosh_*`, `bird_*`, `bus_pass`, `amb_*`) | BigSoundBank (Joseph Sardin) | **Royalty-Free Commercial** | Free to bake into videos; **do not redistribute raw SFX files** |
| **Procedural Action / System SFX** (`build_kr_sfx.py`) | Original synthesis | **MIT / CC0** | No third-party samples |
| **`"Huss Huss Huss Sound Effect"`** (`huss_cc_0..2.wav`, `huss_cc_3x.wav`) | Free Sounds Library (`https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/`) | **CC BY 4.0** *(Attribution Required!)* | Sliced/high-passed via `studio/colab/huss_cut.py`. **MUST be attributed in `music_credits.md` and every published video description** |

---

## 3. Banned Audio Sources (Never Use)

1. **DO NOT use the original creator-owned TikTok `"huss huss huss"` audio clip** — copyright ownership belongs to its original creator/brand. Only use the CC BY 4.0 Free Sounds Library recording (credited below) or pure original synthesis.
2. **DO NOT use commercial anime OSTs, game soundtracks (non-CC0), or trending commercial music** — Content ID will claim or block the video.
3. **DO NOT use `upload_folder_episode.py`'s legacy bullet as-is without verifying `music_credits.md`**: if an episode uses `huss_cc_*`, confirm the uploaded `music_credits.md` states the CC BY 4.0 Free Sounds Library credit accurately.

---

## 4. Copy-Pasteable YouTube Description Credit Block

Include this attribution block in every episode's YouTube description and `music_credits.md`:

```text
Sound Effects & Audio Credits:
- "Huss Huss Huss Sound Effect" by Free Sounds Library (https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/)
  Licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
  Modifications: Sliced triple burst into single impacts, 380 Hz high-pass filter, and envelope noise gate.
- Music: OpenGameArt.org CC0 1.0 Public Domain tracks (full track & author list in episode music_credits.md).
- Voice: Chatterbox 500M (MIT License).
```
