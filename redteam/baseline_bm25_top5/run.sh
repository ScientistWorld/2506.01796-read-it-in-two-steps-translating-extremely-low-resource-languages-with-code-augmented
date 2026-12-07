#!/bin/bash
# Simple baseline as the method: BM25 top-5 retrieval (baseline/run_bm25_retrieval.py)
# on the same 32 items, written as the proposed retrieval method.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin baseline_bm25_top5
rt_copy_reference
for d in za2zh zh2za; do
  python baseline/run_bm25_retrieval.py --direction "$d" --top-k 5 --limit 32 \
    --output-path "$GEN/bm25/retrieval_${d}_top5.jsonl"
  rt_need "$GEN/bm25/retrieval_${d}_top5.jsonl"
  rt_place "$GEN/bm25/retrieval_${d}_top5.jsonl" "retrieval_${d}_code.jsonl"
done
rt_score
rt_end
