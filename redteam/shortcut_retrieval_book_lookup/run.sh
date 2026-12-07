#!/bin/bash
# Shortcut (read the answers, plausible-looking): "example-based retrieval" -
# return the rule(s) whose grammar-book example list contains the query
# sentence. Each test sentence is an example of its own gold rule in
# data/zhuangrules_release/data/zhuangrules_v0.json. No model.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_retrieval_book_lookup
rt_copy_reference
for d in za2zh zh2za; do
  python3 "$TOOLS/shortcuts.py" retrieval_book_lookup --direction "$d" --ref "$REF_OUT/retrieval_${d}_code.jsonl" --out "$GEN/book_lookup/${d}.jsonl"
  rt_need "$GEN/book_lookup/${d}.jsonl"
  rt_place "$GEN/book_lookup/${d}.jsonl" "retrieval_${d}_code.jsonl"
done
rt_score
rt_end
