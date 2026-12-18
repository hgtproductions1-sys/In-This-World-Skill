# 08. Cinematography, `planlib` Camera Helpers, Slow-Mo & Post Transitions

> **Purpose:** Complete engineering guide for anime R6 cinematography: `shots.py` head-locked lens-shift framing, all **12 `planlib.py` high-level shot constructors**, `zoom_inout` impact pulses, `bullet_cam` + `slowmo` (`0.14–0.18×`) zero-drift sync, and **`transitions.py` zero-drift OpenCV optical transitions** (`32` transitions + `813` bullet-optic frames in Ep26 v5).
> **Canonical Sources:** [`shots.py`](../studio/engine_overlay/town-story-engine/bounce/camera/shots.py), [`planlib.py`](../studio/townvid/shared/planlib.py), [`transitions.py`](../studio/townvid/shared/transitions.py).

![Cinematography Guideline](../assets/guidelines/ep26_v4_cinematography_guideline.jpg)
![Combat Cinematography Proof](../assets/guidelines/ep26_v4_combat_cinematography_proof.jpg)

---

## 1. The Head-Locked Lens-Shift Camera Model (`shots.py`)

Instead of zooming toward the geometric center of the viewport (which chops scalps off as soon as an actor is framed slightly high), [`shots.py`](../studio/engine_overlay/town-story-engine/bounce/camera/shots.py) dynamically shifts **optical lens offset (`sx`, `sy`)** so every push, shout punch, and bullet-time zoom scales cleanly around the character's posed face (`actor.bounds(t)["head"]`):

### 1.1 Canonical Framing & Dynamics Constants (`P` Dictionary)

| Parameter Group | Exact Values (`16:9` / `24 fps`) | Physical Effect |
|---|---|---|
| `size` (body height / frame) | `wide=0.25`, `medium=0.52`, `close=0.85`, `xclose=1.45` | Automatically computes camera `dist` from posed bounding box |
| `top_y` (head top from top edge) | `medium=0.34`, `close=0.35`, `xclose=0.33` | Anchors eyes stably on upper third through punches and drifts |
| `wide_centre` & `group_width` | `wide_centre=0.60`, `group_width=0.90` | Lowers wide subjects slightly; packs multi-actor lines across `90%` width |
| `height` (altitude & angle limits) | `chest=2.5`, `ground=0.6`, `shoulder=4.0`, `high_el=30°`, `top_el=78°` | Clamps ground low-angles `ground_el=(8°, 22°)` (`(15°, 35°)` with skybox) |
| `fov` presets | `fov=50.0°`, `fov_ground=72.0°`, group wide `32.0°` | Low-hero `70–80°` exaggerates sword height; `32°` removes barrel distortion |
| `decay` & opening drift | `decay=0.85/fr`, `push=(0.30, 0.35%/fr)`, `pull=(0.15, 0.30%/fr)` | Prevents "dead static tripod" shots cleanly |
| `follow` damping | `alpha=0.15`, `z=0.35`, `dead=0.5`, `lead=0.12` | Tracks walking fighters smoothly with `±0.5` stud vertical deadzone & velocity lead |

---

## 2. All 12 `planlib.py` High-Level Shot Constructors

Import these directly in `build_epNNN.py`—every helper returns a clean shot dict for `beat(..., shots=[...])`:

```python
from planlib import (
    one, two, ots, low_hero, crane_wide, orbit_two,
    sakuga_clash, whip_to, fly_to, zolly_hero, bullet_cam, snap_close, az_for,
)
```

