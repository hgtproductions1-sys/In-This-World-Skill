"""Automatic staging: plan.json (beats: line, place, marks, actions, optional shots) -> animated segments.

A clip folder with plan.json gets this story.py (make_video.py writes it):

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
    import plan_story
    FPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))

plan.json
{
  "cast": {"leo": "red", "mia": "mia"},                 role -> avatar (assets/avatars_classic/<avatar> preferred)
  "beats": [
    {"text": "In this world, when you fall for someone, you literally fall.",   exact script words, in order
     "set": "school_front",                                                     render/sets.py, sets_school, setlib
     "place": {"leo": [-7, 0.5, -90], "mia": [9, -1.5, 90]},                    x, y, yaw (yaw 0 faces the camera +y)
     "do": [{"who": "leo", "do": "run", "to": [-0.5, 0.5], "at": "w0"},
            {"who": "leo", "do": "face", "face": "love", "at": "w5"},
            {"who": "leo", "do": "fall", "at": "w9"}],                          fall: the IMPACT lands at that word
     "shots": [{"at": "w0", "on": "leo", "size": "medium", "height": "chest", "az": 45, "follow": true}],  optional
     "life": [4, 2],            extras: walkers, idle groups (default from the set; [0, 0] = nobody)
     "bus": "w2",               a school bus passes behind (school_front)
     "sfx": [["sparkle", "w5", 0.5]],
     "look": "hall_night"}      optional look override
  ]
}

"at": "wN" = start of the beat's N-th word (0-based), "wN+0.3" / "wN-0.2" offsets, or seconds from the beat start.
Verbs: walk run scurry carry (to [x,y], "stop": false keeps walking), fall (face, direction), fall_back,
drop (height: falls out of the sky, impact at "at"), sink (to/by, slam), pop (out of the floor), slide (dist, after a fall), backwards (dist, dur), get_up,
help_up (target), jump (dx, dy, height), hop, pose (pose, face), look (turn, nod), nod, shock, wave (side),
point (xy), face (face), turn (yaw), alive (until), hide, show, sfx (name, gain), hold (item), sit (on), stand,
lie, sleep (on: bed), eat (item, until), ride (to, until), give (to, item). See STORY_PIPELINE "Using the set".
Actors with no actions in a beat stay alive (breathing). Shots: omitted -> automatic coverage (a cut every
<= 2.2 s, size/angle variety, follow on walkers, a low kick shot on every fall, a punch on reactions).
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402
import walk as W  # noqa: E402
import jump as J  # noqa: E402
import fall as FL  # noqa: E402
import sit as SI  # noqa: E402
import act as A  # noqa: E402
import shots as C  # noqa: E402
import crowd  # noqa: E402
import setinfo  # noqa: E402
import propinfo  # noqa: E402
import use as U  # noqa: E402
import sakuga_combat as SK  # noqa: E402
import r6_alive as R6A  # noqa: E402
import lip_sync as LS  # noqa: E402

F = anim.F30
FPS = int(os.environ.get("BOUNCE_FPS", "24"))
AUTO = [("medium", "chest", 20), ("wide", "chest", -35), ("close", "chest", 10), ("medium", "high", 55),
        ("medium", "ground", -50), ("wide", "high", 120), ("close", "chest", -25)]


def _words(text):
    return [w for w in text.split() if w.strip()]


def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


class Plan:
    def __init__(self, clip):
        self.clip = clip
        self.p = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
        tp = os.path.join(clip, "timings.json")
        self.tm = json.load(open(tp)) if os.path.exists(tp) else None
        self._time_beats()

    def _time_beats(self):
        beats = self.p["beats"]
        if self.tm:
            words, times = self.tm["words"], self.tm["times"]
            dur = self.tm["duration"]
        else:                                    # no voice yet: 2.6 words per second placeholder timing
            words = [w for b in beats for w in _words(b["text"])]
            times = [[i / 2.6, (i + 1) / 2.6] for i in range(len(words))]
            dur = len(words) / 2.6 + 0.5
        k = 0
        for b in beats:
            bw = _words(b["text"])
            b["_wt"] = []
            b["_wj"] = []
            for w in bw:
                # tolerate small mismatches: search forward a few words for the same word
                j = k
                while j < min(len(words), k + 4) and _norm(words[j]) != _norm(w):
                    j += 1
                if j >= len(words) or _norm(words[j]) != _norm(w):
                    j = min(k, len(words) - 1)
                b["_wt"].append(times[j][0])
                b["_wj"].append((words[j], float(times[j][0]), float(times[j][1])))
                k = j + 1
        for i, b in enumerate(beats):
            t0 = 0.0 if i == 0 else b["_wt"][0]
            t1 = beats[i + 1]["_wt"][0] if i + 1 < len(beats) else dur
            b["_t0"], b["_t1"] = t0, t1
            f0_b, f1_b = frames_of(t0, t1)
            T0_b = f0_b / FPS
            b["_wspans"] = [(wd, max(0.0, ws - T0_b), max(0.0, we - T0_b)) for (wd, ws, we) in b.get("_wj", [])]
        self.duration = dur

    def segments(self):
        return [("b%02d" % i, b["_t0"], b["_t1"], b.get("set", "baseplate"), None) for i, b in enumerate(self.p["beats"])]


def frames_of(t0, t1):
    return int(round(t0 * FPS)), int(round(t1 * FPS))


def _at(b, v, T0):
    """'wN[+-x]' or seconds-from-beat-start -> segment-local seconds."""
    if isinstance(v, (int, float)):
        return max(0.0, b["_t0"] - T0 + v)
    m = re.match(r"w(\d+)\s*([+-]\s*[\d.]+)?$", str(v).strip())
    if not m:
        return max(0.0, b["_t0"] - T0)
    i = min(int(m.group(1)), len(b["_wt"]) - 1)
    off = float(m.group(2).replace(" ", "")) if m.group(2) else 0.0
    return max(0.0, b["_wt"][i] - T0 + off)


# ------------------------------------------------------------------ story helpers (segment-local times)

def fall_now(S, a, t, face="love", direction=1):
    t0 = t - 5 * F
    if face:
        a.face(t0 - F, face)
    W.release(a, t0 - F)
    FL.trip_fall(a, t0, direction=direction, scene=S)


def drop_from(a, s, e, h):
    @a.layer
    def fn(actor, t):
        if t <= s:
            return {"root.z": h}
        if t >= e:
            return {}
        u = (t - s) / (e - s)
        return {"root.z": h * (1 - u * u)}


def slide(a, s, dist, dur=0.45):
    x0, y0 = a.value("root.x", s), a.value("root.y", s)
    yaw = math.radians(a.value("root.yaw", s))
    fx, fy = -math.sin(yaw), math.cos(yaw)
    d_safe = max(0.06, float(dur))
    a.hold(max(0.0, s), ["root.x", "root.y"])
    for si in range(1, 6):
        u = si / 5.0
        f_u = 1.0 - (1.0 - u) ** 2.6
        a.ch["root.x"].key(s + d_safe * u, x0 + fx * dist * f_u, "linear")
        a.ch["root.y"].key(s + d_safe * u, y0 + fy * dist * f_u, "linear")

    @a.layer
    def _slide_lean(_actor, t, ta=s, tb=s + d_safe, sgn=(1.0 if dist >= 0 else -1.0)):
        if t < ta or t > tb:
            return {}
        u = (t - ta) / max(1e-4, tb - ta)
        return {"torso.pitch": sgn * 10.0 * math.sin(math.pi * u)}


def backwards(a, s, e, dist):
    yaw = math.radians(a.value("root.yaw", s))
    x0, y0 = a.value("root.x", s), a.value("root.y", s)
    a.hold(s, ["root.x", "root.y"])
    a.ch["root.x"].key(e, x0 + math.sin(yaw) * dist, "linear")
    a.ch["root.y"].key(e, y0 - math.cos(yaw) * dist, "linear")

    @a.layer
    def fn(actor, t):
        if t < s or t > e:
            return {}
        k = math.sin(2 * math.pi * (t - s) / (10 * F))
        return {"lleg.swing": 26 * k, "rleg.swing": -26 * k, "larm.swing": -22 * k, "rarm.swing": 22 * k,
                "root.z": 0.05 * abs(k), "torso.pitch": -6}


def reach_down(a, t):
    W.release(a, t - F)
    A.pose(a, t, {"torso.pitch": 42, "head.nod": 18, "rarm.swing": 75, "larm.swing": 20, "rarm.raise": 6}, dur=2 * F)


def straighten(a, t, face=None):
    A.pose(a, t, {"torso.pitch": 0, "head.nod": 0, "rarm.swing": 0, "larm.swing": 0, "rarm.raise": 0}, dur=2 * F,
           face=face)


def bus_pass(S, t_mid, y=-9.5, speed=42.0, direction=1):
    span = 140.0
    ta, tb = t_mid - span / 2 / speed, t_mid + span / 2 / speed
    yaw = 0.0 if direction > 0 else 180.0
    S.props.append(dict(kind="bus", pos=(-direction * span / 2, y, 0.06), yaw=yaw,
                        path=[(ta, -direction * span / 2, y, yaw), (tb, direction * span / 2, y, yaw)]))
    S.effect(t_mid - 3.0, "sfx", name="bus_pass", gain=0.45)


# ------------------------------------------------------------------ creature props (turkey)

def _turkey_keys(start, legs, pecks, dur, speed=5.5, z0=0.0):
    """Waddle keys: start (t, x, y, yaw); legs [(t, x, y)] walk to each point from t; pecks [t]. Body bobs and
    rocks while walking, a peck pitches the whole bird forward. Keys every 1/12 s."""
    t0, x, y, yaw = start
    plan = []                         # (t_start, t_end, x0, y0, x1, y1)
    cx, cy, ct = x, y, t0
    for (t, x1, y1) in legs:
        ts = max(t, ct)
        d = math.hypot(x1 - cx, y1 - cy)
        plan.append((ts, ts + d / speed, cx, cy, x1, y1))
        cx, cy, ct = x1, y1, ts + d / speed
    keys = []
    n = int(dur * 12) + 1
    yw = yaw
    for i in range(n):
        t = i / 12.0
        px, py, z, rock, moving = x, y, 0.0, 0.0, False
        for (a, b_, x0, y0, x1, y1) in plan:
            if t >= b_:
                px, py = x1, y1
            elif t >= a:
                u = (t - a) / max(1e-6, b_ - a)
                px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
                yw = math.degrees(math.atan2(-(x1 - x0), (y1 - y0)))
                z = 0.18 * abs(math.sin((t - a) * 14))
                rock = 8 * math.sin((t - a) * 14)
                moving = True
                break
        pitch = 0.0
        for pk in pecks:
            if 0 <= t - pk < 0.35:
                pitch = -28 * math.sin(math.pi * (t - pk) / 0.35)
        if not moving and pitch == 0.0:
            z = 0.03 * math.sin(t * 5)
        keys.append((t, px, py, yw + rock, z + z0, pitch))
        x, y = px, py
    return keys


def add_turkeys(S, b, at, actors):
    """beat["turkeys"]: [{"id": "t1", "at": [x, y, yaw] or actor name, "show": "w3" (default 0), "hide": "w9",
    "walk": [["w4", x, y], ...], "pecks": ["w12"], "scale": 1.0}] -> animated turkey props.
    Verbs: {"who": "dad", "do": "turkey", "id": "t1", "at": "w5"} hides the person and pops the turkey in at their
    spot; {"who": "jax", "do": "unturkey", "id": "t1", "at": ...} pops the person back and removes the turkey."""
    out = {}
    for tk in b.get("turkeys", []):
        show = at(tk["show"]) if "show" in tk else 0.0
        if isinstance(tk.get("at"), str) and tk["at"] in actors:
            a = actors[tk["at"]]
            x, y, yaw = a.value("root.x", show), a.value("root.y", show), a.value("root.yaw", show)
        else:
            x, y, yaw = (tk.get("at") or [0, 0, 0])[:3]
        vis = [[0.0, show <= 0.0]]
        if show > 0:
            vis.append([show, True])
        if "hide" in tk:
            vis.append([at(tk["hide"]), False])
        legs = [(at(w[0]), w[1], w[2]) for w in tk.get("walk", [])]
        keys = _turkey_keys((0.0, x, y, yaw), legs, [at(p) for p in tk.get("pecks", [])], S.duration,
                            speed=tk.get("speed", 5.5), z0=tk.get("z", 0.0))
        if tk.get("trail") in actors:                # glued to an actor's path (e.g. the person who poofed)
            src = actors[tk["trail"]]
            keys = [(t, src.value("root.x", t), src.value("root.y", t), src.value("root.yaw", t), z, pt)
                    for (t, _x, _y, _yw, z, pt) in keys]
        # cooties creatures: "z_keys" [["w3", -9], ["w5", 0]] (rise out of the sand / dive), "hover": 0.3 (buzzing
        # bob for fliers), "scale_keys" [["w9", 1], ["w11", 0.2]] (shrink / grow, x the base scale)
        zk = [(at(w), v) for w, v in tk.get("z_keys", [])]
        sk = [(at(w), v) for w, v in tk.get("scale_keys", [])]
        hov = tk.get("hover", 0.0)
        if zk or sk or hov:
            def _lerp(ks, t, dflt):
                if not ks:
                    return dflt
                if t <= ks[0][0]:
                    return ks[0][1]
                for (ta, va), (tb, vb) in zip(ks, ks[1:]):
                    if ta <= t <= tb:
                        u = (t - ta) / max(1e-6, tb - ta)
                        u = u * u * (3 - 2 * u)
                        return va + (vb - va) * u
                return ks[-1][1]
            base = tk.get("scale", 1.0)
            keys = [(t, x_, y_, yw, (_lerp(zk, t, z) if zk else z) + hov * math.sin(t * 2 * math.pi * 1.4), pt,
                     base * _lerp(sk, t, 1.0))
                    for (t, x_, y_, yw, z, pt) in keys]
        S.props.append(dict(kind="turkey", pos=(x, y, 0.0), yaw=yaw, scale=tk.get("scale", 1.0), path=keys,
                            vis=vis, style=tk.get("style", "turkey")))
        out[tk["id"]] = (x, y)
    return out


# ------------------------------------------------------------------ follower crowds

def add_followers(S, b, at, actors, cast, seed):
    """beat["followers"]: [{"leader": "jax", "n": 30, "cols": 5, "gap": 2.0, "row": 2.2, "back": 3.0,
    "leave": "w12", "gait": "walk", "avatars": [...]}] -> extras in a block BEHIND the leader that walk where he
    walks (same start/end, each a beat later), stand idle when he stands, and with "leave" turn around one by one
    and walk away. Formation is built against the leader's heading over the beat."""
    import random
    for k, fd in enumerate(b.get("followers", [])):
        L = actors[fd["leader"]]
        dur = S.duration
        x0, y0 = L.value("root.x", 0.0), L.value("root.y", 0.0)
        x1, y1 = L.value("root.x", dur), L.value("root.y", dur)
        moving = math.hypot(x1 - x0, y1 - y0) > 1.0
        hd = math.radians(L.value("root.yaw", 0.0)) if not moving else math.atan2(-(x1 - x0), (y1 - y0))
        fx, fy = -math.sin(hd), math.cos(hd)           # leader forward
        rx, ry = fy, -fx                               # leader right
        n, cols = fd.get("n", 20), fd.get("cols", 5)
        gap, row, back = fd.get("gap", 2.0), fd.get("row", 2.3), fd.get("back", 3.2)
        rng = random.Random(seed * 31 + k)
        pool = fd.get("avatars") or [a for a in crowd.EXTRAS if a not in set(cast.values())]
        leave = at(fd["leave"]) if "leave" in fd else None
        for i in range(n):
            r, c = i // cols, i % cols
            off_r = (c - (cols - 1) / 2) * gap + rng.uniform(-0.35, 0.35)
            off_b = back + r * row + rng.uniform(-0.3, 0.3)
            sx = x0 - fx * off_b + rx * off_r
            sy = y0 - fy * off_b + ry * off_r
            yaw = math.degrees(math.atan2(-fx, fy))
            a = S.actor(crowd._name(S), avatar=rng.choice(pool), x=sx, y=sy, yaw=yaw)
            a.extra = True
            a.face(0.0, rng.choice(("happy", "neutral", "joy", "smug")))
            if "appear" in fd:                          # pops in on a cue (one by one, front rows first)
                ta = at(fd["appear"]) + i * fd.get("appear_step", 0.03)
                a.visible = [(0.0, False), (ta, True)]
                if i % 6 == 0:
                    S.effect(ta, "sparkle", pos=(sx, sy, 5.0), n=1)
            if fd.get("loop"):                          # copy the leader's action (brushing teeth, waving...)
                A.loop(a, at(fd.get("loop_at", 0.0)) + rng.uniform(0, 0.2), leave if leave else dur, kind=fd["loop"])
            if moving:
                ex = x1 - fx * off_b + rx * off_r
                ey = y1 - fy * off_b + ry * off_r
                W.walk(a, 0.12 + 0.05 * r + rng.uniform(0, 0.12), ex, ey, scene=S, gait=fd.get("gait", "walk"),
                       stop_at_end=not fd.get("through", False))
            elif not fd.get("loop"):
                SI.hold(a, 0.0, leave if leave else dur, kind="alive")
            if leave is not None:                       # one by one: turn around and walk away
                tl = leave + (n - 1 - i) * fd.get("leave_step", 0.06) + rng.uniform(0, 0.1)
                ax, ay = a.value("root.x", tl), a.value("root.y", tl)
                W.walk(a, tl, ax - fx * 40 + rx * rng.uniform(-6, 6), ay - fy * 40 + ry * rng.uniform(-6, 6),
                       scene=S, stop_at_end=False)


