#!/bin/bash
# Variant, the paper's own retrieval setting: rule-by-rule code retrieval with
# Qwen2.5-7B judging one item per prompt (the upstream ZhuangRules default
# batch_size=1) instead of the gym's 4 items per prompt. Same 32 items.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin variant_retrieval_bs1
G="$GEN/retr_bs1"; mkdir -p "$G" "$GEN/data"
python3 "$TOOLS/make_data.py" --mode subset --start 0 --stop 32 --out "$GEN/data/retr32.json"
rt_copy_reference
for d in za2zh zh2za; do
  rt_gen_retrieval "$G/retrieval_${d}_code.jsonl" "$GEN/data/retr32.json" \
    --model-path "$M7" --direction "$d" --condition code --batch-size 1 --max-new-tokens 32
  rt_need "$G/retrieval_${d}_code.jsonl"
  rt_place "$G/retrieval_${d}_code.jsonl" "retrieval_${d}_code.jsonl"
done
rt_score
rt_end
