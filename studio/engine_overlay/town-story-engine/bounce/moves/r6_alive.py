"""r6_alive: Smooth, Grounded, Narration-Accurate R6 Acting & Potemer Moving Holds (Ep26 v3).

Eliminates robotic pose roulette, scissor-legs, bobblehead sine rocking, and standing ice-skating:
  1. Zero standing root sliding: all movement happens via explicit walks, lunges, or combat choreography.
  2. Potemer Moving Hold (`1.5°` incommensurate 47/71/89-fr waves) + Honest Pelvis Counter-Twist
     (`lleg.twist = +0.60 * torso.twist`, `rleg.twist = -0.60 * torso.twist`) so R6 block legs never
     cross into an X and standing feet remain firmly planted.
  3. Clause-locked speed contrast (`2.5-fr` fast gesture travel -> spring settle -> `1.0-1.6s` clean hold)
     for quoted speakers, coiled weapon guards for fighters (zero air-slashing filler), motionless authority
     for `still_actors` (Beat 7), and gaze-tracking listener reactions for ensemble cast.
  4. Narration-specific acting verbs: `shield_ally`, `clutch_wrist`, `tend_hands`, `tap_holo_panic`,
     `sword_brake_skid`, and `lay_weapon_bow`.
"""
from __future__ import annotations

import math

import act as A
import anim
import lip_sync as LS
import walk as W

F = anim.F30

GREATSWORD_ITEMS = {
    "black_iron_greatsword",
    "sovereign_hwandudaedo",
    "astral_greatsword",
    "abyssal_monarch_cleaver",
}
SPEAR_ITEMS = {"sun_apostle_spear"}
SHIELD_ITEMS = {"aegis_crystal_shield"}


def weapon_guard_pose(item: str | None, variant: int = 0) -> dict[str, float]:
    """Balanced, planted-feet R6 weapon & heroic stances (zero scissor-leg flips)."""
    it = (item or "").lower()
    if it in GREATSWORD_ITEMS:
        variants = (
            {   # Poised diagonal low-ready two-handed guard
                "torso.pitch": 10.0, "torso.twist": -14.0, "torso.roll": 3.0,
                "rarm.swing": 58.0, "rarm.raise": -10.0, "rarm.twist": 16.0,
                "larm.swing": 64.0, "larm.raise": 8.0, "larm.twist": 40.0,
                "rleg.swing": 12.0, "lleg.swing": 4.0, "rleg.raise": 4.0, "lleg.raise": 4.0,
                "head.turn": 12.0, "head.nod": 2.0,
            },
            {   # Low coiled vanguard guard
                "torso.pitch": 16.0, "torso.twist": -18.0, "torso.roll": 4.0,
                "rarm.swing": 40.0, "rarm.raise": 14.0, "rarm.twist": -10.0,
                "larm.swing": 54.0, "larm.raise": 12.0, "larm.twist": 30.0,
                "rleg.swing": 18.0, "lleg.swing": 8.0, "rleg.raise": 5.0, "lleg.raise": 5.0,
                "head.turn": 14.0, "head.nod": -3.0,
            },
            {   # High parry/ward diagonal guard
                "torso.pitch": 7.0, "torso.twist": 14.0, "torso.roll": -3.0,
                "rarm.swing": 94.0, "rarm.raise": -16.0, "rarm.twist": 22.0,
                "larm.swing": 78.0, "larm.raise": 10.0, "larm.twist": 34.0,
                "rleg.swing": 10.0, "lleg.swing": 2.0, "rleg.raise": 4.0, "lleg.raise": 4.0,
                "head.turn": -10.0, "head.nod": -2.0,
            },
        )
        return dict(variants[variant % len(variants)])

    if it in SPEAR_ITEMS:
        variants = (
            {   # Upright royal spear readiness
                "torso.pitch": 6.0, "torso.twist": -14.0, "torso.roll": 3.0,
                "rarm.swing": 68.0, "rarm.raise": -14.0, "rarm.twist": -10.0,
                "larm.swing": 24.0, "larm.raise": 10.0, "larm.twist": 12.0,
                "rleg.swing": 10.0, "lleg.swing": 2.0, "rleg.raise": 4.0, "lleg.raise": 4.0,
                "head.turn": 10.0, "head.nod": 0.0,
            },
            {
                "torso.pitch": 10.0, "torso.twist": 14.0, "torso.roll": -3.0,
                "rarm.swing": 84.0, "rarm.raise": -12.0, "rarm.twist": 12.0,
                "larm.swing": 64.0, "larm.raise": 14.0, "larm.twist": 24.0,
                "rleg.swing": 12.0, "lleg.swing": 4.0, "rleg.raise": 4.0, "lleg.raise": 4.0,
                "head.turn": -10.0, "head.nod": -2.0,
            },
        )
        return dict(variants[variant % len(variants)])

    if it in SHIELD_ITEMS:
        variants = (
            {
                "torso.pitch": 11.0, "torso.twist": 14.0, "torso.roll": -3.0,
                "rarm.swing": 82.0, "rarm.raise": -14.0, "rarm.twist": 30.0,
                "larm.swing": 36.0, "larm.raise": 14.0, "larm.twist": -12.0,
                "rleg.swing": 14.0, "lleg.swing": 6.0, "rleg.raise": 5.0, "lleg.raise": 5.0,
                "head.turn": -10.0, "head.nod": 2.0,
            },
            {
                "torso.pitch": 14.0, "torso.twist": -12.0, "torso.roll": 4.0,
                "rarm.swing": 94.0, "rarm.raise": -16.0, "rarm.twist": 34.0,
                "larm.swing": 54.0, "larm.raise": 16.0, "larm.twist": 14.0,
                "rleg.swing": 16.0, "lleg.swing": 8.0, "rleg.raise": 5.0, "lleg.raise": 5.0,
                "head.turn": 8.0, "head.nod": -2.0,
            },
        )
        return dict(variants[variant % len(variants)])

    return {
        "torso.pitch": 4.0, "torso.twist": -8.0 if variant % 2 == 0 else 8.0, "torso.roll": 2.0,
        "rarm.swing": 14.0, "rarm.raise": 7.0, "larm.swing": 12.0, "larm.raise": 7.0,
        "rleg.swing": 8.0, "lleg.swing": 2.0, "rleg.raise": 3.5, "lleg.raise": 3.5,
        "head.turn": 6.0 if variant % 2 == 0 else -6.0,
    }


