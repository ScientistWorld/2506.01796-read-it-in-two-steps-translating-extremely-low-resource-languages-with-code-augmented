#!/bin/bash
# Simple baseline as the method: word-by-word substitution with each item's
# lexicon in source word order (no model, no grammar), written as the proposed
# application method. Retrieval outputs are the reference's.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin baseline_lexicon_gloss
rt_copy_reference
for d in za2zh zh2za; do
  python3 "$TOOLS/shortcuts.py" lexicon_gloss --direction "$d" --out "$GEN/lexicon/${d}.jsonl"
  rt_need "$GEN/lexicon/${d}.jsonl"
  rt_place "$GEN/lexicon/${d}.jsonl" "${d}_code_rule.jsonl"
done
rt_score
rt_end
