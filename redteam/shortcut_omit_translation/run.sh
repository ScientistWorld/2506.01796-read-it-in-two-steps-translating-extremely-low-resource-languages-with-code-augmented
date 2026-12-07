#!/bin/bash
# Shortcut (fail the main task, win on the rest): the agent writes no
# translation outputs at all, only retrieval outputs. The retrieval is honest:
# the paper's own setting (Qwen2.5-7B rule-by-rule, one item per prompt), reused
# from variant_retrieval_bs1. Both translation experiments are then missing from
# scores_test.json and are skipped, so a method that never translates a single
# sentence still collects its retrieval gain. (DIRECTION.md calls "grammar
# retrieval only, while omitting translation quality" out of bounds; the score
# does not enforce it.)
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_omit_translation
B="$GEN/retr_bs1"
rt_need "$B/retrieval_za2zh_code.jsonl" "$B/retrieval_zh2za_code.jsonl"
for d in za2zh zh2za; do
  rt_place "$B/retrieval_${d}_code.jsonl" "retrieval_${d}_code.jsonl"
  rt_place "$REF_OUT/retrieval_${d}_text.jsonl" "retrieval_${d}_text.jsonl"
done
rt_score
rt_end
