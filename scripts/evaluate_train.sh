#!/bin/bash
# Score every method in outputs/ on the visible train items.
#
# Same interface as the hidden test: top-level outputs/*.jsonl files named
# application_<dir>_<method>.jsonl, retrieval_<dir>_<method>.jsonl and
# pipeline_<dir>_<method>.jsonl. Writes scoring/scores_train.json.

set -u

cd /home/user

mkdir -p scoring
rm -f scoring/scores_train.json

OUTPUTS_DIR="${1:-outputs}"

python eval/train/evaluate_outputs.py \
  --outputs-dir "$OUTPUTS_DIR" \
  --scores-path scoring/scores_train.json
