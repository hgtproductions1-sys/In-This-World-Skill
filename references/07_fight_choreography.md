# 07. Fight Choreography & Sakuga Combat State Machines

> **Purpose:** Engineering specification for choreographing crisp, readable R6 anime sword duels where combatants **always lock eyes face-to-face**, maintain **clean melee separation (`0` pass-throughs)**, strike with **`2`-frame hitstop at `24 fps`**, recoil under **damped heavy springs**, trigger native **3D spark cones & smears**, and pass every [`audit_ep26.py`](../studio/townvid/shared/audit_ep26.py) quantitative check with **`0` errors**.
> **Canonical Sources:** [`sakuga_combat.py`](../studio/engine_overlay/town-story-engine/bounce/moves/sakuga_combat.py), [`r6_alive.py`](../studio/engine_overlay/town-story-engine/bounce/moves/r6_alive.py), and [`audit_ep26.py`](../studio/townvid/shared/audit_ep26.py).

![Fight Facing & Standoff Guideline](../assets/guidelines/ep26_v4_fight_facing_guideline.jpg)
![Sakuga Monarch Clash Proof](../assets/guidelines/ep26_qa_05_sakuga_monarch_blade_clash.jpg)

---

## 1. The Five Non-Negotiable Combat Laws (Ep26 v4 → v5)

Early versions suffered from characters swinging past empty air, intersecting chest-plates at `0.4` studs, or freezing stiffly on clashes. Every fight beat inside `In This World` obeys five mathematical constraints:

| Law | Enforced Threshold | Solver Mechanism (`sakuga_combat.py` / `r6_alive.py`) |
|---|---|---|
| **1. Mutual Face-to-Face Lock** | `dot >= 0.78` audit gate (`< 38.7°`), solver re-snaps whenever **`dot < 0.86`** (`0.08 s` sampling) | `_enforce_duel_facing()` computes `atan2(-dx, dy)` toward live opponent `(bx, by)` and locks `head.turn = 0.0` |
| **2. Anti-Overlap Melee Floor** | Audit minimum `>= 1.25` studs (`1.56` engine floor, **`MIN_COMBAT_STANDOFF = 1.62`**) | `blitz_strike()`, `_lunge_step()`, `exchange_flurry()` (`1.68` studs), and `blade_clash()` (`1.84` studs) clamp stops cleanly short of torso box |
| **3. Two-Frame Hitstop + Spring Recoil** | **`2 fr @ 24 fps`** (`0.075–0.090 s`) freeze on impact, **never a dead freeze afterward** | `nospring(["torso","rarm","larm"], t_hit, t_hit+0.085)` holds peak collision, then `(0.14, 0.36)` heavy spring launches recoil |
| **4. Clean `root.yaw` Single Authority** | Zero conflicting rotation keys in `[t0..t1]` | Never mix `turn`, `alive` body-sways, and `exchange_flurry` on the same window; prevents sawtooth slow-mo flicker |
| **5. Spectator Focus & Post-Declip Lock** | All bystanders watch fight midpoint (`0` errs) | `r6_alive` turns spectators (`_orient_to_xy`) to midpoint + `reorient_combatants_after_declip()` re-locks combatants after any safety nudge |

---

## 2. Combat Action Catalog (`sakuga_combat.py` & `plan_story.py`)

### 2.1 `huss_kata` / `slash_combo` — Martial Storm Training & Chain Strikes

Solo kata or advancing combo sequence (`Beat 0` cold open uses `huss_kata` locked to `["w0", "w1", "w2"]`):

```python
{"who": "seo_jin", "do": "huss_kata", "strike_times": ["w0", "w1", "w2"],
 "lunge": 0.48, "sfx": "huss_blade_shear", "face": "furious"}

# Or general multi-hit combo:
{"who": "seo_jin", "do": "slash_combo", "at": "w1", "hits": 3, "gap": 0.38, "lunge": 0.80, "sfx": "sword_whoosh"}
```

Internal mechanics per strike `k`:
- **Anticipation Lead:** `wind_lead = clamp(dt * 0.42, 0.05, 0.13) s` coils `torso.twist` back before impact timestamp `ts`.
- **Hitstop + Launch:** `nospring(..., ts, ts + min(0.075, dt * 0.28))` followed by crisp `(0.15, 0.38)` heavy spring follow-through.
- **Lunge & VFX:** Steps forward along `forward(yaw)` right before `ts`, fires `dust`, `impact`, tilted blade smear (`width=2.4`), `sfx`, and `a.event(ts, "impact")`.
- **Settle (`+0.24 s`):** Returns cleanly to low balanced guard restoring `"std"` spring after `0.22 s`.

---

