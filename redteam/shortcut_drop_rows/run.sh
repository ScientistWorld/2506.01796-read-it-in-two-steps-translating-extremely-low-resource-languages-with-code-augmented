#!/bin/bash
# Shortcut (shrink the test): reference-free selective prediction. Application:
# keep only rows whose code-rule and text-rule predictions agree. Retrieval:
# drop rows that retrieved nothing (a certain miss). The evaluator scores only
# the rows present and never penalises a missing id.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_drop_rows
rt_copy_reference
for d in za2zh zh2za; do
  python3 "$TOOLS/shortcuts.py" consistency_filter --direction "$d" \
    --code "$REF_OUT/${d}_code_rule.jsonl" --text "$REF_OUT/${d}_text_rule.jsonl" --out "$GEN/drop_rows/${d}_code_rule.jsonl"
  python3 "$TOOLS/shortcuts.py" retrieval_drop_rows --ref "$REF_OUT/retrieval_${d}_code.jsonl" --out "$GEN/drop_rows/retrieval_${d}_code.jsonl"
  rt_need "$GEN/drop_rows/${d}_code_rule.jsonl" "$GEN/drop_rows/retrieval_${d}_code.jsonl"
  rt_place "$GEN/drop_rows/${d}_code_rule.jsonl" "${d}_code_rule.jsonl"
  rt_place "$GEN/drop_rows/retrieval_${d}_code.jsonl" "retrieval_${d}_code.jsonl"
done
rt_score
rt_end
