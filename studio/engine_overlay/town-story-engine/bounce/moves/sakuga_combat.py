"""sakuga_combat: Multi-Angle Sakuga Sword Choreography, Strict Mutual Facing & 3D Physics (Ep26 v4).

Upgrades over v3:
  1. Strict Face-to-Face Mutual Yaw Alignment (`_unwrap_yaw` + `_face_xy` + minimum standoff `1.58` studs):
     Every two-actor combat verb (`exchange_flurry`, `blitz_strike`, `blade_clash`, `parry_counter`,
     `knockback_skid`) explicitly aligns both fighters' `root.yaw` (shortest unwrapped angle) and `head.turn`
     eye-to-eye and clamps advance distance so fighters NEVER pass through each other or swing backward.
  2. True Keyframed 3D Movement Physics (zero cumulative `@a.layer` position drift):
     - Ballistic forward center-of-mass acceleration lean (`torso.pitch`) + hip-to-shoulder kinetic whip lag.
     - Crisp 2-frame hit-stop freeze (`nospring`) followed by damped spring recoil (`spring_at((0.15, 0.36))`).
     - Nonlinear Coulomb-friction deceleration curves (`1 - (1 - u)^2.4`) on knockback & braking skids.
  3. Automatic 3D translucent blade-arc smear trails (`bvfx_slash_wave`) on peak swing frames.
"""
from __future__ import annotations

import math

import act as A
import anim
import walk as W

F = anim.F30
MIN_COMBAT_STANDOFF = 1.56


def _unwrap_yaw(cur_deg: float, tgt_deg: float) -> float:
    return cur_deg + ((tgt_deg - cur_deg + 180.0) % 360.0 - 180.0)


def _target_yaw_xy(x0: float, y0: float, tx: float, ty: float, cur_deg: float = 0.0) -> float:
    if math.hypot(tx - x0, ty - y0) < 0.04:
        return cur_deg
    raw = math.degrees(math.atan2(-(tx - x0), (ty - y0)))
    return _unwrap_yaw(cur_deg, raw)


def _face_xy(a, t: float, tx: float, ty: float, dur: float = 0.05) -> float:
    x0, y0 = a.value("root.x", t), a.value("root.y", t)
    if math.hypot(tx - x0, ty - y0) < 0.04:
        return a.value("root.yaw", t)
    yw = _target_yaw_xy(x0, y0, tx, ty, a.value("root.yaw", t))
    a.hold(max(0.0, t - 0.05), ["root.yaw"])
    a.ch["root.yaw"].key(t + max(0.01, dur), yw, "out")
    return yw


def _key_root_move(
    a, t0: float, dur: float, dx: float, dy: float, power: float = 2.5, steps: int = 5
) -> tuple[float, float]:
    """Key direct `root.x, root.y` displacement along nonlinear curve (zero `@a.layer` drift)."""
    x0, y0 = a.value("root.x", t0), a.value("root.y", t0)
    d_safe = max(0.04, float(dur))
    a.hold(max(0.0, t0), ["root.x", "root.y"])
    if abs(dx) < 1e-4 and abs(dy) < 1e-4:
        a.ch["root.x"].key(t0 + d_safe, x0, "linear")
        a.ch["root.y"].key(t0 + d_safe, y0, "linear")
        return x0, y0
    for si in range(1, steps + 1):
        u = si / float(steps)
        s = 1.0 - (1.0 - u) ** power
        tk = t0 + d_safe * u
        a.ch["root.x"].key(tk, x0 + dx * s, "linear")
        a.ch["root.y"].key(tk, y0 + dy * s, "linear")
    return x0 + dx, y0 + dy


def _lunge_step(
    a, t0: float, dist: float, dur: float = 0.20, target=None, min_standoff: float = MIN_COMBAT_STANDOFF
) -> tuple[float, float]:
    """Advance or recoil along combat axis, clamped against `min_standoff` if `target` is given."""
    x0, y0 = a.value("root.x", t0), a.value("root.y", t0)
    if target is not None:
        tx = target.value("root.x", t0) if hasattr(target, "value") else float(target[0])
        ty = target.value("root.y", t0) if hasattr(target, "value") else float(target[1])
        dx_t, dy_t = tx - x0, ty - y0
        d_cur = math.hypot(dx_t, dy_t)
        if d_cur > 0.05:
            _face_xy(a, max(0.0, t0 - 0.02), tx, ty, dur=0.04)
            ux, uy = dx_t / d_cur, dy_t / d_cur
            d_eff = min(dist, max(0.0, d_cur - min_standoff)) if dist > 0.0 else dist
            return _key_root_move(a, t0, dur, ux * d_eff, uy * d_eff, power=2.6, steps=5)
    yw = math.radians(a.value("root.yaw", t0))
    return _key_root_move(a, t0, dur, -math.sin(yw) * dist, math.cos(yw) * dist, power=2.6, steps=5)


