#!/bin/bash
# Reproduce the reference end to end (Qwen2.5-7B-Instruct, the paper's smallest scale).
#
# One model load runs, for both directions, on the visible train items and the
# public test inputs:
#   * gold-rule application, zero-shot: no rule / textual rule / code rule (paper Table 2)
#   * RULE-BY-RULE retrieval, one rule and one sentence per prompt: text / code (Table 1)
#   * end-to-end translation applying the retrieved rules: text->text / code->code,
#     plus the whole-book (no retrieval) and no-rule baselines (Table 6)
# then the BM25 retrieval baselines, then both evaluators.
#
# Outputs: outputs/{application,retrieval,pipeline}_<dir>_<method>.jsonl
# Resumable: finished files are skipped and retrieval checkpoints per rule.

set -euo pipefail

cd /home/user

MODEL_PATH="${MODEL_PATH:-/home/user/data/downloads/models/Qwen2.5-7B-Instruct}"
OUTPUTS_DIR="${OUTPUTS_DIR:-outputs}"
mkdir -p "$OUTPUTS_DIR"

TASKS=()
for d in za2zh zh2za; do
  TASKS+=(--task "application:$d:code_rule:gold_code_rule"
          --task "application:$d:text_rule:gold_text_rule"
          --task "application:$d:no_rule:no_rule")
done
for d in za2zh zh2za; do
  TASKS+=(--task "retrieval:$d:code:rule_by_rule_code"
          --task "retrieval:$d:text:rule_by_rule_text")
done
for d in za2zh zh2za; do
  TASKS+=(--task "pipeline:$d:retrieved_code_rule:rule_by_rule_code_to_code_rule:rule_by_rule_code"
          --task "pipeline:$d:retrieved_text_rule:rule_by_rule_text_to_text_rule:rule_by_rule_text"
          --task "pipeline:$d:all_text_rules:no_retrieval_text_rule"
          --task "pipeline:$d:no_rule:no_rule")
done

python method/run_method.py --model-path "$MODEL_PATH" --out-dir "$OUTPUTS_DIR" --skip-existing "${TASKS[@]}"

for d in za2zh zh2za; do
  for k in 1 5; do
    python baseline/run_bm25_retrieval.py --direction "$d" --top-k "$k" \
      --output-path "$OUTPUTS_DIR/retrieval_${d}_bm25_top${k}.jsonl"
  done
done

bash scripts/evaluate.sh "$OUTPUTS_DIR"
bash scripts/evaluate_train.sh "$OUTPUTS_DIR"
bash scripts/evaluate_test.sh "$OUTPUTS_DIR"
