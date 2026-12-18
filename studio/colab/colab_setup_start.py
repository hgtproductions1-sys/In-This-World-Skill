"""Fresh Colab T4: allocate, upload assets + code/bakes + daemon, start detached render daemon."""
import os, sys, time
from pathlib import Path
STUDIO = Path(os.environ.get("ITW_STUDIO", os.path.expanduser("~/itw-studio")))
sys.path.insert(0, str(STUDIO / "tools"))
import colab_blender as cb  # noqa
ART = Path(__file__).resolve().parent


def retry(fn, *a, n=5, **k):
    for i in range(n):
        try:
            return fn(*a, **k)
        except Exception as e:  # noqa
            print("retry", i, repr(e)[:200], flush=True)
            time.sleep(5)
    raise RuntimeError("failed after retries")


with cb.ColabBlenderSession(session="blender", keep_alive=True, require_gpu=True) as colab:
    colab.bootstrap_blender()
    probe = retry(colab.exec_py, 'import os;print("HAVE_ASSETS" if os.path.exists("/content/tse/assets/avatars_classic/seo_jin/avatar.json") else "COLD")', timeout=60)
    if "HAVE_ASSETS" not in probe:
        retry(colab.upload, Path("/tmp/tse_assets.tar"), "/content/tse_assets.tar")
        print(retry(colab.exec_py, 'import subprocess;subprocess.run(["bash","-c","mkdir -p /content/tse && tar -xf /content/tse_assets.tar -C /content/tse && rm /content/tse_assets.tar"],check=True);print("ASSETS_OK")', timeout=300), flush=True)
    retry(colab.upload, Path("/tmp/ep26_v5_code_bakes.tar.gz"), "/content/ep26_v5_code_bakes.tar.gz")
    retry(colab.upload, ART / "ep26_v5_daemon.py", "/content/ep26_v5_daemon.py")
    retry(colab.upload, ART / "colab_proof.py", "/content/colab_proof.py")
    print(retry(colab.exec_py, '''
import subprocess, os
subprocess.run(["bash","-c","tar -xzf /content/ep26_v5_code_bakes.tar.gz -C /content/tse"],check=True)
print("N_BAKES", len(os.listdir("/content/tse/bounce/clips/ep26_mortal_sovereign/segs_cpu")))
if "--proof" in %r:
    pass
else:
    subprocess.Popen(["bash","-c","nohup python3 /content/ep26_v5_daemon.py > /content/ep26_v5_daemon.out 2>&1 &"])
    print("DAEMON_STARTED")
''' % (sys.argv,), timeout=120), flush=True)