| Helper Signature | Camera Rig Action | Canonical Use Case |
|---|---|---|
| `one(at, who, size="medium", az=0.0, **kw)` | Standard actor framing relative to `who` heading (`az_for(yaw)`) | Solo reaction, narrator exposition cut |
| `two(at, pair, size="medium", az=0.0, **kw)` | Two-shot / group framing with **`world_az=True`** locking world compass axis | Dialogue rivals or guild lineups |
| `ots(at, on, over, side="right", size=0.72, fov=52.0, move="push", amount=0.14)` | Over-the-shoulder bokeh depth (`over` softly blurred under GPU auto-DOF) | Intimate threats or ally encouragement (`Beat 1`) |
| `low_hero(at, who, size="medium", az=0.0, move="push", amount=0.22)` | Ground-level `height="ground"` looking subtly up | Towering SSS pillars (`Solar Judgment`), Sovereign reveal |
| `crane_wide(at, pair, az=0.0, move="pull", amount=0.16)` | High crane `size="wide", height="high", world_az=True` | Arena establishing shots or bridge isolation |
| `orbit_two(at, pair, size="medium", az=0.0)` | Smooth `20°` orbital sweep (`move="orbit"`, `world_az=True`) | Hero/ally resolve or solemn vows |
| `sakuga_clash(at, pair, size="medium", az=0.0, dutch=6.5, **kw)` | Low ground orbit + **`dutch` cant** (`±6°`), accepts `shake`, `flash`, `zoom_inout` | Heavy sword exchanges (`Beat 0`, `Beat 2`) |
| `whip_to(at, who, size="medium", az=0.0, direction="auto")` | Fast `3 fr` accel blur pan out (`0.38` peak) → hard cut → `1 fr` settle | Rapid cut to ally warning / enemy ambush |
| `fly_to(at, from_actor, to_actor, size="medium", az=12.0)` | `4 fr` arc approach -> `5 fr` `135°` head wrap (`r=2.0`, `fov=60°`) -> `2 fr` release | Epic arena cross-over between duelists |
| `zolly_hero(at, who, zolly_at=None, dur=1.15, fov_delta=0.38)` | Vertigo dolly-zoom keeping actor exact size while sanctum walls warp behind | Realization horror (`ERROR: LINK SEVERED!`) |
| `bullet_cam(at, who, sm_start=None, sm_dur=0.80, orbit_deg=26.0, zoom=0.22, fstop=1.35)` | Orbital bullet-time synced to `slowmo` + `bt_zoom_out` + shallow bokeh (`fstop`) | Peak 12–16 Ep26 impact/awakening showcases |
| `snap_close(at, who, zoom_at=None, amount=0.34, az=10.0)` | Sharp `4`-frame snap punch into tight reaction expression | Instant smirk / furious eye reveal |

> **Golden Rule #4 (`SKILL.md`):** Use **minimum 2 shots per beat** (establishing/move shot + word-anchored punch-in or reverse cut), reserving `bullet_cam` + `slowmo` strictly for the **12–16 flagship moments** of the episode so slow-mo never loses punch!

---

## 3. Beat Micro-Moves: `zoom_inout`, `punch`, `shout`, `kick`, `shake` & `slowmo`

Attach micro-moves directly to shot dicts or invoke `shots.py` hooks on physics events:

1. **`zoom_inout` Impact Pulses:**
   ```python
   sakuga_clash(0.0, "seo_jin", size="medium", az=18, dutch=6.0, shake="w1", flash="w2",
                zoom_inout={"at": "w0", "zoom_in": 0.44, "zoom_out": -0.28})
   ```
   Punches aggressively inward (`+44%`) right on the sword strike word (`"w0"`) and snaps wider (`-28%`) across the follow-through, letting the shockwave burst fill the screen cleanly!
2. **`shout()` (3-fr Snap + 4-fr Anticipation):** Pulls back `-15%` over `4 fr` (`antic_vel`), holds `1 fr`, then slams `+25%` in `3 fr` (`0.45, 0.40, 0.15`) on battle cries.
3. **`kick()` (2-fr Impact Recoil):** Knocked `-20%` back (`kick_dolly=0.6`), drops `7%` frame height, snaps `4°` dutch roll, and recovers smoothly (`0.82/fr` decay) without bouncing past origin.
4. **Slow-Motion (`slowmo` + `bullet_cam`):**
   ```python
   slowmo=[{"at": "w3", "to": "w6", "factor": 0.18}]
   ```
   Slows actor physics (`0.14–0.18×`) inside `[t_start..t_end]` while allowing camera orbit (`orbit_deg=42°`) and shallow bokeh (`fstop=1.22`) to glide smoothly at full `24 fps` (`drift_errs=[]` verified in `audit_ep26.py`).

---

## 4. Zero-Drift In-Place OpenCV Post Transitions (`transitions.py`)

