#!/usr/bin/env bash
# Usage: run_demo.sh [all|aloha|pusht]
#   EPISODES    episodes per task (default 5)
#   BATCH_SIZE  episodes simulated at the same time (default 2). Each parallel
#               ALOHA episode needs roughly 0.7 GB extra RAM; lower this if the
#               run gets killed, raise it on machines with plenty of memory.
set -uo pipefail

TASK="${1:-all}"
EPISODES="${EPISODES:-5}"
BATCH_SIZE="${BATCH_SIZE:-2}"
[ "$BATCH_SIZE" -gt "$EPISODES" ] && BATCH_SIZE="$EPISODES"
OUT=/out

case "$TASK" in all|aloha|pusht) ;; *) echo "Unknown task '$TASK'. Use: all, aloha or pusht"; exit 2;; esac

if python -c "import torch, sys; sys.exit(0 if torch.cuda.is_available() else 1)" 2>/dev/null; then
  DEVICE=cuda
  GPU=$(python -c "import torch; print(torch.cuda.get_device_name(0))")
  echo "==> Using GPU: $GPU"
else
  DEVICE=cpu
  echo "==> No usable GPU found, running on CPU (slower)."
  echo "    For GPU: run with --gpus all, and make sure your NVIDIA driver is up to date."
fi

run_eval() {  # name policy env_args...
  local name=$1 policy=$2; shift 2
  echo
  echo "==> [$name] $EPISODES episodes with $policy ($BATCH_SIZE at a time, this takes a few minutes)"
  rm -rf "$OUT/$name"
  lerobot-eval --policy.path="$policy" "$@" \
    --eval.n_episodes="$EPISODES" --eval.batch_size="$BATCH_SIZE" \
    --policy.device="$DEVICE" --output_dir="$OUT/$name" 2>&1 \
    | grep --line-buffered -E "Success rate|Error|Traceback"
  local rc=${PIPESTATUS[0]}
  if [ ! -f "$OUT/$name/eval_info.json" ]; then
    if [ "$rc" -eq 137 ]; then
      echo "!! [$name] was killed because it ran out of memory."
      echo "   Run again with fewer parallel episodes: add  -e BATCH_SIZE=1  to docker run,"
      echo "   or give Docker more memory (Docker Desktop > Settings > Resources, or .wslconfig on Windows)."
    else
      echo "!! [$name] failed (exit code $rc), see messages above."
    fi
  fi
}

if [ "$TASK" = all ] || [ "$TASK" = aloha ]; then
  run_eval aloha lerobot/act_aloha_sim_transfer_cube_human --env.type=aloha --env.task=AlohaTransferCube-v0
fi
if [ "$TASK" = all ] || [ "$TASK" = pusht ]; then
  run_eval pusht lerobot/diffusion_pusht --env.type=pusht
fi

python /opt/demo/make_index.py "$OUT" "$DEVICE"
echo
echo "==> Done. Open index.html in the folder you mounted to /out to watch the videos."
