# Reference Example — Episode 26: *One Million Mortal Swings* (v5 Final)

Episode 26 is the **locked production benchmark** from which `SKILL.md` and all `22` manuals in `references/` were derived. Every number below comes from the verified v5 release (`all_gates_passed: true`).

---

## 1. Delivered Output & Measured Numbers

| Metric | Ep26 v5 Measured Value |
|---|---|
| Video Stream | `1920x1080` (`16:9`), `24/1 fps`, H.264 High@L4.1 `yuv420p` |
| Duration / Frames / Size | `467.25 s` (`7m 47s`), `11,214` frames, `758.34 MB` |
| Audio Mastering | AAC `320 kbps`, **`-14.0 LUFS`**, **`-1.8 dBFS`** true peak, **`0`** black frames |
| Script & Voice | `64` beats, `1,356` words, Chatterbox 500M GPU + faster-whisper ASR mean **`0.972`** |
| Cold Open Hook | CC BY 4.0 `"Huss! Huss! Huss!"` hits at `0.07s / 0.30s / 0.53s` before `"In"` (`0.885s`) |
| Pre-Render Audit (`audit_ep26.py`) | Motion `747/747` (`100%`), fight facing/standoff/spectators **`0`** errs, lip `29` beats **`0`** errs, VFX `156` **`0`** errs, `16` slow-mo `drift_errs=[]` |
| Camera Shot Check (`shotcheck_all.py`) | `BLOCK 0`, `SETBLOCK 0`, `CLUTTER 0`, `CHECKFAIL 0` |
| Post & Mixing | `32` post transitions + `813` bullet-optic frames, `324` SFX events, `8` ambience beds, `9` CC0 music phases, `550` ASS subtitle chunks, `17` HUD counters |

---

## 2. Source Files in This Repository

- **Episode Plan & Config**:
  - [`../../studio/townvid/episodes/026/script.md`](../../studio/townvid/episodes/026/script.md) — 64-beat script with `[set_name]` tags
  - [`../../studio/townvid/episodes/026/script.txt`](../../studio/townvid/episodes/026/script.txt) — Token-frozen input for voice generation & alignment
  - [`../../studio/townvid/episodes/026/build_ep26.py`](../../studio/townvid/episodes/026/build_ep26.py) — Full 2,456-line staging, motion, VFX, camera, and slow-mo plan builder
  - [`../../studio/townvid/episodes/026/ep_config.py`](../../studio/townvid/episodes/026/ep_config.py) — Keyword colors, 17 HUD counters, EXTRA_SFX, 6 QA stills, THUMB anchor, 9-phase music
  - [`../../studio/townvid/episodes/026/shot_fix_v5.json`](../../studio/townvid/episodes/026/shot_fix_v5.json) — Post-motion overrides tuned by `shot_tuner.py`
  - [`../../studio/townvid/episodes/026/music_credits.md`](../../studio/townvid/episodes/026/music_credits.md) — Verified CC0 music + CC BY 4.0 huss credits
  - [`../../studio/townvid/episodes/026/FUTURE_GUIDELINE_SPEC.md`](../../studio/townvid/episodes/026/FUTURE_GUIDELINE_SPEC.md) — v4 & v5 engineering changelog
- **GPU Render Helpers (Templates for `make_episode_scripts.py`)**:
  - [`../../studio/colab/`](../../studio/colab/) — `prebake.py`, `upload_assets.py`, `colab_setup_start.py`, `ep26_v5_daemon.py`, `pull_colab_ep26_v5.py`, `pregrade.py`, `loops.sh`, `shot_tuner.py`, `shotcheck_all.py`, `colab_pass2.py`, `looks_v5.py`, `huss_cut.py`, `make_episode_scripts.py`

---

## 3. Visual QA & Guideline Proof Boards

| Thumbnail & Contact Sheet | Fight Facing & Cinematography | Readability Lift (v4 → v5) |
|---|---|---|
| ![Ep26 Thumbnail](../../assets/guidelines/ep26_thumbnail.jpg) | ![Fight Facing Guideline](../../assets/guidelines/ep26_v4_fight_facing_guideline.jpg) | ![Readability Lift](../../assets/guidelines/ep26_v5_readability_lift.jpg) |
| ![Ep26 Contact Sheet](../../assets/guidelines/ep26_contact_sheet.jpg) | ![Cinematography Guideline](../../assets/guidelines/ep26_v4_cinematography_guideline.jpg) | ![Faces & Lip Sync](../../assets/guidelines/ep26_v3_faces_lipsync_sheet.jpg) |
| ![KR Novel 18-Cast Sheet](../../assets/guidelines/forma_kr_novel_sheet.jpg) | ![Magic Arsenal Sheet](../../assets/guidelines/forma_magic_arsenal_sheet.jpg) | ![VFX Library Sheet](../../assets/guidelines/forma_vfx_library_sheet.jpg) |

*(Additional high-res stills and VFX lookdev sheets live in [`../../assets/guidelines/`](../../assets/guidelines/) and are documented in [`../../references/21_visual_guidelines_atlas.md`](../../references/21_visual_guidelines_atlas.md).)*