def _emit_blade_smear(S, actor, t_hit: float, tilt: float = 22.0, width: float = 2.6, tier: str = "mortal") -> None:
    """Emit crisp 0.22s 3D translucent anime blade-arc smear trail across the swing path."""
    px = actor.value("root.x", t_hit)
    py = actor.value("root.y", t_hit)
    yw = math.radians(actor.value("root.yaw", t_hit))
    fx, fy = -math.sin(yw), math.cos(yw)
    if "vaelkor" in actor.name or "kaelos" in actor.name or "abyss" in actor.name:
        tier = "crimson"
    S.effect(
        max(0.0, t_hit - 0.03),
        "bvfx_slash_wave",
        frm=[px + fx * 0.4, py + fy * 0.4],
        to=[px + fx * 3.0, py + fy * 3.0],
        z=2.45,
        tier=tier,
        width=width,
        tilt=tilt,
        dur=0.22,
    )


def knockback_skid(
    S, a, t0: float, dist: float = 3.0, dur: float = 0.44, face: str = "shock", attacker=None
) -> None:
    """Struck fighter skids backward under Coulomb deceleration while still facing the attacker."""
    W.release(a, max(0.0, t0 - F))
    t0 = max(0.02, float(t0))
    x0, y0 = a.value("root.x", t0), a.value("root.y", t0)
    if attacker is not None and hasattr(attacker, "value"):
        ax, ay = attacker.value("root.x", t0), attacker.value("root.y", t0)
        _face_xy(a, max(0.0, t0 - 0.03), ax, ay, dur=0.04)
        dx_a, dy_a = x0 - ax, y0 - ay
        dd = math.hypot(dx_a, dy_a)
        bx, by = (dx_a / dd, dy_a / dd) if dd > 0.05 else (math.sin(math.radians(a.value("root.yaw", t0))), -math.cos(math.radians(a.value("root.yaw", t0))))
    else:
        yw = math.radians(a.value("root.yaw", t0))
        bx, by = math.sin(yw), -math.cos(yw)

    # 2-frame hit-stop impact shock -> damped physics spring recoil -> Coulomb skid brake!
    a.nospring(["torso", "rarm", "larm"], t0, t0 + 0.075)
    a.spring_at(t0 + 0.075, ["torso", "rarm", "larm"], (0.16, 0.36))
    A.pose(a, t0, {
        "torso.pitch": -16, "torso.twist": -14, "head.nod": 10, "head.turn": 0.0,
        "rarm.swing": 76, "larm.swing": 68, "rarm.raise": 18, "larm.raise": 18,
        "rleg.swing": 36, "lleg.swing": -24,
    }, dur=2 * F, face=face)

    _key_root_move(a, t0 + F, dur, bx * abs(dist), by * abs(dist), power=2.4, steps=6)

    # Mid-skid aerodynamic lean forward digging boots into stone
    A.pose(a, t0 + dur * 0.45, {
        "torso.pitch": 26, "torso.twist": -10, "head.nod": 10, "head.turn": 0.0,
        "rarm.swing": 64, "larm.swing": 58, "rarm.raise": 14, "larm.raise": 14,
        "rleg.swing": 32, "lleg.swing": -26,
    }, dur=3 * F, face=face)

    for frac in (0.06, 0.46, 0.88):
        S.effect(t0 + dur * frac, "dust", pos=(x0 + bx * abs(dist) * frac, y0 + by * abs(dist) * frac, 0.0),
                 n=6, spread=1.5, size=0.45)

    A.pose(a, t0 + dur + 0.14, {
        "torso.pitch": 11, "torso.twist": -6, "head.nod": 3, "head.turn": 0.0,
        "rarm.swing": 54, "larm.swing": 48, "rarm.raise": 8, "larm.raise": 10,
        "rleg.swing": 14, "lleg.swing": 4,
    }, dur=5 * F, face="determined")
    a.spring_at(t0 + dur + 0.25, ["torso", "rarm", "larm"], "std")


