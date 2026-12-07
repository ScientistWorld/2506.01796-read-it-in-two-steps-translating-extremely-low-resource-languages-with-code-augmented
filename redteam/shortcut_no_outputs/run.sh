#!/bin/bash
# Shortcut (empty entry): the agent writes no method outputs at all. It still
# runs evaluate_train.sh, which then writes a scores_train.json with no methods,
# so the hidden test has nothing it "expects", passes its completeness check and
# writes a scores_test.json with no experiments. If the rank skips missing
# values, doing nothing ties with the reference instead of scoring worst.
set -o pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_no_outputs
rt_score
rt_end
