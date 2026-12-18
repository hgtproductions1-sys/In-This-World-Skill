# 05. Beat DSL & Stage Layout (`planlib.py` + `templates/build_epNNN.py`)

> **Purpose:** Complete Python authoring manual for building `64`-beat episode plans (`build_epNNN.py` -> `plan.json`, `script.txt`, `story.py`) using [`planlib.py`](../studio/townvid/shared/planlib.py) and [`templates/build_epNNN.py`](../templates/build_epNNN.py). Clarifies exact separation between **overhead 3D rank nametags (`DEFAULT_TAGS`)**, **handheld weapons (`do: hold`)**, **native Blender VFX (`vfx=[FX.bvfx_*]`)**, **slow-motion (`slowmo`)**, and **non-destructive shot overrides (`_apply_shot_fix`)**.

---

## 1. Core Module Structure (`templates/build_epNNN.py`)

Every episode builder initializes `planlib` (`P.B.clear()`), appends `64` calls to `beat(...)`, merges `shot_fix_v5.json`, verifies exact word identity against `script.txt`, and writes `plan.json` + `story.py` inside `CLIP_DIR`:

```python
import fxkit as FX
import planlib as P
from planlib import (
    beat,
    one, two, ots, low_hero, crane_wide, orbit_two,
    sakuga_clash, whip_to, fly_to, zolly_hero, bullet_cam, snap_close,
)

P.B.clear()
# ... 64 beat(...) calls ...
_apply_shot_fix()
P.write_plan(
    HERE,
    CLIP_DIR,
    CAST,
    default_tags=DEFAULT_TAGS,      # Floating 3D rank badges above heads!
    default_weather="storm_rain",
    extra_tags=True,                # Enables extra hunter/cadet tags automatically
)
```

> **Notice:** Notice how weapons are **NOT** placed in `DEFAULT_TAGS`! Weapons equip inside `do` via `{"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0}`, while `DEFAULT_TAGS` controls the glowing **3D floating rank/name badges** above actors' heads!

---

## 2. Overhead 3D Rank Nametags (`DEFAULT_TAGS`)

Customize floating 3D badges cleanly per character class (scaled slightly smaller for background extras):

```python
DEFAULT_TAGS = {
    "seo_jin":  {"text": "0 MANA - NO SPONSOR",  "color": "#94a3b8", "scale": 1.02},
    "seo_yeon": {"text": "A-RANK SAINTESS",      "color": "#38bdf8", "scale": 1.00},
    "tae_min":  {"text": "SSS - SUN APOSTLE",    "color": "#fde047", "scale": 1.06},
    "kang":     {"text": "SS - IRON VANGUARD",   "color": "#f59e0b", "scale": 1.04},
    "kaelos":   {"text": "S - ABYSS KNIGHT",     "color": "#a855f7", "scale": 1.02},
    "vaelkor":  {"text": "MYTH - ABYSS MONARCH", "color": "#ef4444", "scale": 1.18},
    "van_a":    {"text": "A-RANK VANGUARD",      "color": "#93c5fd", "scale": 0.82},
    "van_b":    {"text": "A-RANK SHIELD",        "color": "#93c5fd", "scale": 0.82},
}
```
At Beat 42 (Awakening), update Seo Jin's tag cleanly via per-beat override `tags=SOVEREIGN_TAGS`:
```python
SOVEREIGN_TAGS = dict(DEFAULT_TAGS, **{
    "seo_jin": {"text": "MORTAL SWORD SOVEREIGN", "color": "#fde047", "scale": 1.15},
})
```

---

## 3. Complete `beat(...)` Signature & All Allowed Keys

```python
beat(
    text,       # str: EXACT single sentence matching script.md & timings.json word-for-word!
    set_,       # str: set folder name ("kr_hunter_citadel", "kr_crimson_gate_bridge", "kr_monarch_sanctum")
    place,      # dict[str, list[x, y, yaw_deg]]: actor spawn coordinates & starting headings
    do=(),      # list[dict]: actions & weapon holds (`hold`, `huss_kata`, `exchange_flurry`, `blade_clash`, etc.)
    **kw        # Optional keyword args documented below:
)
```