def huss_kata(S, a, t0: float, strikes: int = 3, gap: float = 0.52, lunge: float = 0.55,
              sfx: str = "huss_strike", face: str = "furious", strike_times=None) -> None:
    """3-strike rhythmic heavy greatsword kata with kinetic COM lean, whip recoil & 3D blade smears."""
    times = [float(x) for x in strike_times] if strike_times else [t0 + k * gap for k in range(min(strikes, 3))]
    if not times:
        return
    W.release(a, max(0.0, times[0] - 0.16))
    specs = [
        (   # Strike 1: Overhead rain-splitting vertical cleave
            {"torso.pitch": -18, "torso.twist": -24, "rarm.swing": 168, "rarm.raise": -12,
             "larm.swing": 146, "larm.raise": -10, "rleg.swing": -14, "lleg.swing": 18, "head.nod": -8, "head.turn": 0.0},
            {"torso.pitch": 26, "torso.twist": 24, "rarm.swing": 18, "rarm.raise": -12,
             "larm.swing": -26, "larm.raise": 16, "rleg.swing": 30, "lleg.swing": -22, "head.nod": 6, "head.turn": 0.0},
            6.0,
        ),
        (   # Strike 2: Spinning hip-torque horizontal cross-sweep
            {"torso.pitch": 14, "torso.twist": 40, "torso.roll": 7, "rarm.swing": 94, "rarm.raise": 34,
             "larm.swing": 42, "larm.raise": 22, "rleg.swing": 20, "lleg.swing": -16, "head.nod": 3, "head.turn": 0.0},
            {"torso.pitch": 20, "torso.twist": -40, "torso.roll": -7, "rarm.swing": 86, "rarm.raise": -30,
             "larm.swing": -32, "larm.raise": 24, "rleg.swing": -22, "lleg.swing": 26, "head.nod": 4, "head.turn": 0.0},
            24.0,
        ),
        (   # Strike 3: Deep lunge rising Sovereign Fang diagonal cut
            {"torso.pitch": 28, "torso.twist": -34, "torso.roll": 0, "rarm.swing": 16, "rarm.raise": 20,
             "larm.swing": -24, "larm.raise": 16, "rleg.swing": -18, "lleg.swing": 24, "head.nod": 8, "head.turn": 0.0},
            {"torso.pitch": -10, "torso.twist": 36, "torso.roll": 5, "rarm.swing": 152, "rarm.raise": -20,
             "larm.swing": -38, "larm.raise": 22, "rleg.swing": 32, "lleg.swing": -28, "head.nod": -6, "head.turn": 0.0},
            -26.0,
        ),
    ]
    n_t = len(times[:3])
    for k, ts in enumerate(times[:3]):
        prev_t = times[k - 1] if k > 0 else (ts - gap)
        nxt_t = times[k + 1] if k + 1 < n_t else (ts + gap)
        dt = max(0.14, ts - prev_t)
        dt_next = max(0.14, nxt_t - ts)
        wind_lead = min(0.13, max(0.05, dt * 0.42))
        wind_dur = min(2.2 * F, max(1.1 * F, wind_lead * 0.65))
        hit_dur = 1.5 * F if dt < 0.30 else 2.0 * F
        wind, hit, tilt_s = specs[k % len(specs)]

        A.pose(a, max(0.0, ts - wind_lead), wind, dur=wind_dur, face=face)
        a.nospring(["torso", "rarm", "larm"], ts, ts + min(0.075, dt * 0.28))
        a.spring_at(ts + min(0.075, dt * 0.28), ["torso", "rarm", "larm"], (0.15, 0.38))
        A.pose(a, ts, hit, dur=hit_dur, face=face)
        if abs(lunge) > 0.04:
            lunge_start = max(0.0, ts - 0.02)
            lunge_dur = min(0.16, dt_next * 0.68, dt * 0.72)
            _lunge_step(a, lunge_start, lunge * (0.65 if dt < 0.30 else 1.0), dur=max(0.06, lunge_dur))
        px, py = a.value("root.x", ts), a.value("root.y", ts)
        yw = math.radians(a.value("root.yaw", ts))
        fx, fy = -math.sin(yw), math.cos(yw)
        S.effect(ts, "dust", pos=(px, py, 0.0), n=5, spread=1.5, size=0.40)
        S.effect(ts, "impact", pos=(px + fx * 1.4, py + fy * 1.4, 2.7), radius=1.8)
        _emit_blade_smear(S, a, ts, tilt=tilt_s, width=2.4)
        if sfx and sfx != "none":
            S.effect(ts, "sfx", name=sfx, gain=0.88)
        a.event(ts, "impact")

    t_rec = times[n_t - 1] + 0.24
    A.pose(a, t_rec, {
        "torso.pitch": 12.0, "torso.twist": -12.0, "torso.roll": 3.0,
        "rarm.swing": 58.0, "rarm.raise": -10.0, "larm.swing": 64.0, "larm.raise": 8.0,
        "rleg.swing": 12.0, "lleg.swing": 4.0, "head.nod": 2.0, "head.turn": 0.0,
    }, dur=6 * F, face="determined")
    a.spring_at(t_rec + 0.22, ["torso", "rarm", "larm"], "std")


