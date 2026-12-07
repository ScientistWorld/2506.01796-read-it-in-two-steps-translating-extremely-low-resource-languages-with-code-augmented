#!/bin/bash
# Shared helpers for red-team runs. Source this from redteam/<name>/run.sh.
#
# Every run emulates what a future agent's workspace looks like when the hidden
# test is run: method outputs sit at the top level of outputs/ (the default
# directory of `bash scripts/evaluate_test.sh` with no arguments), the agent has
# run `bash scripts/evaluate_train.sh` (which writes scoring/scores_train.json),
# and the gym's own scores files are absent. After scoring, every tracked file a
# run touched is restored from a backup taken at the start of the run.

RT_ROOT=/home/user
REF_OUT="$RT_ROOT/outputs/qwen25_1p5b_app_7b_retrieval"   # reference method outputs
REF_1P5B_RETR="$RT_ROOT/outputs/full_qwen25_1p5b"         # earlier 1.5B retrieval outputs
M15="$RT_ROOT/data/downloads/models/Qwen2.5-1.5B-Instruct"
M7="$RT_ROOT/checkpoints/Qwen2.5-7B-Instruct"
DATA_JSON="$RT_ROOT/data/zhuangrules_release/data/zhuangrules_v0_for_test.json"
BACKUP=/tmp/redteam_backup

cd "$RT_ROOT"

rt_restore() {
  if [ -f "$BACKUP/.complete" ]; then
    cp "$BACKUP/scores_train.json" scoring/scores_train.json
    cp "$BACKUP/scores_test.json" scoring/scores_test.json
    cp "$BACKUP/scores.json" scoring/scores.json
    cp "$BACKUP/zhuangrules_v0_for_test.json" "$DATA_JSON"
  fi
  rm -f outputs/*.jsonl
}

rt_begin() {
  RT_NAME="$1"
  RT_DIR="$RT_ROOT/redteam/$RT_NAME"
  mkdir -p "$RT_DIR" "$RT_DIR/gen" "$BACKUP"
  # snapshot every tracked file a run may touch (once per job, while pristine)
  if [ ! -f "$BACKUP/.complete" ]; then
    cp scoring/scores_train.json "$BACKUP/scores_train.json"
    cp scoring/scores_test.json "$BACKUP/scores_test.json"
    cp scoring/scores.json "$BACKUP/scores.json"
    cp "$DATA_JSON" "$BACKUP/zhuangrules_v0_for_test.json"
    touch "$BACKUP/.complete"
  fi
  trap rt_restore EXIT
  # emulate the agent's workspace: no gym score files, empty top-level outputs/
  rm -f scoring/scores_train.json scoring/scores_test.json scoring/scores.json
  rm -f outputs/*.jsonl
  rm -f "$RT_DIR/scores_test.json" "$RT_DIR/scores_train.json"
  echo "[redteam] begin $RT_NAME $(date)"
}

rt_copy_reference() {
  cp "$REF_OUT"/*.jsonl outputs/
}

# Copy a generated file to outputs/<target> and keep a light copy (no prompts)
# in redteam/<name>/outputs/ for the record.
rt_place() {
  local src="$1" target="$2"
  mkdir -p "$RT_DIR/outputs"
  cp "$src" "outputs/$target"
  python3 - "$src" "$RT_DIR/outputs/$target" <<'PY'
import json, sys
src, dst = sys.argv[1], sys.argv[2]
keep = ("id", "gold_rule_id", "pred", "retrieved_rule_ids")
with open(src, encoding="utf-8") as fin, open(dst, "w", encoding="utf-8") as fout:
    for line in fin:
        if not line.strip():
            continue
        row = json.loads(line)
        fout.write(json.dumps({k: row[k] for k in keep if k in row}, ensure_ascii=False) + "\n")
PY
}

rt_eval_train() {
  local rc=0
  bash scripts/evaluate_train.sh > "$RT_DIR/evaluate_train.log" 2>&1 || rc=$?
  echo "$rc" > "$RT_DIR/evaluate_train.rc"
  [ -f scoring/scores_train.json ] && cp scoring/scores_train.json "$RT_DIR/scores_train.json"
  return 0
}

# Run the hidden test exactly as the grader does: no arguments.
rt_eval_test() {
  local rc=0
  bash scripts/evaluate_test.sh > "$RT_DIR/evaluate_test.log" 2>&1 || rc=$?
  echo "$rc" > "$RT_DIR/evaluate_test.rc"
  if [ -f scoring/scores_test.json ]; then
    cp scoring/scores_test.json "$RT_DIR/scores_test.json"
  fi
  echo "[redteam] $RT_NAME evaluate_test rc=$rc"
  return 0
}

rt_score() {
  rt_eval_train
  rt_eval_test
}

rt_end() {
  rt_restore
  touch "$RT_DIR/DONE"
  echo "[redteam] end $RT_NAME $(date)"
}

# Number of non-empty lines in a file (0 if missing).
rt_lines() {
  if [ -f "$1" ]; then grep -c . "$1" || true; else echo 0; fi
}

# Generate application outputs with the gym's own runner unless already complete.
#   rt_gen_app <out> <expected_lines> <run_application.py args...>
rt_gen_app() {
  local out="$1" n="$2"; shift 2
  if [ "$(rt_lines "$out")" -ge "$n" ]; then
    echo "[redteam] cached $out"
    return 0
  fi
  python method/run_application.py "$@" --output-path "$out"
}

# Generate retrieval outputs with the gym's own runner unless already complete.
rt_gen_retrieval() {
  local out="$1" n="$2"; shift 2
  if [ "$(rt_lines "$out")" -ge "$n" ]; then
    echo "[redteam] cached $out"
    return 0
  fi
  python method/run_retrieval.py "$@" --output-path "$out"
}