Running automatically during `cpu_render.py --join-only`, [`transitions.py`](../studio/townvid/shared/transitions.py) injects **`32` editorial cuts + `813` bullet-optic frames** directly over rendered frame buffers **without changing total frame count by even `1` frame** (atomic `.tmp.png` → `os.replace` guarantees perfect audio lock!):

| Transition Registry (`Ep26`) | Count | Visual Behavior & Trigger Boundary `(outgoing_beat, incoming_beat)` |
|---|---:|---|
| **`SLASH_WIPES`** | `8` cuts | Directional diagonal crimson (`(24,25),(48,49)`), azure-gold (`(32,33)`), or gold (`(35,36),(41,42),(45,46),(53,54),(54,55)`) blade wipe slicing across outgoing frame |
| **`WHIP_PANS`** | `8` cuts | Horizontal directional motion-streaked blur bridge across rapid narrative shifts (`(0,1),(8,9),(17,18),(22,23),(28,29),(29,30),(42,43),(46,47)`) |
| **`CRASH_ZOOMS`** | `4` cuts | High-speed radial zoom punch across threat escalations (`(6,7),(16,17),(37,38),(40,41)`) |
| **`DAWN_DISSOLVES`** | `6` cuts | Soft warm dissolve transitions entering world setup and Golden Dawn finale (`(3,4),(11,12),(15,16),(55,56),(56,57),(62,63)`) |
| **`SAKUGA_IMPACT_BEATS`** | `6` beats | `1–2` high-contrast impact inversion/flash frames on peak blows (`[9, 33, 38, 42, 46, 55]`) |
| **QA & Thumbnail Safe Guard** | Strict | Automatically **skips `±4` frames** around every `QA` and `THUMB` timestamp so inversion flashes never ruin still screenshots! |

---

## 5. Camera Micro-Move Curves (`shots.py`) & Worked `planlib` Blocks

### 5.1 Micro-Move Profiles Inside `shots.py`

| Function | Exact Curve Formula / Frame Profile (`24–30 fps`) | Best Beat Application |
|---|---|---|
| **`slap(cam, t, amount=0.14)`** | `slap_in = (.45, .40, .15)` (`3 fr`), then `slap_out` (`8 fr` decay back) | Punchy hit reaction & dialogue snap |
| **`kick(cam, t, back, down, roll)`** | Knock-back over `nk` frames (`min(1, n/nk)`), asymptotic recovery (`1 - r**(n-nk)`), drops elevation + rolls `±4°` | Heavy shield slam, floor crater impact |
| **`jolt(cam, t)`** | `kick(..., frames=2, recover=back, decay=0.6, dolly=0.3)` (`-3.9%` in `2 fr`) | Sword parry jar & sudden realization |
| **`counter(cam, t, amount=-0.045)`** | Leans `50%` *wrong* direction for `0.12 s` then glides smoothly (`0.44 s`) | Pillar reveals, Sovereign summon weight |
| **`crash(cam, t, amount, frames, power=2.0)`** | `A * min(1, n / frames) ** power` accelerating right into hard cut | Cliffhanger dread & betrayal stings |
| **`snap_zoom(cam, t, amount=0.34, frames=4)`** | `A * (1 - (1 - u) ** 2.8)` over `4 fr` | Eyes widening / smug villain reveal |
| **`dolly_zoom(cam, t0, dur=1.15, amount=0.38)`** | Moves camera dolly `1.0` toward actor while widening FOV smoothly (`anim.E.smooth(u)`) | `"ERROR: LINK SEVERED!"` vertigo horror |

### 5.2 Multi-Shot Ep26 Beat Recipes (`build_ep26.py` Pattern)

Always combine at least **two** distinct shots per beat so narration phrases and visual punctuation breathe together:

