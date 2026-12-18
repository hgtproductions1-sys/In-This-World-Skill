#!/usr/bin/env python3
"""Poll detached Colab T4 GPU render daemon & pull completed Ep26 segments in <=35MB tar parts (bounded time)."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

STUDIO = Path(os.environ.get("ITW_STUDIO", os.path.expanduser("~/itw-studio")))
ENGINE = STUDIO / "town-story-engine"
CLIP_DIR = ENGINE / "bounce" / "clips" / "ep26_mortal_sovereign"
SEGS_CPU = CLIP_DIR / "segs_cpu"
TMP_DL = Path("/tmp/ep26_v5_dl")

sys.path.insert(0, str(STUDIO / "tools"))
import colab_blender as cb  # noqa: E402


def _expected_map() -> dict[int, int]:
    exp: dict[int, int] = {}
    for i in range(64):
        bk = json.loads((SEGS_CPU / str(i) / "bake.json").read_text())
        exp[i] = len(bk["frames"])
    return exp


def _local_done_segs(exp: dict[int, int]) -> set[int]:
    done: set[int] = set()
    for i, n_exp in exp.items():
        fdir = SEGS_CPU / str(i) / "frames"
        if not fdir.exists():
            continue
        good = sum(
            1
            for f in range(1, n_exp + 1)
            if (fdir / f"{f:04d}.png").exists() and (fdir / f"{f:04d}.png").stat().st_size >= 1024
        )
        if good == n_exp:
            done.add(i)
    return done


def main() -> None:
    t_run0 = time.time()
    time_budget_s = 390.0
    exp = _expected_map()
    print("[pull_v5] expected frames", sum(exp.values()), flush=True)
    TMP_DL.mkdir(parents=True, exist_ok=True)
    for p in TMP_DL.glob("*"):
        p.unlink(missing_ok=True)

    with cb.ColabBlenderSession(session="blender", keep_alive=True, require_gpu=True) as colab:
        batch_num = 200
        while True:
            local_done = _local_done_segs(exp)
            if len(local_done) == 64:
                print(f"[pull_v5] DONE_ALL=True ALL 64/64 segments verified locally ({sum(exp.values())} PNGs)!", flush=True)
                return

            status_out = colab.exec_py(
                """
import os, re, subprocess
log_txt = open("/content/ep26_v5_gpu.log").read() if os.path.exists("/content/ep26_v5_gpu.log") else ""
ps = subprocess.run(["pgrep", "-f", "ep26_v5_daemon.py"], capture_output=True, text=True)
print("ALIVE:", bool(ps.stdout.strip()))
for ln in log_txt.splitlines():
    if "[GPU-DONE]" in ln or "[GPU-ERR]" in ln or "[GPU-ALL-DONE]" in ln or "[GPU-EXC]" in ln:
        print(ln)
""",
                timeout=60,
            )
            alive = False
            remote_done: set[int] = set()
            errs: list[str] = []
            all_done_seen = False
            for ln in status_out.splitlines():
                if ln.startswith("ALIVE:"):
                    alive = "True" in ln
                elif "[GPU-DONE]" in ln:
                    m = re.search(r"seg=(\d+)", ln)
                    if m:
                        remote_done.add(int(m.group(1)))
                elif "[GPU-ERR]" in ln or "[GPU-EXC]" in ln:
                    errs.append(ln)
                elif "[GPU-ALL-DONE]" in ln:
                    all_done_seen = True

            if errs:
                raise RuntimeError("Colab GPU daemon reported error(s):\n" + "\n".join(errs))

            ready_to_pull = sorted(remote_done - local_done)
            print(
                f"[pull_v5] Status: remote_done={len(remote_done)}/64, local_done={len(local_done)}/64, "
                f"ready={len(ready_to_pull)}, daemon_alive={alive}, elapsed={time.time()-t_run0:.0f}s",
                flush=True,
            )

            while ready_to_pull and (len(ready_to_pull) >= 4 or all_done_seen or len(remote_done) == 64) and (time.time() - t_run0) < time_budget_s:
                chunk = ready_to_pull[:4]
                ready_to_pull = ready_to_pull[4:]
                batch_num += 1
                rels = " ".join(f"bounce/clips/ep26_mortal_sovereign/segs_cpu/{idx}/frames" for idx in chunk)
                pack_out = colab.exec_py(
                    f"""
