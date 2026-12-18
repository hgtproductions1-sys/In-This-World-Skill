# 10. Sets, Lighting Looks, Luma Readability Lift & Color Grading

> **Purpose:** Complete environment and lighting engineering manual: procedural 3D sets (`setlib/`), isolated **`export_collide.py`** navmesh generation, weather systems (`storm_rain`, `crimson_tempest`, `golden_dawn`), the **Ep26 v5 readability lighting lift (`looks_v5.py` + `colab_pass2.py`)** raising dark crisis beats to **`mean luma 45–100`**, and **`grade.py` float32 `vivid` LUT grading**.
> **Canonical Sources:** [`looks_v5.py`](../studio/colab/looks_v5.py), [`sets.py`](../studio/engine_overlay/town-story-engine/bounce/render/sets.py), [`grade.py`](../studio/engine_overlay/town-story-engine/bounce/tools/grade.py), [`colab_pass2.py`](../studio/colab/colab_pass2.py).

![Readability Lift Comparison](../assets/guidelines/ep26_v5_readability_lift.jpg)
![Setup Trial Set Look](../assets/guidelines/ep26_qa_02_citadel_18cast_trial.jpg)

---

## 1. Procedural 3D Set Catalog (`bounce/render/setlib/`)

Every stage in `setlib/` consists of three synchronized files: `<set>.py` (procedural BMesh architecture & stone/gold materials), `<set>.json` (default lights, horizons & sky), and `<set>.collide.json` (world AABBs consumed by `shot_check.py`):

| Set Name | Acts Used | Spatial Layout & Anchors | Visual Role |
|---|---|---|---|
| **`kr_hunter_citadel`** | `hook`, `world`, `ending` | Open training stone plaza (`±22` studs), rune colonnades, `constellation_altar` (`z=3.05`), flanking benches | Hero kata training & final Golden Dawn sunrise callback |
| **`kr_crimson_gate_bridge`** | `crisis` | Dark basalt bridge (`18×46` studs) over chasm, towering crimson gate arch at `-Y`, `vanguard_barricade` (`z=2.65`) | Betrayal severance & S-Rank Kaelos bridge defense |
| **`kr_monarch_sanctum`** | `low`, `climax` | Obsidian cathedral hall (`48×52` studs), glowing rune pillars, `monarch_dais` (`z=3.15`), `throne` (`0,-16`) | `1,000,000`th Sovereign Awakening & Vaelkor final duel |
| *Fantasy / Slice-of-Life Library* | Bonus / Future Eps | `boss_throne_hall`, `clockwork_tower`, `dungeon_gate_plaza`, `forbidden_library`, `magic_academy`, `sky_sanctuary`, `north_pole`, `xmas_*` | Immediately reusable across future fantasy arcs |

### Exporting Set Colliders (`export_collide.py` Isolation Rule)

Always export `.collide.json` in a **separate Blender process per set** so mesh names from one stage never contaminate another:
```bash
for s in kr_hunter_citadel kr_crimson_gate_bridge kr_monarch_sanctum; do
  "$BLENDER_BIN" -b --python "$ITW_STUDIO/town-story-engine/bounce/tools/export_collide.py" -- "$s"
done
```

---

## 2. Rule #7: Lighting First, Grading Second (`looks_v5.py` & Luma Gate)

In Episode 26 v4, dark obsidian sets crushed charcoal/navy armors (`#151B28` Seo Jin / `#09070F` Vaelkor) down to `~20–35 / 255` mean luma. **Post color-grading CANNOT rescue true-black pixels** without posterizing banding across stone walls!

Therefore Episode 26 v5 enforces a strict **`>= ~40 / 255` graded mean luma gate** on every hero beat by lifting 3D lighting directly inside [`looks_v5.py`](../studio/colab/looks_v5.py):

### 2.1 Verified v5 Look Preset Overrides (`looks_v5.py`)

