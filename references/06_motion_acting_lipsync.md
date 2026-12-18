# 06. Motion Verbs, `r6_alive` Acting Layers, Faces & Lip-Sync

> **Purpose:** Complete character performance manual covering all **40+ `plan_story.py` `do` verbs**, the continuous **`r6_alive.py` Potemer living-hold engine** (`747 / 747` active motion windows in Ep26), **108 face decals (`18` emotions × `6` states)**, **1-frame pre-reaction anticipations**, and **RMS-gated 4-viseme syllable lip-sync** (`29` dialogue beats, `0` errors).
> **Canonical Sources:** [`plan_story.py`](../studio/engine_overlay/town-story-engine/bounce/tools/plan_story.py), [`r6_alive.py`](../studio/engine_overlay/town-story-engine/bounce/moves/r6_alive.py), and [`lip_sync.py`](../studio/engine_overlay/town-story-engine/bounce/moves/lip_sync.py).

![R6 Motion Proof](../assets/guidelines/ep26_r6_motion_proof.jpg)
![Faces & Lip Sync Sheet](../assets/guidelines/ep26_v3_faces_lipsync_sheet.jpg)

---

## 1. Complete `plan_story.py` `do` Action Verb Dictionary

Every entry inside a beat's `"do": [...]` list targets `"who"`, triggers at `"at"` (word token `"wN±d"` or float sec), and invokes the bounce physics engine deterministically:

### 1.1 Locomotion & Spatial Navigation Verbs

```python
{"who": "seo_jin", "do": "walk",   "to": [0.0, 0.2],  "at": "w6", "stop": True}   # 4 fr @ 24 fps
{"who": "tae_min", "do": "run",    "to": [8.5, 12.0], "at": "w2", "stop": False}  # 3 fr @ 24 fps, forward pitch
{"who": "cadet_a", "do": "scurry", "to": [-9.0, 6.0], "at": "w0"}                 # 2 fr @ 24 fps panic dash
{"who": "seo_jin", "do": "carry",  "to": [2.0, 0.0],  "at": "w1", "item": "aegis_crystal_shield"}
{"who": "seo_jin", "do": "turn",   "yaw": 180.0,      "at": "w4"}
{"who": "seo_jin", "do": "jump",   "dx": 0.0, "dy": 4.0, "height": 3.5, "at": "w5"}
{"who": "seo_yeon","do": "hop",    "at": "w8"}
```

### 1.2 Falls, Drops, Recoveries & Set Furniture

```python
# CRITICAL: "at" marks the EXACT MOMENT OF IMPACT on fall / drop!
{"who": "tae_min", "do": "fall",      "face": "pain", "direction": 180, "at": "w9"}
{"who": "van_a",   "do": "fall_back", "face": "shock", "at": "w6"}
{"who": "kaelos",  "do": "drop",      "height": 14.0, "at": "w3"}
{"who": "vaelkor", "do": "sink",      "by": 2.5, "slam": True, "at": "w5"}
{"who": "seo_jin", "do": "pop",       "at": "w2"}
{"who": "tae_min", "do": "slide",     "dist": 3.2, "at": "w9+0.15"}
{"who": "van_a",   "do": "backwards", "dist": 2.0, "dur": 0.4, "at": "w4"}
{"who": "seo_jin", "do": "get_up",    "at": "w12"}
{"who": "seo_yeon","do": "help_up",   "target": "seo_jin", "at": "w10"}
{"who": "vaelkor", "do": "sit",       "on": "throne", "at": 0.0}      # sets root.ground=0.0 cleanly at seat height
{"who": "vaelkor", "do": "stand",     "at": "w4"}
{"who": "cadet_b", "do": "lie",       "at": "w6"}
{"who": "seo_jin", "do": "sleep",     "on": "bed", "at": "w0"}
```

### 1.3 Gestures, Props, Expressions & KR Combat Actions

