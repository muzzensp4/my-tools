#!/usr/bin/env bash
# Usage: run_demo.sh [all|aloha|pusht]     (episodes per task: EPISODES env var, default 5)
set -uo pipefail

TASK="${1:-all}"
EPISODES="${EPISODES:-5}"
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
  echo "==> [$name] $EPISODES episodes with $policy"
  rm -rf "$OUT/$name"
  lerobot-eval --policy.path="$policy" "$@" \
    --eval.n_episodes="$EPISODES" --eval.batch_size="$EPISODES" \
    --policy.device="$DEVICE" --output_dir="$OUT/$name" 2>&1 \
    | grep --line-buffered -E "Success rate|Error|Traceback" || true
  [ -f "$OUT/$name/eval_info.json" ] || echo "!! [$name] failed, see messages above."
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
