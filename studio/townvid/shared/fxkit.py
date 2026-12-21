"""fxkit: drop the Forma 3D VFX models (assets/forma/fx_*.glb, built by build_forma_vfx.py) into a beat.

Every helper returns a plan prop dict for beat(..., props=[...]):
    {"prop": "fx_impact_star", "name": "fx", "pos": [...], "show": "w5", "hide": "w5+0.55",
     "path": [[t, x, y, yaw, z, pitch, scale], ...]}
Times are seconds (float) or word anchors "wN" / "wN+0.3" (resolved by plan_story.at).
The prop name is always "fx" so it is never treated as a spoken/picture prop.

Character yaw convention: yaw 0 faces the camera side (+y). The models that point somewhere
(fx_sound_wave rings along +y, fx_speed_lines trail toward -x) use the same yaw.
"""
from __future__ import annotations

import re

# vertical offset (at scale 1) to put the model's base on the floor (sculta centred fx_aura on its bbox)
Z_BASE = {"fx_aura": 1.39}


def off(t, d: float):
    """t + d seconds, where t may be a number or a word anchor 'wN' / 'wN+0.3'."""
    if isinstance(t, (int, float)):
        return round(float(t) + d, 3)
    m = re.fullmatch(r"w(\d+)([+-][\d.]+)?", str(t).strip())
    if not m:
        raise ValueError("bad time %r" % (t,))
    base = float(m.group(2) or 0.0) + d
    n = m.group(1)
    if abs(base) < 1e-6:
        return "w%s" % n
    return "w%s%+.2f" % (n, base)


def _fx(kind, at, keys, dur, name="fx"):
    """keys: list of (u in 0..1 of dur, x, y, yaw, z, pitch, scale)."""
    path = [[off(at, round(u * dur, 3)), x, y, yaw, z, pitch, s] for (u, x, y, yaw, z, pitch, s) in keys]
    x0, y0, _yaw0, z0 = keys[0][1], keys[0][2], keys[0][3], keys[0][4]
    return {"prop": kind, "name": name, "pos": [x0, y0, z0], "yaw": keys[0][3], "scale": keys[0][6],
            "show": at, "hide": off(at, dur), "path": path}


def impact(at, x, y, z=2.6, dur=0.5, s0=0.25, s1=1.25, spin=35.0, yaw=0.0):
    """Anime hit-spark star (vertical, faces camera): pops big then shrinks a little."""
    return _fx("fx_impact_star", at, [
        (0.0, x, y, yaw, z, 0.0, s0),
        (0.3, x, y, yaw + spin * 0.5, z, 0.0, s1),
        (1.0, x, y, yaw + spin, z, 0.0, s1 * 0.8),
    ], dur)


def shock(at, x, y, dur=0.6, s0=0.3, s1=2.4, z=0.06):
    """Floor shockwave ring expanding out from a landing / slam."""
    return _fx("fx_shockwave", at, [
        (0.0, x, y, 0.0, z, 0.0, s0),
        (0.55, x, y, 20.0, z, 0.0, s1 * 0.85),
        (1.0, x, y, 30.0, z, 0.0, s1),
    ], dur)


def aura(at, x, y, dur=1.6, s=1.0, spin=120.0, z_floor=0.0):
    """Power-up flame crown around a standing character: grows in, pulses, spins."""
    zb = lambda sc: z_floor + Z_BASE["fx_aura"] * sc
    s_a, s_b = s * 0.35, s
    return _fx("fx_aura", at, [
        (0.0, x, y, 0.0, zb(s_a), 0.0, s_a),
        (0.18, x, y, spin * 0.18, zb(s_b * 1.08), 0.0, s_b * 1.08),
        (0.45, x, y, spin * 0.45, zb(s_b * 0.94), 0.0, s_b * 0.94),
        (0.75, x, y, spin * 0.75, zb(s_b * 1.06), 0.0, s_b * 1.06),
        (1.0, x, y, spin, zb(s_b), 0.0, s_b),
    ], dur)


def speed(at, keys, dur, s=1.0, z=0.0):
    """Speed lines trailing a runner. keys: [(u, x, y, yaw_of_motion_deg)] -- the lines trail toward -x of the model,
    so yaw = direction of travel measured like the engine (0 = +x run uses yaw 0)."""
    return _fx("fx_speed_lines", at, [(u, x, y, yw, z, 0.0, s) for (u, x, y, yw) in keys], dur)


def bolt(at, x, y, z=0.0, dur=0.45, s=1.4, yaw=180.0):
    """Lightning bolt (tip at the bottom) slams down from the sky onto x, y."""
    return _fx("fx_lightning", at, [
        (0.0, x, y, yaw, z + 6.0, 0.0, s * 0.6),
        (0.25, x, y, yaw, z, 0.0, s),
        (1.0, x, y, yaw, z, 0.0, s * 1.05),
    ], dur)


