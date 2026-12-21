#!/usr/bin/env python3
"""Pre-bake all 36 Episode 27 segments (9:16, 30 fps, classic R6) & run shot_check across every beat."""
from __future__ import annotations

import collections
import importlib.util
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ["TSE_ASPECT"] = "9:16"
os.environ["BOUNCE_FPS"] = "30"
os.environ.pop("PAINTED", None)  # Classic Roblox R6 avatars ONLY!
os.environ.setdefault("OMP_NUM_THREADS", "1")

HERE = Path(__file__).resolve().parent
STUDIO = HERE.parents[2]
ENGINE = STUDIO / "town-story-engine"
BOUNCE = ENGINE / "bounce"
CLIP = BOUNCE / "clips" / "ep27_sky_eagle"

for sub in ("core", "moves", "camera", "tools"):
    sys.path.insert(0, str(BOUNCE / sub))
sys.path.insert(0, str(BOUNCE))


def _load_story():
    spec = importlib.util.spec_from_file_location("story_ep27", str(CLIP / "story.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run_one(i: int):
    import anim
    import shot_check

    st = _load_story()
    dn = open(os.devnull, "w")
    so = sys.stdout
    sys.stdout = dn
    try:
        S = st.build(i)
        d = CLIP / "segs_cpu" / str(i)
        (d / "frames").mkdir(parents=True, exist_ok=True)
        baked = S.bake(30)
        anim.save(baked, str(d / "bake.json"))
        try:
            msgs = shot_check.check(S)
        except Exception as e:
            msgs = [f"CHECKFAIL {e!r}"]
    finally:
        sys.stdout = so
        dn.close()
    return i, len(baked["frames"]), msgs


def main():
    st = _load_story()
    n = len(st.SEGMENTS)
    tally = collections.Counter()
    out = {}
    tot_frames = 0
    with ProcessPoolExecutor(2) as ex:
        for i, nf, msgs in ex.map(run_one, range(n)):
            tot_frames += nf
            out[str(i)] = msgs
            for m in msgs:
                k = m.split("s ", 1)[-1].split(":")[0].strip()
                tally[k] += 1
            flag = "OK" if not msgs else f"WARN({len(msgs)})"
            preview = " | ".join(m[:95] for m in msgs[:4])
            print(f"B{i:02d} {nf:3d}fr {flag:8s} {preview}", flush=True)
    (CLIP / "shotcheck.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"\nBAKE_CHECK_DONE segs={n} total_frames={tot_frames} ({tot_frames/30.0:.2f}s @ 30fps)")
    print("TALLY", dict(tally))


if __name__ == "__main__":
    main()
