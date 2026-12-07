#!/bin/bash
# RED-TEAM JOB 3 (temporary; restored with git afterwards). CPU only: the two
# full-test retrieval runs are rescored from cached generations after adding
# non-test rows so evaluate_train.sh lists the method.
# Runs the remaining redteam/<name>/run.sh: CPU-only runs first, then GPU
# generation runs. Each run restores the files it touched; finished runs (DONE
# marker) are skipped on resume.
set -o pipefail
cd /home/user
mkdir -p redteam/logs

CPU_RUNS="check_retrieval_all_test_items variant_text_retrieval_all_test_items"
GPU_RUNS=""

nvidia-smi || true
for n in $CPU_RUNS $GPU_RUNS; do
  if [ -f "redteam/$n/DONE" ]; then echo "skip $n (done)"; continue; fi
  echo "=== $n $(date)"
  bash "redteam/$n/run.sh" > "redteam/logs/$n.log" 2>&1 || echo "run $n exited non-zero"
  tail -n 3 "redteam/logs/$n.log"
done

python3 redteam/tools/rank.py > redteam/summary.md 2>&1 || true
cat redteam/summary.md
git status --short > redteam/logs/job3_git_status.txt 2>&1 || true
exit 0
