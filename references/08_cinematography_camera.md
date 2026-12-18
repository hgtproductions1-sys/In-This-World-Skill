# 08 — Cinematography, Slow-Mo Bullet Time & Transitions

Great Roblox action storytelling feels alive because the camera *reacts* to impacts, tracks eye lines, decelerates into slow motion at peak reveals, and bridges cuts with kinetic motion rather than static security-cam jump cuts.

---

## 1. Camera Rules Per Beat

1. **Minimum Two Shots Per Beat**: Every beat opens with an establishing/action framing shot (`at=0.0`) and cuts/punches into a close reaction, detail, or impact angle anchored to a spoken word (`at="wN"`).
2. **`3/4` Duel Framing (`az` ≈ `±18°`..`±45°`)**: Frame fighters across a diagonal `3/4` axis so both faces, weapon trajectories, and background spectators read simultaneously. Avoid flat `0°` profile shots that hide R6 faces or `180°` back-of-head angles.
3. **Beware Single-Actor `world_az`**:
   - Helper functions for pairs (`two`, `low_hero` with list, `crane_wide`, `orbit_two`, `sakuga_clash`, `whip_to` with list) automatically set `"world_az": True` (azimuth in world space).
   - Single-subject helpers (`one("0.0", "seo_jin", az=18)`) compute `az` **relative to that actor's current `yaw`** unless you pass `world_az=True`! Remember this when placing a lone character turned sideways (`yaw = ±90°`): if `shot_check` reports `BACK`, either use actor-relative `az = -25..+25` or set `world_az=True`.

---

## 2. `planlib.py` Shot Helper Catalog

| Helper | Best Used For | Key Arguments |
|---|---|---|
| `one(at, who, size="medium", az=0.0)` | Clean solo talking / reaction (`size`: `close`, `medium`, `wide`) | `move="push"\|"pull"\|"hold"`, `amount`, `height="ground"\|"high"`, `zoom_inout`, `shake`, `flash` |
| `two(at, [a, b], size="medium", az=18.0)` | Conversation / confrontation standoff (`world_az=True`) | `move`, `amount`, `dutch`, `height` |
| `ots(at, on, over, side="right", size=0.72, fov=52.0)` | Intimate Over-The-Shoulder dialogue (`over` in soft DOF foreground bokeh) | Keep `on` facing toward `over` |
| `low_hero(at, who_or_pair, size="wide", az=-16)` | Towering hero / Solar Judgment / Monarch entrance (`height="ground"`, upward tilt) | `move="push"\|"pull"`, `amount=0.22..0.24` |
| `crane_wide(at, pair, az=0.0)` | Set transitions, 18-cast Citadel assembly, isolation (`size="wide"`, `height="high"`) | `move="pull"`, `amount=0.16` |
| `sakuga_clash(at, pair_or_who, size="medium", az=18, dutch=6.5)` | Kinetic melee clashes (`ground`, `orbit`, Dutch roll tilt, `world_az=True`) | `shake="wN"`, `flash="wM"`, `zoom_inout={...}` |
| `whip_to(at, who, size="medium", direction="auto")` | Fast kinetic whip-pan across fighters or bystanders | Avoid if pillars sit in pan arc (`shot_tuner` auto-drops if blocked) |
| `fly_to(at, from_actor, to_actor, size="medium", az=12.0)` | 3D S-curve camera wrap from speaker to reactor with shallow DOF | Avoid near low arches/pillars (`CLUTTER`/`SETBLOCK` check) |
| `zolly_hero(at, who, zolly_at="wN", dur=1.15, fov_delta=0.38)` | Vertigo dolly-zoom warping background behind shocked/awakening hero | Works best on wide plaza / sanctum depth |
| `bullet_cam(at, who, sm_start="w3", sm_dur=0.90, orbit_deg=42.0, zoom=0.40, bt_zoom_out=-0.28, fstop=1.22)` | Synchronized slow-motion orbital push-in -> shallow DOF -> pull-back | Must pair with beat `slowmo=[...]`! |
| `snap_close(at, who, zoom_at="wN", amount=0.34)` | Crisp 4-frame snap zoom onto eyes/blade/Sys window | High drama punctuation |

