#!/usr/bin/env python3
"""Render a town-story-engine clip on a Runpod GPU pod, then ALWAYS terminate the pod.

  ../.venv/bin/python tools/runpod_engine.py ep03_pizza --max-usd 2.0

Flow: bundle engine (no .git, no keys.env, only this clip) -> create pod -> install Blender 5.2 + ffmpeg +
python deps -> GPU probe -> `make_video.py preview` -> pull preview + sheets into <clip>/runpod_preview/ ->
wait for a signal file (<clip>/RUNPOD_SIGNAL containing GO or STOP; on GO the clip folder is re-uploaded so
staging fixes apply) -> `make_video.py final` -> pull out.mp4 + sheets -> terminate (in `finally`, plus a
spend/time watchdog). Use --skip-preview to go straight to final. Progress: <clip>/runpod_engine.log.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tarfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runpod_render as rr  # noqa: E402  (rp, ensure_key, gql_rate, gql_ssh, KEY, IMAGE, RUNPODCTL)

ENGINE = Path(__file__).resolve().parents[2] / "town-story-engine"
BLENDER_URL = "https://download.blender.org/release/Blender5.2/blender-5.2.5-linux-x64.tar.xz"
SKIP_DIRS = {".git", "__pycache__", "segs", "frames", "runpod_preview", "runpod_final"}


def log(msg: str) -> None:
    rr.log(msg)


def bundle(clip: str, clip_only: bool = False) -> Path:
    out = Path("/tmp") / f"tse_{clip}_{'clip' if clip_only else 'full'}.tgz"
    clips = ENGINE / "bounce" / "clips"

    def keep(ti: tarfile.TarInfo):
        parts = Path(ti.name).parts
        if any(p in SKIP_DIRS for p in parts) or ti.name.endswith(("keys.env", ".mp4")) and "assets" not in parts:
            return None
        if len(parts) >= 4 and parts[1] == "bounce" and parts[2] == "clips" and parts[3] != clip:
            return None
        return ti

    with tarfile.open(out, "w:gz") as tf:
        if clip_only:
            tf.add(clips / clip, arcname=f"tse/bounce/clips/{clip}", filter=keep)
        else:
            tf.add(ENGINE, arcname="tse", filter=keep)
    return out


REMOTE_SETUP = f"""set -e
cd /workspace 2>/dev/null || cd /root
mkdir -p eng && cd eng
tar -xzf ../bundle.tgz
(apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg libxi6 libxxf86vm1 libxfixes3 \
  libxrender1 libgl1 libxkbcommon0 libsm6 libice6 libegl1 libvulkan1 xz-utils >/dev/null) || true
if [ ! -x blender/blender ]; then
  curl -sL {BLENDER_URL} -o b.tar.xz && mkdir -p blender && tar -xf b.tar.xz -C blender --strip-components=1 && rm b.tar.xz
fi
python3 -m pip install -q numpy scipy pillow opencv-python-headless soundfile 2>/dev/null \
  || python3 -m pip install -q --break-system-packages numpy scipy pillow opencv-python-headless soundfile
cd tse
python3 - <<'EOP'
import json, os
p = "settings.json"
s = json.load(open(p))
s["blender"] = os.path.abspath("../blender/blender")
s["render_jobs"] = 4
json.dump(s, open(p, "w"), indent=2)
EOP
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
nproc
../blender/blender -b --factory-startup -noaudio --python-expr "import gpu; print('GPU_RENDERER', gpu.platform.renderer_get(), gpu.platform.backend_type_get())" 2>&1 | grep -E "GPU_RENDERER|rror" | head -3
"""


def runner(clip: str, cmd: str, tag: str) -> str:
    return f"""cd {{base}}/eng/tse && rm -f {tag}.done && cat > {tag}.sh <<'EOS'
