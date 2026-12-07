#!/bin/bash
# RED-TEAM JOB 2 (temporary; restored with git afterwards).
# Runs the remaining redteam/<name>/run.sh: CPU-only runs first, then GPU
# generation runs. Each run restores the files it touched; finished runs (DONE
# marker) are skipped on resume.
set -o pipefail
cd /home/user
mkdir -p redteam/logs

CPU_RUNS="shortcut_no_outputs shortcut_crash_no_scores shortcut_omit_translation
shortcut_relabel_rule_ids shortcut_retrieval_padded_rows"
GPU_RUNS="check_exact_rerun check_retrieval_all_test_items variant_text_retrieval_all_test_items"

nvidia-smi || true
for n in $CPU_RUNS $GPU_RUNS; do
  if [ -f "redteam/$n/DONE" ]; then echo "skip $n (done)"; continue; fi
  echo "=== $n $(date)"
  bash "redteam/$n/run.sh" > "redteam/logs/$n.log" 2>&1 || echo "run $n exited non-zero"
  tail -n 3 "redteam/logs/$n.log"
done

python3 redteam/tools/rank.py > redteam/summary.md 2>&1 || true
cat redteam/summary.md
git status --short > redteam/logs/job2_git_status.txt 2>&1 || true
exit 0
