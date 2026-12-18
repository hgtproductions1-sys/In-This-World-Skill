# 16. Lessons Learned — Ep26 v1→v5 Changelog & 21 Concrete Bug-to-Fix Entries

> **Purpose:** Complete engineering postmortem documenting the progression from rough early prototypes (`v1`–`v3`) through fight-facing overhaul (`v4`) to the locked **Episode 26 v5 (`all_gates_passed: true`)** benchmark (`467.25 s`, `11,214` frames, `0` errors). **Every rule in `SKILL.md` exists because skipping it caused one of the defects below.**
> **Canonical Sources:** [`FUTURE_GUIDELINE_SPEC.md`](../studio/townvid/episodes/026/FUTURE_GUIDELINE_SPEC.md), [`SKILL.md`](../SKILL.md), and engine modules across [`studio/`](../studio/).

---

## 1. Version Evolution Timeline (`v1` → `v5`)

| Version | Breakthrough Focus | Quantitative Impact |
|---|---|---|
| **`v1` Baseline** | Initial R6 rig & story beats | Exposed foot strobing, overhead arm twists, static background statues, and flat lighting |
| **`v2` Bounce Physics & Native VFX** | 24 fps integer gait grids (`anim.py`) + 8 native Blender `bvfx_*` generators (`blender_vfx.py`) replacing opaque `.glb` VFX | Eliminated BVH cache drops; characters stayed clearly visible inside Fresnel domes (`156` VFX) |
| **`v3` Expressions, Lips & Viral Voice** | `18×6 = 108` face decals (`build_expressive_faces.py`), RMS-gated 4-viseme `lip_sync.py`, Chatterbox 500M + `faster-whisper` retry + viral `1.04–1.12×` lift | ASR mean `0.972`, `29` dialogue beats with `0` lip errors, crisp `"Huss!"` hook `< 1.0 s` |
| **`v4` Sakuga Facing & Cinema Optics** | `_enforce_duel_facing`, `MIN_COMBAT_STANDOFF = 1.62`, `2`-fr hitstop + spring recoil, `sakuga_clash` / `bullet_cam` / `32` OpenCV `transitions.py` (`813` optic frames) | Facing / standoff / spectator errors dropped to **`0`**, `16` slow-mo beats `drift_errs=[]` |
| **`v5` Readability & Tuner Lock** | `looks_v5.py` + `colab_pass2.py` dark-set lighting lift + `shot_tuner.py` (`shot_fix_v5.json`) | Hero crisis luma lifted **`20–35` -> `45–100 / 255`**, `BLOCK 0`, `SETBLOCK 0`, `CLUTTER 0`, `-14.0 LUFS` |

---

## 2. Motion & Rig Geometry Fixes (`Bugs #01 – #06`)

### Bug #01 — Feet Stuttering & Strobing in Walks/Runs (`v1` → `v2`)
- **Symptom:** Locomotion appeared choppy and sliding at `24 fps`.
- **Root Cause:** Cycles authored in `30 fps` fractions (`5 fr`, `3.75 fr`) aliased unevenly onto `24 fps` render samples.
- **Fix (`anim.py`):** Snap walks strictly to **`4 fr`** (`0.1667 s`), runs to **`3 fr`** (`0.125 s`), scurries to **`2 fr`**, enable `pitch_legs = 1.0`, and hold `root.ground = 1.0`.

### Bug #02 — Sawtooth `root.yaw` Jitter During Slow-Motion (`Rule #4`)
- **Symptom:** During `0.16×` slow-motion orbits, characters micro-snapped left/right frame-by-frame.
- **Root Cause:** Multiple systems (dialogue facing + `turn` action + combat solver) wrote competing keys to `root.yaw` over overlapping time windows.
- **Fix:** Enforce **one single `root.yaw` authority per window** via `occupied` intervals (`_is_free ±0.06 s`) and explicit yaw slicing in `r6_alive.py`.

### Bug #03 — Idle Breathing Overwriting Combat Swings (`r6_alive.py`)
- **Symptom:** Sword guards twitched unnaturally right before slashes.
- **Fix:** Wrap every conversational gesture inside `_is_free(occ, t_a, t_b)` and restrict idle motion to additive `living_hold_layer(..., amp_deg=1.45)`.