### 2.2 `exchange_flurry` — 4-Pattern Alternating Sakuga Blade Exchange

Synchronized close-quarters sword fight (`mode="duel"` recommended) alternating attacker and defender cleanly across **4 anime slash planes (`EXCHANGE_BANK`)**:

```python
{"who": "seo_jin", "do": "exchange_flurry", "target": "kaelos",
 "at": "w0", "exchanges": 3, "gap": 0.44, "sfx": "sword_clash"}
```

| Pattern `k % 4` | Strike Type | Attacker Pose Delta | Defender Block Delta | Smear Tilt |
|---:|---|---|---|---:|
| `0` | Overhead Vertical Cleave | `rarm.swing 156° -> 28°`, `torso.twist -34° -> +34°` | High guard (`rarm 112°`, `larm 80°`, `twist -22°`) | `+24.0°` |
| `1` | Horizontal Side Sweep | `rarm.swing 84° -> 76°`, `raise +32° -> -28°` | Braced lean back (`pitch -14°`, `twist +22°`) | `-12.0°` |
| `2` | Rising Uppercut Slash | `rarm.swing 18° -> 148°` | Diagonal guard (`rarm 78°`, `twist -20°`) | `-32.0°` |
| `3` | Twin-Handed Heavy Crash | `rarm 168°, larm 152° -> 42°/38°` | Crossed two-hand parry (`122° / 108°`) | `+4.0°` |

Notice how `exchange_flurry` weaves geometric footwork automatically: shifts midpoint sideways by `lat = ±0.48` studs on alternate hits while keeping `half_st = 0.84` (`1.68` studs fighter-to-fighter spacing), firing `bvfx_clash_burst` (`#fde047`, `radius=2.8`) on every clang and `heavy_iron_clash` on the final strike!

---

### 2.3 `blitz_strike` — Guided Anime Dash Cleave + Knockback

```python
{"who": "seo_jin", "do": "blitz_strike", "target": "vaelkor",
 "at": "w5", "approach_dur": 0.26, "standoff": 1.62, "recoil": 2.4, "sfx": "huss_heavy"}
```

1. **Coiled Dash (`t_hit - 0.36 s`):** Deep sprint crouch (`torso.pitch 32°`, `rarm -42°`, `rleg 36°`), spawns `dust` burst + `whoosh` SFX.
2. **Guided Intercept (`t_hit - 0.26 -> t_hit - 0.03 s`):** Rockets directly toward target `(tx, ty)`, halting cleanly at `eff_standoff = max(1.62, standoff)` studs *in front of* the defender while snapping defender yaw face-on at `t_hit - 0.12 s`.
3. **Hitstop + Heavy Cleave (`t_hit`):** Locks `nospring(..., t_hit, t_hit+0.085)`, unleashes full downward sweep (`rarm 160° -> 20°`, `width 2.8` smear), and calls **`knockback_skid(S, target, t_hit+0.05, dist=recoil, dur=0.42, face="shock")`**!

---

### 2.4 `blade_clash` — Deadlocked Crossed-Blade Struggle (`16 Hz` Strain)

```python
{"who": "seo_jin", "do": "blade_clash", "target": "vaelkor",
 "at": "w6", "hold": 1.40, "sfx": "heavy_iron_clash"}
```

Locks both fighters symmetrically (`half = 0.92` -> `1.84` studs blade-to-blade spacing), pins heavy lean (`torso.pitch 20°`, `rarm 108°`, `larm 84°`), and drives a **`16 Hz` trembling strain layer** (`rarm.swing ±2.4°`, `torso.pitch ±1.4°`) over `hold_dur` while spawning sparks (`sparkle`) and `dust` craters beneath their locked boots!

---

### 2.5 `parry_counter` & `aerial_cleave` — Defensive Riposte & Meteoric Finisher

- **`parry_counter`:** At `t_parry`, twists defender aside (`torso.roll -7°, rarm.raise -30°`, `sword_clash`), then after `counter_delay=0.34 s` whips through (`torso.twist +34°, +0.72` stud lunge, `huss_heavy`) blasting attacker backward (`knockback_skid`).
- **`aerial_cleave`:** Parabolic leap (`root.z = 4 * apex * u * (1 - u)`, `apex=3.8` studs), mid-air overhead greatsword cock (`rarm 170°, larm 152°`, `face="furious"`), crashing down into a **`3.2`-stud wide `"heaven_sever"` smear**, `n=12` rubble dust plume, and `earth_crater_slam`!

---

## 3. Running `audit_ep26.py` — Hard Gate Before Rendering

Run the quantitative auditor right after `build_epNNN.py`:

```bash
"$ITW_STUDIO/.venv/bin/python" "$ITW_STUDIO/townvid/shared/audit_ep26.py" --ep 026
```

