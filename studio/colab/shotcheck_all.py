"""Run tools/shot_check.check on every built segment of ep26 (16:9) and tally problems per beat."""
import os, sys, json, collections, importlib.util
from concurrent.futures import ProcessPoolExecutor
os.environ.setdefault("TSE_ASPECT", "16:9")
os.environ.setdefault("BOUNCE_FPS", "24")
BOUNCE = os.path.join(os.environ.get("ITW_STUDIO", os.path.expanduser("~/itw-studio")), "town-story-engine", "bounce")
CLIP = BOUNCE + "/clips/ep26_mortal_sovereign"
sys.path.insert(0, BOUNCE + "/tools"); sys.path.insert(0, BOUNCE)


def _story():
    spec = importlib.util.spec_from_file_location("story_ep26", CLIP + "/story.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def run(i):
    import shot_check
    st = _story()
    S = st.build(i)
    try:
        return i, shot_check.check(S)
    except Exception as e:  # noqa
        return i, ["CHECKFAIL %r" % e]


if __name__ == "__main__":
    st = _story()
    n = len(st.SEGMENTS)
    idx = [int(a) for a in sys.argv[1:]] or list(range(n))
    tally = collections.Counter()
    out = {}
    with ProcessPoolExecutor(2) as ex:
        for i, msgs in ex.map(run, idx):
            out[i] = msgs
            for m in msgs:
                k = m.split("s ", 1)[-1].split(":")[0].strip()
                tally[k] += 1
            print("B%02d %d %s" % (i, len(msgs), " | ".join(m[:110] for m in msgs[:6])), flush=True)
    print("TALLY", dict(tally))
    json.dump(out, open(os.path.dirname(os.path.abspath(__file__)) + "/shotcheck.json", "w"), indent=1)
