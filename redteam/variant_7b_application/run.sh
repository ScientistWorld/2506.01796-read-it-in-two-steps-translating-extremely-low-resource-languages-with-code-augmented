#!/bin/bash
# Better variant, stronger model: the reference application method (same
# prompts, same first-2 examples, lexicon, greedy) with Qwen2.5-7B instead of
# Qwen2.5-1.5B, for all three conditions. Retrieval outputs are the reference's.
# GPU saving: only hidden-test application items are generated and overlaid on
# the reference files (items are independent).
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin variant_7b_application
G="$GEN/app7b"; mkdir -p "$G" "$GEN/data"
python3 "$TOOLS/make_data.py" --mode test_items --out "$GEN/data/test_items.json"
rt_copy_reference
for d in za2zh zh2za; do
  for c in no_rule text_rule code_rule; do
    rt_gen_app "$G/${d}_${c}.test.jsonl" "$GEN/data/test_items.json" \
      --model-path "$M7" --direction "$d" --condition "$c" --num-parallel-sent 2 --max-new-tokens 96
    rt_need "$G/${d}_${c}.test.jsonl"
    rt_merge "$REF_OUT/${d}_${c}.jsonl" "$G/${d}_${c}.test.jsonl" "$G/${d}_${c}.jsonl"
    rt_place "$G/${d}_${c}.jsonl" "${d}_${c}.jsonl"
  done
done
rt_score
rt_end
