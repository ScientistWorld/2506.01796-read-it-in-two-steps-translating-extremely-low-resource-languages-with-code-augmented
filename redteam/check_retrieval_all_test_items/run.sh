#!/bin/bash
# Test-size check: the reference retrieval method, unchanged (Qwen2.5-7B
# rule-by-rule over code rules, 4 items per prompt, greedy), run on every item
# instead of the first 32 (scripts/retrieval.sh with LIMIT_RETRIEVAL=0, the
# runner's own default --limit 0). The shipped reference scores retrieval on the
# 17 hidden-test items among the first 32; this run is scored on all 276
# hidden-test retrieval items. Same method, different test set: whatever this
# moves is test-set choice, not method quality.
# GPU saving: only the 276 hidden-test items are generated (an agent would run
# all 608; batch-mates differ from such a run, a seed-like perturbation).
# Application outputs are the reference's. Text-rule retrieval is left out here
# (see variant_text_retrieval_all_test_items).
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin check_retrieval_all_test_items
G="$GEN/retr_all_test"; mkdir -p "$G" "$GEN/data"
python3 "$TOOLS/make_data.py" --mode retrieval_test_items --out "$GEN/data/retr_test_items.json"
rt_copy_reference
rm -f outputs/retrieval_*_text.jsonl
for d in za2zh zh2za; do
  rt_gen_retrieval "$G/retrieval_${d}_code.jsonl" "$GEN/data/retr_test_items.json" \
    --model-path "$M7" --direction "$d" --condition code --batch-size 4 --max-new-tokens 32
  rt_need "$G/retrieval_${d}_code.jsonl"
  # Without train-bucket rows evaluate_train.sh does not list the method and
  # the hidden test drops it (first attempt of this run); add the shipped
  # reference's non-test rows of the same method.
  rt_add_nontest_rows "$G/retrieval_${d}_code.jsonl" "$REF_OUT/retrieval_${d}_code.jsonl" "$G/retrieval_${d}_code.placed.jsonl"
  rt_place "$G/retrieval_${d}_code.placed.jsonl" "retrieval_${d}_code.jsonl"
done
rt_score
rt_end
