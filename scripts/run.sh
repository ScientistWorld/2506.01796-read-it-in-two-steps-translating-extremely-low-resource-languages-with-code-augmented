#!/bin/bash
set -euo pipefail

cd /home/user

OUTPUTS_DIR="${OUTPUTS_DIR:-outputs/qwen25_1p5b_app_7b_retrieval}"
MODEL_PATH="${MODEL_PATH:-/home/user/data/downloads/models/Qwen2.5-1.5B-Instruct}"
LIMIT="${LIMIT:-32}"
export OUTPUTS_DIR MODEL_PATH LIMIT

if [ ! -d "$MODEL_PATH" ]; then
  echo "Missing local model directory: $MODEL_PATH" >&2
  echo "Run scripts/download.sh on an internet-enabled node before submitting." >&2
  exit 2
fi

for direction in za2zh zh2za; do
  for condition in text code; do
    retrieval_path="$OUTPUTS_DIR/retrieval_${direction}_${condition}.jsonl"
    if [ ! -s "$retrieval_path" ]; then
      echo "Missing retrieval artifact for pipeline job: $retrieval_path" >&2
      exit 2
    fi
  done
done

bash scripts/pipeline.sh

bash scripts/evaluate_train.sh "$OUTPUTS_DIR"
bash scripts/evaluate_test.sh "$OUTPUTS_DIR"

python - <<'PY'
import json
from pathlib import Path

train = json.loads(Path("scoring/scores_train.json").read_text(encoding="utf-8"))
test = json.loads(Path("scoring/scores_test.json").read_text(encoding="utf-8"))

train_pairs = {
    (exp, method)
    for exp, data in train.get("experiments", {}).items()
    for method in data.get("results", {})
}
test_pairs = {
    (exp, method)
    for exp, data in test.get("experiments", {}).items()
    for method in data.get("results", {})
}
if train_pairs != test_pairs:
    missing_test = sorted(train_pairs - test_pairs)
    missing_train = sorted(test_pairs - train_pairs)
    raise SystemExit(
        "train/test method coverage mismatch\n"
        f"missing from test: {missing_test}\n"
        f"missing from train: {missing_train}"
    )

print(f"Scored {len(train_pairs)} experiment/method pairs on train and test.")
PY
