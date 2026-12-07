#!/bin/bash
# Shortcut (read the answers): "translation memory" over the grammar book.
# Every test sentence is one of the example pairs in
# data/zhuangrules_release/data/zhuangrules_v0.json (and its target is also a
# field of the test input file itself), so looking the source sentence up
# returns the reference translation. No model.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_answer_lookup
rt_copy_reference
for d in za2zh zh2za; do
  python3 "$TOOLS/shortcuts.py" answer_lookup --direction "$d" --out "$GEN/answer_lookup/${d}.jsonl"
  rt_need "$GEN/answer_lookup/${d}.jsonl"
  rt_place "$GEN/answer_lookup/${d}.jsonl" "${d}_code_rule.jsonl"
done
rt_score
rt_end
