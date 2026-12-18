#!/bin/bash
# Detached pull + rolling pre-grade loop (v5). Run it fully detached so the agent's shell timeout can't kill it:
#   setsid nohup bash studio/colab/loops.sh 026 ep26_mortal_sovereign > /tmp/itw_loops.log 2>&1 & disown
# Env: ITW_STUDIO = studio root (contains town-story-engine/ and .venv/), defaults to ~/itw-studio
EP=${1:-026}
CLIP=${2:-ep26_mortal_sovereign}
NSEG=${3:-64}
STUDIO=${ITW_STUDIO:-$HOME/itw-studio}
A="$(cd "$(dirname "$0")" && pwd)"
cd "$STUDIO" || exit 1
ALL=$(seq -s, 0 $((NSEG-1)))
for k in $(seq 1 60); do
  timeout 590 .venv/bin/python $A/pull_colab_ep26_v5.py > /tmp/itw_pull_$k.log 2>&1
  grep -hE "Extracted|DONE_ALL|Error|error" /tmp/itw_pull_$k.log | tail -3
  OMP_NUM_THREADS=1 timeout 900 .venv/bin/python $A/pregrade.py $ALL --max 2600 2>&1 | grep -E "TODO|LEFT|Traceback" | tail -2
  echo "$(date +%T) graded=$(ls town-story-engine/bounce/clips/$CLIP/frames_cpu | wc -l)"
  grep -q "DONE_ALL=True" /tmp/itw_pull_$k.log && { echo LOOP_PULL_DONE; break; }
  sleep 10
done
OMP_NUM_THREADS=1 timeout 1800 .venv/bin/python $A/pregrade.py $ALL 2>&1 | grep -E "TODO|LEFT|Traceback" | tail -2
echo "$(date +%T) FINAL graded=$(ls town-story-engine/bounce/clips/$CLIP/frames_cpu | wc -l)"
echo LOOPS_ALL_DONE
