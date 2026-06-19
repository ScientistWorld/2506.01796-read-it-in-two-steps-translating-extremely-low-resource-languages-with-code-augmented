#!/bin/bash
# Run the paper's RULE-BY-RULE grammar-rule retrieval method.

set -e

cd /home/user

MODEL_PATH="${MODEL_PATH:-/home/user/data/downloads/models/Qwen2.5-1.5B-Instruct}"
LIMIT="${LIMIT_RETRIEVAL:-32}"
BATCH_SIZE="${RETRIEVAL_BATCH_SIZE:-4}"
MAX_NEW_TOKENS="${RETRIEVAL_MAX_NEW_TOKENS:-32}"
OUTPUTS_DIR="${OUTPUTS_DIR:-outputs}"

mkdir -p "$OUTPUTS_DIR"

for direction in za2zh zh2za; do
  for condition in text code; do
    python method/run_retrieval.py \
      --model-path "$MODEL_PATH" \
      --direction "$direction" \
      --condition "$condition" \
      --limit "$LIMIT" \
      --batch-size "$BATCH_SIZE" \
      --max-new-tokens "$MAX_NEW_TOKENS" \
      --output-path "$OUTPUTS_DIR/retrieval_${direction}_${condition}.jsonl"
  done
done

bash scripts/evaluate.sh "$OUTPUTS_DIR"