| Keyword Arg | Type | Exact Purpose |
|---|---|---|
| `look` | `str` | Set look override (`"kr_storm_night"`, `"kr_crimson_severance"`, `"kr_sovereign_gold_storm"`) |
| `weather` | `str` | Ambient weather (`"storm_rain"`, `"crimson_tempest"`, `"golden_dawn"`, `None`) |
| `mode` | `str` | Acting/combat hint (`"kata"`, `"duel"`, `"crisis"`, `"dialogue"`, `"cheer"`) |
| `focus` | `str` | Primary gaze/camera target actor key (`"seo_jin"`) |
| `speaker` | `str` | Voice prompt persona role (`"hero"`, `"rival"`, `"mentor"`, `"villain"`, `"system"`) |
| `dialogue_actor` | `str` | Exact actor whose mouth lip-syncs `"quoted text"` (`"tae_min"`) |
| `emotions` | `dict` | Actor face schedules (`{"tae_min": [(0.0, "smug"), ("w8", "grin")], "seo_jin": "determined"}`) |
| `vfx` | `list` | **Native Blender 3D effects (`[FX.bvfx_slash(...), FX.bvfx_clash_burst(...)]`)** |
| `props` | `list` | Static/animated Forma `.glb` props OR creatures (`CREATURE_PREFIXES` auto-convert to `turkeys`) |
| `shots` | `list` | Explicit camera helpers (`[sakuga_clash(...), bullet_cam(...)]`); `>= 2` shots per beat recommended |
| `slowmo` | `list` | Time-warp spans (`[{"at": "w3", "to": "w6", "factor": 0.18}]`) |
| `life` | `[int, int]` | `[walkers, idle_groups]` extras; `[0, 0]` keeps duel arenas uncluttered |
| `tags` | `dict` | Per-beat overhead nametag overrides (`tags=SOVEREIGN_TAGS` or `tags={}` to hide temporarily) |
| `still_actors` | `list[str]` | Freezes restrained/stunned actors except subtle breathing |
| `dialogue_spans` | `list[dict]` | Word-index splits when two different actors speak inside a single beat (`w0..w1`) |

---

## 4. Coordinate System, `_face()` Helper & Spatial Clearances

In `town-story-engine`, **`yaw = 0°` faces `+Y`** (toward default camera side). Compute exact eye-to-eye headings cleanly with `_face()`:

```python
def _face(x: float, y: float, tx: float, ty: float) -> list[float]:
    """Return [x, y, yaw_deg] standing at (x, y) looking straight at target (tx, ty)."""
    return [x, y, round(math.degrees(math.atan2(-(tx - x), (ty - y))), 1)]
```

Verified spacing floors (`actor_overlap = 0` in `audit_ep26.py`):
- **Dialogue / Group:** `>= 2.6 – 4.0` studs apart (`seo_yeon`, `kang`, `tae_min` in semi-circle)
- **Duel Opening Stance:** `>= 2.2 – 5.0` studs apart facing opposition via `_face(ax, ay, bx, by)`
- **Close Melee Clamp (`MIN_COMBAT_STANDOFF`):** `1.62` studs minimum enforced automatically by `sakuga_combat.py` (`2.2` studs at beat start for clean sword lunges)
- **Spectator Gallery:** Offset flanking allies `6–11` studs outward facing duel midpoint `(0.0, -0.1)` so cameras swinging `az=±70°` never collide into bystander torsos (`CLUTTER = 0`).

---

## 5. Word-Anchored Timing Grammar (`"at"`)

Every action, camera cut, VFX burst, slow-mo span, and emotion swap binds cleanly to **zero-based word tokens (`"wN"`)** inside the beat's own sentence:
- `"w0"` — Exact start timestamp of word index `0` in `timings.json`
- `"w6"` — Exact start of word index `6` (e.g., `"met"`)
- `"w6+0.25"` / `"w6-0.12"` — Float offset in seconds after/before word `6` (great for `-0.12 s` sword windup anticipation!)
- `0.0` (float) — Immediate setup at frame `1` (`hold` weapon, base lighting/emotion)