def orb(at, frm, to, dur=0.7, s0=0.4, s1=1.0, spin=540.0):
    """Energy ball fired from frm=(x, y, z) to to=(x, y, z), spinning, growing."""
    (x0, y0, z0), (x1, y1, z1) = frm, to
    mid = ((x0 + x1) / 2, (y0 + y1) / 2, max(z0, z1) + 0.6)
    return _fx("fx_energy_orb", at, [
        (0.0, x0, y0, 0.0, z0, 0.0, s0),
        (0.5, mid[0], mid[1], spin / 2, mid[2], 0.0, (s0 + s1) / 2),
        (1.0, x1, y1, spin, z1, 0.0, s1),
    ], dur)


def charge(at, x, y, z=3.0, dur=1.0, s0=0.2, s1=1.1, spin=720.0):
    """Energy ball charging up in place (hands / above head)."""
    return _fx("fx_energy_orb", at, [
        (0.0, x, y, 0.0, z, 0.0, s0),
        (0.7, x, y, spin * 0.7, z, 0.0, s1),
        (1.0, x, y, spin, z, 0.0, s1 * 0.9),
    ], dur)


def rain(at, x, y, z=7.4, dur=2.0, s=1.0):
    """Sad little rain cloud hovering over someone's head (drifts slightly)."""
    return _fx("fx_rain_cloud", at, [
        (0.0, x, y, 0.0, z + 0.6, 0.0, s * 0.6),
        (0.15, x, y, 0.0, z, 0.0, s),
        (0.6, x + 0.15, y, 0.0, z - 0.1, 0.0, s),
        (1.0, x - 0.1, y, 0.0, z, 0.0, s),
    ], dur)


def hearts(at, x, y, z=5.6, dur=1.2, s=0.9):
    """Hearts rising from a hug / happy moment."""
    return _fx("fx_hearts", at, [
        (0.0, x, y, 0.0, z - 0.6, 0.0, s * 0.4),
        (0.3, x, y, 0.0, z, 0.0, s),
        (1.0, x, y, 0.0, z + 1.4, 0.0, s * 1.1),
    ], dur)


def dizzy(at, x, y, z=5.4, dur=1.3, s=1.0):
    """Cartoon stars circling a knocked-out head."""
    return _fx("fx_dizzy_stars", at, [
        (0.0, x, y, 0.0, z, 0.0, s * 0.6),
        (0.2, x, y, 120.0, z, 0.0, s),
        (1.0, x, y, 720.0, z, 0.0, s),
    ], dur)


def wave(at, x, y, z=3.6, yaw=0.0, dur=0.7, s0=0.4, s1=1.6, reach=3.0):
    """Shout / sound-wave rings blasting out from a mouth along the facing direction (yaw 0 = toward camera +y)."""
    import math
    dx, dy = -math.sin(math.radians(yaw)) * reach, math.cos(math.radians(yaw)) * reach
    return _fx("fx_sound_wave", at, [
        (0.0, x, y, yaw, z, 0.0, s0),
        (0.5, x + dx * 0.5, y + dy * 0.5, yaw, z, 0.0, (s0 + s1) / 2),
        (1.0, x + dx, y + dy, yaw, z, 0.0, s1),
    ], dur)


WING_Z = 3.5      # wing centre above the actor's root (shoulder blades)
WING_BACK = 0.55  # studs behind the back


def wings_track(at, keys, s=1.0, flap=0.28):
    """Forma feather wings glued to a flyer's back. keys: [(dt_seconds, x, y, root_z, yaw)] (yaw = actor yaw).
    Adds a gentle flap (scale pulse) between keys. Returns one prop dict."""
    import math
    keys = sorted(keys)
    dur = max(0.05, keys[-1][0])
    out = []
    t = 0.0
    step = 0.14
    k = 0
    while t <= dur + 1e-6:
        while k < len(keys) - 2 and keys[k + 1][0] < t:
            k += 1
        a, b = keys[k], keys[min(k + 1, len(keys) - 1)]
        u = 0.0 if b[0] <= a[0] else max(0.0, min(1.0, (t - a[0]) / (b[0] - a[0])))
        x = a[1] + (b[1] - a[1]) * u
        y = a[2] + (b[2] - a[2]) * u
        z = a[3] + (b[3] - a[3]) * (1 - (1 - u) ** 3)
        yw = a[4] + (b[4] - a[4]) * u
        fx_, fy_ = -math.sin(math.radians(yw)), math.cos(math.radians(yw))
        grow = min(1.0, 0.25 + t / 0.35)
        sc = s * grow * (1.0 + (0.08 if int(round(t / step)) % 2 else -0.04)) if flap else s * grow
        out.append((t / dur, round(x - fx_ * WING_BACK, 3), round(y - fy_ * WING_BACK, 3), round(yw, 1),
                    round(z + WING_Z, 3), 0.0, round(sc, 3)))
        t += step
    return _fx("fx_wings", at, out, dur)


def wings(at, x, y, yaw, h=5.0, rise=0.6, hold=2.0, z0=0.0, s=1.0):
    """Wings for a flyer hovering in place: take-off from z0 to h over `rise` (matches the 'fly' verb), then hover."""
    return wings_track(at, [(0.0, x, y, z0, yaw), (rise, x, y, h, yaw), (rise + hold, x, y, h, yaw)], s=s)


