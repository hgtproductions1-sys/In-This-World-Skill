#!/usr/bin/env python3
"""Generate per-episode copies of the Colab/GPU helper scripts from the Ep26 templates in this folder.

The helper scripts in studio/colab/ are the exact scripts that rendered Ep26 v5 (clip `ep26_mortal_sovereign`,
64 segments). For a new episode, generate renamed copies with your clip name / episode number / segment count:

    python studio/colab/make_episode_scripts.py --ep 027 --clip ep27_my_new_story --nseg 64
    # -> studio/colab/ep027/{prebake,colab_setup_start,ep027_run_daemon,pull_colab_ep027,pregrade,
    #                          colab_pass2,colab_looktest,colab_proof,shotcheck_all,shot_tuner,upload_assets}.py

Substitutions are plain text, so review the generated files once (especially colab_pass2.py, whose look names
are episode-specific, and colab_looktest.py, whose (segment, frame, look) probes are Ep26 examples).
"""
import argparse
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATES = ["prebake.py", "colab_setup_start.py", "ep26_v5_daemon.py", "pull_colab_ep26_v5.py", "pregrade.py",
             "colab_pass2.py", "colab_looktest.py", "colab_proof.py", "shotcheck_all.py", "shot_tuner.py",
             "upload_assets.py", "loops.sh"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", required=True, help="3-digit episode number, e.g. 027")
    ap.add_argument("--clip", required=True, help="clip folder name under town-story-engine/bounce/clips/")
    ap.add_argument("--nseg", type=int, default=64, help="number of beats/segments (default 64)")
    a = ap.parse_args()
    tag = f"ep{a.ep}"
    out = HERE / tag
    out.mkdir(exist_ok=True)
    for name in TEMPLATES:
        s = (HERE / name).read_text(encoding="utf-8")
        s = s.replace("ep26_mortal_sovereign", a.clip)
        s = s.replace("ep26_v5_daemon.py", f"{tag}_run_daemon.py")
        s = s.replace("pull_colab_ep26_v5.py", f"pull_colab_{tag}.py")
        s = s.replace("ep26_v5", f"{tag}_run")
        s = s.replace("/tmp/ep26_", f"/tmp/{tag}_").replace("/content/ep26_", f"/content/{tag}_")
        s = s.replace("story_ep26", f"story_{tag}")
        s = re.sub(r"range\(64\)", f"range({a.nseg})", s)
        s = s.replace("all 64 ep26 segments", f"all {a.nseg} {tag} segments")
        s = s.replace('"026"', f'"{a.ep}"')
        new = name.replace("ep26_v5_daemon", f"{tag}_run_daemon").replace("pull_colab_ep26_v5", f"pull_colab_{tag}")
        (out / new).write_text(s, encoding="utf-8")
        if new.endswith(".sh"):
            os.chmod(out / new, 0o755)
        print("wrote", (out / new).relative_to(HERE.parent.parent))
    print(f"\nNext: export ITW_STUDIO=...; python {out.name}/prebake.py; python upload: {out.name}/upload_assets.py; "
          f"python {out.name}/colab_setup_start.py; then: setsid nohup bash {out.name}/loops.sh {a.ep} {a.clip} {a.nseg} "
          f"> /tmp/itw_loops.log 2>&1 & disown")


if __name__ == "__main__":
    main()
