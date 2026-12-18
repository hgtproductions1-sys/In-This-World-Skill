import concurrent.futures, json, os, subprocess, time
from PIL import Image, ImageDraw
ROOT = "/content/tse"; CLIP = ROOT + "/bounce/clips/ep26_mortal_sovereign"
BL = "/content/blender-4.0.2-linux-x64/blender"
SEGS = [0, 7, 16, 17, 23, 31, 33, 40, 47, 49, 55, 56]
os.makedirs("/content/proof", exist_ok=True)


def one(i):
    bake = "%s/segs_cpu/%d/bake.json" % (CLIP, i)
    n = len(json.load(open(bake))["frames"])
    fr = sorted(set([max(1, int(n * 0.38)), max(1, int(n * 0.8))]))
    out = "/content/proof/%d" % i
    os.makedirs(out, exist_ok=True)
    env = dict(os.environ, SEG=str(i), BOUNCE_FPS="24", TSE_ASPECT="16:9", GPU_HQ="1", CINEMA_HQ="1",
               LD_LIBRARY_PATH="/usr/lib64-nvidia:" + os.environ.get("LD_LIBRARY_PATH", ""),
               __EGL_VENDOR_LIBRARY_FILENAMES="/usr/share/glvnd/egl_vendor.d/10_nvidia.json")
    res = []
    for f in fr:
        cmd = [BL, "-b", "--factory-startup", "-noaudio", "--python", ROOT + "/bounce/render/blender_render.py", "--",
               bake, out, "--res", "640x360", "--samples", "4", "--frames", "%d-%d" % (f, f), "--blur", "0.0",
               "--dof", "1", "--quality", "preview"]
        r = subprocess.run(cmd, env=env, capture_output=True, text=True)
        p = "%s/%04d.png" % (out, f)
        res.append((i, f, p if os.path.exists(p) else None, "" if os.path.exists(p) else r.stdout[-600:] + r.stderr[-600:]))
    return res


t = time.time()
allr = []
with concurrent.futures.ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, SEGS):
        allr += r
W, H = 640, 360
sheet = Image.new("RGB", (W * 4, H * ((len(allr) + 3) // 4)), (0, 0, 0))
for k, (i, f, p, err) in enumerate(allr):
    if p:
        im = Image.open(p).convert("RGB").resize((W, H))
    else:
        im = Image.new("RGB", (W, H), (80, 0, 0)); print("ERR", i, f, err)
    d = ImageDraw.Draw(im); d.rectangle([0, 0, 120, 26], fill=(0, 0, 0)); d.text((6, 6), "B%02d f%d" % (i, f), fill=(255, 255, 0))
    sheet.paste(im, ((k % 4) * W, (k // 4) * H))
sheet.save("/content/proof_v5.jpg", quality=85)
print("PROOF_OK", len(allr), round(time.time() - t))
