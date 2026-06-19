# Reproduction Milestones

**Current: core_claim**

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
