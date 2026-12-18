# 15. Mastering (`master.py`), `qc_report.json` Gates & Delivery

> **Purpose:** Complete post-production and verification specification: running `cpu_render.py --join-only` (`pregrade` + `transitions.py` + foley `sfx.json`/`amb.json`), mastering `1920×1080` `24 fps` video via `master.py` (`550` ASS pop-in subtitles, `17` top HUD banners, `9`-phase CC0 score + `-14.0 LUFS` EBU R128), passing every quantitative gate inside **`qc_report.json`** (`all_gates_passed: true`), inspecting visual stills, and delivering via **`upload_folder_episode.py`**.
> **Canonical Sources:** [`cpu_render.py`](../studio/townvid/shared/cpu_render.py), [`master.py`](../studio/townvid/shared/master.py), [`transitions.py`](../studio/townvid/shared/transitions.py), [`zip_episode.py`](../studio/townvid/shared/zip_episode.py), [`upload_folder_episode.py`](../studio/townvid/shared/upload_folder_episode.py).

![Ep26 64-Beat Contact Sheet](../assets/guidelines/ep26_contact_sheet.jpg)
![Ep26 16:9 Thumbnail](../assets/guidelines/ep26_thumbnail.jpg)

---

## 1. Two-Command Post-Production Pipeline

Once all `64` segment plate folders arrive locally from Colab/RunPod/GPU:

```bash
# Step 1 — Pre-grade (`vivid` LUT), inject 32 OpenCV transitions + 813 bullet-optic frames, & compile foley sfx.json/amb.json:
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/cpu_render.py" --ep 026 --join-only

# Step 2 — Overlay 550 ASS captions, 17 top HUD banners, mix 9-phase music + EXTRA_SFX (-14 LUFS), encode 1920x1080 MP4,
#          verify all QC gates -> qc_report.json, and generate 6 QA stills + contact sheet + thumbnail:
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/master.py" --ep 026
```

---

## 2. Exact Broadcast Encode & Audio Mastering Specifications (`master.py`)

| Property | Ep26 v5 Standard | FFmpeg Implementation Detail |
|---|---|---|
| **Resolution Scaling** | **`1920×1080`** (`16:9`) | Lanczos + crisp unsharp upscale from `1280×720` EEVEE GPU plates |
| **Frame Rate & Stream** | **`24/1 fps`** CFR | Zero dropped/duplicated frames (`11,214` frames == `467.25 s × 24`) |
| **Video Codec & Profile** | `H.264 High@L4.1`, `yuv420p` | `-c:v libx264 -profile:v high -level 4.1 -crf 18 -pix_fmt yuv420p` (`Ep26 = 758.34 MB`) |
| **Audio Codec & Channels** | Stereo `AAC-LC 320 kbps`, `48 kHz` | `-c:a aac -b:a 320k -ar 48000 -ac 2` |
| **Audio Loudness Target** | **`-14.0 LUFS`**, **`<= -1.0 dBFS`** (`Ep26: -1.8 dBFS`) | Two-pass `loudnorm=I=-14.0:TP=-1.0:LRA=7.0` over `stereo_mix.py` stereo bus |
| **Web / Drive Optimization** | Faststart header | `-movflags +faststart` for instant browser streaming |

---

## 3. Subtitles (`550` ASS Chunks) & Top-Safe HUD Banners (`17` Counters)

`master.py` parses `timings.json` word bounds to burn readable anime captions and telemetry without blocking faces:

### 3.1 Lower-Third Cartoon Pop-In Subtitles (`master.py` Lines 111–176)
- **Dual Layout Geometry:**
  - `16:9` (`1920×1080`, `IS_WIDE`): `Montserrat ExtraBold`, `62 px`, `MarginV=66`, `max_chars=24`, `max_words=3`, bounce `\fscx88\fscy88 -> \fscx105\fscy105 -> 100` (`0..70..125 ms`) leaving upper R6 faces cleanly unobstructed.
  - `9:16` (`1080×1920` Shorts fallback): `Montserrat ExtraBold`, `96 px`, `MarginV=370`, `max_chars=14`, `max_words=2`, bounce `\fscx82 -> \fscx108 -> 100`.