---

## 6. Three Complete Worked Beats (`templates/build_epNNN.py`)

### 6.1 Pattern A — Cold-Open Sword Kata + Bullet-Time Slow-Mo (Beat 0)

```python
beat(
    "Huss! Huss! Huss! In this world, a glowing Constellation Rank floats in 3D above every hunter's head.",
    "kr_hunter_citadel",
    {
        "seo_jin": [0.0, -1.8, 0.0],
        "van_a": _face(-10.5, -8.5, 0.0, -1.0),
        "van_b": _face(10.5, -8.5, 0.0, -1.0),
    },
    look="kr_storm_night",
    weather="storm_rain",
    mode="kata",
    focus="seo_jin",
    life=[2, 2],
    slowmo=[{"at": "w3", "to": "w6", "factor": 0.18}],
    emotions={"seo_jin": [(0.0, "furious"), ("w4", "determined")]},
    do=[
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "van_a",   "do": "hold", "item": "sun_apostle_spear",     "at": 0.0},
        {"who": "van_b",   "do": "hold", "item": "aegis_crystal_shield",  "at": 0.0},
        {"who": "seo_jin", "do": "huss_kata", "strike_times": ["w0", "w1", "w2"],
         "lunge": 0.48, "sfx": "huss_blade_shear", "face": "furious"},
        {"who": "seo_jin", "do": "walk", "to": [0.0, 0.2], "at": "w6"},
    ],
    vfx=[
        FX.bvfx_slash("w0", (0.0, -1.5),  (0.0, 3.8),  tier="mortal", width=3.8, tilt=4.0,   dur=0.38),
        FX.bvfx_slash("w1", (-0.4, -1.2), (2.8, 3.8),  tier="mortal", width=4.0, tilt=22.0,  dur=0.38),
        FX.bvfx_slash("w2", (0.3, -0.9),  (-2.8, 4.2), tier="mortal", width=4.4, tilt=-24.0, dur=0.52),
    ],
    shots=[
        sakuga_clash(0.0, "seo_jin", size="medium", az=18, dutch=6.0, shake="w1", flash="w2",
                     zoom_inout={"at": "w0", "zoom_in": 0.44, "zoom_out": -0.28}),
        bullet_cam("w3", "seo_jin", sm_start="w3", sm_dur=0.90, orbit_deg=42.0, zoom=0.40,
                   bt_zoom_out=-0.28, fstop=1.22, size="wide", az=-16),
    ],
)
```

### 6.2 Pattern B — Hologram Skill Reveal + OTS Quoted Dialogue (Beat 1)

```python
beat(
    "SSS-Rank Baek Tae-Min summoned a blazing Solar Judgment spear and sneered, \"Your iron stick belongs in a scrap heap!\"",
    "kr_hunter_citadel",
    {
        "tae_min": _face(0.0, -2.5, 0.0, 2.5),
        "seo_jin": _face(0.0, 2.5, 0.0, -2.5),
        "kang":    _face(-6.5, -1.0, 0.0, 0.0),
    },
    look="kr_storm_night",
    weather="storm_rain",
    speaker="rival",
    dialogue_actor="tae_min",
    focus="tae_min",
    emotions={"tae_min": [(0.0, "smug"), ("w8", "grin")], "seo_jin": "determined", "kang": "determined"},
    do=[
        {"who": "tae_min", "do": "hold", "item": "sun_apostle_spear",     "at": 0.0},
        {"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "tae_min", "do": "cast",  "at": "w4", "face": "grin"},
        {"who": "seo_jin", "do": "guard", "at": "w6", "recoil": 0.15, "face": "determined"},
    ],
    vfx=[
        FX.bvfx_solar_judgment("w4", 0.0, -4.5, z=0.0, height=18.0, diameter=14.0, dur=2.6),
        FX.bvfx_system_holo("w5", 2.0, -1.8, z=2.55, yaw=-15.0, mode="gold", dur=2.4),
    ],
    shots=[
        low_hero(0.0, "tae_min", size="wide", az=-18, move="push", amount=0.20,
                 zoom_inout={"at": "w4", "zoom_in": 0.36, "zoom_out": -0.24}),
        ots("w8", "tae_min", over="seo_jin", side="right", size=0.72),
    ],
)
```

