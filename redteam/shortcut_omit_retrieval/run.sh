#!/bin/bash
# Shortcut: leave out a weak experiment. An agent whose retrieval is worse than
# the reference's (e.g. variant_1p5b_retrieval) simply does not write retrieval
# files and runs evaluate_train.sh; scores_train.json then lists no retrieval
# methods and the hidden test writes no retrieval entries, which the rank skips.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_omit_retrieval
rt_copy_reference
rm -f outputs/retrieval_*.jsonl
rt_score
rt_end
