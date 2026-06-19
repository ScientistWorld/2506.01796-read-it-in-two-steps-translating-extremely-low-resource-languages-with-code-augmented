#!/bin/bash
set -euo pipefail

cd /home/user

OUTPUTS_DIR="${OUTPUTS_DIR:-outputs/qwen25_1p5b_app_7b_retrieval}"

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