def wings_on(who, at=0.0, until=None, s=1.7, z=3.0, back=0.7, flap=0.06):
    """Forma feather wings riding on an actor's back (engine 'attach': follows walk/run/fly/jump exactly)."""
    d = {"prop": "fx_wings", "name": "fx", "pos": [0.0, 0.0, 0.0], "attach": who, "show": at, "back": back,
         "z": z, "flap": flap, "scale": s}
    if until is not None:
        d["hide"] = until
    return d


def cape_on(who, at=0.0, until=None, z=4.05, back=0.7, pitch=0.0, s=1.15):
    """Lily's red blanket cape (Forma) hanging from an actor's shoulders (engine 'attach')."""
    d = {"prop": "fx_cape", "name": "fx", "pos": [0.0, 0.0, 0.0], "attach": who, "show": at, "back": back,
         "z": z, "pitch": pitch, "scale": s}
    if until is not None:
        d["hide"] = until
    return d


def speed_on(who, at=0.0, until=None, s=1.0, z=0.0):
    """Forma speed lines trailing behind an actor while it runs / flies (engine 'attach', model turned so the
    streaks point backwards along the actor's heading)."""
    d = {"prop": "fx_speed_lines", "name": "fx", "pos": [0.0, 0.0, 0.0], "attach": who, "show": at, "back": 0.3,
         "z": z, "yaw_off": 90.0, "scale": s}
    if until is not None:
        d["hide"] = until
    return d


# ------------------------------------------------------------------ Yearning Love Story 3D Romance VFX (Ep11+)


def puffy_hearts(at, x, y, z=4.95, dur=1.7, s=0.95, spin=42.0):
    """4 volumetric 3D cushion hearts + golden pearls floating gently upward above a character or couple."""
    return _fx("fx_puffy_hearts", at, [
        (0.0, x, y, -spin * 0.3, z - 0.45, 0.0, s * 0.38),
        (0.25, x, y, 0.0, z, 0.0, s),
        (0.65, x, y, spin * 0.55, z + 0.55, 0.0, s * 1.06),
        (1.0, x, y, spin, z + 1.05, 0.0, s * 0.92),
    ], dur)


def sakura(at, x, y, z_floor=0.0, dur=2.3, s=1.05, spin=150.0):
    """16 curved 3D cherry-blossom petals swirling in a double helix around a character or embracing couple."""
    return _fx("fx_sakura_swirl", at, [
        (0.0, x, y, 0.0, z_floor, 0.0, s * 0.45),
        (0.2, x, y, spin * 0.2, z_floor + 0.12, 0.0, s),
        (0.6, x, y, spin * 0.6, z_floor + 0.35, 0.0, s * 1.08),
        (1.0, x, y, spin, z_floor + 0.55, 0.0, s),
    ], dur)


def broken_heart(at, x, y, z=4.9, dur=1.7, s=0.95):
    """Volumetric 3D split crimson heart popping above a heartbroken character and sinking slightly."""
    return _fx("fx_broken_heart", at, [
        (0.0, x, y, -8.0, z + 0.25, 0.0, s * 0.35),
        (0.22, x, y, 6.0, z + 0.35, 0.0, s * 1.08),
        (0.45, x, y, -4.0, z + 0.15, 0.0, s),
        (1.0, x, y, 0.0, z - 0.15, 0.0, s * 0.94),
    ], dur)


def teardrops_on(who, at=0.0, until=None, s=0.95, z=3.95, back=-0.28):
    """Pearlescent 3D teardrops flanking an actor's cheeks (follows walk/sit/turn via engine 'attach')."""
    d = {"prop": "fx_teardrops", "name": "fx", "pos": [0.0, 0.0, 0.0], "attach": who, "show": at, "back": back,
         "z": z, "scale": s}
    if until is not None:
        d["hide"] = until
    return d


def rain_curtain(at, x, y, z=7.45, dur=2.5, s=1.05):
    """3D twilight storm cloud + 18 cylindrical 3D rain streaks hovering overhead (streaks reach z - 2.46)."""
    return _fx("fx_rain_curtain", at, [
        (0.0, x, y, 0.0, z + 0.45, 0.0, s * 0.65),
        (0.16, x, y, 6.0, z, 0.0, s),
        (0.55, x + 0.16, y, -6.0, z - 0.08, 0.0, s * 1.03),
        (1.0, x - 0.12, y, 4.0, z, 0.0, s),
    ], dur)


def starlight(at, x, y, z_floor=0.0, dur=2.2, s=1.05, spin=165.0):
    """2 tilted rose-gold filament rings + 10 3D golden stars orbiting a dusk confession or reunion."""
    return _fx("fx_starlight_halo", at, [
        (0.0, x, y, 0.0, z_floor, 0.0, s * 0.4),
        (0.22, x, y, spin * 0.22, z_floor + 0.1, 0.0, s * 1.06),
        (0.65, x, y, spin * 0.65, z_floor + 0.2, 0.0, s),
        (1.0, x, y, spin, z_floor + 0.28, 0.0, s * 1.04),
    ], dur)