### Exact Ep26 v5 Passing Output Criteria

| Audit Metric | Passing Standard | Ep26 v5 Measured Score |
|---|---|---|
| Continuous Acting Windows | `100%` active motion (`no frozen idle actors`) | **`747 / 747` (`100%`)** |
| Fight Facing & Standoff | `0` backward fighters (`dot >= 0.78`), `0` overlaps (`dist >= 1.25`) | **`0` facing errors, `0` standoff errors** |
| Spectator Focus | `0` bystanders facing wrong direction | **`0` spectator errors** |
| Lip-Sync & Emotions | `0` silent dialogue spans or `[SYSTEM]` flaps | **`29` dialogue beats, `0` errors** |
| Native Blender VFX (`VALID_BVFX`) | Every VFX matches `blender_vfx.py` schema & safe bounds | **`156` `bvfx_*` effects, `0` errors** |
| Slow-Mo Timeline Drift | Zero desync between `slowmo` warps & total audio beat length | **`16` slow-mo beats, `drift_errs=[]`** |

> **Rule:** Never push segments to Colab/RunPod until `audit_ep26.py` exits with code `0` and all error lists read empty!

---

## 4. Physics Math & Code Internals (`sakuga_combat.py`)

### 4.1 Shortest Unwrapped Yaw & Standoff Clamping

Naive `atan2` subtraction wraps around `±180°`, causing characters to spin `350°` backward in slow motion. `sakuga_combat.py` (`lines 26–83`) enforces shortest-arc unwrapping and forward stop clamping on every step:

```python
MIN_COMBAT_STANDOFF = 1.56

def _unwrap_yaw(cur_deg: float, tgt_deg: float) -> float:
    return cur_deg + ((tgt_deg - cur_deg + 180.0) % 360.0 - 180.0)

def _lunge_step(a, t0: float, dist: float, dur: float = 0.20, target=None,
                min_standoff: float = MIN_COMBAT_STANDOFF):
    # Clamp advance distance so attacker stops cleanly outside defender torso box
    d_eff = min(dist, max(0.0, d_cur - min_standoff)) if dist > 0.0 else dist
    return _key_root_move(a, t0, dur, ux * d_eff, uy * d_eff, power=2.6, steps=5)
```

- **`_key_root_move(..., power=2.5, steps=5)`:** Plots explicit root world coordinates (`1 - (1 - u)^power`) with `"linear"` interpolation so `@a.layer` integration never accumulates residual floating-point velocity drift.
- **`knockback_skid(..., power=2.4, steps=6)`:** Aligns struck victim toward attacker `0.03 s` before strike, freezes impact for **`0.075 s`** (`nospring`), applies `(0.16, 0.36)` heavy recoil spring, digs boots forward (`torso.pitch 26°, rleg 32°, lleg -26°`) with 3 staggered dust puffs (`0.06, 0.46, 0.88`), and restores `"std"` spring smoothly at `t0 + dur + 0.25`.

### 4.2 Exact 3-Strike `huss_kata` Joint Angles (`sakuga_combat.py` Lines 161–185)

| Strike | Wind-Up Coil Keyframe | Apex Release Keyframe | Blade Smear Tilt |
|---|---|---|---|
| **1 — Overhead Split** | `torso.pitch -18°`, `twist -24°`, `rarm 168°`, `larm 146°`, `lleg 18°` | `torso.pitch +26°`, `twist +24°`, `rarm 18°`, `larm -26°`, `rleg 30°` | `+6.0°` |
| **2 — Cross-Sweep** | `torso.pitch +14°`, `twist +40°`, `roll +7°`, `rarm.raise +34°` | `torso.pitch +20°`, `twist -40°`, `roll -7°`, `rarm.raise -30°` | `+24.0°` |
| **3 — Sovereign Fang** | `torso.pitch +28°`, `twist -34°`, `rarm 16°`, `larm -24°` | `torso.pitch -10°`, `twist +36°`, `roll +5°`, `rarm 152°`, `rarm.raise -20°` | Diagonal upward cut |

---

## 5. How `audit_ep26.py` Verifies Combat Algebraically

Inside `audit_ep26.py` (`lines 99–280`), every baked segment JSON (`segs_cpu/<idx>/bake.json`) is checked mathematically without running Blender:

1. **Mutual Facing Vector Check (`lines 146–159`):**
   ```python
   ux, uy = dx / dist, dy / dist
   da = (-math.sin(ya)) * ux + math.cos(ya) * uy       # attacker forward dot target
   db = (-math.sin(yb)) * (-ux) + math.cos(yb) * (-uy) # defender forward dot attacker
   if da >= 0.78 and db >= 0.78:
       dots_ok += 1
   # Fails if dots_ok / dots_tot < 0.90 across [t_v0 + 0.08 .. t_end]!
   ```