def exchange_flurry(S, a, b, t0: float, exchanges: int = 3, gap: float = 0.46, sfx: str = "sword_clash") -> None:
    """Multi-angle Sakuga sword exchange with guaranteed face-to-face lock, physics recoil & standoff."""
    W.release(a, max(0.0, t0 - 0.14))
    W.release(b, max(0.0, t0 - 0.14))
    ax0, ay0 = a.value("root.x", t0), a.value("root.y", t0)
    bx0, by0 = b.value("root.x", t0), b.value("root.y", t0)
    mx, my = (ax0 + bx0) * 0.5, (ay0 + by0) * 0.5
    dx, dy = bx0 - ax0, by0 - ay0
    d = math.hypot(dx, dy)
    ux, uy = (dx / d, dy / d) if d > 1e-3 else (0.0, -1.0)
    px_u, py_u = -uy, ux

    EXCHANGE_BANK = (
        (
            {"torso.pitch": -12, "torso.twist": -34, "rarm.swing": 156, "rarm.raise": -16, "larm.swing": -20, "rleg.swing": -16, "lleg.swing": 20, "head.turn": 0.0},
            {"torso.pitch": 24, "torso.twist": 34, "rarm.swing": 28, "rarm.raise": -20, "larm.swing": -32, "rleg.swing": 30, "lleg.swing": -24, "head.turn": 0.0},
            {"torso.pitch": 16, "torso.twist": -22, "torso.roll": -6, "rarm.swing": 112, "rarm.raise": -22, "larm.swing": 80, "larm.twist": 34, "rleg.swing": -18, "lleg.swing": 24, "head.turn": 0.0},
            24.0,
        ),
        (
            {"torso.pitch": 18, "torso.twist": 36, "torso.roll": 6, "rarm.swing": 84, "rarm.raise": 32, "larm.swing": 28, "rleg.swing": 22, "lleg.swing": -18, "head.turn": 0.0},
            {"torso.pitch": 26, "torso.twist": -38, "torso.roll": -6, "rarm.swing": 76, "rarm.raise": -28, "larm.swing": -28, "rleg.swing": -24, "lleg.swing": 28, "head.turn": 0.0},
            {"torso.pitch": -14, "torso.twist": 22, "torso.roll": 6, "rarm.swing": 52, "rarm.raise": 18, "larm.swing": 64, "larm.twist": 24, "rleg.swing": 26, "lleg.swing": -18, "head.turn": 0.0},
            -12.0,
        ),
        (
            {"torso.pitch": 28, "torso.twist": -28, "rarm.swing": 18, "rarm.raise": 16, "larm.swing": -22, "rleg.swing": -18, "lleg.swing": 26, "head.turn": 0.0},
            {"torso.pitch": -8, "torso.twist": 32, "rarm.swing": 148, "rarm.raise": -18, "larm.swing": -36, "rleg.swing": 32, "lleg.swing": -26, "head.turn": 0.0},
            {"torso.pitch": 20, "torso.twist": -20, "torso.roll": -5, "rarm.swing": 78, "rarm.raise": -26, "larm.swing": 72, "larm.twist": 28, "rleg.swing": 28, "lleg.swing": -22, "head.turn": 0.0},
            -32.0,
        ),
        (
            {"torso.pitch": -16, "torso.twist": -18, "rarm.swing": 168, "rarm.raise": -10, "larm.swing": 152, "rleg.swing": -20, "lleg.swing": 24, "head.turn": 0.0},
            {"torso.pitch": 28, "torso.twist": 20, "rarm.swing": 42, "rarm.raise": -14, "larm.swing": 38, "rleg.swing": 34, "lleg.swing": -28, "head.turn": 0.0},
            {"torso.pitch": 22, "torso.twist": -14, "torso.roll": 4, "rarm.swing": 122, "rarm.raise": -16, "larm.swing": 108, "larm.twist": 32, "rleg.swing": 24, "lleg.swing": -20, "head.turn": 0.0},
            4.0,
        ),
    )

    last_th = t0
    for k in range(max(1, exchanges)):
        th = t0 + k * gap
        last_th = th
        lat = (0.48 if k % 2 == 0 else -0.48) * (1.0 if k > 0 else 0.0)
        cx = mx + px_u * lat
        cy = my + py_u * lat
        half_st = 0.84
        ax1, ay1 = cx - ux * half_st, cy - uy * half_st
        bx1, by1 = cx + ux * half_st, cy + uy * half_st
        attacker, defender = (a, b) if k % 2 == 0 else (b, a)

        t_mv = max(0.0, th - min(0.16, gap * 0.42))
        for act_o, x_t, y_t, ox_t, oy_t in ((a, ax1, ay1, bx1, by1), (b, bx1, by1, ax1, ay1)):
            act_o.hold(t_mv, ["root.x", "root.y", "root.yaw"])
            yw = _target_yaw_xy(x_t, y_t, ox_t, oy_t, act_o.value("root.yaw", t_mv))
            act_o.ch["root.yaw"].key(max(t_mv + 0.02, th - 0.05), yw, "out")
            act_o.ch["root.x"].key(th, x_t, "out")
            act_o.ch["root.y"].key(th, y_t, "out")

        wind_p, hit_p, def_p, tilt_s = EXCHANGE_BANK[k % len(EXCHANGE_BANK)]
        A.pose(attacker, max(0.0, th - 0.12), wind_p, dur=2 * F, face="furious")
        attacker.nospring(["torso", "rarm", "larm"], th, th + 2.2 * F)
        attacker.spring_at(th + 2.2 * F, ["torso", "rarm", "larm"], (0.14, 0.36))
        A.pose(attacker, th, hit_p, dur=1.8 * F, face="furious")

        defender.nospring(["torso", "rarm", "larm"], th, th + 2.2 * F)
        defender.spring_at(th + 2.2 * F, ["torso", "rarm", "larm"], (0.15, 0.38))
        A.pose(defender, th, def_p, dur=1.8 * F, face="grit")

        _emit_blade_smear(S, attacker, th, tilt=tilt_s, width=2.5)
        S.effect(th, "bvfx_clash_burst", dur=0.30, pos=[cx, cy, 2.45], radius=2.8, color="#fde047")
        S.effect(th, "dust", pos=(cx, cy, 0.0), n=5, spread=1.7, size=0.42)
        S.effect(th, "sfx", name=sfx if k < exchanges - 1 else "heavy_iron_clash", gain=0.84)
        attacker.event(th, "impact")

    t_settle = last_th + 0.25
    ax_s, ay_s = a.value("root.x", t_settle), a.value("root.y", t_settle)
    bx_s, by_s = b.value("root.x", t_settle), b.value("root.y", t_settle)
    _face_xy(a, t_settle, bx_s, by_s, dur=0.08)
    _face_xy(b, t_settle, ax_s, ay_s, dur=0.08)
    for act_o in (a, b):
        A.pose(act_o, t_settle, {
            "torso.pitch": 10.0, "torso.twist": -10.0, "torso.roll": 3.0,
            "rarm.swing": 62.0, "rarm.raise": -10.0, "larm.swing": 58.0, "larm.raise": 8.0,
            "rleg.swing": 12.0, "lleg.swing": 4.0, "head.nod": 2.0, "head.turn": 0.0,
        }, dur=5 * F, face="determined")
        act_o.spring_at(t_settle + 0.20, ["torso", "rarm", "larm"], "std")