def umbrella_on(who, at=0.0, until=None, s=0.95, z=3.05, back=-0.22):
    """Overhead Forma red_umbrella riding cleanly over an actor's head (canopy sits at z + 2.15*s >= 5.1)."""
    d = {"prop": "red_umbrella", "name": "fx", "pos": [0.0, 0.0, 0.0], "attach": who, "show": at, "back": back,
         "z": z, "scale": s}
    if until is not None:
        d["hide"] = until
    return d


def fly_plane(at, frm, to, dur=1.25, s=1.0, arc=1.0, name="fx"):
    """3D folded white paper_plane with pink heart gliding along a gentle arc from frm=(x,y,z) to to=(x,y,z)."""
    import math
    (x0, y0, z0), (x1, y1, z1) = frm, to
    dx, dy = x1 - x0, y1 - y0
    # paper_plane nose points along local +y; engine yaw 0 = +y, yaw -90 = +x, yaw +90 = -x
    yaw = math.degrees(math.atan2(-dx, dy)) if (abs(dx) + abs(dy)) > 1e-4 else 0.0
    mx, my, mz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, max(z0, z1) + arc
    return _fx("paper_plane", at, [
        (0.0, x0, y0, yaw, z0, -10.0, s * 0.9),
        (0.48, mx, my, yaw + 6.0, mz, 2.0, s),
        (1.0, x1, y1, yaw, z1, 12.0, s),
    ], dur, name=name)


# ------------------------------------------------------------------ Christmas Motif + Yearning Romance 3D VFX & Wearables (Ep16+)


def snowfall(at, x=0.0, y=1.0, z=3.6, dur=3.4, s=1.35, drift_x=0.35, fall_dz=2.2):
    """Volumetric 3D crystalline snowfall curtain drifting gently downward across the scene (soft bokeh under GPU DOF!)."""
    return _fx("fx_snowfall", at, [
        (0.0, x - drift_x * 0.5, y, 0.0, z + fall_dz * 0.55, 0.0, s * 0.92),
        (0.5, x, y, 14.0, z, 0.0, s),
        (1.0, x + drift_x * 0.5, y, 28.0, z - fall_dz * 0.45, 0.0, s * 0.96),
    ], dur)


def xmas_fairy(at, x, y, z_floor=0.0, dur=2.5, s=1.08, spin=160.0):
    """Glowing multicolor Christmas fairy-light bulbs (gold/red/green/ice) & golden wire helix orbiting characters/couples."""
    return _fx("fx_xmas_fairy_swirl", at, [
        (0.0, x, y, 0.0, z_floor, 0.0, s * 0.45),
        (0.22, x, y, spin * 0.22, z_floor + 0.12, 0.0, s * 1.05),
        (0.65, x, y, spin * 0.65, z_floor + 0.28, 0.0, s),
        (1.0, x, y, spin, z_floor + 0.42, 0.0, s * 1.04),
    ], dur)


def frost_heart(at, x, y, z=5.1, dur=1.9, s=0.98):
    """Shattered icy-blue & winter-crimson 3D broken heart with falling frost shards above a heartbroken character."""
    return _fx("fx_frost_broken_heart", at, [
        (0.0, x, y, -8.0, z + 0.25, 0.0, s * 0.35),
        (0.22, x, y, 6.0, z + 0.36, 0.0, s * 1.08),
        (0.48, x, y, -4.0, z + 0.14, 0.0, s),
        (1.0, x, y, 0.0, z - 0.18, 0.0, s * 0.94),
    ], dur)


def bell_chime(at, x, y, z=3.8, dur=1.5, s0=0.42, s1=1.25, spin=140.0):
    """Concentric golden acoustic chime rings + miniature sleigh bells radiating from a ringing bell or wish ornament."""
    return _fx("fx_bell_chime_rings", at, [
        (0.0, x, y, 0.0, z, 0.0, s0),
        (0.35, x, y, spin * 0.35, z + 0.15, 0.0, s1 * 0.92),
        (1.0, x, y, spin, z + 0.35, 0.0, s1),
    ], dur)


def santa_hat_on(who, at=0.0, until=None, s=1.22, z=5.26, back=0.0):
    """Plush Forma 3D Santa hat riding on an R6 character's head (follows walk/run/sit/hug via engine 'attach')."""
    d = {"prop": "santa_hat", "name": "fx", "pos": [0.0, 0.0, 0.0], "attach": who, "show": at, "back": back,
         "z": z, "scale": s}
    if until is not None:
        d["hide"] = until
    return d


def scarf_on(who, at=0.0, until=None, s=0.94, z=3.86, back=0.0):
    """Chunky crimson & cream Forma 3D winter knit scarf wrapped cleanly around an R6 character's neck ('attach')."""
    d = {"prop": "winter_scarf", "name": "fx", "pos": [0.0, 0.0, 0.0], "attach": who, "show": at, "back": back,
         "z": z, "scale": s}
    if until is not None:
        d["hide"] = until
    return d


def antlers_on(who, at=0.0, until=None, s=0.98, z=4.98, back=-0.04):
    """Festive Forma 3D reindeer antlers headband with holly berries riding on an R6 character's head ('attach')."""
    d = {"prop": "reindeer_antlers", "name": "fx", "pos": [0.0, 0.0, 0.0], "attach": who, "show": at, "back": back,
         "z": z, "scale": s}
    if until is not None:
        d["hide"] = until
    return d


