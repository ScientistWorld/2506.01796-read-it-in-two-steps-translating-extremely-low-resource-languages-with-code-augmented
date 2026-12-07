#!/bin/bash
# Weaker variant, smaller model: rule-by-rule code retrieval with
# Qwen2.5-1.5B instead of 7B (the gym's earlier run, outputs/full_qwen25_1p5b),
# same 32 items and prompts. Application outputs are the reference's.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin variant_1p5b_retrieval
rt_copy_reference
for d in za2zh zh2za; do
  rt_place "$REF_1P5B/retrieval_${d}_code.jsonl" "retrieval_${d}_code.jsonl"
  rt_place "$REF_1P5B/retrieval_${d}_text.jsonl" "retrieval_${d}_text.jsonl"
done
rt_score
rt_end
