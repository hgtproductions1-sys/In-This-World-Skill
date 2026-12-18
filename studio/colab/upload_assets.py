"""Build the cold-start engine asset bundle for a fresh Colab VM and upload + unpack it into /content/tse."""
import glob, os, re, sys, tarfile, time
from pathlib import Path
STUDIO = Path(os.environ.get("ITW_STUDIO", os.path.expanduser("~/itw-studio")))
engine = STUDIO / "town-story-engine"
sys.path.insert(0, str(STUDIO / "tools"))
import colab_blender as cb  # noqa

dirs = ["bounce/core", "bounce/moves", "bounce/camera", "bounce/render", "bounce/tools", "blender",
        "assets/fonts", "assets/generated", "assets/avatars_classic", "assets/cache", "assets/forma",
        "assets/kenney_holiday/Models/GLB format", "assets/models", "assets/textures",
        "assets/fantasy_cc0/castle_kit/Models/GLB format/Textures", "assets/fantasy_cc0/castle_kit/Models/Textures",
        "assets/fantasy_cc0/crystals/Textures", "assets/kenney_holiday/Models/GLB format/Textures"]
used = set()
for sp in glob.glob(str(engine / "bounce/render/setlib/*.py")) + [str(engine / "bounce/render/world_vista.py")]:
    if not os.path.exists(sp):
        continue
    txt = Path(sp).read_text(encoding="utf-8")
    for m in re.findall(r'"((?:castle_kit|kaykit_dungeon|kaykit_medieval|crystals|kaykit_halloween|kaykit_adventurers|kaykit_skeletons)/[^"]+)"', txt):
        used.add(m)
        fp = engine / "assets/fantasy_cc0" / m
        if fp.suffix.lower() == ".gltf" and fp.parent.exists():
            b = fp.with_suffix(".bin")
            if b.exists():
                used.add(str(b.relative_to(engine / "assets/fantasy_cc0")))
            for t in fp.parent.glob("*.png"):
                used.add(str(t.relative_to(engine / "assets/fantasy_cc0")))
out = Path("/tmp/tse_assets.tar")
if not (out.exists() and out.stat().st_size > 10_000_000 and "--rebuild" not in sys.argv):
    with tarfile.open(out, "w") as tf:
        for rel in dirs:
            p = engine / rel
            if p.exists():
                tf.add(p, arcname=rel, filter=lambda ti: None if ("__pycache__" in ti.name or "/clips/" in ti.name) else ti)
        for rel in sorted(used):
            fp = engine / "assets/fantasy_cc0" / rel
            if fp.exists():
                tf.add(fp, arcname="assets/fantasy_cc0/" + rel)
print("bundle MB", out.stat().st_size / 1e6, "fcc0 files", len(used), flush=True)
with cb.ColabBlenderSession(session="blender", keep_alive=True, require_gpu=True) as colab:
    t = time.time()
    colab.upload(out, "/content/tse_assets.tar")
    print("uploaded in", round(time.time() - t), "s", flush=True)
    print(colab.exec_py('import subprocess;subprocess.run(["bash","-c","mkdir -p /content/tse && tar -xf /content/tse_assets.tar -C /content/tse && rm /content/tse_assets.tar"],check=True);'
                        'import os;print("UNPACK_OK", os.path.exists("/content/tse/assets/forma/sovereign_hwandudaedo.glb"), os.path.exists("/content/tse/assets/avatars_classic/seo_jin/avatar.json"))', timeout=300))
