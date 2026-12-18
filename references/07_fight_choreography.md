# 07 — Fight Choreography (`sakuga_combat.py`) & `audit_ep26.py`

In early prototypes, characters swung at empty air while facing away from each other or walked right through each other's torsos. `bounce/moves/sakuga_combat.py` + `r6_alive._enforce_duel_facing()` + `audit_ep26.py` eliminate all three defects permanently.

---

## 1. Combat Physics Model (Strict Facing, Zero Overlap, Hitstop)

1. **Strict Mutual Face-to-Face Lock (`dot >= 0.78`)**:
   - Every two-actor combat verb calls `_face_xy(a, t, tx, ty)` using unwrapped shortest-angle deltas (`_unwrap_yaw`).
   - `r6_alive._enforce_duel_facing()` samples every `0.08 s` inside `mode="duel"` beats (even when fighters swap targets mid-beat, e.g. `kaelos -> abyss_g`), purging conflicting `root.yaw` keys if `dot < 0.86` before keying clean turns.
2. **Standoff Floor (`MIN_COMBAT_STANDOFF = 1.56` studs)**:
   - `_lunge_step()` clamps forward approach to `max(0.0, d_cur - 1.56)` so blades meet at sword-length instead of heads clipping into chests. `audit_ep26.py` enforces `< 1.25 m` pass-through errors = `0`.
3. **Zero `@a.layer` Drift (`_key_root_move`)**:
   - Dashing and knockback write direct `root.x, root.y` keys using a nonlinear deceleration curve `1 - (1 - u)**power` (`power=2.4–2.6`), mimicking Coulomb boot-on-stone friction without residual additive drift.
4. **2-Frame Hitstop + Damped Spring Recoil**:
   - At the frame of heavy impact (`24 fps`), joints enter `a.nospring(["torso", "rarm", "larm"], t0, t0 + 0.075)` (~2 frames freeze/impact crush), then snap out with `a.spring_at(t0 + 0.075, ..., (0.16, 0.36))` before easing back to `"std"`.
5. **Automatic Blade Smear Trails**:
   - `_emit_blade_smear()` spawns crisp `0.22 s` translucent `bvfx_slash_wave` arcs (`tier="crimson"` for abyss bosses, `"mortal"`/`"sovereign"` for heroes) right along each strike trajectory.

---

## 2. Combat Verbs (`sakuga_combat.py` / `do` DSL)

| Verb | Parameters (`{"who": ..., "do": ..., ...}`) | Visual Result |
|---|---|---|
| `huss_kata` | `"strike_times": ["w0", "w1", "w2"]`, `"lunge": 0.48`, `"sfx": "huss_blade_shear"`, `"face": "furious"` (or `"at"`, `"strikes": 3`, `"gap": 0.44`) | 3-strike overhead → horizontal spin → rising diagonal kata with COM lunge and blade smears. |
| `exchange_flurry` | `"target": "kaelos"`, `"at": 0.12`, `"exchanges": 2`, `"gap": 0.42`, `"sfx": ...` | Rapid back-and-forth mutual strikes with auto-clamped standoff and alternating stagger/guard poses. |
| `blitz_strike` | `"target": "kaelos"`, `"at": "w11"`, `"dur": 0.26`, `"standoff": 1.65`, `"recoil": 2.9`, `"face": "furious"`, `"sfx": "heavy_iron_clash"` | Explosive dash close → decisive slash → automatic target `knockback_skid` recoil. |
| `blade_clash` | `"target": "vaelkor"`, `"at": "w4"`, `"hold": 2.2`, `"sfx": "heavy_iron_clash"` | Both fighters lock greatswords dead center (`1.84` studs), tremor vibration + spark clash light. |
| `parry_counter` | `"attacker": "tae_min"`, `"at": "w11"`, `"delay": 0.28`, `"recoil": 2.2` | Defender snaps weapon up to deflect incoming strike, waits `delay`, then blasts attacker back. |
| `knockback_skid` | `"at": "w2"`, `"dist": 2.8`, `"dur": 0.44`, `"face": "shock"`, optional `"attacker": "vaelkor"` | Struck fighter skids backward leaning forward to brake with dust clouds while facing attacker. |
| `aerial_cleave` | `"to": [0.0, -1.65]`, `"at": "w10"`, `"dur": 0.68`, `"apex": 4.4`, `"sfx": "huss_heavy"` | Ballistic jump arc up to `apex` studs, plunging cleave + landing shock/crater. |
| `slash` | `"at": "w15"`, `"lunge": 0.55`, `"sfx": "huss_blade_shear"` | Single dramatic follow-through cut. |
| `vanguard_stance` | `"style": "brace" \| "flinch" \| "cheer"`, `"at": "w9"`, `"face": ...` | Crowd reaction (bracing shields against shockwaves, flinching, or cheering). |

---

## 3. Spectator Orientation Rule (`mode="duel"`)

Whenever a beat has `mode="duel"` (e.g., B09–B11 trial, B25–B39 bridge defense, B42–B55 sanctum climax):
- Place bystanders in wide perimeter positions (`r >= 8` studs) facing the fight midpoint (`_face(x, y, mid_x, mid_y)`).
- Do NOT make spectators stand idle facing away (`+y` or `-y` straight down the street): `audit_ep26.py` computes each spectator's dot product toward the live combatant centroid and **fails any beat where `mean_dot < 0.35`**!
- Keep `mode="duel"` set strictly on actual duel beats so non-duel dialogue/training beats aren't mis-scored as spectators ignoring a fight.

---

## 4. Quantitative Pre-Render Gate (`audit_ep26.py`)

Run **before every smoke strip or GPU render**:

```bash
cd "$ITW_STUDIO"
.venv/bin/python townvid/shared/audit_ep26.py --ep 026
```

Must exit **`0`** and verify all 6 checks across all `64` segments:

| Check | Requirement | Ep26 v5 Measured |
|---|---|---|
| Active Motion Windows (`0.8 s` sliding windows) | **100%** (all non-`still_actors` beats move naturally) | `747 / 747` (`100%`) |
| Combat Mutual Facing | `dot >= 0.78` on `>= 90%` of active combat frames | `0` errors |
| Combat Standoff (zero pass-through) | Distance `>= 1.25 m` (`MIN_COMBAT_STANDOFF = 1.56`) | `0` errors |
| Duel Spectator Orientation | Spectators `mean_dot >= 0.35` toward duel midpoint | `0` errors |
| Lip Sync & Faces | Every quoted beat drives valid viseme decals | `29` beats, `0` errors |
| Native Blender VFX | Valid `bvfx_*` kinds, `dur > 0.05 s`, starts inside beat | `156` VFX, `0` errors |
| Slow-Mo Timeline Drift | Smooth `bullet_time` time warping without audio/frame drift | `16` beats, `drift_errs=[]` |

If any segment fails `audit_ep26.py`, fix its `place` coordinates, remove overlapping `turn`/`walk` yaw conflicts, fill missing `do` acting on still windows, or trim overhanging `vfx` durations — never suppress audit checks.
