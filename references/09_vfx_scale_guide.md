# 09. Native Blender VFX & Rank-Scaled Magic Guide (`blender_vfx.py` + `fxkit.py`)

> **Purpose:** Complete technical manual for spawning, shading, and scaling all **8 native Blender 4.0.2 EEVEE `bvfx_*` procedural effects** via [`fxkit.py`](../studio/townvid/shared/fxkit.py) (`import fxkit as FX`) plus optional **Forma `.glb` props**, obeying strict face-readability (`Rule #6`) and persistent GPU geometry-caching guarantees (`Ep26`: `156` VFX, `0` errors).
> **Canonical Sources:** [`blender_vfx.py`](../studio/engine_overlay/town-story-engine/bounce/render/blender_vfx.py), [`fxkit.py`](../studio/townvid/shared/fxkit.py), and [`audit_ep26.py`](../studio/townvid/shared/audit_ep26.py).

![Blender VFX Scale Guideline](../assets/guidelines/ep26_vfx_blender_guideline.jpg)
![VFX Look-Dev Shader Grid](../assets/guidelines/ep26_vfx_lookdev_grid.jpg)
![Forma VFX Library Catalogue](../assets/guidelines/forma_vfx_library_sheet.jpg)

---

## 1. EEVEE Persistent-Cache & Face-Readability Laws

Legacy opaque Forma `.glb` VFX meshes hid characters' eyes behind solid blobs and flushed Blender's BVH cache whenever toggled via `hide_render`. [`blender_vfx.py`](../studio/engine_overlay/town-story-engine/bounce/render/blender_vfx.py) fixes both problems natively inside `bpy`:

### 1.1 Performance & Shader Guarantees

1. **Zero `hide_render` Keyframing (`use_persistent_data = True`):** Inactive effects key `root.scale = (0.0, 0.0, 0.0)` and `light.energy = 0.0` outside `[f0..f1]` via `_key_zero_bounds(ob, f0, f1)`, keeping GPU buffers `100%` warm across every segment frame.
2. **Additive Translucent Materials (`_setup_eevee_mat`):** Every shader sets:
   - `mat.blend_method = "BLEND"` (or `"OPAQUE"` when `alpha >= 0.995`)
   - `mat.shadow_method = "NONE"`
   - `mat.show_transparent_back = False`
   - `mat["keep_shader"] = True`, `mat["no_haze"] = True` (prevents atmospheric world fog from muting pure neon highlights)