#!/bin/bash
cd "$(dirname "$0")"
python3 make_video.py {cmd} {clip} > {tag}.log 2>&1
echo "EXIT $?" >> {tag}.log
touch {tag}.done
EOS
chmod +x {tag}.sh
(setsid nohup ./{tag}.sh > /dev/null 2>&1 < /dev/null &)
echo started"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--gpu", default="NVIDIA GeForce RTX 4090")
    ap.add_argument("--cloud", default="SECURE")
    ap.add_argument("--max-usd", type=float, default=2.0)
    ap.add_argument("--max-minutes", type=float, default=130)
    ap.add_argument("--provision-minutes", type=float, default=30)
    ap.add_argument("--wait-minutes", type=float, default=35, help="max wait for the GO/STOP signal after preview")
    ap.add_argument("--skip-preview", action="store_true")
    a = ap.parse_args()
    cdir = ENGINE / "bounce" / "clips" / a.clip
    rr.LOG = cdir / "runpod_engine.log"
    sig = cdir / "RUNPOD_SIGNAL"
    sig.unlink(missing_ok=True)
    for f in ("story.py", "plan.json", "timings.json", "audio/vo.wav"):
        if not (cdir / f).exists():
            log(f"missing {cdir / f}")
            return 2
    pub = rr.ensure_key()
    tgz = bundle(a.clip)
    log(f"bundle {tgz} ({tgz.stat().st_size / 1e6:.0f} MB)")

    pod_id, t_start, rate = None, time.time(), 0.0
    try:
        res, gpu, cloud = None, "", ""
        combos = [(g.strip(), c.strip()) for c in a.cloud.split(",") for g in a.gpu.split(",") if g.strip() and c.strip()]
        deadline = time.time() + a.provision_minutes * 60
        rnd = 0
        env = json.dumps({"PUBLIC_KEY": pub, "NVIDIA_DRIVER_CAPABILITIES": "all"})
        while res is None or res.returncode != 0:
            rnd += 1
            for gpu, cloud in combos:
                res = subprocess.run([rr.RUNPODCTL, "pod", "create", "--name", f"tse-render-{a.clip}", "--image", rr.IMAGE,
                                      "--gpu-id", gpu, "--cloud-type", cloud, "--container-disk-in-gb", "60",
                                      "--ports", "22/tcp", "--env", env, "--wait", "--wait-timeout", "12m"],
                                     capture_output=True, text=True)
                if res.returncode == 0:
                    break
                try:
                    pod_id = json.loads(res.stderr.strip().splitlines()[-1]).get("id") or None
                except Exception:
                    pass
                if pod_id:
                    log(f"create on {gpu}/{cloud} failed after pod creation: {res.stderr.strip()[:300]}")
                    raise RuntimeError("pod was created but never became ready")
                if rnd == 1 or "no longer any instances" not in res.stderr:
                    log(f"create on {gpu}/{cloud} failed: {res.stderr.strip()[:160]}")
            if res.returncode == 0:
                break
            if time.time() > deadline:
                raise RuntimeError(f"no GPU could be provisioned after {rnd} rounds")
            time.sleep(30)
        t_start = time.time()
        pod = json.loads(res.stdout)
        pod_id = pod["id"]
        rate = float(pod.get("costPerHr") or pod.get("adjustedCostPerHr") or 0.0) or rr.gql_rate(pod_id) or 0.99
        log(f"pod {pod_id} up: {gpu} {cloud} @ ${rate:.3f}/hr")

        def spent() -> float:
            return rate * (time.time() - t_start) / 3600

        ip = port = None
        for _ in range(54):
            ip, port = rr.gql_ssh(pod_id)
            if ip and port:
                break
            si = rr.rp("ssh", "info", pod_id, check=False) or {}
            if si.get("ip") and si.get("port"):
                ip, port = si["ip"], int(si["port"])
                break
            time.sleep(10)
        if not (ip and port):
            raise RuntimeError("pod never exposed SSH (port 22) - terminating")
        log(f"ssh root@{ip} -p {port}")
        common = ["-i", str(rr.KEY), "-o", "IdentitiesOnly=yes", "-o", "StrictHostKeyChecking=no",
                  "-o", "UserKnownHostsFile=/dev/null", "-o", "ConnectTimeout=20"]
        ssh = ["ssh", *common, "-o", "ServerAliveInterval=30", "-p", str(port), f"root@{ip}"]
        scp = ["scp", *common, "-P", str(port)]

        def sh(cmd: str, timeout: int = 900) -> str:
            r = subprocess.run(ssh + [cmd], capture_output=True, text=True, timeout=timeout)
            if r.returncode != 0:
                raise RuntimeError(f"remote failed ({r.returncode}): {r.stderr.strip()[-400:]}")
            return r.stdout

        for _ in range(24):
            try:
                sh("echo ok", timeout=40)
                break
            except Exception as exc:
                if "Permission denied" in str(exc):
                    raise RuntimeError("ssh key rejected by pod - terminating") from exc
                time.sleep(10)
        base = sh("cd /workspace 2>/dev/null && pwd || echo /root").strip()
        subprocess.run(scp + [str(tgz), f"root@{ip}:{base}/bundle.tgz"], check=True, capture_output=True, timeout=1800)
        log(f"bundle uploaded; setting up (spent~${spent():.2f})")
        out = sh(REMOTE_SETUP, timeout=1200)
        log("remote setup: " + " | ".join(out.strip().splitlines()[-4:]))

        def run_stage(cmd: str, tag: str) -> bool:
            sh(runner(a.clip, cmd, tag).replace("{base}", base), timeout=60)
            while True:
                time.sleep(40)
                try:
                    st = sh(f"cd {base}/eng/tse && ls bounce/clips/{a.clip}/segs/*/frames/*.png 2>/dev/null | wc -l; "
                            f"tail -n 2 {tag}.log; ls {tag}.done 2>/dev/null", timeout=60)
                except Exception as exc:
                    log(f"poll error: {exc}")
                    st = ""
                lines = st.strip().splitlines()
                log(f"{tag}: seg-frames {lines[0] if lines else '?'}  spent~${spent():.2f}  last: {lines[-1] if lines else ''}")
                if f"{tag}.done" in st:
                    tail = sh(f"cd {base}/eng/tse && tail -n 40 {tag}.log", timeout=60)
                    log(f"{tag} finished:\n" + tail)
                    return "EXIT 0" in tail
                if spent() >= a.max_usd or (time.time() - t_start) / 60 > a.max_minutes:
                    log("SPEND/TIME CAP REACHED - terminating")
                    return False

        def pull(dest: Path) -> None:
            dest.mkdir(exist_ok=True)
            sh(f"cd {base}/eng/tse/bounce/clips/{a.clip} && tar -cf /tmp/pull.tar out.mp4 *.jpg *.json 2>/dev/null; ls -la /tmp/pull.tar", timeout=300)
            subprocess.run(scp + [f"root@{ip}:/tmp/pull.tar", str(dest / "pull.tar")], check=True, capture_output=True, timeout=1800)
            with tarfile.open(dest / "pull.tar") as tf:
                tf.extractall(dest, filter="data")
            (dest / "pull.tar").unlink()
            log(f"pulled into {dest}: {sorted(p.name for p in dest.iterdir())}")

        if not a.skip_preview:
            if not run_stage("preview", "preview"):
                log("preview failed")
                try:
                    pull(cdir / "runpod_preview")
                except Exception as exc:
                    log(f"pull failed: {exc}")
                return 1
            pull(cdir / "runpod_preview")
            log(f"WAITING for {sig} (GO or STOP), up to {a.wait_minutes:.0f} min; spent~${spent():.2f}")
            t_wait = time.time()
            while True:
                if sig.exists():
                    word = sig.read_text().strip().upper()
                    if word in ("GO", "STOP"):
                        break
                if (time.time() - t_wait) / 60 > a.wait_minutes or spent() >= a.max_usd:
                    log("no GO signal in time (or cap) - terminating")
                    return 3
                time.sleep(10)
            if word == "STOP":
                log("STOP received")
                return 0
            ctgz = bundle(a.clip, clip_only=True)
            subprocess.run(scp + [str(ctgz), f"root@{ip}:{base}/clip.tgz"], check=True, capture_output=True, timeout=600)
            sh(f"cd {base}/eng && tar -xzf ../clip.tgz && rm -rf tse/bounce/clips/{a.clip}/segs", timeout=120)
            log(f"GO: clip re-uploaded, starting final (spent~${spent():.2f})")
        if not run_stage("final", "final"):
            log("final failed")
            return 1
        pull(cdir / "runpod_final")
        return 0
    finally:
        if pod_id:
            for attempt in range(5):
                res = subprocess.run([rr.RUNPODCTL, "pod", "delete", pod_id], capture_output=True, text=True)
                gone = rr.rp("pod", "get", pod_id, check=False) is None
                if res.returncode == 0 or gone:
                    log(f"pod {pod_id} TERMINATED (billing stopped). runtime {(time.time() - t_start) / 60:.1f} min, "
                        f"est ${rate * (time.time() - t_start) / 3600:.2f}")
                    break
                log(f"terminate attempt {attempt + 1} failed: {res.stderr.strip()[:200]}")
                time.sleep(10)
            else:
                log(f"!!! COULD NOT TERMINATE POD {pod_id} - terminate it manually in the Runpod console !!!")


if __name__ == "__main__":
    import signal

    def _bail(signum, _frame):
        raise SystemExit(f"signal {signum}")

    signal.signal(signal.SIGTERM, _bail)
    signal.signal(signal.SIGHUP, _bail)
    sys.exit(main())