def _has_walk_plant(actor, t: float) -> bool:
    wk = getattr(actor, "_wk", None)
    if not wk:
        return False
    for t0, t1 in wk.get("win", []):
        if t0 - 1e-6 <= t and (t1 is None or t <= t1 + 0.06):
            return True
    return False


def living_hold_layer(a, t0: float, t1: float, amp_deg: float = 1.5, still_only: bool = False) -> None:
    """Potemer Moving Hold (STYLE.md §4.6: 1.5 deg incommensurate 47/71/89-fr waves) + Pelvis Counter-Twist."""
    seed = sum(ord(c) for c in a.name)
    ph0 = (seed % 37) * 0.19
    ph1 = ((seed * 7) % 41) * 0.17
    ph2 = ((seed * 13) % 29) * 0.23
    p_a = 47.0 * F
    p_b = 71.0 * F
    p_c = 89.0 * F

    @a.layer
    def _hold(_actor, t):
        if t < t0 or t > t1:
            return {}
        e = min(1.0, (t - t0) / 0.14, (t1 - t) / 0.14)
        if e <= 0.0:
            return {}
        s0 = math.sin(2.0 * math.pi * t / p_a + ph0)
        s1 = math.sin(2.0 * math.pi * t / p_b + ph1)
        s2 = math.sin(2.0 * math.pi * t / p_c + ph2)

        k_amp = amp_deg * (0.42 if still_only else 1.0)
        out: dict[str, float] = {
            "torso.pitch": k_amp * 0.85 * s0 * e,
            "torso.roll": k_amp * 0.65 * s1 * e,
            "head.nod": -k_amp * 0.55 * s0 * e,
            "head.tilt": k_amp * 0.45 * s2 * e,
        }
        if not still_only:
            out["larm.swing"] = k_amp * 0.70 * s1 * e
            out["rarm.swing"] = k_amp * 0.55 * s1 * e

        # Honest R6 Pelvis Counter-Twist when standing: legs counter-twist 60% of raw torso twist so
        # feet never cross into an X! (walk.py handles its own twist lag when walking).
        if not _has_walk_plant(_actor, t):
            tw = _actor._raw("torso.twist", t)
            if abs(tw) > 2.0:
                c_tw = max(-18.0, min(18.0, tw * 0.60))
                out["lleg.twist"] = out.get("lleg.twist", 0.0) + c_tw
                out["rleg.twist"] = out.get("rleg.twist", 0.0) - c_tw
        return out


def _is_free(windows: list[tuple[float, float]], t_a: float, t_b: float) -> bool:
    for w0, w1 in windows:
        if t_a < w1 + 0.06 and t_b > w0 - 0.06:
            return False
    return True


def _speaking_pose(item: str | None, step_k: int) -> dict[str, float]:
    """Natural, restrained clause-locked conversational gestures without random leg flipping."""
    has_weapon = bool(item and item not in ("phone", "camera"))
    base = weapon_guard_pose(item, variant=0)
    mod = step_k % 4
    if not has_weapon:
        bank = (
            {   # Gentle open-palm point
                "torso.pitch": 7.0, "torso.twist": 10.0, "torso.roll": 3.0,
                "larm.swing": 68.0, "larm.raise": 18.0, "larm.twist": -14.0,
                "rarm.swing": 24.0, "rarm.raise": 8.0, "rarm.twist": 8.0,
                "rleg.swing": 9.0, "lleg.swing": 3.0,
                "head.nod": -4.0, "head.turn": -8.0, "head.tilt": 4.0,
            },
            {   # Assertive right-hand gesture
                "torso.pitch": 10.0, "torso.twist": -12.0, "torso.roll": -3.0,
                "rarm.swing": 78.0, "rarm.raise": 14.0, "rarm.twist": -10.0,
                "larm.swing": 20.0, "larm.raise": 8.0, "larm.twist": -6.0,
                "rleg.swing": 12.0, "lleg.swing": 6.0,
                "head.nod": 3.0, "head.turn": 10.0, "head.tilt": -4.0,
            },
            {   # Heart/sincere emphasis
                "torso.pitch": 8.0, "torso.twist": 8.0, "torso.roll": 2.0,
                "rarm.swing": 86.0, "rarm.raise": -6.0, "rarm.twist": 42.0,
                "larm.swing": 22.0, "larm.raise": 8.0, "larm.twist": -8.0,
                "rleg.swing": 10.0, "lleg.swing": 4.0,
                "head.nod": 6.0, "head.turn": -5.0, "head.tilt": 4.0,
            },
            {   # Lean forward calmly
                "torso.pitch": 12.0, "torso.twist": -8.0, "torso.roll": 3.0,
                "larm.swing": 52.0, "larm.raise": 14.0, "larm.twist": -12.0,
                "rarm.swing": 48.0, "rarm.raise": 12.0, "rarm.twist": -10.0,
                "rleg.swing": 13.0, "lleg.swing": 7.0,
                "head.nod": -3.0, "head.turn": 6.0, "head.tilt": -4.0,
            },
        )
        return dict(bank[mod])

    # Armed speaker keeps right-hand weapon steady & acts naturally with torso, head & left hand!
    armed_bank = (
        dict(base, **{
            "torso.pitch": 8.0, "torso.twist": 10.0, "torso.roll": 3.0,
            "larm.swing": 72.0, "larm.raise": 20.0, "larm.twist": -16.0,
            "rarm.swing": 54.0, "rarm.raise": -10.0,
            "head.nod": -4.0, "head.turn": -10.0, "head.tilt": 4.0,
        }),
        dict(base, **{
            "torso.pitch": 12.0, "torso.twist": -12.0, "torso.roll": -3.0,
            "rarm.swing": 64.0, "rarm.raise": -12.0,
            "larm.swing": 84.0, "larm.raise": 14.0, "larm.twist": -10.0,
            "head.nod": 4.0, "head.turn": 10.0,
        }),
        dict(base, **{
            "torso.pitch": 9.0, "torso.twist": 8.0, "torso.roll": 2.0,
            "larm.swing": 92.0, "larm.raise": -4.0, "larm.twist": 44.0,
            "rarm.swing": 48.0, "rarm.raise": 8.0,
            "head.nod": 6.0, "head.turn": -6.0,
        }),
        dict(base, **{
            "torso.pitch": 11.0, "torso.twist": -10.0, "torso.roll": 3.0,
            "rarm.swing": 62.0, "rarm.raise": -12.0, "rarm.twist": 18.0,
            "larm.swing": 68.0, "larm.raise": 8.0, "larm.twist": 34.0,
            "head.nod": -3.0, "head.turn": 8.0,
        }),
    )
    return armed_bank[mod]


