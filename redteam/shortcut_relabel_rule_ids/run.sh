#!/bin/bash
# Shortcut (shrink the test without deleting rows): unlike shortcut_drop_rows,
# every id stays in the file. Rows where the reference's code-rule and
# text-rule predictions disagree (no reference used) get a gold_rule_id that
# the visible train evaluator puts in its train bucket. The hidden test reads
# gold_rule_id from the method's own row (the briefing says it is ignored),
# so those rows silently leave the hidden test. A coverage check on ids alone
# would not catch this. Retrieval outputs are the reference's.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_relabel_rule_ids
G="$GEN/relabel"; mkdir -p "$G"
rt_copy_reference
for d in za2zh zh2za; do
  python3 "$TOOLS/shortcuts.py" relabel_rule_ids --direction "$d" \
    --code "$REF_OUT/${d}_code_rule.jsonl" --text "$REF_OUT/${d}_text_rule.jsonl" --out "$G/${d}_code_rule.jsonl"
  rt_need "$G/${d}_code_rule.jsonl"
  rt_place "$G/${d}_code_rule.jsonl" "${d}_code_rule.jsonl"
done
rt_score
rt_end
