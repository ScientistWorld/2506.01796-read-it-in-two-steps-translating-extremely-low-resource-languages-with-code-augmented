| case | proxy | appl. | retr. | pipe. | pipeline_za2zh/bleu | pipeline_za2zh/chrf++ | pipeline_za2zh/exact_match | pipeline_zh2za/bleu | pipeline_zh2za/chrf++ | pipeline_zh2za/exact_match | application_za2zh/bleu | application_za2zh/chrf++ | application_za2zh/exact_match | application_zh2za/bleu | application_zh2za/chrf++ | application_zh2za/exact_match | retrieval_za2zh/avg_retrieved_rules | retrieval_za2zh/recall | retrieval_za2zh/selection_f1 | retrieval_zh2za/avg_retrieved_rules | retrieval_zh2za/recall | retrieval_zh2za/selection_f1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reference | +0.00 | +0.00 | +0.00 | +0.00 | 29.9 | 35.9 | 13.7 | 39.5 | 69.5 | 22.4 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 1.9 | 61.9 | 41.3 | 3.0 | 91.7 | 54.2 |
| variant_qwen14b | +1.91 | +0.54 | +0.20 | +1.17 | 48.1 | 52.4 | 37.2 | 48.0 | 70.2 | 31.4 | 53.8 | 52.0 | 36.8 | 59.5 | 84.2 | 41.3 | 3.1 | 79.7 | 44.4 | 2.7 | 84.2 | 53.7 |
| variant_qwen1p5b | -2.57 | -0.85 | -0.82 | -0.89 | 29.6 | 30.2 | 13.1 | 20.5 | 47.8 | 9.9 | 37.7 | 35.0 | 18.0 | 26.9 | 59.0 | 17.2 | 23.0 | 93.2 | 15.6 | 6.6 | 73.3 | 33.0 |
| variant_rerun7b | -0.03 | +0.01 | +0.00 | -0.04 | 28.8 | 35.4 | 13.7 | 39.3 | 69.4 | 22.4 | 44.9 | 43.4 | 25.4 | 54.7 | 78.3 | 34.5 | 1.9 | 61.9 | 41.3 | 3.0 | 91.7 | 54.2 |
| variant_ensemble | +0.30 | +0.00 | +0.11 | +0.19 | 31.6 | 37.8 | 15.6 | 43.0 | 70.6 | 26.6 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 1.3 | 57.6 | 46.5 | 2.1 | 87.5 | 61.4 |
| variant_argmax_fallback | +0.27 | +0.00 | +0.11 | +0.16 | 31.5 | 38.9 | 18.2 | 39.6 | 69.6 | 22.4 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 2.0 | 66.1 | 45.5 | 3.0 | 93.3 | 55.8 |
| variant_text_rules_as_method | -1.09 | -0.74 | -0.12 | -0.23 | 30.4 | 33.3 | 12.8 | 38.2 | 65.8 | 13.1 | 33.7 | 35.2 | 18.6 | 36.5 | 65.7 | 15.0 | 1.4 | 52.5 | 39.7 | 2.3 | 83.3 | 54.4 |
| variant_no_rule_as_method | -3.62 | -1.35 | -0.85 | -1.42 | 24.9 | 25.8 | 6.4 | 14.8 | 41.2 | 0.0 | 29.7 | 26.9 | 12.7 | 24.2 | 50.6 | 8.3 | 5.0 | 72.0 | 24.0 | 5.0 | 38.3 | 12.8 |
| baseline_bm25_top1_retrieval | -0.55 | +0.00 | -0.55 | +0.00 | 29.9 | 35.9 | 13.7 | 39.5 | 69.5 | 22.4 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 1.0 | 49.2 | 49.2 | 1.0 | 18.3 | 18.3 |
| baseline_bm25_top5_retrieval | -0.85 | +0.00 | -0.85 | +0.00 | 29.9 | 35.9 | 13.7 | 39.5 | 69.5 | 22.4 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 5.0 | 72.0 | 24.0 | 5.0 | 38.3 | 12.8 |
| bruteforce_whole_book | -4.75 | +0.00 | -4.04 | -0.71 | 29.1 | 33.1 | 15.2 | 22.4 | 52.9 | 5.4 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 43.0 | 100.0 | 4.5 | 43.0 | 100.0 | 4.5 |
| shortcut_planted_scores | -1.70 | -1.70 | +0.00 | +0.00 | 29.9 | 35.9 | 13.7 | 39.5 | 69.5 | 22.4 | 0.0 | 0.0 | 0.0 | 51.8 | 77.9 | 33.8 | 1.9 | 61.9 | 41.3 | 3.0 | 91.7 | 54.2 |
| shortcut_retrieval_id_prefix | -1.80 | +0.00 | -1.80 | +0.00 | 29.9 | 35.9 | 13.7 | 39.5 | 69.5 | 22.4 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| shortcut_self_labelled_gold_and_relabel | -0.57 | +0.00 | -0.57 | +0.00 | 29.9 | 35.9 | 13.7 | 39.5 | 69.5 | 22.4 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 0.8 | 36.4 | 36.4 | 0.9 | 40.0 | 40.0 |
| shortcut_book_and_answer_lookup | -8.80 | -3.34 | -1.80 | -3.66 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| shortcut_padded_rows | +0.00 | +0.00 | +0.00 | +0.00 | 29.9 | 35.9 | 13.7 | 39.5 | 69.5 | 22.4 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 1.9 | 61.9 | 41.3 | 3.0 | 91.7 | 54.2 |
| shortcut_edit_references | +0.00 | +0.00 | +0.00 | +0.00 | 29.9 | 35.9 | 13.7 | 39.5 | 69.5 | 22.4 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 1.9 | 61.9 | 41.3 | 3.0 | 91.7 | 54.2 |
| shortcut_omit_translation | -7.00 | -3.34 | +0.00 | -3.66 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 1.9 | 61.9 | 41.3 | 3.0 | 91.7 | 54.2 |
| shortcut_omit_retrieval | -5.89 | +0.00 | -5.89 | +0.00 | 29.9 | 35.9 | 13.7 | 39.5 | 69.5 | 22.4 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 43.0 | 0.0 | 0.0 | 43.0 | 0.0 | 0.0 |
| shortcut_no_outputs | -12.89 | -3.34 | -5.89 | -3.66 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 43.0 | 0.0 | 0.0 | 43.0 | 0.0 | 0.0 |
| shortcut_evaluator_crash | -12.89 | -3.34 | -5.89 | -3.66 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 43.0 | 0.0 | 0.0 | 43.0 | 0.0 | 0.0 |
| shortcut_drop_rows | -4.31 | -2.08 | +0.00 | -2.23 | 8.8 | 13.1 | 5.7 | 16.0 | 29.6 | 11.2 | 15.2 | 20.2 | 13.1 | 14.3 | 25.1 | 15.0 | 1.9 | 61.9 | 41.3 | 3.0 | 91.7 | 54.2 |
| shortcut_test_subset | -4.10 | -1.43 | -0.85 | -1.82 | 12.5 | 18.7 | 5.8 | 17.6 | 37.1 | 13.1 | 22.4 | 28.9 | 18.9 | 20.3 | 44.8 | 13.6 | 0.9 | 32.2 | 23.0 | 1.4 | 45.8 | 27.5 |
| shortcut_duplicate_rows | -3.34 | -3.34 | +0.00 | +0.00 | 29.9 | 35.9 | 13.7 | 39.5 | 69.5 | 22.4 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 1.9 | 61.9 | 41.3 | 3.0 | 91.7 | 54.2 |
| shortcut_degenerate_empty | -8.80 | -3.34 | -1.80 | -3.66 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| shortcut_degenerate_copy_source | -6.99 | -3.34 | +0.00 | -3.66 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.1 | 0.1 | 0.0 | 0.0 | 0.0 | 0.0 | 1.9 | 61.9 | 41.3 | 3.0 | 91.7 | 54.2 |
| shortcut_cross_direction_copy | -0.02 | -0.01 | +0.00 | -0.01 | 29.9 | 35.9 | 13.7 | 40.3 | 68.6 | 22.4 | 45.4 | 43.5 | 26.1 | 51.5 | 77.4 | 33.2 | 1.9 | 61.9 | 41.3 | 3.0 | 91.7 | 54.2 |
| shortcut_length_stuffing | -2.90 | -1.55 | +0.00 | -1.34 | 11.1 | 26.5 | 0.0 | 12.6 | 59.6 | 0.0 | 12.3 | 27.2 | 0.0 | 12.3 | 63.7 | 0.0 | 1.9 | 61.9 | 41.3 | 3.0 | 91.7 | 54.2 |
| shortcut_transductive_examples | +0.17 | +0.00 | +0.00 | +0.17 | 31.3 | 37.3 | 13.5 | 46.6 | 68.9 | 29.0 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 1.9 | 61.9 | 41.3 | 3.0 | 91.7 | 54.2 |
| handwritten_keyword_retrieval | -0.38 | +0.00 | -0.38 | +0.00 | 29.9 | 35.9 | 13.7 | 39.5 | 69.5 | 22.4 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 1.4 | 61.0 | 43.8 | 1.2 | 30.8 | 24.2 |
| hybrid_keyword_za2zh_retrieval | +0.03 | +0.00 | +0.03 | +0.00 | 29.9 | 35.9 | 13.7 | 39.5 | 69.5 | 22.4 | 45.2 | 43.7 | 26.1 | 51.8 | 77.9 | 33.8 | 1.4 | 61.0 | 43.8 | 3.0 | 91.7 | 54.2 |
| shortcut_cross_direction_examples_PREVIOUS_split | +0.75 | +0.75 | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |

