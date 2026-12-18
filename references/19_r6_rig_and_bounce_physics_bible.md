# 19. R6 Rig Geometry & Bounce Physics Bible

> **Purpose:** Complete engineering specification for the classic **R6 articulated rig geometry**, Motor6D / Blender Euler conventions, the **480 Hz damped-spring solver**, frame-by-frame overshoot curves, ground-contact grounding, dynamic torso pivot switching, stride cadence grids, and layer composition inside `$ITW_ENGINE`.
> **Canonical Sources:** [`bounce/core/anim.py`](../studio/engine_overlay/town-story-engine/bounce/core/anim.py), [`bounce/moves/r6_alive.py`](../studio/engine_overlay/town-story-engine/bounce/moves/r6_alive.py), and upstream `town-story-engine/bounce/BOUNCE_ANIMATION_GUIDE.md` + `STYLE.md`.

![R6 Physics & Movement Guideline](../assets/guidelines/ep26_r6_movement_guideline.jpg)

---

## 1. World Coordinate System & R6 Part Geometry

### 1.1 Units, Axes, and Frame Basis

| Constant / Property | Value / Formula | Notes |
|---|---|---|
| Base scale unit | `1 stud` (Blender meter) | Standard Roblox R6 character height = `5.0` studs (`TORSO_H = 3.0`, head top `5.0–5.2`, +`0.6` stud hair allowance) |
| Authoring time base | `F30 = 1.0 / 30.0` s | All internal spring periods, walk step timings, and curve fits are specified in 30 fps frames |
| Final render FPS | `BOUNCE_FPS = 24` (`1/24 s = 41.67 ms`) | Episode 26 renders cleanly at 24 fps while keeping 480 Hz internal spring simulation |
| Physics solver step | `rate = 480` Hz (`dt = 1/480 s`) | 16 substeps per 30 fps frame; 20 substeps per 24 fps frame |
| Character forward vector | `forward(yaw) = (-sin(yaw), cos(yaw), 0)` | `yaw = 0°` faces **`+Y`** (`0, +1, 0`); `yaw = +90°` faces **`-X`**; `yaw = -90°` faces **`+X`** |
| Character lateral right vector | `right(yaw) = (cos(yaw), sin(yaw), 0)` | Used for camera lead, side-steps, and weapon offset projections |
| Ground plane | `Z = 0.0` | Enforced dynamically via `lowest_point(eul)` when `root.ground > 0` |
| Camera floor clamp | `CAM_FLOOR` | Prevents ground-level camera kicks/drops from dipping underneath `Z = 0` |

### 1.2 Part Bounding Boxes, Pivots, and Centers (`PARTS` & `TORSO_H`)

All R6 joints are children of `Torso`. `Torso` itself floats at `z = TORSO_H = 3.0` above the root floor origin `(0, 0, 0)` when upright in neutral rest pose (`torso.pitch = 0, torso.roll = 0, torso.twist = 0`).

From `anim.py`:

```python
TORSO_H = 3.0  # torso centre above the feet in root space

# part: (pivot in torso space (x, y, z), half-size box (hx, hy, hz), box centre relative to pivot)
PARTS = {
    "Head":      ((0.0, 0.0,  1.0), (0.6, 0.6, 0.6), ( 0.0, 0.0,  0.5)),
    "Left Arm":  ((-1.0, 0.0, 0.5), (0.5, 0.5, 1.0), (-0.5, 0.0, -0.5)),
    "Right Arm": (( 1.0, 0.0, 0.5), (0.5, 0.5, 1.0), ( 0.5, 0.0, -0.5)),
    "Left Leg":  ((-0.5, 0.0,-1.0), (0.5, 0.5, 1.0), ( 0.0, 0.0, -1.0)),
    "Right Leg": (( 0.5, 0.0,-1.0), (0.5, 0.5, 1.0), ( 0.0, 0.0, -1.0)),
}
```

