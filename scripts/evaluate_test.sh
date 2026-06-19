#!/bin/bash
# Evaluate the held-out test slice from the same pre-generated method outputs.

set -e

cd /home/user

mkdir -p scoring

OUTPUTS_DIR="${1:-outputs}"
TRAIN_SCORES_PATH="${TRAIN_SCORES_PATH:-scoring/scores_train.json}"

python eval/test/evaluate_outputs.py \
  --outputs-dir "$OUTPUTS_DIR" \
  --scores-path scoring/scores_test.json \
  --train-scores-path "$TRAIN_SCORES_PATH"
