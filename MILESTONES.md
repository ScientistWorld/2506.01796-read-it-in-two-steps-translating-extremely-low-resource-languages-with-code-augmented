# Reproduction Milestones

**Current: method_runs**

<!-- Milestone levels (update "Current" above as you progress):
  none             — just started, no meaningful progress yet
  method_runs      — the paper's method executes end-to-end without errors
  core_claim       — minimum experiment supports the paper's central claim
  core_claim_plus  — core claim reproduced on additional settings
  secondary_claims — secondary results or contributions reproduced
  majority         — more than half of reported results reproduced
  near_complete    — most results reproduced, only minor gaps remain
  full             — all reported results reproduced
-->

## Progress Log

### [2026-06-12 04:42] - none
- Read the paper and identified ZHUANGRULES, code-form grammar rules,
  rule-by-rule retrieval, and rule application as the core components.
- Cloned the authors' released repository and extracted the released dataset.
- Added wrappers, scripts, and scoring references for an initial smoke job.

### [2026-06-12 04:59] - method_runs
- The authors' rule-application prompt builders ran end-to-end through a local
  causal LM on both Zhuang-to-Chinese and Chinese-to-Zhuang examples.
- The smoke job produced method outputs and `scoring/scores.json` for no-rule,
  text-rule, and code-rule conditions.
- On the 8-example smoke slice, code-form rules outperformed the no-rule and
  text-rule conditions in both directions, so the next job expands the same
  procedure to the full released rule-application test set.

## Stop Justification
- Not stopped; full rule-application evaluation is being submitted next.