- **4-Color Keyword Accent BGR Table (`master.py` Lines 37–52):**
  - `GOLD`: `&H0000D4FF&` (`GOLD_WORDS`)
  - `GREEN`: `&H005BFF2E&` (`GREEN_WORDS`)
  - `RED`: `&H003B3BFF&` (`RED_WORDS`)
  - `WHITE`: `&H00FFFFFF&` (default body words)

### 3.2 Floating Upper-Sky HUD Banners (`HUD_COUNTERS`)
- Anchors via `Style: HudStat` (`54 px` widescreen at `MarginV=56` animated `\move(960,82,960,48)`, `84 px` vertical at `MarginV=240`) synchronized to the exact millisecond the trigger phrase lands in `timings.json` (`<= 17` milestones per episode).

---

## 4. Automated QC Verdict Gate (`qc_report.json`) & Ep26 Benchmarks

`master.py` runs `ffprobe`, `blackdetect=d=0.15:pix_th=0.05`, `ebur128=peak=true` audio telemetry, and duration gates automatically—writing **`$ITW_OUT_DIR/epXX/qc_report.json`** using the exact keys from `measure_qc()`:

```json
{
  "width": 1920,
  "height": 1080,
  "fps": "24/1",
  "pix_fmt": "yuv420p",
  "video_codec": "h264",
  "audio_codec": "aac",
  "duration_sec": 467.25,
  "size_mb": 758.34,
  "integrated_lufs": -14.0,
  "true_peak_dbfs": -1.8,
  "black_frames": 0,
  "all_gates_passed": true,
  "subtitle_chunks": 550,
  "hud_counters": 17,
  "total_sfx": 324,
  "extra_story_sfx": 124
}
```

### Passing Gate Thresholds (`master.py` Lines 314–322)

| Gate Field | Passing Condition (`master.py`) | Remediation on Failure |
|---|---|---|
| `width` × `height` | `1920 × 1080` (`1080 × 1920` if vertical) | Verify `TSE_ASPECT=16:9` environment variable |
| `pix_fmt` | `"yuv420p"` | Never override `-pix_fmt yuv420p` in FFmpeg command |
| `duration_sec` | `>= MIN_DURATION` (`295.0 s` default; `330.0 s` in Ep26) | Expand story beats or inspect TTS `LIFT` factors |
| `black_frames` | `== 0` (`blackdetect=d=0.15:pix_th=0.05`) | Re-render corrupted segment (`colab_pass2.py`) |
| `integrated_lufs` | `-15.5 <= lufs <= -12.5` (linear 2-pass target **`-14.0`**) | Verify `master_audio()` two-pass `loudnorm` completed |
| `true_peak_dbfs` | `<= -0.8` (`alimiter=limit=0.83`, Ep26 measured **`-1.8`**) | Confirm `alimiter` enabled on pass 2 filtergraph |

---

## 5. Two-Pass Audio Normalization, Encode & Auto-Thumbnail (`master.py`)

### 5.1 Two-Pass FFmpeg EBU R128 + Video Filtergraph (`Lines 239–263, 457–500`)

1. **Audio Pass 1 (Measure):** `acompressor=threshold=-18dB:ratio=2.8:attack=6:release=90,loudnorm=I=-14.0:TP=-1.8:LRA=9:print_format=json` parses `input_i`, `input_tp`, `input_lra`, `input_thresh`, `target_offset`.
2. **Audio Pass 2 (Apply Linear):** `loudnorm=...:linear=true,alimiter=limit=0.83:level=false` → `48000 Hz` stereo `audio_master.wav`.
3. **Final Video Encode:** `scale=1920:1080:flags=bicubic,unsharp=3:3:0.55:3:3:0.0,ass=...` encoded via `-c:v libx264 -preset superfast -profile:v high -level 4.1 -crf 19 -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart`. *(Note: `-crf 18` produces larger archives near `~850+ MB`, while `master.py`'s `-crf 19 -preset superfast` achieved Ep26's clean `758.34 MB` bitrate balance.)*