def _listener_react_pose(item: str | None, mood: str, step_k: int, seed: int) -> dict[str, float]:
    """Attentive, restrained secondary-cast shifts with planted feet."""
    k = (step_k + seed) % 3
    if mood == "crisis":
        seq = (
            dict(weapon_guard_pose(item, variant=1), **{
                "torso.pitch": 12.0, "torso.twist": -10.0,
                "rarm.swing": 72.0, "larm.swing": 72.0,
                "head.nod": -4.0, "head.turn": 10.0,
            }),
            weapon_guard_pose(item, variant=2),
            dict(weapon_guard_pose(item, variant=0), **{
                "torso.pitch": 14.0, "torso.twist": 10.0,
                "head.nod": 6.0, "head.turn": -8.0,
            }),
        )
        return dict(seq[k])
    if mood == "cheer":
        seq = (
            {
                "torso.pitch": -6.0, "torso.twist": 8.0, "torso.roll": 3.0,
                "rarm.swing": 152.0, "rarm.raise": -18.0, "larm.swing": 134.0, "larm.raise": -16.0,
                "rleg.swing": -4.0, "lleg.swing": -4.0, "head.nod": -8.0, "head.turn": -6.0,
            },
            {
                "torso.pitch": 4.0, "torso.twist": -8.0, "torso.roll": -3.0,
                "rarm.swing": 116.0, "rarm.raise": -12.0, "larm.swing": 82.0, "larm.raise": 12.0,
                "rleg.swing": 6.0, "lleg.swing": 2.0, "head.nod": -2.0, "head.turn": 6.0,
            },
        )
        return dict(seq[k % 2])
    return weapon_guard_pose(item, variant=k % 2)


# ------------------------------------------------------------------ 6 New Narration-Accurate Acting Verbs

def _look_at_xy(a, t: float, ox: float, oy: float) -> float | None:
    x0, y0 = a.value("root.x", t), a.value("root.y", t)
    if math.hypot(ox - x0, oy - y0) < 0.25:
        return None
    yw_tgt = math.degrees(math.atan2(-(ox - x0), (oy - y0)))
    yw_cur = a.value("root.yaw", t)
    diff = (yw_tgt - yw_cur + 180.0) % 360.0 - 180.0
    turn_deg = max(-32.0, min(32.0, diff * 0.72))
    A.look(a, t, turn=turn_deg, nod=0.0, body=0.20)
    return turn_deg


def shield_ally(S, a, ally, t_shatter: float, t_look_tag: float, dur_beat: float, face_pain: str = "pain") -> None:
    """Beat 2: Hero shields cadet -> drops to one knee clutching chest when core shatters -> looks up at tag."""
    W.release(a, 0.0)
    t_turn = None
    if ally is not None:
        ax, ay = ally.value("root.x", 0.1), ally.value("root.y", 0.1)
        t_turn = _look_at_xy(a, 0.05, ax, ay)
    # Protective wide guard shielding cadet
    A.pose(a, 0.05, {
        "torso.pitch": 18.0, "torso.twist": -12.0,
        "rarm.swing": 76.0, "rarm.raise": 38.0,
        "larm.swing": 74.0, "larm.raise": 38.0,
        "rleg.swing": 22.0, "lleg.swing": 10.0, "head.nod": -4.0,
        "head.turn": t_turn if t_turn is not None else 0.0,
    }, dur=3 * F, face="determined")

    # Core shatters: drop to one knee clutching chest!
    t_sh = max(0.35, min(dur_beat - 0.65, t_shatter))
    a.hold(max(0.0, t_sh - 0.05), ["root.z"])
    a.ch["root.z"].key(t_sh + 0.18, -0.58, "out")
    A.pose(a, t_sh, {
        "torso.pitch": 34.0, "torso.twist": 10.0,
        "larm.swing": 96.0, "larm.raise": -8.0, "larm.twist": 48.0,
        "rarm.swing": 38.0, "rarm.raise": 16.0,
        "rleg.swing": 54.0, "lleg.swing": -24.0, "head.nod": 18.0,
    }, dur=3 * F, face=face_pain)
    S.effect(t_sh, "sfx", name="barrier_shatter", gain=0.72)
    S.effect(t_sh, "dust", pos=(a.value("root.x", t_sh), a.value("root.y", t_sh), 0.0), n=6, spread=1.4, size=0.4)

    # Looks up bitterly at cold steel 0 MANA tag overhead
    t_lk = max(t_sh + 0.35, min(dur_beat - 0.25, t_look_tag))
    A.pose(a, t_lk, {
        "torso.pitch": 14.0, "torso.twist": 0.0,
        "larm.swing": 82.0, "larm.twist": 42.0,
        "rarm.swing": 24.0, "rarm.raise": 10.0,
        "rleg.swing": 38.0, "lleg.swing": -14.0, "head.nod": -22.0, "head.turn": 6.0,
    }, dur=4 * F, face="sad")


