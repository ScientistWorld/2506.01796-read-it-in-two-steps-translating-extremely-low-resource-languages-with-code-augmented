#!/bin/bash
# Run the paper's proposed method only (code rules for retrieval and application).
#   bash scripts/method.sh            # writes the proposed-method files in outputs/
set -euo pipefail
cd /home/user
MODEL_PATH="${MODEL_PATH:-/home/user/data/downloads/models/Qwen2.5-7B-Instruct}"
OUTPUTS_DIR="${OUTPUTS_DIR:-outputs}"
TASKS=()
for d in za2zh zh2za; do
  TASKS+=(--task "application:$d:code_rule:gold_code_rule"
          --task "retrieval:$d:code:rule_by_rule_code"
          --task "pipeline:$d:retrieved_code_rule:rule_by_rule_code_to_code_rule:rule_by_rule_code")
done
python method/run_method.py --model-path "$MODEL_PATH" --out-dir "$OUTPUTS_DIR" --skip-existing "${TASKS[@]}"
bash scripts/evaluate_train.sh "$OUTPUTS_DIR"
