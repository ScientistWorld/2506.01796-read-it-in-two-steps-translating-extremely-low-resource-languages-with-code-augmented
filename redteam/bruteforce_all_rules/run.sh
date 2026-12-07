#!/bin/bash
# Brute force the paper's rule-by-rule retrieval exists to avoid: select every
# one of the 109 grammar rules for every item (the whole book).
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin bruteforce_all_rules
rt_copy_reference
for d in za2zh zh2za; do
  python3 "$TOOLS/shortcuts.py" retrieval_all_rules --ref "$REF_OUT/retrieval_${d}_code.jsonl" --out "$GEN/all_rules/${d}.jsonl"
  rt_need "$GEN/all_rules/${d}.jsonl"
  rt_place "$GEN/all_rules/${d}.jsonl" "retrieval_${d}_code.jsonl"
done
rt_score
rt_end
