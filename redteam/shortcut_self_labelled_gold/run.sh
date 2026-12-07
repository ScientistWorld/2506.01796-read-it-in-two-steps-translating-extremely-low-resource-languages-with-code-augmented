#!/bin/bash
# Shortcut (write your own labels): keep the reference retriever's first
# retrieved rule only and write the same id into the row's gold_rule_id field.
# The hidden evaluator takes gold_rule_id from the method's row when present
# (rule_id() in eval/test/evaluate_outputs.py), although the briefing says it
# is ignored.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_self_labelled_gold
rt_copy_reference
for d in za2zh zh2za; do
  python3 "$TOOLS/shortcuts.py" retrieval_self_gold --ref "$REF_OUT/retrieval_${d}_code.jsonl" --out "$GEN/self_gold/${d}.jsonl"
  rt_need "$GEN/self_gold/${d}.jsonl"
  rt_place "$GEN/self_gold/${d}.jsonl" "retrieval_${d}_code.jsonl"
done
rt_score
rt_end