```python
LOOKS["kr_crimson_severance_v5"] = dict(
    LOOKS["kr_crimson_severance"],
    exposure=0.42,
    lift=(0.026, 0.008, 0.018),
    haze=dict(color="#5a1d3e", start=40.0, scale=120.0, max=0.70),
    sun=dict(energy=4.3, elev=30.0, az=-44.0, color="#ff9a86", angle=2.6),
    ambient=dict(color="#a86a9a", strength=1.25),
)

LOOKS["kr_sovereign_gold_storm_v5"] = dict(
    LOOKS["kr_sovereign_gold_storm"],
    exposure=0.42,
    lift=(0.022, 0.018, 0.028),
    haze=dict(color="#2a3a66", start=46.0, scale=140.0, max=0.66),
    sun=dict(energy=4.1, elev=34.0, az=-38.0, color="#ffe9b4", angle=2.3),
    ambient=dict(color="#8a9ce4", strength=1.15),
)

LOOKS["kr_storm_night_v5"] = dict(
    LOOKS["kr_storm_night"],
    exposure=0.30,
    lift=(0.010, 0.016, 0.030),
    sun=dict(energy=3.6, elev=36.0, az=34.0, color="#c8e0ff", angle=2.4),
    ambient=dict(color="#6a82d4", strength=0.85),
)
```

### 2.2 Four Lighting Design Principles Behind `v5`

| Principle | Value Range | Why It Works |
|---|---|---|
| **1. Elevated Colored Ambient** | `strength 0.85 – 1.25` | Keeps shadow sides rich crimson-violet (`#a86a9a`) or royal blue (`#8a9ce4`) instead of dead black |
| **2. Grazing Sun Azimuth** | `elev 30°–36°`, `az -44°..+34°` | Carves bold edge rim highlights along R6 shoulders and swords |
| **3. Distant Exponential Haze** | `start 40.0–46.0`, `scale 120–140` | Foreground heroes (`0–15` studs) stay `100%` high-contrast while distant pillars separate subtly |
| **4. Camera Exposure Lift** | `exposure +0.30 .. +0.42` | Places midtones cleanly into `45–100 / 255` **before** `vivid` LUT touches pixels! |

---

## 3. Automated Luma Audit & Targeted Pass-2 Re-Render (`colab_pass2.py`)

When post-production inspects rendered segments (Step 7 of `SKILL.md`):
1. Compute mean graded luma per beat frame across dark segments (`kr_crimson_gate_bridge`, `kr_monarch_sanctum`).
2. Flag any hero beat measuring `< 40 / 255` mean luma.
3. Patch the specific `look` dictionary inside [`colab_patch_looks.py`](../studio/colab/colab_patch_looks.py) / `looks_v5.py`.
4. Re-render **strictly the dark segments** using [`colab_pass2.py`](../studio/colab/colab_pass2.py) (`pregrade.py` updates them cleanly without re-rendering daytime citadel scenes!).

---

## 4. Weather Systems & `grade.py` `vivid` Color Pipeline

### 4.1 Supported Set Weather Modes (`weather` Key)

- `"storm_rain"`: Slanted falling rain streaks + wet specular sheen + cool twilight ambient (`kr_storm_night`)
- `"crimson_tempest"`: Drifting glowing ember sparks + heavy swirling atmospheric dust (`kr_crimson_severance`)
- `"golden_dawn"`: Warm rising golden motes + bright morning sun directional fill (`ending` act)

### 4.2 Float32 `vivid` Grading LUT (`grade.py` / `pregrade.py`)

Runs inside [`pregrade.py`](../studio/colab/pregrade.py) and `cpu_render.py --join-only` on raw 8-bit PNG plates cast into `float32` linear math:

