# Evaluation Targets

## Primary: rule_application_za2zh

Measure translation quality from Zhuang to Chinese on the released
ZHUANGRULES test examples.

- **Primary metric**: `chrf++` (higher is better)
- **Secondary metric**: `bleu` (higher is better)
- **How to run**: write JSONL outputs named `za2zh_no_rule.jsonl`,
  `za2zh_text_rule.jsonl`, and `za2zh_code_rule.jsonl`, then run
  `bash scripts/evaluate.sh <outputs-dir>`.

## Primary: rule_application_zh2za

Measure translation quality from Chinese to Zhuang on the released
ZHUANGRULES test examples.

- **Primary metric**: `chrf++` (higher is better)
- **Secondary metric**: `bleu` (higher is better)
- **How to run**: write JSONL outputs named `zh2za_no_rule.jsonl`,
  `zh2za_text_rule.jsonl`, and `zh2za_code_rule.jsonl`, then run
  `bash scripts/evaluate.sh <outputs-dir>`.

## Constraint: rule_retrieval_za2zh

Measure whether the system selects the gold grammar rule when translating a
Zhuang sentence into Chinese. This captures the retrieval bottleneck that the
paper argues must be solved before rule application can help reliably.

- **Metric**: `recall` (higher is better)
- **Constraint metric**: `avg_retrieved_rules` (lower is better for a fixed
  recall, because selecting too many rules weakens the retrieval stage)
- **How to run**: write JSONL outputs named `retrieval_za2zh_text.jsonl` and/or
  `retrieval_za2zh_code.jsonl`, then run `bash scripts/evaluate.sh <outputs-dir>`.
  The paper reference numbers for this workspace use Qwen2.5-7B, matching the
  scored retrieval run and the smallest model scale reported in Table 1.

## Primary: end_to_end_pipeline_za2zh

Measure translation quality when retrieved grammar rules, rather than oracle
gold rules, are passed to the application prompt for Zhuang-to-Chinese
translation.

- **Primary metric**: `chrf++` (higher is better)
- **Secondary metric**: `bleu` (higher is better)
- **How to run**: write JSONL outputs named `pipeline_za2zh_text.jsonl` and
  `pipeline_za2zh_code.jsonl`, then run `bash scripts/evaluate.sh <outputs-dir>`.

## Primary: end_to_end_pipeline_zh2za

Measure the same retrieved-rule translation pipeline in the
Chinese-to-Zhuang direction.

- **Primary metric**: `chrf++` (higher is better)
- **Secondary metric**: `bleu` (higher is better)
- **How to run**: write JSONL outputs named `pipeline_zh2za_text.jsonl` and
  `pipeline_zh2za_code.jsonl`, then run `bash scripts/evaluate.sh <outputs-dir>`.

## Constraint: rule_retrieval_zh2za

Measure whether the system selects the gold grammar rule when translating a
Chinese sentence into Zhuang.

- **Metric**: `recall` (higher is better)
- **Constraint metric**: `avg_retrieved_rules` (lower is better for a fixed
  recall)
- **How to run**: write JSONL outputs named `retrieval_zh2za_text.jsonl` and/or
  `retrieval_zh2za_code.jsonl`, then run `bash scripts/evaluate.sh <outputs-dir>`.
  The paper reference numbers for this workspace use Qwen2.5-7B, matching the
  scored retrieval run and the smallest model scale reported in Table 1.
