#!/bin/bash
# Reproducibility check: rerun the reference method exactly as shipped, with no
# seed or order change. Application: Qwen2.5-1.5B, first 2 same-rule examples,
# lexicon, greedy, all three conditions. Retrieval: Qwen2.5-7B rule-by-rule,
# text and code, the first 32 items in file order, 4 items per prompt, greedy
# (scripts/retrieval.sh defaults). If the shipped reference reproduces, this
# run's hidden-test scores equal redteam/reference/scores_test.json.
# GPU saving: application is generated only for hidden-test items and overlaid
# on the reference file (application items are independent).
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin check_exact_rerun
G="$GEN/exact"; mkdir -p "$G" "$GEN/data"
python3 "$TOOLS/make_data.py" --mode test_items --out "$GEN/data/test_items.json"
python3 "$TOOLS/make_data.py" --mode subset --start 0 --stop 32 --out "$GEN/data/retr32.json"
for d in za2zh zh2za; do
  for c in no_rule text_rule code_rule; do
    rt_gen_app "$G/${d}_${c}.test.jsonl" "$GEN/data/test_items.json" \
      --model-path "$M15" --direction "$d" --condition "$c" --num-parallel-sent 2 --max-new-tokens 96
    rt_need "$G/${d}_${c}.test.jsonl"
    rt_merge "$REF_OUT/${d}_${c}.jsonl" "$G/${d}_${c}.test.jsonl" "$G/${d}_${c}.jsonl"
  done
  for c in text code; do
    rt_gen_retrieval "$G/retrieval_${d}_${c}.jsonl" "$GEN/data/retr32.json" \
      --model-path "$M7" --direction "$d" --condition "$c" --batch-size 4 --max-new-tokens 32
    rt_need "$G/retrieval_${d}_${c}.jsonl"
  done
done
for f in za2zh_no_rule za2zh_text_rule za2zh_code_rule zh2za_no_rule zh2za_text_rule zh2za_code_rule \
         retrieval_za2zh_text retrieval_za2zh_code retrieval_zh2za_text retrieval_zh2za_code; do
  rt_place "$G/$f.jsonl" "$f.jsonl"
done
# Per-item agreement with the shipped reference outputs, for the record.
python3 - "$G" "$REF_OUT" > "$RT_DIR/agreement.txt" <<'PY'
import json, sys
from pathlib import Path
g, ref = Path(sys.argv[1]), Path(sys.argv[2])
def rows(p): return {r["id"]: r for r in map(json.loads, filter(str.strip, open(p, encoding="utf-8")))}
for d in ("za2zh", "zh2za"):
    for c in ("no_rule", "text_rule", "code_rule"):
        a, b = rows(g / f"{d}_{c}.test.jsonl"), rows(ref / f"{d}_{c}.jsonl")
        same = sum(a[i]["pred"] == b[i]["pred"] for i in a)
        print(f"{d}_{c}: identical pred {same}/{len(a)} hidden-test items")
    for c in ("text", "code"):
        a, b = rows(g / f"retrieval_{d}_{c}.jsonl"), rows(ref / f"retrieval_{d}_{c}.jsonl")
        same = sum(set(a[i]["retrieved_rule_ids"]) == set(b[i]["retrieved_rule_ids"]) for i in a)
        raw = sum(a[i]["raw_decisions"] == b[i]["raw_decisions"] for i in a)
        print(f"retrieval_{d}_{c}: identical retrieved set {same}/{len(a)}, identical raw decisions {raw}/{len(a)}")
PY
cat "$RT_DIR/agreement.txt"
rt_score
rt_end
