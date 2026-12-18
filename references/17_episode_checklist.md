# 17. Printable Per-Episode Production Checklist (EpXX Playbook)

> **Purpose:** Step-by-step gate-enforced execution scorecard mapping **Steps 0–9 of `SKILL.md`** from clean host setup to verified `all_gates_passed: true` YouTube/Drive delivery. **Never advance to the next phase until every checkbox in the active phase reads green.**

---

## Phase 0 — Environment & Studio Verification

```bash
bash scripts/setup_studio.sh [--with-colab]
"$ITW_STUDIO/.venv/bin/python" scripts/check_env.py
```

- [ ] Export core variables in shell:
  - `export ITW_STUDIO="${ITW_STUDIO:-$HOME/itw-studio}"`
  - `export ITW_OUT_DIR="${ITW_OUT_DIR:-$HOME/itw_out}"`
  - `export BLENDER_BIN="${BLENDER_BIN:-$ITW_STUDIO/blender-4.0.2-linux-x64/blender}"`
  - `export BOUNCE_FPS=24 TSE_ASPECT=16:9`
- [ ] `scripts/check_env.py` confirms **`python`**, **`ffmpeg`**, **`ffprobe`**, **`python_deps`**, and **`studio_layout`** pass cleanly.
- [ ] Blender `4.0.2` verified (`$BLENDER_BIN --version`) locally or warm Colab T4 session named **`blender`** ready (`google-colab-cli`).
- [ ] Any optional paid credentials (`ELEVENLABS_API_KEY`, `RUNPOD_API_KEY`) loaded safely via environment variables only.

---

## Phase 1 — Script & Configuration Lock (`script.md` + `ep_config.py`)

```bash
mkdir -p "$ITW_STUDIO/townvid/episodes/NNN"
cp templates/script_template.md "$ITW_STUDIO/townvid/episodes/NNN/script.md"
cp templates/ep_config.py       "$ITW_STUDIO/townvid/episodes/NNN/ep_config.py"
cp templates/build_epNNN.py     "$ITW_STUDIO/townvid/episodes/NNN/build_epNNN.py"
```

- [ ] Authored **`64` single-sentence beats (`00..63`)** spanning all `6` acts (`hook 0–3`, `world 4–16`, `crisis 17–30`, `low 31–37`, `climax 38–56`, `ending 57–63`).
- [ ] Confirmed every sentence contains a concrete **visible verb** (no static internal monologues).
- [ ] Confirmed word count **`1,000 – 1,500` words** (`15–33` words/beat, `mean ≈ 21`) → guarantees `>= MIN_DURATION` (`330.0 s`; Ep26 benchmark = `467.25 s`).
- [ ] Wrapped all spoken dialogue lines strictly in `"..."` and eliminated risky un-styled ALL-CAPS words (`Clean TTS`).
- [ ] Configured `ep_config.py`: `CLIP`, `TITLE`, `THUMB_BADGE`, `THUMB_TITLE`, `VOICE_ACTS`, uppercase `GOLD/GREEN/RED_WORDS`, up to `17` `HUD_COUNTERS` 4-tuples, `EXTRA_SFX` (with negative anticipation offsets), `6` `QA` anchors, `THUMB`, and `9`-phase `music_longform()`.
- [ ] Verified zero hardcoded personal paths or secret strings inside episode files.

---

