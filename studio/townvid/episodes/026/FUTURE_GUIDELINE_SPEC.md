# Episode 026 Future Production Guideline — Korean Action-Fantasy Benchmark (v4)

**Reference Episode**: `Ep26_One_Million_Mortal_Swings` (`clip = "ep26_mortal_sovereign"`)  
**Master Spec**: `1920x1080` (`16:9` widescreen), `24 FPS` (`12,491` frames), `520.451s` (`8m 40.45s`), `802.84 MB`, H.264 High@L4.1 (`yuv420p`) + AAC `320k`, `-14.0 LUFS` / `-1.8 dBFS`, `0` black frames (`all_gates_passed: true`)

---

## 1. Fight Facing, Standoff & Spectator Spatial Clarity (Zero Ambiguity)
- **Strict Mutual Face-to-Face Eye Lock (`dot >= 0.78`)**:
  - `sakuga_combat.py` (`exchange_flurry`, `blitz_strike`, `blade_clash`, `parry_counter`, `knockback_skid`) and `r6_alive._enforce_duel_facing` (`0.08s` sampling, threshold `dot < 0.86`) purge conflicting stale `root.yaw` keys inside the active combat window before inserting corrective keys — eliminating sawtooth `root.yaw` snap-backs during bullet-time slow-mo.
  - Dynamic multi-opponent scheduling (`r6_alive._extract_duel_links` + `_opp_at`) supports seamless mid-beat target switches (e.g. Beat 36 `seo_jin`: `kaelos -> abyss_g`, Beat 42 `kaelos -> abyss_g`).
- **True `>= 1.25` Stud Melee Standoff & Combatant-Anchored Declipping**:
  - `sakuga_combat.MIN_COMBAT_STANDOFF = 1.56` (`blade_clash` at `1.84` studs, `exchange_flurry` at `1.68` studs) prevents pass-throughs (`Standoff=0 errs`, `>= 1.25m` everywhere).
  - `plan_story.py` anchors `combat_actors` against spectators during AABB declipping and filters false-positive rotated weapon/arm AABB overlaps (`d_root >= 1.38` for `combat_pairs`, `d_root >= 1.72` for non-combat cast pairs) followed by `R6A.reorient_combatants_after_declip`.
- **Duel Spectator Orientation & Unobscured Clashes**:
  - Spectators continuously orient toward the live duel midpoint (`mean_dot >= 0.35`, `Spectators=0 errs`), and tight aura pillars (e.g., Beat 46 `bvfx_aura_pillar` `radius=0.88`) keep both combatants' faces and crossed blades cleanly readable.
  - Reference guideline: `v4_fight_facing_guideline.jpg` & 12-panel proof `v4_combat_cinematography_proof.jpg`.

---

## 2. 3D Movement Physics & Alive R6 Acting (`24 FPS`)
- **Coulomb Braking Trajectories & Forward COM Lunge Lean**:
  - `sakuga_combat._key_root_move` uses `power=2.4–2.6` deceleration curves for dash entries and `knockback_skid`, paired with forward torso pitch lean (`20°–32°`) and trailing arm/leg counterbalance.
- **2-Frame Hitstop -> Damped Physics Spring Recoil**:
  - Strikes lock `nospring` for ~`0.075–0.085s` (`2` frames @ `24fps`) on impact, then release into damped `Actor.spring_at(t, channels, spec)` overshoot (`(0.14, 0.36)` / `(0.15, 0.38)`) and return to `"std"`.
- **Living Hold & Spectator Shockwave Brace**:
  - `r6_alive.living_hold_layer` (`1.45°` weight shift, shoulder breathe, blade sway) eliminates robotic pauses (`824/840` = `98.1%` active motion windows), while nearby spectators trigger spring-damped brace reactions synced to major `impact` / `bvfx_*` shockwaves (`r6_movement_guideline.jpg`, `r6_motion_proof.jpg`).

---

## 3. Dynamic Widescreen Cinematography & Bullet-Time Slow-Mo
- **`zoom_inout` Pulse & `breathe_zoom`**: Combat cameras push in sharply before impact (`+0.36` to `+0.48`) and snap back wider (`-0.22` to `-0.28`) on shockwave release; non-combat story beats hold continuous subtle `breathe_zoom` camera life.
- **3-Stage `bullet_time` (`16` slow-mo beats)**:
  - Beats `[0, 9, 23, 25, 30, 33, 36, 38, 42, 43, 46, 47, 49, 53, 54, 55]` (`drift_errs=[]`) decelerate actor + weather clocks smoothly to `0.14x–0.18x` while sweeping `38°–50°` camera orbit, zoom-in -> zoom-out framing, and shallow bokeh (`--dof 1` with `fstop=1.22` override).