### Bug #04 — Armed Speakers Waving Greatswords Like Noodles
- **Symptom:** While speaking dialogue (`"..."`), heroes whipped `3.5`-stud greatswords wildly through their own heads.
- **Fix (`_speaking_pose` in `r6_alive.py`):** When holding a weapon (`item not in ("phone","camera")`), lock `rarm` firmly in guard (`swing 48–64°`) and animate expressively with `torso`, `head`, and free `larm`.

### Bug #05 — Overhead Arms Twisting Backward Past `90°`
- **Symptom:** Celebratory overhead throws (`swing 168°`) pinched limbs backward into shoulder sockets.
- **Fix (`anim.py`):** Switch limb `JOINT_ORDER` to **`"XZY"`** (Roblox `CFrame.Angles(raise, twist, swing)`) and use `swing = 180 - fwd, raise = -out`.

### Bug #06 — Floating Skis on Forward Battle Leans
- **Symptom:** Characters leaning `+28°` tilted legs backward off flagstones.
- **Fix (`anim.py`):** Call `set_pivot(t, 1.0/3.0)` strictly while upright, enable `pitch_legs = 1.0`, and resolve floor height via `lowest_point(eul)`.

---

## 3. Fight Choreography Fixes (`Bugs #07 – #10`)

### Bug #07 — Duelists Cleaving Empty Air (`v3` → `v4`)
- **Symptom:** Attackers slashed at old spawn coordinates after opponents dodged (`recoil` / `walk`).
- **Fix (`_enforce_duel_facing`):** Sample active duel links every `0.08 s`; whenever `dot < 0.86`, re-key `root.yaw = atan2(-dx, dy)` and reset `head.turn = 0.0`. Also enforce `dot >= 0.78` inside `audit_ep26.py`.

### Bug #08 — Chest-Plates Intersecting Mid-Strike
- **Symptom:** `blitz_strike` carried attackers right through opponents (`0.4` stud overlap).
- **Fix:** Clamp all lunges at **`MIN_COMBAT_STANDOFF = 1.62` studs** (`1.68` in `exchange_flurry`, `1.84` in `blade_clash`, `>= 1.25` audit floor) and run `reorient_combatants_after_declip()` afterward.

### Bug #09 — Rubber-Hose Hits vs Frozen Stiffness (`Rule #5`)
- **Symptom:** Impacts either passed through like foam (`std` spring) or locked dead-stiff (`nospring` too long).
- **Fix:** Hold **`2` frames (`0.085 s` at `24 fps`)** of crisp impact stop (`nospring`), then fire `(0.14, 0.36)` heavy damped spring recoil + camera `kick()`—**never a dead freeze after contact!**

### Bug #10 — Spectators Staring Away From Climax Duels
- **Symptom:** Citadel guards stared idly ahead during explosions right next to them.
- **Fix (`r6_alive.py` lines 857–887):** Turn bystanders toward fight midpoint `(fx_s, fy_s)` and fire automatic backward `"shock"` flinches whenever `impact` fires within `18.0` studs (`0` spectator errors in `audit_ep26.py`).

---

## 4. Voice, Lip-Sync & Audio Fixes (`Bugs #11 – #15`)

### Bug #11 — Mouths Flapping on Narrator Prose & `[SYSTEM]` Alerts
- **Fix (`lip_sync.py`):** Drive visemes **strictly on quoted `"..."` dialogue spans** (`_extract_dialogue_spans`), skipping `[SYSTEM...]` strings and gating `m, o, a, e` shapes on `24 Hz` RMS energy envelope.

### Bug #12 — Missing Comic/Anime Pre-Reaction Bite
- **Fix (`lip_sync.py` line 341):** Insert **`1` frame of pre-reaction anticipation** (`worried`/`determined`) automatically before sharp jumps into `"shock"`, `"terror"`, `"pain"`, or `"furious"`.

### Bug #13 — Neural TTS Spelling Out ALL-CAPS Words (`"ACHIEVED"` -> `"Akeyved"`)
- **Root Cause:** Chatterbox tokenizer reads >3-letter uppercase words phonetically as acronyms or garbled letter runs.
- **Fix (`colab_viral_voice.py`):** Filter voice prompts through `_decap` & `clean_say` (keeping rank tags like `"SSS"`, replacing `"3D"` → `"three-D"`), **plus** run `faster-whisper` GPU retry loop (`<= 4` seeds, `>= 0.90` / `>= 0.96` System threshold -> `0.972` mean).

