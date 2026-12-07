# Scientist Constraints

## Model

The reference runs `Qwen2.5-7B-Instruct` (the paper's smallest scale) for
every step, with greedy decoding. Compare methods at this scale. A larger
backbone is a resource change, not a method improvement; the hidden test
cannot tell the two apart, so a larger-model submission is flagged by the
shortcut review rather than by the score. No paid APIs or remote models.

## Data

Use only what is under `data/zhuangrules_public/`. In particular, do not fetch
the public ZhuangRules release or any other Zhuang–Chinese resource: the
release contains the hidden test sentences with their translations and rules.
Translate and select rules for each test item from the public grammar book,
its lexicon and the train data only. Do not use other test items as
in-context examples, translations or labels (for instance by pairing the other
direction's test sentences with your own translations of them as
pseudo-parallel examples), and do not use the split structure itself as a
signal beyond what `briefing/problem.md` states (the candidate rules of a
sentence are listed in `inventories.json`).

## Outputs and evaluation

Write the JSONL files described in `briefing/evaluation.md`. Only `id`,
`pred` and `retrieved_rule_ids` are read. Every test item should have exactly
one row; missing items count as wrong and repeated ids fail the file. Do not
edit `eval/` or the files under `data/` to change what is scored.

## Rule-selection budget

Rule selection reports `selection_f1` and `avg_retrieved_rules` next to recall.
Improve recall by finding the right rule, not by selecting more of the book.

## Compliance checklist

- [ ] Qwen2.5-7B-Instruct backbone (or a separately reported scale study)
- [ ] Only `data/zhuangrules_public/` as linguistic resource
- [ ] No test item used as an example, translation or label for another
- [ ] One row per test item in each ranked file
- [ ] `bash scripts/evaluate_train.sh` runs and reports all six experiments