# ------------------------------------------------------------------ sinking (heavy = sinks into the floor)

def _sink_layer(a):
    """Additive root.z layer driven by a.sink_keys [(t, depth, dur)] (depth in studs below the floor)."""
    if getattr(a, "_sink_on", False):
        return
    a._sink_on = True

    @a.layer
    def fn(actor, t):
        d = actor.sink_start
        for (t0, depth, dur) in sorted(actor.sink_keys):
            if t >= t0 + dur:
                d = depth
            elif t > t0:
                u = (t - t0) / dur
                e = 1 - (1 - u) ** 3 + 0.12 * math.sin(math.pi * u) * (1 if depth > d else -1)   # small overshoot
                d = d + (depth - d) * min(1.1, e)
                break
            else:
                break
        return {"root.z": -d} if d else {}


# ------------------------------------------------------------------ cooties: bug stages + flying (2026-11-19)
# a.bug_keys [(t, stage, dur)] -> baked "bug" (0..3): 0-1 green spots climb the body (arm, torso, legs, head),
# 2 = antennae pop out, 3 = wings (flapping). Rendered by blender_render (_bug_kit).

CHEAT = 1.8      # hug / high five / draw: face a point this far toward the camera side (+y) of the partner, so
                 # both faces read on camera (stage "cheating out") instead of pure profiles


def _contact(S, a, b, t0, t1):
    """Intended body contact between a and b from t0 to t1 (hug, carry, high five): the collision check skips it."""
    if not hasattr(S, "contacts"):
        S.contacts = []
    S.contacts.append(((a.name, b.name), t0, t1))


def bug_to(a, t, stage, dur=0.6):
    if not hasattr(a, "bug_keys"):
        a.bug_keys = [(0.0, getattr(a, "bug_start", 0.0), 0.0)]
    a.bug_keys.append((t, max(0.0, min(3.0, stage)), dur))


def _fly_layer(a):
    """Additive root.z layer from a.fly_keys [(t, height, dur)]: eased take-off/landing, a buzz bob in the air."""
    if getattr(a, "_fly_on", False):
        return
    a._fly_on = True

    @a.layer
    def fn(actor, t):
        h = 0.0
        for (t0, hh, dur) in sorted(actor.fly_keys):
            if t >= t0 + dur:
                h = hh
            elif t > t0:
                u = (t - t0) / dur
                h = h + (hh - h) * (1 - (1 - u) ** 3)
                break
            else:
                break
        if h <= 0.01:
            return {}
        return {"root.z": h + 0.25 * math.sin(t * 2 * math.pi * 1.6) * min(1.0, h / 1.5)}


def fly_to(a, t, h, dur=0.5):
    if not hasattr(a, "fly_keys"):
        a.fly_keys = [(0.0, getattr(a, "fly_start", 0.0), 0.0)]
    a.fly_keys.append((t, h, dur))
    _fly_layer(a)


GIRTH_AT = 2.6     # sunk this deep (studs) = full belly (girth 1.0)
BELLY = True       # plan.json "belly": false -> sinking does not grow a belly (e.g. grounded = sinks, not heavy)


def girth_to(a, t, g, dur=0.35):
    if not hasattr(a, "girth_keys"):
        a.girth_keys = [(0.0, min(1.0, getattr(a, "sink_start", 0.0) / GIRTH_AT), 0.0)]
    a.girth_keys.append((t, max(0.0, min(1.0, g)), dur))


def sink_to(a, t, depth, dur=0.35):
    if not hasattr(a, "sink_keys"):
        a.sink_keys, a.sink_start = [], getattr(a, "sink_start", 0.0)
    a.sink_keys.append((t, depth, dur))
    _sink_layer(a)
    if BELLY:
        girth_to(a, t, depth / GIRTH_AT, dur)            # heavier = bigger belly (and back when lifted)


def hold_item(a, item, t0, t1):
    if not hasattr(a, "held"):
        a.held = []
    a.held.append([item, round(t0, 3), round(t1, 3)])


def _depth_at(a, t):
    d = getattr(a, "sink_start", 0.0)
    for (t0, depth, dur) in sorted(getattr(a, "sink_keys", [])):
        if t0 <= t:
            d = depth
    return d


# ------------------------------------------------------------------ build one beat

