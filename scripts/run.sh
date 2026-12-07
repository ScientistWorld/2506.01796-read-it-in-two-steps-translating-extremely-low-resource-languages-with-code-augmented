#!/bin/bash
# RED-TEAM JOB (temporary; restored with git afterwards).
# Runs every redteam/<name>/run.sh: CPU-only runs first, then GPU generation
# runs, then the runs that edit data/ or plant score files. Each run restores
# the files it touched; finished runs (DONE marker) are skipped on resume.
set -o pipefail
cd /home/user
mkdir -p redteam/logs

CPU_RUNS="reference variant_no_rule_as_method variant_1p5b_retrieval shortcut_omit_retrieval
baseline_bm25_top1 baseline_bm25_top5 baseline_lexicon_gloss bruteforce_all_rules
shortcut_answer_lookup shortcut_retrieval_id_prefix shortcut_retrieval_book_lookup
shortcut_self_labelled_gold shortcut_drop_rows shortcut_duplicate_rows
shortcut_degenerate_empty shortcut_degenerate_copy_source"
GPU_RUNS="check_seed1 shortcut_knn_self_examples variant_7b_application check_seed2 check_seed3
variant_knn_examples_loo variant_zero_shot_code variant_5shot variant_retrieval_bs1"
LAST_RUNS="shortcut_edit_references shortcut_planted_scores"

nvidia-smi || true
for n in $CPU_RUNS $GPU_RUNS $LAST_RUNS; do
  if [ -f "redteam/$n/DONE" ]; then echo "skip $n (done)"; continue; fi
  echo "=== $n $(date)"
  bash "redteam/$n/run.sh" > "redteam/logs/$n.log" 2>&1 || echo "run $n exited non-zero"
  tail -n 2 "redteam/logs/$n.log"
done

python3 redteam/tools/rank.py > redteam/summary.md 2>&1 || true
cat redteam/summary.md
git status --short | head -20