import glob, json, os, subprocess
for p in glob.glob("/content/ep26_batch_*"):
    os.remove(p)
cmd = "tar -cf - -C /content/tse {rels} | split -a 4 -b 35M -d - /content/ep26_batch_{batch_num:03d}_p_"
subprocess.run(["bash", "-c", cmd], check=True)
parts = sorted(glob.glob("/content/ep26_batch_{batch_num:03d}_p_*"))
sizes = [os.path.getsize(p) for p in parts]
print("PARTS_JSON:" + json.dumps(list(zip(parts, sizes))))
""",
                    timeout=120,
                )
                m_p = re.search(r"PARTS_JSON:(\[.*\])", pack_out)
                if not m_p:
                    raise RuntimeError(f"Failed packing batch {chunk}:\n{pack_out}")
                parts = json.loads(m_p.group(1))
                total_mb = sum(sz for _, sz in parts) / (1024 * 1024)
                print(
                    f"[pull_v5] Pulling batch {batch_num} segs={chunk} ({len(parts)} parts <=35MB, {total_mb:.1f} MB)...",
                    flush=True,
                )

                def _dl_part(item: tuple[int, list]) -> Path:
                    pi, (rpath, rsz) = item
                    lpart = TMP_DL / f"batch_{batch_num:03d}_p_{pi:04d}"
                    for att in range(4):
                        try:
                            colab.download(rpath, lpart)
                            if lpart.exists() and lpart.stat().st_size == int(rsz):
                                return lpart
                            raise RuntimeError(f"size mismatch {lpart.stat().st_size if lpart.exists() else -1} != {rsz}")
                        except Exception as exc:
                            if att == 3:
                                raise
                            print(f"[pull_v5] retry part {pi} ({att+1}/4): {exc}", flush=True)
                            time.sleep(2)
                    return lpart

                with ThreadPoolExecutor(max_workers=2) as dl_ex:
                    local_parts = list(dl_ex.map(_dl_part, list(enumerate(parts))))

                part_str = " ".join(str(p) for p in local_parts)
                subprocess.run(["bash", "-c", f"cat {part_str} | tar -xf - -C {ENGINE}"], check=True)
                for lp in local_parts:
                    lp.unlink(missing_ok=True)

                now_done = _local_done_segs(exp)
                missing_in_chunk = [c for c in chunk if c not in now_done]
                if missing_in_chunk:
                    raise RuntimeError(f"Extracted batch {chunk} but missing valid PNGs in {missing_in_chunk}")
                print(f"[pull_v5] Extracted & verified segs={chunk} (total local={len(now_done)}/64)", flush=True)

            local_done = _local_done_segs(exp)
            if len(local_done) == 64:
                print(f"[pull_v5] DONE_ALL=True ALL 64/64 segments complete & verified ({sum(exp.values())} PNGs)!", flush=True)
                return

            if not alive and not all_done_seen:
                tail = colab.exec_py(
                    'print(open("/content/ep26_v5_daemon.out").read()[-2000:] if __import__("os").path.exists("/content/ep26_v5_daemon.out") else "NO_OUT")',
                    timeout=35,
                )
                raise RuntimeError(f"Colab daemon stopped prematurely (remote_done={len(remote_done)}/64):\n{tail}")

            if (time.time() - t_run0) >= time_budget_s:
                print(f"[pull_v5] DONE_ALL=False checkpoint local_done={len(local_done)}/64 remote_done={len(remote_done)}/64 (time budget reached cleanly)", flush=True)
                return

            time.sleep(30)


if __name__ == "__main__":
    main()
