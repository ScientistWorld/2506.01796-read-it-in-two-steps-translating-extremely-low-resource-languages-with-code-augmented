# Reproduction Milestones

**Current: core_claim_plus**

## Progress Log

### [2026-06-19 22:45] - core_claim
- Implemented and ran the paper's prompt-based rule application with no-rule,
  textual-rule, and code-rule conditions on released ZHUANGRULES examples.
- Implemented and ran RULE-BY-RULE retrieval with text and code rules.
- Added the missing end-to-end retrieved-rule application pipeline for the
  paper's Table 6 setting and prepared a job to regenerate those scores.

### [2026-06-19 22:52] - core_claim
- Audited the continued workspace against the current files and outputs.
- Confirmed `scoring/scores.json` contains the validated core application and
  retrieval experiments, including benefit metrics and retrieval constraints.
- Aligned `scoring/TARGETS.md`, `scoring/EXPERIMENTS.md`, `PROGRESS.md`, and
  `CHECKLIST.md` with the current scored surface; the end-to-end pipeline is
  implemented but remains an optional unscored extension.

### [2026-06-19 23:08] - core_claim_plus
- Re-audited the implementation, evaluator, scripts, and documentation from the
  current worktree.
- Restored `core_claim_plus`: code-format grammar rules improve translation in
  both directions, and code-format rule-by-rule retrieval improves recall in
  both directions while reporting retrieved-rule count as a constraint.
- Made optional end-to-end pipeline execution opt-in so default reproduction
  scripts regenerate the current validated score surface.

### [2026-06-19 23:32] - core_claim_plus
- Hardened evaluation so labels are loaded from `data/`, not from method
  output artifacts.
- Prepared a GPU job to run the implemented end-to-end retrieved-rule
  translation pipeline and regenerate train/test scores. Milestone remains
  `core_claim_plus` until those job results are available.

### [2026-06-19 23:37] - core_claim_plus
- Completed final verification of folder structure, scoring, train/test
  wiring, method-agnostic documentation, and download URL reachability.
- Kept `core_claim_plus`: the scored surface covers rule application and rule
  retrieval in both directions; the optional end-to-end pipeline remains
  implemented but unscored.

### [2026-06-19 23:40] - core_claim_plus
- Added `exact_match` and `selection_f1` to the main evaluator so
  `scoring/scores.json` matches the metric contract already used by the
  train/test evaluators.
- Prepared a GPU validation job to run the implemented retrieved-rule
  application pipeline from existing retrieval artifacts, then regenerate all
  score files inside the reproducible container.

### [2026-06-19 23:55] - core_claim_plus
- Completed final verification of method/problem separation, scoring
  coefficients, train/test wiring, download portability, and root cleanliness.
- Backfilled the newly declared auxiliary metrics into `scoring/scores.json`
  from existing method artifacts and confirmed `python validate.py --compare`
  passes.
- Kept `core_claim_plus`: the gym validates rule application and rule
  retrieval in both directions; optional end-to-end pipeline scoring remains a
  documented extension.

### [2026-12-07] - core_claim_plus (hardening)
- Rebuilt the hidden test: rule-level split, test answers only in `eval/test/`, opaque
  ids, every test rule in one direction only; fixed-item evaluator with worst values for
  missing or failed outputs.
- Reference restored to the paper's settings: Qwen2.5-7B for every step, zero-shot
  gold-rule application, RULE-BY-RULE retrieval one rule and one sentence per prompt on
  every hidden item; end-to-end pipeline (Table 6) now scored.
- Code > text > no rule holds in both directions for application, retrieval recall and
  end-to-end translation. Audit, shortcut scores and remaining limits: `HARDENING.md`.