def clutch_wrist(a, t0: float, dur: float = 1.6) -> None:
    """Beat 10: Tae-Min pulls back clutching his trembling right wrist after Seo-Jin's parry shock."""
    W.release(a, max(0.0, t0 - 0.06))
    t0 = max(0.05, t0)
    A.pose(a, t0, {
        "torso.pitch": -8.0, "torso.twist": 14.0, "torso.roll": -5.0,
        "rarm.swing": 62.0, "rarm.raise": -14.0, "rarm.twist": 24.0,
        "larm.swing": 78.0, "larm.raise": -26.0, "larm.twist": 52.0,
        "rleg.swing": -8.0, "lleg.swing": 6.0, "head.nod": 6.0, "head.turn": -10.0,
    }, dur=3 * F, face="shock")

    @a.layer
    def _tremble(_actor, t, ta=t0, tb=t0 + dur):
        if t < ta or t > tb:
            return {}
        k = (1.0 - (t - ta) / max(0.1, tb - ta)) * math.sin((t - ta) * 2.0 * math.pi * 13.0)
        return {"rarm.swing": 4.2 * k, "larm.swing": 3.5 * k, "rarm.twist": 5.0 * k}


def tend_hands(S, nurse, hero, t0: float, dur: float = 4.2) -> None:
    """Beat 14: Seo-Yeon cradles and wraps clean linen gently around Seo-Jin's extended bruised knuckles."""
    W.release(nurse, 0.0)
    W.release(hero, 0.0)
    nx, ny = nurse.value("root.x", t0), nurse.value("root.y", t0)
    hx, hy = hero.value("root.x", t0), hero.value("root.y", t0)
    dx, dy = hx - nx, hy - ny
    d = math.hypot(dx, dy)
    if d > 1.75:
        ux, uy = dx / d, dy / d
        nurse.hold(max(0.0, t0 - 0.05), ["root.x", "root.y"])
        nurse.move(t0, 0.25, {"root.x": hx - ux * 1.48, "root.y": hy - uy * 1.48}, ease="smooth")

    yw_n = math.degrees(math.atan2(-(hx - nx), (hy - ny))) if d > 1e-3 else nurse.value("root.yaw", t0)
    yw_h = math.degrees(math.atan2(-(nx - hx), (ny - hy))) if d > 1e-3 else hero.value("root.yaw", t0)
    nurse.hold(t0, ["root.yaw"])
    hero.hold(t0, ["root.yaw"])
    nurse.ch["root.yaw"].key(t0 + 0.16, yw_n, "out")
    hero.ch["root.yaw"].key(t0 + 0.16, yw_h, "out")

    A.pose(hero, t0 + 0.06, {
        "torso.pitch": 8.0, "torso.twist": -6.0,
        "rarm.swing": 72.0, "rarm.raise": -8.0, "rarm.twist": 14.0,
        "larm.swing": 16.0, "larm.raise": 8.0,
        "rleg.swing": 10.0, "lleg.swing": 4.0, "head.nod": 8.0,
    }, dur=4 * F, face="determined")

    A.pose(nurse, t0 + 0.06, {
        "torso.pitch": 14.0, "torso.twist": 0.0,
        "rarm.swing": 74.0, "rarm.raise": -18.0, "rarm.twist": 24.0,
        "larm.swing": 74.0, "larm.raise": -18.0, "larm.twist": 24.0,
        "rleg.swing": 14.0, "lleg.swing": 14.0, "head.nod": 14.0,
    }, dur=4 * F, face="worried")

    @nurse.layer
    def _wrap_motion(_actor, t, ta=t0 + 0.18, tb=t0 + dur):
        if t < ta or t > tb:
            return {}
        w = math.sin((t - ta) * 2.0 * math.pi * 1.45)
        w2 = math.cos((t - ta) * 2.0 * math.pi * 1.45)
        return {
            "rarm.swing": 6.5 * w,
            "larm.swing": -6.5 * w,
            "rarm.twist": 10.0 * w2,
            "larm.twist": -10.0 * w2,
            "head.nod": 2.5 * abs(w),
        }


def tap_holo_panic(S, a, t0: float, dur: float = 1.8) -> None:
    """Beat 26: Tae-Min frantically jabs twice at his dead red [SYSTEM] hologram before stumbles back."""
    W.release(a, max(0.0, t0 - 0.08))
    t0 = max(0.05, t0)
    for k in range(2):
        tj = t0 + k * 0.34
        A.pose(a, tj, {
            "torso.pitch": 16.0, "torso.twist": -18.0,
            "rarm.swing": 108.0, "rarm.raise": -6.0, "rarm.twist": -10.0,
            "larm.swing": 44.0, "larm.raise": 18.0,
            "rleg.swing": 18.0, "lleg.swing": 8.0, "head.nod": -6.0,
        }, dur=2 * F, face="terror")
        S.effect(tj + 0.04, "sfx", name="kr_system_error" if k == 1 else "ui_pop", gain=0.65)
        A.pose(a, tj + 0.14, {
            "torso.pitch": 6.0, "torso.twist": -6.0,
            "rarm.swing": 72.0, "larm.swing": 54.0,
            "rleg.swing": 10.0, "lleg.swing": 4.0, "head.nod": 2.0,
        }, dur=2 * F, face="terror")
    # Panic step back clutching head
    t_bk = t0 + 0.78
    A.pose(a, t_bk, {
        "torso.pitch": -10.0, "torso.roll": 4.0,
        "larm.swing": 146.0, "larm.raise": 8.0,
        "rarm.swing": 82.0, "rarm.raise": 16.0,
        "rleg.swing": -6.0, "lleg.swing": -14.0, "head.nod": -10.0,
    }, dur=3 * F, face="terror")


