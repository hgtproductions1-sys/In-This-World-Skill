# 05 — Beat DSL (`planlib`) & 3D Spatial Staging

Every episode is authored in a single Python plan builder (`studio/townvid/episodes/NNN/build_epNNN.py`) using helpers from `studio/townvid/shared/planlib.py` and `studio/townvid/shared/fxkit.py`. When executed, it validates token parity against `script.txt` and compiles `plan.json` + `story.py`.

---

## 1. Coordinate System & Facing Helper (`_face`)

The Town Story Engine uses a **right-handed Z-up** stud world:
- `+x`: screen right (when camera sits on `+y` looking toward `-y`)
- `+y`: **forward / camera side** (`yaw = 0°` faces straight toward `+y`)
- `-y`: upstage (into the set)
- `+z`: up (`0.0` = stone floor)

Because `yaw = 0` points toward `+y`, always compute exact actor-to-target yaw with `_face(x, y, tx, ty)`:

```python
def _face(x: float, y: float, tx: float, ty: float) -> list[float]:
    import math
    return [x, y, round(math.degrees(math.atan2(-(tx - x), (ty - y))), 1)]
```

> **Tip**: Never eyeball angles when placing 8–16 characters around a plaza or bridge. Use `_face(x, y, focus_x, focus_y)` for every bystander, guard, and combatant so nobody stares at an empty wall!

---

## 2. Full `beat()` DSL Reference

Signature in `studio/townvid/shared/planlib.py`:

```python
beat(
    text,           # Exact 1-sentence beat string matching script.txt
    set_,           # Set module name e.g. "kr_hunter_citadel"
    place,          # Dict {actor_id: [x, y, yaw]} (optional 4th item = sink_start)
    do=(),          # List of word-locked action dicts executed sequentially
    look="...",     # Lighting look name from bounce/render/sets.py LOOKS
    weather="...",  # Weather preset: storm_rain | crimson_tempest | abyss_ash | golden_dawn
    mode="...",     # Hint for r6_alive / audit: "kata" | "duel" | "story" | "crisis" | "ending"
    focus="...",    # Primary focal actor ID (fallback if shot focus isn't specified)
    life=[2, 2],    # Ambient life density hints [left, right] (keep low/0 in tight action beats)
    slowmo=[...],   # [{"at": "w3", "to": "w6", "factor": 0.18}]
    emotions={...}, # {actor: "determined" | [(0.0, "furious"), ("w4", "determined")]}
    speaker="...",  # Role key: hero | heroine | rival | mentor | ally | mage_ally | villain
    dialogue_actor="...", # Exact actor_id whose mouth moves for quoted "..." speech
    still_actors=[...],   # Actors that hold authoritative stillness (e.g. SSS Baek Tae-Min showcase)
    tags={...},     # Overhead 3D rank tag overrides for this beat (e.g. severed_tags())
    props=[...],    # Custom props / creatures / fxkit GLB props
    vfx=[...],      # Native Blender 3D VFX list ([FX.bvfx_slash(...), ...])
    contacts=[...], # [[["a", "b"], t0, t1], ...] explicit allowed body-contact pairs
    shots=[...],    # List of planlib camera dicts (minimum 2 per beat!)
)
```

Note that `planlib.beat()` automatically promotes any `props` entry whose `"prop"` prefix matches `CREATURE_PREFIXES` (`abyss_titan`, `astral_wisp`, `iron_drake`, `gatekeeper`, ...) into `b["turkeys"]` for animated creature handling.

---

## 3. Word Anchors (`"wN"`) vs Seconds

Never hardcode action or VFX timestamps in raw seconds unless the timing is at `0.0` or relative to beat start. Use **word anchors**:
- `"w0"` = exact start timestamp of the **1st word** of the beat's spoken line (`"w3"` = 4th word).
- `"w7+0.25"` or `FX.off("w7", 0.25)` = 0.25 seconds after word 7 starts.
- `"w12-0.15"` = 0.15 seconds before word 12 starts (anticipation!).

Why word anchors are mandatory:
1. If you regenerate or tweak TTS cadence, word timings in `timings.json` shift, and every sword swing, impact VFX, camera zoom, and eyebrow switch moves with the spoken words automatically.
2. Notice how `"wN"` counts whitespace-split tokens in `beat["text"]` starting at `0`. Verify indices carefully (`len(text.split())` and check word numbers in Python when authoring)!

---

## 4. Spatial Staging Rules

### Rule 1 — Combat & Interaction Standoff
- Keep two fighters at least **`2.0–4.5` studs apart** in initial `place` (`>= 1.56` minimum during close melee) so bodies never clip when lunging.
- Always orient fighters face-to-face (`_face(ax, ay, bx, by)` and `_face(bx, by, ax, ay)`).

### Rule 2 — Extras & Spectators Clear the Lens Corridor
- Place background vanguards, hunters, and cadets on wide outer arcs (`radius >= 7.5–14.0` studs from center) turned toward the duel midpoint (`_face(ex, ey, mid_x, mid_y)`).
- Never park tall extras directly along the camera-to-subject corridor (`y > focus_y + 1.5` around `x ≈ 0`), or `shot_check` will flag `BLOCK`!

### Rule 3 — Avoid Set Obstacles & Pillar Corridors
- Before staging many shots, know your set's pillars, bridge railings, statues, and arches (`setlib/<set>.collide.json`).
- Keep main duel action near open stage clearings (`[-6..+6, -6..+6]`) and split cramped multi-character reactions inside tight geometry (such as arches or throne steps) into **clean alternating singles** (`one(...)` + `snap_close(...)`) rather than forcing a blocked two-shot (lesson learned on Ep26 B56).

### Rule 4 — `write_plan()` Parity Check
At the bottom of `build_epNNN.py`:
1. Call `_apply_shot_fix()` to merge tuned overrides from `shot_fix_v5.json`.
2. Write identical `script.txt` to both `episodes/NNN/` and `CLIP_DIR/`.
3. Call `P.write_plan(..., extra_tags=True)`.
4. Explicitly set `pdata["r6_alive"] = True` in `plan.json` so `r6_alive.py` engages on every beat.