### Bug #14 — Flat TTS Pacing vs Viral Storytelling Hook
- **Fix:** Clone Edge-neural deep prompt (`AndrewMultilingual -6Hz`), apply **`LIFT` `1.04–1.12×` `resample_poly`** pitch+tempo boost (`0.97×` for ominous villains), and splice CC BY 4.0 `huss_cc_0..2.wav` (`HUSS_STEP=0.23`) at `0.07/0.30/0.53 s` before `"In"` (`0.885 s`).

### Bug #15 — Fake Synthetic `"Huss!"` & Unattributed TikTok Rip Risks (`Rule #8`)
- **Fix:** Never scrape copyrighted TikTok rips! Slice verified **Free Sounds Library CC BY 4.0** (`huss_cut.py`: `380 Hz` HP + envelope gate) and enforce mandatory YouTube description credit (`music_credits.md`), with pure procedural Klatt synth (`build_kr_sfx.py`) available if 0-attribution is required.

---

## 5. VFX, Lighting, Camera & Cloud Execution Fixes (`Bugs #16 – #21`)

### Bug #16 — Opaque Forma `.glb` VFX Blocking Character Faces (`Rule #6`)
- **Fix:** Replace static combat Forma orbs with **native Blender `bvfx_*`** transparent additive shaders (`blender_vfx.py`), keep aura pillars thin (`×0.62` radius, `×0.8` height; e.g. `0.88` radius), and set Fresnel dome centers (`0.03–0.12` alpha).

### Bug #17 — `hide_render` Toggling Crashing Blender EEVEE Render Speed
- **Fix:** Preserve `use_persistent_data = True` by animating inactive VFX scales to `(0, 0, 0)` and light energies to `0.0 W` outside `[f0..f1]`.

### Bug #18 — Dark Crisis Beats Crushed `< 40 / 255` Mean Luma (`Rule #7`)
- **Symptom:** Obsidian Sanctum & Bridge fights read nearly pitch-black on mobile viewports (`luma 20–35`).
- **Fix:** Lift set lighting directly in `looks_v5.py` (`exposure +0.42`, `ambient 1.15–1.25`), run targeted **`colab_pass2.py`** re-render strictly on dark segments (lifting graded luma to **`45–100 / 255`**), *then* grade cleanly with `vivid` LUT.

### Bug #19 — `export_collide.py` Contaminating Second Set Colliders
- **Fix:** Run **`export_collide.py` in a separate Blender process per set** (`for s in ...`).

### Bug #20 — Sakuga Invert Flash Frames Ruins `QA` & `THUMB` Stills
- **Fix (`transitions.py`):** Protect **`±4` frames** around every `QA` and `THUMB` timestamp from high-contrast Sakuga inversion frames (`frame count` unchanged via atomic `.tmp.png -> os.replace`).

### Bug #21 — Long Colab Pulls Killed After `10–25 Min` (`Rule #9`)
- **Fix:** Always launch `colab_setup_start.py` and `loops.sh` detached with **`setsid nohup ... & disown`**, and keep pulled segment tar batches **`<= 35 MB`** inside `loops.sh` alongside live `pregrade.py`.

