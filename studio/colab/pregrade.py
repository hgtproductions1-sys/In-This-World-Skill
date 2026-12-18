"""Pre-grade completed, final segments into frames_cpu (same mapping as cpu_render --join-only) so the join skips them.
usage: pregrade.py SEG[,SEG...] [--max N]"""
import glob, importlib.util, json, os, sys
from pathlib import Path
STUDIO = Path(os.environ.get("ITW_STUDIO", os.path.expanduser("~/itw-studio")))
ENGINE = STUDIO / "town-story-engine"
CLIP = ENGINE / "bounce" / "clips" / "ep26_mortal_sovereign"
os.environ["BOUNCE_FPS"] = "24"
os.environ["TSE_ASPECT"] = "16:9"
sys.path[:0] = [str(ENGINE / "bounce" / d) for d in ("core", "moves", "camera", "tools")]
import grade  # noqa
spec = importlib.util.spec_from_file_location("story_ep26", str(CLIP / "story.py"))
story = importlib.util.module_from_spec(spec)
spec.loader.exec_module(story)
segs = [int(x) for x in sys.argv[1].split(",")]
mx = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 10 ** 9
jd = CLIP / "frames_cpu"
jd.mkdir(exist_ok=True)
pairs = []
for i, (_n, t0, t1, _s, _f) in enumerate(story.SEGMENTS):
    if i not in segs:
        continue
    f0, f1 = story.frames_of(t0, t1)
    need = max(1, f1 - f0)
    bk = json.loads((CLIP / "segs_cpu" / str(i) / "bake.json").read_text())
    src = sorted(glob.glob(str(CLIP / "segs_cpu" / str(i) / "frames" / "*.png")))
    if len(src) != len(bk["frames"]):
        print("SKIP incomplete seg", i, len(src), len(bk["frames"]))
        continue
    while len(src) < need:
        src.append(src[-1])
    for k, s in enumerate(src[:need]):
        d = str(jd / f"{f0 + k + 1:04d}.png")
        if os.path.exists(d) and os.path.getsize(d) > 1024 and os.path.getmtime(d) >= os.path.getmtime(s):
            continue
        pairs.append((s, d))
print("TODO", len(pairs), "-> grading", min(len(pairs), mx), flush=True)
grade.grade_files(pairs[:mx], "vivid", jobs=2)
print("LEFT", max(0, len(pairs) - mx))
