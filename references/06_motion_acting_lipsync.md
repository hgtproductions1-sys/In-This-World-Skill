# 06 — Motion, Continuous Acting (`r6_alive.py`) & Lip Sync (`lip_sync.py`)

This stage guarantees that **no character stands frozen like a mannequin** and **every spoken quote drives realistic mouth visemes and eye blinks** (`747 / 747` active motion windows, `29` dialogue beats, `0` lip errors on Ep26 v5).

---

## 1. How `r6_alive.py` Eliminates Standing Still

Enable `"r6_alive": True` in `plan.json` (handled by `build_epNNN.py`). When `plan_story.build_beat()` finishes explicit `do` actions, `r6_alive.drive_beat_motion()` fills every remaining actor window:

1. **Potemer Moving Hold (`living_hold_layer`)**:
   - Applies subtle `1.5°` organic sway across torso pitch/roll, head nod/tilt, and arms using **incommensurate prime-frame waves (`47 / 71 / 89` frames)** so idle loops never look like hypnotic metronomes.
   - **Honest Pelvis Counter-Twist**: Outside walking windows, automatically adds `lleg.twist = +0.60 * torso.twist` and `rleg.twist = -0.60 * torso.twist` (clamped `±18°`) so blocky R6 legs never scissor into an awkward X.
2. **Weapon-Ready Guards (`weapon_guard_pose`)**:
   - Greatswords (`black_iron_greatsword`, `sovereign_hwandudaedo`, `astral_greatsword`, `abyssal_monarch_cleaver`), spears (`sun_apostle_spear`), and shields (`aegis_crystal_shield`) automatically lock into balanced two-handed or vanguard guard stances instead of holding weapons like stiff pencils.
3. **Clause-Locked Speaking Gestures (`_speaking_pose`)**:
   - Active speakers use crisp `2.5`-frame travel → spring settle → `1.0–1.6 s` held poses timed to clauses rather than sloppy constant wobbling.
4. **Gaze-Tracking Bystanders (`_listener_react_pose`, `_look_at_xy`)**:
   - Non-speaking cast react toward the active focal point (`head.turn` + weight shift).
5. **Authoritative Stillness Exception (`still_actors`)**:
   - Add `still_actors=["tae_min"]` on rare beats where an arrogant SSS-Rank boss explicitly activates a skill *"without moving a single muscle"* — `still_only=True` scales motion down to `0.42×` breath stillness and is exempted from still-window failures.

---

## 2. Exact `do` Action Verbs (Story & Movement)

Verified schemas from `plan_story.py` and `build_ep26.py`:

| Verb | Schema (`{"who": ..., "do": ..., ...}`) | Notes |
|---|---|---|
| `hold` | `{"who": "seo_jin", "do": "hold", "item": "black_iron_greatsword", "at": 0.0}` | Equips weapon/prop for entire beat (or `"until": "w10"`). Triggers weapon guard pose under `r6_alive`. |
| `walk` / `run` | `{"who": "tae_min", "do": "walk", "to": [1.8, -1.6], "at": "w1"}` | Grounded footwork (`run` keeps stride flowing past end if `stop=False`). |
| `dash` | `{"who": "seo_jin", "do": "dash", "to": [0.0, 0.4], "at": "w0", "dur": 0.30}` | High-speed COM forward burst. |
| `backwards` | `{"who": "tae_min", "do": "backwards", "dist": 1.4, "dur": 1.1, "at": "w11"}` | Backing step while staying facing forward. |
| `turn` | `{"who": "seo_jin", "do": "turn", "yaw": 0.0, "at": "w5"}` | Explicit body reorientation (`yaw` deg). |
| `look` / `nod` | `{"who": "kang", "do": "look", "turn": -18, "nod": 6, "at": "w8"}` | Head glance / nod (`{"who": "seo_jin", "do": "nod", "at": "w9"}`). |
| `point` / `wave` | `{"who": "tae_min", "do": "point", "xy": [0.0, -2.0], "at": "w6"}` | Clear pointing or greeting gesture (`wave` supports `"side": "r"\|"l"`). |
| `cast` | `{"who": "tae_min", "do": "cast", "at": "w7", "face": "grin"}` | Skill-activation arm/torso pose synced with `bvfx_*`. |
| `guard` | `{"who": "seo_yeon", "do": "guard", "at": "w3", "recoil": 0.2, "face": "furious"}` | Shield / blade defensive brace. |
| `kneel` | `{"who": "kang", "do": "kneel", "at": "w2", "face": "pain"}` | Drop to one knee in defeat/exhaustion. |
| `shock` | `{"who": "tae_min", "do": "shock", "at": "w4"}` | Full-body startle recoil + face update. |
| `hop` / `pose` | `{"who": "seo_jin", "do": "pose", "pose": {...}, "at": "w2", "face": "..."}` | Custom joint dict or quick celebration hop. |
| `shield_ally` | `{"who": "seo_jin", "do": "shield_ally", "ally": "cadet_a", "at": "w5", "tag_at": "w11", "face": "pain"}` | Leaps in front of ally, absorbs hit, looks up at branding tag. |
| `clutch_wrist` | `{"who": "tae_min", "do": "clutch_wrist", "at": "w1", "dur": 1.8}` | Grips injured forearm/palm beneath bandage or recoil. |
| `tend_hands` | `{"who": "seo_yeon", "do": "tend_hands", "ally": "seo_jin", "at": 0.05, "dur": 3.8}` | Kneeling/close care animation wrapping knuckles. |
| `tap_holo_panic` | `{"who": "tae_min", "do": "tap_holo_panic", "at": 0.08, "dur": 1.8}` | Repeated frantic taps at locked red `[SYSTEM]` window. |
| `sword_brake_skid` | `{"who": "seo_jin", "do": "sword_brake_skid", "at": 0.04, "dist": 1.6, "dur": 0.56, "glance_at": "w16"}` | Drives greatsword tip into floor to stop a skid, then glances at palm. |
| `lay_weapon_bow` | `{"who": "tae_min", "do": "lay_weapon_bow", "at": "w5", "bow_at": "w13"}` | Sets spear down onto floor and bows head in penance. |

