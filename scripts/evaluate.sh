#!/bin/bash
# Standard evaluation entry point (visible train items only).
#
# Self-contained: uses only code in eval/ and never imports method/. Scores
# every top-level outputs/*.jsonl file (see briefing/evaluation.md for the
# file names and row fields) and writes scoring/scores.json.
#
# Usage: bash scripts/evaluate.sh [outputs-dir]

set -u

cd /home/user

mkdir -p scoring

OUTPUTS_DIR="${1:-outputs}"

python eval/train/evaluate_outputs.py \
  --outputs-dir "$OUTPUTS_DIR" \
  --scores-path scoring/scores.json