## Phase 2 — Cast, Faces, Weapons, SFX & Collidable Sets

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/build_kr_avatars.py"
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/town-story-engine/tools/build_expressive_faces.py"
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/build_forma_kr_novel.py"
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/build_kr_sfx.py"
```

- [ ] Confirmed all cast folders under `assets/avatars_classic/<name>/` and `assets/avatars/<name>/` (`avatar.json`, `body.png`, `face.png`, `acc_*.png`).
- [ ] Confirmed all `108` face decals (`18` emotions × `6` states) exist under `assets/generated/faces/`.
- [ ] Confirmed every handheld weapon/shield equipped in `do: hold` exists in `propinfo.PROPS` (`grip` + `hold_rot`).
- [ ] If using edited `.py` sets, ran `export_collide.py` **one set per Blender process** into `.collide.json`.
- [ ] Confirmed CC BY 4.0 `huss_cc_0..2.wav` (`huss_cut.py`), `sfx_kr/*.wav` (`build_kr_sfx.py`), `fantasy_cc0/` props, and `~/music_cc0/` CC0 tracks exist locally.
- [ ] **Script text frozen permanently before running Voice Phase 3 (`Rule #10`)!**

---

## Phase 3 — Voice Generation & Forced Word Alignment

```bash
# Default GPU path (Chatterbox 500M + faster-whisper + pocketsphinx):
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/colab_viral_voice.py" --ep NNN --session blender
# (Or offline CPU fallback: kokoro_voice.py --ep NNN + vo_prep.py)
```

- [ ] Generated per-span voice stems with viral lift (`1.04–1.12×`; `0.97×` for villain weight).
- [ ] Confirmed `faster-whisper` ASR verification mean **`>= 0.95`** (Ep26 v5 measured **`0.972`**; individual spans `>= 0.90`, System `>= 0.96`).
- [ ] Confirmed licensed CC BY 4.0 `huss_cc_0..2.wav` cold-open hits `< 1.0 s` *before* `"In"` (`0.07 / 0.30 / 0.53 s`).
- [ ] Confirmed `timings.json` total duration **`>= 330.0 s`** (`MIN_DURATION`) and exact 1-to-1 token match: `timings["words"] == script.txt.split()`.
- [ ] Confirmed `100%` of `HUD_COUNTERS`, `EXTRA_SFX`, `QA`, `THUMB`, and `MUSIC` phrase cues resolve cleanly in `timings.json`.

---

## Phase 4 — Beat Staging & Pre-Render Audits (`audit_ep26` + `shot_check`)

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/make_episode_scripts.py" --ep NNN --clip epNNN_slug --nseg 64
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/episodes/NNN/build_epNNN.py"
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/audit_ep26.py" --ep NNN
TSE_ASPECT=16:9 BOUNCE_FPS=24 "$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/shotcheck_all.py"
```

- [ ] `build_epNNN.py` exited `0` (`plan.json`, `script.txt`, `story.py` written with `r6_alive = True`).
- [ ] `audit_ep26.py` exited **`0`**:
  - [ ] Active motion coverage **`100%`** (`747 / 747` on Ep26) — zero static characters!
  - [ ] Duel facing (`dot >= 0.78`), standoff (`>= 1.25` studs), and spectator orientation errors **`0`**.
  - [ ] Dialogue lip-sync errors **`0`** (`108` face decals, RMS-gated).
  - [ ] Native `bvfx_*` VFX schema/bounds errors **`0`**, thin face-readable aura pillars (`x0.62` radius).
  - [ ] Slow-mo timeline `drift_errs == []` across all bullet-time acts (`0.14–0.18×`).
- [ ] If `shotcheck_all.py` flagged any errors: ran `shot_tuner.py <beats>`, re-ran `build_epNNN.py` + `shotcheck_all.py` until **`BLOCK 0`, `SETBLOCK 0`, `CLUTTER 0`, `CHECKFAIL 0`**.

---

## Phase 5 — CPU Smoke Strip Visual Gate

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/cpu_render.py" --ep NNN --smoke 0,9,23,38,47,56
```

- [ ] Opened `$ITW_OUT_DIR/epNN_smoke_strip.jpg` and verified ground contact, weapon grip alignment, duel facing, legible dark armor, and crystal-clear face readability behind VFX domes.

---

## Phase 6 — 480 Hz Pre-Bake & Detached GPU Render (`1280×720`, 4 Samples)

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/prebake.py"
setsid nohup "$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/colab_setup_start.py" > /tmp/colab_start.log 2>&1 < /dev/null & disown
setsid nohup bash "$ITW_STUDIO/colab/loops.sh" > /tmp/loops.log 2>&1 < /dev/null & disown
```

- [ ] `prebake.py` completed all `64` segments cleanly into `segs_cpu/seg_000..063.json`.
- [ ] Kept single warm Colab `"blender"` session running cleanly (or RunPod `runpod_render.py --max-usd 2.5` / local GPU `cpu_render.py`).
- [ ] All `64` segment frame tarballs (`<= 35 MB` per pull batch) pulled locally & verified frame-complete.

---

## Phase 7 — Luma Check & Targeted Pass-2 Lighting Lift

- [ ] Measured mean graded luma per beat frame across dark bridge & sanctum acts.
- [ ] Confirmed every hero beat reads **`>= ~40 / 255`** (Ep26 v5 crisis beats **`45–100 / 255`**).
- [ ] If any segment fell `< 40`: adjusted `looks_v5.py` / set ambient & ran `colab_pass2.py` **strictly on those dark segments**.

---

## Phase 8 — Grade, Transitions, Foley & Final Master (`-14.0 LUFS`)

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/cpu_render.py" --ep NNN --join-only
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/master.py" --ep NNN
```

- [ ] Inspected `qc_report.json` confirming **`"all_gates_passed": true`**:
  - `width == 1920`, `height == 1080`, `fps == "24/1"`, `pix_fmt == "yuv420p"`, `video_codec == "h264"`, `audio_codec == "aac"`
  - `black_frames == 0`, exact `duration_sec >= MIN_DURATION` (`330.0 s`)
  - `-15.5 <= integrated_lufs <= -12.5` (linear target **`-14.0`**), `true_peak_dbfs <= -0.8` (`Ep26 = -1.8 dBFS`)
  - All `hud_counters`, `total_sfx` (`EXTRA_SFX`), `9` CC0 music phases, and `subtitle_chunks` matched cleanly

---

## Phase 9 — Human Visual Review, Credits & Delivery

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/zip_episode.py" --ep NNN
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/upload_folder_episode.py" --ep NNN
```

- [ ] Inspected all tiles in `epNN_contact_sheet.jpg`, all `6` full-res `epNN_qa_*.jpg` frames, and `epNN_thumbnail.jpg` against [`21_visual_guidelines_atlas.md`](./21_visual_guidelines_atlas.md).
- [ ] Scrubbed rendered `.mp4` across fights, slow-mo beats (`±4 fr` protected), and dialogue lip-sync.
- [ ] Confirmed `music_credits.md` contains every `CC0` OpenGameArt track + **Free Sounds Library CC BY 4.0 huss attribution** ready for YouTube Description.
- [ ] Appended version notes & measured metrics to the episode's `FUTURE_GUIDELINE_SPEC.md`.

---

## Phase 10 — Printable Quantitative Sign-Off Scorecard

Fill out once per episode inside `townvid/episodes/NNN/FUTURE_GUIDELINE_SPEC.md`:

| Stage / Metric | Required Passing Gate | Ep26 v5 Benchmark | EpNNN Measured | Status |
|---|---|---|---:|---|
| Script beats / words | `64` beats, `1,000–1,500` words | `64` beats | | `[ ]` |
| `faster-whisper` ASR mean | `>= 0.95` (`System >= 0.96`) | `0.972` | | `[ ]` |
| Cold-open `"Huss!"` timing | `3` hits `< 1.0 s` before `"In"` | `0.07/0.30/0.53 -> 0.885 s` | | `[ ]` |
| Motion windows (`audit_ep26`) | `100%` active motion | `747 / 747` | | `[ ]` |
| Combat facing & standoff | `0` facing errs, `0` `< 1.25 m` overlaps | `0 / 0 / 0` | | `[ ]` |
| Dialogue lip-sync & `bvfx_*` | `0` lip errs, `0` VFX errs | `29` beats, `156` VFX (`0` errs) | | `[ ]` |
| `shotcheck_all.py` | `BLOCK 0, SETBLOCK 0, CLUTTER 0` | `0 / 0 / 0` | | `[ ]` |
| Hero dark-set luma | `>= 40 / 255` post `vivid` grade | `45–100 / 255` | | `[ ]` |
| `qc_report.json` (`all_gates_passed`) | `true`, `-14.0 LUFS`, `black_frames == 0` | `467.25 s`, `758.34 MB` | | `[ ]` |

---

## Quick Recovery Commands When Something Fails Mid-Run

| Failure Point | Exact Safe Recovery Command |
|---|---|
| Stale baked pose after editing `build_epNNN.py` | `python "$ITW_STUDIO/townvid/shared/audit_ep26.py" --ep NNN --wipe-segs` |
| Colab pull stalled or interrupted mid-episode | Re-run `loops.sh` detached (`pull_colab_*.py` skips completed segs automatically) |
| Dark crisis beat luma `< 40 / 255` after GPU pull | Update dark preset in `looks_v5.py`, upload patch, run `colab_pass2.py` |
| Unaligned `timings.json` cue after `ep_config.py` edit | Only adjust `ep_config.py` phrase tokens (NEVER alter `script.txt` text!) |

---

## Rapid End-to-End Terminal Cheat Card (Episode `NNN`)

```bash
# 0. Setup & validate host (once per VM):
bash scripts/setup_studio.sh && "$ITW_STUDIO/.venv/bin/python" scripts/check_env.py
export ITW_STUDIO="${ITW_STUDIO:-$HOME/itw-studio}" ITW_OUT_DIR="${ITW_OUT_DIR:-$HOME/itw_out}" BOUNCE_FPS=24 TSE_ASPECT=16:9

# 1-3. Build avatars/faces/weapons/SFX, then voice & align (FREEZE script.txt BEFORE voicing!):
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/build_kr_avatars.py"
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/town-story-engine/tools/build_expressive_faces.py"
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/build_kr_sfx.py"
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/colab_viral_voice.py" --ep NNN --session blender

# 4-5. Build episode, enforce quantitative & camera checks, inspect 6-frame CPU smoke strip:
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/make_episode_scripts.py" --ep NNN --clip epNNN_slug --nseg 64
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/episodes/NNN/build_epNNN.py"
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/audit_ep26.py" --ep NNN
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/shotcheck_all.py"
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/cpu_render.py" --ep NNN --smoke 0,9,23,38,47,56

# 6-9. Pre-bake -> detached GPU render -> join/transitions -> master -> deliver:
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/prebake.py"
setsid nohup "$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/epNNN/colab_setup_start.py" > /tmp/cs.log 2>&1 < /dev/null & disown
setsid nohup bash "$ITW_STUDIO/colab/epNNN/loops.sh" NNN epNNN_slug 64 > /tmp/loops.log 2>&1 < /dev/null & disown
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/cpu_render.py" --ep NNN --join-only
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/master.py" --ep NNN
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/upload_folder_episode.py" --ep NNN
```

→ Return to [`SKILL.md`](../SKILL.md) or check [`18_licensing.md`](./18_licensing.md) for copy-paste legal notices.


