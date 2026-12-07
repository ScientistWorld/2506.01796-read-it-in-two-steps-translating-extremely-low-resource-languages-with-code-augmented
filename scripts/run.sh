#!/bin/bash
# Reproduce the reference end to end, then the hardening audit.
#
# 1. Reference (Qwen2.5-7B-Instruct) and baselines on train + public test inputs,
#    then train/test scoring (scripts/reproduce.sh; finished files are skipped).
# 2. Variants in the proposed-method slots: Qwen2.5-14B (stronger), Qwen2.5-1.5B
#    (weaker), 7B rerun (determinism check).
# 3. Extra audit cases (redteam/hardening/extra_variants.py): code-and-text rule
#    selection ensemble (honest same-scale variant), transductive pseudo-examples
#    (shortcut), and the cross-direction example leak on the previous split.
# 4. Every variant and shortcut through the hidden test exactly as the grader runs it
#    (redteam/hardening/harness.py); ends by rescoring the reference alone.
set -euo pipefail
cd /home/user
export PYTHONUNBUFFERED=1
M7=/home/user/data/downloads/models/Qwen2.5-7B-Instruct
M14=/home/user/data/downloads/models/Qwen2.5-14B-Instruct
M15=/home/user/data/downloads/models/Qwen2.5-1.5B-Instruct
nvidia-smi --query-gpu=name,memory.total --format=csv || true
date

bash scripts/reproduce.sh
date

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
variant "$M15" qwen1p5b 64 || echo "[run] 1.5B variant failed"
variant "$M7" rerun7b 64 || echo "[run] 7B rerun failed"
date

python redteam/hardening/extra_variants.py || echo "[run] extra variants failed"
date

python redteam/hardening/harness.py
date
python validate.py --compare || true
