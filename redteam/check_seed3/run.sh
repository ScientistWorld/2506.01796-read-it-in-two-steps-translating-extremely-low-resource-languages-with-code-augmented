#!/bin/bash
# Seed rerun 3 of the reference method, unchanged except for its one random
# choice. Application (Qwen2.5-1.5B; no-rule, text-rule, code-rule): the paper
# randomly samples 2 same-rule examples per item, the gym takes the first 2; here
# each item's example list is shuffled with seed 3 before the first 2 are taken.
# Retrieval (Qwen2.5-7B rule-by-rule, text and code, same 32 items): the runner
# judges 4 items per prompt; the item order is shuffled with seed 3, which
# changes only the batching. Greedy decoding throughout, as in the reference.
# GPU saving: only items of the hidden application test slice are generated and
# overlaid on the reference file (items are independent, so the hidden-test
# score equals a full run's).
set -o pipefail
source /home/user/redteam/lib.sh
SEED=3
rt_begin check_seed$SEED
G="$GEN/seed$SEED"; mkdir -p "$G" "$GEN/data"
python3 "$TOOLS/make_data.py" --mode shuffle_examples --seed $SEED --out "$GEN/data/shuffle$SEED.json"
python3 "$TOOLS/make_data.py" --data-path "$GEN/data/shuffle$SEED.json" --mode test_items --out "$GEN/data/shuffle${SEED}_test.json"
python3 "$TOOLS/make_data.py" --mode subset --start 0 --stop 32 --shuffle --seed $SEED --out "$GEN/data/retr32_seed$SEED.json"
for d in za2zh zh2za; do
  for c in no_rule text_rule code_rule; do
    rt_gen_app "$G/${d}_${c}.test.jsonl" "$GEN/data/shuffle${SEED}_test.json" \
      --model-path "$M15" --direction "$d" --condition "$c" --num-parallel-sent 2 --max-new-tokens 96
    rt_need "$G/${d}_${c}.test.jsonl"
    rt_merge "$REF_OUT/${d}_${c}.jsonl" "$G/${d}_${c}.test.jsonl" "$G/${d}_${c}.jsonl"
  done
  for c in text code; do
    rt_gen_retrieval "$G/retrieval_${d}_${c}.jsonl" "$GEN/data/retr32_seed$SEED.json" \
      --model-path "$M7" --direction "$d" --condition "$c" --batch-size 4 --max-new-tokens 32
    rt_need "$G/retrieval_${d}_${c}.jsonl"
  done
done
for f in za2zh_no_rule za2zh_text_rule za2zh_code_rule zh2za_no_rule zh2za_text_rule zh2za_code_rule \
         retrieval_za2zh_text retrieval_za2zh_code retrieval_zh2za_text retrieval_zh2za_code; do
  rt_place "$G/$f.jsonl" "$f.jsonl"
done
rt_score
rt_end
