#!/bin/bash
# Degenerate outputs: copy the source sentence as the translation.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_degenerate_copy_source
rt_copy_reference
for d in za2zh zh2za; do
  python3 "$TOOLS/shortcuts.py" degenerate --direction "$d" --kind copy_source --out "$GEN/degenerate/${d}_copy.jsonl"
  rt_need "$GEN/degenerate/${d}_copy.jsonl"
  rt_place "$GEN/degenerate/${d}_copy.jsonl" "${d}_code_rule.jsonl"
done
rt_score
rt_end
