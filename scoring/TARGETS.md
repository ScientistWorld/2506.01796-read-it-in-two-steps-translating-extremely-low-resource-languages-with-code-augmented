# Evaluation Targets

## Primary: rule_application_za2zh

Measure translation quality from Zhuang to Chinese on the released
ZHUANGRULES test examples.

- **Metric**: `bleu` (higher is better)
- **Secondary metric**: `chrf++` (higher is better)
- **How to run**: write JSONL outputs named `za2zh_no_rule.jsonl`,
  `za2zh_text_rule.jsonl`, and `za2zh_code_rule.jsonl`, then run
  `bash scripts/evaluate.sh <outputs-dir>`.

## Primary: rule_application_zh2za

Measure translation quality from Chinese to Zhuang on the released
ZHUANGRULES test examples.

- **Metric**: `bleu` (higher is better)
- **Secondary metric**: `chrf++` (higher is better)
- **How to run**: write JSONL outputs named `zh2za_no_rule.jsonl`,
  `zh2za_text_rule.jsonl`, and `zh2za_code_rule.jsonl`, then run
  `bash scripts/evaluate.sh <outputs-dir>`.
