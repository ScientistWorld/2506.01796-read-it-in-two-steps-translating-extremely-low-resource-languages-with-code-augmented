#!/bin/bash
set -e

cd /home/user

OUTPUTS_DIR="${OUTPUTS_DIR:-outputs/qwen25_1p5b_app_7b_retrieval}"

bash scripts/evaluate.sh "$OUTPUTS_DIR"
python validate.py --compare