### 5.2 Smart Luma/Contrast Thumbnail Scorer (`build_thumbnail`, Lines 344–431)

Instead of blindly grabbing a blurry transition frame or flat dark slate, `master.py` searches `±3.5 s` around `THUMB` in `frames_cpu/` (skipping `mean_luma < 28.0` or highlight clipping `> 16%`), picks the peak contrast frame (`min(mean_l, 135) * 0.45 + std_l * 1.15 - clipped * 120`), upscales to `1920×1080` (`LANCZOS`), adds a warm contrast bump + dark bottom vignette (`0.58 * h .. h`), and renders `THUMB_BADGE` + `THUMB_TITLE` clear of eyes.

---

## 6. Final Visual Inspection (`Step 9`) & Packaging / Drive Delivery

Before marking any episode shipped, manually open and scrub:
1. **`epXX_contact_sheet.jpg` (`4×4` Grid, `480×270` tiles):** Inspect tiles cleanly for cohesive palette progression (`Citadel storm -> Crimson Bridge -> Sanctum -> Golden Dawn`) and zero corrupted plates.
2. **All `6` Full-Res `1920×1080` `epXX_qa_*.jpg` Stills:** Confirm zero blocked subjects, crisp expressions, face-to-face duel locks, and readable hero armor highlights (`luma >= 40 / 255`).
3. **`epXX_thumbnail.jpg` (`1920×1080`):** Verify `THUMB_BADGE` & `THUMB_TITLE` contrast cleanly over the hero climax silhouette without cropping faces.
4. **Watch the Video (`0:00 -> end`):** Scrub specifically across all fights (`Beats 0, 2, 24–29, 38–56`), `16` slow-mo impacts, and `29` lip-synced dialogue lines confirming locked mouth/audio sync (`0` drift).

### Package & Deliver (`zip_episode.py` + `upload_folder_episode.py`)

```bash
# 1. Compile CC0 music credits & bundle zip (refuses automatically if all_gates_passed != true):
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/zip_episode.py" --ep 026 [--upload]

# 2. Or upload unzipped episode folder directly to Google Drive & verify IDs via gdrive CLI:
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/upload_folder_episode.py" --ep 026
```

- **`zip_episode.py`:** Refuses to package unless `qc["all_gates_passed"]` is `True`; writes `music_credits.md` (`CC0 1.0` + Free Sounds Library CC BY 4.0 note + `VOICE_CREDIT`) and zips `final.mp4`, `script.*`, `qc_report.json`, `qa/*.jpg`, `contact_sheet.jpg`, `build_plan.py`, `ep_config.py`.
- **`upload_folder_episode.py`:** Creates/reuses subfolder `EpNN_<SLUG>`, trashes stale duplicate files cleanly before upload (`upsert_file`), verifies remote metadata via `gdrive readonly info <fid> --json`, and writes clickable Google Drive URLs to `drive_upload.json`.

Lastly, record changelog notes and measured metrics in the episode's `FUTURE_GUIDELINE_SPEC.md` (`Step 9` of `SKILL.md`) so the standard stays auditable over time.

---

## 7. Deep Internals: Subtitle Chunking, Cache Reuse & Drive Verification

### 7.1 Em-Dash Expansion & Breath-Gapped Subtitle Chunking (`master.py` Lines 101–133)

Never dump whole sentences across screens. `build_ass()` splits compound tokens containing `"—"` cleanly and caps each animated `SubPop` pop-in strictly at readable eye-scan thresholds:

- **16:9 Widescreen (`IS_WIDE=True`):** Maximum `3` words OR `24` characters per pop-in chunk; breaks immediately at punctuation (`[.!?,;:]`) OR whenever inter-word pause `>= 0.20 s`.
- **9:16 Vertical (`IS_WIDE=False`):** Maximum `2` words OR `14` characters; breaks whenever pause `>= 0.16 s`.
- **Comma-Safe End Padding:** Extends chunk visibility up to `min(next_word_start, cur_end + 0.22 s)` so subtitles never strobe off rapidly on fast plosives.

### 7.2 Smart Incremental Reuse Guards (`master.py` Lines 440–528)

Re-running `master.py --ep 026` after minor color or subtitle tweaks avoids wasting CPU cycles:
1. **`audio_master.wav` Cache Check (`lines 440–448`):** Skips `music_bed.py`, `stereo_mix.py`, and two-pass FFmpeg `loudnorm` if `audio_master.wav` (`> 100 KB`) is newer than both `timings.json` and `ep_config.py`.
2. **`final.mp4` Cache Check (`lines 464–483`):** Reuses existing `final.mp4` if `> 20 MB`, newer than `audio_master.wav` and newest `frames_cpu/*.png`, AND verified by `ffprobe` within `< 2.0 s` of `timings["duration"]`. *(Delete `final.mp4` whenever editing ASS styles or `ep_config.py` `GOLD_WORDS`/`HUD_COUNTERS` so subtitles re-burn cleanly!)*
3. **Hard-Linked Mirrors (`lines 501–506`):** Hard-links (`os.link`, falling back to `shutil.copy2`) `final.mp4` into both `<clip>/out.mp4` and `$ITW_OUT_DIR/epNN_<SLUG>.mp4`.

### 7.3 Automated Contact-Sheet Grid & GDrive Verification (`upload_folder_episode.py`)

[`master.py`](../studio/townvid/shared/master.py) generates a `16`-panel contact sheet (`step = max(4.0, (dur - 2.4) / 16.0)`, `480×270` `tile=4x4` in `16:9` -> `$ITW_OUT_DIR/epNN_contact_sheet.jpg`) alongside `6` full-res `QA` stills and `epNN_thumbnail.jpg`.

When uploading via [`upload_folder_episode.py`](../studio/townvid/shared/upload_folder_episode.py), `upsert_file()` removes stale same-name objects inside the Drive subfolder, uploads each asset with explicit MIME type, runs `gdrive readonly info <fid> --json` to confirm byte-complete remote storage, and writes clickable verification records to `<ep>/drive_upload.json`:

```json
{
  "name": "final.mp4",
  "id": "1abc...xyz",
  "size_bytes": 795174502,
  "url": "https://drive.google.com/file/d/1abc...xyz/view",
  "verified_name": "final.mp4"
}
```

### 7.4 Automatic `write_docs()` & Full `16`-Asset Drive Manifest (`upload_folder_episode.py` Lines 103–197)

Before uploading into `EpNN_<SLUG>`, `upload_folder_episode.py` automatically compiles Markdown deliverables from live `plan.json` + `qc_report.json` telemetry (`write_docs()`) and uploads up to **`16` production files** whenever present on disk:

| Drive File | Source Path (`ep_dir/`) | Purpose |
|---|---|---|
| `EpNN_<SLUG>_16x9_1080p.mp4` | `final.mp4` | Master `1920×1080 @ 24 fps` H.264/AAC broadcast video |
| `thumbnail.jpg` & `contact_sheet.jpg` | `thumbnail.jpg`, `contact_sheet.jpg` | YouTube cover & `4×4` visual continuity sheet |
| `script.md`, `script.txt`, `music_credits.md`, `qc_report.json` | Compiled by `write_docs()` & `master.py` | Full beat script, verified CC0/CC BY credits, & QC JSON |
| `FUTURE_GUIDELINE_SPEC.md` & `*_guideline/proof/sheet.jpg` (`8` boards) | `vfx_*`, `r6_*`, `v3_*`, `v4_*` | Engineering proof records synced to `IN_THIS_WORLD_LongForm_16x9_Action_Magic` |

*(Top-level shared catalogs `forma_magic_arsenal_sheet.jpg` & `forma_kr_novel_sheet.jpg` upload once into the parent batch folder cleanly.)*

