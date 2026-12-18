#!/usr/bin/env python3
"""Render a TOWNVID v2 episode on a Runpod GPU pod, then ALWAYS terminate the pod.

  ../.venv/bin/python tools/runpod_render.py 002 --gpu "NVIDIA GeForce RTX 4090" --max-usd 2.5

Flow: bundle scripts+plan -> create pod (SSH via PUBLIC_KEY env, no account key changes) ->
install official Blender 4.0.2 -> render all scenes with Cycles OptiX/CUDA -> pull frames ->
terminate pod (in `finally`, plus a spend/time watchdog). Needs RUNPOD_API_KEY and runpodctl >= 3.1.1.
Progress is appended to episodes/<id>/runpod_render.log.
"""
from __future__ import annotations

import argparse
import json
import os
import shlex
import subprocess
import sys
import tarfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # townvid/
KEY = Path.home() / ".ssh" / "townvid_runpod"
IMAGE = "runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404"  # image of the official runpod-torch-v280 template (host-cached); no volume = more hosts qualify
BLENDER_URL = "https://download.blender.org/release/Blender4.0/blender-4.0.2-linux-x64.tar.xz"
RUNPODCTL = os.environ.get("RUNPODCTL", str(Path.home() / ".local" / "bin" / "runpodctl"))

LOG: Path | None = None


def log(msg: str) -> None:
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    if LOG:
        with LOG.open("a") as f:
            f.write(line + "\n")


def rp(*args: str, check: bool = True) -> dict | list | None:
    res = subprocess.run([RUNPODCTL, *args], capture_output=True, text=True)
    if res.returncode != 0:
        if check:
            raise RuntimeError(f"runpodctl {' '.join(args[:3])} failed: {res.stderr.strip()[:400]}")
        return None
    try:
        return json.loads(res.stdout) if res.stdout.strip() else None
    except json.JSONDecodeError:
        return None


def ensure_key() -> str:
    if not KEY.exists():
        KEY.parent.mkdir(mode=0o700, exist_ok=True)
        subprocess.run(["ssh-keygen", "-t", "ed25519", "-N", "", "-C", "townvid-runpod", "-f", str(KEY)], check=True, capture_output=True)
    return (KEY.with_suffix(".pub")).read_text().strip()


def gql_rate(pod_id: str) -> float:
    try:
        q = json.dumps({"query": f'query {{ pod(input: {{podId: "{pod_id}"}}) {{ costPerHr }} }}'})
        r = subprocess.run(["curl", "-s", "-m", "20", "-H", "Content-Type: application/json", "-H", f"Authorization: Bearer {os.environ['RUNPOD_API_KEY']}",
                            "-d", q, "https://api.runpod.io/graphql"], capture_output=True, text=True)
        return float(json.loads(r.stdout)["data"]["pod"]["costPerHr"] or 0.0)
    except Exception:
        return 0.0


def gql_ssh(pod_id: str) -> tuple[str | None, int | None]:
    """Public (ip, port) for container port 22 from GraphQL runtime.ports (more current than `ssh info`)."""
    try:
        q = json.dumps({"query": f'query {{ pod(input: {{podId: "{pod_id}"}}) {{ runtime {{ ports {{ ip isIpPublic privatePort publicPort }} }} }} }}'})
        r = subprocess.run(["curl", "-s", "-m", "20", "-H", "Content-Type: application/json", "-H", f"Authorization: Bearer {os.environ['RUNPOD_API_KEY']}",
                            "-d", q, "https://api.runpod.io/graphql"], capture_output=True, text=True)
        for p in ((json.loads(r.stdout)["data"]["pod"] or {}).get("runtime") or {}).get("ports") or []:
            if int(p.get("privatePort") or 0) == 22 and p.get("isIpPublic") and p.get("publicPort"):
                return p["ip"], int(p["publicPort"])
    except Exception:
        pass
    return None, None


def bundle(eid: str) -> Path:
    ep = ROOT / "episodes" / eid
    out = Path("/tmp") / f"townvid_{eid}_bundle.tgz"
    with tarfile.open(out, "w:gz") as tf:
        for p in (ROOT / "src" / "townvid" / "blender" / "v2").glob("*.py"):
            tf.add(p, arcname=f"v2/{p.name}")
        tf.add(ep / "shot_plan.json", arcname="shot_plan.json")
        tf.add(ROOT / "assets" / "fonts" / "Montserrat-ExtraBold.ttf", arcname="Montserrat-ExtraBold.ttf")
    return out


