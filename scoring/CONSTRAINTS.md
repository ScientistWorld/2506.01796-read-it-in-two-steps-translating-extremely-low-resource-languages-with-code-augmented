# Scientist Constraints

## Model

Use the same local base model family and scale as the submitted run unless a
new experiment name explicitly documents a scale change. The current benchmark
uses `Qwen2.5-1.5B-Instruct` from `checkpoints/Qwen2.5-1.5B-Instruct`.
Switching to a larger model is a resource-scale improvement, not a method
improvement, and should be reported as a separate experiment rather than as a
replacement score.

## Data

Use only the released ZHUANGRULES test data under
`data/zhuangrules_release/data/zhuangrules_v0_for_test.json` for the two
application experiments. Do not add external Zhuang-Chinese examples, scrape
additional grammar material, or use the test targets as retrieval/training
data.

## Evaluation

Keep the JSONL output interface fixed: each line must include `id`, `query`,
`gold`, `pred`, `condition`, and `direction`. Scores must be produced by
`scripts/evaluate.sh` without importing from `method/`. Do not edit the
evaluator to special-case a method's outputs.

## Prompt Budget

The reproduced scores include `avg_prompt_tokens`. A submission may improve
translation quality, but it should not do so by stuffing the entire benchmark,
external corpora, or unrelated examples into every prompt. Materially longer
prompts should be reported and justified as a separate setting.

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
- [ ] Reports prompt length rather than hiding prompt growth