### 7.5 Ep26 Release Progression Benchmark (`v4` vs `v5` Locked)

| Release Metric | Ep26 v4 | Ep26 v5 (Current Standard) |
|---|---:|---:|
| Runtime / Frames (`24 fps`) | `520.451 s` (`12,491` fr) | **`467.25 s` (`11,214` fr)** |
| File Size / Loudness | `802.84 MB`, `-14.0 LUFS` | **`758.34 MB`**, `-14.0 LUFS` / `-1.8 dBFS` |
| Motion Windows / Shot Tuner | `824/840` (`98.1%`) | **`747/747` (`100%`)**, `BLOCK/SETBLOCK/CLUTTER 0` |
| Dark Crisis Mean Luma | `~20–35 / 255` | **`~45–100 / 255`** (`looks_v5` + `colab_pass2`) |

---

## 8. Worked Troubleshooting & CLI Inspection Commands for Mastered Deliverables

When debugging a failed `qc_report.json` gate or refreshing ASS overlays after minor `ep_config.py` adjustments, run these exact diagnostic commands directly against `$ITW_OUT_DIR` or `townvid/episodes/NNN/final.mp4`:

### 8.1 Exact Stream Verification (`ffprobe`)

```bash
ffprobe -v error \
  -show_entries stream=codec_name,codec_type,width,height,r_frame_rate,pix_fmt \
  -show_entries format=duration,size \
  -of json "$ITW_STUDIO/townvid/episodes/026/final.mp4"
```

Expected passing JSON output fields (`master.py` lines `268–313`):
```json
{
  "streams": [
    {"codec_name": "h264", "codec_type": "video", "width": 1920, "height": 1080, "pix_fmt": "yuv420p", "r_frame_rate": "24/1"},
    {"codec_name": "aac", "codec_type": "audio"}
  ],
  "format": {"duration": "467.250000", "size": "795174502"}
}
```

### 8.2 Exact Loudness (`ebur128`) & Black-Frame (`blackdetect`) Checks

```bash
# 1. Verify integrated loudness (-15.5 <= LUFS <= -12.5) and true peak (<= -0.8 dBFS):
ffmpeg -hide_banner -i "$ITW_STUDIO/townvid/episodes/026/final.mp4" \
  -vn -af "ebur128=peak=true" -f null - 2>&1 | grep -E "I:|Peak:" | tail -n 2

# 2. Verify zero black frames (0 hits required for all_gates_passed: true):
ffmpeg -v error -i "$ITW_STUDIO/townvid/episodes/026/final.mp4" \
  -vf "scale=320:180,blackdetect=d=0.15:pix_th=0.05" -an -f null -
```

### 8.3 Forcing Clean ASS / HUD / QA Re-Burn Without Re-Mixing Audio

Remember `master.py`'s cache check (`lines 464–482`): if `final.mp4` (`> 20 MB`) has a newer `mtime` than `audio_master.wav` and `frames_cpu/*.png`, `master.py` prints `Reusing fresh final.mp4` even after edits to `GOLD_WORDS`, `HUD_COUNTERS`, or `QA` phrases in `ep_config.py`! To force an instant ASS re-burn while reusing clean audio & PNG frames:

```bash
rm -f "$ITW_STUDIO/townvid/episodes/NNN/final.mp4"
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/master.py" --ep NNN
```

This keeps `audio_master.wav` cached cleanly (`mtime >= timings/ep_config` check if audio unchanged; remove `audio_master.wav` too if `EXTRA_SFX` or `MUSIC` changed), re-generates `overlays.ass`, encodes `final.mp4`, refreshes all `6` `QA` stills via `extract_qa_stills()`, rebuilds `contact_sheet.jpg` + `thumbnail.jpg`, and writes fresh `qc_report.json`.

→ Next: read [`16_lessons_learned.md`](./16_lessons_learned.md) for every real bug fixed between `v1` and `v5` of Episode 26.




