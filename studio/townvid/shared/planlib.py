"""Shared plan helpers for townvid episodes (from Ep05 build_plan.py): beat(), one(), two(), az_for(), write_plan()."""
from __future__ import annotations

import json
import os

B: list[dict] = []


def az_for(yaw: float) -> float:
    return round(-yaw * 0.45, 1)


def one(at, who, size="medium", az=0.0, **kw):
    d = {"at": at, "on": who, "size": size, "az": az}
    d.update(kw)
    return d


def two(at, pair, size="medium", az=0.0, **kw):
    d = {"at": at, "on": list(pair), "size": size, "az": az, "world_az": True}
    d.update(kw)
    return d


def ots(at, on, over, side="right", size=0.72, fov=52.0, move="push", amount=0.14, **kw):
    """Over-the-shoulder dialogue/confession shot: foreground shoulder of `over` (soft bokeh under GPU auto-DOF)
    framing `on`'s face cleanly on the rule-of-thirds. Place `over` closer to +y and `on` facing toward `over`."""
    d = {"at": at, "on": on, "over": over, "side": side, "size": size, "fov": fov, "move": move, "amount": amount}
    d.update(kw)
    return d


def low_hero(at, who, size="medium", az=0.0, move="push", amount=0.22, **kw):
    """Low-angle ground hero shot looking gently upward so giant Christmas trees, lights & snowfall fill the frame."""
    d = {"at": at, "on": who, "size": size, "height": "ground", "az": az, "move": move, "amount": amount}
    if isinstance(who, (list, tuple)):
        d["on"] = list(who)
        d.setdefault("world_az", True)
    d.update(kw)
    return d


def crane_wide(at, pair, az=0.0, move="pull", amount=0.16, **kw):
    """High-angle cinematic crane wide establishing or heartbreak isolation shot."""
    subj = list(pair) if isinstance(pair, (list, tuple)) else pair
    d = {"at": at, "on": subj, "size": "wide", "height": "high", "az": az, "move": move, "amount": amount, "world_az": True}
    d.update(kw)
    return d


def orbit_two(at, pair, size="medium", az=0.0, **kw):
    """Motivated romantic 20-deg camera orbit around a couple during a Christmas Eve confession or hug."""
    d = {"at": at, "on": list(pair), "size": size, "az": az, "move": "orbit", "amount": 0.0, "world_az": True}
    d.update(kw)
    return d


def sakuga_clash(at, pair, size="medium", az=0.0, dutch=6.5, **kw):
    """Low-angle Dutch-tilted Sakuga combat clash shot with 3D orbit/push energy."""
    subj = list(pair) if isinstance(pair, (list, tuple)) else pair
    d = {"at": at, "on": subj, "size": size, "height": "ground", "az": az, "move": "orbit",
         "amount": 0.0, "dutch": dutch, "world_az": True}
    d.update(kw)
    return d


def whip_to(at, who, size="medium", az=0.0, direction="auto", **kw):
    """Kinetic whip-pan transition landing cleanly on `who`."""
    subj = list(who) if isinstance(who, (list, tuple)) else who
    d = {"at": at, "on": subj, "size": size, "az": az, "whip": direction, "move": "push", "amount": 0.14}
    if isinstance(who, (list, tuple)):
        d.setdefault("world_az", True)
    d.update(kw)
    return d


def fly_to(at, from_actor, to_actor, size="medium", az=12.0, **kw):
    """3D S-curve fly-through wrapping around `to_actor`'s head with bokeh separation."""
    d = {"at": at, "on": to_actor, "fly_from": from_actor, "size": size, "az": az, "move": "push", "amount": 0.08}
    d.update(kw)
    return d


def zolly_hero(at, who, zolly_at=None, dur=1.15, fov_delta=0.38, size="medium", az=10.0, **kw):
    """Vertigo Dolly-Zoom locking `who` at steady scale while background warps behind them."""
    subj = list(who) if isinstance(who, (list, tuple)) else who
    d = {
        "at": at, "on": subj, "size": size, "az": az, "move": "hold", "amount": 0.0,
        "dolly_zoom": zolly_at if zolly_at is not None else at, "zolly_dur": dur, "zolly_amount": fov_delta,
    }
    if isinstance(who, (list, tuple)):
        d.setdefault("world_az", True)
    d.update(kw)
    return d