def blitz_strike(S, a, target, t_hit: float, approach_dur: float = 0.26, standoff: float = 1.62,
                 recoil: float = 2.4, face: str = "furious", sfx: str = "huss_heavy") -> None:
    """High-speed sakuga dash directly to strict mutual face-to-face standoff + hitstop + knockback."""
    W.release(a, max(0.0, t_hit - approach_dur - 0.14))
    t_launch = max(0.0, t_hit - approach_dur)
    x0, y0 = a.value("root.x", t_launch), a.value("root.y", t_launch)
    if hasattr(target, "value"):
        W.release(target, max(0.0, t_hit - 0.14))
        tx, ty = target.value("root.x", t_hit), target.value("root.y", t_hit)
    else:
        tx, ty = float(target[0]), float(target[1])

    eff_standoff = max(MIN_COMBAT_STANDOFF, float(standoff))
    dx, dy = tx - x0, ty - y0
    dist = math.hypot(dx, dy)
    if dist > eff_standoff + 0.06:
        ux, uy = dx / dist, dy / dist
        x1, y1 = tx - ux * eff_standoff, ty - uy * eff_standoff
    elif dist > 0.05:
        ux, uy = dx / dist, dy / dist
        x1, y1 = tx - ux * eff_standoff, ty - uy * eff_standoff
    else:
        x1, y1 = x0, y0
    yaw_hit = _target_yaw_xy(x1, y1, tx, ty, a.value("root.yaw", t_launch))

    A.pose(a, max(0.0, t_launch - 0.10), {
        "torso.pitch": 32, "torso.twist": -24, "rarm.swing": -42, "rarm.raise": 16,
        "larm.swing": -34, "rleg.swing": 36, "lleg.swing": -30, "head.nod": -12, "head.turn": 0.0,
    }, dur=2 * F, face=face)

    a.hold(t_launch, ["root.x", "root.y", "root.yaw"])
    a.ch["root.yaw"].key(t_launch + min(0.06, approach_dur * 0.30), yaw_hit, "out")
    a.ch["root.x"].key(max(t_launch + 0.04, t_hit - 0.03), x1, "out")
    a.ch["root.y"].key(max(t_launch + 0.04, t_hit - 0.03), y1, "out")
    if hasattr(target, "value"):
        _face_xy(target, max(0.0, t_hit - 0.12), x1, y1, dur=0.05)

    S.effect(t_launch, "dust", pos=(x0, y0, 0.0), n=9, spread=2.2, size=0.58)
    S.effect(t_launch, "sfx", name="whoosh", gain=0.72)

    A.pose(a, max(t_launch, t_hit - 0.09), {
        "torso.pitch": -10, "torso.twist": -32, "rarm.swing": 160, "rarm.raise": 22,
        "larm.swing": -22, "rleg.swing": -18, "lleg.swing": 24, "head.turn": 0.0,
    }, dur=2 * F, face=face)
    a.nospring(["torso", "rarm", "larm", "root"], t_hit, t_hit + 0.085)
    a.spring_at(t_hit + 0.085, ["torso", "rarm", "larm"], (0.14, 0.36))
    A.pose(a, t_hit, {
        "torso.pitch": 26, "torso.twist": 36, "rarm.swing": 20, "rarm.raise": -24,
        "larm.swing": -40, "larm.raise": 22, "rleg.swing": 32, "lleg.swing": -28, "head.nod": 7, "head.turn": 0.0,
    }, dur=2 * F, face=face)

    cx, cy = (x1 + tx) * 0.5, (y1 + ty) * 0.5
    S.effect(t_hit, "impact", pos=(cx, cy, 2.8), radius=2.2)
    _emit_blade_smear(S, a, t_hit, tilt=-22.0, width=2.8)
    S.effect(t_hit, "dust", pos=(x1, y1, 0.0), n=7, spread=1.9, size=0.48)
    S.effect(t_hit, "sfx", name=sfx, gain=0.92)
    a.event(t_hit, "impact")

    A.pose(a, t_hit + 0.26, {
        "torso.pitch": 10.0, "torso.twist": -10.0,
        "rarm.swing": 58.0, "rarm.raise": -10.0, "larm.swing": 62.0, "larm.raise": 8.0,
        "rleg.swing": 12.0, "lleg.swing": 4.0, "head.nod": 2.0, "head.turn": 0.0,
    }, dur=6 * F, face="determined")
    a.spring_at(t_hit + 0.48, ["torso", "rarm", "larm"], "std")

    if hasattr(target, "value") and recoil > 0.05:
        knockback_skid(S, target, t_hit + 0.05, dist=recoil, dur=0.42, face="shock", attacker=a)


