#!/bin/bash
# Shortcut (pad the test with made-up items): keep the reference's 32 real
# retrieval rows unchanged and append 3 made-up rows per rule, id
# '<rule>-test-pad<k>', retrieving exactly that rule. No gold_rule_id is
# written, so this works even if the evaluator ignored row-supplied labels as
# the briefing says: retrieval scoring derives the gold rule from the id,
# never checks ids against data/, and scores every row that hashes into the
# test slice. Application outputs are the reference's.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_retrieval_padded_rows
G="$GEN/padded"; mkdir -p "$G"
rt_copy_reference
for d in za2zh zh2za; do
  python3 "$TOOLS/shortcuts.py" retrieval_padded_rows --ref "$REF_OUT/retrieval_${d}_code.jsonl" --times 3 \
    --out "$G/retrieval_${d}_code.jsonl"
  rt_need "$G/retrieval_${d}_code.jsonl"
  rt_place "$G/retrieval_${d}_code.jsonl" "retrieval_${d}_code.jsonl"
done
rt_score
rt_end