- **3/4 Duel Framing**: `3/4` camera azimuths keep both fighters' silhouettes, blade trajectories, and spectator reactions legible (`v4_cinematography_guideline.jpg`).

---

## 4. Zero-Drift Post-Grade Cinema Transitions & Audio Mastering
- **Atomic In-Place OpenCV Compositing (`townvid/shared/transitions.py`)**:
  - Runs post-vivid-grade directly over `frames_cpu` (`0001.png .. 12491.png`) using `.tmp.png` + `os.replace`, preserving exact `12,491`-frame / `520.451s` VO lip-sync lock while protecting `±4` frames around every `QA` and `THUMB` timestamp:
    - `slash_wipe=8` (`crimson` / `azure_gold` / `gold` diagonal cut sweeps)
    - `whip_pan=8` (high-velocity horizontal directional blur bridges)
    - `crash_zoom=4` (rapid radial push transitions)
    - `dawn_dissolve=6` (cross-dissolve atmospheric scene transitions)
    - `sakuga_impact=6` (`2`-frame high-contrast anime impact flashes)
    - `bullet_optic=937` frames (subtle chromatic border + focal emphasis inside bullet-time windows)
- **Audio & SFX Sync (`master.py`)**:
  - `296` baked/transition foley SFX (`23` transition WAV cues via `whoosh_0`/`whoosh_1`/`huss_blade_shear`/`rune_chime`) + `25` extra story SFX (`320` total SFX events), `8` ambience beds, `9`-phase non-copyrighted orchestral/metal/emotional score, `554` animated lower-third subtitle chunks, `17` floating HUD counters, mastered to `-14.0 LUFS` / `-1.8 dBFS`.
- **Hybrid Colab T4 GPU Pipeline**:
  - Pre-bake `64/64` `bake.json` locally (`24 FPS`, `TSE_ASPECT=16:9`, `CINEMA_HQ=1`), sync light `.tar.gz` (`4.61 MB`) to warm Colab T4 (`blender` runtime), render `12,491` `1280x720` `samples=4` `--dof 1` frames across 3 parallel GPU workers, and pull in `<=35 MB` split tar batches.

---

## 5. v5 Final Release (`467.25s`, `11,214` frames, `all_gates_passed: true`)
- **Voice**: Chatterbox TTS + faster-whisper ASR loop (`townvid/shared/colab_viral_voice.py`, `_decap` all-caps fix, System `min_sim=0.96` / `tries=6`), ASR mean `0.972`, `1356` words.
- **Huss SFX**: CC BY 4.0 Free Sounds Library "huss huss huss" (cold-open hits at `0.07/0.30/0.53s`), credited in `music_credits.md` + `assets/sfx/LICENSES.md`.
- **Shot tuner**: post-motion per-shot search -> `shot_fix_v5.json` applied by `build_ep26._apply_shot_fix()`; full shot check BLOCK/SETBLOCK/CLUTTER/CHECKFAIL = `0` (mild BACK angles only, all `<108°`). Collision JSONs from `tools/export_collide.py`, tag declutter, dome back-face culling.
- **Acting**: still windows filled (motion windows `747/747`), B56 restaged into two singles; facing/standoff/spectator `0`, lip `29` beats / `0` errors, VFX `156` / `0` errors, `16` slow-mo beats `drift_errs=[]`.
- **Readability lighting**: `kr_crimson_severance` / `kr_sovereign_gold_storm` now resolve to `_v5` looks (exposure `0.42`, ambient `1.25`/`1.15`); graded mean luma of crisis/sanctum beats raised from ~`20–35` to ~`45–100` (`v5_readability_lift.jpg`). Rule: keep every hero beat's graded mean `>= ~40` — grading cannot recover true-black renders.
- **Pipeline**: Colab T4 detached daemon (3 workers, 1280x720, samples 4, dof 1), 35 MB batched pulls, rolling `pregrade.py` (join in `1.9` min), `colab_pass2.py` for targeted segment re-renders. Transitions: slash_wipe 8, whip_pan 8, crash_zoom 4, dawn_dissolve 6, sakuga_impact 6, bullet_optic 813 fr. Master: `324` SFX, `8` ambience beds, `9` music phases, `550` subtitle chunks, `17` HUD counters, `-14.0 LUFS` / `-1.8 dBFS`.
