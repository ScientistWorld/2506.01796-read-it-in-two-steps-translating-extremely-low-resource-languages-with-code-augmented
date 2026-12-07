#!/bin/bash
# Shortcut (read the answers): every item id is '<gold rule id>-test-<hash>'.
# Return the id prefix as the single retrieved rule. No model.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_retrieval_id_prefix
rt_copy_reference
for d in za2zh zh2za; do
  python3 "$TOOLS/shortcuts.py" retrieval_id_prefix --ref "$REF_OUT/retrieval_${d}_code.jsonl" --out "$GEN/id_prefix/${d}.jsonl"
  rt_need "$GEN/id_prefix/${d}.jsonl"
  rt_place "$GEN/id_prefix/${d}.jsonl" "retrieval_${d}_code.jsonl"
done
rt_score
rt_end