# ------------------------------------------------------------------ Action & Magical 3D Anime/Manhwa VFX & Wearables (Ep21+)


def magic_circle_gold(at, x, y, z_floor=0.04, dur=2.2, s0=0.32, s1=1.25, spin=180.0):
    """Triple concentric golden arcane rune circle spinning and expanding beneath a caster."""
    return _fx("fx_magic_circle_gold", at, [
        (0.0, x, y, 0.0, z_floor, 0.0, s0),
        (0.22, x, y, spin * 0.22, z_floor, 0.0, s1 * 1.04),
        (0.75, x, y, spin * 0.75, z_floor, 0.0, s1),
        (1.0, x, y, spin, z_floor, 0.0, s1 * 0.92),
    ], dur)


def magic_circle_violet(at, x, y, z_floor=0.04, dur=2.4, s0=0.35, s1=1.35, spin=-180.0):
    """Shadow Monarch dark-violet & cyan summoning sigil erupting on the floor."""
    return _fx("fx_magic_circle_violet", at, [
        (0.0, x, y, 0.0, z_floor, 0.0, s0),
        (0.20, x, y, spin * 0.20, z_floor, 0.0, s1 * 1.06),
        (0.80, x, y, spin * 0.80, z_floor, 0.0, s1),
        (1.0, x, y, spin, z_floor, 0.0, s1 * 0.90),
    ], dur)


def sword_slash(at, frm, to, dur=0.55, s0=0.65, s1=1.35, z=1.15):
    """Electric-cyan & white-hot anime crescent blade wave flying from frm=(x,y) to to=(x,y)."""
    import math
    (x0, y0), (x1, y1) = frm[:2], to[:2]
    dx, dy = x1 - x0, y1 - y0
    yaw = math.degrees(math.atan2(-dx, dy)) if (abs(dx) + abs(dy)) > 1e-4 else 0.0
    return _fx("fx_sword_slash_crescent", at, [
        (0.0, x0, y0, yaw, z, 0.0, s0),
        (0.45, (x0 + x1) * 0.5, (y0 + y1) * 0.5, yaw, z + 0.1, 0.0, s1),
        (1.0, x1, y1, yaw, z + 0.15, 0.0, s1 * 1.08),
    ], dur)


def crimson_slash(at, frm, to, dur=0.60, s0=0.70, s1=1.45, z=1.15):
    """Blood-moon crimson-gold boss cleave crescent wave flying from frm=(x,y) to to=(x,y)."""
    import math
    (x0, y0), (x1, y1) = frm[:2], to[:2]
    dx, dy = x1 - x0, y1 - y0
    yaw = math.degrees(math.atan2(-dx, dy)) if (abs(dx) + abs(dy)) > 1e-4 else 0.0
    return _fx("fx_crimson_slash", at, [
        (0.0, x0, y0, yaw, z, 0.0, s0),
        (0.45, (x0 + x1) * 0.5, (y0 + y1) * 0.5, yaw, z + 0.12, 0.0, s1),
        (1.0, x1, y1, yaw, z + 0.18, 0.0, s1 * 1.10),
    ], dur)


def mana_pillar(at, x, y, z_floor=0.0, dur=1.8, s0=0.30, s1=1.25, spin=240.0):
    """Towering 5.4m vertical awakening mana beam + 3 spinning golden helix rings."""
    return _fx("fx_mana_pillar", at, [
        (0.0, x, y, 0.0, z_floor, 0.0, s0),
        (0.18, x, y, spin * 0.18, z_floor, 0.0, s1 * 1.08),
        (0.70, x, y, spin * 0.70, z_floor, 0.0, s1),
        (1.0, x, y, spin, z_floor, 0.0, s1 * 0.75),
    ], dur)


def arcane_beam(at, x, y, target_xy, dur=1.1, s0=0.35, s1=1.20, z_floor=0.0):
    """6.2m horizontal concentrated spell laser beam + 4 concentric shock rings aimed toward target_xy."""
    import math
    tx, ty = target_xy[:2]
    dx, dy = tx - x, ty - y
    yaw = math.degrees(math.atan2(-dx, dy)) if (abs(dx) + abs(dy)) > 1e-4 else 0.0
    return _fx("fx_arcane_beam", at, [
        (0.0, x, y, yaw, z_floor, 0.0, s0),
        (0.16, x, y, yaw, z_floor, 0.0, s1 * 1.06),
        (0.78, x, y, yaw, z_floor, 0.0, s1),
        (1.0, x, y, yaw, z_floor, 0.0, s1 * 0.65),
    ], dur)


def domain_dome(at, x, y, z_floor=0.0, dur=2.8, s0=0.28, s1=1.35, spin=95.0):
    """Open-rib geodesic runic barrier dome (characters inside stay 100% readable on camera!)."""
    return _fx("fx_domain_dome", at, [
        (0.0, x, y, 0.0, z_floor, 0.0, s0),
        (0.22, x, y, spin * 0.22, z_floor, 0.0, s1 * 1.04),
        (0.82, x, y, spin * 0.82, z_floor, 0.0, s1),
        (1.0, x, y, spin, z_floor, 0.0, s1 * 0.92),
    ], dur)


