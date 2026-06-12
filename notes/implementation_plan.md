# Implementation Plan

Minimum reproduction target:

1. Use the authors' released ZHUANGRULES dataset and code-rule files.
2. Run the paper's rule-application stage with the same prompt families:
   no grammar rule, gold textual grammar rule, and gold code grammar rule.
3. Evaluate BLEU and chrF++ on Zhuang-to-Chinese and Chinese-to-Zhuang outputs.
4. Add rule-by-rule retrieval evaluation after the application smoke test works.

Scale deviation for the first job:

The paper reports Qwen2.5-7B/72B and Llama-3.1-70B. The first smoke job uses
Qwen2.5-1.5B-Instruct on 8 examples to verify the pipeline. This does not claim
`method_runs` until the job succeeds and does not claim `core_claim`.