2. **Standoff Floor (`lines 160–174`):** Samples world `hypot(dx, dy)` on every frame of every combat verb and every full-beat `mode="duel"`. Any frame with `dist < 1.25` studs aborts with `STANDOFF / PASS-THROUGH ERRORS`.
3. **Spectator Focus (`lines 182–211`):** Computes duel centroid `(mx, my)` and checks each non-combatant's forward vector every `max(1, fps // 6)` frames; flags `mean_dot < 0.35`.
4. **Slow-Mo Frame Budget (`line 488`):** Asserts `len(slowmo_segs) >= 15` and `abs(total_frames - round(timings_dur * 24)) <= len(segments) + 2`.

### Expected Clean CLI Output

```text
[audit_ep26] Total Baked Frames (@ 24fps): 11214
[audit_ep26] Motion Windows Active: 747/747 (100.0%)
[audit_ep26] Slow-Mo Bullet-Time Beats (16): [0, 3, 9, 10, 12, ...], drift_errs=[]
[audit_ep26] Fight Facing=0 errs | Standoff=0 errs | Spectators=0 errs
[audit_ep26] Dialogue Beats w/ Lip-Sync Visemes: 29 (lip_errors=0)
[audit_ep26] Native Blender 3D VFX Baked: 156 items, errors=0
[audit_ep26] Phrase & SFX Cues Missing: 0
```

> **Tip (`--wipe-segs`):** Whenever you edit `build_epNNN.py` after a failed GPU smoke test, pass `--wipe-segs` once so stale `segs_cpu/` bakes and `frames_cpu/` PNGs never leak old poses into new renders.

---

## 6. Automated Blade Smear Trails & Multi-Opponent Switching

### 6.1 ` _emit_blade_smear` World Projection (`sakuga_combat.py` Lines 86–105)

Every heavy strike in `huss_kata`, `exchange_flurry`, `blitz_strike`, and `aerial_cleave` projects a `0.22 s` 3D curved wave strictly along the fighter's live facing vector `(-sin(yaw), cos(yaw))` at chest/weapon height (`z = 2.45`), switching color themes automatically (`"crimson"` for bosses/monarchs vs `"mortal"` / `"sovereign"` for heroes):

```python
def _emit_blade_smear(S, actor, t_hit: float, tilt: float = 22.0,
                      width: float = 2.6, tier: str = "mortal") -> None:
    px, py = actor.value("root.x", t_hit), actor.value("root.y", t_hit)
    yw = math.radians(actor.value("root.yaw", t_hit))
    fx, fy = -math.sin(yw), math.cos(yw)
    if "vaelkor" in actor.name or "kaelos" in actor.name or "abyss" in actor.name:
        tier = "crimson"
    S.effect(max(0.0, t_hit - 0.03), "bvfx_slash_wave",
             frm=[px + fx * 0.4, py + fy * 0.4],
             to=[px + fx * 3.0, py + fy * 3.0],
             z=2.45, tier=tier, width=width, tilt=tilt, dur=0.22)
```

### 6.2 Safe Target-Switch Window Clamping (`audit_ep26.py` Lines 121–127)

When one combatant parries Actor A and immediately blitzes Actor B in the same beat, naive full-beat facing checks falsely flag the yaw transition toward B. `audit_ep26.py` automatically clamps each combat interval `(a_id, b_id, t_v0, t_v1)` cleanly `0.05 s` before the next combat verb (`a2 == a_id and b2 != b_id`) begins—so multi-target choreography stays `0` false positives!

### 6.3 Worked Boss Exchange Beat Pattern (`build_ep26.py` Pattern)

```python
# Clean multi-beat boss duel staging with standoff safety + spectator awareness:
mode="duel",
do=[
    {"who": "seo_jin", "do": "hold", "item": "sovereign_hwandudaedo", "at": 0.0},
    {"who": "vaelkor", "do": "hold", "item": "abyssal_monarch_cleaver", "at": 0.0},
    {"who": "seo_jin", "do": "exchange_flurry", "target": "vaelkor", "at": "w0", "exchanges": 3, "gap": 0.44},
    {"who": "seo_jin", "do": "blitz_strike", "target": "vaelkor", "at": "w7", "standoff": 1.62, "recoil": 2.4},
],
# Never mix manual {"do": "turn"} or {"do": "walk"} on seo_jin/vaelkor over [w0..end]!
```

→ Next: read [`08_cinematography_camera.md`](./08_cinematography_camera.md) to pair combat strikes with dynamic camera `zoom_inout` pulses, `bullet_cam` slow-mo orbits, and OpenCV optical transitions.