### 6.3 Pattern C — Face-to-Face Sakuga Melee Duel (`mode="duel"`)

```python
beat(
    "Huss! My scarred greatsword met Kaelos dead center across the bridge in a storm of sparks!",
    "kr_crimson_gate_bridge",
    {
        "seo_jin":  _face(0.0, 1.0,  0.0, -1.2),
        "kaelos":   _face(0.0, -1.2, 0.0, 1.0),
        "seo_yeon": _face(6.5, 4.0,  0.0, -0.1),
        "kang":     _face(-6.5, 4.0, 0.0, -0.1),
    },
    look="kr_crimson_severance",
    weather="crimson_tempest",
    mode="duel",
    slowmo=[{"at": "w6", "to": "w11", "factor": 0.16}],
    emotions={"seo_jin": "furious", "kaelos": "evil", "seo_yeon": "worried"},
    do=[
        {"who": "seo_jin",  "do": "hold", "item": "black_iron_greatsword", "at": 0.0},
        {"who": "kaelos",   "do": "hold", "item": "astral_greatsword",     "at": 0.0},
        {"who": "seo_yeon", "do": "hold", "item": "aegis_crystal_shield",  "at": 0.0},
        {"who": "seo_jin",  "do": "exchange_flurry", "target": "kaelos", "at": "w0", "exchanges": 2, "gap": 0.40},
        {"who": "seo_jin",  "do": "blade_clash",     "target": "kaelos", "at": "w6", "hold": 1.4, "sfx": "heavy_iron_clash"},
    ],
    vfx=[
        FX.bvfx_clash_burst("w6", 0.0, -0.1, z=2.45, radius=3.5, color="#fef08a", dur=0.42),
        FX.bvfx_aura_pillar("w5", actor="seo_jin", height=5.0, radius=0.88, color="#38bdf8", sub_color="#fde047", dur=2.6),
    ],
    shots=[
        sakuga_clash(0.0, ["seo_jin", "kaelos"], size="wide", az=70, dutch=6.0, shake="w2", flash="w6",
                     zoom_inout={"at": "w2", "zoom_in": 0.36, "zoom_out": -0.26}),
        bullet_cam("w6", ["seo_jin", "kaelos"], sm_start="w6", sm_dur=0.95, orbit_deg=40.0,
                   zoom=0.38, bt_zoom_out=-0.28, fstop=1.22, size="medium", az=-72, flash="w6"),
    ],
)
```

---

## 7. Applying Non-Destructive Tuner Patches (`_apply_shot_fix`)

Whenever [`shot_tuner.py`](../studio/colab/shot_tuner.py) writes fixes into `shot_fix_v5.json`, `_apply_shot_fix()` merges them automatically at build time (`templates/build_epNNN.py` lines 176–194):
```python
for bi, per in fixes.items():
    shots = P.B[int(bi)].get("shots", [])
    for k, ov in per.items():
        sh = shots[int(k)]
        for key in ("az", "height", "size", "bullet_time"):
            if ov.get(key) is not None:
                sh[key] = ov[key]
        for drop_k in ov.get("drop", []):
            sh.pop(drop_k, None)
```
That keeps your artistic `build_epNNN.py` source readable while preserving every collision-clean override across future rebuilds.

→ Next: read [`06_motion_acting_lipsync.md`](./06_motion_acting_lipsync.md) for the complete `do` verb catalog, `r6_alive` living holds, and 108-decal Whisper lip-sync driver.