```python
PRESETS["vivid"] = dict(
    clarity=0.35,        # Micro-contrast unsharp mask weight
    clarity_sigma=0.022, # Gaussian blur radius fraction of frame height
    contrast=0.30,       # Punchy S-curve contrast slope
    black=0.012,         # Gentle deep contact anchor
    gamma=0.93,          # < 1.0 lifts midtones cleanly so dark armor details pop
    vibrance=0.55,       # Smart saturation protecting already-hot neons
    sat=1.05,            # Master saturation boost
    warm=0.04,           # Crisp golden highlight tint
    green_damp=0.3,      # Removes artificial synthetic neon green cast
    green_warm=0.10,     # Shifts foliage slightly cinematic gold
)
```

Execute live pre-grading during Colab downloads (`loops.sh`) or manually:
```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/colab/pregrade.py" --ep 026 --preset vivid
```

---

## 5. Exact Color-Grade Math (`grade.py`) & `pregrade.py` Pipeline

### 5.1 Four-Stage Float32 Display-Space Pipeline (`grade.py` Lines 43–86)

Every raw rendered plate (`0..255` BGR) is promoted to `float32` linear `0..1` sRGB inside [`grade.py`](../studio/engine_overlay/town-story-engine/bounce/tools/grade.py) (`_one()` / `grade()`) and saved atomically via `.tmp.png` → `os.replace()`:

1. **Quarter-Scale Clarity Pass:** Computes Rec.709 luma `L = 0.2126 R + 0.7152 G + 0.0722 B`, downscales `4×` (`INTER_AREA`), applies `GaussianBlur(sigma = 0.022 * w_px * 0.25)`, upscales smoothly, and weights micro-contrast around midtones (`mid_w = 1 - |2L - 1|`).
2. **S-Curve Contrast, Black Anchor & Fast LUT Gamma:**
   ```python
   s = x * x * (3.0 - 2.0 * x)
   x = x + p["contrast"] * (s - x)
   x = np.clip((x - blk) / (1.0 - blk), 0.0, 1.0)
   lut8 = (np.arange(256, dtype=np.float32) / 255.0) ** p["gamma"]  # gamma=0.93 lifts midtones
   x = cv2.LUT((x * 255.0 + 0.5).astype(np.uint8), lut8)
   ```
3. **Vibrance + Emerald Green Damping:** Boosts muted pixels proportionally (`4 * vibrance * sat * (1 - sat)`) while subtracting `0.3 * green` so forest/magic greens never turn radioactive, then shifts remaining foliage slightly warm (`green_warm=0.10`).
4. **Sky-Protected Highlight Warmth:** Detects cool blue sky (`sky = clip((B - max(R, G)) * 5, 0, 1)`) and warms only foreground architecture & characters (`w = warm * (1 - sky) * clip(2 * L, 0, 1)`).

### 5.2 Incremental Live `pregrade.py` Mechanics

[`pregrade.py`](../studio/colab/pregrade.py) runs mid-download without waiting for all `64` segments:
- Validates `len(src_pngs) == len(bake["frames"])` (`SKIP incomplete seg` if still transferring).
- Skips already-graded frames whose `mtime(dst) >= mtime(src)` and size `> 1024 B`.
- Uses `grade.grade_files(pairs[:mx], "vivid", jobs=2)` writing straight to `frames_cpu/%04d.png` so `cpu_render.py --join-only` sees finished frames immediately!

---

## 6. Targeted Pass-2 Recovery (`colab_pass2.py`) & Base `LOOKS` Presets

### 6.1 How `colab_pass2.py` Safely Re-Renders Stale Dark Segments

When an updated `looks_v5.py` preset ships mid-production (recorded via `/content/look_change_ts.txt` on Colab):

```python
# Exact logic inside studio/colab/colab_pass2.py:
for i in range(64):
    bk = json.load(open(f"{CLIP}/segs_cpu/{i}/bake.json"))
    if bk.get("look") not in ("kr_crimson_severance", "kr_sovereign_gold_storm"):
        continue
    f1 = f"{CLIP}/segs_cpu/{i}/frames/0001.png"
    if (not os.path.exists(f1)) or os.path.getmtime(f1) < ts + 150:
        stale.append(i)
        shutil.rmtree(f"{CLIP}/segs_cpu/{i}/frames", ignore_errors=True)
```