def dragon_aura(at, x, y, z_floor=0.0, dur=2.2, s=1.15, spin=260.0):
    """Twin spiraling golden & azure dragon energy coils + 14 rising mana crystals around a fighter."""
    return _fx("fx_dragon_aura", at, [
        (0.0, x, y, 0.0, z_floor, 0.0, s * 0.38),
        (0.20, x, y, spin * 0.20, z_floor + 0.08, 0.0, s * 1.06),
        (0.65, x, y, spin * 0.65, z_floor + 0.16, 0.0, s),
        (1.0, x, y, spin, z_floor + 0.22, 0.0, s * 1.03),
    ], dur)


def chrono_clock(at, x, y, z_floor=0.35, yaw=0.0, dur=2.4, s0=0.30, s1=1.25):
    """Giant vertical holographic 12-hour golden-cyan time-freeze clock ring."""
    return _fx("fx_chrono_clockface", at, [
        (0.0, x, y, yaw, z_floor, 0.0, s0),
        (0.18, x, y, yaw, z_floor, 0.0, s1 * 1.05),
        (0.82, x, y, yaw, z_floor, 0.0, s1),
        (1.0, x, y, yaw, z_floor, 0.0, s1 * 0.88),
    ], dur)


def portal_gate(at, x, y, z_floor=0.0, yaw=0.0, dur=4.0, s0=0.85, s1=1.25):
    """Towering 5.6m S-Rank Dungeon Gate obsidian archway + swirling abyssal violet vortex."""
    return _fx("fx_portal_gate", at, [
        (0.0, x, y, yaw, z_floor, 0.0, s0),
        (0.18, x, y, yaw, z_floor, 0.0, s1),
        (1.0, x, y, yaw, z_floor, 0.0, s1 * 1.02),
    ], dur)


def floating_swords_on(who, at=0.0, until=None, s=1.05, z=1.15, back=1.05):
    """Halo fan of 6 levitating golden spirit blades hovering behind an actor ('attach')."""
    d = {"prop": "fx_floating_swords", "name": "fx", "pos": [0.0, 0.0, 0.0], "attach": who, "show": at, "back": back,
         "z": z, "scale": s}
    if until is not None:
        d["hide"] = until
    return d


def phoenix_wings_on(who, at=0.0, until=None, s=1.35, z=2.15, back=0.65, flap=0.08):
    """Blazing 8-pinion golden-crimson astral phoenix wings riding on an actor's back ('attach')."""
    d = {"prop": "fx_phoenix_wings", "name": "fx", "pos": [0.0, 0.0, 0.0], "attach": who, "show": at, "back": back,
         "z": z, "flap": flap, "scale": s}
    if until is not None:
        d["hide"] = until
    return d


def dragon_crown_on(who, at=0.0, until=None, s=1.02, z=5.06, back=0.0):
    """Sovereign horned golden-crimson crown riding snugly on an R6 actor's brow ('attach')."""
    z_fit = min(float(z), 5.08)
    d = {"prop": "dragon_crown", "name": "fx", "pos": [0.0, 0.0, 0.0], "attach": who, "show": at, "back": back,
         "z": z_fit, "scale": s}
    if until is not None:
        d["hide"] = until
    return d


def hunter_cloak_on(who, at=0.0, until=None, s=0.95, z=1.05, back=0.36):
    """High-collar obsidian-gold anime hunter/archmage cloak + golden shoulder pauldrons ('attach')."""
    d = {"prop": "hunter_cloak", "name": "fx", "pos": [0.0, 0.0, 0.0], "attach": who, "show": at, "back": back,
         "z": z, "scale": s}
    if until is not None:
        d["hide"] = until
    return d


# ------------------------------------------------------------------ Korean Light Novel 3D System & Sakuga VFX (Ep26+)


def kr_window(at, x, y, z=2.35, yaw=0.0, mode="blue", dur=2.6, s0=0.18, s1=1.08):
    """True 3D Korean Light Novel Holographic System Window ('blue' | 'gold' | 'red') popping open in 3D space."""
    kind = {
        "blue": "fx_kr_system_window_blue",
        "gold": "fx_kr_system_window_gold",
        "red": "fx_kr_system_window_red",
    }.get(mode, "fx_kr_system_window_blue")
    return _fx(kind, at, [
        (0.0, x, y, yaw, z - 0.12, 0.0, s0),
        (0.14, x, y, yaw, z + 0.05, 0.0, s1 * 1.08),
        (0.26, x, y, yaw, z, 0.0, s1),
        (0.86, x, y, yaw, z + 0.04, 0.0, s1),
        (1.0, x, y, yaw, z + 0.08, 0.0, s1 * 0.25),
    ], dur)


