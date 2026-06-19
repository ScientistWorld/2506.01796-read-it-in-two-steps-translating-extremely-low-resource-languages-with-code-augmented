# Reproduction Milestones

**Current: core_claim_plus**

## Progress Log

### [2026-06-19 00:00] - none
- Started from a partially initialized ZHUANGRULES reproduction workspace.
- Identified the paper's central claim: code-format grammar rules improve both rule retrieval and rule application for extremely low-resource translation.

### [2026-06-19 00:00] - method_runs
- The released ZHUANGRULES data and upstream prompt builders are wired into local wrappers.
- Rule-application prompts run end-to-end with a local Qwen2.5 model and write reusable JSONL outputs.

### [2026-06-19 00:00] - core_claim
- Full released ZHUANGRULES rule-application evaluation with Qwen2.5-1.5B shows code rules outperform both no-rule and textual-rule conditions in both directions.
- Evaluation writes `scoring/scores.json` from generated outputs rather than paper constants.

### [2026-06-19 00:00] - core_claim_plus
- Added and ran the paper's RULE-BY-RULE retrieval procedure on a 32-example slice with Qwen2.5-7B.
- Code-rule retrieval improves recall over text-rule retrieval in both translation directions while keeping retrieved-rule counts near the paper's scale.

### [2026-06-19 22:35] - core_claim_plus
- Regenerated `scoring/scores.json` in CPU job `55a679a1-205` after adding text-rule retrieval scoring.
- `python validate.py --compare` passed inside the packaged container.
