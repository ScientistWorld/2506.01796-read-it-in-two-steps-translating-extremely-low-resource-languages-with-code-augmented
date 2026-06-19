#!/bin/bash
# Run the paper's end-to-end pipeline: apply rules selected by retrieval.

set -e

cd /home/user

MODEL_PATH="${MODEL_PATH:-/home/user/data/downloads/models/Qwen2.5-1.5B-Instruct}"
LIMIT="${LIMIT:-32}"
MAX_NEW_TOKENS="${MAX_NEW_TOKENS:-96}"
OUTPUTS_DIR="${OUTPUTS_DIR:-outputs}"

mkdir -p "$OUTPUTS_DIR"

for direction in za2zh zh2za; do
  for condition in text code; do
    retrieval_path="$OUTPUTS_DIR/retrieval_${direction}_${condition}.jsonl"
    if [ ! -s "$retrieval_path" ]; then
      echo "Missing retrieval file: $retrieval_path" >&2
      exit 2
    fi
    python method/run_application.py \
      --model-path "$MODEL_PATH" \
      --direction "$direction" \
      --condition "retrieved_${condition}_rule" \
      --retrieval-path "$retrieval_path" \
      --num-parallel-sent 0 \
      --limit "$LIMIT" \
      --max-new-tokens "$MAX_NEW_TOKENS" \
      --output-path "$OUTPUTS_DIR/pipeline_${direction}_${condition}.jsonl"
  done
done

bash scripts/evaluate.sh "$OUTPUTS_DIR"
