# Train/Test Evaluation Design Notes

> **Superseded (iteration 11 hardening).** This file describes an earlier state of the gym
> (Qwen2.5-1.5B translation, 32-item retrieval slice, `data/zhuangrules_release`). The current
> gym, its split, evaluator, reference settings and audit are described in `HARDENING.md`,
> `briefing/` and `scoring/`.

## Checks Performed

- Reviewed `scripts/evaluate_train.sh` and `scripts/evaluate_test.sh` side by side. The train script calls `eval/train/` and writes `scoring/scores_train.json`; the test script calls `eval/test/` and writes `scoring/scores_test.json`.
- Checked for hardcoded method defaults. Both slice evaluators scan output JSONL artifacts and preserve unknown condition names rather than forcing a fixed method name.
- Checked for train/test cross-imports. The slice evaluators are duplicated and do not import each other.
- Checked for paper-agreement metrics. No metric rewards matching a published paper value; metrics measure retrieval quality or translation quality directly.
- Checked that `scoring/scores_train.json` and `scoring/scores_test.json` are absent.
- Ran `bash -n` on both train/test evaluation shell scripts.

## Changes Made

- Fixed a split-leak risk: the visible train evaluator no longer exposes the exact complement of the held-out test split. Train now uses a train-only deterministic selector. Test uses a separate hidden selector and explicitly excludes train-selected items.
- Added `exact_match` to rule-application and end-to-end translation scoring. BLEU and chrF++ can reward partial string overlap; exact match adds a stricter correctness angle for short controlled examples.
- Added `selection_f1` to rule-retrieval scoring. This directly penalizes returning broad lists of irrelevant grammar rules while still rewarding inclusion of the gold rule.
- Strengthened the retrieval constraint by increasing the `avg_retrieved_rules` penalty coefficient from `-0.2` to `-0.8`. A method that returns most or all rules should no longer get a strong score from recall alone.
- Added required metric descriptions in `scoring/reference.json` for every nonzero-coefficient metric.
- Made hidden test scoring robust when `scoring/scores_train.json` is unavailable. If train scores exist, test validates that it scored the same method set; otherwise it scores every matching output artifact.

## Runtime Concerns for Next Iteration

- The new deterministic split should be executed once on real artifacts to confirm each experiment retains enough examples after train/test filtering. Static design expects roughly comparable slice sizes, but counts were not computed in this editing-only pass.
- `exact_match` may be sparse for free-form model outputs, especially Zhuang generation. It is intentionally a secondary metric with lower coefficient; watch for complete saturation at 0 or 100 when runner scores are available.
- The retrieval evaluator deduplicates returned rule IDs before counting. This closes duplicate-list gaming, but the runner should confirm current method outputs still parse as lists under `retrieved_rule_ids` or `predicted_rule_ids`.
- Test scoring can mirror the train-scored method set only when `scores_train.json` is available. Final held-out runs without that file will still score all artifacts, which is more robust but gives up that extra consistency check.
