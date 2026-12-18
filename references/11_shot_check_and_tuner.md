# 11 — Automated Shot Checking (`shot_check.py`) & Post-Motion Shot Tuner (`shot_tuner.py`)

Never discover a blocked hero, buried camera, or floating pillar covering 60% of the screen after spending hours rendering 11,000 frames on GPU. `shot_check.py` + `shot_tuner.py` verify every cut **after** full animation (`kicks`, `bullet_time`, `r6_alive`) resolves.

---

## 1. What `shot_check.py` Detects

Run across all 64 segments via `studio/colab/shotcheck_all.py`:

```bash
cd "$ITW_STUDIO"
.venv/bin/python colab/shotcheck_all.py
```

| Flag | Meaning | Pass Gate |
|---|---|---|
| `BLOCK` | Another cast member or non-flat prop sits directly along the camera-to-subject-head ray | **0** |
| `SETBLOCK` | Solid set geometry from `setlib/<set>.collide.json` intersects `cam -> head * 0.92` | **0** |
| `CLUTTER` | `5 × 3` frustum ray grid hits set geometry across `>= 34%` of frame before subject depth | **0** |
| `INSIDE` | Camera sits inside an actor AABB or set collision box | **0** |
| `CHECKFAIL` | Segment build/camera exception | **0** |
| `PROP` | A prop explicitly named in the beat text is never cleanly visible in any cut | Fix missing shot |
| `CLIP` | Overlap between extras, cast, or creatures | **0** |
| `BACK` | Camera views non-extra subject > `70°` off forward axis (mild `< 108°` tolerable when intentional; penalize `>= 108°` / `>= 135°`) | Keep `< 108°` |
| `EDGE` / `TINY` | Subject head cut off or `< 12%` of frame height | Resolve via size/framing |

**Ep26 v5 Result**: Reduced `BLOCK 26 / SETBLOCK 10 / CLUTTER 17` → **`0 / 0 / 0` (`CHECKFAIL = 0`, all remaining `BACK < 108°`)**.

---

## 2. Why Post-Motion Matters (`shot_tuner.py`)

Earlier naïve checks inspected initial `place` positions before kicks, `bullet_time` orbits, or `r6_alive` turns moved actors and cameras.  
`studio/colab/shot_tuner.py` avoids that mistake by:

1. Calling `plan_story.build_beat(P, bi)` for the candidate shot array, **including all combat recoil, bullet-time orbits, and `r6_alive` turns**.
2. Attributing each warning timestamp `a` strictly to its owning shot window (`own = max([j for j, w in enumerate(wins) if w[0] <= a + 0.08])`), preventing shot `0` fixes from being blamed for shot `1` errors.
3. Scoring with domain weights (`INSIDE +5`, `SETBLOCK +3`, heavy `BACK >= 135° +3`, `CLUTTER` scaled by `%`, while treating `EXTRAS` gently).
4. Searching fixes automatically per failing window:
   - Azimuth sweeps: `[0, ±20, ±40, ±65, ±95, ±130, 180]` deg (with and without `height="high"`)
   - For `bullet_time`: flipped `-orbit_deg`, half `0.5 * orbit_deg`, or zeroed `0.0` orbit
   - Tighter framing progressions: `wide -> medium -> close`
   - Dropping `whip` or `fly_from` keys if a transition path clips a bridge wall or pillar
5. Saving clean overrides into `shot_fix.json` (`{beat_idx: {shot_idx: {az, height, size, bullet_time, drop}}}`).

---

## 3. Standard Fix Workflow

```bash
cd "$ITW_STUDIO"

# 1. Inspect which beat indices report BLOCK / SETBLOCK / CLUTTER / CHECKFAIL / severe BACK
.venv/bin/python colab/shotcheck_all.py

# 2. Tune only the problem beats (example: beats 5, 18, 24, 56)
.venv/bin/python colab/shot_tuner.py 5 18 24 56

# 3. Copy generated shot_fix.json into the episode directory and rebuild!
cp colab/shot_fix.json townvid/episodes/026/shot_fix_v5.json
.venv/bin/python townvid/episodes/026/build_ep26.py

# 4. Re-verify zero hard defects
.venv/bin/python colab/shotcheck_all.py
```

`build_epNNN._apply_shot_fix()` reads `shot_fix_v5.json` automatically before `write_plan()`.

---

## 4. When `shot_tuner.py` Prints `no better` (Manual Restage Rule)

If a beat still scores `>= 1.0` after searching all azimuths and heights (for example, Episode 26 **Beat 56**, where two characters stood between narrow cathedral columns):
- **Do not keep rotating a cramped two-shot.**
- Split the cramped two-shot (`two` / `whip_to`) into **two clean reaction singles** (`one("0.0", "actor_a", ...)` + `snap_close("w10", "actor_b", ...)`) or move actors `1.5–3.0` studs clear of the nearest pillar in `place`.
- Re-run `build_epNNN.py` and `shotcheck_all.py`.