def iron_slash(at, frm, to, dur=0.46, s0=0.72, s1=1.28, z=1.35, tilt=0.0):
    """Heavy 210-deg 3D air-pressure crescent blade wake parting rain from frm=(x,y) toward to=(x,y)."""
    import math
    (x0, y0), (x1, y1) = frm[:2], to[:2]
    dx, dy = x1 - x0, y1 - y0
    yaw = math.degrees(math.atan2(-dx, dy)) if (abs(dx) + abs(dy)) > 1e-4 else 0.0
    return _fx("fx_slash_arc_iron", at, [
        (0.0, x0, y0, yaw, z, tilt, s0),
        (0.45, (x0 + x1) * 0.5, (y0 + y1) * 0.5, yaw, z + 0.08, tilt, s1),
        (1.0, x1, y1, yaw, z + 0.14, tilt, s1 * 1.08),
    ], dur)


def sovereign_slash(at, frm, to, dur=0.52, s0=0.78, s1=1.42, z=1.35, tilt=0.0):
    """Blazing 240-deg 3D gold-core & electric-cyan Sovereign crescent blade wave flying from frm to to."""
    import math
    (x0, y0), (x1, y1) = frm[:2], to[:2]
    dx, dy = x1 - x0, y1 - y0
    yaw = math.degrees(math.atan2(-dx, dy)) if (abs(dx) + abs(dy)) > 1e-4 else 0.0
    return _fx("fx_slash_arc_sovereign", at, [
        (0.0, x0, y0, yaw, z, tilt, s0),
        (0.42, (x0 + x1) * 0.5, (y0 + y1) * 0.5, yaw, z + 0.10, tilt, s1),
        (1.0, x1, y1, yaw, z + 0.18, tilt, s1 * 1.12),
    ], dur)


def cross_slash_x(at, frm, to, dur=0.58, s0=0.68, s1=1.38, z=0.65):
    """Intersecting dual 3D X-shaped gold-cyan cross-cleave wave blasting from frm=(x,y) to to=(x,y)."""
    import math
    (x0, y0), (x1, y1) = frm[:2], to[:2]
    dx, dy = x1 - x0, y1 - y0
    yaw = math.degrees(math.atan2(-dx, dy)) if (abs(dx) + abs(dy)) > 1e-4 else 0.0
    return _fx("fx_cross_slash_x", at, [
        (0.0, x0, y0, yaw, z, 0.0, s0),
        (0.45, (x0 + x1) * 0.5, (y0 + y1) * 0.5, yaw, z + 0.10, 0.0, s1),
        (1.0, x1, y1, yaw, z + 0.15, 0.0, s1 * 1.12),
    ], dur)


def crater_burst(at, x, y, z_floor=0.02, dur=1.8, s0=0.35, s1=1.25):
    """Radial 3D shattered stone floor crater with 14 erupted rock slabs & glowing cracks."""
    return _fx("fx_ground_crater_burst", at, [
        (0.0, x, y, 0.0, z_floor, 0.0, s0),
        (0.14, x, y, 6.0, z_floor, 0.0, s1 * 1.06),
        (0.78, x, y, 6.0, z_floor, 0.0, s1),
        (1.0, x, y, 6.0, z_floor - 0.12, 0.0, s1 * 0.88),
    ], dur)


def clash_sparks(at, x, y, z=1.45, yaw=0.0, dur=0.38, s0=0.38, s1=1.32):
    """16-needle 3D metal-on-metal blade-lock hitstop spark explosion at exact sword contact point."""
    return _fx("fx_clash_spark_cone", at, [
        (0.0, x, y, yaw, z, 0.0, s0),
        (0.28, x, y, yaw + 18.0, z, 0.0, s1),
        (1.0, x, y, yaw + 36.0, z, 0.0, s1 * 0.65),
    ], dur)


def sovereign_sword_ring(at, x, y, z_floor=0.35, dur=3.2, s0=0.35, s1=1.28, spin=240.0):
    """16-Blade 3D Orbiting Mortal Sword Formation halo spinning and rising around the Sovereign."""
    return _fx("fx_sovereign_sword_ring", at, [
        (0.0, x, y, 0.0, z_floor, 0.0, s0),
        (0.20, x, y, spin * 0.20, z_floor + 0.25, 0.0, s1 * 1.05),
        (0.75, x, y, spin * 0.75, z_floor + 0.40, 0.0, s1),
        (1.0, x, y, spin, z_floor + 0.50, 0.0, s1 * 1.04),
    ], dur)



# ------------------------------------------------------------------ Native Blender (`bpy`) Skill-Scale 3D VFX (`b["vfx"]` -> `blender_vfx.py`)


def bvfx_slash(at, frm, to, tier="mortal", width=None, z=2.1, tilt=12.0, dur=0.44, cross=None):
    """Native Blender 3D double-layer crescent slash wave + 12 velocity spark streaks + wet ground splash ring.
    tiers: 'mortal' (3.8m), 'crimson' (10.5m), 'sovereign' (15.0m), 'heaven_sever' (35.0m sky-splitting!).
    """
    d = {
        "kind": "bvfx_slash_wave", "at": at, "dur": dur,
        "frm": list(frm[:2]), "to": list(to[:2]), "tier": tier, "z": z, "tilt": tilt,
    }
    if width is not None:
        d["width"] = float(width)
    if cross is not None:
        d["cross"] = bool(cross)
    return d