*(For combat verbs — `huss_kata`, `exchange_flurry`, `blitz_strike`, `blade_clash`, `parry_counter`, `knockback_skid`, `aerial_cleave`, `vanguard_stance`, `slash` — see `references/07_fight_choreography.md`.)*

---

## 3. Physics & Anti-Stutter Rules

1. **One `root.yaw` Writer Per Time Window**:
   Never stack `turn`, `walk`, and a combat verb on the same actor across overlapping seconds. Conflicting yaw writers create sawtooth snapping that becomes painfully obvious under `0.16×` bullet-time slow motion.
   - Always unwrap yaw deltas across `±180°` via `_unwrap_yaw(cur, tgt)`.
2. **`spring_at()` Argument Order Pitfall**:
   In custom motion code, `Actor.spring_at` takes `(t, channels_list, spec)` — **time first, joints second** (`a.spring_at(t0 + 0.075, ["torso", "rarm", "larm"], (0.16, 0.36))`), returning to `"std"` after the recoil settles. Passing joints first raises or silently misconfigures channels.

---

## 4. Facial Emotions & Lip Sync (`lip_sync.py`)

`lip_sync.drive_beat_faces_and_lips()` swaps `1024×1024` RGBA decals per frame cleanly:

- **18 Supported Emotions**:  
  `neutral`, `determined`, `angry`, `furious`, `grit`, `smug`, `grin`, `happy`, `joy`, `sad`, `worried`, `pain`, `shock`, `terror`, `teary`, `cry`, `evil`, `awe`.  
  *(Aliases automatically mapped: `love -> awe`, `blushing -> happy`, `sob -> cry`, `scream -> furious`, `sus -> smug`, `dizzy -> pain`.)*
- **Timed Emotion Curves in `beat()`**:
  ```python
  emotions={
      "seo_jin": [(0.0, "furious"), ("w4", "determined")],
      "tae_min": "smug",
  }
  ```
- **1-Frame Anticipation**: Sudden `shock`, `terror`, or `pain` reactions automatically trigger a 1-frame pre-reaction widening/winces cleanly before landing.
- **Speaker Attribution & System Exclusion**:
  - Set `speaker="hero"` (or `heroine`, `rival`, `mentor`, `villain`, `ally`, `mage_ally`) and `dialogue_actor="seo_jin"` whenever `"..."` dialogue appears in `beat["text"]`.
  - When `[SYSTEM]` speaks a quoted prompt (`"[SYSTEM] ERROR: LINK SEVERED!"`), leave `dialogue_actor` unset so no human actor mouths the machine alert.
- **Syllable + RMS Waveform Gate**:
  - Words inside quotes (`"..."`) and martial `"Huss!"` shouts are broken into vowel/bilabial visemes (`m/b/p -> _talk_m`, `o/u/w -> _talk_o`, `e/i/y -> _talk_e`, `a -> _talk_a`).
  - Every frame multiplies viseme openings against the actual `24 Hz` RMS envelope of `audio/vo.wav`, closing the mouth (`<emo>.png`) immediately during natural breaths or pauses.
- **Natural Eye Blinks**: Automatically inserts crisp 2-frame `<emo>_blink.png` frames every `2.9–4.3 s` on calm/attentive holds.
