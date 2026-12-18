# 17 — Printable Per-Episode Production & QC Checklist

Copy this checklist when producing any new episode (`epNNN`) and tick every gate in order. Do not skip directly to GPU rendering before Gates 4 & 5 pass cleanly.

---

## Step 0 — Studio & Environment
- [ ] `ITW_STUDIO`, `ITW_OUT_DIR`, and `BLENDER_BIN` exported; `$ITW_STUDIO/.venv/bin/python scripts/check_env.py` clean
- [ ] Blender pinned to **`4.0.2`** locally and on GPU worker
- [ ] CC0 3D fantasy kits, CC0 music (`~/music_cc0/`), procedural SFX (`build_kr_sfx.py`), and CC BY 4.0 `"Huss Huss Huss"` slices (`huss_cc_0..2.wav`) present
- [ ] Per-episode Colab/GPU helper scripts generated via `colab/make_episode_scripts.py --ep NNN --clip <CLIP> --nseg 64`

## Step 1 & 2 — Script, Cast, Sets & Assets
- [ ] `script.md` finalized: **64 beats**, 1 sentence/beat (`15–33` words, mean `~21`), `[set_name]` tagged on every beat
- [ ] Beat 0 opens with `"Huss! Huss! Huss! In this world, <3D visible premise>..."`; Beat 63 closes with loop callback ending in `"Huss! Huss! Huss!"`
- [ ] **Visible verb check**: every beat sentence describes an observable character/world action on camera
- [ ] Text **frozen** prior to TTS synthesis
- [ ] R6 avatars generated (`build_kr_avatars.py`), `108` face decals generated (`build_expressive_faces.py`), weapons mapped in `propinfo.py`/`proplib.py`
- [ ] `export_collide.py` run **one set per Blender process** → `setlib/<set>.collide.json` up to date

## Step 3 — Beat Authoring & Staging (`build_epNNN.py` & `ep_config.py`)
- [ ] Every on-screen actor has active `do` gestures/combat or `r6_alive` living holds (`r6_alive=True` in `plan.json`)
- [ ] One `root.yaw` writer per actor time window (`_face()` used for placement; no sawtooth yaw fights)
- [ ] Quoted dialogue sets `speaker=` + `dialogue_actor=`; `[SYSTEM]` lines leave `dialogue_actor` unset
- [ ] At least **2 shots per beat** (`az` respects `world_az=True` when using world angles on single subjects)
- [ ] `zoom_inout` pulses on impacts; `slowmo` (`0.14–0.18×`) + `bullet_cam` on `12–16` peak moments
- [ ] Skill-scaled `FX.bvfx_*` VFX anchored to `"wN"` word tokens; aura pillars kept thin (`×0.62` rad) so faces stay legible
- [ ] `ep_config.py` includes `GOLD_WORDS`/`GREEN_WORDS`/`RED_WORDS`, ~`17` `HUD_COUNTERS`, `EXTRA_SFX` (with negative-offset risers), `6` `QA` stills, `1` `THUMB`, and `9`-phase `music_longform`

## Step 4 — Voice Synthesis & Timing Lock
- [ ] Voice generated (Chatterbox 500M GPU default, or local Kokoro / Edge-TTS / ElevenLabs API)
- [ ] `_decap` active on ALL-CAPS System words; `"Huss!"` bursts spliced from `huss_cc_0..2.wav` (`< 1.0 s` before `"In"`)
- [ ] **ASR verification passed**: mean similarity `>= 0.95`, System lines `>= 0.96`
- [ ] `timings.json` word list matches `script.txt` **1:1** (`build_epNNN.py` exits `0` without mismatch)

## Step 5 — Pre-Render Quantitative & Framing Gates
- [ ] `audit_ep26.py --ep NNN` exits **`0`**:
  - [ ] Active motion windows **100%**
  - [ ] Combat mutual facing errors **0** (`dot >= 0.78`)
  - [ ] Combat standoff / pass-through errors **0** (`>= 1.25 m`)
  - [ ] Duel spectator orientation errors **0** (`mean_dot >= 0.35`)
  - [ ] Lip-sync errors **0**
  - [ ] Native `bvfx_*` errors **0**
  - [ ] Slow-mo timeline `drift_errs == []`
- [ ] `shotcheck_all.py` reports **`BLOCK = 0`**, **`SETBLOCK = 0`**, **`CLUTTER = 0`**, **`INSIDE = 0`**, **`CHECKFAIL = 0`** (tuned via `shot_tuner.py` → `shot_fix_v5.json` or manual restage)
- [ ] CPU smoke strip (`cpu_render.py --ep NNN --smoke 0,9,23,38,47,56`) rendered and visually inspected

## Step 6 & 7 — GPU Render & Lighting Readability
- [ ] Single lookdev frames probed (`colab_looktest.py`) + graded mean luma on every hero beat **`>= ~40 / 255`**
- [ ] Local `prebake.py` finished cleanly (`64 / 64` `bake.json`)
- [ ] Warm `blender` GPU session started (`epNNN_run_daemon.py`), `loops.sh` launched detached (`setsid nohup ... & disown`)
- [ ] All `64 / 64` segment frame folders pulled (`DONE_ALL=True`) & pre-graded (`pregrade.py`)
- [ ] Any dark beats fixed in `sets.py` and re-rendered cleanly via `colab_pass2.py`

## Step 8 & 9 — Join, Master, QC & Delivery
- [ ] Stray `*.tmp.png` removed; `cpu_render.py --ep NNN --join-only` completed cleanly (transitions preserving exact frame count)
- [ ] `master.py --ep NNN` completed with `qc_report.json` **`all_gates_passed: true`**:
  - [ ] `1920x1080`, `24/1` fps, `h264 yuv420p` + `aac 320k`
  - [ ] `duration_sec >= MIN_DURATION` (`330.0 s`)
  - [ ] **`black_frames == 0`**
  - [ ] Integrated loudness **`-14.0 ± 1.0 LUFS`**, true peak **`<= -1.0 dBFS`**
- [ ] Visual inspection completed on `contact_sheet.jpg`, `thumbnail.jpg`, and all `6` `qa/*.jpg` stills + scrubbed fights/slow-mo in `final.mp4`
- [ ] Licensing & attribution verified (`music_credits.md` credits every CC0 track URL + **CC BY 4.0 Free Sounds Library "Huss Huss Huss"**)
- [ ] Uploaded to Drive (`upload_folder_episode.py --ep NNN`) and `FUTURE_GUIDELINE_SPEC.md` updated
- [ ] Temporary raw segment PNGs (`segs_cpu/*/frames/*.png`) cleaned to reclaim disk space
