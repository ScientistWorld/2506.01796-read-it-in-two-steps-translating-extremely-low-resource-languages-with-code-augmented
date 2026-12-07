#!/bin/bash
set -euo pipefail

cd /home/user

OUTPUTS_DIR="${OUTPUTS_DIR:-outputs/qwen25_1p5b_app_7b_retrieval}"
MODEL_PATH="${MODEL_PATH:-/home/user/data/downloads/models/Qwen2.5-1.5B-Instruct}"
LIMIT="${LIMIT:-32}"
export OUTPUTS_DIR MODEL_PATH LIMIT

for required in \
  "$MODEL_PATH/config.json" \
  "$OUTPUTS_DIR/za2zh_no_rule.jsonl" \
  "$OUTPUTS_DIR/za2zh_text_rule.jsonl" \
  "$OUTPUTS_DIR/za2zh_code_rule.jsonl" \
  "$OUTPUTS_DIR/zh2za_no_rule.jsonl" \
  "$OUTPUTS_DIR/zh2za_text_rule.jsonl" \
  "$OUTPUTS_DIR/zh2za_code_rule.jsonl" \
  "$OUTPUTS_DIR/retrieval_za2zh_text.jsonl" \
  "$OUTPUTS_DIR/retrieval_za2zh_code.jsonl" \
  "$OUTPUTS_DIR/retrieval_zh2za_text.jsonl" \
  "$OUTPUTS_DIR/retrieval_zh2za_code.jsonl"; do
  if [ ! -s "$required" ]; then
    echo "Missing required scored artifact: $required" >&2
    exit 2
  fi
done

bash scripts/pipeline.sh
bash scripts/evaluate.sh "$OUTPUTS_DIR"
bash scripts/evaluate_train.sh "$OUTPUTS_DIR"
bash scripts/evaluate_test.sh "$OUTPUTS_DIR"
python validate.py --compare