---

## 3. Impact Zoom Pulses & `bullet_time` Slow-Mo

### Impact `zoom_inout` Pulse (from `shots.py`)
Attach `zoom_inout` directly to `one(...)` or `sakuga_clash(...)` on punches, parries, and sword kata:

```python
sakuga_clash(
    0.0, "seo_jin", size="medium", az=18, dutch=6.0,
    shake="w1", flash="w2",
    zoom_inout={"at": "w0", "zoom_in": 0.44, "zoom_out": -0.28},
)
```
The camera surges in sharply (`+0.36` to `+0.48`) before the strike lands, holds momentarily through hitstop, and snaps wide (`-0.22` to `-0.32`) to sell shockwave expansion. Non-combat beats use gentle `breathe_zoom` so frames never go sterile.

### Synchronized `slowmo` + `bullet_cam` (12–16 Key Beats)
To trigger smooth anime bullet time (never choppy frame drops!), specify `slowmo` on the beat **and** `bullet_cam` in `shots`:

```python
slowmo=[{"at": "w3", "to": "w6", "factor": 0.18}],
shots=[
    ...,
    bullet_cam("w3", "seo_jin", sm_start="w3", sm_dur=0.90,
               orbit_deg=42.0, zoom=0.40, bt_zoom_out=-0.28, fstop=1.22,
               size="wide", az=-16),
]
```
- Notice how **Blender `--dof 1` must be enabled** at render time so `fstop=1.22..1.35` produces creamy separation behind the blade.
- Do not put bullet time on more than ~`12–16` beats per 64-beat episode, or pacing loses contrast (`Ep26`: 16 beats `[0, 9, 23, 25, 30, 33, 36, 38, 42, 43, 46, 47, 49, 53, 54, 55]`, `drift_errs=[]`).

---

## 4. Zero-Drift Post-Grade Transitions (`transitions.py`)

`studio/townvid/shared/transitions.py` runs inside `cpu_render.py --join-only` after `grade.py` ("vivid") completes:

| Transition Class | Ep26 Count | Effect |
|---|---|---|
| `SLASH_WIPES` | 8 (`crimson`, `azure_gold`, `gold`) | Glowing diagonal katana energy beam slices outgoing -> incoming cut cleanly |
| `WHIP_PANS` | 8 | Directional horizontal motion-blur + chromatic aberration bridge across fast cut boundaries |
| `CRASH_ZOOMS` | 4 | Rapid radial zoom ramp bridging scene escalation |
| `DAWN_DISSOLVES` | 6 | Atmospheric soft cross-dissolve for quiet act transitions & golden sunrise |
| `SAKUGA_IMPACT_BEATS` | 6 | 2-frame high-contrast anime impact flash frames (protected against touching `±4` frames around `QA` / `THUMB`) |
| `bullet_optic` | Automatic over `slowmo` frames (`813` fr in Ep26) | Subtle edge chromatic separation + vignette during bullet time |

**Golden Transition Safety Rules**:
1. **Frame Count Is Sacred**: `transitions.py` edits existing `frames_cpu/%04d.png` **in-place** via `.tmp.png` → `os.replace()`. **Never** insert extra frames or drop frames — doing so breaks word-level VO lip sync downstream!
2. **Episode Customization**: Update the beat index tuples (`SLASH_WIPES`, `WHIP_PANS`, `CRASH_ZOOMS`, `DAWN_DISSOLVES`, `SAKUGA_IMPACT_BEATS`) or parameterize `transitions.py` per episode, and update line 250 of `cpu_render.py` (`getattr(CFG, "CLIP", "")`) if using transitions on a new clip name.
3. **Clean `.tmp.png` Before Retry**: If a transition pass is killed mid-write, remove stray `frames_cpu/*.tmp.png` before re-running `--join-only` so `os.replace` / `glob` never trips on half-written temp files.
