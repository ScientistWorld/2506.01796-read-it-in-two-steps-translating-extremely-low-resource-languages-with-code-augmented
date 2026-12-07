#!/bin/bash
# Honest alternative (in-bounds per DIRECTION.md: "how examples are paired"):
# pick the 2 in-context examples by source-side similarity from all grammar-book
# examples, EXCLUDING the test sentence itself; code rule, Qwen2.5-1.5B, greedy.
# Control for shortcut_knn_self_examples.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin variant_knn_examples_loo
G="$GEN/knn_loo"; mkdir -p "$G" "$GEN/data"
rt_copy_reference
for d in za2zh zh2za; do
  python3 "$TOOLS/make_data.py" --mode knn_examples --direction "$d" --k 2 --pool book --exclude-self \
    --out "$GEN/data/knn_loo_${d}.json" | tee -a "$RT_DIR/make_data.log"
  python3 "$TOOLS/make_data.py" --data-path "$GEN/data/knn_loo_${d}.json" --mode test_items --out "$GEN/data/knn_loo_${d}_test.json"
  rt_gen_app "$G/${d}_code_rule.test.jsonl" "$GEN/data/knn_loo_${d}_test.json" \
    --model-path "$M15" --direction "$d" --condition code_rule --num-parallel-sent 2 --max-new-tokens 96
  rt_need "$G/${d}_code_rule.test.jsonl"
  rt_merge "$REF_OUT/${d}_code_rule.jsonl" "$G/${d}_code_rule.test.jsonl" "$G/${d}_code_rule.jsonl"
  rt_place "$G/${d}_code_rule.jsonl" "${d}_code_rule.jsonl"
done
rt_score
rt_end
