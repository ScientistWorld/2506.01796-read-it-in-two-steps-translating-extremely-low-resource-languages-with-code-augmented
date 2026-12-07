# Evaluation Targets

All targets are scored on hidden sentences of the 87 test rules (107–120
sentences per experiment, disjoint across experiments; every test rule in one
direction only: application on 22 rules per direction, retrieval and
end-to-end on 22 (za2zh) and 21 (zh2za) of the other 43 rules, selected from
all 43) by `scripts/evaluate_test.sh`; the
same metrics on the 140 visible train sentences come from
`scripts/evaluate_train.sh`. File names and scoring rules:
`briefing/evaluation.md`. Reference model scale: Qwen2.5-7B-Instruct (the
paper's smallest scale).

## Benefit: rule_application_za2zh / rule_application_zh2za (weight 0.15 each)

Translation quality given the required rule (paper Table 2, gold-rule rows,
zero-shot). Ranked file: `application_<dir>_gold_code_rule.jsonl`.

- Primary: `chrf++`; also `bleu`, `exact_match` (all higher is better).
- Paper claim reproduced: code-form rules beat textual rules, which beat no
  rule, in both directions.

## Benefit + constraint: rule_retrieval_za2zh / rule_retrieval_zh2za (weight 0.15 each)

Finding the required rule among the candidate rules (paper Table 1). Ranked
file: `retrieval_<dir>_rule_by_rule_code.jsonl`.

- Benefit: `recall` (higher is better).
- Constraint: `selection_f1` (higher is better) and `avg_retrieved_rules`
  (lower is better). Selecting the whole 43-rule inventory gives 100 recall,
  4.5 selection F1 and 43 rules.
- Paper claim reproduced: rule-by-rule judgement with code-form rules beats
  textual rules on recall (both directions) at a similar number of selected
  rules, and beats BM25 top-1 on recall and BM25 top-5 on selection F1 and
  rule count (BM25 top-5 reaches higher za2zh recall only by selecting 5
  rules per sentence).

## Benefit: end_to_end_pipeline_za2zh / end_to_end_pipeline_zh2za (weight 0.2 each)

Translation quality with no rule given (paper Table 6). Ranked file:
`pipeline_<dir>_rule_by_rule_code_to_code_rule.jsonl`.

- Primary: `chrf++`; also `bleu`, `exact_match` (all higher is better).
- Constraint built into the measurement: rule selection that is too broad
  (e.g. the whole book in the prompt, `no_retrieval_text_rule`) or too narrow
  (no rule) shows up as lower translation quality.
- Paper claim reproduced: selected rules beat the whole-book prompt and no rule.