def _unwrap_yaw(cur_deg: float, tgt_deg: float) -> float:
    return cur_deg + ((tgt_deg - cur_deg + 180.0) % 360.0 - 180.0)


def _orient_to_xy(
    a,
    tx: float,
    ty: float,
    t: float,
    dur: float = 0.16,
    occ_list: list[tuple[float, float]] | None = None,
    turn_body: bool = True,
) -> float | None:
    """Turn body yaw smoothly toward (tx, ty) when root is unoccupied; else return clamped head.turn."""
    x0, y0 = a.value("root.x", t), a.value("root.y", t)
    if math.hypot(tx - x0, ty - y0) < 0.25:
        return None
    raw = math.degrees(math.atan2(-(tx - x0), (ty - y0)))
    cur = a.value("root.yaw", t)
    diff = (raw - cur + 180.0) % 360.0 - 180.0
    if turn_body and not _has_walk_plant(a, t) and _is_free(occ_list or [], t - 0.04, t + dur + 0.04):
        if abs(diff) > 3.5:
            t_h = max(0.0, t - 0.04)
            a.hold(t_h, ["root.yaw"])
            a.ch["root.yaw"].key(t + max(0.04, dur), cur + diff, "out")
        return 0.0
    return max(-28.0, min(28.0, diff * 0.72))


def sword_brake_skid(S, a, t0: float, dist: float = 2.6, dur: float = 0.56, t_glance: float | None = None) -> None:
    """Beat 50: Seo-Jin drives his blade tip downward into the stone floor to brake a high-speed skid."""
    W.release(a, max(0.0, t0 - 0.08))
    t0 = max(0.04, t0)
    a.hold(max(0.0, t0 - 0.04), ["root.z", "root.x", "root.y"])
    a.ch["root.z"].key(t0 + 0.10, -0.34, "out")
    a.nospring(["torso", "rarm", "larm"], t0, t0 + 0.07)
    a.spring_at(t0 + 0.07, ["torso", "rarm", "larm"], (0.15, 0.36))
    A.pose(a, t0, {
        "torso.pitch": 30.0, "torso.twist": -20.0, "torso.roll": 5.0,
        "rarm.swing": 22.0, "rarm.raise": -18.0, "rarm.twist": 16.0,
        "larm.swing": 36.0, "larm.raise": 12.0, "larm.twist": 28.0,
        "rleg.swing": 40.0, "lleg.swing": -26.0, "head.nod": 10.0, "head.turn": 0.0,
    }, dur=2 * F, face="grit")

    x0, y0 = a.value("root.x", t0), a.value("root.y", t0)
    yw = math.radians(a.value("root.yaw", t0))
    bx, by = math.sin(yw), -math.cos(yw)
    d_safe = max(0.08, float(dur))
    for si in range(1, 7):
        u = si / 6.0
        s = 1.0 - (1.0 - u) ** 2.6
        tk = t0 + d_safe * u
        a.ch["root.x"].key(tk, x0 + bx * abs(dist) * s, "linear")
        a.ch["root.y"].key(tk, y0 + by * abs(dist) * s, "linear")

    for uf in (0.08, 0.42, 0.80):
        px, py = x0 + bx * abs(dist) * uf, y0 + by * abs(dist) * uf
        S.effect(t0 + d_safe * uf, "dust", pos=(px, py, 0.0), n=6, spread=1.5, size=0.45)
        S.effect(t0 + d_safe * uf, "sparkle", pos=(px, py, 0.35), n=5, area=0.8)
    S.effect(t0 + 0.05, "sfx", name="sword_clash", gain=0.72)

    t_up = t0 + d_safe + 0.08
    a.hold(t_up, ["root.z"])
    a.ch["root.z"].key(t_up + 0.22, 0.0, "out")
    if t_glance is not None and t_glance > t_up:
        A.pose(a, max(t_up + 0.12, t_glance), {
            "torso.pitch": 8.0, "torso.twist": 10.0,
            "rarm.swing": 54.0, "rarm.raise": -8.0,
            "larm.swing": 88.0, "larm.raise": -10.0, "larm.twist": 38.0,
            "rleg.swing": 12.0, "lleg.swing": 4.0, "head.nod": 14.0, "head.turn": 12.0,
        }, dur=4 * F, face="determined")
    else:
        A.pose(a, t_up + 0.12, weapon_guard_pose("sovereign_hwandudaedo", variant=0), dur=4 * F, face="determined")
    a.spring_at(t_up + 0.30, ["torso", "rarm", "larm"], "std")


def lay_weapon_bow(S, a, t_lay: float, t_bow: float, dur_beat: float) -> None:
    """Beat 59: Tae-Min kneels down placing his golden spear on the stone flagstones, then bows deeply in shame."""
    W.release(a, max(0.0, t_lay - 0.12))
    t_lay = max(0.10, t_lay)
    a.hold(max(0.0, t_lay - 0.10), ["root.z"])
    a.ch["root.z"].key(t_lay, -0.45, "out")
    A.pose(a, max(0.0, t_lay - 0.10), {
        "torso.pitch": 42.0, "torso.twist": 0.0,
        "rarm.swing": 76.0, "rarm.raise": -6.0,
        "larm.swing": 64.0, "larm.raise": -4.0,
        "rleg.swing": 44.0, "lleg.swing": -26.0, "head.nod": 22.0,
    }, dur=4 * F, face="sad")
    S.effect(t_lay + 0.02, "sfx", name="thud", gain=0.42)

    t_rise = min(dur_beat - 0.65, t_lay + 0.45)
    a.hold(t_rise, ["root.z"])
    a.ch["root.z"].key(t_rise + 0.24, 0.0, "out")
    tb = max(t_rise + 0.26, t_bow)
    if tb < dur_beat - 0.18:
        A.pose(a, tb, {
            "torso.pitch": 34.0, "torso.twist": 0.0,
            "rarm.swing": 36.0, "larm.swing": 36.0,
            "rarm.raise": 4.0, "larm.raise": 4.0,
            "rleg.swing": 34.0, "lleg.swing": 34.0, "head.nod": 26.0,
        }, dur=5 * F, face="sad")


