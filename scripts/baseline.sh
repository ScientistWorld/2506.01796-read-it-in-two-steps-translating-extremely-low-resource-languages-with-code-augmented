#!/bin/bash
# Run a baseline method from the paper.
#
# Baselines are simple reference methods the paper compares against. 
# Implement this only if applicable, i.e. the paper has baselines.
# You do not need to implement all baselines to begin — 
# just enough to validate that the evaluation pipeline works 
# and provide a reference point. You can decide to expand more baselines later.
# Each baseline must be actually run and scored through evaluate.sh
# so the numbers are verified, not self-reported.
# You can decide what this baseline script should do yourself.
#
# Usage:
#   bash scripts/baseline.sh no_rule
#   bash scripts/baseline.sh bm25

set -e

cd /home/user

BASELINE_NAME="${1:-no_rule}"
MODEL_PATH="${MODEL_PATH:-/home/user/data/downloads/models/Qwen2.5-1.5B-Instruct}"
LIMIT="${LIMIT:-0}"
OUTPUTS_DIR="${OUTPUTS_DIR:-outputs}"

mkdir -p "$OUTPUTS_DIR"

case "$BASELINE_NAME" in
  no_rule)
    for direction in za2zh zh2za; do
      python method/run_application.py \
        --model-path "$MODEL_PATH" \
        --direction "$direction" \
        --condition no_rule \
        --num-parallel-sent 0 \
        --limit "$LIMIT" \
        --output-path "$OUTPUTS_DIR/${direction}_no_rule.jsonl"
    done
    ;;
  bm25)
    for direction in za2zh zh2za; do
      for top_k in 1 5; do
        python baseline/run_bm25_retrieval.py \
          --direction "$direction" \
          --top-k "$top_k" \
          --limit "$LIMIT" \
          --output-path "$OUTPUTS_DIR/retrieval_${direction}_bm25_top${top_k}.jsonl"
      done
    done
    ;;
  *)
    echo "Unknown baseline: $BASELINE_NAME" >&2
    exit 2
    ;;
esac

bash scripts/evaluate.sh "$OUTPUTS_DIR"
