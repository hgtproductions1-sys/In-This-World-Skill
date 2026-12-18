"""Greedy per-shot camera tuner for ep26: for each problem shot, try az/height/orbit variants, rebuild the beat
(full post-motion: kicks, bullet-time, r6_alive) and score with shot_check. Writes shot_fix.json {beat: {k: override}}."""
import os, sys, json, re, copy
from multiprocessing import Pool
os.environ.setdefault("TSE_ASPECT", "16:9")
os.environ.setdefault("BOUNCE_FPS", "24")
os.environ.setdefault("OMP_NUM_THREADS", "1")
BOUNCE = os.path.join(os.environ.get("ITW_STUDIO", os.path.expanduser("~/itw-studio")), "town-story-engine", "bounce")
CLIP = BOUNCE + "/clips/ep26_mortal_sovereign"
sys.path.insert(0, BOUNCE + "/tools"); sys.path.insert(0, BOUNCE)
OUT = os.path.dirname(os.path.abspath(__file__)) + "/shot_fix.json"
EXTRAS = {"van_a", "van_b", "hunt_a", "hunt_b", "hunt_c", "cadet_a", "cadet_b"}
_dn = open(os.devnull, "w")


def score_msgs(msgs, win=None):
    s = 0.0
    for m in msgs:
        mt = re.match(r"shot ([\d.]+)-([\d.]+)s (\w+): (.*)", m)
        if not mt:
            s += 1; continue
        a = float(mt.group(1)); kind = mt.group(3); body = mt.group(4)
        if win:
            wins, kk = win
            own = max([j for j, w in enumerate(wins) if w[0] <= a + 0.08] or [0])
            if own != kk:
                continue
        names = re.findall(r"[a-z_]+", body)
        subj = None
        if kind == "BACK":
            subj = body.split(" faces")[0].strip()
        elif kind == "BLOCK":
            subj = body.split("and ")[-1].strip()
        elif kind in ("SETBLOCK",):
            subj = body.split("and ")[-1].strip()
        elif kind == "CLUTTER":
            subj = body.split("front of ")[-1].strip()
        ex = subj in EXTRAS
        if kind == "BACK":
            ang = int(re.search(r"faces (\d+)", body).group(1))
            if ex: s += 0.05
            elif ang >= 135: s += 3
            elif ang >= 108: s += 2
            else: s += 0.35
        elif kind == "BLOCK":
            s += 0.3 if ex else 2
        elif kind == "SETBLOCK":
            s += 0.5 if ex else 3
        elif kind == "CLUTTER":
            pct = int(re.search(r"covers (\d+)%", body).group(1))
            s += 0.3 if ex else (1 + 3 * pct / 100.0)
        elif kind == "INSIDE":
            s += 5
        else:
            s += 1
    return s


def evaluate(args):
    bi, shots = args
    import plan_story, shot_check
    P = plan_story.Plan(CLIP)
    P.p["beats"][bi]["shots"] = copy.deepcopy(shots)
    so = sys.stdout; sys.stdout = _dn
    try:
        S = plan_story.build_beat(P, bi)
        msgs = shot_check.check(S)
    except Exception as e:
        msgs = ["CHECKFAIL %r" % e]
    finally:
        sys.stdout = so
    return msgs


def windows(bi):
    import plan_story
    P = plan_story.Plan(CLIP)
    b = P.p["beats"][bi]
    f0, f1 = plan_story.frames_of(b["_t0"], b["_t1"])
    T0 = f0 / plan_story.FPS
    dur = (f1 - f0) / plan_story.FPS
    st = [plan_story._at(b, s.get("at", 0.0), T0) for s in b["shots"]]
    return [(st[k], st[k + 1] if k + 1 < len(st) else dur) for k in range(len(st))], b["shots"]


def variants(shot):
    az0 = float(shot.get("az", 0.0))
    out = []
    hs = [shot.get("height")]
    if shot.get("height") != "high":
        hs.append("high")
    for d in (0, 20, -20, 40, -40, 65, -65, 95, -95, 130, -130, 180):
        for h in hs:
            if d == 0 and h == shot.get("height"):
                continue
            v = copy.deepcopy(shot)
            v["az"] = round(((az0 + d + 180) % 360) - 180, 1)
            if h is None:
                v.pop("height", None)
            else:
                v["height"] = h
            out.append((abs(d) / 180.0 * 0.6 + (0.15 if h != shot.get("height") else 0), v))
    if "bullet_time" in shot:
        v = copy.deepcopy(shot); v["bullet_time"][2] = -v["bullet_time"][2]; out.append((0.05, v))
        v = copy.deepcopy(shot); v["bullet_time"][2] = v["bullet_time"][2] * 0.5; out.append((0.1, v))
    nxt = {"wide": "medium", "medium": "close"}.get(shot.get("size"))
    if nxt:
        for d in (0, 30, -30):
            for h in (shot.get("height"), "high"):
                v = copy.deepcopy(shot); v["size"] = nxt; v["az"] = round(((az0 + d + 180) % 360) - 180, 1)
                if h is None:
                    v.pop("height", None)
                else:
                    v["height"] = h
                out.append((0.25 + abs(d) / 180.0 * 0.6, v))
    if "bullet_time" in shot:
        v = copy.deepcopy(shot); v["bullet_time"][2] = 0.0; out.append((0.5, v))
    for key in ("whip", "fly_from"):
        if key in shot:
            v = copy.deepcopy(shot); v.pop(key); out.append((0.8, v))
    return out


def main(beats):
    fixes = json.load(open(OUT)) if os.path.exists(OUT) else {}
    with Pool(2) as pool:
        for bi in beats:
            wins, shots = windows(bi)
            shots = copy.deepcopy(shots)
            base = evaluate((bi, shots))
            print("B%02d base %.2f" % (bi, score_msgs(base)), flush=True)
            for k, w in enumerate(wins):
                sk = score_msgs(base, (wins, k))
                if sk < 1.0:
                    continue
                vs = variants(shots[k])
                trials = []
                for pen, v in vs:
                    s2 = copy.deepcopy(shots); s2[k] = v; trials.append((pen, v, s2))
                res = pool.map(evaluate, [(bi, t[2]) for t in trials])
                best = (sk, None, base)
                for (pen, v, s2), msgs in zip(trials, res):
                    sc = score_msgs(msgs, (wins, k)) + pen
                    if sc < best[0] - 0.3:
                        best = (sc, v, msgs)
                if best[1] is not None:
                    shots[k] = best[1]; base = best[2]
                    ov = {kk: best[1].get(kk) for kk in ("az", "height", "bullet_time", "size")}
                    ov["drop"] = [kk for kk in ("whip", "fly_from") if kk not in best[1] and kk in trials[0][1]]
                    fixes.setdefault(str(bi), {})[str(k)] = ov
                    print("  B%02d shot%d %.2f -> %.2f  %s" % (bi, k, sk, best[0], ov), flush=True)
                else:
                    print("  B%02d shot%d %.2f no better" % (bi, k, sk), flush=True)
                json.dump(fixes, open(OUT, "w"), indent=1)
            print("B%02d final %.2f | %s" % (bi, score_msgs(base), " | ".join(m[:90] for m in base if score_msgs([m]) >= 1)), flush=True)


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]])
