#!/bin/bash
set -e

cd /home/user

OUTPUTS_DIR="${OUTPUTS_DIR:-outputs/qwen25_1p5b_app_7b_retrieval}"

if [ ! -s "$OUTPUTS_DIR/za2zh_code_rule.jsonl" ]; then
  LIMIT="${LIMIT_APP:-64}" OUTPUTS_DIR="$OUTPUTS_DIR" bash scripts/method.sh
fi

if [ ! -s "$OUTPUTS_DIR/retrieval_za2zh_text.jsonl" ] || \
   [ ! -s "$OUTPUTS_DIR/retrieval_za2zh_code.jsonl" ] || \
   [ ! -s "$OUTPUTS_DIR/retrieval_zh2za_text.jsonl" ] || \
   [ ! -s "$OUTPUTS_DIR/retrieval_zh2za_code.jsonl" ]; then
  MODEL_PATH="${RETRIEVAL_MODEL_PATH:-/home/user/checkpoints/Qwen2.5-7B-Instruct}" \
    LIMIT_RETRIEVAL="${LIMIT_RETRIEVAL:-32}" \
    OUTPUTS_DIR="$OUTPUTS_DIR" \
    bash scripts/retrieval.sh
fi

LIMIT=0 OUTPUTS_DIR="$OUTPUTS_DIR" bash scripts/baseline.sh bm25
if [ "${RUN_PIPELINE:-0}" = "1" ]; then
  LIMIT="${PIPELINE_LIMIT:-32}" OUTPUTS_DIR="$OUTPUTS_DIR" bash scripts/pipeline.sh
fi
bash scripts/evaluate.sh "$OUTPUTS_DIR"
python validate.py --compare