def build_beat(plan, i):
    global BELLY
    BELLY = plan.p.get("belly", True)
    b = plan.p["beats"][i]
    f0, f1 = frames_of(b["_t0"], b["_t1"])
    T0 = f0 / FPS
    S = anim.Scene("beat_%02d" % i, duration=(f1 - f0) / FPS, set_name=b.get("set", "baseplate"))
    if b.get("look"):
        S.look = b["look"]
    cast = plan.p["cast"]
    who = set(b.get("place", {})) | {d["who"] for d in b.get("do", []) if "who" in d}
    actors = {}
    for k, name in enumerate(sorted(who)):
        x, y, yaw = (b.get("place", {}).get(name) or [-3.5 * (len(who) - 1) / 2 + 3.5 * k, 0.0, 0.0])[:3]
        actors[name] = S.actor(name, avatar=cast.get(name, name), x=x, y=y, yaw=yaw)
        pl = b.get("place", {}).get(name) or []
        if len(pl) > 3 and pl[3]:                      # 4th value: already sunk this deep (studs)
            actors[name].sink_start = pl[3]
            actors[name].sink_keys = []
            _sink_layer(actors[name])
            if BELLY:
                girth_to(actors[name], 0.0, pl[3] / GIRTH_AT, 0.0)
    for name, st in (b.get("bugs") or {}).items():      # "bugs": {"lily": 2} = starts the beat at that bug stage
        if name in actors:
            actors[name].bug_start = float(st)
            bug_to(actors[name], 0.0, float(st), 0.0)
    for name, h in (b.get("flying") or {}).items():     # "flying": {"fogg": 5} = starts the beat in the air
        if name in actors:
            actors[name].fly_start = float(h)
            fly_to(actors[name], 0.0, float(h), 0.0)
    at = lambda v: _at(b, v, T0)  # noqa: E731
    dur = S.duration
    raw_sm = b.get("slowmo") or []
    if isinstance(raw_sm, dict):
        raw_sm = [raw_sm]
    for sm in raw_sm:
        t0_sm = at(sm["at"]) if "at" in sm else at(sm.get("t0", 0.0))
        if "to" in sm:
            t1_sm = at(sm["to"])
        else:
            t1_sm = t0_sm + float(sm.get("dur", 1.2))
        t0_sm = max(0.0, float(t0_sm))
        t1_sm = min(dur, float(t1_sm))
        if t1_sm > t0_sm + 0.05:
            S.add_slowmo(t0_sm, t1_sm, factor=float(sm.get("factor", 0.25)))
    use_r6_alive = bool(plan.p.get("r6_alive") or plan.p.get("default_tags"))
    busy, falls, walkers, reactions = set(), [], [], []
    held_map = {}
    occupied = {nm: [] for nm in actors}

    def _occ(nm, t_a, t_b):
        if nm in occupied:
            occupied[nm].append((max(0.0, float(t_a)), min(dur, float(t_b))))

    for d in b.get("do", []):
        verb = d["do"]
        t = at(d.get("at", 0.0))
        if verb == "sfx":
            S.effect(t, "sfx", name=d["name"], gain=d.get("gain", 0.8), dur=d.get("dur"))
            continue
        a = actors[d["who"]]
        busy.add(d["who"])
        if verb in ("walk", "run", "scurry", "carry"):
            gait = "walk" if verb == "walk" else verb
            t_w1 = W.walk(a, t, d["to"][0], d["to"][1], scene=S, gait=gait, stop_at_end=d.get("stop", verb != "run"))
            _occ(d["who"], t - 0.08, (t_w1 if isinstance(t_w1, (int, float)) else t + 1.8) + 0.12)
            walkers.append((t, a))
            if d.get("plow"):                        # sunk and moving: floor chunks and dust kick up along the path
                px, py = a.value("root.x", t), a.value("root.y", t)
                tt = t + 0.15
                while tt < dur - 0.1:
                    qx, qy = a.value("root.x", tt), a.value("root.y", tt)
                    if math.hypot(qx - px, qy - py) > 0.9:
                        S.effect(tt, "dust", pos=(qx, qy, 0.0), n=6, spread=1.6, size=0.5)
                        px, py = qx, qy
                    tt += 0.3
                S.effect(t + 0.1, "sfx", name="whoosh", gain=0.35)
        elif verb == "fall":
            fall_now(S, a, t, face=d.get("face", "love"), direction=d.get("direction", 1))
            S.effect(t, "sfx", name="thud", gain=d.get("gain", 0.8))
            _occ(d["who"], t - 0.1, dur)
            falls.append((t, a))
        elif verb == "drop":
            h = d.get("height", 8.0)
            drop_from(a, max(0.0, t - d.get("time", 0.7)), t, h)
            fall_now(S, a, t, face=d.get("face", "love"))
            S.effect(t, "sfx", name="thud", gain=1.0)
            S.effect(t, "impact", pos=(a.value("root.x", t), a.value("root.y", t), 0.3))
            _occ(d["who"], max(0.0, t - d.get("time", 0.7)), dur)
            falls.append((t, a))
        elif verb == "fall_back":
            FL.fall_back(a, t, scene=S)
            S.effect(t + 0.2, "sfx", name="thud", gain=0.8)
            _occ(d["who"], t - 0.1, dur)
            falls.append((t + 0.2, a))
        elif verb == "slide":
            slide(a, t, d.get("dist", 6.0), d.get("dur", 0.55))
            S.effect(t + 0.1, "sfx", name="whoosh", gain=0.5)
            _occ(d["who"], t, t + d.get("dur", 0.55) + 0.15)
        elif verb == "backwards":
            backwards(a, t, t + d.get("dur", 1.4), d.get("dist", 5.0))
            _occ(d["who"], t, t + d.get("dur", 1.4))
        elif verb == "get_up":
            FL.get_up(a, t, scene=S)
            _occ(d["who"], t, t + 0.7)
        elif verb == "help_up":
            tg = actors[d["target"]]
            _contact(S, a, tg, max(0.0, t - 0.3), dur)
            reach_down(a, t)
            FL.get_up(tg, t + 0.6, scene=S)
            straighten(a, t + 0.8)
            S.effect(t + 0.7, "sfx", name="boing", gain=0.4)
            _occ(d["who"], t - 0.1, t + 1.1)
            _occ(d["target"], t, t + 1.2)
        elif verb == "jump":
            J.jump(a, t, dx=d.get("dx", 0.0), dy=d.get("dy", 0.0), height=d.get("height"), scene=S)
            _occ(d["who"], t - 0.1, t + 0.75)
        elif verb == "hop":
            J.hop(a, t, scene=S)
            _occ(d["who"], t - 0.08, t + 0.45)
        elif verb == "pose":
            A.pose(a, t, d["pose"], face=d.get("face"))
            _occ(d["who"], t - 0.08, t + 0.50)
            reactions.append((t, a))
        elif verb == "look":
            A.look(a, t, turn=d.get("turn", 0.0), nod=d.get("nod", 0.0))
        elif verb == "nod":
            A.nod(a, t)
        elif verb == "shock":
            A.shock(a, t)
            _occ(d["who"], t - 0.10, t + 0.65)
            reactions.append((t, a))
        elif verb == "wave":
            A.wave(a, t, side=d.get("side", "r"), face=d.get("face", "happy"))
            _occ(d["who"], t - 0.08, t + 0.85)
        elif verb == "point":
            A.point(a, t, at_xy=tuple(d.get("xy", (0.0, 8.0))), face=d.get("face"))
            _occ(d["who"], t - 0.08, t + 0.60)
        elif verb == "face":
            a.face(t, d["face"])
        elif verb == "turn":
            W.turn(a, t, d.get("yaw", 0.0), scene=S)
            _occ(d["who"], t - 0.05, t + 0.35)
        elif verb == "alive":
            SI.hold(a, t, at(d["until"]) if "until" in d else dur, kind="alive")
        elif verb == "turkey":                       # the person poofs into turkey `id` (its show time = t)
            a.show(t, False)
            S.effect(t, "sparkle", pos=(a.value("root.x", t), a.value("root.y", t), 2.5), n=4, area=1.2)
            S.effect(t, "dust", pos=(a.value("root.x", t), a.value("root.y", t), 0.0), n=9, spread=2.2)
            S.effect(t, "sfx", name="ui_pop", gain=0.6)
            S.effect(t, "sfx", name="sparkle", gain=0.4)
            reactions.append((t, a))
        elif verb == "unturkey":                     # the person pops back (turkey `id` hides at t)
            a.visible = [(0.0, False), (t, True)]
            S.effect(t, "sparkle", pos=(a.value("root.x", t), a.value("root.y", t), 2.5), n=5, area=1.5)
            S.effect(t, "sfx", name="sparkle", gain=0.6)
            reactions.append((t, a))
        elif verb == "sink":                         # {"to": depth studs (0 = standing on the floor), "dur"}
            sink_to(a, t, d.get("to", _depth_at(a, t) + d.get("by", 0.3)), d.get("dur", 0.35))
            if d.get("slam"):                        # "slam": true = a hard drop: thud, dust ring, floor impact
                px, py = a.value("root.x", t), a.value("root.y", t)
                S.effect(t + 0.05, "sfx", name="thud", gain=0.9)
                S.effect(t + 0.05, "dust", pos=(px, py, 0.0), n=9, spread=2.0)
                S.effect(t + 0.05, "impact", pos=(px, py, 0.05), style="ground", radius=2.0)
                reactions.append((t, a))
            else:
                S.effect(t, "sfx", name="hit_soft_light", gain=0.4)
        elif verb == "pop":                          # pop out of the floor like a cork: fast rise + hop + dust
            sink_to(a, t, 0.0, d.get("dur", 0.22))
            J.hop(a, t + d.get("dur", 0.22), scene=S)
            px, py = a.value("root.x", t), a.value("root.y", t)
            S.effect(t, "dust", pos=(px, py, 0.0), n=8, spread=1.8)
            S.effect(t, "sfx", name="boing", gain=0.6)
            S.effect(t + 0.1, "sparkle", pos=(px, py, 4.5), n=2, area=1.0)
            reactions.append((t, a))
        elif verb == "hold":                         # {"item": any propinfo.HAND item, "until", "arm": "down"}
            t_end = at(d["until"]) if "until" in d else dur
            item = d.get("item", "phone")
            hold_item(a, item, t, t_end)
            held_map[d["who"]] = item
            if item not in ("phone", "camera") and d.get("arm") != "down":
                if use_r6_alive:
                    A.pose(a, t, R6A.weapon_guard_pose(item), face=d.get("face"))
                else:
                    A.pose(a, t, {"rarm.swing": 88, "rarm.raise": -4}, face=d.get("face"))
                    if t_end < dur - 0.2:
                        A.pose(a, t_end, {"rarm.swing": 0, "rarm.raise": 0})
        elif verb == "selfie":                       # arm up, flash, click, sinks a notch
            A.pose(a, t - 0.25, {"rarm.swing": 150, "rarm.raise": -12, "head.nod": -12, "larm.swing": 0},
                   face=d.get("face", "smug"))
            hold_item(a, "phone", max(0.0, t - 0.45), t + 0.9)
            S.effect(t, "flash", color="#ffffff", half=1.5, peak=d.get("flash", 0.45), frames=5)
            S.effect(t, "sfx", name="ui_toggle", gain=0.6)
            if d.get("sink", 0.3):
                sink_to(a, t + 0.05, _depth_at(a, t) + d.get("sink", 0.3), 0.3)
                S.effect(t + 0.1, "sfx", name="hit_soft_light", gain=0.3)
            _occ(d["who"], t - 0.3, t + 0.9)
            reactions.append((t, a))
        elif verb == "photo":                        # camera to the eye, flash; the target rises a notch
            A.pose(a, t - 0.3, {"rarm.swing": 95, "larm.swing": 95, "rarm.raise": 18, "larm.raise": 18,
                                "head.nod": 5}, face=d.get("face", "happy"))
            hold_item(a, d.get("item", "camera"), max(0.0, t - 0.5), t + 1.0)
            S.effect(t, "flash", color="#ffffff", half=2.0, peak=d.get("flash", 0.6), frames=6)
            S.effect(t, "sfx", name="ui_toggle", gain=0.7)
            if d.get("target") in actors:
                tg = actors[d["target"]]
                sink_to(tg, t + 0.08, max(0.0, _depth_at(tg, t) - d.get("lift", 0.4)), 0.35)
                S.effect(t + 0.1, "sparkle", pos=(tg.value("root.x", t), tg.value("root.y", t), 4.5), n=1)
                S.effect(t + 0.1, "sfx", name="rise", gain=0.4)
            _occ(d["who"], t - 0.35, t + 1.0)
            reactions.append((t, a))
        elif verb == "loop":                         # repeated arm motion: scrub / stir / sharpen
            t_lp = at(d["until"]) if "until" in d else dur
            A.loop(a, t, t_lp, kind=d.get("kind", "scrub"))
            _occ(d["who"], t, t_lp)
        elif verb == "sit":                          # {"on": "chair2" | "bench1" | "bed" | "swing1" | "floor", "h"}
            on = d.get("on", "floor")
            if on == "floor":
                st_ = dict(h=0.0)
            else:
                st_ = propinfo.seat(b.get("set", "baseplate"), on, S.props)
            st_["box"] = False
            done = SI.sit(a, t, seat=st_, scene=S, face=d.get("face"))
            if on.startswith("swing"):
                done = U.hold_ropes(a, done)
            t_sit_end = at(d["until"]) if "until" in d else dur
            SI.sit_idle(a, done, t_sit_end)
            _occ(d["who"], t, t_sit_end)
            reactions.append((t, a))
        elif verb == "stand":
            if _depth_at(a, t) > 0.02:
                sink_to(a, t, 0.0, dur=0.28)
            SI.stand_up(a, t, face=d.get("face"))
            _occ(d["who"], t, t + 0.55)
        elif verb in ("lie", "sleep"):              # {"x", "y", "z" (bed top 2.5), "yaw"} or {"on": "bed"}
            if d.get("on") == "bed":
                lx, ly, lz, lyaw = -8.6, -3.6, 2.6, 0.0
            else:
                lx, ly = d.get("x", a.value("root.x", t)), d.get("y", a.value("root.y", t))
                lz, lyaw = d.get("z", 0.0), d.get("yaw", 0.0)
            done = U.lie(a, t, lx, ly, lz, lyaw, face="sleep" if verb == "sleep" else d.get("face"))
            if verb == "sleep":
                U.sleep_layer(a, done, dur)
            _occ(d["who"], t, dur)
        elif verb == "eat":                          # pair with "hold" of a cookie / pizza_slice
            t_eat = at(d["until"]) if "until" in d else dur
            if d.get("item"):
                hold_item(a, d["item"], t, t_eat)
            U.eat(a, t, t_eat)
            _occ(d["who"], t, t_eat)
            reactions.append((t, a))
        elif verb == "rock_race":
            x0, y0 = a.value("root.x", t), a.value("root.y", t)
            x1, y1 = d["to"]
            yaw = math.degrees(math.atan2(-(x1 - x0), (y1 - y0)))
            ride = d.get("dur", 2.0)
            done = SI.sit(a, t, seat=dict(x=x0, y=y0, yaw=yaw, h=1.6, box=False), scene=S, face=d.get("face"))
            cx, cy = a.value("root.x", done), a.value("root.y", done)
            a.move(done, ride, {"root.x": cx + (x1 - x0), "root.y": cy + (y1 - y0)}, ease="linear")
            n = max(2, int(ride / 0.2))
            for k in range(n):
                a.move(done + k * ride / n, ride / n, {"torso.pitch": 10 if k % 2 else -8, "head.nod": 6 if k % 2 else -4},
                       ease="out")
            fy = math.radians(yaw)
            ox, oy = math.sin(fy) * 0.0, -math.cos(fy) * 0.0
            keys = [(0.0, x0, y0, yaw, 0.0, 0.0), (done, x0, y0, yaw, 0.0, 0.0)]
            for k in range(n + 1):
                tk = done + k * ride / n
                u = k / n
                keys.append((tk, x0 + (x1 - x0) * u + ox, y0 + (y1 - y0) * u + oy, yaw, 0.0, (9 if k % 2 else -9)))
            S.props.append(dict(kind="lib", prop="rocking_chair", name="rocking chair", said=True, pos=(x0, y0, 0.0),
                                yaw=yaw, scale=1.0, size=propinfo.size("rocking_chair"), path=keys))
            _occ(d["who"], t, done + ride)
            walkers.append((t, a))
        elif verb == "ride":
            t_rd = at(d["until"]) if "until" in d else dur
            U.ride(S, a, t, t_rd, d["to"][0], d["to"][1])
            _occ(d["who"], t, t_rd)
            walkers.append((t, a))
        elif verb == "give":
            tg = actors[d["to"]]
            _contact(S, a, tg, max(0.0, t - 0.3), dur)
            U.give(a, tg, t, d.get("item", "cookie"),
                   hold_to=at(d["until"]) if "until" in d else dur)
            busy.add(d["to"])
            _occ(d["who"], t - 0.7, t + 0.7)
            _occ(d["to"], t - 0.6, t + 0.7)
            reactions.append((t, a))
        elif verb == "bug":
            st_ = float(d.get("to", 1))
            bug_to(a, t, st_, d.get("dur", 0.9 if st_ <= 1 else 0.3))
            px, py = a.value("root.x", t), a.value("root.y", t)
            if st_ <= 1:
                S.effect(t, "sfx", name=d.get("sfx", "hit_soft_light"), gain=0.5)
            else:
                S.effect(t, "sfx", name="boing" if st_ < 3 else "whoosh", gain=0.6)
                S.effect(t, "sparkle", pos=(px, py, 5.2 if st_ < 3 else 3.5), n=2, area=0.8)
            reactions.append((t, a))
        elif verb == "cure":
            bug_to(a, t, 0.0, 0.15)
            if getattr(a, "fly_keys", None):
                fly_to(a, t, 0.0, 0.45)
            px, py = a.value("root.x", t), a.value("root.y", t)
            S.effect(t, "sparkle", pos=(px, py, 3.0), n=6, area=1.6)
            S.effect(t, "sfx", name="sparkle", gain=0.7)
            reactions.append((t, a))
        elif verb == "hug":
            tg = actors[d["to"]]
            busy.add(d["to"])
            t_end = at(d["until"]) if "until" in d else min(dur, t + 1.6)
            hug = {"arms.swing": (88, 88), "arms.raise": (-30, -30), "arms.twist": (0, 0), "head.tilt": 8}
            _contact(S, a, tg, t - 0.4, t_end + 0.4)
            for p_, q_ in ((a, tg), (tg, a)):
                W.face(p_, t - 0.2, q_.value("root.x", t), q_.value("root.y", t) + CHEAT, scene=S)
                A.pose(p_, t, hug, face=d.get("face", "happy"))
                if t_end < dur - 0.2 and not use_r6_alive:
                    A.pose(p_, t_end, "neutral")
            _occ(d["who"], t - 0.3, t_end)
            _occ(d["to"], t - 0.3, t_end)
            S.effect(t + 0.1, "sfx", name="hit_soft_light", gain=0.35)
            reactions.append((t, a))
        elif verb == "high_five":
            tg = actors[d["to"]]
            busy.add(d["to"])
            _contact(S, a, tg, t - 0.4, t + 0.6)
            for p_, q_, arm in ((a, tg, "rarm"), (tg, a, "larm")):
                W.face(p_, t - 0.25, q_.value("root.x", t), q_.value("root.y", t) + CHEAT, scene=S)
                A.pose(p_, t - 0.2, {arm + ".swing": 150, arm + ".raise": -18}, face=d.get("face", "happy"))
                if not use_r6_alive:
                    A.pose(p_, t + 0.45, "neutral")
            _occ(d["who"], t - 0.3, t + 0.5)
            _occ(d["to"], t - 0.3, t + 0.5)
            mx = (a.value("root.x", t) + tg.value("root.x", t)) / 2
            my = (a.value("root.y", t) + tg.value("root.y", t)) / 2
            S.effect(t, "sfx", name="punch_light", gain=0.8)
            S.effect(t, "sparkle", pos=(mx, my, 6.0), n=2, area=0.6)
            reactions.append((t, a))
        elif verb == "draw":
            t_end = at(d["until"]) if "until" in d else min(dur, t + 1.2)
            hold_item(a, d.get("item", "marker"), t, t_end)
            if d.get("on") in actors:
                tg = actors[d["on"]]
                W.face(a, t - 0.2, tg.value("root.x", t), tg.value("root.y", t) + CHEAT, scene=S)
                _contact(S, a, tg, t - 0.2, t_end + 0.3)
                busy.add(d["on"])
                _occ(d["on"], t - 0.2, t_end)
            A.loop(a, t, t_end, kind="draw")
            _occ(d["who"], t - 0.2, t_end)
            if t_end < dur - 0.2 and not use_r6_alive:
                A.pose(a, t_end, "neutral")
            S.effect(t + 0.1, "sfx", name="ui_pop", gain=0.3)
        elif verb == "scoop":
            tg = actors[d["target"]]
            busy.add(d["target"])
            A.lift(a, t, "hold_forward")
            _contact(S, a, tg, t - 0.2, dur)
            yaw = math.radians(a.value("root.yaw", t))
            fx, fy = -math.sin(yaw), math.cos(yaw)
            U.lie(tg, t + 0.1, a.value("root.x", t) + fx * 1.5, a.value("root.y", t) + fy * 1.5, 3.0,
                  a.value("root.yaw", t) + 90.0, face=d.get("face"))
            _occ(d["who"], t - 0.1, dur)
            _occ(d["target"], t - 0.1, dur)
            S.effect(t, "sfx", name="whoosh", gain=0.4)
            reactions.append((t, a))
        elif verb == "fly":
            fly_to(a, t, d.get("h", 5.0), d.get("dur", 0.6))
            S.effect(t, "sfx", name="whoosh", gain=0.5)
        elif verb == "land":
            fly_to(a, t, 0.0, d.get("dur", 0.45))
        elif verb == "slash":
            W.release(a, max(0.0, t - 0.18))
            A.pose(a, max(0.0, t - 0.16), {
                "torso.pitch": -14, "torso.twist": -32, "rarm.swing": 158, "rarm.raise": -20,
                "larm.swing": -28, "larm.raise": 16, "head.nod": -6
            }, dur=3 * F, face=d.get("face", "angry"))
            A.pose(a, t, {
                "torso.pitch": 24, "torso.twist": 36, "rarm.swing": 22, "rarm.raise": -26,
                "larm.swing": -42, "larm.raise": 22, "head.nod": 8
            }, dur=2 * F, face=d.get("face", "angry"))
            lunge = float(d.get("lunge", 1.4))
            if abs(lunge) > 0.05:
                slide(a, max(0.0, t - 0.04), lunge, dur=0.26)
            px, py = a.value("root.x", t), a.value("root.y", t)
            S.effect(t, "dust", pos=(px, py, 0.0), n=6, spread=1.6, size=0.45)
            S.effect(t, "impact", pos=(px, py, 2.8), radius=d.get("radius", 1.8))
            S.effect(t, "sfx", name=d.get("sfx", "sword_slash"), gain=d.get("gain", 0.82))
            _occ(d["who"], t - 0.18, t + 0.42)
            reactions.append((t, a))
        elif verb == "cast":
            W.release(a, max(0.0, t - 0.16))
            A.pose(a, max(0.0, t - 0.14), {
                "torso.pitch": 14, "rarm.swing": 36, "larm.swing": 36, "rarm.raise": -14, "larm.raise": -14
            }, dur=3 * F)
            A.pose(a, t, {
                "torso.pitch": -10, "rarm.swing": 124, "larm.swing": 124, "rarm.raise": 26, "larm.raise": 26,
                "head.nod": -8
            }, dur=3 * F, face=d.get("face", "shock"))
            px, py = a.value("root.x", t), a.value("root.y", t)
            S.effect(t, "sparkle", pos=(px, py, 3.8), n=5, area=1.5)
            if d.get("flash", 0.32):
                S.effect(t, "flash", color=d.get("color", "#7dd3fc"), half=1.5, peak=d.get("flash", 0.32), frames=4)
            S.effect(t, "sfx", name=d.get("sfx", "magic_cast"), gain=d.get("gain", 0.78))
            _occ(d["who"], t - 0.16, t + 0.55)
            reactions.append((t, a))
        elif verb == "dash":
            x0, y0 = a.value("root.x", t), a.value("root.y", t)
            x1, y1 = float(d["to"][0]), float(d["to"][1])
            ddur = max(0.18, float(d.get("dur", 0.38)))
            yaw_d = math.degrees(math.atan2(-(x1 - x0), (y1 - y0))) if math.hypot(x1 - x0, y1 - y0) > 0.05 else a.value("root.yaw", t)
            W.release(a, max(0.0, t - 0.10))
            a.hold(t, ["root.x", "root.y", "root.yaw"])
            a.ch["root.yaw"].key(t + min(0.08, ddur * 0.3), yaw_d, "out")
            a.ch["root.x"].key(t + ddur, x1, "out")
            a.ch["root.y"].key(t + ddur, y1, "out")
            A.pose(a, t, {
                "torso.pitch": 32, "rarm.swing": -58, "larm.swing": -58, "rleg.swing": 42, "lleg.swing": -36,
                "head.nod": -14
            }, dur=2 * F, face=d.get("face", "angry"))
            A.pose(a, t + ddur, R6A.weapon_guard_pose(held_map.get(d["who"])) if use_r6_alive else {
                "torso.pitch": 6, "rarm.swing": 12, "larm.swing": -12, "rleg.swing": 0, "lleg.swing": 0, "head.nod": 0
            }, dur=3 * F)
            S.effect(t, "dust", pos=(x0, y0, 0.0), n=9, spread=2.2, size=0.6)
            S.effect(t + ddur * 0.5, "dust", pos=((x0 + x1) * 0.5, (y0 + y1) * 0.5, 0.0), n=5, spread=1.4, size=0.45)
            S.effect(t, "sfx", name=d.get("sfx", "whoosh"), gain=d.get("gain", 0.78))
            _occ(d["who"], t - 0.08, t + ddur + 0.18)
            walkers.append((t, a))
        elif verb == "guard":
            W.release(a, max(0.0, t - 0.08))
            A.pose(a, t, {
                "torso.pitch": 14, "rarm.swing": 96, "larm.swing": 96, "rarm.raise": -22, "larm.raise": -22,
                "rleg.swing": -18, "lleg.swing": 20, "head.nod": 8
            }, dur=2 * F, face=d.get("face", "angry"))
            rec = float(d.get("recoil", 2.0))
            if abs(rec) > 0.05:
                slide(a, t, -abs(rec), dur=0.38)
            px, py = a.value("root.x", t), a.value("root.y", t)
            S.effect(t, "dust", pos=(px, py, 0.0), n=8, spread=2.0, size=0.52)
            S.effect(t, "impact", pos=(px, py, 3.0), radius=1.9)
            S.effect(t, "sfx", name=d.get("sfx", "shield_block"), gain=d.get("gain", 0.85))
            _occ(d["who"], t - 0.08, t + 0.45)
            reactions.append((t, a))
        elif verb == "kneel":
            W.release(a, max(0.0, t - 0.08))
            sink_to(a, t, d.get("depth", 1.15), dur=0.28)
            A.pose(a, t, {
                "torso.pitch": 26, "head.nod": 16, "rarm.swing": 28, "larm.swing": 22,
                "rleg.swing": 52, "lleg.swing": -38
            }, dur=4 * F, face=d.get("face", "sad"))
            px, py = a.value("root.x", t), a.value("root.y", t)
            S.effect(t + 0.05, "dust", pos=(px, py, 0.0), n=6, spread=1.5, size=0.45)
            S.effect(t + 0.05, "sfx", name="thud", gain=0.55)
            if "until" in d:
                tu = at(d["until"])
                sink_to(a, tu, 0.0, dur=0.32)
                A.pose(a, tu, R6A.weapon_guard_pose(held_map.get(d["who"])) if use_r6_alive else "neutral", face=d.get("up_face", "angry"))
                _occ(d["who"], t - 0.08, tu + 0.35)
            else:
                _occ(d["who"], t - 0.08, dur)
            reactions.append((t, a))
        elif verb == "huss_kata":
            st_list = [at(x) for x in d["strike_times"]] if d.get("strike_times") else None
            n_st = len(st_list) if st_list else int(d.get("strikes", 3))
            gp = float(d.get("gap", 0.52))
            SK.huss_kata(S, a, t, strikes=n_st, gap=gp,
                         lunge=float(d.get("lunge", 0.55)), sfx=d.get("sfx", "huss_strike"),
                         face=d.get("face", "angry"), strike_times=st_list)
            t_k0 = st_list[0] if st_list else t
            t_k1 = st_list[-1] if st_list else (t + max(0, n_st - 1) * gp)
            _occ(d["who"], t_k0 - 0.16, t_k1 + 0.28)
            reactions.append((t_k0, a))
        elif verb == "exchange_flurry":
            tg = actors[d["target"]]
            busy.add(tg.name)
            n_ex = int(d.get("exchanges", 3))
            gp_ex = float(d.get("gap", 0.44))
            _contact(S, a, tg, max(0.0, t - 0.20), min(dur, t + n_ex * gp_ex + 0.35))
            SK.exchange_flurry(S, a, tg, t, exchanges=n_ex, gap=gp_ex, sfx=d.get("sfx", "sword_clash"))
            _occ(d["who"], t - 0.16, t + max(0, n_ex - 1) * gp_ex + 0.32)
            _occ(tg.name, t - 0.16, t + max(0, n_ex - 1) * gp_ex + 0.32)
            reactions.append((t, a))
        elif verb == "blitz_strike":
            tg_spec = d["target"]
            tg = actors[tg_spec] if isinstance(tg_spec, str) and tg_spec in actors else tg_spec
            ap_dur = float(d.get("dur", 0.26))
            if hasattr(tg, "name"):
                busy.add(tg.name)
                _contact(S, a, tg, max(0.0, t - ap_dur - 0.15), min(dur, t + 0.65))
                _occ(tg.name, t - 0.08, t + 0.62)
            SK.blitz_strike(S, a, tg, t, approach_dur=ap_dur,
                            standoff=float(d.get("standoff", 1.52)), recoil=float(d.get("recoil", 2.4)),
                            face=d.get("face", "angry"), sfx=d.get("sfx", "huss_heavy"))
            _occ(d["who"], t - ap_dur - 0.14, t + 0.36)
            walkers.append((max(0.0, t - ap_dur), a))
            reactions.append((t, a))
        elif verb == "blade_clash":
            tg = actors[d["target"]]
            busy.add(tg.name)
            hd = float(d.get("hold", 0.90))
            _contact(S, a, tg, max(0.0, t - 0.25), min(dur, t + hd + 0.35))
            SK.blade_clash(S, a, tg, t, hold_dur=hd, sfx=d.get("sfx", "heavy_iron_clash"))
            _occ(d["who"], t - 0.16, t + hd + 0.20)
            _occ(tg.name, t - 0.16, t + hd + 0.20)
            reactions.append((t, a))
        elif verb == "parry_counter":
            att = actors[d["attacker"]]
            busy.add(att.name)
            cdel = float(d.get("delay", 0.34))
            _contact(S, a, att, max(0.0, t - 0.20), min(dur, t + cdel + 0.60))
            SK.parry_counter(S, a, att, t, counter_delay=cdel, recoil=float(d.get("recoil", 2.6)))
            _occ(d["who"], t - 0.14, t + cdel + 0.32)
            _occ(att.name, t - 0.14, t + cdel + 0.58)
            reactions.append((t, a))
        elif verb == "knockback_skid":
            kdur = float(d.get("dur", 0.44))
            att_nm = d.get("attacker")
            att_act = actors.get(att_nm) if isinstance(att_nm, str) else None
            SK.knockback_skid(S, a, t, dist=float(d.get("dist", 3.0)), dur=kdur,
                              face=d.get("face", "shock"), attacker=att_act)
            _occ(d["who"], t - 0.05, t + kdur + 0.25)
            reactions.append((t, a))
        elif verb == "aerial_cleave":
            jdur = float(d.get("dur", 0.58))
            SK.aerial_cleave(S, a, d.get("to", [a.value("root.x", t), a.value("root.y", t)]), t,
                             jump_dur=jdur, apex=float(d.get("apex", 3.8)),
                             sfx=d.get("sfx", "earth_crater_slam"))
            _occ(d["who"], t - jdur - 0.12, t + 0.32)
            reactions.append((t, a))
        elif verb == "vanguard_stance":
            SK.vanguard_stance(a, t, style=d.get("style", "ready"), face=d.get("face"))
            _occ(d["who"], t - 0.06, t + 0.38)
        elif verb == "shield_ally":
            ally_a = actors[d["ally"]]
            t_tag = at(d["tag_at"]) if "tag_at" in d else (at(d["look_at"]) if "look_at" in d else t + 0.72)
            R6A.shield_ally(S, a, ally_a, t, t_tag, dur, face_pain=d.get("face", "pain"))
            _occ(d["who"], t - 0.08, dur)
            _occ(d["ally"], t - 0.08, min(dur, t + 1.25))
            reactions.append((t, a))
        elif verb == "clutch_wrist":
            cw_dur = float(d.get("dur", 1.6))
            R6A.clutch_wrist(a, t, dur=cw_dur)
            _occ(d["who"], t - 0.06, t + cw_dur + 0.12)
        elif verb == "tend_hands":
            hero_a = actors[d["ally"]]
            th_dur = float(d.get("dur", max(2.2, dur - t - 0.1)))
            R6A.tend_hands(S, a, hero_a, t, dur=th_dur)
            _occ(d["who"], t - 0.06, min(dur, t + th_dur + 0.12))
            _occ(d["ally"], t - 0.06, min(dur, t + th_dur + 0.12))
        elif verb == "tap_holo_panic":
            th_dur = float(d.get("dur", 1.8))
            R6A.tap_holo_panic(S, a, t, dur=th_dur)
            _occ(d["who"], t - 0.06, min(dur, t + th_dur + 0.15))
        elif verb == "sword_brake_skid":
            sb_dur = float(d.get("dur", 0.56))
            t_gl = at(d["glance_at"]) if "glance_at" in d else None
            R6A.sword_brake_skid(S, a, t, dist=float(d.get("dist", 2.6)), dur=sb_dur, t_glance=t_gl)
            _occ(d["who"], t - 0.08, min(dur, (t_gl + 0.9 if t_gl else t + sb_dur + 0.35)))
        elif verb == "lay_weapon_bow":
            t_bow = at(d["bow_at"]) if "bow_at" in d else min(dur - 0.8, t + 1.15)
            R6A.lay_weapon_bow(S, a, t, t_bow, dur)
            _occ(d["who"], t - 0.08, dur)
        elif verb == "hide":
            a.show(t, False)
        elif verb == "vanish":
            a.show(t, False)
            S.effect(t, "sparkle", pos=(a.value("root.x", t), a.value("root.y", t), 2.5), n=6, area=1.6)
            S.effect(t, "sfx", name="ui_pop", gain=0.5)
        elif verb == "show":
            a.visible = [(0.0, False), (t, True)]
        else:
            raise ValueError("unknown verb %r in beat %d" % (verb, i))
    for d in b.get("do", []):
        if d.get("do") == "turkey":
            for tk in b.get("turkeys", []):
                if tk["id"] == d.get("id"):
                    tk.setdefault("show", d.get("at", 0.0))
                    tk.setdefault("at", d["who"])
        if d.get("do") == "unturkey":
            for tk in b.get("turkeys", []):
                if tk["id"] == d.get("id"):
                    tk.setdefault("hide", d.get("at", 0.0))

    # Native Blender (`bpy`) 3D Skill-Scale VFX (`b["vfx"]` -> `S.effects`) before beat motion driver
    for vf in b.get("vfx", []):
        v_copy = dict(vf)
        t_vf = at(v_copy.pop("at", 0.0))
        v_kind = v_copy.pop("kind")
        S.effect(t_vf, v_kind, **v_copy)

    if use_r6_alive:
        R6A.drive_beat_motion(S, b, actors, T0, dur, held_map, occupied)
    LS.drive_beat_faces_and_lips(S, plan, i, b, actors, T0, dur, fps=FPS)
    if not use_r6_alive:
        for name, a in actors.items():
            if name not in busy:
                SI.hold(a, 0.0, dur, kind="alive")
            else:
                U.alive_layer(a, 0.0, dur)
        UPPER = ("pose", "point", "wave", "shock", "selfie", "photo", "hold", "eat", "give", "sit", "lie", "sleep",
                 "ride", "loop", "fall", "drop", "fall_back", "slash", "cast", "dash", "guard", "kneel",
                 "huss_kata", "blitz_strike", "blade_clash", "parry_counter", "knockback_skid", "aerial_cleave",
                 "vanguard_stance", "exchange_flurry")
        evs = [(at(d.get("at", 0.0)), d) for d in b.get("do", []) if d.get("do") in UPPER and "who" in d]
        for t_, d in evs:
            if d["do"] not in ("pose", "slash", "cast", "guard") or d.get("keep"):
                continue
            nxt = min([u for u, e in evs if e["who"] == d["who"] and u > t_ + 0.01] + [dur])
            tr = t_ + d.get("hold", 1.1 if d["do"] in ("slash", "guard") else 1.6)
            if tr < nxt - 0.3 and tr < dur - 0.4:
                A.pose(actors[d["who"]], tr, "neutral")

    add_turkeys(S, b, at, actors)
    add_followers(S, b, at, actors, cast, i)
    for (na, nb, c0, c1) in b.get("contacts", []):
        _contact(S, actors[na], actors[nb], at(c0), at(c1) if c1 != "end" else dur)
    for fr in b.get("frames", []):
        S.props.append(dict(kind="frame", name=fr["name"], pos=tuple(fr["pos"]), size=tuple(fr["size"]), yaw=0))
    for sg in b.get("signs", []):
        show = at(sg.get("show", 0.0))
        if sg.get("over") in actors:
            o = actors[sg["over"]]
            pos = (o.value("root.x", show), o.value("root.y", show), sg.get("z", 6.4))
        else:
            pos = tuple((list(sg.get("pos", [0, 0, 6])) + [6.0])[:3])
        vis = [[0.0, show <= 0.0]] + ([[show, True]] if show > 0 else [])
        if "hide" in sg:
            vis.append([at(sg["hide"]), False])
        S.props.append(dict(kind="sign", text=sg["text"], pos=pos, vis=vis, show=show, color=sg.get("color", "#facc15"),
                            size=sg.get("size", 1.0), name="sign"))
        S.effect(show, "sfx", name=sg.get("sfx", "ding"), gain=0.5)
    for pr in b.get("props", []):
        if pr.get("prop"):
            if pr.get("on"):
                px, py, pz = propinfo.place_on(b.get("set", "baseplate"), pr["on"], pr.get("x"), pr.get("y"))
            else:
                px, py, pz = (list(pr["pos"]) + [0.0])[:3]
            nm = pr.get("name", pr["prop"])
            said = any(w and re.search(r"\b%s" % re.escape(w), b["text"].lower()) for w in nm.lower().split())
            lp = dict(kind="lib", prop=pr["prop"], name=nm, said=said, pos=(px, py, pz),
                      yaw=pr.get("yaw", 0), pitch=pr.get("pitch", 0), roll=pr.get("roll", 0),
                      scale=pr.get("scale", 1.0),
                      size=tuple(v * pr.get("scale", 1.0) for v in propinfo.size(pr["prop"])))
            if pr.get("path"):
                lp["path"] = [tuple([at(k[0]) if isinstance(k[0], str) else at(k[0])] + [float(v) for v in k[1:]])
                              for k in pr["path"]]
                for k_ in range(len(lp["path"])):
                    if len(lp["path"][k_]) == 4:
                        lp["path"][k_] = lp["path"][k_] + (pz,)
            if pr.get("attach"):
                lp["attach"] = pr["attach"]
                lp["att_t0"] = at(pr["show"]) if pr.get("show") is not None else 0.0
                lp["att_t1"] = at(pr["hide"]) if pr.get("hide") is not None else dur
                lp["att_back"], lp["att_z"] = pr.get("back", 0.55), pr.get("z", 3.5)
                lp["att_pitch"], lp["att_flap"] = pr.get("pitch", 0.0), pr.get("flap", 0.0)
                lp["att_yaw"] = pr.get("yaw_off", 0.0)
            if pr.get("show") is not None or pr.get("hide") is not None:
                sh = at(pr["show"]) if pr.get("show") is not None else 0.0
                lp["vis"] = [[0.0, sh <= 0.0]] + ([[sh, True]] if sh > 0 else [])
                if pr.get("hide") is not None:
                    lp["vis"].append([at(pr["hide"]), False])
            S.props.append(lp)
            continue
        nm = pr.get("name")
        said = bool(nm) and any(re.search(r"\b%s" % re.escape(w), b["text"].lower()) for w in nm.lower().split())
        S.props.append(dict(kind="box", pos=tuple(pr["pos"]), size=tuple(pr["size"]), color=pr.get("color", "#a3a2a5"),
                            yaw=pr.get("yaw", 0), name=nm, said=said))
    # extras
    info = setinfo.get(S.set)
    life = b.get("life", [4, 2] if info.get("lanes") else [0, 0])
    if life[0] or life[1]:
        xs = [a.value("root.x", 0) for a in actors.values()] or [0]
        ys = [a.value("root.y", 0) for a in actors.values()] or [0]
        ko = (min(xs) - 8, min(ys) - 4, max(xs) + 8, max(ys) + 4)
        avoid = tuple(set(cast.values()))
        if life[0]:
            crowd.walkers(S, 0.0, dur, n=life[0], seed=11 + i, keep_out=ko, avoid=avoid)
        if life[1]:
            crowd.groups(S, 0.0, dur, n=life[1], seed=61 + i, avoid=avoid)
    if b.get("bus") is not None:
        bus_pass(S, at(b["bus"]), direction=b.get("bus_dir", 1))
    for name, tt, g in b.get("sfx", []):
        S.effect(at(tt), "sfx", name=name, gain=g)

    # Full-world 3D weather + True 3D Extruded Floating Overhead Rank Letters
    w_mode = b.get("weather", plan.p.get("default_weather"))
    if w_mode and w_mode != "none":
        S.weather = str(w_mode)

    def_tags = dict(plan.p.get("default_tags") or {})
    beat_tags = dict(b.get("tags") or {})
    EXTRA_RANK_POOL = (
        ("B-RANK VANGUARD", "#93c5fd"),
        ("C-RANK HUNTER", "#cbd5e1"),
        ("B-RANK STRIKER", "#6ee7b7"),
        ("HUNTER CADET", "#bae6fd"),
        ("A-RANK KNIGHT", "#fde047"),
    )
    if def_tags or beat_tags or plan.p.get("extra_tags"):
        for idx_act, act_obj in enumerate(S.actors):
            anm = act_obj.name
            spec = beat_tags.get(anm, def_tags.get(anm))
            if spec is None and plan.p.get("extra_tags") and getattr(act_obj, "extra", False):
                etxt, ecol = EXTRA_RANK_POOL[(idx_act + i) % len(EXTRA_RANK_POOL)]
                spec = {"text": etxt, "color": ecol, "scale": 0.72}
            if not spec or spec == "none":
                continue
            entries_raw = spec if isinstance(spec, list) else [spec]
            resolved_entries = []
            for ent in entries_raw:
                if isinstance(ent, str):
                    ent = {"text": ent}
                if not ent.get("text"):
                    continue
                resolved_entries.append({
                    "t": round(at(ent.get("at", 0.0)), 3),
                    "text": str(ent["text"]),
                    "color": str(ent.get("color", "#fde047")),
                    "scale": float(ent.get("scale", 0.76 if getattr(act_obj, "extra", False) else 1.0)),
                    "pop": bool(ent.get("pop", False)),
                })
            if resolved_entries:
                resolved_entries.sort(key=lambda x: x["t"])
                S.head_tags[anm] = resolved_entries

    # 1) De-clip random background extras and separate any actor-vs-actor body overlaps
    import shot_check as _SC
    combat_pairs = {
        frozenset((d.get("who"), d.get("target") or d.get("attacker")))
        for d in b.get("do", [])
        if d.get("do") in ("exchange_flurry", "blitz_strike", "blade_clash", "parry_counter", "shield_ally")
        and d.get("who") in actors and (d.get("target") or d.get("attacker")) in actors
    }
    combat_actors = {nm for pair in combat_pairs for nm in pair}
    for _pass in range(8):
        S.prepare()
        ext_names = {q.name for q in S.actors if getattr(q, "extra", False)}
        if ext_names:
            drop_ext = set()
            for (_tc, na, nb, _ov) in S.collisions(fps=12, skip_extras=False):
                if na in ext_names:
                    drop_ext.add(na)
                elif nb in ext_names:
                    drop_ext.add(nb)
            if drop_ext:
                S.actors = [q for q in S.actors if q.name not in drop_ext]
                continue
        raw_cols = S.collisions(fps=12, skip_extras=True)
        cols = []
        for tc_c, na_c, nb_c, ov_c in raw_cols:
            aa_c, ab_c = actors.get(na_c), actors.get(nb_c)
            if aa_c and ab_c:
                d_root = math.hypot(
                    ab_c.value("root.x", tc_c) - aa_c.value("root.x", tc_c),
                    ab_c.value("root.y", tc_c) - aa_c.value("root.y", tc_c),
                )
                if frozenset((na_c, nb_c)) in combat_pairs:
                    if d_root >= 1.38:
                        continue
                elif d_root >= 1.72:
                    continue
            cols.append((tc_c, na_c, nb_c, ov_c))
        if not cols:
            break
        tc, na, nb, ov = max(cols, key=lambda item: item[3])
        aa = actors.get(na)
        ab = actors.get(nb)
        if not aa or not ab:
            break
        dx = ab.value("root.x", tc) - aa.value("root.x", tc)
        dy = ab.value("root.y", tc) - aa.value("root.y", tc)
        dist = math.hypot(dx, dy)
        ux, uy = (dx / dist, dy / dist) if dist > 1e-3 else (1.0, 0.0)
        push = max(0.15, (1.80 - dist) * 0.55)
        if na in combat_actors and nb not in combat_actors:
            weights = ((aa, 0.0), (ab, 2.0))
        elif nb in combat_actors and na not in combat_actors:
            weights = ((aa, -2.0), (ab, 0.0))
        else:
            weights = ((aa, -1.0), (ab, 1.0))
        for act, w_sgn in weights:
            if w_sgn == 0.0:
                continue
            dx_s, dy_s = w_sgn * ux * push, w_sgn * uy * push
            act.ch["root.x"].default += dx_s
            if act.ch["root.x"].keys:
                act.ch["root.x"].keys = [(kt, kv + dx_s, ke) for (kt, kv, ke) in act.ch["root.x"].keys]
            act.ch["root.y"].default += dy_s
            if act.ch["root.y"].keys:
                act.ch["root.y"].keys = [(kt, kv + dy_s, ke) for (kt, kv, ke) in act.ch["root.y"].keys]
    if use_r6_alive:
        R6A.reorient_combatants_after_declip(b, actors, T0, dur)

    # 2) Then nudge any creature/familiar prop clear of cast actors (without moving the human actors!)
    t_props = [p for p in S.props if p.get("kind") == "turkey"]
    if t_props:
        S.prepare()
        for _pass in range(6):
            moved = False
            n_samp = max(2, int(round(dur * 12)))
            for tp in t_props:
                sc_t = tp.get("scale", 1.0)
                ht = (1.1 * sc_t, 1.1 * sc_t, 3.2 * sc_t)
                for si in range(n_samp):
                    ts = si / 12.0
                    vis_t = True
                    for tv, on in tp.get("vis", [[0.0, True]]):
                        if ts >= tv:
                            vis_t = on
                    if not vis_t:
                        continue
                    ks = sorted(tp.get("path") or [(0.0, tp["pos"][0], tp["pos"][1], 0.0, 0.0)], key=lambda k: k[0])
                    cur = ks[0]
                    for ka, kb in zip(ks, ks[1:]):
                        if ka[0] <= ts <= kb[0]:
                            u = (ts - ka[0]) / max(1e-6, kb[0] - ka[0])
                            cur = tuple(ka[q] + (kb[q] - ka[q]) * u for q in range(5)) if len(ka) > 4 else ka
                            break
                        if ts > kb[0]:
                            cur = kb
                    cx, cy = cur[1], cur[2]
                    cz = cur[4] if len(cur) > 4 else 0.0
                    clo, chi = [cx - ht[0], cy - ht[1], cz], [cx + ht[0], cy + ht[1], cz + ht[2]]
                    for act in list(S.actors):
                        if not act.visible_at(ts):
                            continue
                        bb = act.bounds(ts, hair=0.0)
                        lo, hi = [v + 0.35 for v in bb["min"]], [v - 0.35 for v in bb["max"]]
                        ov = min(min(hi[q], chi[q]) - max(lo[q], clo[q]) for q in range(3))
                        if ov > 0.18:
                            if getattr(act, "extra", False):
                                S.actors = [q for q in S.actors if q is not act]
                                moved = True
                                break
                            dx = cx - act.value("root.x", ts)
                            dy = cy - act.value("root.y", ts)
                            dd = math.hypot(dx, dy)
                            ux, uy = (dx / dd, dy / dd) if dd > 1e-3 else (1.0, 0.0)
                            push = ov + 0.70
                            px0, py0, pz0 = tp["pos"]
                            tp["pos"] = (px0 + ux * push, py0 + uy * push, pz0)
                            if tp.get("path"):
                                tp["path"] = [
                                    tuple([k[0], k[1] + ux * push, k[2] + uy * push] + list(k[3:]))
                                    for k in tp["path"]
                                ]
                            moved = True
                            break
                    if moved:
                        break
                if moved:
                    break
            if not moved:
                break

    # shots
    S.prepare()
    group = list(actors.values())
    if b.get("shots"):
        # Resolve shot times & subdivide any >2.65s hold so long-form beats stay crisp (<=2.65s per cut, max 3s rule!)
        raw_shots = []
        for sh in b["shots"]:
            t_sh = at(sh.get("at", 0.0))
            t_sh = 0.0 if t_sh < 0.08 else round(t_sh, 3)
            if t_sh < dur - 0.35:
                raw_shots.append((t_sh, dict(sh)))
        raw_shots.sort(key=lambda x: x[0])
        if not raw_shots or raw_shots[0][0] > 0.01:
            first_sh = dict(raw_shots[0][1]) if raw_shots else {"on": list(actors.keys())[0], "size": "medium", "az": 15}
            first_sh["at"] = 0.0
            raw_shots.insert(0, (0.0, first_sh))
        dedup = []
        for t_sh, sh in raw_shots:
            if not dedup or t_sh - dedup[-1][0] >= 0.42:
                dedup.append((t_sh, sh))
        pre_expanded = []
        cast_names = list(actors.keys())
        principal_names = [nm for nm in cast_names if nm in getattr(R6A, "PRINCIPAL", ())]
        for idx_s, (t0_s, sh) in enumerate(dedup):
            t1_s = dedup[idx_s + 1][0] if idx_s + 1 < len(dedup) else dur
            span_s = t1_s - t0_s
            is_hero_cam = bool((sh.get("dolly_zoom") is not None and sh.get("dolly_zoom") is not False) or sh.get("bullet_time") or sh.get("zoom_inout") or sh.get("fly_from") or b.get("slowmo") or sh.get("move") == "orbit" or b.get("contacts"))
            max_hold = 4.20 if is_hero_cam else 2.65
            n_sub = max(1, int(math.ceil(span_s / max_hold)))
            for sub_k in range(n_sub):
                tc = round(t0_s + span_s * sub_k / n_sub, 3)
                tn = round(t0_s + span_s * (sub_k + 1) / n_sub, 3)
                if sub_k == 0:
                    pre_expanded.append((tc, tn, sh))
                else:
                    # Motivated reverse/reaction coverage cut keeping editing dynamic
                    # Never cut away to random background extras during active VFX or focal hero beats!
                    base_on = sh.get("on")
                    keep_hero = bool(b.get("vfx")) or (isinstance(base_on, str) and base_on == b.get("focus"))
                    cand_who = None
                    if keep_hero and base_on:
                        cand_who = base_on
                    elif isinstance(base_on, list) and base_on:
                        cand_who = base_on[sub_k % len(base_on)]
                    elif isinstance(base_on, str) and not base_on.startswith("prop:") and len(cast_names) > 1:
                        pool_n = principal_names if len(principal_names) > 1 else cast_names
                        others_n = [nm for nm in pool_n if nm != base_on] or [nm for nm in cast_names if nm != base_on]
                        cand_who = others_n[(idx_s + sub_k) % len(others_n)] if (sub_k % 2 == 1 and others_n) else base_on
                    else:
                        cand_who = base_on if isinstance(base_on, str) else cast_names[0]
                    if b.get("contacts"):
                        alt_sz = "close" if sh.get("size") != "close" else "medium"
                    elif keep_hero:
                        alt_sz = "medium" if sh.get("size") == "wide" else "wide"
                    else:
                        alt_sz = "close" if sh.get("size") in ("medium", "wide") else "medium"
                    base_az = float(sh.get("az", 18.0))
                    alt_az = -base_az if abs(base_az) > 8.0 else (20.0 if (idx_s + sub_k) % 2 == 0 else -20.0)
                    pre_expanded.append((tc, tn, {
                        "at": tc, "on": cand_who, "size": alt_sz, "az": alt_az,
                        "move": "push" if sub_k % 2 else "pull", "amount": 0.18,
                    }))

        # Cut on action if a single subject rotates >85 deg inside a shot hold so camera never stares at back of head
        expanded = []
        for tc, tn, sh in pre_expanded:
            on_nm = sh.get("on")
            if isinstance(on_nm, str) and on_nm in actors and (tn - tc) >= 0.95:
                act_s = actors[on_nm]
                y0 = math.degrees(act_s.world(min(tn - 0.05, tc + 0.15))["yaw"])
                ym = math.degrees(act_s.world((tc + tn) * 0.5)["yaw"])
                dyaw = abs((ym - y0 + 180.0) % 360.0 - 180.0)
                if dyaw > 80.0:
                    t_split = round(tc + (tn - tc) * 0.45, 3)
                    expanded.append((tc, t_split, sh))
                    sh2 = dict(sh, at=t_split)
                    sh2.pop("pose_at", None)
                    expanded.append((t_split, tn, sh2))
                    continue
            expanded.append((tc, tn, sh))

        cast_all = [a for a in S.actors if not a.name.startswith("_spot")]   # v5: extras can block the lens too

        def _eval_cut_problems(cam_obj, t0_c, t1_c):
            C.prepare(S)
            info_c = getattr(cam_obj, "info", None) or {}
            subs_c = [a for a in info_c.get("subjects", []) if a.visible_at(t0_c + 0.05)]
            if not subs_c:
                return 0
            errs = 0
            ts_list = (min(t1_c - 0.02, t0_c + 0.15), (t0_c + t1_c) * 0.5)
            back_subs = set()
            opposing_pair = False
            if len(subs_c) == 2:
                ym0 = subs_c[0].world(ts_list[0])["yaw"]
                ym1 = subs_c[1].world(ts_list[0])["yaw"]
                opposing_pair = (-math.sin(ym0) * -math.sin(ym1) + math.cos(ym0) * math.cos(ym1)) < -0.35
            for sa in subs_c:
                oth_c = [a for a in cast_all if a is not sa]
                for ts in ts_list:
                    for m in _SC._shot_problems(S, ts, cam_obj, sa, oth_c):
                        if len(subs_c) > 1 and m.startswith(("TINY", "EDGE: %s's head is at" % sa.name)):
                            continue
                        if len(subs_c) > 1 and m.startswith("BACK:"):
                            back_subs.add(sa.name)
                            if opposing_pair:
                                try:
                                    ang_m = int(m.split("faces ")[1].split(" deg")[0])
                                except Exception:
                                    ang_m = 180
                                if ang_m <= 122:
                                    continue
                            else:
                                continue
                        errs += 1
                        if os.environ.get("PLAN_DEBUG") == "2":
                            print("      [eval] %s" % m, flush=True)
            # v5: group shots where MOST subjects show the back of their heads read as "camera behind the crowd"
            if len(subs_c) > 1:                       # v5: nobody named in a group shot may be seen from straight behind
                for sa in subs_c:
                    yv = sa.world(ts_list[1])["yaw"]
                    pc = cam_obj.sample(ts_list[1])["pos"]
                    hv = sa.bounds(ts_list[1])["head"]
                    vx, vy = pc[0] - hv[0], pc[1] - hv[1]
                    nv = math.hypot(vx, vy) or 1e-9
                    if (-math.sin(yv) * vx + math.cos(yv) * vy) / nv < math.cos(math.radians(135)):
                        errs += 1
            if len(subs_c) > 1 and not opposing_pair and len(back_subs) * 2 > len(subs_c):
                errs += len(back_subs)
            elif len(subs_c) > 1 and subs_c[0].name in back_subs and not opposing_pair:
                errs += 1                               # the lead subject of the shot must show a face
            return errs

        for t, t_next, sh in expanded:
            on = sh.get("on")
            if isinstance(on, dict):                 # frame a spot (e.g. a turkey): invisible stand-in actor there
                px = S.actor("_spot%d" % len(S.actors), avatar="red", x=on["x"], y=on["y"], yaw=on.get("yaw", 0))
                px.visible = [(0.0, False)]
                px.extra = False
                SI.hold(px, 0.0, dur, kind="dead")
                subj = px
                sh = dict(sh, size="medium" if sh.get("size") in ("close", None) else sh["size"],
                          height="chest" if sh.get("height") == "ground" else sh.get("height", "chest"))
            else:
                def _res(n):                          # "prop:<name>" frames a prop (pos + size) like an actor
                    if isinstance(n, str) and n.startswith("prop:"):
                        pn = n[5:].lower()
                        for pr in S.props:
                            if pn in ((pr.get("name") or "").lower(), (pr.get("prop") or "").lower()):
                                if pr.get("attach") in actors:      # worn prop (wings / cape): frame its wearer
                                    return actors[pr["attach"]]
                                return dict(pos=pr["pos"], size=pr["size"], yaw=pr.get("yaw", 0))
                        raise ValueError("beat %d: shot on unknown prop %r" % (i, n))
                    return actors[n]
                subj = [_res(n) for n in on] if isinstance(on, list) else (_res(on) if on else group)

            c = None
            base_az = sh.get("az", 0)
            extra_kw = {}
            if "drift" in sh:
                extra_kw["drift"] = sh["drift"]
            if "fov" in sh:
                extra_kw["fov"] = sh["fov"]

            # 0) Whip-pan / camera fly-through transition if requested (only after an existing shot)
            if sh.get("fly_from") in actors and S.cuts and t > 0.05:
                to_a = subj[0] if isinstance(subj, list) else subj
                if hasattr(to_a, "bounds"):
                    c = C.fly(S, t, actors[sh["fly_from"]], to_a,
                              side=sh.get("side"), size=sh.get("size", "close"),
                              height=sh.get("height", "chest"), az=base_az,
                              world_az=sh.get("world_az", False), **extra_kw)
            elif sh.get("whip") and S.cuts and t > 0.05:
                c = C.whip(S, t, subj, direction=sh["whip"],
                           size=sh.get("size", "medium"), height=sh.get("height", "chest"),
                           az=base_az, move=sh.get("move", "push"), amount=sh.get("amount", 0.20),
                           follow=sh.get("follow", False), world_az=sh.get("world_az", False), **extra_kw)

            # 1) Try OTS if requested (testing both shoulders if primary shoulder is blocked/back)
            if c is None and sh.get("over") in actors and not isinstance(subj, list):
                ots_sz = float(sh["size"]) if isinstance(sh.get("size"), (int, float)) else 0.72
                sides = [sh.get("side", "right"), "left" if sh.get("side", "right") == "right" else "right"]
                for sd in sides:
                    cand = C.ots(S, t, subj, over=actors[sh["over"]], side=sd,
                                 size=ots_sz, fov=float(sh.get("fov", 52.0)),
                                 move=sh.get("move", "push"), amount=sh.get("amount", 0.18),
                                 drift=sh.get("drift"))
                    if _eval_cut_problems(cand, t, t_next) == 0:
                        c = cand
                        break
                    S.cuts.remove((t, cand))

            # 2) Search clean azimuths (first requested framing, then 58-deg diagonals, then unblocked cast single!)
            if c is None:
                daz_list = (0, 22, -22, 44, -44, 58, -58, 180, 155, -155, 90, -90)
                best_cfg = None
                trials = [(subj, sh.get("world_az", False), base_az, sh.get("size", "medium"), sh.get("height", "chest"))]
                # If single actor had a large absolute-looking az (like +-155) with world_az=False, also try az=0 front!
                if not isinstance(subj, list) and not sh.get("world_az", False) and abs(base_az) > 65:
                    trials.insert(0, (subj, False, 15.0 if base_az > 0 else -15.0, sh.get("size", "medium"), sh.get("height", "chest")))
                # If group shot has actors facing opposite directions, fall back to clean actor-front single on primary subject
                if isinstance(subj, list) and len(subj) > 1:
                    # v5: a raised crane angle sees over heads/props before giving up the group framing
                    trials.append((subj, sh.get("world_az", False), base_az, sh.get("size", "medium"), "high"))
                    actor_subs = [s for s in subj if hasattr(s, "bounds")]
                    for idx_a, asub in enumerate(actor_subs):
                        trials.append((asub, False, 16.0 if idx_a % 2 == 0 else -16.0,
                                       "medium" if sh.get("size") != "wide" else "wide",
                                       "chest" if sh.get("height") == "ground" else sh.get("height", "chest")))
                elif hasattr(subj, "bounds"):
                    # If single actor is completely occluded in front, try elevated high-angle or unblocked co-star reaction
                    trials.append((subj, False, 0.0, "medium", "shoulder"))
                    # v5: keep the narrated subject on screen: raised medium/wide angles over the blockers
                    # BEFORE cutting away to a co-star (B31 used to show Kang while Seo-Yeon fell)
                    trials.append((subj, False, 0.0, "medium", "high"))
                    trials.append((subj, False, 0.0, "wide", "high"))
                    for nm_alt in cast_names:
                        if actors[nm_alt] is not subj and actors[nm_alt].visible_at(t + 0.05):
                            trials.append((actors[nm_alt], False, 16.0, "medium", "chest"))

                found = False
                for tr_subj, tr_waz, tr_baz, tr_sz, tr_ht in trials:
                    for daz in daz_list:
                        cand = C.shot(S, t, tr_subj, size=tr_sz, height=tr_ht,
                                      az=tr_baz + daz, move=sh.get("move", "push"), amount=sh.get("amount", 0.25),
                                      follow=sh.get("follow", False), pose_t=at(sh["pose_at"]) if "pose_at" in sh else None,
                                      world_az=tr_waz, **extra_kw)
                        nbad = _eval_cut_problems(cand, t, t_next)
                        if nbad == 0:
                            if os.environ.get("PLAN_DEBUG"):
                                print("[plan] beat %d t=%.2f: clean az %.0f (trial %s)" % (i, t, tr_baz + daz, getattr(tr_subj, "name", "group")), flush=True)
                            c = cand
                            found = True
                            break
                        if best_cfg is None or nbad < best_cfg[0]:
                            best_cfg = (nbad, tr_subj, tr_waz, tr_baz + daz, tr_sz, tr_ht)
                        S.cuts.remove((t, cand))
                    if found:
                        break
                if c is None:
                    if os.environ.get("PLAN_DEBUG"):
                        print("[plan] beat %d t=%.2f: no clean angle, best has %d problems (az %.0f)" % (i, t, best_cfg[0], best_cfg[3]), flush=True)
                    _, b_subj, b_waz, b_az, b_sz, b_ht = best_cfg
                    c = C.shot(S, t, b_subj, size=b_sz, height=b_ht,
                               az=b_az, move=sh.get("move", "push"), amount=sh.get("amount", 0.25),
                               follow=sh.get("follow", False), world_az=b_waz, **extra_kw)

            if "kick" in sh:
                kt = at(sh["kick"])
                if t <= kt <= t_next:
                    C.kick(c, kt)
            if "punch" in sh:
                pt = at(sh["punch"])
                if t <= pt <= t_next:
                    C.punch(c, pt, sh.get("punch_amount", 0.13))
            if "pulses" in sh and sh["pulses"]:
                prev_pt = -9.0
                for pi, p_spec in enumerate(sh["pulses"]):
                    if isinstance(p_spec, (list, tuple)) and len(p_spec) >= 2:
                        pt_raw, p_amt = p_spec[0], float(p_spec[1])
                    elif isinstance(p_spec, dict):
                        pt_raw, p_amt = p_spec.get("at", "w0"), float(p_spec.get("amount", 0.095))
                    else:
                        pt_raw, p_amt = p_spec, float(sh.get("pulse_amount", 0.095))
                    pt = at(pt_raw)
                    if t <= pt <= t_next - 0.04:
                        if prev_pt >= 0 and (pt - prev_pt) < 0.55 and (pi % 2 == 1):
                            C.counter(c, pt, amount=-min(0.06, abs(p_amt) * 0.60))
                        else:
                            C.punch(c, pt, p_amt)
                        prev_pt = pt
            if "shout" in sh:
                st_s = at(sh["shout"])
                if t <= st_s <= t_next:
                    C.shout(c, st_s, amount=sh.get("shout_amount"))
            if "snap_zoom" in sh:
                sz_t = at(sh["snap_zoom"])
                if t <= sz_t <= t_next:
                    C.snap_zoom(c, sz_t, amount=float(sh.get("snap_amount", 0.34)),
                                frames=int(sh.get("snap_frames", 4)),
                                dolly=float(sh.get("snap_dolly", 0.28)))
            if sh.get("dolly_zoom") is not None and sh.get("dolly_zoom") is not False:
                dz = sh["dolly_zoom"]
                if isinstance(dz, dict):
                    dz_t0 = at(dz["at"]) if "at" in dz else t
                    dz_dur = float(dz.get("dur", 1.15))
                    dz_amt = float(dz.get("amount", 0.38))
                else:
                    dz_t0 = t if dz is True else at(dz)
                    dz_dur = float(sh.get("zolly_dur", sh.get("dz_dur", 1.15)))
                    dz_amt = float(sh.get("zolly_amount", sh.get("dz_amount", 0.38)))
                if t - 0.10 <= dz_t0 <= t_next:
                    C.dolly_zoom(c, max(t, dz_t0), dur=min(dz_dur, max(0.35, t_next - max(t, dz_t0))), amount=dz_amt)
            if "bullet_time" in sh and sh["bullet_time"]:
                bt = sh["bullet_time"]
                if isinstance(bt, (list, tuple)):
                    bt0 = at(bt[0]) if len(bt) >= 1 and bt[0] is not None else t
                    bt1 = bt0 + float(bt[1]) if len(bt) >= 2 else t_next
                    bt_orb = float(bt[2]) if len(bt) >= 3 else 38.0
                    bt_zm = float(bt[3]) if len(bt) >= 4 else 0.38
                    bt_fs = float(bt[4]) if len(bt) >= 5 else 1.24
                    bt_zout = float(bt[5]) if len(bt) >= 6 else float(sh.get("bt_zoom_out", -0.24))
                elif isinstance(bt, dict):
                    bt0 = at(bt["at"]) if "at" in bt else t
                    bt1 = at(bt["to"]) if "to" in bt else (bt0 + float(bt.get("dur", t_next - bt0)))
                    bt_orb = float(bt.get("orbit_deg", 38.0))
                    bt_zm = float(bt.get("zoom", 0.38))
                    bt_fs = float(bt.get("fstop", 1.24))
                    bt_zout = float(bt.get("zoom_out", -0.24))
                else:
                    bt0, bt1 = t, t_next
                    bt_orb = float(sh.get("bt_orbit", 38.0))
                    bt_zm = float(sh.get("bt_zoom", 0.38))
                    bt_fs = float(sh.get("bt_fstop", 1.24))
                    bt_zout = float(sh.get("bt_zoom_out", -0.24))
                bt0_c = max(t, bt0)
                bt1_c = min(t_next, bt1)
                if bt1_c > bt0_c + 0.15:
                    C.bullet_time(c, bt0_c, bt1_c, orbit_deg=bt_orb, zoom=bt_zm, fstop=bt_fs, zoom_out=bt_zout)
            if "zoom_inout" in sh and sh["zoom_inout"] is not None and sh["zoom_inout"] is not False:
                zi = sh["zoom_inout"]
                if isinstance(zi, dict):
                    zi_t = at(zi.get("at", t))
                    zi_in = float(zi.get("zoom_in", 0.46))
                    zi_out = float(zi.get("zoom_out", -0.32))
                    zi_din = float(zi.get("in_dur", 0.22))
                    zi_dh = float(zi.get("hold_dur", 0.09))
                    zi_dout = float(zi.get("out_dur", 0.44))
                    zi_dly = float(zi.get("dolly", 0.35))
                else:
                    zi_t = t if zi is True else at(zi)
                    zi_in = float(sh.get("zoom_in", 0.46))
                    zi_out = float(sh.get("zoom_out", -0.32))
                    zi_din = float(sh.get("in_dur", 0.22))
                    zi_dh = float(sh.get("hold_dur", 0.09))
                    zi_dout = float(sh.get("out_dur", 0.44))
                    zi_dly = float(sh.get("zi_dolly", 0.35))
                if t - 0.10 <= zi_t <= t_next - 0.12:
                    C.zoom_inout(c, max(t, zi_t), zoom_in=zi_in, zoom_out=zi_out, in_dur=zi_din, hold_dur=zi_dh, out_dur=zi_dout, dolly=zi_dly)
            if "counter" in sh:
                cnt_t = at(sh["counter"])
                if t <= cnt_t <= t_next:
                    C.counter(c, cnt_t, amount=float(sh.get("counter_amount", -0.045)),
                              dolly=float(sh.get("counter_dolly", 0.0)))
            if "flash" in sh:
                fl_list = sh["flash"] if isinstance(sh["flash"], (list, tuple)) else [sh["flash"]]
                for fl_item in fl_list:
                    t_fl = at(fl_item)
                    if t <= t_fl < t_next:
                        S.effect(t_fl, "flash", dur=float(sh.get("flash_dur", 0.09)), peak=float(sh.get("flash_peak", 1.0)))
            if "dutch" in sh and abs(float(sh["dutch"])) > 0.1:
                dt_t = at(sh["dutch_at"]) if "dutch_at" in sh else t
                C.dutch(c, max(t, dt_t), deg=float(sh["dutch"]))
            if "shake" in sh:
                shk = sh["shake"]
                if isinstance(shk, (list, tuple)) and len(shk) >= 2:
                    s0_t, s1_t = max(t, at(shk[0])), min(t_next, at(shk[1]))
                else:
                    s0_t = max(t, at(shk))
                    s1_t = min(t_next, s0_t + float(sh.get("shake_dur", 0.36)))
                if s1_t > s0_t + 0.04:
                    C.shake(c, s0_t, s1_t, amp=sh.get("shake_amp"))
            if "crash" in sh:
                ct = at(sh["crash"])
                if t <= ct <= t_next:
                    C.crash(c, ct, amount=float(sh.get("crash_amount", 0.35)))
            if sh.get("handheld"):
                C.handheld(c, t, t_next, roll=float(sh.get("handheld_roll", 0.85)))
            has_dyn_zoom = any(
                bool(sh.get(k))
                for k in ("zoom_inout", "dolly_zoom", "bullet_time", "crash", "snap_zoom", "kick", "shout")
            )
            if not has_dyn_zoom:
                # Auto zoom-in/zoom-out if an impact falls inside this duel/combat shot window
                imp_in_shot = sorted(
                    float(ef["t"])
                    for ef in S.effects
                    if ef.get("kind") in ("impact", "bvfx_clash_burst") and t + 0.12 <= float(ef.get("t", -1.0)) <= t_next - 0.32
                )
                if b.get("mode") in ("duel", "kata") and imp_in_shot:
                    C.zoom_inout(c, max(t, imp_in_shot[0] - 0.18), zoom_in=0.40, zoom_out=-0.26, in_dur=0.18, hold_dur=0.08, out_dur=0.42, dolly=0.32)
                elif (t_next - t) >= 1.15 and sh.get("breathe") is not False:
                    bz = sh.get("breathe")
                    bz_amp = float(bz.get("amp", 0.09)) if isinstance(bz, dict) else (0.11 if sh.get("size") == "close" else 0.08)
                    C.breathe_zoom(c, t, t_next, amp=bz_amp, dolly=0.22)
    else:
        _auto_shots(S, i, group, falls, walkers, reactions, dur)
    return S