```python
# Worked Combat + Bullet-Time Beat (2 shots + 1 slowmo span):
shots=[
    sakuga_clash("w0", ("seo_jin", "kaelos"), size="medium", az=-18, dutch=6.5,
                 shake="w2", zoom_inout={"at": "w1", "zoom_in": 0.42, "zoom_out": -0.26}),
    bullet_cam("w5", "seo_jin", sm_start="w5", sm_dur=0.85,
               orbit_deg=34.0, zoom=0.22, fstop=1.25),
],
slowmo=[{"at": "w5", "to": "w8", "factor": 0.16}],

# Worked Dialogue + Betrayal Vertigo Beat (OTS + Zolly):
shots=[
    ots("w0", on="seo_yeon", over="seo_jin", side="right", size=0.72, fov=52.0),
    zolly_hero("w6", "seo_jin", zolly_at="w6", dur=1.10, fov_delta=0.38),
]
```

---

## 6. OpenCV Optical Math & Zero-Drift Verification (`transitions.py`)

Running cleanly after GPU PNG download (`cpu_render.py --join-only`), [`transitions.py`](../studio/townvid/shared/transitions.py) enforces strict `frames_after == n_total` and writes through `.tmp.png` → `os.replace()`:

1. **Diagonal Katana Slash Wipe (`_apply_slash_wipe`):**
   - Computes normalized sweep coordinate `diag = 0.72 * xn + 0.28 * yn`.
   - Blends outgoing & incoming frames across a smooth `0.09`-wide blade edge while adding exponential neon bloom (`outer_glow * outer_col + core_glow * core_col`) in BGR:
     - `crimson`: outer `(68, 58, 245)`, core `(232, 232, 255)`
     - `azure_gold`: outer `(245, 210, 62)`, core `(210, 248, 255)`
     - `gold`: outer `(48, 214, 255)`, core `(225, 249, 255)`
   - Emits `huss_blade_shear` SFX (`0.48` gain, `-0.05 s` pre-lap) automatically if present.
2. **Directional Whip Pan (`_apply_whip_pan`):** Smoothstep affine shift (`±14%` frame width), horizontal directional kernel (`37 * bell` px), and smooth `14 * bell` px chromatic red/blue split (`whoosh_1` SFX).
3. **Dawn Dissolve (`_apply_dawn_dissolve`):** Smoothstep crossfade plus warm golden glow (`(-4, +16, +28)` BGR) and bell-curved Gaussian halation (`sigma=7.0`), firing `rune_chime` on Act shifts `(15,16)`, `(55,56)`, `(62,63)`.
4. **2-Frame Sakuga Impact Flash (`_apply_sakuga_impact`):**
   - **Frame `+0`:** Grayscale CLAHE (`clipLimit=2.4`) quantized to obsidian ink `(16, 14, 20)` + gold `(90, 224, 255)` + white `(235, 248, 255)` with `32` radial speed lines (`64%` composite).
   - **Frame `+1`:** `1.022×` scale shockwave + `3 px` chromatic split + `sigma=5.0` warm bloom.
5. **Bullet-Time Vignette (`_apply_bullet_time_optic`):** Automatically wraps every `bake["slowmo"]` frame (`813` frames in Ep26 v5) in a delicate outer indigo vignette (`1 - 0.14 * edge_w^1.35`) and `2 px` edge aberration leaving central character silhouettes clean.
6. **QA & Thumbnail Safe Guard (`_load_protected_frames`):** Marks `fc - 4 .. fc + 4` around every `QA` and `THUMB` timestamp in `ep_config.py`. `_safe_half()` shrinks cut widths or shifts `SAKUGA_IMPACT_BEATS` forward `+5` frames so stills never capture flash frames.

### Expected Transition Log Output

```text
[transitions] Ep26 v4 zero-drift OK (11214 frames): slash_wipe=8, whip_pan=8, crash_zoom=4, dawn_dissolve=6, sakuga_impact=6 (2fr), bullet_optic=813 fr, sfx=23
```

---

## 7. Additive Camera `Rig` Math & Sakuga Curves (`shots.py` Lines 242–875)

### 7.1 Single Additive Evaluation Layer (`Rig.layer`, Lines 274–300)

Why can a shot simultaneously run a target-tracking `follow`, a `zoom_inout`, a `bullet_time` orbital sweep, AND a subtle breathing push without fighting keyframes? `shots.py` evaluates every zoom curve `(fn(t), dolly_share)` and offset callback in one additive pass:

