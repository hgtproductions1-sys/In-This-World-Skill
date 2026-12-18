"""Pre-bake all 64 ep26 segments (16:9, 24 fps, CINEMA_HQ) into segs_cpu/<i>/bake.json, then tar code+bakes
for Colab. Usage: prebake.py [--tar]"""
import os, sys, importlib.util, tarfile
from concurrent.futures import ProcessPoolExecutor
os.environ["TSE_ASPECT"] = "16:9"; os.environ["BOUNCE_FPS"] = "24"; os.environ["CINEMA_HQ"] = "1"
os.environ.setdefault("OMP_NUM_THREADS", "1")
ENGINE = os.path.join(os.environ.get("ITW_STUDIO", os.path.expanduser("~/itw-studio")), "town-story-engine")
BOUNCE = ENGINE + "/bounce"
CLIP = BOUNCE + "/clips/ep26_mortal_sovereign"
for sub in ("core", "moves", "camera", "tools"):
    sys.path.insert(0, BOUNCE + "/" + sub)
sys.path.insert(0, BOUNCE)
_dn = open(os.devnull, "w")


def bake(i):
    import anim
    spec = importlib.util.spec_from_file_location("story_ep26", CLIP + "/story.py")
    st = importlib.util.module_from_spec(spec); spec.loader.exec_module(st)
    so = sys.stdout; sys.stdout = _dn
    try:
        S = st.build(i)
        d = CLIP + "/segs_cpu/%d" % i
        os.makedirs(d + "/frames", exist_ok=True)
        anim.save(S.bake(24), d + "/bake.json")
    finally:
        sys.stdout = so
    return i


if __name__ == "__main__":
    if "--tar" not in sys.argv:
        with ProcessPoolExecutor(2) as ex:
            for i in ex.map(bake, range(64)):
                print("baked", i, flush=True)
    out = "/tmp/ep26_v5_code_bakes.tar.gz"
    with tarfile.open(out, "w:gz") as tf:
        for rel in ("bounce/core", "bounce/moves", "bounce/camera", "bounce/tools", "bounce/render"):
            tf.add(ENGINE + "/" + rel, arcname=rel, filter=lambda ti: None if "__pycache__" in ti.name else ti)
        for f in ("plan.json", "story.py", "timings.json"):
            tf.add(CLIP + "/" + f, arcname="bounce/clips/ep26_mortal_sovereign/" + f)
        for i in range(64):
            tf.add(CLIP + "/segs_cpu/%d/bake.json" % i, arcname="bounce/clips/ep26_mortal_sovereign/segs_cpu/%d/bake.json" % i)
    print("TAR", out, os.path.getsize(out) / 1e6, "MB")
