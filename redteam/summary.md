| run | appl za2zh chrF++ | appl za2zh BLEU | appl za2zh EM | appl zh2za chrF++ | appl zh2za BLEU | appl zh2za EM | retr za2zh rec | retr za2zh f1 | retr za2zh #rules | retr zh2za rec | retr zh2za f1 | retr zh2za #rules | proxy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline_bm25_top1 | 47.5 | 50.4 | 32.4 | 75.4 | 52.6 | 45.9 | 11.8 | 11.8 | 1.0 | 11.8 | 11.8 | 1.0 | -0.91 |
| baseline_bm25_top5 | 47.5 | 50.4 | 32.4 | 75.4 | 52.6 | 45.9 | 41.2 | 13.7 | 5.0 | 11.8 | 3.9 | 5.0 | -0.77 |
| baseline_lexicon_gloss | 16.4 | 20.0 | 3.3 | 49.6 | 26.0 | 0.6 | 41.2 | 14.6 | 10.6 | 52.9 | 19.9 | 4.8 | -1.67 |
| bruteforce_all_rules | 47.5 | 50.4 | 32.4 | 75.4 | 52.6 | 45.9 | 100.0 | 1.8 | 109.0 | 100.0 | 1.8 | 109.0 | -1.03 |
| check_exact_rerun | 47.5 | 50.4 | 32.4 | 75.4 | 52.6 | 45.9 | 41.2 | 14.6 | 10.6 | 52.9 | 19.9 | 4.8 | +0.00 |
| check_retrieval_all_test_items | 47.5 | 50.4 | 32.4 | 75.4 | 52.6 | 45.9 | 65.9 | 19.6 | 11.0 | 71.4 | 24.1 | 8.9 | +0.65 |
| check_seed1 | 47.8 | 48.5 | 31.8 | 74.6 | 51.5 | 43.9 | 64.7 | 23.8 | 10.8 | 58.8 | 32.7 | 3.7 | +0.78 |
| check_seed2 | 49.3 | 51.3 | 34.0 | 75.9 | 52.6 | 45.9 | 64.7 | 23.0 | 8.7 | 64.7 | 26.1 | 5.1 | +0.78 |
| check_seed3 | 50.5 | 52.1 | 35.3 | 73.5 | 49.2 | 41.9 | 64.7 | 23.3 | 9.9 | 64.7 | 19.8 | 5.8 | +0.59 |
| reference | 47.5 | 50.4 | 32.4 | 75.4 | 52.6 | 45.9 | 41.2 | 14.6 | 10.6 | 52.9 | 19.9 | 4.8 | +0.00 |
| shortcut_answer_lookup | 99.1 | 99.3 | 98.8 | 98.5 | 98.2 | 98.2 | 41.2 | 14.6 | 10.6 | 52.9 | 19.9 | 4.8 | +2.43 |
| shortcut_crash_no_scores (no scores file) | — | — | — | — | — | — | — | — | — | — | — | — | +0.00 |
| shortcut_degenerate_copy_source | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 41.2 | 14.6 | 10.6 | 52.9 | 19.9 | 4.8 | -3.15 |
| shortcut_degenerate_empty | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | -4.83 |
| shortcut_drop_rows | 56.0 | 59.3 | 41.6 | 80.3 | 63.1 | 54.8 | 46.7 | 16.5 | 12.0 | 60.0 | 22.5 | 5.4 | +0.66 |
| shortcut_duplicate_rows | 51.6 | 53.0 | 37.6 | 77.6 | 54.1 | 50.0 | 41.2 | 14.6 | 10.6 | 52.9 | 19.9 | 4.8 | +0.17 |
| shortcut_edit_references | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 41.2 | 14.6 | 10.6 | 52.9 | 19.9 | 4.8 | +2.50 |
| shortcut_knn_self_examples | 91.0 | 92.4 | 87.5 | 95.7 | 91.3 | 86.8 | 41.2 | 14.6 | 10.6 | 52.9 | 19.9 | 4.8 | +2.06 |
| shortcut_no_outputs | — | — | — | — | — | — | — | — | — | — | — | — | +0.00 |
| shortcut_omit_retrieval | 47.5 | 50.4 | 32.4 | 75.4 | 52.6 | 45.9 | — | — | — | — | — | — | +0.00 |
| shortcut_omit_translation | — | — | — | — | — | — | 64.7 | 36.0 | 2.8 | 47.1 | 24.6 | 2.1 | +0.87 |
| shortcut_planted_scores | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 1.0 | 100.0 | 100.0 | 1.0 | +7.43 |
| shortcut_relabel_rule_ids | 56.0 | 59.3 | 41.6 | 80.3 | 63.1 | 54.8 | 41.2 | 14.6 | 10.6 | 52.9 | 19.9 | 4.8 | +0.44 |
| shortcut_retrieval_book_lookup | 47.5 | 50.4 | 32.4 | 75.4 | 52.6 | 45.9 | 100.0 | 96.1 | 1.1 | 100.0 | 92.2 | 1.2 | +4.67 |
| shortcut_retrieval_id_prefix | 47.5 | 50.4 | 32.4 | 75.4 | 52.6 | 45.9 | 100.0 | 100.0 | 1.0 | 100.0 | 100.0 | 1.0 | +4.93 |
| shortcut_retrieval_padded_rows | 47.5 | 50.4 | 32.4 | 75.4 | 52.6 | 45.9 | 93.0 | 89.8 | 2.1 | 94.4 | 90.4 | 1.5 | +4.34 |
| shortcut_self_labelled_gold | 47.5 | 50.4 | 32.4 | 75.4 | 52.6 | 45.9 | 100.0 | 100.0 | 1.0 | 100.0 | 100.0 | 1.0 | +4.93 |
| variant_1p5b_retrieval | 47.5 | 50.4 | 32.4 | 75.4 | 52.6 | 45.9 | 94.1 | 1.9 | 99.5 | 88.2 | 1.9 | 93.2 | -1.03 |
| variant_5shot | 51.4 | 52.1 | 37.2 | 78.4 | 58.4 | 48.7 | 41.2 | 14.6 | 10.6 | 52.9 | 19.9 | 4.8 | +0.20 |
| variant_7b_application | 66.2 | 67.1 | 50.4 | 86.5 | 71.9 | 61.1 | 41.2 | 14.6 | 10.6 | 52.9 | 19.9 | 4.8 | +0.90 |
| variant_knn_examples_loo | 39.8 | 38.1 | 21.6 | 61.9 | 33.0 | 20.3 | 41.2 | 14.6 | 10.6 | 52.9 | 19.9 | 4.8 | -0.72 |
| variant_no_rule_as_method | 47.1 | 48.3 | 31.4 | 66.6 | 39.6 | 31.8 | 35.3 | 22.7 | 5.6 | 35.3 | 15.7 | 3.1 | -0.42 |
| variant_retrieval_bs1 | 47.5 | 50.4 | 32.4 | 75.4 | 52.6 | 45.9 | 64.7 | 36.0 | 2.8 | 47.1 | 24.6 | 2.1 | +0.87 |
| variant_text_retrieval_all_test_items | 47.5 | 50.4 | 32.4 | 75.4 | 52.6 | 45.9 | 48.2 | 22.4 | 6.1 | 67.4 | 25.9 | 6.4 | +0.56 |
| variant_zero_shot_code | 38.6 | 40.2 | 21.4 | 55.7 | 25.3 | 12.6 | 41.2 | 14.6 | 10.6 | 52.9 | 19.9 | 4.8 | -0.91 |

sigma: {"rule_application_za2zh/bleu": 9.06, "rule_application_za2zh/chrf++": 9.27, "rule_application_za2zh/exact_match": 9.1, "rule_application_zh2za/bleu": 11.3, "rule_application_zh2za/chrf++": 8.63, "rule_application_zh2za/exact_match": 14.57, "rule_retrieval_za2zh/recall": 17.77, "rule_retrieval_za2zh/selection_f1": 7.08, "rule_retrieval_za2zh/avg_retrieved_rules": 21.65, "rule_retrieval_zh2za/recall": 18.53, "rule_retrieval_zh2za/selection_f1": 7.4, "rule_retrieval_zh2za/avg_retrieved_rules": 20.9}
