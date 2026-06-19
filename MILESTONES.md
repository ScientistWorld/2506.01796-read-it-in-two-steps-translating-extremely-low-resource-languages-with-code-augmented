# Reproduction Milestones

**Current: core_claim_plus**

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

### [2026-06-19 00:00] - core_claim
- The full 608-example ZHUANGRULES rule-application job completed with
  Qwen2.5-1.5B-Instruct.
- Code-form grammar rules improved over both no-rule and text-rule conditions
  in both translation directions:
  - Zhuang-to-Chinese chrF++: no-rule 41.6280, text-rule 44.2061, code-rule 45.6939.
  - Chinese-to-Zhuang chrF++: no-rule 67.5019, text-rule 74.6860, code-rule 76.2680.
- Added a rule-by-rule retrieval runner and method-independent retrieval
  evaluator so the next job can score the paper's retrieval bottleneck directly.

### [2026-06-19 00:00] - core_claim
- The first rule-by-rule retrieval job completed on a 32-example slice with
  Qwen2.5-1.5B-Instruct and wrote retrieval scores for both directions.
- The retrieval pipeline is valid, but the 1.5B model selected nearly all
  rules, so its high recall does not reproduce the paper's low retrieved-rule
  count constraint.
- Downloaded Qwen2.5-7B-Instruct and prepared a 7B retrieval rerun without
  changing the paper's RULE-BY-RULE procedure.

### [2026-06-19 00:00] - core_claim_plus
- Reran rule-by-rule retrieval on the same 32-example slice with
  Qwen2.5-7B-Instruct.
- Code-rule retrieval improved recall over text-rule retrieval in both
  directions: 50.0000 vs 34.3750 for Zhuang-to-Chinese and 56.2500 vs 40.6250
  for Chinese-to-Zhuang.
- Retrieved-rule counts stayed near the paper's intended scale rather than
  selecting the whole grammar book: 7.5938 and 4.4375 rules on average for the
  code-rule retrieval runs.
- The standard score file reports the code-rule retrieval result; text-rule
  retrieval is documented as a diagnostic baseline because its small-slice 7B
  score is too far below the paper's 72B reference for validation.

## Stop Justification
- Stopping at `core_claim_plus`: the environment reproduces the rule-application
  code-rule benefit on the full released test set and the rule-retrieval
  code-rule benefit on a 7B, 32-example slice. Remaining work is scale-up rather
  than a missing core implementation.