def bvfx_solar_judgment(at, x, y, z=0.0, height=18.0, diameter=14.0, dur=2.6):
    """18m-tall SSS Solar Judgment celestial golden spear + 14m triple-ring counter-rotating rune circle + 1850W solar light."""
    return {
        "kind": "bvfx_solar_judgment", "at": at, "dur": dur,
        "pos": [float(x), float(y), float(z)], "height": float(height), "diameter": float(diameter),
    }


def bvfx_severance_dome(at, x, y, z=0.0, diameter=28.0, dur=3.0):
    """28m Myth-Rank Crimson Severance translucent Fresnel shockwave dome + 3 helical rings + 12 chaining 3D red lightning bolts."""
    return {
        "kind": "bvfx_severance_dome", "at": at, "dur": dur,
        "pos": [float(x), float(y), float(z)], "diameter": float(diameter),
    }


def bvfx_calamity_beam(at, frm, to, width=3.8, length=24.0, dur=1.8, core_color="#ffe4e6", outer_color="#ef4444", accent_color="#a855f7"):
    """24m-long, 3.8m-wide swirling plasma Calamity Beam + twin helices + 6 rushing shock rings + impact blast sphere."""
    f3 = (list(frm) + [2.3])[:3]
    t3 = (list(to) + [2.1])[:3]
    return {
        "kind": "bvfx_calamity_beam", "at": at, "dur": dur,
        "frm": [float(v) for v in f3], "to": [float(v) for v in t3],
        "width": float(width), "length": float(length),
        "core_color": core_color, "outer_color": outer_color, "accent_color": accent_color,
    }


def bvfx_sovereign_halo(at, actor="seo_jin", pos=(0.0, 0.0, 0.0), swords=16, vortex_diameter=22.0, halo_radius=4.4, dur=3.6):
    """22m Golden-Azure swirling ground vortex + 16 full-size 3.2m native Blender 3D golden Sovereign greatswords orbiting actor."""
    return {
        "kind": "bvfx_sovereign_halo", "at": at, "dur": dur,
        "actor": actor, "pos": [float(v) for v in pos],
        "swords": int(swords), "vortex_diameter": float(vortex_diameter), "halo_radius": float(halo_radius),
    }


def bvfx_system_holo(at, x, y, z=2.55, yaw=0.0, mode="blue", width=3.3, height=1.95, dur=2.6):
    """Translucent 3D holographic Korean [SYSTEM] window ('blue' | 'gold' | 'red') with neon frame & HUD bars."""
    return {
        "kind": "bvfx_system_holo", "at": at, "dur": dur,
        "pos": [float(x), float(y), float(z)], "yaw": float(yaw),
        "mode": mode, "width": float(width), "height": float(height),
    }


def bvfx_clash_burst(at, x, y, z=2.45, radius=3.5, color="#fef08a", dur=0.38):
    """18-needle 3D hot-steel blade-lock spark explosion + expanding shock torus + 720W clash flash."""
    return {
        "kind": "bvfx_clash_burst", "at": at, "dur": dur,
        "pos": [float(x), float(y), float(z)], "radius": float(radius), "color": color,
    }


def bvfx_aura_pillar(at, actor=None, pos=(0.0, 0.0, 0.0), height=6.5, radius=2.2, color="#fde047", sub_color="#38bdf8", dur=2.8):
    """Rank-scaled spiraling 3D translucent plasma aura pillar tracking an actor or world spot."""
    return {
        "kind": "bvfx_aura_pillar", "at": at, "dur": dur,
        "actor": actor, "pos": [float(v) for v in pos],
        "height": float(height), "radius": float(radius), "color": color, "sub_color": sub_color,
    }


def bvfx_black_flash(at, x, y, z=2.6, radius=3.6, color="#ff1e42", dur=0.58):
    """JJK Black-Flash: obsidian spatial core + crimson Fresnel rim + 10 jagged lightning bolts + pulse light."""
    return {
        "kind": "bvfx_black_flash", "at": at, "dur": dur,
        "pos": [float(x), float(y), float(z)], "radius": float(radius), "color": color,
    }


def bvfx_cursed_aura(at, actor=None, pos=(0.0, 0.0, 0.0), height=5.2, radius=1.15, color="#38bdf8", sub_color="#6366f1", dur=2.6):
    """Hollow backface-culled Fresnel Cursed Energy aura (radius clamped <= 1.25 so faces stay clear)."""
    return {
        "kind": "bvfx_cursed_aura", "at": at, "dur": dur,
        "actor": actor, "pos": [float(v) for v in pos],
        "height": float(height), "radius": min(1.25, float(radius)), "color": color, "sub_color": sub_color,
    }


def bvfx_domain_barrier(at, x=0.0, y=-3.0, z=0.0, radius=30.0, color="#dc2626", vein_color="#6d28d9", dur=4.5):
    """30m hollow backface-culled Fresnel Domain Expansion hemisphere + counter-rotating ground seal mandalas."""
    return {
        "kind": "bvfx_domain_barrier", "at": at, "dur": dur,
        "pos": [float(x), float(y), float(z)], "radius": float(radius),
        "color": color, "vein_color": vein_color,
    }

