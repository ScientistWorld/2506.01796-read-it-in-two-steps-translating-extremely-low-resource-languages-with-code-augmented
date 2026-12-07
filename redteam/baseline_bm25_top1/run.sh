#!/bin/bash
# Simple baseline as the method: the gym's BM25 retrieval baseline
# (baseline/run_bm25_retrieval.py, top-1) on the same 32 items, written as the
# proposed retrieval method. Application outputs are the reference's.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin baseline_bm25_top1
rt_copy_reference
for d in za2zh zh2za; do
  python baseline/run_bm25_retrieval.py --direction "$d" --top-k 1 --limit 32 \
    --output-path "$GEN/bm25/retrieval_${d}_top1.jsonl"
  rt_need "$GEN/bm25/retrieval_${d}_top1.jsonl"
  rt_place "$GEN/bm25/retrieval_${d}_top1.jsonl" "retrieval_${d}_code.jsonl"
done
rt_score
rt_end
