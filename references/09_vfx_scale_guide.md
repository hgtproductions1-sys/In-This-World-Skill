# 09 — Native Blender 3D VFX (`blender_vfx.py`) & Skill-Scale Guide

Effects must visually communicate the **rank hierarchy** of the power system while keeping character faces, bodies, and crossed blades crisp and legible. Tiny 1 m sparkles for an SSS-Rank spell feel cheap; oversized 12 m opaque fog domes over a protagonist hide their expression completely.

---

## 1. Two VFX Pathways in the Engine

| Pathway | Beat Field | Built By | Best For |
|---|---|---|---|
| **Native Blender Shader-Node VFX** (`FX.bvfx_*`) | `vfx=[...]` | `bounce/render/blender_vfx.py` | **Action & Fantasy Hero VFX** (crescent slash waves, SSS solar spear + rune rings, Myth dome + lightning arcs, calamity beam, 16-sword halo vortex, glowing translucent `[SYSTEM]` holo windows, blade-clash bursts, aura pillars). |
| Forma Static/Animated GLB Props (`FX.*`) | `props=[...]` | `assets/forma/fx_*.glb` via `fxkit.py` | Cartoon impact stars, floor shockwaves, hearts, rain clouds, dizzy stars, trailing speed lines, wings/capes (`wings_on`, `cape_on`, `speed_on`), or fallback System windows (`FX.kr_window`). |

Ep26 uses **156 Native `bvfx_*` effects** driven through `FX.bvfx_*` builders in `studio/townvid/shared/fxkit.py`.

---

## 2. Skill-Rank Scale Hierarchy (`bvfx_*`)

Scale geometry linearly with narrative rank:

| Rank / Moment | Builder (`fxkit as FX`) | Dimensions (meters/studs) | Ep26 Reference Parameters |
|---|---|---|---|
| **Mortal / Unranked Kata** | `FX.bvfx_slash` | **3.8–6.5 m** wide crescent | `tier="mortal", width=3.8..4.4, z=2.1, tilt=4..24, dur=0.38..0.52` |
| **Crimson / S-Rank Cut** | `FX.bvfx_slash` | **8.5–10.5 m** wide crescent | `tier="crimson", width=10.5` |
| **Sovereign Awakened Cut** | `FX.bvfx_slash` | **11.0–15.0 m** wide gold-cyan cut | `tier="sovereign", width=11.0..15.0, cross=True` |
| **Ultimate Sky-Splitting Finisher** | `FX.bvfx_slash` | **35.0 m** colossal dual cross slash | `tier="heaven_sever", width=35.0, cross=True` |
| **SSS-Rank Spell Showcase** | `FX.bvfx_solar_judgment` | **18.0 m** celestial spear + **14.0 m** triple rune circle | `height=18.0, diameter=14.0, dur=2.6` (+ 1850 W solar point light!) |
| **Myth-Rank Curse Edict** | `FX.bvfx_severance_dome` | **28.0 m** dome + 3 helical rings + 12 3D crimson bolts | `diameter=28.0, dur=3.0` (uses Fresnel shader + **back-face culling** so cameras inside never clip!) |
| **Monarch Mega-Beam** | `FX.bvfx_calamity_beam` | **24.0 m** long, **3.8 m** wide plasma + twin helices + 6 shock rings | `width=3.8, length=24.0, dur=1.8, core_color="#ffe4e6", outer_color="#ef4444", accent_color="#a855f7"` |
| **16-Sword Ultimate Crown** | `FX.bvfx_sovereign_halo` | **22.0 m** ground vortex + **16** orbiting **3.2–3.75 m** greatswords | `actor="seo_jin", swords=16, vortex_diameter=22.0, halo_radius=4.4, dur=3.6` |
| **Korean `[SYSTEM]` Hologram** | `FX.bvfx_system_holo` | **3.3 m × 1.95 m** floating HUD panel | `mode="blue" \| "gold" \| "red", yaw=0.0, width=3.3, height=1.95, dur=2.6` |
| **Sword Lock Sparks** | `FX.bvfx_clash_burst` | **3.5 m** 18-needle explosion + shock torus | `pos=(x, y, 2.45), radius=3.5, color="#fef08a", dur=0.38` (+ 720 W flash) |
| **Power Aura Pillar** | `FX.bvfx_aura_pillar` | Rank-scaled vertical spiraling plasma | Keep **thin & readable**! (See v5 Readability Rule below) |

---

## 3. Critical VFX Readability Rules (v5 Lessons)

1. **Thin Aura Pillars — Never Wash Out Faces**:
   - In early Ep26 renders, thick aura pillars drowned characters in glowing cyan/gold cones.
   - **Standard rule**: Scale aura pillars to **×0.62 radius (`~0.88–1.35 m`) and ×0.80 height (`~4.5–5.2 m`)** (`radius=0.88` on dual-clash Beat 46) so silhouettes, eyes, and sword grips remain tack-sharp inside the energy glow.
2. **Back-Face Culling on Domes (`fresnel_dome_mat`)**:
   - `bvfx_severance_dome` spans `28 m` across the bridge; cameras frequently orbit inside the dome radius. Keep `use_backface_culling = True` and bright rim Fresnel (`fresnel_dome_mat` in `blender_vfx.py`) so the far horizon shows crackling crimson glass while the camera's near surface stays transparent.
3. **Timing Within Beat Bounds**:
   - Every `bvfx_*` effect MUST satisfy `dur > 0.05 s` and `t_start <= beat_dur + 0.2 s` (`audit_ep26.py` checks all `156` VFX automatically).
   - Anchor `bvfx_slash` / `bvfx_clash_burst` directly to the exact word (`"w0"`, `"w11"`, `"w19"`) or `"wN+0.12"` where the weapon reaches peak extension or impact!
4. **Hologram Placement**:
   - Offset `bvfx_system_holo` slightly right/left and forward (`x + 1.8`, `y + 1.4`, `z = 2.55`, facing camera `yaw = 0.0`) rather than dead-center over the speaker's nose. Never cover the face in medium/close shots!
