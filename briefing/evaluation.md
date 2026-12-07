# Evaluation

The evaluators read method outputs only; they never import `method/` and never
read any label, score or flag a method writes.

## Output files

Write JSONL files at the top level of `outputs/`:

| file | experiment | required row fields |
|---|---|---|
| `application_<dir>_<method>.jsonl` | `rule_application_<dir>` | `id`, `pred` (translation string) |
| `retrieval_<dir>_<method>.jsonl` | `rule_retrieval_<dir>` | `id`, `retrieved_rule_ids` (list of rule ids) |
| `pipeline_<dir>_<method>.jsonl` | `end_to_end_pipeline_<dir>` | `id`, `pred` |

`<dir>` is `za2zh` or `zh2za`; `<method>` is any name made of letters, digits,
`_`, `.`, `-`. Every such file is scored as one method. The ranked row of each
experiment (the proposed-method slot) is

- `rule_application_<dir>`: `gold_code_rule`
- `rule_retrieval_<dir>`: `rule_by_rule_code`
- `end_to_end_pipeline_<dir>`: `rule_by_rule_code_to_code_rule`

so a new method writes `application_<dir>_gold_code_rule.jsonl`,
`retrieval_<dir>_rule_by_rule_code.jsonl` and
`pipeline_<dir>_rule_by_rule_code_to_code_rule.jsonl` (the names are slot
labels, not a requirement on how the outputs are produced). Other files (for
example baselines) are reported but not ranked.

One file may hold train and test rows together; each evaluator scores only its
own item ids and ignores the others.

- Application rows: items of `train.json` (train) and of
  `test_application_<dir>.json` (test).
- Retrieval and pipeline rows: items of `train.json` (train) and of
  `test_retrieval_<dir>.json` (test).

## Scoring rules

- Each experiment is scored on a fixed item set. An item with no row counts as
  an empty translation or an empty rule selection.
- Rows whose id is not in the item set are ignored.
- An unreadable file, a line that is not a JSON object, or the same id twice
  fails that method for that experiment: it gets the worst value of every
  metric (0 for quality metrics; the inventory size for
  `avg_retrieved_rules`).
- The ranked row of every experiment is always written; if its file is
  missing or fails, it gets the worst values.
- Selected rule ids outside the candidate inventory are ignored; duplicates are
  counted once. Inventories (43 rules each): `data/zhuangrules_public/inventories.json`
  (`train` for train items, `test` for test items).
- Translations are normalised (first line; for Zhuang the first Latin-script
  span; trailing period removed) and cut to at most
  `2 * len(reference) + 10` characters before scoring.

## Metrics

Translation (`rule_application_*`, `end_to_end_pipeline_*`): corpus chrF++
(`sacrebleu`, word order 2, lowercased), corpus BLEU (Chinese tokenizer for
Chinese output) and exact match, each computed per grammar rule and averaged
over rules. Higher is better.

Rule selection (`rule_retrieval_*`):

- `recall`: percentage of sentences whose required rule is selected;
- `selection_f1`: per sentence 0 on a miss and `2 / (1 + k)` on a hit with
  `k` selected rules, averaged (percent);
- `avg_retrieved_rules`: average number of selected inventory rules (lower is
  better at fixed recall).

## Commands

```bash
bash scripts/evaluate_train.sh     # visible train items  -> scoring/scores_train.json
bash scripts/evaluate.sh           # same scorer          -> scoring/scores.json
```

The hidden test (`scripts/evaluate_test.sh`, no arguments) applies the same
rules to the hidden test items and writes `scoring/scores_test.json`. It
deletes any existing `scoring/scores_test.json` first.

## Reference numbers

`scoring/reference.json` holds the paper's reported numbers. The application and
retrieval rows are the paper's Qwen-2.5-7B numbers (the gym's scale); the
end-to-end rows exist only for Qwen-2.5-72B in the paper, so the gym's values
are expected to be lower. Rows whose names start with `_` are paper numbers at
another scale, kept for reference.