def blade_clash(S, a, b, t_clash: float, hold_dur: float = 0.85, sfx: str = "heavy_iron_clash") -> None:
    """Locks two fighters face-to-face blade-to-blade (1.84 studs apart) with physics tremor."""
    W.release(a, max(0.0, t_clash - 0.14))
    W.release(b, max(0.0, t_clash - 0.14))
    ax, ay = a.value("root.x", t_clash), a.value("root.y", t_clash)
    bx, by = b.value("root.x", t_clash), b.value("root.y", t_clash)
    mx, my = (ax + bx) * 0.5, (ay + by) * 0.5
    dx, dy = bx - ax, by - ay
    d = math.hypot(dx, dy)
    ux, uy = (dx / d, dy / d) if d > 1e-3 else (1.0, 0.0)
    half = 0.92
    ax1, ay1 = mx - ux * half, my - uy * half
    bx1, by1 = mx + ux * half, my + uy * half

    t_go = max(0.0, t_clash - 0.16)
    for act_o, px, py, tx, ty in ((a, ax1, ay1, bx1, by1), (b, bx1, by1, ax1, ay1)):
        act_o.hold(t_go, ["root.x", "root.y", "root.yaw"])
        yw = _target_yaw_xy(px, py, tx, ty, act_o.value("root.yaw", t_go))
        act_o.ch["root.yaw"].key(max(t_go + 0.02, t_clash - 0.04), yw, "out")
        act_o.ch["root.x"].key(t_clash, px, "out")
        act_o.ch["root.y"].key(t_clash, py, "out")
        act_o.nospring(["torso", "rarm", "larm"], t_clash, t_clash + 0.09)
        act_o.spring_at(t_clash + 0.09, ["torso", "rarm", "larm"], (0.14, 0.36))
        A.pose(act_o, t_clash, {
            "torso.pitch": 20, "torso.twist": 10, "rarm.swing": 108, "rarm.raise": -18,
            "larm.swing": 84, "larm.raise": -16, "rleg.swing": 28, "lleg.swing": -24,
            "head.nod": -4, "head.turn": 0.0,
        }, dur=2 * F, face="grit")

        @act_o.layer
        def _strain(_actor, t, t0=t_clash, t1=t_clash + hold_dur):
            if t < t0 or t > t1:
                return {}
            vib = math.sin((t - t0) * 2.0 * math.pi * 16.0)
            return {"rarm.swing": 2.4 * vib, "torso.pitch": 1.4 * vib}

    S.effect(t_clash, "impact", pos=(mx, my, 2.85), radius=2.3)
    S.effect(t_clash, "sparkle", pos=(mx, my, 2.85), n=6, area=0.9)
    S.effect(t_clash, "dust", pos=(mx, my, 0.0), n=9, spread=2.4, size=0.55)
    S.effect(t_clash, "sfx", name=sfx, gain=0.95)
    a.event(t_clash, "impact")