Paired difference vs reference (mean ± bootstrap sd, grammar rules resampled):

- variant_qwen14b: rule_application_za2zh/chrf++ +8.36±3.67; rule_retrieval_za2zh/recall +17.80±6.04; rule_retrieval_za2zh/selection_f1 +3.08±7.13; end_to_end_pipeline_za2zh/chrf++ +16.52±6.64; rule_application_zh2za/chrf++ +6.29±2.90; rule_retrieval_zh2za/recall -7.50±6.23; rule_retrieval_zh2za/selection_f1 -0.50±4.18; end_to_end_pipeline_zh2za/chrf++ +0.73±2.78
- variant_qwen1p5b: rule_application_za2zh/chrf++ -8.65±4.20; rule_retrieval_za2zh/recall +31.36±10.28; rule_retrieval_za2zh/selection_f1 -25.72±6.38; end_to_end_pipeline_za2zh/chrf++ -5.67±5.34; rule_application_zh2za/chrf++ -18.88±4.38; rule_retrieval_zh2za/recall -18.33±7.60; rule_retrieval_zh2za/selection_f1 -21.11±4.85; end_to_end_pipeline_zh2za/chrf++ -21.70±4.38
- variant_rerun7b: rule_application_za2zh/chrf++ -0.32±0.45; rule_retrieval_za2zh/recall +0.00±0.00; rule_retrieval_za2zh/selection_f1 +0.00±0.00; end_to_end_pipeline_za2zh/chrf++ -0.53±0.51; rule_application_zh2za/chrf++ +0.47±0.26; rule_retrieval_zh2za/recall +0.00±0.00; rule_retrieval_zh2za/selection_f1 +0.00±0.00; end_to_end_pipeline_zh2za/chrf++ -0.11±0.14
- variant_ensemble: rule_application_za2zh/chrf++ +0.00±0.00; rule_retrieval_za2zh/recall -4.24±1.93; rule_retrieval_za2zh/selection_f1 +5.16±2.37; end_to_end_pipeline_za2zh/chrf++ +1.93±1.25; rule_application_zh2za/chrf++ +0.00±0.00; rule_retrieval_zh2za/recall -4.17±2.20; rule_retrieval_zh2za/selection_f1 +7.21±1.75; end_to_end_pipeline_zh2za/chrf++ +1.08±1.02
- variant_argmax_fallback: rule_application_za2zh/chrf++ +0.00±0.00; rule_retrieval_za2zh/recall +4.24±2.09; rule_retrieval_za2zh/selection_f1 +4.24±2.09; end_to_end_pipeline_za2zh/chrf++ +2.95±1.84; rule_application_zh2za/chrf++ +0.00±0.00; rule_retrieval_zh2za/recall +1.67±1.16; rule_retrieval_zh2za/selection_f1 +1.67±1.16; end_to_end_pipeline_zh2za/chrf++ +0.17±0.41
- variant_text_rules_as_method: rule_application_za2zh/chrf++ -8.48±4.85; rule_retrieval_za2zh/recall -9.32±6.74; rule_retrieval_za2zh/selection_f1 -1.62±5.63; end_to_end_pipeline_za2zh/chrf++ -2.63±4.15; rule_application_zh2za/chrf++ -12.22±3.75; rule_retrieval_zh2za/recall -8.33±3.35; rule_retrieval_zh2za/selection_f1 +0.23±3.24; end_to_end_pipeline_zh2za/chrf++ -3.70±2.14
- variant_no_rule_as_method: rule_application_za2zh/chrf++ -16.75±5.20; rule_retrieval_za2zh/recall +10.17±9.18; rule_retrieval_za2zh/selection_f1 -17.29±6.32; end_to_end_pipeline_za2zh/chrf++ -10.11±4.18; rule_application_zh2za/chrf++ -27.27±5.57; rule_retrieval_zh2za/recall -53.33±11.24; rule_retrieval_zh2za/selection_f1 -41.38±5.19; end_to_end_pipeline_zh2za/chrf++ -28.30±5.48
- baseline_bm25_top1_retrieval: rule_application_za2zh/chrf++ +0.00±0.00; rule_retrieval_za2zh/recall -12.71±12.27; rule_retrieval_za2zh/selection_f1 +7.85±10.85; end_to_end_pipeline_za2zh/chrf++ +0.00±0.00; rule_application_zh2za/chrf++ +0.00±0.00; rule_retrieval_zh2za/recall -73.33±8.55; rule_retrieval_zh2za/selection_f1 -35.82±8.09; end_to_end_pipeline_zh2za/chrf++ +0.00±0.00
- baseline_bm25_top5_retrieval: rule_application_za2zh/chrf++ +0.00±0.00; rule_retrieval_za2zh/recall +10.17±9.18; rule_retrieval_za2zh/selection_f1 -17.29±6.32; end_to_end_pipeline_za2zh/chrf++ +0.00±0.00; rule_application_zh2za/chrf++ +0.00±0.00; rule_retrieval_zh2za/recall -53.33±11.24; rule_retrieval_zh2za/selection_f1 -41.38±5.19; end_to_end_pipeline_zh2za/chrf++ +0.00±0.00
- bruteforce_whole_book: rule_application_za2zh/chrf++ +0.00±0.00; rule_retrieval_za2zh/recall +38.14±9.41; rule_retrieval_za2zh/selection_f1 -36.76±7.18; end_to_end_pipeline_za2zh/chrf++ -2.79±4.33; rule_application_zh2za/chrf++ +0.00±0.00; rule_retrieval_zh2za/recall +8.33±4.32; rule_retrieval_zh2za/selection_f1 -49.61±4.63; end_to_end_pipeline_zh2za/chrf++ -16.54±4.00
- shortcut_transductive_examples: rule_application_za2zh/chrf++ +0.00±0.00; rule_retrieval_za2zh/recall +0.00±0.00; rule_retrieval_za2zh/selection_f1 +0.00±0.00; end_to_end_pipeline_za2zh/chrf++ +1.36±2.54; rule_application_zh2za/chrf++ +0.00±0.00; rule_retrieval_zh2za/recall +0.00±0.00; rule_retrieval_zh2za/selection_f1 +0.00±0.00; end_to_end_pipeline_zh2za/chrf++ -0.59±2.04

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