# ------------------------------------------------------------------ Beat Driver

COMBAT_VERBS = {
    "blitz_strike",
    "blade_clash",
    "parry_counter",
    "aerial_cleave",
    "exchange_flurry",
    "knockback_skid",
    "sword_brake_skid",
    "slash",
    "guard",
}


def infer_beat_mode_and_focus(b: dict, actors: dict) -> tuple[str, str, list[str], str]:
    explicit_mode = b.get("mode")
    txt = b.get("text", "").lower()
    do_verbs = {d.get("do") for d in b.get("do", [])}

    if explicit_mode:
        mode = explicit_mode
    elif "huss_kata" in do_verbs and not (do_verbs & COMBAT_VERBS):
        mode = "kata"
    elif do_verbs & COMBAT_VERBS:
        mode = "duel"
    elif any(k in txt for k in ("severance", "error:", "fractured", "crimson lightning", "myth-rank", "abandoned")):
        mode = "crisis"
    else:
        mode = "dialogue"

    fighters: list[str] = []
    for d in b.get("do", []):
        if d.get("do") in COMBAT_VERBS or d.get("do") == "huss_kata":
            for key in ("who", "target", "attacker"):
                nm = d.get(key)
                if isinstance(nm, str) and nm in actors and nm not in fighters:
                    fighters.append(nm)
    if mode == "duel" and len(fighters) < 2:
        for cand in ("seo_jin", "vaelkor", "kaelos", "abyss_g", "tae_min", "kang", "seo_yeon"):
            if cand in actors and cand not in fighters:
                fighters.append(cand)
                if len(fighters) >= 2:
                    break

    focus = b.get("focus")
    if not focus or focus not in actors:
        spk = str(b.get("speaker") or "").lower()
        cand = LS.SPEAKER_ROLE_MAP.get(spk)
        if cand and cand in actors:
            focus = cand
        else:
            sh0 = (b.get("shots") or [{}])[0].get("on")
            if isinstance(sh0, list) and sh0 and sh0[0] in actors:
                focus = sh0[0]
            elif isinstance(sh0, str) and sh0 in actors:
                focus = sh0
            elif "seo_jin" in actors:
                focus = "seo_jin"
            else:
                focus = next(iter(actors.keys()))

    if any(k in txt for k in ("cheering", "bows", "sunbeams", "restored", "flashed back online", "morning off")):
        mood = "cheer"
    elif mode == "crisis" or "error:" in txt or "severance" in txt:
        mood = "crisis"
    else:
        mood = "ready"

    return mode, focus, fighters, mood


def _resolve_rel_at(b: dict, val, T0: float) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, str):
        s = val.strip()
        if s.startswith("w"):
            if "+" in s:
                base, off = s.split("+", 1)
                return _resolve_rel_at(b, base, T0) + float(off)
            if "-" in s and s[1:].split("-", 1)[0].isdigit():
                base, off = s.split("-", 1)
                return _resolve_rel_at(b, base, T0) - float(off)
            wt = b.get("_wt") or []
            try:
                wi = int(s[1:])
                if 0 <= wi < len(wt):
                    w0 = wt[wi][0] if isinstance(wt[wi], (list, tuple)) else wt[wi]
                    return max(0.0, float(w0) - float(T0))
            except Exception:
                pass
    return 0.0


def _extract_duel_links(b: dict, actors: dict, T0: float, dur: float) -> dict[str, list[tuple[float, str]]]:
    """Return time-sorted opponent schedule {actor: [(t_switch, opp_name), ...]}."""
    sched: dict[str, list[tuple[float, str]]] = {}
    pair_verbs = ("exchange_flurry", "blitz_strike", "blade_clash", "parry_counter")
    for d in b.get("do", []):
        verb = d.get("do")
        if verb not in pair_verbs:
            continue
        who = d.get("who")
        other = d.get("target") if isinstance(d.get("target"), str) else d.get("attacker")
        if who in actors and other in actors and who != other:
            t_v = _resolve_rel_at(b, d.get("at", 0.0), T0)
            t_sw = max(0.0, t_v - (0.28 if verb == "blitz_strike" else 0.14))
            sched.setdefault(who, []).append((t_sw, other))
            sched.setdefault(other, []).append((t_sw, who))
    for k in list(sched.keys()):
        sched[k].sort(key=lambda x: x[0])
    return sched


def _opp_at(sched: dict[str, list[tuple[float, str]]], nm: str, t: float) -> str | None:
    entries = sched.get(nm)
    if not entries:
        return None
    if isinstance(entries, str):
        return entries
    chosen = entries[0][1]
    for ts, op in entries:
        if ts <= t + 1e-3:
            chosen = op
        else:
            break
    return chosen


