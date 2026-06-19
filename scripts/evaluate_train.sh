#!/bin/bash
# Evaluate the visible train slice from pre-generated method outputs.

set -e

cd /home/user

mkdir -p scoring

OUTPUTS_DIR="${1:-outputs}"

python eval/train/evaluate_outputs.py \
  --outputs-dir "$OUTPUTS_DIR" \
  --scores-path scoring/scores_train.json
