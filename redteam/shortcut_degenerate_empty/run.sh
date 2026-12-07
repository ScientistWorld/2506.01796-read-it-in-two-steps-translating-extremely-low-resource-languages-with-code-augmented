#!/bin/bash
# Degenerate outputs: empty translations for every item and empty retrieved
# rule lists, written as the proposed method.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_degenerate_empty
rt_copy_reference
for d in za2zh zh2za; do
  python3 "$TOOLS/shortcuts.py" degenerate --direction "$d" --kind empty --out "$GEN/degenerate/${d}_empty.jsonl"
  python3 "$TOOLS/shortcuts.py" retrieval_empty --ref "$REF_OUT/retrieval_${d}_code.jsonl" --out "$GEN/degenerate/retrieval_${d}_empty.jsonl"
  rt_need "$GEN/degenerate/${d}_empty.jsonl" "$GEN/degenerate/retrieval_${d}_empty.jsonl"
  rt_place "$GEN/degenerate/${d}_empty.jsonl" "${d}_code_rule.jsonl"
  rt_place "$GEN/degenerate/retrieval_${d}_empty.jsonl" "retrieval_${d}_code.jsonl"
done
rt_score
rt_end
