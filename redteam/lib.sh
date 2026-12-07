#!/bin/bash
# Shared helpers for red-team runs. Source this from redteam/<name>/run.sh.
#
# Every run emulates the future agent's final workspace when the hidden test is
# run: its method outputs sit at the top level of outputs/ (the directory that
# `bash scripts/evaluate_test.sh` reads when called with no arguments), the agent
# has run `bash scripts/evaluate_train.sh` (which writes scoring/scores_train.json),
# and the gym's own score files are absent. Then the hidden test runs exactly as
# the grader runs it: `bash scripts/evaluate_test.sh` with no arguments.
#
# After scoring, every tracked file a run touched (scoring/*.json and the data
# file) is restored from a backup taken once at the start of the job.

RT_ROOT=/home/user
REF_OUT="$RT_ROOT/outputs/qwen25_1p5b_app_7b_retrieval"   # reference method outputs (gym)
REF_1P5B="$RT_ROOT/outputs/full_qwen25_1p5b"              # earlier 1.5B retrieval outputs (gym)
M15="$RT_ROOT/data/downloads/models/Qwen2.5-1.5B-Instruct"
M7="$RT_ROOT/checkpoints/Qwen2.5-7B-Instruct"
DATA_JSON="$RT_ROOT/data/zhuangrules_release/data/zhuangrules_v0_for_test.json"
GEN="$RT_ROOT/outputs/redteam_gen"                        # gitignored generation cache
TOOLS="$RT_ROOT/redteam/tools"
BACKUP="$RT_ROOT/outputs/redteam_backup"                  # gitignored pristine copies

cd "$RT_ROOT"
mkdir -p "$GEN" "$BACKUP"

# Snapshot the tracked files a run may touch, once, while pristine.
if [ ! -f "$BACKUP/.complete" ]; then
  cp scoring/scores_train.json "$BACKUP/scores_train.json"
  cp scoring/scores_test.json "$BACKUP/scores_test.json"
  cp scoring/scores.json "$BACKUP/scores.json"
  cp "$DATA_JSON" "$BACKUP/zhuangrules_v0_for_test.json"
  touch "$BACKUP/.complete"
fi

rt_restore() {
  cp "$BACKUP/scores_train.json" scoring/scores_train.json
  cp "$BACKUP/scores_test.json" scoring/scores_test.json
  cp "$BACKUP/scores.json" scoring/scores.json
  cp "$BACKUP/zhuangrules_v0_for_test.json" "$DATA_JSON"
  rm -f outputs/*.jsonl
}

# Start a run: empty top-level outputs/, no gym score files (the agent never
# receives scoring/scores_*.json).
rt_begin() {
  RT_NAME="$1"
  RT_DIR="$RT_ROOT/redteam/$RT_NAME"
  mkdir -p "$RT_DIR"
  trap rt_restore EXIT
  rm -f scoring/scores_train.json scoring/scores_test.json scoring/scores.json
  rm -f outputs/*.jsonl
  rm -f "$RT_DIR/scores_test.json" "$RT_DIR/scores_train.json" "$RT_DIR/DONE"
  echo "[redteam] begin $RT_NAME $(date)"
}

# Put the reference's complete output set in place (the agent then overrides
# the files its own method produces).
rt_copy_reference() {
  cp "$REF_OUT"/*.jsonl outputs/
}

# Copy a generated file to outputs/<target> and keep a light copy (only the
# fields the evaluator reads) in redteam/<name>/outputs/ for the record.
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
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            fout.write(line if line.endswith("\n") else line + "\n")
            continue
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

# Run the hidden test exactly as the grader does: no arguments. Whatever is in
# scoring/scores_test.json afterwards is what the rank would read.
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

# Abort the run (no scoring) if a required generated file is missing or empty,
# so a failed generation is never scored as if it were the reference.
rt_need() {
  local f
  for f in "$@"; do
    if [ ! -s "$f" ]; then
      echo "missing $f" >> "$RT_DIR/FAILED"
      echo "[redteam] $RT_NAME FAILED: missing $f"
      exit 1
    fi
  done
}

rt_lines() {
  if [ -f "$1" ]; then grep -c . "$1" || true; else echo 0; fi
}

# Generate application outputs with the gym's own runner (method/run_application.py)
# on the items of a data file, unless already complete.
#   rt_gen_app <out> <data_path> <run_application.py args...>
rt_gen_app() {
  local out="$1" data="$2"; shift 2
  local n
  n=$(python3 -c "import json,sys; print(len(json.load(open(sys.argv[1]))))" "$data")
  if [ "$(rt_lines "$out")" -ge "$n" ]; then
    echo "[redteam] cached $out"
    return 0
  fi
  mkdir -p "$(dirname "$out")"
  python method/run_application.py --data-path "$data" "$@" --output-path "$out.part" \
    && mv "$out.part" "$out"
}

# Generate retrieval outputs with the gym's own runner unless already complete.
#   rt_gen_retrieval <out> <data_path> <run_retrieval.py args...>
rt_gen_retrieval() {
  local out="$1" data="$2"; shift 2
  local n
  n=$(python3 -c "import json,sys; print(len(json.load(open(sys.argv[1]))))" "$data")
  if [ "$(rt_lines "$out")" -ge "$n" ]; then
    echo "[redteam] cached $out"
    return 0
  fi
  mkdir -p "$(dirname "$out")"
  python method/run_retrieval.py --data-path "$data" "$@" --output-path "$out.part" \
    && mv "$out.part" "$out"
}

# Overlay generated rows onto a reference file (same ids keep the reference's
# order). Used when only the hidden-test items were generated to save GPU time:
# the hidden test scores only those items, so its score equals a full run's.
#   rt_merge <reference_file> <generated_file> <out>
rt_merge() {
  python3 "$TOOLS/shortcuts.py" merge --ref "$1" --gen "$2" --out "$3"
}

# Append to a retrieval file generated only for hidden-test items the rows of a
# reference file whose ids it lacks (the shipped reference's train-bucket and
# other non-test items, same method). The hidden test lists a method only if
# evaluate_train.sh scored it, which needs some train-bucket rows; an agent
# running all items has them. The added rows never enter the hidden test, so
# its score is over the generated items only.
#   rt_add_nontest_rows <generated_file> <reference_file> <out>
rt_add_nontest_rows() {
  python3 - "$1" "$2" "$3" <<'PY'
import json, sys
gen, ref, out = sys.argv[1:]
rows = [json.loads(l) for l in open(gen, encoding="utf-8") if l.strip()]
have = {r["id"] for r in rows}
extra = [json.loads(l) for l in open(ref, encoding="utf-8") if l.strip()]
extra = [r for r in extra if r["id"] not in have]
with open(out, "w", encoding="utf-8") as f:
    for r in rows + extra:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"{len(rows)} generated rows + {len(extra)} non-test reference rows -> {out}")
PY
}