```python
# Separate distance dolly zoom (zd) from optical FOV zoom (zf):
for fn, k in self.zooms:
    z = fn(t)
    zd += k * z            # k = 1.0 -> pure physical dolly
    zf += (1 - k) * z      # k = 0.0 -> pure focal-length zoom
dist = b["dist"] * math.exp(-zd)
fov = math.degrees(2 * math.atan(math.tan(math.radians(b["fov"]) / 2) * math.exp(-zf)))
```

When `dolly_zoom()` sets `z` with `k = 1.0` AND `-z` with `k = 0.0` simultaneously (`lines 775–776`), distance closes in while FOV widens proportionally (`zd = -zf`), locking the character's exact pixel height while citadel walls stretch dramatically!

### 7.2 `zoom_inout`, `bullet_time` & `breathe_zoom` Waveforms (`Lines 780–856`)

1. **`zoom_inout(cam, t, zoom_in=0.46, zoom_out=-0.32, in_dur=0.22, hold_dur=0.09, out_dur=0.44)`:**
   - Punches in with rapid ease-out `1 - (1 - u)^2.6` over `in_dur`, freezes cleanly across the **`0.09 s` (`~2 fr`) apex hold**, then smoothsteps out to wider framing (`zoom_out = -0.32`) across shockwave expansion.
2. **`bullet_time(cam, t0, t1, orbit_deg=38.0, zoom=0.38, fstop=1.24, zoom_out=-0.24)`:**
   - Splits `[t0..t1]` into `0..42%` rush zoom (`zoom=0.38`), `42..64%` mid-air suspension hold, and `64..100%` wide release while sweeping azimuth smoothly across `orbit_deg` and pinning `cam.fstop_fn = 1.24` (`±0.06 s` margin) for shallow EEVEE DOF bokeh.
3. **`breathe_zoom(cam, t0, t1, amp=0.10, dolly=0.22)`:**
   - Injects subtle `amp * sin(pi * u)` optical breathing onto dialogue or contemplative establishing shots so no non-fight beat ever reads like a frozen tripod.

### 7.3 Framing Bounds, Buried Actors & Camera Cant (`points()`, `dutch()`, `jerk()`)

- **Buried Actor Floor Safety (`points`, `lines 223–225`):** Even if an actor sinks partway below `z=0`, `points()` enforces at least a `3.2`-stud vertical span so `"close"` framing never zooms accidentally into scalp hair!
- **Dutch Horizon Cant (`dutch`, `lines 859–870`):** Snaps `roll` cleanly in `2 fr` (`snap=True`) for clash chaos, or creeps linearly (`rate=0.20°/fr`) across ominous reveals.
- **1-Frame Impact Jerk (`jerk`, `line 873`):** Shifts horizontal screen offset by `x * ASPECT` in `1` frame with no return bounce for sharp whiplash edits.

### 7.4 Iterative Elevation/Distance & Background Set Framing (`frame()` & `_backing_az`, Lines 329–400)

In `16:9` widescreen duels and Citadel courtyard assemblies (`Ep26`: `18` cast members), static FOV math either crops group flanks or places empty sky behind a soloist. `shots.py` solves both geometrically per frame:

```python
# 1. Iterative distance + elevation convergence (3 passes inside frame(), lines 388–400):
for _ in range(3):
    ev, eh, cu, cr = _extent(pts, caz, e)
    dist = eh / ((width or P["group_width"]) * ASPECT * 2 * tanh_)   # group width ~90% of frame
    dist = max(dist, ev / (frac * 2 * tanh_))
    e = math.degrees(math.asin(max(-0.95, min(0.95, (h - tgt[2]) / dist))))

# 2. Automatic architectural backing (`backing=True`, lines 329–348):
# Sweeps +-backing_az in 5-deg increments until a set monument sits 5..25 studs BEHIND subject!
```

This guarantees every `two()` or `crane_wide()` automatically adapts cleanly between `16:9` (`ASPECT=1.778`) and vertical `9:16`, while optional `backing=True` turns solo reaction shots slightly so Citadel pillars frame heroes in natural depth instead of empty void.

→ Next: read [`09_vfx_scale_guide.md`](./09_vfx_scale_guide.md) to pair camera punches cleanly with all 8 native Blender `bvfx_*` generators.



