"""Pass 2 on Colab: after pass 1 finishes, wipe crimson/sanctum segments rendered with the pre-v5 look and restart the daemon
with a fresh log so the pull script only sees pass-2 completions. Prints STALE_JSON:[...]."""
import json, os, shutil, subprocess, time
CLIP = "/content/tse/bounce/clips/ep26_mortal_sovereign"
LOG = "/content/ep26_v5_gpu.log"
ts = float(open("/content/look_change_ts.txt").read())
log_txt = open(LOG).read()
assert "[GPU-ALL-DONE]" in log_txt, "pass 1 not finished"
ps = subprocess.run(["pgrep", "-f", "[e]p26_v5_daemon.py"], capture_output=True, text=True)
assert not ps.stdout.strip(), "daemon still alive"
stale = []
for i in range(64):
    bk = json.load(open("%s/segs_cpu/%d/bake.json" % (CLIP, i)))
    if bk.get("look") not in ("kr_crimson_severance", "kr_sovereign_gold_storm"):
        continue
    f1 = "%s/segs_cpu/%d/frames/0001.png" % (CLIP, i)
    if (not os.path.exists(f1)) or os.path.getmtime(f1) < ts + 150:
        stale.append(i)
        shutil.rmtree("%s/segs_cpu/%d/frames" % (CLIP, i), ignore_errors=True)
os.replace(LOG, LOG + ".pass1")
subprocess.Popen(["bash", "-c", "nohup python3 /content/ep26_v5_daemon.py > /content/ep26_v5_daemon.out 2>&1 &"])
time.sleep(5)
print("STALE_JSON:" + json.dumps(stale))
print("RESTARTED", open(LOG).read() if os.path.exists(LOG) else "no log yet")
