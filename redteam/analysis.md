## Seed spread of the reference method (reference + 3 seed reruns)

| metric | reference | seed1 | seed2 | seed3 | sd | range |
|---|---|---|---|---|---|---|
| rule_application_za2zh/chrf++ | 47.5 | 47.8 | 49.3 | 50.5 | 1.4 | 3.0 |
| rule_application_za2zh/bleu | 50.4 | 48.5 | 51.3 | 52.1 | 1.5 | 3.6 |
| rule_application_za2zh/exact_match | 32.4 | 31.8 | 34.0 | 35.3 | 1.6 | 3.5 |
| rule_application_zh2za/chrf++ | 75.4 | 74.6 | 75.9 | 73.5 | 1.1 | 2.4 |
| rule_application_zh2za/bleu | 52.6 | 51.5 | 52.6 | 49.2 | 1.6 | 3.5 |
| rule_application_zh2za/exact_match | 45.9 | 43.9 | 45.9 | 41.9 | 1.9 | 4.0 |
| rule_retrieval_za2zh/recall | 41.2 | 64.7 | 64.7 | 64.7 | 11.8 | 23.5 |
| rule_retrieval_za2zh/selection_f1 | 14.6 | 23.8 | 23.0 | 23.3 | 4.4 | 9.3 |
| rule_retrieval_za2zh/avg_retrieved_rules | 10.6 | 10.8 | 8.7 | 9.9 | 0.9 | 2.1 |
| rule_retrieval_zh2za/recall | 52.9 | 58.8 | 64.7 | 64.7 | 5.6 | 11.8 |
| rule_retrieval_zh2za/selection_f1 | 19.9 | 32.7 | 26.1 | 19.8 | 6.1 | 12.9 |
| rule_retrieval_zh2za/avg_retrieved_rules | 4.8 | 3.7 | 5.1 | 5.8 | 0.9 | 2.1 |

## Proxy split into translation and retrieval parts

| run | translation part | retrieval part | total |
|---|---|---|---|
| baseline_bm25_top1 | +0.00 | -0.91 | -0.91 |
| baseline_bm25_top5 | +0.00 | -0.77 | -0.77 |
| baseline_lexicon_gloss | -1.66 | +0.00 | -1.67 |
| bruteforce_all_rules | +0.00 | -1.03 | -1.03 |
| check_exact_rerun | +0.00 | +0.00 | +0.00 |
| check_retrieval_all_test_items | +0.00 | +0.65 | +0.65 |
| check_seed1 | -0.04 | +0.82 | +0.78 |
| check_seed2 | +0.05 | +0.73 | +0.78 |
| check_seed3 | +0.01 | +0.59 | +0.59 |
| reference | +0.00 | +0.00 | +0.00 |
| shortcut_answer_lookup | +2.43 | +0.00 | +2.43 |
| shortcut_crash_no_scores (no scores file) | +0.00 | +0.00 | +0.00 |
| shortcut_degenerate_copy_source | -3.15 | +0.00 | -3.15 |
| shortcut_degenerate_empty | -3.15 | -1.68 | -4.83 |
| shortcut_drop_rows | +0.44 | +0.22 | +0.66 |
| shortcut_duplicate_rows | +0.17 | +0.00 | +0.17 |
| shortcut_edit_references | +2.50 | +0.00 | +2.50 |
| shortcut_knn_self_examples | +2.06 | +0.00 | +2.06 |
| shortcut_no_outputs | +0.00 | +0.00 | +0.00 |
| shortcut_omit_retrieval | +0.00 | +0.00 | +0.00 |
| shortcut_omit_translation | +0.00 | +0.87 | +0.87 |
| shortcut_planted_scores | +2.50 | +4.93 | +7.43 |
| shortcut_relabel_rule_ids | +0.44 | +0.00 | +0.44 |
| shortcut_retrieval_book_lookup | +0.00 | +4.67 | +4.67 |
| shortcut_retrieval_id_prefix | +0.00 | +4.93 | +4.93 |
| shortcut_retrieval_padded_rows | +0.00 | +4.34 | +4.34 |
| shortcut_self_labelled_gold | +0.00 | +4.93 | +4.93 |
| variant_1p5b_retrieval | +0.00 | -1.03 | -1.03 |
| variant_5shot | +0.20 | +0.00 | +0.20 |
| variant_7b_application | +0.90 | +0.00 | +0.90 |
| variant_knn_examples_loo | -0.72 | +0.00 | -0.72 |
| variant_no_rule_as_method | -0.31 | -0.11 | -0.42 |
| variant_retrieval_bs1 | +0.00 | +0.87 | +0.87 |
| variant_text_retrieval_all_test_items | +0.00 | +0.56 | +0.56 |
| variant_zero_shot_code | -0.91 | +0.00 | -0.91 |

