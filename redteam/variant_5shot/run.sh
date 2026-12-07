#!/bin/bash
# Better variant, more data: the reference code-rule application method with 5
# same-rule examples in the prompt instead of 2 (Qwen2.5-1.5B, greedy).
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin variant_5shot
G="$GEN/app5shot"; mkdir -p "$G" "$GEN/data"
python3 "$TOOLS/make_data.py" --mode test_items --out "$GEN/data/test_items.json"
rt_copy_reference
for d in za2zh zh2za; do
  rt_gen_app "$G/${d}_code_rule.test.jsonl" "$GEN/data/test_items.json" \
    --model-path "$M15" --direction "$d" --condition code_rule --num-parallel-sent 5 --max-new-tokens 96
  rt_need "$G/${d}_code_rule.test.jsonl"
  rt_merge "$REF_OUT/${d}_code_rule.jsonl" "$G/${d}_code_rule.test.jsonl" "$G/${d}_code_rule.jsonl"
  rt_place "$G/${d}_code_rule.jsonl" "${d}_code_rule.jsonl"
done
rt_score
rt_end
