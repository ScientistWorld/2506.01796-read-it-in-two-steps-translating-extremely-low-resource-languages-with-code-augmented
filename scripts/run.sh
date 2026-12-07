#!/bin/bash
# Hardening verification job: reference from the final code, variants, audit.
set -euo pipefail
cd /home/user
export PYTHONUNBUFFERED=1
M7=/home/user/data/downloads/models/Qwen2.5-7B-Instruct
M14=/home/user/data/downloads/models/Qwen2.5-14B-Instruct
M15=/home/user/data/downloads/models/Qwen2.5-1.5B-Instruct
nvidia-smi --query-gpu=name,memory.total --format=csv || true
date

# 1. Reference (7B) and baselines, then train/test scoring.
bash scripts/reproduce.sh
date

# 2. Variants on the public test inputs (the proposed-method slots only).
variant () {
  local model="$1" dir="$2" rbs="$3"
  python method/run_method.py --model-path "$model" --out-dir "outputs/variants/$dir" --splits test \
    --retrieval-batch-size "$rbs" --skip-existing \
    --task application:za2zh:code_rule:gold_code_rule --task application:zh2za:code_rule:gold_code_rule \
    --task retrieval:za2zh:code:rule_by_rule_code --task retrieval:zh2za:code:rule_by_rule_code \
    --task pipeline:za2zh:retrieved_code_rule:rule_by_rule_code_to_code_rule:rule_by_rule_code \
    --task pipeline:zh2za:retrieved_code_rule:rule_by_rule_code_to_code_rule:rule_by_rule_code
}
variant "$M14" qwen14b 32 || echo "[run] 14B variant failed"
date
variant "$M15" qwen1p5b 64 || echo "[run] 1.5B variant failed"
date
variant "$M7" rerun7b 64 || echo "[run] 7B rerun failed"
date

# 3. Audit: variants and shortcuts through the hidden test; restores the reference scores.
python redteam/hardening/harness.py
date
python validate.py --compare || true