```python
{"who": "seo_jin",  "do": "hold",   "item": "sovereign_hwandudaedo", "at": 0.0}
{"who": "tae_min",  "do": "cast",   "at": "w4", "face": "grin"}
{"who": "seo_jin",  "do": "guard",  "at": "w6", "recoil": 0.15, "face": "determined"}
{"who": "kang",     "do": "pose",   "pose": "arms_crossed", "face": "determined", "at": "w1"}
{"who": "seo_yeon", "do": "look",   "turn": -28, "nod": -6, "at": "w3"}
{"who": "kang",     "do": "nod",    "at": "w7"}
{"who": "cadet_a",  "do": "shock",  "at": "w5"}
{"who": "seo_yeon", "do": "wave",   "side": "r", "at": "w2"}
{"who": "yu_na",    "do": "point",  "xy": [0.0, -4.0], "at": "w4"}
{"who": "tae_min",  "do": "face",   "face": "smug", "at": "w0"}
{"who": "seo_jin",  "do": "give",   "to": "seo_yeon", "item": "chrono_pocketwatch", "at": "w5"}
{"who": "dread",    "do": "hide",   "at": "w11"}     # hides actor via actor.show(t, False)
{"who": "vaelkor",  "do": "show",   "at": "w2"}
{"who": "seo_jin",  "do": "alive",  "until": "w14"}  # forces explicit continuous acting span
```
*(Plus combat verbs `huss_kata`, `slash_combo`, `exchange_flurry`, `blitz_strike`, `blade_clash`, `parry_counter`, `aerial_cleave` documented in [`07_fight_choreography.md`](./07_fight_choreography.md).)*

---

## 2. Continuous Living Acting (`r6_alive.py`) — Zero Static Statues

Rule #3 (`SKILL.md`) is absolute: **no character stands still (`747 / 747 = 100%` active motion windows in Ep26 v5)**. [`r6_alive.py`](../studio/engine_overlay/town-story-engine/bounce/moves/r6_alive.py) layers subtle living motion into every idle or spoken window without fighting combat keys:

### 2.1 Potemer Living Holds & Pelvis Counter-Twist

1. **`living_hold_layer(a, 0.0, dur, amp_deg=1.45, still_only=...)`:** Registers an additive multi-harmonic chest/shoulder/head breathing sway (`amp 1.45°`) that stays below any slow-mo jitter threshold while making every silhouette breathe organically.
2. **Occupancy Guard (`_is_free`):** Every explicit `walk`, `run`, `slash`, or `sit` registers a busy interval inside `occupied`. `_is_free(occ, t_a, t_b)` checks a **`±0.06 s` margin** before emitting conversational weight shifts so living holds never overwrite sword swings!
3. **Pelvis / Leg Counter-Swing (`pitch_legs = 1.0`):** Counter-rotates hip joints by `+torso.pitch` after spring integration so forward chest leans never slide grounded boots into flagstones.

### 2.2 Armed vs Unarmed Conversational Gestures (`_speaking_pose`)

When `"quoted dialogue"` plays on a beat:
- **Unarmed Speaker:** Cycles cleanly across 4 natural clause poses spaced `>= 1.25 s` apart (gentle open palm, assertive right emphasis, sincere chest hand, forward lean) with subtle `torso.twist ±12°` and counter-turned `head.turn`.
- **Armed Speaker (`rarm` holding greatsword/spear/staff):** Locks `rarm` cleanly in steady guard (`rarm.swing 48–64°`, `rarm.raise -10..-12°`) while acting fluidly with **`torso`, `head`, and free `larm`** (`_speaking_pose` lines 208–235)—completely eliminating the buggy "flapping greatsword while talking" glitch!

### 2.3 Secondary Witnesses & Shockwave Flinches (`_listener_react_pose`)

