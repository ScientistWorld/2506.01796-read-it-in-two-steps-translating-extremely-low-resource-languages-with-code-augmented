# Verification Report

## Initial Assessment

The workspace claimed `core_claim_plus` and contained a working implementation
of the paper's prompt-based ZHUANGRULES rule application and rule retrieval
experiments. The claim is justified by existing `scores.json` results showing
code-format rule application improvements in both translation directions and
code-format retrieval recall improvements in both retrieval directions.

The optional end-to-end retrieved-rule pipeline is implemented, but no
`pipeline_*.jsonl` artifacts are present in the current scored output
directory, so it is correctly treated as unclaimed optional work.

## Issues Found

- **Minor:** Method-agnostic documentation still described `gold` and
  `gold_rule_id` as required method output fields, even though the evaluator
  now loads references and gold rule ids from `data/`. That wording could
  encourage future methods to emit labels they should not need.
- **Minor:** Generated `__pycache__` directories and a temporary URL list were
  left from local verification commands.

## Fixes Applied

- Updated `briefing/evaluation.md` and `scoring/CONSTRAINTS.md` so the reusable
  output contract requires only `id` plus `pred` for translation and `id` plus
  `retrieved_rule_ids` for retrieval. The docs now state that method-supplied
  labels are ignored.
- Removed generated Python cache directories under repo code paths and the
  temporary URL list.
- Verified all URLs in `scripts/download.sh` with `curl -I -L --max-time 15`;
  all returned HTTP 200.
- Ran `python validate.py --compare`; scoring and train/test structure checks
  passed.

## Final Judgment

The workspace is ready as a research gym for the claimed score surface. The
problem/evaluation docs are method-agnostic, `eval/` does not import from
`method/`, download instructions are portable, and the scoring captures both
translation benefit metrics and retrieval breadth constraints.

- Milestone: core_claim_plus
- Ready for gym use: yes
- Confidence: high
- Key limitation: end-to-end retrieved-rule translation is implemented but not
  included in the current scored surface because no pipeline artifacts were
  generated.
