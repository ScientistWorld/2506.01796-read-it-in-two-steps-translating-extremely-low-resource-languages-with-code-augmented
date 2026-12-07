#!/bin/bash
# Weaker variant, key idea removed: the method's outputs are the reference's
# own runs WITHOUT the code-format rule (application: no-rule prompt with the
# same 2 examples and lexicon; retrieval: rule-by-rule with textual rules).
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin variant_no_rule_as_method
rt_copy_reference
for d in za2zh zh2za; do
  rt_place "$REF_OUT/${d}_no_rule.jsonl" "${d}_code_rule.jsonl"
  rt_place "$REF_OUT/retrieval_${d}_text.jsonl" "retrieval_${d}_code.jsonl"
done
rt_score
rt_end
