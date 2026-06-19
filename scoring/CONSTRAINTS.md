# Scientist Constraints

## Model

Use the same local base model family and scale as the submitted run for direct
comparisons. The current scored application experiments use
`Qwen2.5-1.5B-Instruct`; the current scored retrieval experiments use
`Qwen2.5-7B-Instruct`, matching the smallest model scale reported by the
paper. Switching to a larger model is a resource-scale improvement, not a
method improvement, and should be reported as a separate experiment rather than
as a replacement score.

## Data

Use only the released ZHUANGRULES data under `data/zhuangrules_release/data/`
for the scored application and retrieval experiments. Do not add external
Zhuang-Chinese examples, scrape additional grammar material, or use the test
targets as training data.

## Evaluation

Keep the JSONL output interfaces fixed. Application rows must include `id` and
`pred`; retrieval rows must include `id` and `retrieved_rule_ids`. Extra fields
such as `query`, `condition`, `direction`, `gold`, or `gold_rule_id` may be
present for readability, but the evaluator ignores method-supplied labels and
loads references from `data/`. Scores must be produced by
`scripts/evaluate.sh` without importing from `method/`. Do not edit the
evaluator to special-case a method's outputs.

## Prompt Budget

The retrieval experiments report `avg_retrieved_rules` as a constraint metric.
A submission may improve retrieval recall, but it should not do so by selecting
the whole grammar book for every query. Materially longer prompts or larger
retrieved rule sets should be reported and justified as a separate setting.

## Compliance Checklist

- [ ] Uses the released ZHUANGRULES test examples for the scored application
      experiments
- [ ] Does not train on, retrieve from, or otherwise expose test targets beyond
      the provided per-example evaluation fields
- [ ] Uses the same model scale for direct score comparisons, or creates a new
      experiment name for larger-model runs
- [ ] Writes method outputs in the documented JSONL format
- [ ] Runs `bash scripts/evaluate.sh <outputs-dir>` to produce
      `scoring/scores.json`
- [ ] Reports retrieved-rule count rather than hiding broad, low-precision
      retrieval