REMOTE_SETUP = f"""set -e
cd /workspace 2>/dev/null || cd /root
mkdir -p tv && cd tv
tar -xzf ../bundle.tgz
if [ ! -x blender/blender ]; then
  (apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libxkbcommon0 libsm6 libice6 libegl1 xz-utils >/dev/null) || true
  curl -sL {BLENDER_URL} -o b.tar.xz && mkdir -p blender && tar -xf b.tar.xz -C blender --strip-components=1 && rm b.tar.xz
fi
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
cat > run_all.sh <<'EOS'
#!/bin/bash
cd "$(dirname "$0")"
for S in $(python3 -c "import json;print(' '.join(s['scene_id'] for s in json.load(open('shot_plan.json'))['shots']))"); do
  ./blender/blender -b --factory-startup -noaudio --python v2/render_v2.py -- --plan shot_plan.json --scene-id $S --frames-dir frames/$S --font Montserrat-ExtraBold.ttf --device GPU 2>&1 | grep -E "R2|KIT|Error|error" 
done
echo ALL_DONE
EOS
chmod +x run_all.sh
setsid nohup ./run_all.sh > render.log 2>&1 < /dev/null &
echo started
"""


def main() -> int:
    global LOG
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--gpu", default="NVIDIA GeForce RTX 4090")
    ap.add_argument("--cloud", default="SECURE", help="comma-separated, tried in order: SECURE,COMMUNITY")
    ap.add_argument("--max-usd", type=float, default=2.5, help="hard spend cap for this pod; pod is terminated when reached")
    ap.add_argument("--max-minutes", type=float, default=100)
    ap.add_argument("--provision-minutes", type=float, default=30, help="keep retrying capacity this long (no pod = no cost)")
    a = ap.parse_args()
    ep = ROOT / "episodes" / a.episode
    LOG = ep / "runpod_render.log"
    plan = json.loads((ep / "shot_plan.json").read_text())
    if plan["render_profile"]["name"] != "gpu_hd":
        log("shot_plan.json is not the gpu_hd profile; run --stage plan --profile gpu_hd first")
        return 2
    total_frames = sum(s["frames"] for s in plan["shots"])
    pub = ensure_key()
    tgz = bundle(a.episode)
    log(f"bundle {tgz} ({tgz.stat().st_size / 1e3:.0f} KB), {total_frames} frames to render")

    pod_id = None
    t_start = time.time()
    rate = 0.0
    try:
        res = None
        gpu = cloud = ""
        combos = [(g.strip(), c.strip()) for c in a.cloud.split(",") for g in a.gpu.split(",") if g.strip() and c.strip()]
        deadline = time.time() + a.provision_minutes * 60
        rnd = 0
        while res is None or res.returncode != 0:
            rnd += 1
            for gpu, cloud in combos:
                res = subprocess.run([RUNPODCTL, "pod", "create", "--name", f"townvid-render-{a.episode}", "--image", IMAGE, "--gpu-id", gpu,
                                      "--cloud-type", cloud, "--container-disk-in-gb", "40", "--ports", "22/tcp",
                                      "--env", json.dumps({"PUBLIC_KEY": pub}), "--wait", "--wait-timeout", "12m"],
                                     capture_output=True, text=True)
                if res.returncode == 0:
                    break
                try:
                    err = json.loads(res.stderr.strip().splitlines()[-1])
                    pod_id = err.get("id") or None  # created-but-not-ready pods still bill
                except Exception:
                    err = {}
                if pod_id:
                    log(f"create on {gpu}/{cloud} failed after pod creation: {res.stderr.strip()[:300]}")
                    raise RuntimeError("pod was created but never became ready")
                if rnd == 1 or "no longer any instances" not in res.stderr:
                    log(f"create on {gpu}/{cloud} failed: {res.stderr.strip()[:160]}")
            if res.returncode == 0:
                break
            if time.time() > deadline:
                raise RuntimeError(f"no GPU could be provisioned after {rnd} rounds")
            if rnd % 5 == 1:
                log(f"round {rnd}: no capacity on any option; retrying (no pod exists, no cost)")
            time.sleep(30)
        t_start = time.time()
        pod = json.loads(res.stdout)
        pod_id = pod["id"]
        rate = float(pod.get("costPerHr") or pod.get("adjustedCostPerHr") or 0.0) or gql_rate(pod_id) or 0.99
        log(f"pod {pod_id} up: {gpu} {cloud} @ ${rate:.3f}/hr")
        ip, port, keys = None, None, [str(KEY)]
        for attempt in range(54):  # ~9 min bound; a pod that never publishes :22 is a bad machine draw
            ip, port = gql_ssh(pod_id)
            if ip and port:
                break
            si = rp("ssh", "info", pod_id, check=False) or {}
            if si.get("ip") and si.get("port"):
                ip, port = si["ip"], int(si["port"])
                break
            log(f"ssh endpoint not published yet: {str(si.get('error') or si)[:120]}")
            time.sleep(10)
        if not (ip and port):
            raise RuntimeError("pod never exposed SSH (port 22) - terminating")
        log(f"ssh root@{ip} -p {port}")
        kargs = [x for k in keys for x in ("-i", k)]
        common = kargs + ["-o", "IdentitiesOnly=yes", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", "-o", "ConnectTimeout=20"]
        ssh = ["ssh", *common, "-o", "ServerAliveInterval=30", "-p", str(port), f"root@{ip}"]
        scp = ["scp", *common, "-P", str(port)]

        def sh(cmd: str, timeout: int = 900) -> str:
            r = subprocess.run(ssh + [cmd], capture_output=True, text=True, timeout=timeout)
            if r.returncode != 0:
                raise RuntimeError(f"remote failed ({r.returncode}): {r.stderr.strip()[-400:]}")
            return r.stdout

        for attempt in range(24):
            try:
                sh("echo ok", timeout=40)
                break
            except Exception as exc:
                log(f"waiting for sshd ({str(exc)[-160:]})")
                if "Permission denied" in str(exc):
                    raise RuntimeError("ssh key rejected by pod - terminating") from exc
                time.sleep(10)
        base = sh("cd /workspace 2>/dev/null && pwd || echo /root").strip()
        subprocess.run(scp + [str(tgz), f"root@{ip}:{base}/bundle.tgz"], check=True, capture_output=True)
        out = sh(REMOTE_SETUP, timeout=900)
        log("remote setup: " + " | ".join(out.strip().splitlines()[-3:]))

        while True:
            time.sleep(45)
            spent = rate * (time.time() - t_start) / 3600
            try:
                st = sh(f"cd {base}/tv && find frames -name '*.jpg' 2>/dev/null | wc -l && tail -n 2 render.log", timeout=60)
            except Exception as exc:
                log(f"poll error: {exc}")
                st = "0\n"
            lines = st.strip().splitlines()
            done = int(lines[0]) if lines and lines[0].isdigit() else 0
            log(f"frames {done}/{total_frames}  spent~${spent:.2f}  last: {lines[-1] if len(lines) > 1 else ''}")
            if "ALL_DONE" in st or done >= total_frames:
                break
            if spent >= a.max_usd or (time.time() - t_start) / 60 > a.max_minutes:
                log("SPEND/TIME CAP REACHED - pulling partial frames and terminating")
                break
        sh(f"cd {base}/tv && tar -cf frames.tar frames && ls -la frames.tar", timeout=300)
        local_tar = ep / "frames_runpod.tar"
        subprocess.run(scp + [f"root@{ip}:{base}/tv/frames.tar", str(local_tar)], check=True, capture_output=True, timeout=1800)
        scenes = ep / "scenes"
        scenes.mkdir(exist_ok=True)
        with tarfile.open(local_tar) as tf:
            tf.extractall(ep / ".runpod_tmp", filter="data")
        for sdir in (ep / ".runpod_tmp" / "frames").iterdir():
            dst = scenes / sdir.name
            dst.mkdir(exist_ok=True)
            for f in sdir.glob("*.jpg"):
                f.replace(dst / f.name)
        log(f"frames pulled into {scenes}")
        return 0
    finally:
        if pod_id:
            for attempt in range(5):
                res = subprocess.run([RUNPODCTL, "pod", "delete", pod_id], capture_output=True, text=True)
                gone = rp("pod", "get", pod_id, check=False) is None
                if res.returncode == 0 or gone:
                    log(f"pod {pod_id} TERMINATED (billing stopped). runtime {(time.time() - t_start) / 60:.1f} min, est ${rate * (time.time() - t_start) / 3600:.2f}")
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
