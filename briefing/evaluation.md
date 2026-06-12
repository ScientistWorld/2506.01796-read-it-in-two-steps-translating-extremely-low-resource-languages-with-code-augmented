# Evaluation
# Evaluation

Evaluation reads JSONL output files from an outputs directory. Each line must
contain `id`, `query`, `gold`, `pred`, `prompt`, `condition`, and `direction`.
`scripts/evaluate.sh` calls `eval/evaluate_outputs.py` and writes
`scoring/scores.json`.

Translation experiments use corpus BLEU and chrF++ averaged by grammar rule, as
in the paper's released evaluator. The current implemented evaluator supports:

- `rule_application_za2zh`
- `rule_application_zh2za`

The paper's reported reference values in `scoring/reference.json` also include
rule retrieval recall and average retrieved rule count from Table 1. Retrieval
output evaluation remains the next expansion after the smoke job.
How success is measured. Describe only the metrics, targets, and evaluation procedure — do NOT describe the paper's method or how they achieved these results. Think of this as a general evaluation protocal for other scientists trying to solve the same problem, where they should not see this paper's solution.

## Metrics

<!-- What metrics are used? How are they computed? What does higher/lower mean? -->

## Baselines and Targets

<!-- What performance levels exist as reference points? Include the paper's reported numbers as targets, and any standard baselines. A scientist agent should know what "good" looks like. -->

## Evaluation Protocol

<!-- How should evaluation be run? What data split, what conditions? Any important details about how to compare fairly (e.g., fixed seeds, specific test sets, averaging over runs). -->