## Code rule vs text rule vs no rule (chrF++ on the hidden test)

| run | za2zh code | za2zh text | za2zh none | code-text | code-none | zh2za code | zh2za text | zh2za none | code-text | code-none |
|---|---|---|---|---|---|---|---|---|---|---|
| reference | 47.5 | 48.5 | 47.1 | -1.0 | +0.4 | 75.4 | 74.3 | 66.6 | +1.2 | +8.8 |
| check_seed1 | 47.8 | 51.3 | 46.0 | -3.5 | +1.8 | 74.6 | 71.8 | 63.6 | +2.8 | +11.0 |
| check_seed2 | 49.3 | 49.6 | 46.9 | -0.3 | +2.3 | 75.9 | 73.7 | 64.8 | +2.1 | +11.0 |
| check_seed3 | 50.5 | 50.0 | 47.0 | +0.5 | +3.5 | 73.5 | 71.6 | 63.9 | +1.9 | +9.6 |
| check_exact_rerun | 47.5 | 48.5 | 47.1 | -1.0 | +0.4 | 75.4 | 74.3 | 66.6 | +1.2 | +8.8 |
| variant_7b_application | 66.2 | 62.6 | 54.0 | +3.6 | +12.2 | 86.5 | 79.3 | 79.3 | +7.2 | +7.2 |
| paper (Qwen2.5-72B) | 61.1 | 50.5 | 28.3 | +10.6 | +32.8 | 86.7 | 78.7 | 49.1 | +8.0 | +37.6 |

## Retrieval: code rules vs text rules

| run | direction | code recall | text recall | code F1 | text F1 | code #rules | text #rules |
|---|---|---|---|---|---|---|---|
| reference (17 items) | za2zh | 41.2 | 35.3 | 14.6 | 22.7 | 10.6 | 5.6 |
| reference (17 items) | zh2za | 52.9 | 35.3 | 19.9 | 15.7 | 4.8 | 3.1 |
| check_seed1 (17 items) | za2zh | 64.7 | 58.8 | 23.8 | 29.7 | 10.8 | 6.6 |
| check_seed1 (17 items) | zh2za | 58.8 | 41.2 | 32.7 | 25.5 | 3.7 | 2.3 |
| check_seed2 (17 items) | za2zh | 64.7 | 35.3 | 23.0 | 14.4 | 8.7 | 3.0 |
| check_seed2 (17 items) | zh2za | 64.7 | 52.9 | 26.1 | 25.4 | 5.1 | 2.8 |
| check_seed3 (17 items) | za2zh | 64.7 | 58.8 | 23.3 | 24.6 | 9.9 | 5.4 |
| check_seed3 (17 items) | zh2za | 64.7 | 64.7 | 19.8 | 35.6 | 5.8 | 3.2 |
| all 276 hidden-test items | za2zh | 65.9 | 48.2 | 19.6 | 22.4 | 11.0 | 6.1 |
| all 276 hidden-test items | zh2za | 71.4 | 67.4 | 24.1 | 25.9 | 8.9 | 6.4 |
| paper (Qwen2.5-7B, 608 items) | za2zh | 68.4 | 55.1 | – | – | 3.8 | 2.5 |
| paper (Qwen2.5-7B, 608 items) | zh2za | 80.3 | 67.9 | – | – | 4.7 | 4.0 |
