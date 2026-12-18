"""Detached Colab T4 render daemon for Ep26 v5: renders every segs_cpu/<i>/bake.json with 3 Blender workers,
resuming from existing PNGs. Log: /content/ep26_v5_gpu.log ([GPU-DONE] seg=i / [GPU-ERR] / [GPU-ALL-DONE])."""
import concurrent.futures, json, os, subprocess, time

ROOT = "/content/tse"
CLIP = ROOT + "/bounce/clips/ep26_mortal_sovereign"
LOG = "/content/ep26_v5_gpu.log"
BL = "/content/blender-4.0.2-linux-x64/blender"


def log(m):
    with open(LOG, "a") as f:
        f.write(time.strftime("%H:%M:%S ") + m + "\n")


def run_one(i):
    seg = "%s/segs_cpu/%d" % (CLIP, i)
    bake = seg + "/bake.json"
    fdir = seg + "/frames"
    os.makedirs(fdir, exist_ok=True)
    n = len(json.load(open(bake))["frames"])
    s = 1
    while s <= n and os.path.exists("%s/%04d.png" % (fdir, s)) and os.path.getsize("%s/%04d.png" % (fdir, s)) > 1024:
        s += 1
    if s > n:
        log("[GPU-DONE] seg=%d cached" % i)
        return
    env = dict(os.environ, SEG=str(i), BOUNCE_FPS="24", TSE_ASPECT="16:9", GPU_HQ="1", CINEMA_HQ="1",
               LD_LIBRARY_PATH="/usr/lib64-nvidia:" + os.environ.get("LD_LIBRARY_PATH", ""),
               __EGL_VENDOR_LIBRARY_FILENAMES="/usr/share/glvnd/egl_vendor.d/10_nvidia.json")
    for att in range(3):
        t = time.time()
        cmd = [BL, "-b", "--factory-startup", "-noaudio", "--python", ROOT + "/bounce/render/blender_render.py", "--",
               bake, fdir, "--res", "1280x720", "--samples", "4", "--frames", "%d-%d" % (s, n),
               "--blur", "0.0", "--dof", "1", "--quality", "preview"]
        r = subprocess.run(cmd, env=env, capture_output=True, text=True)
        if "RENDERED" in r.stdout:
            log("[GPU-DONE] seg=%d frames=%d dt=%.0fs" % (i, n - s + 1, time.time() - t))
            return
        open("/content/ep26_v5_err_%d.txt" % i, "w").write(r.stdout[-4000:] + "\n---\n" + r.stderr[-4000:])
        log("[GPU-RETRY] seg=%d att=%d" % (i, att))
    log("[GPU-ERR] seg=%d" % i)


if __name__ == "__main__":
    segs = sorted(int(d) for d in os.listdir(CLIP + "/segs_cpu") if d.isdigit())
    # longest first for better packing
    segs.sort(key=lambda i: -os.path.getsize("%s/segs_cpu/%d/bake.json" % (CLIP, i)))
    log("[GPU-START] %d segs" % len(segs))
    with concurrent.futures.ThreadPoolExecutor(3) as ex:
        for f in [ex.submit(run_one, i) for i in segs]:
            try:
                f.result()
            except Exception as e:  # noqa
                log("[GPU-EXC] %r" % e)
    log("[GPU-ALL-DONE]")