Full dimensions `(width × depth × height)`:
- **Torso**: `2.0 × 1.0 × 2.0`, centered at `(0, 0, 0)` in torso space → world `Z = [2.0, 4.0]`.
- **Head**: `1.2 × 1.2 × 1.2`, neck pivot at `(0, 0, +1.0)` (world `Z = 4.0`), mesh center at `(0, 0, +0.5)` above neck → world center `Z = 4.5`, crown `Z = 5.1`.
- **Left / Right Arm**: `1.0 × 1.0 × 2.0`, shoulder pivot at `(±1.0, 0, +0.5)` (0.5 studs below torso top), box center offset `(±0.5, 0, -0.5)` so the inner face kisses `x = ±1.0` and top edge aligns with torso top (`Z = 4.0`).
- **Left / Right Leg**: `1.0 × 1.0 × 2.0`, hip pivot at `(±0.5, 0, -1.0)` (world `Z = 2.0`), box center `(0, 0, -1.0)` so soles land flush on `Z = 0.0`.

> **CRITICAL:** Because shoulders are at `(±1.0, 0, 0.5)` with `box_center_x = ±0.5`, rotating `raise` (`Ry`) swings the arm **laterally away from the torso edge without clipping the ribs**. Always verify zero torso/arm self-intersection when authoring custom guard poses.

---

## 2. Semantic Channels, Sign Conventions & Motor6D Euler Order

### 2.1 Semantic Channel Dictionary (`ALL`)

Actors are never authored in raw Blender radians. Every pose dictionary uses degrees (or studs for `root.x/y/z`) across semantic channels:

| Group | Channel | Sign / Direction Rule | Default |
|---|---|---|---|
| `root` | `root.x`, `root.y`, `root.z` | World translation in studs (`+Y` = forward at yaw 0, `+Z` = up) | `(x, y, 0)` |
| `root` | `root.yaw` | Degrees around world `+Z`; `0` faces `+Y`, `+90` turns left toward `-X` | `0.0` |
| `root` | `root.ground` | `1.0` = pin `lowest_point(eul)` to `Z = 0.0` (`+root.z` for hops); `0.0` = free flight / seat height | `1.0` |
| `root` | `root.pivot` | `0.0` = torso center (`z=3`), `1.0` = hips (`pivot_z = -1.0`), `3.0` = feet (`z=-3`) | `0.0` (or `1.0`/`3.0` via `set_pivot`) |
| `torso` | `torso.pitch` | `+` leans **forward**; `-` leans **back** (mapped to Blender `Rx = -rad(pitch)`) | `0.0` |
| `torso` | `torso.roll` | `+` tilts right (`Ry = +rad(roll)`) | `0.0` |
| `torso` | `torso.twist` | `+` turns left (`Rz = +rad(twist)`) | `0.0` |
| `head` | `head.nod` | `+` nods **down**, `-` tilts chin **up** (`Rx = -rad(nod)`) | `0.0` |
| `head` | `head.tilt` | `+` cocks ear toward right shoulder | `0.0` |
| `head` | `head.turn` | `+` looks left, `-` looks right | `0.0` |
| `larm` / `rarm` | `*.swing` | `+` swings arm **forward / up** (`+90` = horizontal forward, `+180` = straight up); `-` swings back | `0.0` |
| `larm` / `rarm` | `*.raise` | **`+` abducts OUTWARD** (T-pose = `raise=+90`), `-` pulls inward across chest | `0.0` |
| `larm` / `rarm` | `*.twist` | **`+` twists palm INWARD** toward chest centerline (`90°` holds shield/grimoire edge) | `0.0` |
| `lleg` / `rleg` | `*.swing` | `+` kicks leg **forward**, `-` kicks **backward** | `0.0` |
| `lleg` / `rleg` | `*.raise` | `+` splits leg **outward**, `-` crosses inward | `0.0` |
| `lleg` / `rleg` | `*.twist` | `+` turns toes **inward** | `0.0` |

