import os, subprocess, json, time
ROOT = "/content/tse"
SETS = ROOT + "/bounce/render/sets.py"
src = open(SETS).read()
if "kr_crimson_severance_v5" not in src:
    open(SETS, "a").write(open("/content/looks_v5.py").read())
CLIP = ROOT + "/bounce/clips/ep26_mortal_sovereign"
BL = "/content/blender-4.0.2-linux-x64/blender"
OUT = "/content/looktest"
os.makedirs(OUT, exist_ok=True)
env = dict(os.environ, BOUNCE_FPS="24", TSE_ASPECT="16:9", GPU_HQ="1", CINEMA_HQ="1",
           LD_LIBRARY_PATH="/usr/lib64-nvidia:" + os.environ.get("LD_LIBRARY_PATH", ""),
           __EGL_VENDOR_LIBRARY_FILENAMES="/usr/share/glvnd/egl_vendor.d/10_nvidia.json")
jobs = [(23, 73, "kr_crimson_severance_v5"), (23, 143, "kr_crimson_severance_v5"), (25, 80, "kr_crimson_severance_v5"),
        (17, 60, "kr_crimson_severance_v5"), (41, 48, "kr_sovereign_gold_storm_v5"), (51, 60, "kr_sovereign_gold_storm_v5"),
        (5, 100, "kr_storm_night_v5")]
for seg, fr, look in jobs:
    d = "%s/%d_%d" % (OUT, seg, fr)
    os.makedirs(d, exist_ok=True)
    t = time.time()
    cmd = [BL, "-b", "--factory-startup", "-noaudio", "--python", ROOT + "/bounce/render/blender_render.py", "--",
           "%s/segs_cpu/%d/bake.json" % (CLIP, seg), d, "--res", "1280x720", "--samples", "4", "--frames", "%d-%d" % (fr, fr),
           "--blur", "0.0", "--dof", "1", "--quality", "preview", "--look", look]
    r = subprocess.run(cmd, env=dict(env, SEG=str(seg)), capture_output=True, text=True)
    print(seg, fr, look, "OK" if "RENDERED" in r.stdout else "FAIL", "%.0fs" % (time.time() - t), os.listdir(d), flush=True)
    if "RENDERED" not in r.stdout:
        print(r.stdout[-1500:], r.stderr[-1500:])
subprocess.run("cd /content/looktest && tar -cf /content/looktest.tar .", shell=True)
print("TAR", os.path.getsize("/content/looktest.tar"))