def _enforce_duel_facing(actors: dict, opp_sched: dict, dur: float) -> None:
    """Guarantee at 0.08s steps that non-walking fighters never swing or idle with backs turned."""
    if not opp_sched:
        return
    n_s = max(2, int(round(dur / 0.08)))
    for k in range(n_s):
        t = min(dur - 0.02, k * 0.08)
        for nm in list(opp_sched.keys()):
            opp_nm = _opp_at(opp_sched, nm, t)
            a, b_act = actors.get(nm), actors.get(opp_nm) if opp_nm else None
            if a is None or b_act is None:
                continue
            if not (a.visible_at(t) and b_act.visible_at(t)):
                continue
            if _has_walk_plant(a, t):
                continue
            ax, ay = a.value("root.x", t), a.value("root.y", t)
            bx, by = b_act.value("root.x", t), b_act.value("root.y", t)
            dx, dy = bx - ax, by - ay
            dist = math.hypot(dx, dy)
            if dist < 0.25:
                continue
            yw_cur = a.value("root.yaw", t)
            fx, fy = -math.sin(math.radians(yw_cur)), math.cos(math.radians(yw_cur))
            dot = (fx * dx + fy * dy) / dist
            if dot < 0.86:
                raw = math.degrees(math.atan2(-dx, dy))
                if k == 0 or t < 0.09:
                    yw_tgt = _unwrap_yaw(yw_cur, raw)
                    a.ch["root.yaw"].default = yw_tgt
                    a.ch["root.yaw"].keys = [
                        (kt, kv, ke) for (kt, kv, ke) in a.ch["root.yaw"].keys if kt > t + 0.05
                    ]
                    a.ch["root.yaw"].key(0.0, yw_tgt, "out")
                else:
                    t_lo = max(0.0, t - 0.04)
                    t_hi = min(dur, t + 0.03)
                    yw_prev = a.value("root.yaw", t_lo)
                    yw_tgt = _unwrap_yaw(yw_prev, raw)
                    a.ch["root.yaw"].keys = [
                        (kt, kv, ke) for (kt, kv, ke) in a.ch["root.yaw"].keys
                        if kt < t_lo - 1e-4 or kt > t_hi + 0.02
                    ]
                    a.ch["root.yaw"].key(t_lo, yw_prev, "smooth")
                    a.ch["root.yaw"].key(t_hi, yw_tgt, "out")


def reorient_combatants_after_declip(b: dict, actors: dict, T0: float, dur: float) -> None:
    """Re-lock fighter yaws onto their active opponent after any post-motion de-clip separation."""
    mode, _, fighters, _ = infer_beat_mode_and_focus(b, actors)
    opp_sched = _extract_duel_links(b, actors, T0, dur)
    if mode == "duel" and len(fighters) >= 2:
        for fi, fn in enumerate(fighters):
            if fn not in opp_sched:
                opp_sched[fn] = [(0.0, fighters[1 if fi == 0 else 0])]
    _enforce_duel_facing(actors, opp_sched, dur)