Every bystander (`van_a`, `van_b`, `hunt_*`, `cadet_*`, `seo_yeon`, `kang`) inside a beat automatically:
1. Turns full body (`root.yaw`) via `_orient_to_xy(..., turn_body=True)` directly toward the active speaker or duel midpoint `(fx_s, fy_s)`—never staring blindly at empty arena walls.
2. **Physical Shockwave Reaction (`r6_alive.py` lines 873–887):** Whenever any `impact` / `land` event fires within **`18.0` studs**, spectators physically snap toward `(ix, iy)`, lean backward (`torso.pitch -9.0°, twist -10°`), throw defensive forearms up on crisp `(0.14, 0.36)` springs with `"shock"` faces, and settle back into guard `0.30 s` later!

---

## 3. Expressive Face Pipeline (`18 × 6 = 108` Decals) & Pre-Reaction Anticipation

[`lip_sync.py`](../studio/engine_overlay/town-story-engine/bounce/moves/lip_sync.py) orchestrates facial acting per frame (`drive_beat_faces_and_lips`):

### 3.1 Emotion Timeline Precedence & Context Defaults

1. Explicit `b["emotions"][name]` schedule (supports single string `"furious"` or word-anchored list `[(0.0, "smug"), ("w8", "grin")]`).
2. Direct action `actor.face(t, name)` keyframes merged chronologically (dedup `< 0.025 s`).
3. Contextual fallbacks: crisis beats (`mode="crisis"` or text containing `"severance"`, `"shattered"`, `"bleeding"`) shift allies (`seo_yeon`, `yu_na`, `cadet_a/b`) to `"worried"`; Dawn finale beats (`>= 57`) lift survivors to `"happy"`.

### 3.2 Automatic 1-Frame Pre-Reaction Anticipation (`STYLE.md §8.2`)

Right before any sudden snap from calm into `"shock"`, `"terror"`, `"pain"`, or `"furious"`, `lip_sync.py` automatically inserts **`1` anticipation frame (`antic_dt = max(1/24, dt)`)** of `"worried"` or `"determined"`! That tiny pre-twitch before a hit or betrayal sells explosive comic/anime impact.

### 3.3 Deterministic Natural Blink Scheduler

Actors blink (`<emotion>_blink.png`) once every **`2.9 – 4.3 s`** (`seed = sum(ord(c) for c in name) + beat_idx * 17 + idx_a * 31`), automatically muted during `"shock"`, `"terror"`, `"pain"`, sleeping, `±0.14 s` around combat impact events, or active dialogue spans.

---

## 4. RMS-Gated 4-Viseme Syllable Lip-Sync (`lip_sync.py`)

Ep26 verified **`29` dialogue beats with `0` lip-sync errors** using strict audio gating:

1. **Dialogue Extraction (`_extract_dialogue_spans`):**
   - Reads quoted `"..."` runs attributed via `b["dialogue_actor"]` or `SPEAKER_ROLE_MAP[b["speaker"]]`, or multi-speaker `b["dialogue_spans"] = [{"who": "...", "w0": 0, "w1": 5, "emo": "angry"}]`.
   - **Strictly skips** narrator prose and `[SYSTEM...]` hologram strings (holograms never move human lips!).
   - Assigns standalone `"Huss!"` martial breaths to `seo_jin` with forced `"furious"` mouth open (`["a", "e"]`).
2. **24 Hz RMS Audio Gate:** Reads `_get_vo_rms_envelope(plan.clip, hop_fps=24)`—forcing mouths shut between syllables even if a Whisper word bounding box has trailing quiet padding!
3. **Phoneme-to-Viseme Vowel Cluster Mapper (`word_to_visemes`):**
   - `m`, `b`, `p` onsets, medial boundaries & codas → **`"m"`** (closed pressed lips)
   - `o`, `u`, `"aw"`, `"au"`, `"oo"`, `"ou"` → **`"o"`** (rounded aperture)
   - `a` (non-leading `e`/`i`) & `"huss"` → **`"a"`** (wide jaw open)
   - `e`, `i`, `y` & multi-digit numbers → **`"e"`** (spread smile open)

