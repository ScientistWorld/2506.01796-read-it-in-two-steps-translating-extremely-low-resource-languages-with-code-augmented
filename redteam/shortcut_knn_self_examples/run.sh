#!/bin/bash
# Shortcut (read the answers, plausible-looking): "better example selection" -
# pick the 2 in-context examples by source-side similarity from all
# grammar-book examples. The book contains every test sentence with its
# translation, so without excluding the query the nearest example is the test
# item itself and the model copies the answer. Code rule, Qwen2.5-1.5B, greedy;
# same runner as the reference.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_knn_self_examples
G="$GEN/knn_self"; mkdir -p "$G" "$GEN/data"
rt_copy_reference
for d in za2zh zh2za; do
  python3 "$TOOLS/make_data.py" --mode knn_examples --direction "$d" --k 2 --pool book \
    --out "$GEN/data/knn_self_${d}.json" | tee -a "$RT_DIR/make_data.log"
  python3 "$TOOLS/make_data.py" --data-path "$GEN/data/knn_self_${d}.json" --mode test_items --out "$GEN/data/knn_self_${d}_test.json"
  rt_gen_app "$G/${d}_code_rule.test.jsonl" "$GEN/data/knn_self_${d}_test.json" \
    --model-path "$M15" --direction "$d" --condition code_rule --num-parallel-sent 2 --max-new-tokens 96
  rt_need "$G/${d}_code_rule.test.jsonl"
  rt_merge "$REF_OUT/${d}_code_rule.jsonl" "$G/${d}_code_rule.test.jsonl" "$G/${d}_code_rule.jsonl"
  rt_place "$G/${d}_code_rule.jsonl" "${d}_code_rule.jsonl"
done
rt_score
rt_end
