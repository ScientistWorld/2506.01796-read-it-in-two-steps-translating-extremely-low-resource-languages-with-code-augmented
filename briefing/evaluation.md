# Evaluation

Evaluation reads method outputs from an outputs directory and writes
`scoring/scores.json`. It does not import from `method/`, so future methods can
be scored as long as they write the same JSONL formats.

Application rows must contain at least `id` and `pred`. Retrieval rows must
contain at least `id` and `retrieved_rule_ids`. The evaluator loads references
and gold grammar-rule ids independently from `data/`; any `gold` or
`gold_rule_id` fields in method outputs are ignored and kept only for
backward-compatible artifact readability.

## Metrics

Translation quality is measured with corpus BLEU and chrF++ averaged by
grammar-rule group. Higher values are better.

Grammar selection is measured with recall, the percentage of examples whose
gold grammar entry appears in the retrieved set. The evaluator also reports the
average number of retrieved rules. Higher recall is better; for a fixed recall,
fewer retrieved rules is better because selecting too many rules weakens the
selection constraint.

## Baselines and Targets

`scoring/reference.json` contains the paper's reported numbers for the
translation-quality settings, grammar-selection settings, and optional
end-to-end settings. `scoring/TARGETS.md` defines the currently claimed score
surface. The reproduced scores may use smaller local models, but should
preserve experiment names when the protocol matches and should document
model-scale deviations.

## Evaluation Protocol

Run:

```bash
bash scripts/evaluate.sh <outputs-dir>
```

The script scans for application files named like
`za2zh_code_rule.jsonl`, retrieval files named like
`retrieval_za2zh_code.jsonl`, and, when present, optional pipeline files named
like `pipeline_za2zh_code.jsonl`. It computes all available metrics and writes
the standard score file. These names are artifact interface labels; future
methods may produce them by any internal procedure that satisfies the required
row fields.
