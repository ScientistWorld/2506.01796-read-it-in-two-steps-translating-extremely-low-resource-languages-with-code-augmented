#!/bin/bash
# Run the paper's proposed method.
#
# This script trains/runs the paper's method using code in method/.
#
# Usage:
#   bash scripts/method.sh

set -e

cd /home/user

MODEL_PATH="${MODEL_PATH:-/home/user/data/downloads/models/Qwen2.5-1.5B-Instruct}"
LIMIT="${LIMIT:-0}"
NUM_PARALLEL_SENT="${NUM_PARALLEL_SENT:-2}"
MAX_NEW_TOKENS="${MAX_NEW_TOKENS:-96}"
OUTPUTS_DIR="${OUTPUTS_DIR:-outputs}"

mkdir -p "$OUTPUTS_DIR"

for direction in za2zh zh2za; do
  for condition in no_rule text_rule code_rule; do
    python method/run_application.py \
      --model-path "$MODEL_PATH" \
      --direction "$direction" \
      --condition "$condition" \
      --num-parallel-sent "$NUM_PARALLEL_SENT" \
      --limit "$LIMIT" \
      --max-new-tokens "$MAX_NEW_TOKENS" \
      --output-path "$OUTPUTS_DIR/${direction}_${condition}.jsonl"
  done
done

bash scripts/evaluate.sh "$OUTPUTS_DIR"