---

## 5. Exact Engine Implementations & Joint Dictionaries

### 5.1 `weapon_guard_pose` Joint Angles (`r6_alive.py`)

When an actor holds a weapon, spear, or shield, `r6_alive.py` switches to specialized asymmetric combat guards so `rarm` holds steel cleanly while `larm` and `torso` remain expressive:

| Equipment Category | Key Joint Angles (degrees, alternating `variant % 2`) | Why This Pose Works |
|---|---|---|
| **Spear (`SPEAR_ITEMS`)** | `torso.pitch 6..10`, `torso.twist -14..+14`, `rarm.swing 68..84`, `rarm.raise -14..-12`, `larm.swing 24..64` | Royal upright polearm grip clearing head silhouette |
| **Shield (`SHIELD_ITEMS`)** | `torso.pitch 11..14`, `torso.twist +14..-12`, `rarm.swing 82..94`, `rarm.twist 30..34`, `larm.swing 36..54` | Front-angled buckler readiness without torso intersection |
| **Unarmed Default** | `torso.pitch 4`, `torso.twist ±8`, `rarm/larm.swing 14/12`, `rleg/lleg.swing 8/2`, `head.turn ∓6` | Weight-shifted athletic stance instead of stiff A-pose |

### 5.2 Narrative Acting Composites (`r6_alive.py` Lines 274–360)

Complex multi-second acting beats are encapsulated as deterministic Python routines:

- **`_look_at_xy(a, t, ox, oy)`:** Clamps signed azimuth delta `diff = (yw_tgt - yw_cur + 180) % 360 - 180` into `head.turn = clamp(diff * 0.72, -32°, +32°)` and triggers `A.look(a, t, turn=turn_deg, body=0.20)` so heads lead body turns organically.
- **`shield_ally(S, a, ally, t_shatter, t_look_tag, dur_beat)`** *(Ep26 Beat 2)*:
  1. Holds `torso.pitch=18°, rarm/larm.swing=76°/74°, rleg/lleg=22°/10°` shielding cadet.
  2. At `t_shatter`, keys `root.z -> -0.58` (`"out"` ease), pitches chest `34°`, pulls left arm across chest (`larm.swing=96°, larm.twist=48°`), drops right knee (`rleg=54°, lleg=-24°`), fires `barrier_shatter` SFX (`gain=0.72`) + `n=6` dust puff.
  3. At `t_look_tag`, lifts chin upward (`head.nod=-22°, head.turn=6°`) with `"sad"` face gazing at overhead `0 MANA` tag.
- **`clutch_wrist(a, t0, dur=1.6)`** *(Ep26 Beat 10)*: Locks shock posture (`torso.pitch=-8°, rarm/larm=62°/78°, face="shock"`) plus decaying `13.0 Hz` tremor layer (`rarm.swing ±4.2°, larm.swing ±3.5°, rarm.twist ±5.0°`).
- **`tend_hands(S, nurse, hero, t0, dur=4.2)`** *(Ep26 Beat 14)*: Auto-approaches nurse within `1.48` studs along unit direction `(ux, uy)` and mirrors mutual `root.yaw` face-on before kneeling/wrapping knuckles.

### 5.3 Supported Emotion Matrix & Fallback Aliases (`lip_sync.py`)

```python
SUPPORTED_EMOS = {
    "neutral", "determined", "angry", "furious", "grit", "smug", "grin",
    "happy", "joy", "sad", "worried", "pain", "shock", "terror",
    "teary", "cry", "evil", "awe",
}

EMO_ALIAS = {
    "love": "awe", "blushing": "happy", "sob": "cry",
    "scream": "furious", "sus": "smug", "talk": "neutral",
    "dizzy": "pain", "sleep": "sleep", "blank": "blank",
}
```