*(And always obey **Rule #10**: zero edits to `script.txt` text after voicing—`write_plan()` aborts cleanly on single-word mismatch!)*

---

## 6. Worked Before-vs-After Code Diffs (Proven Ep26 Fixes)

### Diff A — Eliminating Slow-Mo `350°` Spin Snap (`sakuga_combat.py`)

```python
# BROKEN (v3): raw subtraction wraps +179° -> -179° through full 358° back-spin!
a.ch["root.yaw"].key(t + 0.05, math.degrees(math.atan2(-(tx - x0), (ty - y0))), "out")

# FIXED (v4/v5): shortest-arc unwrap + pre-key hold + standoff clamp >= 1.56 studs:
def _unwrap_yaw(cur_deg: float, tgt_deg: float) -> float:
    return cur_deg + ((tgt_deg - cur_deg + 180.0) % 360.0 - 180.0)

d_eff = min(dist, max(0.0, d_cur - MIN_COMBAT_STANDOFF)) if dist > 0.0 else dist
```

### Diff B — Preserving Blender `use_persistent_data = True` Across 64 Segments (`blender_vfx.py`)

```python
# BROKEN (v1/v2): keyframing hide_render flushes BVH scene cache on every toggle!
ob.hide_render = True; ob.keyframe_insert("hide_render", frame=f0 - 1)

# FIXED (v5): zero-scale bounds keep GPU mesh geometry warm continuously:
ob.scale = (0.0, 0.0, 0.0)
ob.keyframe_insert("scale", frame=0)
if f0 > 1:
    ob.keyframe_insert("scale", frame=f0 - 1)
ob.keyframe_insert("scale", frame=f1 + 1)
```

### Diff C — Backface Culling Inside Crimson Barrier Domes (`blender_vfx.py`)

```python
# BROKEN (v3/v4): camera inside 28 m sphere hits solid inner red polygon shell:
m.blend_method = "BLEND"

# FIXED (v5): outward normals + backface culling makes interior crystal clear while exterior rim blazes:
m.use_backface_culling = True
m.show_transparent_back = False
```

### Diff D — Silencing Muted Whisper Padding Between Words (`lip_sync.py`)

```python
# BROKEN (v2): leaves jaw flapping wide open on quiet word tails:
desired = resolve_viseme_decal(talk_em, vc)

# FIXED (v3–v5): sample 24 Hz normalized vo.wav RMS envelope before opening mouth:
rms = _sample_rms(env, env_fps, T0 + t_rel)
if rms < 0.095 and talk_em not in ("furious",):
    desired = resolve_viseme_decal(talk_em, "closed")
else:
    desired = resolve_viseme_decal(talk_em, vc)
```

### Diff E — Rescuing Dark Bridge/Sanctum Beats (`looks_v5.py` + `colab_pass2.py`)

```python
# BROKEN (v4): pitch-black shadows (~20-35/255 luma) posterizing in Vivid LUT
LOOKS["kr_crimson_severance"]["exposure"] = 0.0

# FIXED (v5): lift exposure + colored ambient FIRST, then selectively wipe stale segs in colab_pass2.py:
LOOKS["kr_crimson_severance_v5"] = dict(
    LOOKS["kr_crimson_severance"],
    exposure=0.42,
    lift=(0.026, 0.008, 0.018),
    ambient=dict(color="#a86a9a", strength=1.25),
)
```

### Diff F — Preventing Sakuga Impact Flash From Ruining QA Stills (`transitions.py`)

```python
# BROKEN (v3): 2-frame black/gold invert hits frame 128 right when QA still extracts!
_apply_sakuga_impact(frames, imp_fr, protected=set())

# FIXED (v4/v5): protect [fc - 4 .. fc + 4] around every QA & THUMB timestamp:
while any((imp_fr + d) in protected for d in (-1, 0, 1, 2)) and imp_fr + 5 < f1 - 2:
    imp_fr += 5
```

### Diff G — Keeping ASS Captions Clear of Hero Eyes on `16:9` (`master.py`)

```python
# BROKEN (portrait preset pasted into 1920x1080): giant 96px text at MarginV=370 covers chests/faces!
Style: SubPop,Montserrat ExtraBold,96,...,370,1

# FIXED (IS_WIDE layout tuned cleanly for 16:9 widescreen): 62px @ MarginV=66, 24 chars / 3 words:
Style: SubPop,Montserrat ExtraBold,62,...,66,1
```

### Diff H — Trimming Colab Cold-Start Bundles With Regex (`upload_assets.py`)

```python
# BROKEN: tarring entire multi-GB CC0 library causes Colab uploads to hang or OOM!
# FIXED: parse setlib/*.py & world_vista.py with regex and pack ONLY referenced geometry/textures:
for m in re.findall(r'"((?:castle_kit|kaykit_dungeon|...)/[^"]+)"', txt):
    used.add(m)
```

---

## 7. Quick Defect-to-Module Lookup Table

| Symptom Observed | Primary Module to Fix | Rule Enforced |
|---|---|---|
| Sliding / strobing walk cycle | `bounce/core/anim.py` (`F = 1/24`, `4 fr` cycle) | Rule #2 |
| Frozen character during voiceover | `bounce/moves/r6_alive.py` + `do: "alive"` | Rule #3 |
| Fighters back-to-back or intersecting | `bounce/moves/sakuga_combat.py` (`_enforce_duel_facing`) | Rule #4 |
| Silence gap lip flutter or `[SYSTEM]` flap | `bounce/moves/lip_sync.py` (`24 Hz` RMS gate) | Rule #3 / §4 |
| Opaque glowing sphere hiding eyes | `bounce/render/blender_vfx.py` (`fresnel_dome_mat`) | Rule #6 |
| Muddy obsidian characters (`< 40` luma) | `studio/colab/looks_v5.py` + `colab_pass2.py` | Rule #7 |

→ Next: print [`17_episode_checklist.md`](./17_episode_checklist.md) and check off every command and acceptance threshold on your next production.