def bullet_cam(at, who, sm_start=None, sm_dur=0.80, orbit_deg=26.0, zoom=0.22, fstop=1.35, size="medium", az=16.0, **kw):
    """Bullet-time orbit + push + shallow bokeh synchronized with slow-mo window."""
    subj = list(who) if isinstance(who, (list, tuple)) else who
    d = {
        "at": at, "on": subj, "size": size, "az": az, "move": "hold", "amount": 0.0,
        "bullet_time": [sm_start if sm_start is not None else at, sm_dur, orbit_deg, zoom, fstop],
    }
    if isinstance(who, (list, tuple)):
        d.setdefault("world_az", True)
    d.update(kw)
    return d


def snap_close(at, who, zoom_at=None, amount=0.34, az=10.0, **kw):
    """Dramatic 4-frame snap zoom into close/medium framing."""
    d = {"at": at, "on": who, "size": "medium", "az": az, "snap_zoom": zoom_at if zoom_at is not None else at, "snap_amount": amount}
    d.update(kw)
    return d


CREATURE_PREFIXES = (
    "abyss_titan", "astral_wisp", "iron_drake", "gatekeeper",
    "queen", "dog", "firefly", "ladybug", "beetle", "cootie", "turkey", "pigeon",
)


def beat(text: str, set_: str, place: dict, do=(), **kw):
    b = {"text": text, "set": set_, "place": place, "do": list(do)}
    b.setdefault("life", [0, 0])
    b.update(kw)
    if "props" in b:
        clean_props = []
        turkeys = list(b.get("turkeys", []))
        for idx, pr in enumerate(b["props"]):
            pname = str(pr.get("prop", ""))
            if pname.partition(":")[0] in CREATURE_PREFIXES:
                pos = pr.get("pos", [0.0, 0.0, 0.0])
                tk = {
                    "id": pr.get("name", f"cr_{idx}"),
                    "style": pname,
                    "at": [pos[0], pos[1], pr.get("yaw", 0.0)],
                    "z": pos[2] if len(pos) > 2 else 0.0,
                    "scale": pr.get("scale", 1.0),
                }
                if "show" in pr:
                    tk["show"] = pr["show"]
                if "hide" in pr:
                    tk["hide"] = pr["hide"]
                if "hover" in pr:
                    tk["hover"] = pr["hover"]
                turkeys.append(tk)
            else:
                clean_props.append(pr)
        b["props"] = clean_props
        if turkeys:
            b["turkeys"] = turkeys
    B.append(b)
    return b


def write_plan(ep_dir: str, clip_dir: str, cast: dict, default_tags: dict | None = None,
               default_weather: str | None = None, extra_tags: bool = False) -> None:
    os.makedirs(clip_dir, exist_ok=True)
    script_words = open(os.path.join(ep_dir, "script.txt"), encoding="utf-8").read().split()
    plan_words = [w for b in B for w in b["text"].split()]
    if script_words != plan_words:
        for i, (a, b) in enumerate(zip(script_words, plan_words)):
            if a != b:
                raise SystemExit(f"script/plan mismatch at word {i}: script={a!r} plan={b!r}")
        raise SystemExit(f"script/plan length mismatch: script={len(script_words)} plan={len(plan_words)}")
    plan: dict = {"cast": cast, "belly": False, "beats": B}
    if default_tags:
        plan["default_tags"] = default_tags
    if default_weather:
        plan["default_weather"] = default_weather
    if extra_tags:
        plan["extra_tags"] = True
    out = os.path.join(clip_dir, "plan.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2)
    n_fx = sum(1 for b in B for p in b.get("props", []) if str(p.get("prop", "")).startswith("fx_"))
    print(f"[plan] Wrote {out} ({len(B)} beats, {len(plan_words)} words, {n_fx} Forma VFX props)")