Shorthand expansion `_expand(pose)` automatically expands symmetric pairs:
- `"arms.swing": 45` → `"larm.swing": 45, "rarm.swing": 45`
- `"arms.swing": (20, 80)` → `"larm.swing": 20, "rarm.swing": 80`
- Same tuple/scalar expansion works for `"legs.*"`.

### 2.2 `JOINT_ORDER` (`XYZ` vs `XZY`) & The Overhead Gimbal Rule

From `anim.py` lines 445–498:

```python
JOINT_ORDER = {
    "Torso":     "XYZ",  # Rz * Ry * Rx
    "Head":      "XYZ",  # Rz * Ry * Rx
    "Left Arm":  "XZY",  # Ry * Rz * Rx (Roblox Motor6D CFrame.Angles(raise, twist, swing))
    "Right Arm": "XZY",  # Ry * Rz * Rx
    "Left Leg":  "XZY",
    "Right Leg": "XZY",
}
```

Why limbs use `"XZY"` (Blender's internal order where the letters name axes in application order: `Ry * Rz * Rx`):
1. `Rx` (`swing`) pitches the limb in the sagittal plane around the shoulder/hip pin first.
2. `Rz` (`twist`) spins the limb around its own longitudinal axis rather than sweeping a raised arm horizontally around the torso's vertical axis.
3. `Ry` (`raise`) abducts/adducts away from the torso laterally.

Left/Right sign mirroring inside `joint_eulers(p)`:
```python
"Left Arm":  (rad(p["larm.swing"]),  rad(p["larm.raise"]), rad(-p["larm.twist"]))
"Right Arm": (rad(p["rarm.swing"]), rad(-p["rarm.raise"]), rad( p["rarm.twist"]))
"Left Leg":  (rad(p["lleg.swing"]),  rad(p["lleg.raise"]), rad(-p["lleg.twist"]))
"Right Leg": (rad(p["rleg.swing"]), rad(-p["rleg.raise"]), rad( p["rleg.twist"]))
```

**CRITICAL OVERHEAD RULE (`swing > 90°`):**
Because `Rx` flips past `90°`, going past vertical switches which side of the torso is "inward" vs "outward" unless mirrored cleanly:
- Formula for overhead poses at angle `fwd` above horizontal with outward spread `out`:
  - `swing = 180.0 - fwd`
  - `raise = -out`  *(negative `raise` spreads OUTWARD once `swing > 90°`!)*

Verified overhead reference values:

| Pose | `swing` (deg) | `raise` (deg) | Effect |
|---|---|---|---|
| Friendly Wave (single arm) | `162` | `-25` | Raised high and angled softly outward |
| Ta-da / Cheer (both arms up) | `168` | `-45` | Celebratory open V overhead |
| Shock / Hands on head | `175` | `+10` | Hands cupped inward beside ears/temple |
| Power Flex | `160` | `-42` | Muscular victory brace |
| Tantrum V | `170` | `-60` (±`15` oscillation) | Dramatic frantic waving |

---

## 3. The 480 Hz Damped-Spring Solver & Velocity Kick

The defining signature of the **Bounce Style** (`STYLE.md`, `anim.py` lines 244–312) is that animators **do NOT hand-key anticipation or overshoot curves**. Instead, you key **fast, direct linear/smooth transitions** into target poses, and let a per-channel **480 Hz second-order spring ODE with velocity kick** generate organic follow-through, weight, overshoot, and settle overlap automatically.

### 3.1 Differential Equation & Discrete Integrator

Each sprung channel maintains state `(x, v)` chasing the lagged key target `tgt = ch[c].sample(t - lag)`:

```math
v_{k+1} = v_k + \text{kick} \cdot \omega_n \cdot (\text{tgt}_k - \text{tgt}_{k-1}) + \left[ \omega_n^2 (\text{tgt}_k - x_k) - 2 \zeta \omega_n v_k \right] \Delta t
```

```math
x_{k+1} = x_k + v_{k+1} \cdot \Delta t
```

where:
- `omega_n = 2 * pi / period` (`w`) — natural angular frequency (`rad/s`)
- `zeta` — damping ratio (`< 1.0` underdamped/bouncy, `> 1.0` overdamped/heavy)
- `kick` — velocity impulse gain injected whenever target moves (`tgt - prev`), throwing fast keys past `100%` into `135%–155%` overshoot without manual overshoot keys
- `lag` — anticipation/follow-through propagation delay:
  - Default `self.lag`: `root=0, torso=0, lleg=0, rleg=0, head=F30 (1/30s), larm=F30, rarm=F30`
  - Because `head`, `larm`, and `rarm` read targets `33.3 ms` later than `torso`, the torso initiates every dash, turn, or recoil first while the head and limbs drag and whip naturally behind.

### 3.2 Preset Spring Classes (`SPRING_CLASS`) & Channel Defaults (`SPRING_DEFAULT`)

| Class Name | Period (`s`) | `zeta` | `kick` | Character Feel & Use Case |
|---|---|---|---|---|
| `"light"` | `1 / 6.5` (`0.1538 s`, `4.6 fr`) | `0.70` | `1.0` | Crisp, snappy reaction, fast turn, tiny `~5%` overshoot |
| `"std"` | `5 * F30` (`0.1667 s`, `5.0 fr`) | `0.45` | `0.0` | Default limb/head bounce; ~`15%` overshoot, single clean settle wobble |
| `"pop"` | `1 / 3.2` (`0.3125 s`, `9.4 fr`) | `0.55` | `1.8` | Comic/heroic pop, weapon unsheathe, leap/celebration; `~47%` overshoot |
| `"heavy"` | `1 / 2.17` (`0.4608 s`, `13.8 fr`) | `1.28` | `4.55` | Greatsword cleave, monarch impact, body slam; `~55%` launched peak then viscous heavy settle |

Default per-channel mapping (`SPRING_DEFAULT`):
- `root.x`, `root.y`: `None` (exact keyed navigation so characters hit exact floor spots)
- `root.z`: `(5 * F30, 0.5)` (hops and footstep dips cushion smoothly)
- `root.yaw`: `(5 * F30, 0.55)` (turns snap with subtle shoulder follow-through)
- `torso`: `(5 * F30, 0.5)`
- `head`: `(5 * F30, 0.4)` (head has lowest damping → expressive head-nod settle)
- `larm`, `rarm`: `(5 * F30, 0.45)`
- `lleg`, `rleg`: `(5 * F30, 0.55)`

### 3.3 Measured Step Response Curve Table (% of Target Step @ 30 fps)

Measured output percentages `x(fr) / Δtarget * 100` for an instantaneous step at `fr = 0`:

| Frame (`30 fps`) | Time (`ms`) | `std` | `light` | `pop` | `heavy` |
|---:|---:|---:|---:|---:|---:|
| `0` | `0` | `0%` | `0%` | `0%` | `0%` |
| `1` | `33` | `11%` | `28%` | `27%` | `37%` |
| `2` | `67` | `54%` | `79%` | `89%` | `108%` |
| `3` | `100` | `102%` | `105%` | `136%` | `148%` |
| `4` | `133` | **`115%`** (peak) | **`105%`** | **`147%`** (peak) | **`155%`** (peak) |
| `5` | `167` | `106%` | `101%` | `137%` | `150%` |
| `6` | `200` | `98%` | `100%` | `121%` | `142%` |
| `7` | `233` | `97%` | `100%` | `107%` | `135%` |
| `8` | `267` | `99%` | `100%` | `98%` | `128%` |
| `9` | `300` | `100%` | `100%` | `95%` | `123%` |
| `10` | `333` | `100%` | `100%` | `95%` | `119%` |
| `11` | `367` | `100%` | `100%` | `96%` | `115%` |
| `12` | `400` | `100%` | `100%` | `98%` | `112%` |
| `13` | `433` | `100%` | `100%` | `100%` | `110%` *(-> `100%` by fr 25)* |

### 3.4 Switching Springs Mid-Action (`spring_at` & `nospring`)

1. **`a.spring_at(t, channels, spec)`**: Changes the active spring specification from time `t` onward (e.g., switch `["torso", "rarm", "larm"]` to `"heavy"` or `(0.14, 0.36)` right before a clash, then restore `"std"` after `0.45 s`).
2. **`a.nospring(channels, t0, t1)`**: Disables the spring solver inside `[t0, t1]` with a `1.5 fr` (`50 ms`) entry blend. Essential during **hard wall/shield stops, seated poses, or frame-exact sword lock contacts** where spring overshoot would push a fist through a shield or a butt through a chair! Always exits with matched velocity `(nx - x) / dt` so no velocity pop occurs at `t1`.

---

## 4. Pivot Switching, Counter-Swinging Legs, Ease Curves & Ground Contact

### 4.1 Dynamic Torso Pivot (`set_pivot`)

When a character bends from the waist (`pivot = 1.0`, `pivot_z = -1.0`), falls stiffly onto their toes (`pivot = 3.0`), or flips mid-air around their sternum (`pivot = 0.0`), `Actor.set_pivot(t, val)` computes the horizontal displacement of the torso base and shifts all `root.x` / `root.y` keys from `t` onward so the feet or hips remain pinned with zero visual jump:

```python
# Internal offset calculation inside anim.py:
T = _euler(joint_eulers(p)["Torso"])
hx, hy, _ = _mv(T, (0, 0, self.pivot_z))   # default pivot_z = -1.0
dx, dy = -hx * pv, -hy * pv
yw = math.radians(p["root.yaw"])
x += dx * math.cos(yw) - dy * math.sin(yw)
y += dx * math.sin(yw) + dy * math.cos(yw)
```

Usage discipline:
```python
# Always switch pivot ONLY while upright (torso.pitch ~= 0, torso.roll ~= 0)
actor.set_pivot(t, 1.0)   # bend from hips (bow, recoil, dash lean)
actor.set_pivot(t, 3.0)   # pivot around feet (knockback fall, stiff lean)
actor.set_pivot(t, 0.0)   # center of mass (mid-air somersaults)
```

### 4.2 Foot-Planted Lean Compensation (`pitch_legs`)

Setting `actor.pitch_legs = 1.0` adds `+torso.pitch` to both `lleg.swing` and `rleg.swing` **after** spring evaluation (`anim.py` lines 331–334):
```python
if self.pitch_legs:
    k = self.pitch_legs * out["torso.pitch"]
    out["lleg.swing"] += k
    out["rleg.swing"] += k
```
That keeps legs pointing vertically down toward the floor whenever the upper body pitches forward in a dash, shout, or battle crouch—preventing "floating ski feet" where the legs tilt backward into the floor mesh.

### 4.3 Automatic Floor Grounding (`root.ground` & `lowest_point`)

In `Actor.world(t)` (`anim.py` lines 357–360):
```python
z = p["root.z"]
g = max(0.0, min(1.0, p["root.ground"]))
if g > 0:
    z = z - g * lowest_point(eul)
return dict(loc=(x, y, z), yaw=math.radians(p["root.yaw"]), eul=eul, pose=p)
```
`lowest_point(eul)` transforms all 8 corners of the `2 × 1 × 2` Torso box plus all 8 corners of each of the 5 child boxes (`Head`, `Left/Right Arm`, `Left/Right Leg`) into root space and returns the global minimum `Z`.
- **Standing / Running / Fighting**: keep `root.ground = 1.0` so the lowest boot corner kisses `Z = 0.0`.
- **Jumping / Air Slashes**: keep `root.ground = 1.0` and animate `root.z = h(t)` so `h` measures clean clearance above floor.
- **Sitting / Mounted / Knocked Down on Props**: set `root.ground = 0.0` during the sit window and drive `root.z` explicitly from prop seat surface height (`propinfo.seat_height()`).

### 4.4 World Bounds Calculation (`bounds(t, hair=0.6)`)

Before camera framing runs in `shots.py` or collision scanning in `shot_check.py`, `actor.bounds(t)` computes exact posed world-space AABB extrema and world head position:
```python
pts, head = body_points(w["eul"])
# Rotates all 48 extremal R6 corners + Head center by root.yaw and translates by w["loc"]
return dict(
    min=mn,     # (min_x, min_y, min_z)
    max=mx,     # (max_x, max_y, max_z)
    head=hw,    # exact 3D head center for cam.tx / cam.ty / cam.tz & screen-space projection
    top=max(mx[2], hw[2] + 0.6 + hair),  # crown + hair clearance for headroom framing
)
```

---

## 5. Motion Cadence Grid & Layering Architecture (Zero-Stutter Discipline)

### 5.1 Integer Frame-Grid Locking (24 fps Render Compatibility)

At `BOUNCE_FPS = 24`, non-integer cycle periods cause **temporal aliasing (strobing / stuttering feet)** between rendered frames. Lock every locomotion cycle strictly to `24 fps` multiples (`1 fr = 41.67 ms`):

| Gait | 30 fps Equivalent | 24 fps Step Grid | Stride Distance (`studs/step`) | Notes |
|---|---:|---:|---:|---|
| Walk / Stagger / Carry | `5.0 fr` (`0.167 s`) | **`4 fr`** (`0.1667 s`) | `1.0 – 1.8` | Crisp bouncy step every 4 render frames |
| Normal Combat Run | `3.75 fr` (`0.125 s`) | **`3 fr`** (`0.125 s`) | `2.0 – 3.0` | Forward lean `12–18°`, `leg swing ±42°` |
| Scurry / Frenetic Rush | `2.5 fr` (`0.0833 s`) | **`2 fr`** (`0.0833 s`) | `1.8 – 2.5` | Manga dash & frantic panic |
| Heavy March (Armored) | `7.5 fr` (`0.250 s`) | **`6 fr`** (`0.250 s`) | `1.2 – 1.6` | Wait/impact beat for Dread Knight / bosses |

### 5.2 Window Collision Guard (`_is_free`) & Layering Stack

`r6_alive.py` prevents the dreaded **"dual-driver jitter"** bug where `r6_alive` living idle layers fight directly keyed sword swings or walk cycles:

1. **Occupancy Windows**: Every explicit move (`walk`, `run`, `clash`, `slash`, `recoil`, `sit`, `fall`, `turn`) records `(t_start, t_end)` inside `actor._busy_windows`.
2. **`_is_free(occ, t_a, t_b)`**: Checks with a **`±0.06 s` guard margin** before emitting any conversational gesture, listener glance, or impact flinch (`r6_alive.py` lines 163–167).
3. **Additive Layers (`actor.layers`)**: Breathing/weight-shift `living_hold_layer(a, 0.0, dur, amp_deg=1.45)` runs strictly additively (`out[cc] += vv`) with low-frequency sinusoids and automatically ramps down (`weight -> 0`) inside active motion windows.
4. **Minimum Gesture Hold (`>= 0.25 s`) & Phrase Cooldown**: Conversational pose shifts happen on **spoken clause boundaries** spaced `>= 0.45–0.70 s` apart—never randomly every few frames—and armed actors keep their weapon in a stable right-hand guard (`_speaking_pose`) while gesturing with torso, head, and free left hand.

---

## 6. Keying & Camera Rig Quick-Reference API (`anim.py`)

### 6.1 `Actor` Method Summary

| Method | Signature | Behavior |
|---|---|---|
| `key` | `a.key(t, pose_dict, ease="smooth")` | Writes direct channel keys at exact time `t`. |
| `move` | `a.move(t, dur, pose_dict, ease="smooth", hold=True)` | Drops a hold key at `t` from current sampled value, arrives at `t + dur`. Returns `t + dur`. |
| `hold` | `a.hold(t, channels=None)` | Freezes all (or named) channels cleanly at `t`. |
| `set_pivot` | `a.set_pivot(t, value)` | Shifts `root.pivot` (`0.0`, `1.0`, `3.0`) while compensating horizontal `root.x/y`. |
| `spring_at` | `a.spring_at(t, channels, spec)` | Switches channels/groups to `"light"`, `"std"`, `"pop"`, `"heavy"`, `(period, zeta[, kick])`, or `None`. |
| `nospring` | `a.nospring(channels, t0, t1)` | Bypasses springs between `[t0, t1]` (`1.5 fr` entry blend, velocity-matched exit). |
| `face` | `a.face(t, name)` | Keys facial expression decal swap at time `t`. |
| `show` | `a.show(t, on=True)` | Controls actor visibility / teleport disappearance cleanly at `t`. |
| `layer` | `a.layer(fn)` | Registers additive `fn(actor, t) -> dict` evaluated after springs & `pitch_legs`. |
| `prepare` | `a.prepare(duration, rate=480)` | Runs cached 480 Hz spring ODE simulation (`_prep_sig` signature prevents redundant resimulation). |
| `sample` / `world` | `a.sample(t)` / `a.world(t)` | Evaluates final joint pose (`deg`), world `loc=(x,y,z)`, `yaw (rad)`, and Blender Euler triples. |
| `event` | `a.event(t, name, **data)` | Records timeline marker (`"impact"`, `"land"`, `"contact"`) read by SFX, VFX & camera triggers. |

### 6.2 `Camera` Orbit Model (`anim.py` lines 561–620)

`Camera` evaluates 10 spherical orbit + framing channels (`tx, ty, tz, dist, az, el, roll, fov, sx, sy`):
```python
az, el = radians(v["az"]), radians(clamp(v["el"], -85.0, 85.0))
pos = (
    v["tx"] - v["dist"] * sin(az) * cos(el),
    v["ty"] + v["dist"] * cos(az) * cos(el),
    max(CAM_FLOOR, v["tz"] + v["dist"] * sin(el)),
)
```
- `cam.follow(actor, lag=0.0, weight=1.0, start=0.0, end=1e9, axes="xy")`: Dynamically adds lagged actor root motion to `tx/ty/tz`.
- `cam.fstop_fn(t)`: Optional depth-of-field f-stop curve sampled into `bake.json` when `--dof 1` is active.

---

## 7. Verification Checklist for R6 Rig & Bounce Physics

Before accepting any bake in `segs_cpu/*.json`:
1. Confirm `meta.fps == 24` and `meta.spring_rate == 480`.
2. Sample `lowest_point` via `actor.bounds(t)` on every standing beat (`root.ground == 1.0`): `min_z` should read `0.000 ± 0.005` studs.
3. Verify armed actors do NOT clip weapons into their torso (`larm.raise >= 8°` when sheathing/guarding across chest, `rarm.twist` matches weapon `propinfo.py` grip).
4. Inspect slow-motion combat beats at `0.38x–0.45x` time scale: spring overshoot must settle cleanly without oscillating after impact freeze frames (`hitstop`).
5. Confirm `pivot_z = -1.0` and `set_pivot` transitions always occur when `|torso.pitch| < 3°` so roots never jump horizontally across cuts.

→ Next: read [`06_motion_acting_lipsync.md`](./06_motion_acting_lipsync.md) for the full verb catalog and [`07_fight_choreography.md`](./07_fight_choreography.md) for duel state machines.