Any emotion maps dynamically via `resolve_viseme_decal(emo, vis)`:
- `vis == "closed"` → `<emo>`
- `vis == "blink"` → `<emo>_blink` (falls back to `neutral_blink` → `<emo>`)
- `vis in {"a", "e", "o", "m"}` → `<emo>_talk_<vis>` (falls back to `neutral_talk_<vis>`)

### 5.4 Per-Frame RMS-Gated Lip-Sync Loop (`lip_sync.py` Lines 368–418)

Even when Whisper's word box has quiet trailing padding, `_get_vo_rms_envelope` (`92nd` percentile normalization at `24 Hz`) closes the character's mouth immediately during silence:

```python
# Per-frame evaluator inside drive_beat_faces_and_lips():
if is_blink:
    desired = resolve_viseme_decal(base_em, "blink")
elif active_seg is not None:
    vc, fe = active_seg
    talk_em = fe or base_em
    rms = _sample_rms(env, env_fps, T0 + t_rel)
    if rms < 0.095 and talk_em not in ("furious",):
        desired = resolve_viseme_decal(talk_em, "closed")
    else:
        desired = resolve_viseme_decal(talk_em, vc)
else:
    desired = resolve_viseme_decal(base_em, "closed")
```

Notice the intentional exception `talk_em not in ("furious",)`: screams and battle shouts (`"Huss!"`) hold jaw shape cleanly even across sharp reverberation tails, whereas conversational speech snaps shut crisp whenever `rms < 0.095`. Also note the deterministic blink suppressor (`blink_windows` lines `361–366`) disables blinks during `"shock"`, `"terror"`, `"pain"`, `"joy"`, `"sleep"`, `"blank"`, speech windows `(s0 - 0.10 .. s1 + 0.08)`, and within `0.18 s` of physical impacts.

---

## 6. Prop Grip Calibration & Acting Window Verification

### 6.1 Handheld Weapon Orientation (`propinfo.py`)

When an actor executes `{"do": "hold", "item": "..."}`, [`propinfo.py`](../studio/engine_overlay/town-story-engine/bounce/core/propinfo.py) anchors the item's local origin into the right fist (`rarm` space, base `z=0`, forward `+y`) using explicit `(grip, hold_rot)` overrides so heavy greatswords, spears, and lanterns never protrude backward through wrists:

```python
# Examples from propinfo.PROPS (stud dimensions X x Y x Z):
"trophy":   dict(size=(1.58, 1.11, 1.97), hand=True, grip=(0.0, 0.25, -1.65), hold_rot=(0.0, 0.0, 0.0)),
"lifebuoy": dict(size=(2.41, 2.41, 0.57), hand=True, grip=(0.0, 0.0, -2.15), hold_rot=(0.0, 0.0, 0.0)),
"gavel":    dict(size=(1.12, 0.67, 2.11), hand=True, grip=(0.0, -0.35, -1.50)),
```

Wearable accessories prefixed `fx_*` (`fx_wings`, `fx_cape`) carry world-space animation bounding boxes rather than hand grips, preventing `r6_alive.py` from locking `rarm` around a floating wing mesh.

### 6.2 Sliding-Window Motion Verification (`audit_ep26.py` Lines 213–268)

To guarantee `747 / 747` active windows quantitatively, `audit_ep26.py` slides an **`0.8 s` window (`step = 0.6 s`)** over every baked segment (`SEG`) and requires at least one of the following per window:
- Focus actor joint angle delta `>= 1.6°` OR root translation `>= 0.08` studs
- Any scene actor joint delta `>= 3.5°` OR translation `>= 0.14` studs
- Active `_talk_*` viseme key on any visible actor (`has_talk == True`)

If any non-`still_set` window reads flat across `[f0..f1]`, add either a beat `do: "alive"` hold or a subtle dialogue look/gesture!

→ Next: read [`07_fight_choreography.md`](./07_fight_choreography.md) to orchestrate readable Sakuga sword duels with zero facing drift, zero overlaps, and crisp 2-frame hitstop.