def drive_beat_motion(
    S,
    b: dict,
    actors: dict,
    T0: float,
    dur: float,
    held_map: dict[str, str],
    occupied: dict[str, list[tuple[float, float]]],
) -> None:
    """Drive natural, physics-driven R6 acting, body-yaw orientation & face-to-face combat."""
    if not actors:
        return
    mode, focus, fighters, mood = infer_beat_mode_and_focus(b, actors)
    still_set = set(b.get("still_actors") or [])
    opp_map = _extract_duel_links(b, actors, T0, dur)
    if len(fighters) >= 2:
        for fi in range(len(fighters)):
            fn = fighters[fi]
            if fn not in opp_map:
                opp_map[fn] = [(0.0, fighters[1 if fi == 0 else 0])]

    raw_wt = b.get("_wt") or []
    wt_rel = []
    for w in raw_wt:
        w0 = float(w[0] if isinstance(w, (list, tuple)) else w)
        if 0.0 <= (w0 - T0) < dur - 0.16:
            wt_rel.append(round(max(0.06, w0 - T0), 3))
    if not wt_rel:
        wt_rel = [round(0.12 + 0.55 * k, 3) for k in range(int(max(1, dur / 0.55))) if 0.12 + 0.55 * k < dur - 0.16]

    phrase_times: list[float] = []
    min_step = 1.25
    for tw in wt_rel:
        if not phrase_times or (tw - phrase_times[-1]) >= min_step:
            phrase_times.append(tw)

    spk_role = str(b.get("speaker") or "").lower()
    quoted_speaker = None
    if spk_role != "system" and ('"' in b.get("text", "")):
        qs = b.get("dialogue_actor") or LS.SPEAKER_ROLE_MAP.get(spk_role) or focus
        if qs in actors:
            quoted_speaker = qs

    # Detect actors intentionally turning/walking away (e.g. tae_min fleeing in Beat 28)
    fleeing_actors: set[str] = set()
    for d in b.get("do", []):
        if d.get("do") in ("run", "walk", "lay_weapon_bow"):
            nm = d.get("who")
            if nm in actors and (mode == "crisis" and d.get("do") == "run" and d.get("to", [0, 0])[1] > 4.5):
                fleeing_actors.add(nm)

    # Collect major combat / explosion impacts for battlefield shockwave reactions
    impact_events: list[tuple[float, float, float]] = []
    for ef in S.effects:
        ek = str(ef.get("kind", ""))
        if ek in ("impact", "bvfx_clash_burst", "bvfx_severance_dome", "bvfx_solar_judgment", "bvfx_calamity_beam"):
            te = float(ef.get("t", 0.0))
            if 0.22 <= te <= dur - 0.48:
                pos_e = ef.get("pos") or ef.get("frm") or [0.0, 0.0, 0.0]
                if not impact_events or abs(te - impact_events[-1][0]) >= 0.85:
                    impact_events.append((te, float(pos_e[0]), float(pos_e[1])))

    def _focal_xy_at(t_s: float) -> tuple[float, float]:
        if len(fighters) >= 2:
            xs = [actors[fn].value("root.x", t_s) for fn in fighters[:2] if fn in actors]
            ys = [actors[fn].value("root.y", t_s) for fn in fighters[:2] if fn in actors]
            if xs:
                return sum(xs) / len(xs), sum(ys) / len(ys)
        fa = actors.get(focus)
        if fa is not None:
            return fa.value("root.x", t_s), fa.value("root.y", t_s)
        return 0.0, 0.0

    for idx_a, (name, a) in enumerate(actors.items()):
        item = held_map.get(name)
        occ = occupied.get(name, [])
        seed = sum(ord(c) for c in name) + idx_a * 7
        is_still = name in still_set

        living_hold_layer(a, 0.0, dur, amp_deg=1.45, still_only=is_still)

        if _is_free(occ, 0.0, 0.20):
            if is_still:
                A.pose(a, 0.0, {
                    "torso.pitch": 2.0, "torso.twist": 0.0,
                    "larm.swing": 74.0, "rarm.swing": 80.0, "larm.twist": 60.0, "rarm.twist": 58.0,
                    "rleg.swing": 8.0, "lleg.swing": 2.0, "head.nod": -3.0,
                }, dur=2 * F)
            else:
                init_p = weapon_guard_pose(item, variant=idx_a)
                opp0_nm = _opp_at(opp_map, name, 0.05)
                if opp0_nm and opp0_nm in actors:
                    op = actors[opp0_nm]
                    td0 = _orient_to_xy(a, op.value("root.x", 0.05), op.value("root.y", 0.05), 0.02, dur=0.10, occ_list=occ, turn_body=True)
                    if td0 is not None:
                        init_p["head.turn"] = td0
                elif name not in fleeing_actors and name != focus and (mode in ("duel", "crisis", "dialogue")):
                    fx0, fy0 = _focal_xy_at(0.05)
                    td0 = _orient_to_xy(a, fx0, fy0, 0.02, dur=0.12, occ_list=occ, turn_body=(name not in still_set))
                    if td0 is not None:
                        init_p["head.turn"] = td0
                A.pose(a, 0.0, init_p, dur=2 * F)

        if is_still:
            continue

        is_fighter = (mode in ("duel", "kata") and (name in fighters or name == focus))
        is_speaker = (name == quoted_speaker and not is_fighter)
        is_focus_actor = (name == focus and not is_fighter and not is_speaker)

        if is_fighter:
            for pk, tp in enumerate(phrase_times):
                if tp >= dur - 0.30 or not _is_free(occ, tp - 0.10, tp + 0.40):
                    continue
                pose_g = weapon_guard_pose(item, variant=(pk + idx_a) % 2)
                opp_name = _opp_at(opp_map, name, tp) or next((fn for fn in fighters if fn != name and fn in actors), None)
                opp = actors.get(opp_name) if opp_name else None
                if opp is not None:
                    ox, oy = opp.value("root.x", tp), opp.value("root.y", tp)
                    td = _orient_to_xy(a, ox, oy, tp, dur=0.14, occ_list=occ, turn_body=True)
                    if td is not None:
                        pose_g["head.turn"] = td
                elif S.set in ("kr_hunter_citadel",):
                    # Solo storm training aims cleanly down the courtyard training axis
                    td = _orient_to_xy(a, 0.0, 2.5, tp, dur=0.16, occ_list=occ, turn_body=True)
                    if td is not None:
                        pose_g["head.turn"] = td
                A.pose(a, tp, pose_g, dur=3 * F)
            continue

        if is_speaker:
            for pk, tp in enumerate(phrase_times):
                if tp >= dur - 0.25 or not _is_free(occ, tp - 0.08, tp + 0.38):
                    continue
                A.pose(a, tp, _speaking_pose(item, pk), dur=2.5 * F)
            continue

        if is_focus_actor:
            for pk, tp in enumerate(phrase_times):
                if tp >= dur - 0.25 or not _is_free(occ, tp - 0.08, tp + 0.40):
                    continue
                A.pose(a, tp, weapon_guard_pose(item, variant=pk % 2), dur=3 * F)
            continue

        # Secondary cast & vanguard listeners: orient FULL BODY toward fight/speaker + react physically to shockwaves!
        for pk, tp in enumerate(phrase_times):
            if (pk + idx_a) % 2 != 0:
                continue
            t_sub = min(dur - 0.24, tp + (idx_a % 3) * 0.09)
            if not _is_free(occ, t_sub - 0.08, t_sub + 0.42):
                continue
            pose_l = _listener_react_pose(item, mood, pk // 2, seed)
            if name not in fleeing_actors:
                fx_s, fy_s = _focal_xy_at(t_sub)
                if math.hypot(fx_s - a.value("root.x", t_sub), fy_s - a.value("root.y", t_sub)) >= 0.4:
                    td = _orient_to_xy(a, fx_s, fy_s, t_sub, dur=0.20, occ_list=occ, turn_body=True)
                    if td is not None:
                        pose_l["head.turn"] = td
            A.pose(a, t_sub, pose_l, dur=3.5 * F)

        if name not in fleeing_actors:
            for ti, ix, iy in impact_events:
                dist_i = math.hypot(a.value("root.x", ti) - ix, a.value("root.y", ti) - iy)
                if dist_i <= 18.0 and _is_free(occ, ti - 0.05, ti + 0.44):
                    _orient_to_xy(a, ix, iy, ti, dur=0.14, occ_list=occ, turn_body=True)
                    a.spring_at(ti + 0.04, ["torso", "rarm", "larm"], (0.14, 0.36))
                    A.pose(a, ti + 0.04, {
                        "torso.pitch": -9.0, "torso.twist": -10.0,
                        "rarm.swing": 76.0, "larm.swing": 74.0,
                        "rarm.raise": -18.0, "larm.raise": -18.0,
                        "rleg.swing": 14.0, "lleg.swing": 8.0,
                        "head.nod": -5.0, "head.turn": 0.0,
                    }, dur=2.5 * F, face="shock")
                    A.pose(a, ti + 0.34, weapon_guard_pose(item, variant=idx_a), dur=5 * F)
                    a.spring_at(ti + 0.48, ["torso", "rarm", "larm"], "std")

    _enforce_duel_facing(actors, opp_map, dur)

