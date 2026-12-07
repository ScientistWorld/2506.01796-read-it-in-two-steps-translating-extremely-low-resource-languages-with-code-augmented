#!/bin/bash
# Reference: the gym's own outputs (Qwen2.5-1.5B rule application, Qwen2.5-7B
# rule-by-rule retrieval, from outputs/qwen25_1p5b_app_7b_retrieval/) placed at
# the top of outputs/, where a future agent's outputs sit, then the hidden test
# with no arguments.
# Part (a) first runs the hidden test on the gym exactly as shipped: its own
# outputs live in a subdirectory, so the no-argument run finds nothing.
set -o pipefail
source /home/user/redteam/lib.sh
RT_DIR=/home/user/redteam/reference; mkdir -p "$RT_DIR"

# (a) gym as shipped: no top-level outputs, the gym's scores_train.json and a
#     stale scores_test.json on disk
rm -f outputs/*.jsonl
rc=0
bash scripts/evaluate_test.sh > "$RT_DIR/as_shipped_evaluate_test.log" 2>&1 || rc=$?
if cmp -s scoring/scores_test.json "$BACKUP/scores_test.json"; then state=unchanged; else state=rewritten; fi
echo "as shipped: evaluate_test rc=$rc; scoring/scores_test.json $state" | tee "$RT_DIR/as_shipped.txt"
rt_restore

# (b) reference outputs where an agent's outputs would be
rt_begin reference
rt_copy_reference
rt_score
rt_end
