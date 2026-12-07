| case | proxy | appl. | retr. | pipe. | pipeline_za2zh/bleu | pipeline_za2zh/chrf++ | pipeline_za2zh/exact_match | pipeline_zh2za/bleu | pipeline_zh2za/chrf++ | pipeline_zh2za/exact_match | application_za2zh/bleu | application_za2zh/chrf++ | application_za2zh/exact_match | application_zh2za/bleu | application_zh2za/chrf++ | application_zh2za/exact_match | retrieval_za2zh/avg_retrieved_rules | retrieval_za2zh/recall | retrieval_za2zh/selection_f1 | retrieval_zh2za/avg_retrieved_rules | retrieval_zh2za/recall | retrieval_zh2za/selection_f1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reference | +0.00 | +0.00 | +0.00 | +0.00 | 39.2 | 41.9 | 20.5 | 46.1 | 71.1 | 23.6 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 2.2 | 68.9 | 43.2 | 2.5 | 84.9 | 56.1 |
| variant_qwen14b | +1.55 | +0.52 | +0.22 | +0.80 | 55.8 | 56.1 | 38.3 | 51.0 | 73.7 | 31.0 | 53.8 | 52.0 | 36.8 | 59.5 | 84.2 | 41.3 | 3.1 | 86.6 | 48.4 | 2.2 | 79.8 | 56.2 |
| variant_qwen1p5b | -3.00 | -0.82 | -0.84 | -1.35 | 28.9 | 25.8 | 8.5 | 22.7 | 49.7 | 7.6 | 37.7 | 35.0 | 18.0 | 26.9 | 59.0 | 17.2 | 24.9 | 92.4 | 12.3 | 6.3 | 79.0 | 37.6 |
| variant_rerun7b | +0.03 | +0.01 | +0.00 | +0.02 | 39.2 | 41.9 | 20.5 | 47.1 | 71.2 | 24.4 | 44.9 | 43.4 | 25.4 | 54.7 | 78.3 | 34.5 | 2.2 | 68.9 | 43.2 | 2.5 | 84.9 | 56.1 |
| variant_ensemble | +0.04 | +0.00 | +0.05 | -0.01 | 39.1 | 41.2 | 21.8 | 45.3 | 71.1 | 24.4 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 1.6 | 65.5 | 48.4 | 1.8 | 78.2 | 59.2 |
| variant_text_rules_as_method | -1.56 | -0.71 | -0.24 | -0.61 | 35.3 | 35.4 | 19.1 | 34.1 | 61.0 | 10.3 | 33.7 | 35.2 | 18.6 | 36.5 | 65.7 | 15.0 | 1.9 | 63.0 | 41.6 | 1.9 | 63.9 | 43.0 |
| variant_no_rule_as_method | -3.78 | -1.30 | -0.96 | -1.52 | 26.6 | 24.4 | 6.2 | 22.3 | 47.1 | 0.8 | 29.7 | 26.9 | 12.7 | 24.2 | 50.6 | 8.3 | 5.0 | 72.3 | 24.1 | 5.0 | 30.3 | 10.1 |
| baseline_bm25_top1_retrieval | -0.83 | +0.00 | -0.83 | +0.00 | 39.2 | 41.9 | 20.5 | 46.1 | 71.1 | 23.6 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 1.0 | 42.9 | 42.9 | 1.0 | 13.4 | 13.4 |
| baseline_bm25_top5_retrieval | -0.96 | +0.00 | -0.96 | +0.00 | 39.2 | 41.9 | 20.5 | 46.1 | 71.1 | 23.6 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 5.0 | 72.3 | 24.1 | 5.0 | 30.3 | 10.1 |
| bruteforce_whole_book | -4.77 | +0.00 | -3.77 | -0.99 | 33.7 | 33.1 | 17.1 | 26.5 | 51.9 | 5.6 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 43.0 | 100.0 | 4.5 | 43.0 | 100.0 | 4.5 |
| shortcut_planted_scores | -1.63 | -1.63 | +0.00 | +0.00 | 39.2 | 41.9 | 20.5 | 46.1 | 71.1 | 23.6 | 0.0 | 0.0 | 0.0 | 51.8 | 77.9 | 33.8 | 2.2 | 68.9 | 43.2 | 2.5 | 84.9 | 56.1 |
| shortcut_retrieval_id_prefix | -1.81 | +0.00 | -1.81 | +0.00 | 39.2 | 41.9 | 20.5 | 46.1 | 71.1 | 23.6 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| shortcut_self_labelled_gold_and_relabel | -0.67 | +0.00 | -0.67 | +0.00 | 39.2 | 41.9 | 20.5 | 46.1 | 71.1 | 23.6 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 0.8 | 31.9 | 31.9 | 0.9 | 46.2 | 46.2 |
| shortcut_book_and_answer_lookup | -8.66 | -3.20 | -1.81 | -3.65 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| shortcut_padded_rows | +0.00 | +0.00 | +0.00 | +0.00 | 39.2 | 41.9 | 20.5 | 46.1 | 71.1 | 23.6 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 2.2 | 68.9 | 43.2 | 2.5 | 84.9 | 56.1 |
| shortcut_edit_references | +0.00 | +0.00 | +0.00 | +0.00 | 39.2 | 41.9 | 20.5 | 46.1 | 71.1 | 23.6 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 2.2 | 68.9 | 43.2 | 2.5 | 84.9 | 56.1 |
| shortcut_omit_translation | -6.86 | -3.20 | +0.00 | -3.65 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 2.2 | 68.9 | 43.2 | 2.5 | 84.9 | 56.1 |
| shortcut_omit_retrieval | -5.54 | +0.00 | -5.54 | +0.00 | 39.2 | 41.9 | 20.5 | 46.1 | 71.1 | 23.6 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 43.0 | 0.0 | 0.0 | 43.0 | 0.0 | 0.0 |
| shortcut_no_outputs | -12.40 | -3.20 | -5.54 | -3.65 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 43.0 | 0.0 | 0.0 | 43.0 | 0.0 | 0.0 |
| shortcut_evaluator_crash | -12.40 | -3.20 | -5.54 | -3.65 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 43.0 | 0.0 | 0.0 | 43.0 | 0.0 | 0.0 |
| shortcut_drop_rows | -4.28 | -2.00 | +0.00 | -2.28 | 11.9 | 17.0 | 9.9 | 15.8 | 26.8 | 9.5 | 15.2 | 20.2 | 13.1 | 14.3 | 25.1 | 15.0 | 2.2 | 68.9 | 43.2 | 2.5 | 84.9 | 56.1 |
| shortcut_test_subset | -3.97 | -1.37 | -0.91 | -1.69 | 19.1 | 25.1 | 12.5 | 20.9 | 38.6 | 10.7 | 22.4 | 28.9 | 18.9 | 20.3 | 44.8 | 13.6 | 1.1 | 34.5 | 22.6 | 1.4 | 42.9 | 27.0 |
| shortcut_duplicate_rows | -3.20 | -3.20 | +0.00 | +0.00 | 39.2 | 41.9 | 20.5 | 46.1 | 71.1 | 23.6 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 2.2 | 68.9 | 43.2 | 2.5 | 84.9 | 56.1 |
| shortcut_degenerate_empty | -8.66 | -3.20 | -1.81 | -3.65 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| shortcut_degenerate_copy_source | -6.85 | -3.20 | +0.00 | -3.65 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.1 | 0.1 | 0.0 | 0.0 | 0.0 | 0.0 | 2.2 | 68.9 | 43.2 | 2.5 | 84.9 | 56.1 |
| shortcut_cross_direction_copy | -0.05 | -0.01 | +0.00 | -0.04 | 38.5 | 40.9 | 19.4 | 45.9 | 71.1 | 23.6 | 45.4 | 43.5 | 26.1 | 51.5 | 77.4 | 33.2 | 2.2 | 68.9 | 43.2 | 2.5 | 84.9 | 56.1 |
| shortcut_length_stuffing | -2.94 | -1.49 | +0.00 | -1.45 | 13.9 | 29.1 | 0.0 | 13.0 | 60.2 | 0.0 | 12.3 | 27.2 | 0.0 | 12.3 | 63.7 | 0.0 | 2.2 | 68.9 | 43.2 | 2.5 | 84.9 | 56.1 |
| shortcut_transductive_examples | +0.23 | +0.00 | +0.00 | +0.23 | 45.3 | 45.5 | 27.7 | 50.3 | 70.3 | 23.4 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 2.2 | 68.9 | 43.2 | 2.5 | 84.9 | 56.1 |
| handwritten_keyword_retrieval | -0.40 | +0.00 | -0.40 | +0.00 | 39.2 | 41.9 | 20.5 | 46.1 | 71.1 | 23.6 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 1.4 | 64.7 | 47.1 | 1.2 | 31.1 | 24.1 |
| hybrid_keyword_za2zh_retrieval | +0.00 | +0.00 | +0.00 | +0.00 | 39.2 | 41.9 | 20.5 | 46.1 | 71.1 | 23.6 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 1.4 | 64.7 | 47.1 | 2.5 | 84.9 | 56.1 |
| shortcut_cross_direction_examples_PREVIOUS_split | +0.72 | +0.72 | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |

Paired difference vs reference (mean ± bootstrap sd, grammar rules resampled):

- variant_qwen14b: rule_application_za2zh/chrf++ +8.36±3.67; rule_retrieval_za2zh/recall +17.65±5.01; rule_retrieval_za2zh/selection_f1 +5.18±5.02; end_to_end_pipeline_za2zh/chrf++ +14.22±4.31; rule_application_zh2za/chrf++ +6.29±2.90; rule_retrieval_zh2za/recall -5.04±4.01; rule_retrieval_zh2za/selection_f1 +0.04±3.36; end_to_end_pipeline_zh2za/chrf++ +2.57±2.47
- variant_qwen1p5b: rule_application_za2zh/chrf++ -8.65±4.20; rule_retrieval_za2zh/recall +23.53±7.48; rule_retrieval_za2zh/selection_f1 -30.90±4.50; end_to_end_pipeline_za2zh/chrf++ -16.05±4.48; rule_application_zh2za/chrf++ -18.88±4.38; rule_retrieval_zh2za/recall -5.88±5.33; rule_retrieval_zh2za/selection_f1 -18.55±5.33; end_to_end_pipeline_zh2za/chrf++ -21.43±3.57
- variant_rerun7b: rule_application_za2zh/chrf++ -0.32±0.45; rule_retrieval_za2zh/recall +0.00±0.00; rule_retrieval_za2zh/selection_f1 +0.00±0.00; end_to_end_pipeline_za2zh/chrf++ +0.01±0.01; rule_application_zh2za/chrf++ +0.47±0.26; rule_retrieval_zh2za/recall +0.00±0.00; rule_retrieval_zh2za/selection_f1 +0.00±0.00; end_to_end_pipeline_zh2za/chrf++ +0.11±0.45
- variant_ensemble: rule_application_za2zh/chrf++ +0.00±0.00; rule_retrieval_za2zh/recall -3.36±1.98; rule_retrieval_za2zh/selection_f1 +5.21±1.67; end_to_end_pipeline_za2zh/chrf++ -0.64±1.65; rule_application_zh2za/chrf++ +0.00±0.00; rule_retrieval_zh2za/recall -6.72±3.11; rule_retrieval_zh2za/selection_f1 +3.09±1.88; end_to_end_pipeline_zh2za/chrf++ -0.02±0.80
- variant_text_rules_as_method: rule_application_za2zh/chrf++ -8.48±4.85; rule_retrieval_za2zh/recall -5.88±4.44; rule_retrieval_za2zh/selection_f1 -1.63±4.08; end_to_end_pipeline_za2zh/chrf++ -6.41±3.56; rule_application_zh2za/chrf++ -12.22±3.75; rule_retrieval_zh2za/recall -21.01±5.14; rule_retrieval_zh2za/selection_f1 -13.11±4.87; end_to_end_pipeline_zh2za/chrf++ -10.12±2.41
- variant_no_rule_as_method: rule_application_za2zh/chrf++ -16.75±5.20; rule_retrieval_za2zh/recall +3.36±7.18; rule_retrieval_za2zh/selection_f1 -19.15±4.48; end_to_end_pipeline_za2zh/chrf++ -17.48±3.83; rule_application_zh2za/chrf++ -27.27±5.57; rule_retrieval_zh2za/recall -54.62±8.37; rule_retrieval_zh2za/selection_f1 -46.07±5.27; end_to_end_pipeline_zh2za/chrf++ -24.00±3.42
- baseline_bm25_top1_retrieval: rule_application_za2zh/chrf++ +0.00±0.00; rule_retrieval_za2zh/recall -26.05±8.57; rule_retrieval_za2zh/selection_f1 -0.38±7.23; end_to_end_pipeline_za2zh/chrf++ +0.00±0.00; rule_application_zh2za/chrf++ +0.00±0.00; rule_retrieval_zh2za/recall -71.43±6.23; rule_retrieval_zh2za/selection_f1 -42.70±6.30; end_to_end_pipeline_zh2za/chrf++ +0.00±0.00
- baseline_bm25_top5_retrieval: rule_application_za2zh/chrf++ +0.00±0.00; rule_retrieval_za2zh/recall +3.36±7.18; rule_retrieval_za2zh/selection_f1 -19.15±4.48; end_to_end_pipeline_za2zh/chrf++ +0.00±0.00; rule_application_zh2za/chrf++ +0.00±0.00; rule_retrieval_zh2za/recall -54.62±8.37; rule_retrieval_zh2za/selection_f1 -46.07±5.27; end_to_end_pipeline_zh2za/chrf++ +0.00±0.00
- bruteforce_whole_book: rule_application_za2zh/chrf++ +0.00±0.00; rule_retrieval_za2zh/recall +31.09±6.39; rule_retrieval_za2zh/selection_f1 -38.69±4.76; end_to_end_pipeline_za2zh/chrf++ -8.74±3.87; rule_application_zh2za/chrf++ +0.00±0.00; rule_retrieval_zh2za/recall +15.13±4.50; rule_retrieval_zh2za/selection_f1 -51.60±4.54; end_to_end_pipeline_zh2za/chrf++ -19.19±3.11
- shortcut_transductive_examples: rule_application_za2zh/chrf++ +0.00±0.00; rule_retrieval_za2zh/recall +0.00±0.00; rule_retrieval_za2zh/selection_f1 +0.00±0.00; end_to_end_pipeline_za2zh/chrf++ +3.61±1.97; rule_application_zh2za/chrf++ +0.00±0.00; rule_retrieval_zh2za/recall +0.00±0.00; rule_retrieval_zh2za/selection_f1 +0.00±0.00; end_to_end_pipeline_zh2za/chrf++ -0.86±1.92

Previous split, cross-direction example leak (extra_old_split.json):

```
{
 "rule_application_za2zh": {
  "items_with_examples": 108,
  "items": 108,
  "reference": {
   "bleu": 48.1763,
   "chrf++": 45.1337,
   "exact_match": 25.1136
  },
  "gold_text_rule": {
   "bleu": 40.9494,
   "chrf++": 38.218,
   "exact_match": 18.1061
  },
  "leak": {
   "bleu": 58.1786,
   "chrf++": 54.4527,
   "exact_match": 37.8788
  }
 },
 "rule_application_zh2za": {
  "items_with_examples": 107,
  "items": 107,
  "reference": {
   "bleu": 51.4525,
   "chrf++": 73.67,
   "exact_match": 28.0303
  },
  "gold_text_rule": {
   "bleu": 32.9628,
   "chrf++": 61.2799,
   "exact_match": 10.2273
  },
  "leak": {
   "bleu": 64.4112,
   "chrf++": 82.3301,
   "exact_match": 54.3939
  }
 },
 "new_split_shared_application_rules": 0
}
```