3. **Time-Warp Aware Progress (`_u_act`):** Reads `frames[f - 1]["t_act"]` rather than raw frame index so lightning arcs, orbital halo swords, and sparks slow down smoothly during `0.14–0.18×` `slowmo` windows!
4. **Face Readability Rule (`SKILL.md` Rule #6):** Keep character aura pillars **thin (`×0.62` radius, `×0.8` height; e.g. `radius=0.88`, `height=5.0`)** and keep dome centers ultra-transparent (`center_alpha=0.03–0.12`) so faces, eyes, and lip-sync stay crisp!

---

## 2. Rank-to-Meter Scaling Hierarchy (`L0` → `L5`)

Effect size communicates power progression visually—never drop a `35 m` sky-splitter during Beat 0 training:

| Skill Tier | Narrative Context | Scale / Radius | Ep26 Palette `(Core / Wake / Accent)` | Light Energy |
|---|---|---:|---|---:|
| **`L0` Micro** | Footsteps, sparks, minor hits | `0.2 – 0.8 m` | Steel white / cyan | `0 W` |
| **`L1` Mortal** | `Beat 0–12` storm kata | **`3.8 m`** slash wave | `#ffffff` / `#38bdf8` / `#7dd3fc` | `135 W` |
| **`L2` SSS Rank** | `Baek Tae-Min` solar flex | **`14 m`** rune circle + **`18 m`** pillar | `#fffbeb` / `#facc15` / `#d97706` | `320 W` |
| **`L3` Myth Threat** | `Crimson Severance` & Monarch | **`10.5 m`** slash, **`24–28 m`** beam/dome | `#ffe4e6` / `#ef4444` / `#a855f7` | `220–340 W` |
| **`L4` Sovereign** | `Beat 38–54` Millionth Awaken | **`15.0 m`** slash, **`22.0 m`** vortex, `16` swords | `#ffffff` / `#facc15` / `#38bdf8` | `310 W` |
| **`L5` Finisher** | `Beat 55–56` Heaven Sever | **`35.0 m`** sky-splitting cross wave (`pitch -48°`) | `#ffffff` / `#fde047` / `#38bdf8` | **`420 W`** |

---

## 3. All 8 Native Blender `FX.bvfx_*` Builders (`fxkit.py` → `blender_vfx.py`)

Spawn these inside `beat(..., vfx=[...])` — every `"kind"` string matches `audit_ep26.VALID_BVFX`:

### 3.1 `FX.bvfx_slash` → `"bvfx_slash_wave"`
Twin nested curved crescent ribbons (`215°` solid core + `235°` turbulent plasma wake) + 6–12 trailing spark darts + moving point light. Adds a counter-tilted X-cross crescent automatically when `tier in ("sovereign", "heaven_sever")`:
```python
FX.bvfx_slash("w2", frm=(0.0, -1.5), to=(0.0, 4.2),
              tier="mortal", width=4.4, z=2.1, tilt=-24.0, dur=0.52, cross=None)
# Valid tiers: "mortal" (3.8m) | "crimson" (10.5m) | "sovereign" (15.0m) | "heaven_sever" (35.0m)
```

### 3.2 `FX.bvfx_solar_judgment` → `"bvfx_solar_judgment"`
`18.0 m` solar plasma column + outer sheath (`-300°` spin) + 2 helical ribbons (`+420°`) + `14.0 m` triple counter-rotating floor rune rings + 6 hexagram spokes + 8 volumetric rays + `320 W` solar light:
```python
FX.bvfx_solar_judgment("w4", x=0.0, y=-4.5, z=0.0, height=18.0, diameter=14.0, dur=2.6)
```

### 3.3 `FX.bvfx_severance_dome` → `"bvfx_severance_dome"`
`28.0 m` Myth-Rank crimson Fresnel hemisphere (`center_alpha=0.03`, `rim_alpha=0.72` keeping silhouettes readable inside!) + 3 helical orbit rings + **12 jagged 3D red lightning bolts** chaining outward (`310 W`):
```python
FX.bvfx_severance_dome("w3", x=0.0, y=-3.0, z=0.0, diameter=28.0, dur=3.0)
```

### 3.4 `FX.bvfx_calamity_beam` → `"bvfx_calamity_beam"`
`24.0 m` swirling beam (`frm -> to` quaternion tracked) with inner solid beam + rotating plasma shell (`480°`) + 2 opposing helices (`±560°`) + **6 rushing torus shock rings** + impact blast hemisphere (`340 W`):
```python
FX.bvfx_calamity_beam("w4", frm=(0.0, -4.4, 2.3), to=(0.0, 8.5, 2.1),
                      width=3.8, length=24.0, dur=1.8,
                      core_color="#ffe4e6", outer_color="#ef4444", accent_color="#a855f7")
```

### 3.5 `FX.bvfx_sovereign_halo` → `"bvfx_sovereign_halo"`
Tracks `actor` live frame-by-frame (`_actor_xy_at`), spawning **16 full-size `3.75 m` golden `hwandudaedo` blades** fanned in a `250°` upright mandala halo (`-25°..+205°`) behind shoulders above a **`22.0 m` golden-azure swirling vortex**:
```python
FX.bvfx_sovereign_halo("w2", actor="seo_jin", pos=(0.0, 0.0, 0.0),
                       swords=16, vortex_diameter=22.0, halo_radius=4.4, dur=3.6)
```

### 3.6 `FX.bvfx_system_holo` → `"bvfx_system_holo"`
Translucent 3D floating Korean `[SYSTEM]` hologram panel (`"blue"` | `"gold"` | `"red"`) with glowing bevel perimeter frame, 3 animated internal data bars, pop-in `1.12×` bounce overshoot, and idle float bob:
```python
FX.bvfx_system_holo("w5", x=2.0, y=-1.8, z=2.55, yaw=-15.0,
                    mode="gold", width=3.3, height=1.95, dur=2.4)
```

### 3.7 `FX.bvfx_clash_burst` → `"bvfx_clash_burst"`
`18` radial white-gold spark darts bursting along collision normal + `32`-seg tilted shockwave torus + `190 W` localized flash at blade lock coordinates:
```python
FX.bvfx_clash_burst("w6", x=0.0, y=-0.1, z=2.45, radius=3.5, color="#fef08a", dur=0.38)
```

### 3.8 `FX.bvfx_aura_pillar` → `"bvfx_aura_pillar"`
Rank-scaled spiraling 3-helix plasma aura tracking an `actor` (keep `radius ~0.88–1.35`, `height ~4.8–5.5` so characters remain clearly legible!):
```python
FX.bvfx_aura_pillar("w5", actor="seo_jin", height=5.0, radius=0.88,
                    color="#38bdf8", sub_color="#fde047", dur=2.6)
```

---

## 4. Internal Shader Node Graphs & Optional Forma `props` Helpers

| Material Builder | Shader Nodes (`blender_vfx.py`) | Purpose |
|---|---|---|
| `glow_mat(name, hex, strength, alpha)` | `Emission` + `TransparentBSDF` + `MixShader` | Crisp solid cores (`strength 4.2–7.5`) triggering clean EEVEE bloom |
| `plasma_mat(name, core, outer, strength, alpha, noise_scale)` | `TexCoord(Object)` -> `TexNoise(Detail=3, Rough=0.55)` -> `ColorRamp(0.24..0.76)` -> `Emission` | Organic turbulent energy flames across slash trails & beams |
| `fresnel_dome_mat(...)` | `LayerWeight(Fresnel)` -> `MixShader` | Ultra-clear centers (`0.03–0.12` alpha) with blazing glowing edges |

Optional **Forma `.glb` prop helpers** in `fxkit.py` (`beat(..., props=[FX.holo(...), FX.crater_burst(...)])`):
`impact`, `shock`, `aura`, `speed`, `bolt`, `holo` (`blue/gold/red`), `iron_slash`, `sovereign_slash`, `cross_slash_x`, `crater_burst`, `clash_sparks`, and `sovereign_sword_ring`—automatically named `"fx"` so `r6_alive` never mistakes them for handheld speaker props!

---

## 5. Exact Blender 4.0.2 Shader & Geometry Internals (`blender_vfx.py`)

### 5.1 Backface-Culled Fresnel Shield Shader (`fresnel_dome_mat`, Lines 124–197)

Inside Ep26 Beat 24–30 (`kr_crimson_gate_bridge`), characters fight directly inside a `28.0 m` crimson barrier dome. To prevent an opaque inner wall from filling the camera during close-ups:

```python
def fresnel_dome_mat(name: str, col_rim: str, col_vein: str,
                     strength: float = 6.2, center_alpha: float = 0.06,
                     rim_alpha: float = 0.88):
    # LayerWeight(Facing)^2.4 + Voronoi(DISTANCE_TO_EDGE, Scale=3.8) -> MapRange(center_alpha..rim_alpha)
    # MixShader(TransparentBSDF, Emission(strength=6.2))
    m.use_backface_culling = True          # Camera INSIDE dome sees through walls clearly!
    m.show_transparent_back = False        # Only front rim glow renders from outside
```

### 5.2 Zero-Cache-Flush Persistent Lifecycle (`_key_zero_bounds` & `_key_light_pulse`)

To preserve `scene.render.use_persistent_data = True` across all frames without toggling `hide_render` or `hide_viewport`:

```python
def _key_zero_bounds(ob, f0: int, f1: int) -> None:
    ob.scale = (0.0, 0.0, 0.0)
    ob.keyframe_insert("scale", frame=0)
    if f0 > 1:
        ob.keyframe_insert("scale", frame=f0 - 1)
    ob.scale = (0.0, 0.0, 0.0)
    ob.keyframe_insert("scale", frame=f1 + 1)

def _key_light_pulse(lob, f0: int, f1: int, peak_w: float, pos_fn) -> None:
    # Sharp attack ramp over first 12.5% frames (sin(pi * min(1, u/0.25))),
    # followed by natural power-1.35 decay while tracking blade/beam center
    env = math.sin(math.pi * min(1.0, u / 0.25)) if u < 0.125 else max(0.0, 1.0 - (u - 0.125) / 0.875) ** 1.35
```

### 5.3 Double-Bevel Crescent Mesh Builder (`_crescent_mesh`, Lines 249–280)

Instead of flat textured quads that vanish edge-on, `_crescent_mesh` sweeps `28` segments around `span_deg` (`215°` core / `235°` wake) with `sin(pi * u)^0.72` taper and 4-point diamond cross-sections (`r_lead`, top ridge `+th_loc*0.5`, trailing feather `r_trail`, bottom ridge `-th_loc*0.5`), catching volumetric EEVEE bloom from every orbit camera angle.

---

## 6. Worked `FX.bvfx_*` Beat Staging & Forma Prop Pairing

### 6.1 Ep26 Climax Beat Staging (`build_ep26.py` Pattern)

Combine a wide architectural halo, thin actor aura, and localized blade clash spark without blowing out the foreground face:

```python
vfx=[
    FX.bvfx_sovereign_halo("w1", actor="seo_jin", pos=(0.0, 0.0, 0.0),
                           swords=16, vortex_diameter=22.0, halo_radius=4.4, dur=3.8),
    FX.bvfx_aura_pillar("w2", actor="seo_jin", height=5.0, radius=0.88,
                        color="#38bdf8", sub_color="#fde047", dur=3.0),
    FX.bvfx_clash_burst("w7", x=0.0, y=-0.4, z=2.45, radius=3.5,
                        color="#fef08a", dur=0.40),
],
```

### 6.2 `fxkit.py` Moving Prop Helpers (`wings_track`, `orb`, `wave`)

When adding comic emotions or back-mounted Forma accessories (`beat(..., props=[...])`), [`fxkit.py`](../studio/townvid/shared/fxkit.py) automatically anchors world transforms:

```python
# Tracked wings behind back at WING_BACK = 0.55, WING_Z = 3.5:
FX.wings_track("w0", keys=[(0.0, 0.0, 0.0, 0.0, 0.0), (1.2, 0.0, 6.0, 4.5, 0.0)], s=1.0, flap=0.28)
# Parabolic arc energy orb (lifts +0.6 studs at midpoint):
FX.orb("w2", frm=(0.0, -2.0, 2.5), to=(0.0, 6.0, 2.5), dur=0.7, s0=0.4, s1=1.0, spin=540.0)
# Directional mouth shockwave ring along actor yaw:
FX.wave("w0", x=0.0, y=0.0, z=3.6, yaw=0.0, dur=0.7, s0=0.4, s1=1.6, reach=3.0)
```

### 6.3 Checklist Before Approving VFX Renders

| Check Item | Target Standard | Where Audited |
|---|---|---|
| Every `"kind"` valid | Member of `audit_ep26.VALID_BVFX` | `audit_ep26.py` (`0` VFX errors) |
| Face remains bright inside dome | `center_alpha <= 0.12` + backface culling | `ep26_vfx_lookdev_grid.jpg` |
| Pillar never blocks shoulders | `radius ~0.88–1.35`, `height ~4.8–5.5` | `ep26_smoke_strip.jpg` |
| `slowmo` VFX speed matches actors | Driven by `frames[f - 1]["t_act"]` | Beat `38–55` GPU plates |

---

## 7. Floor Rune Geometry (`_ring_disc_mesh`) & Automated VFX Peak Frame Selection

### 7.1 Procedural Flat Torus Disc (`blender_vfx.py` Lines 283–300)

Floor circles inside `bvfx_solar_judgment` and `bvfx_sovereign_halo` build clean quad strips using `_ring_disc_mesh(name, r_in, r_out, z_h, mat, segs=40)` (`4 * segs` vertices forming sharp rectangular cross-sections rather than pinched single-tri strips), ensuring bright metallic/emission bloom catches angled ground cameras cleanly without z-fighting flagstone geometry.

### 7.2 Automated Look-Dev Peak Frame Picker (`smoke_ep26_v2.py` Lines 45–71)

When building `ep26_vfx_lookdev_grid.jpg`, [`smoke_ep26_v2.py`](../studio/townvid/shared/smoke_ep26_v2.py) picks each segment's peak VFX timestamp automatically using rank priority (`heaven_sever=7`, `severance_dome/calamity_beam=6`, `sovereign_halo/solar_judgment=5`, `slash_wave=4`) evaluated at `t0 + min(0.45 * dur, 0.55)` so multi-frame GPU look-dev probes always capture peak emission intensity rather than empty ramp frames!

→ Next: read [`10_sets_lighting_looks.md`](./10_sets_lighting_looks.md) to verify hero luma (`>= 40/255`), `looks_v5.py` lifts, and `colab_pass2.py` targeted re-renders.


