#!/bin/bash
# Example job script submitted via the end-of-turn YAML block.
#
# This runs inside the compute container with:
#   - Your workspace mounted at /home/user
#   - GPU(s) available
#   - No internet access
#
# Make sure all data, code, and dependencies are already in the
# workspace or baked into the container before submitting.

set -e

cd /home/user

mkdir -p outputs/qwen25_1p5b_app_7b_retrieval
cp outputs/full_qwen25_1p5b/*_rule.jsonl outputs/qwen25_1p5b_app_7b_retrieval/

MODEL_PATH="${MODEL_PATH:-/home/user/checkpoints/Qwen2.5-7B-Instruct}" \
LIMIT_RETRIEVAL=32 \
RETRIEVAL_BATCH_SIZE=4 \
RETRIEVAL_MAX_NEW_TOKENS=32 \
OUTPUTS_DIR=outputs/qwen25_1p5b_app_7b_retrieval \
bash scripts/retrieval.sh