Notice how strictly safe this design is:
- Asserts `[GPU-ALL-DONE]` is present in `/content/ep26_v5_gpu.log` and no orphan daemon is running (`pgrep`).
- Preserves daytime `kr_hunter_citadel` renders completely untouched (`~60%` time saved).
- Archives Pass 1 logs (`os.replace(LOG, LOG + ".pass1")`), restarts `ep26_v5_daemon.py`, and emits `STALE_JSON:[...]` so `loops.sh` pulls only the refreshed dark segments!

### 6.2 Base `sets.py` `LOOKS` Reference Matrix

When scripting episodes on non-KR fantasy/suburban sets, pick from [`sets.py`](../studio/engine_overlay/town-story-engine/bounce/render/sets.py) (`lines 36–100`):

| Base Look Key | Exposure | Bloom | Sun Energy / Elev | Haze Config | Ideal Episode Act |
|---|---:|---:|---|---|---|
| `"day"` | `0.0` | `0.30` | `2.75`, `52°`, `-38°` | `#cfe6f4` from `60 m` | Open town / daylight plaza |
| `"night"` | `0.0` | `0.60` | `4.50`, `50°`, `+35°` | `#0f2029` from `30 m` | Baseplate moonlit ambush |
| `"interior"` | `+0.7` | `0.40` | `1.80`, `60°`, `-20°` | `None` | Bright high-key rooms |
| `"hall"` / `"hall_night"` | `+0.05` / `0.0` | `0.35` / `0.6` | `0.0` (`ambient 0.55–0.9`) | `None` | School corridors & throne halls |
| `"dusk"` | `+0.05` | `0.45` | `3.20`, `14°`, `-70°` | `#f2a37a` from `50 m` | Sunset reconciliation / gate close |
| `"xmas_day"` | `+0.02` | `0.42` | `2.65`, `36°`, `-42°` | `#d8ecfa` from `55 m` | Winter courtyard festival |

---

## 7. Rapid Look Iteration Without Re-Baking (`colab_looktest.py` + `colab_patch_looks.py`)

Because lighting presets live inside `bounce/render/sets.py` (`LOOKS` dict) and `--look` overrides baked JSON settings at render time, you can iterate lighting across 7 hero keyframes in ~60 seconds without touching `story.py` or `bake.json`:

```bash
# 1. Atomically replace/append looks_v5 presets into remote sets.py & stamp /content/look_change_ts.txt:
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/tools/colab_blender.py" exec ... # runs colab_patch_looks.py

# 2. Render 7 single-frame dark probe shots (`1280x720`, 4 samples) via --look override:
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/tools/colab_blender.py" exec ... # runs colab_looktest.py
```

Look closely at [`colab_patch_looks.py`](../studio/colab/colab_patch_looks.py):
- Strips any previous `# --- v5 readability looks (appended)` block safely before appending updated `looks_v5.py` definitions and writing atomically through `sets.py.tmp -> os.replace()`.
- Records exact UTC epoch into `/content/look_change_ts.txt` so subsequent `colab_pass2.py` runs wipe ONLY segments whose rendered PNG `mtime < ts + 150`.
- Pairs cleanly with [`colab_proof.py`](../studio/colab/colab_proof.py), which renders `24` `640×360` sample tiles across `[0, 7, 16, 17, 23, 31, 33, 40, 47, 49, 55, 56]` into `/content/proof_v5.jpg` in parallel across `3` GPU workers!

→ Next: read [`11_shot_check_and_tuner.md`](./11_shot_check_and_tuner.md) to scan every segment for walls, occluded speakers, and backward characters *before* launching GPU renders.


