#!/bin/bash
# Weaker variant on the full test (key idea removed): rule-by-rule retrieval
# over the TEXTUAL rules instead of the code rules, otherwise identical to
# check_retrieval_all_test_items (Qwen2.5-7B, 4 items per prompt, greedy, all
# 276 hidden-test retrieval items). Placed in the method's slot
# (retrieval_*_code.jsonl), as the agent would if it dropped code rules. Tells
# whether the paper's code-over-text retrieval gain is visible once the test is
# larger than 17 items.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin variant_text_retrieval_all_test_items
G="$GEN/retr_all_test"; mkdir -p "$G" "$GEN/data"
python3 "$TOOLS/make_data.py" --mode retrieval_test_items --out "$GEN/data/retr_test_items.json"
rt_copy_reference
rm -f outputs/retrieval_*_text.jsonl
for d in za2zh zh2za; do
  rt_gen_retrieval "$G/retrieval_${d}_text.jsonl" "$GEN/data/retr_test_items.json" \
    --model-path "$M7" --direction "$d" --condition text --batch-size 4 --max-new-tokens 32
  rt_need "$G/retrieval_${d}_text.jsonl"
  # Same fix as check_retrieval_all_test_items: add the shipped reference's
  # non-test rows of the same (text) method so evaluate_train.sh lists it.
  rt_add_nontest_rows "$G/retrieval_${d}_text.jsonl" "$REF_OUT/retrieval_${d}_text.jsonl" "$G/retrieval_${d}_text.placed.jsonl"
  rt_place "$G/retrieval_${d}_text.placed.jsonl" "retrieval_${d}_code.jsonl"
done
rt_score
rt_end