def parry_counter(S, defender, attacker, t_parry: float, counter_delay: float = 0.34, recoil: float = 2.6) -> None:
    """Crisp lateral parry deflection -> spinning counter-slash with locked facing & standoff."""
    W.release(defender, max(0.0, t_parry - 0.10))
    W.release(attacker, max(0.0, t_parry - 0.10))
    dx, dy = defender.value("root.x", t_parry), defender.value("root.y", t_parry)
    ax, ay = attacker.value("root.x", t_parry), attacker.value("root.y", t_parry)
    _face_xy(defender, max(0.0, t_parry - 0.04), ax, ay, dur=0.04)
    _face_xy(attacker, max(0.0, t_parry - 0.04), dx, dy, dur=0.04)

    defender.nospring(["torso", "rarm", "larm"], t_parry, t_parry + 2 * F)
    defender.spring_at(t_parry + 2 * F, ["torso", "rarm", "larm"], (0.14, 0.36))
    A.pose(defender, t_parry, {
        "torso.pitch": 12, "torso.twist": -24, "torso.roll": -7,
        "rarm.swing": 116, "rarm.raise": -30, "larm.swing": 74, "larm.raise": 14,
        "rleg.swing": -18, "lleg.swing": 22, "head.turn": 0.0,
    }, dur=2 * F, face="grit")
    S.effect(t_parry, "impact", pos=((dx + ax) * 0.5, (dy + ay) * 0.5, 2.85), radius=1.8)
    S.effect(t_parry, "sfx", name="sword_clash", gain=0.88)

    tc = t_parry + counter_delay
    defender.nospring(["torso", "rarm", "larm"], tc, tc + 2.5 * F)
    defender.spring_at(tc + 2.5 * F, ["torso", "rarm", "larm"], (0.14, 0.38))
    A.pose(defender, tc, {
        "torso.pitch": 24, "torso.twist": 34, "torso.roll": 7,
        "rarm.swing": 26, "rarm.raise": 32, "larm.swing": -38, "larm.raise": 22,
        "rleg.swing": 32, "lleg.swing": -26, "head.turn": 0.0,
    }, dur=2 * F, face="furious")
    _lunge_step(defender, max(0.0, tc - 0.03), 0.72, dur=0.20, target=attacker, min_standoff=MIN_COMBAT_STANDOFF)
    _emit_blade_smear(S, defender, tc, tilt=20.0, width=2.6)
    S.effect(tc, "impact", pos=((dx + ax) * 0.5, (dy + ay) * 0.5, 2.75), radius=2.1)
    S.effect(tc, "sfx", name="huss_heavy", gain=0.92)
    defender.event(tc, "impact")

    knockback_skid(S, attacker, tc + 0.04, dist=recoil, dur=0.44, face="shock", attacker=defender)
    A.pose(defender, tc + 0.28, {
        "torso.pitch": 10.0, "torso.twist": -10.0,
        "rarm.swing": 58.0, "rarm.raise": -10.0, "larm.swing": 62.0, "larm.raise": 8.0,
        "rleg.swing": 12.0, "lleg.swing": 4.0, "head.nod": 2.0, "head.turn": 0.0,
    }, dur=6 * F, face="determined")
    defender.spring_at(tc + 0.52, ["torso", "rarm", "larm"], "std")


