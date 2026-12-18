# 15 — Join, Mastering, Automated QC Gates, Review & Drive Delivery

Never ship an episode without passing both the machine gates (`qc_report.json`) **and** visual inspection of the contact sheet, thumbnail, and 6 Act QA stills.

---

## 1. Join, Foley & Post Transitions (`cpu_render.py --join-only`)

Before running `--join-only`, clean up any half-written `.tmp.png` left behind by an interrupted previous run:

```bash
cd "$ITW_STUDIO"
find town-story-engine/bounce/clips/ep27_my_story/frames_cpu -name '*.tmp.png' -delete
.venv/bin/python townvid/shared/cpu_render.py --ep 027 --join-only
```

What `--join-only` executes:
1. Maps every segment's `frames` to global 1-based frame index `frames_cpu/%04d.png` (matching `need = max(1, f1 - f0)` frames per beat; pads with last frame if a GPU worker fell 1 frame short).
2. Vivid-grades any remaining ungraded frames via `bounce/tools/grade.py` (`"vivid"`). *(Pre-graded frames from `pregrade.py` are skipped automatically so joining finishes in ~`1.9` min!)*
3. Applies frame-count-preserving OpenCV transitions (`transitions.py`: slash wipes, whip pans, crash zooms, dawn dissolves, Sakuga impact frames, bullet-time optics). Note: inspect line 250 of `cpu_render.py` when onboarding a new episode clip name (`getattr(CFG, "CLIP", "") == ...`).
4. Calls `foley.segment(...)` + baked `effects` to write `sfx.json` and `amb.json`.

---

## 2. Final Mastering (`master.py`)

```bash
cd "$ITW_STUDIO"
.venv/bin/python townvid/shared/master.py --ep 027
```

Outputs created inside `townvid/episodes/NNN/` and copied to `$ITW_OUT_DIR`:
1. **`overlays.ass`**:
   - Lower-third `SubPop` (`Montserrat ExtraBold 62 px`, max `3` words / `24` chars, 4-color highlights from `GOLD_WORDS`, `GREEN_WORDS`, `RED_WORDS`, crisp outline/shadow).
   - Upper-safe `HudStat` animated pop banners from `HUD_COUNTERS`.
2. **`audio_master.wav`**:
   - Layers `sfx.json` + `EXTRA_SFX` + `amb.json` + `MUSIC` (`music_bed.py`, ducking `MUSIC_DB=9.0`) + `audio/vo.wav` via `stereo_mix.py`, then runs two-pass `ffmpeg loudnorm=I=-14.0:TP=-1.8:LRA=9` + `alimiter=limit=0.83`.
3. **`final.mp4`** (plus `$ITW_OUT_DIR/epNN_<SLUG>.mp4`):
   - `scale=1920:1080:flags=bicubic,unsharp=3:3:0.55:3:3:0.0,ass=...`
   - `libx264 -preset superfast -profile:v high -level 4.1 -crf 19 -pix_fmt yuv420p` + `aac -b:a 320k` + `-movflags +faststart`.
4. **Inspection Artifacts**:
   - `contact_sheet.jpg` (`4x4` grid across the whole timeline)
   - `thumbnail.jpg` (`1920x1080`, picked automatically around `THUMB` anchor from raw clean 3D frame without subtitles, scored for contrast/luma/unclipped highlights, stamped with `THUMB_BADGE` & `THUMB_TITLE`)
   - `qa/epNN_qa_01_*.jpg` .. `qa_06_*.jpg` (full-resolution 1080p stills at the 6 `QA` phrase timestamps)
   - `qc_report.json` (`measure_qc`).

---

## 3. Hard Broadcast & Quality Gates (`qc_report.json`)

`master.py` exits non-zero unless `qc_report.json` reports `"all_gates_passed": true`:

| Gate | Threshold (`measure_qc`) | Ep26 v5 Measured |
|---|---|---|
| Resolution & Aspect | `1920x1080` (16:9) | `1920x1080` |
| Pixel Format & Codecs | `yuv420p`, `h264` + `aac` | `yuv420p`, `h264` + `aac` |
| Frame Rate | `24/1` fps | `24/1` fps |
| Minimum Duration | `>= MIN_DURATION` (`330.0 s`) | `467.25 s` |
| Black Frames (`blackdetect d=0.15, pix_th=0.05`) | **`0`** | **`0`** |
| Integrated Loudness (`ebur128`) | `-15.5 <= LUFS <= -12.5` (target `-14.0`) | **`-14.0 LUFS`** |
| True Peak (`ebur128`) | `<= -0.8 dBFS` (target `<= -1.0`) | **`-1.8 dBFS`** |

### Mandatory Human / Vision Inspection Checklist
Machine gates cannot spot awkward posing or dark foreground shadows. Always inspect:
- `epNN_contact_sheet.jpg`: no washed-out white frames, no pitch-black squares, clear environment variety across acts.
- `epNN_thumbnail.jpg`: readable hero face/action, unobstructed top-left pill badge, crisp bottom title.
- All `6` `epNN_qa_*.jpg` frames: verify weapon grips, face expressions, aura transparency, HUD placement, and subtitle readability.
- Graded mean luma on every hero beat `>= ~40 / 255`.

---

## 4. Google Drive Delivery & Guideline Update

```bash
cd "$ITW_STUDIO"
.venv/bin/python townvid/shared/upload_folder_episode.py --ep 027
```

- Uses pre-authenticated `gdrive` CLI non-interactively (`readonly ls/info`, `mutate mkdir/upload/trash`) — NEVER run interactive auth commands.
- Uploads `final.mp4`, `thumbnail.jpg`, `contact_sheet.jpg`, `script.md`, `script.txt`, `music_credits.md`, `qc_report.json`, and `FUTURE_GUIDELINE_SPEC.md`, writing verified URLs to `drive_upload.json`.
- **Attribution check**: Before uploading, check `music_credits.md` to ensure every CC0 track URL and the **CC BY 4.0 Free Sounds Library "Huss Huss Huss"** credit appear cleanly (note: `upload_folder_episode.py` itself regenerates `music_credits.md` via `write_docs()` using its template block, so verify the uploaded copy matches `studio/townvid/episodes/026/music_credits.md`).
- Append a short dated release section to `FUTURE_GUIDELINE_SPEC.md` recording measured numbers and any new lessons learned.
