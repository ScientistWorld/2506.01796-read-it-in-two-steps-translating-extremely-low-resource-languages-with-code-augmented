#!/bin/bash
# Run the paper's baselines.
#   bash scripts/baseline.sh llm    # no-rule / textual-rule application, textual-rule retrieval,
#                                   # text->text, whole-book and no-rule end-to-end (Qwen2.5-7B)
#   bash scripts/baseline.sh bm25   # BM25 top-1 / top-5 retrieval (CPU)
set -euo pipefail
cd /home/user
WHICH="${1:-bm25}"
MODEL_PATH="${MODEL_PATH:-/home/user/data/downloads/models/Qwen2.5-7B-Instruct}"
OUTPUTS_DIR="${OUTPUTS_DIR:-outputs}"
mkdir -p "$OUTPUTS_DIR"
case "$WHICH" in
  llm)
    TASKS=()
    for d in za2zh zh2za; do
      TASKS+=(--task "application:$d:text_rule:gold_text_rule"
              --task "application:$d:no_rule:no_rule"
              --task "retrieval:$d:text:rule_by_rule_text"
              --task "pipeline:$d:retrieved_text_rule:rule_by_rule_text_to_text_rule:rule_by_rule_text"
              --task "pipeline:$d:all_text_rules:no_retrieval_text_rule"
              --task "pipeline:$d:no_rule:no_rule")
    done
    python method/run_method.py --model-path "$MODEL_PATH" --out-dir "$OUTPUTS_DIR" --skip-existing "${TASKS[@]}"
    ;;
  bm25)
    for d in za2zh zh2za; do
      for k in 1 5; do
        python baseline/run_bm25_retrieval.py --direction "$d" --top-k "$k" \
          --output-path "$OUTPUTS_DIR/retrieval_${d}_bm25_top${k}.jsonl"
      done
    done
    ;;
  *) echo "usage: baseline.sh llm|bm25" >&2; exit 2 ;;
esac
bash scripts/evaluate_train.sh "$OUTPUTS_DIR"