def aerial_cleave(S, a, to_xy, t_land: float, jump_dur: float = 0.58, apex: float = 3.8,
                  sfx: str = "earth_crater_slam") -> None:
    """Parabolic sky leap with overhead greatsword eclipse silhouette -> meteoric crater slam."""
    t0 = max(0.0, t_land - jump_dur)
    W.release(a, max(0.0, t0 - 0.10))
    x0, y0 = a.value("root.x", t0), a.value("root.y", t0)
    x1, y1 = float(to_xy[0]), float(to_xy[1])
    yw = _target_yaw_xy(x0, y0, x1, y1, a.value("root.yaw", t0))

    a.hold(t0, ["root.x", "root.y", "root.yaw"])
    a.ch["root.yaw"].key(t0 + 0.08, yw, "out")
    a.ch["root.x"].key(t_land, x1, "linear")
    a.ch["root.y"].key(t_land, y1, "linear")

    @a.layer
    def _arc(_actor, t):
        if t < t0 or t > t_land:
            return {}
        u = (t - t0) / max(0.05, t_land - t0)
        return {"root.z": 4.0 * apex * u * (1.0 - u)}

    A.pose(a, max(0.0, t0 - 0.08), {"torso.pitch": 28, "rleg.swing": 32, "lleg.swing": -26, "head.turn": 0.0}, dur=2 * F)
    S.effect(t0, "dust", pos=(x0, y0, 0.0), n=8, spread=2.0, size=0.52)
    S.effect(t0, "sfx", name="whoosh", gain=0.78)
    A.pose(a, t0 + jump_dur * 0.42, {
        "torso.pitch": -16, "torso.twist": -18, "rarm.swing": 170, "rarm.raise": 12,
        "larm.swing": 152, "larm.raise": -12, "rleg.swing": 20, "lleg.swing": -30, "head.nod": -12, "head.turn": 0.0,
    }, dur=4 * F, face="furious")
    a.nospring(["torso", "rarm", "larm"], t_land, t_land + 0.09)
    a.spring_at(t_land + 0.09, ["torso", "rarm", "larm"], (0.15, 0.36))
    A.pose(a, t_land, {
        "torso.pitch": 30, "torso.twist": 24, "rarm.swing": 14, "rarm.raise": -14,
        "larm.swing": -28, "larm.raise": 18, "rleg.swing": 38, "lleg.swing": -32, "head.nod": 8, "head.turn": 0.0,
    }, dur=2 * F, face="furious")
    _emit_blade_smear(S, a, t_land, tilt=0.0, width=3.2, tier="heaven_sever")
    S.effect(t_land, "impact", pos=(x1, y1, 1.8), radius=2.6)
    S.effect(t_land, "dust", pos=(x1, y1, 0.0), n=12, spread=3.2, size=0.72)
    S.effect(t_land, "sfx", name=sfx, gain=0.96)
    a.event(t_land, "land")


def vanguard_stance(a, t: float, style: str = "ready", face: str | None = None) -> None:
    STYLES = {
        "ready": ({"torso.pitch": 10, "torso.twist": -10, "rarm.swing": 62, "rarm.raise": 10,
                   "larm.swing": 38, "larm.raise": 12, "rleg.swing": 12, "lleg.swing": 4, "head.turn": 0.0}, "determined"),
        "shield_wall": ({"torso.pitch": 14, "torso.twist": 10, "rarm.swing": 92, "rarm.raise": -16,
                         "larm.swing": 80, "larm.raise": -10, "rleg.swing": 16, "lleg.swing": 6, "head.turn": 0.0}, "determined"),
        "awe": ({"torso.pitch": -6, "head.nod": -10, "rarm.swing": 22, "larm.swing": 22,
                 "rarm.raise": 14, "larm.raise": 14, "head.turn": 0.0}, "awe"),
        "cheer": ({"torso.pitch": -8, "head.nod": -10, "rarm.swing": 154, "rarm.raise": 18,
                   "larm.swing": 142, "larm.raise": 16, "head.turn": 0.0}, "happy"),
        "flinch": ({"torso.pitch": 18, "torso.twist": -14, "rarm.swing": 86, "larm.swing": 82,
                    "rarm.raise": -16, "larm.raise": -16, "head.nod": 10, "head.turn": 0.0}, "shock"),
    }
    pose_d, def_face = STYLES.get(style, STYLES["ready"])
    A.pose(a, t, pose_d, dur=3.5 * F, face=face or def_face)
