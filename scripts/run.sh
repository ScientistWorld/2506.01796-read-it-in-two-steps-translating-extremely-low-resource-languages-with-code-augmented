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

MODEL_PATH="${MODEL_PATH:-/home/user/checkpoints/Qwen2.5-1.5B-Instruct}" \
LIMIT=8 \
NUM_PARALLEL_SENT=2 \
MAX_NEW_TOKENS=64 \
OUTPUTS_DIR=outputs/smoke_qwen25_1p5b \
bash scripts/method.sh