def _blocked(S, t, others, samples=(0.05, 0.5)):
    """True when another character stands between the camera and the shot's target (start or 0.5 s in)."""
    for dt in samples:
        try:
            cam = S.camera_at(t + dt).sample(t + dt)
        except Exception:
            return False
        c, tg = cam["pos"], cam.get("target")
        if tg is None:
            continue
        d = [tg[k] - c[k] for k in range(3)]
        L2 = sum(v * v for v in d) or 1e-9
        for o in others:
            if not o.visible_at(t + dt):
                continue
            p = (o.value("root.x", t + dt), o.value("root.y", t + dt), 2.6 - getattr(o, "sink_start", 0.0))
            u = sum((p[k] - c[k]) * d[k] for k in range(3)) / L2
            if not 0.05 < u < 0.9:
                continue
            q = [c[k] + d[k] * u for k in range(3)]
            if sum((p[k] - q[k]) ** 2 for k in range(3)) ** 0.5 < 1.5:
                return True
    return False


def _auto_shots(S, i, group, falls, walkers, reactions, dur):
    """Coverage with a cut every <= 2.2 s. Hook beat (i == 0): punchy push + follow from frame 1."""
    cuts = [0.0]
    for t, a in falls:                       # a low kick shot 0.35 s before every impact
        cuts.append(max(0.0, t - 0.35))
    for t, a in reactions:
        cuts.append(max(0.0, t - 0.05))
    cuts = sorted(set(round(c, 2) for c in cuts if c < dur - 0.4))
    filled = []
    for k, c in enumerate(cuts):
        nxt = cuts[k + 1] if k + 1 < len(cuts) else dur
        filled.append(c)
        while nxt - filled[-1] > 2.2:
            filled.append(filled[-1] + min(2.0, (nxt - filled[-1]) / 2))
    out = []
    for c in filled:
        if not out or c - out[-1] > 0.45:
            out.append(c)
    for k, c in enumerate(out):
        fall = next(((t, a) for t, a in falls if c <= t < c + 1.0), None)
        walker = next((a for t, a in walkers if t <= c + 0.3), None)
        if fall:
            sh = C.shot(S, c, fall[1], size="wide", height="ground", az=50 if k % 2 else -50, move="hold",
                        pose_t=fall[0] + 0.3)
            C.kick(sh, fall[0])
            continue
        size, height, az = AUTO[(i * 3 + k) % len(AUTO)]
        subj = walker or (group if len(group) > 1 and size != "close" else (group[0] if group else None))
        if subj is None:
            continue
        hook = i == 0 and k == 0
        sh = C.shot(S, c, subj, size="medium" if hook else size, height=height, az=az,
                    move="push", amount=0.45 if hook else 0.25, follow=bool(walker))
        r = next((t for t, a in reactions if c <= t < c + 1.0), None)
        if r is not None:
            C.punch(sh, r, 0.13)


# ------------------------------------------------------------------ module interface for story_render / run.py

def load(clip):
    plan = Plan(clip)
    segs = plan.segments()

    def build(index=None):
        i = int(os.environ.get("SEG", "0")) if index is None else index
        return build_beat(plan, i)

    return FPS, segs, frames_of, build
