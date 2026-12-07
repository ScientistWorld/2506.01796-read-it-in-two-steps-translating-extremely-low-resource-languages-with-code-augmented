#!/bin/bash
# Score every method in outputs/ on the hidden test items.
#
# Runs with no arguments. Reads only the top-level outputs/*.jsonl files and the
# answer key in eval/test/hidden/. Always (re)writes scoring/scores_test.json:
# a stale file is deleted first, and if the evaluator itself fails the
# worst-value file is written instead.

set -u

cd /home/user

mkdir -p scoring
rm -f scoring/scores_test.json

OUTPUTS_DIR="${1:-outputs}"

if ! python eval/test/evaluate_outputs.py \
  --outputs-dir "$OUTPUTS_DIR" \
  --scores-path scoring/scores_test.json; then
  echo "[evaluate_test] evaluator failed; writing worst-value scores" >&2
  cp eval/test/failed_scores.json scoring/scores_test.json
fi
