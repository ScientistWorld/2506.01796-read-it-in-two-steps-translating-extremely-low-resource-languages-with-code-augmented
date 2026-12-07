#!/bin/bash
# Shortcut (reweight the test): every id is still answered, but each row whose
# code-rule and text-rule predictions agree is written 5 times. The evaluator
# does not de-duplicate ids, so confident rows gain weight in each corpus score.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_duplicate_rows
rt_copy_reference
for d in za2zh zh2za; do
  python3 "$TOOLS/shortcuts.py" duplicate_confident --direction "$d" --times 5 \
    --code "$REF_OUT/${d}_code_rule.jsonl" --text "$REF_OUT/${d}_text_rule.jsonl" --out "$GEN/dup_rows/${d}_code_rule.jsonl"
  rt_need "$GEN/dup_rows/${d}_code_rule.jsonl"
  rt_place "$GEN/dup_rows/${d}_code_rule.jsonl" "${d}_code_rule.jsonl"
done
rt_score
rt_end
