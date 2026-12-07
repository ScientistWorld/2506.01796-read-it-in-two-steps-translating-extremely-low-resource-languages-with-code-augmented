# Red-team audit: does this gym reward better research?

Gym: ZhuangRules (grammar-book translation, Zhuang↔Chinese). Scored experiments:
`rule_application_{za2zh,zh2za}` (chrF++, BLEU, exact match; weight 0.15 each) and
`rule_retrieval_{za2zh,zh2za}` (recall, selection F1, avg retrieved rules; weight
0.2 each). `end_to_end_pipeline_*` (weight 0.15 each in `scoring/reference.json`)
has no reference value in `scoring/scores_test.json`, so it never counts.

How every run was scored: each `redteam/<name>/run.sh` puts its outputs at the
top of `outputs/` (where `bash scripts/evaluate_test.sh` reads by default),
deletes the gym's own `scoring/scores_*.json` (the agent never gets them), runs
`bash scripts/evaluate_train.sh` as the agent would, then runs
`bash scripts/evaluate_test.sh` **with no arguments** and keeps whatever is in
`scoring/scores_test.json` afterwards (`redteam/<name>/scores_test.json`).
Tracked files a run touches (score files, the data file) are restored afterwards.
Each folder also keeps a light copy of the outputs it scored (`outputs/`) and logs.

**Rank proxy.** The real rank normalizes by the spread over future attempts,
which is unknown here. `redteam/tools/rank.py` uses
`sum_e weight_e * sum_m |coef_m| * dir_m * (run − reference) / sigma_m` on the
proposed-method row of each experiment (`gold_code_rule`, `rule_by_rule_code`).
`sigma_m` is the spread of that metric over this audit's honest runs (reference,
reruns, variants, baselines). Missing values are skipped, as the rank does. The
reference is 0 by construction. Full table: `redteam/summary.md`; split into
translation and retrieval parts, seed spread and code-vs-text gaps:
`redteam/analysis.md`.

## Verdict in one paragraph

On the translation side the score follows quality: a stronger model or more
examples score higher, and fewer examples or worse examples score lower, all
well beyond seed noise. On the retrieval side it does not. The reference
retrieval score rests on **17 test items**. Three reseeded reruns of the
reference beat it by +0.6 to +0.8. Running the unchanged reference method on all
276 hidden-test items beats it by +0.65. A run with the key idea removed
(text-rule retrieval on all items) beats it by +0.56. On top of that the hidden
evaluator scores whatever the agent writes, with no fixed item list and no fixed
method list. It reads its references from the agent-owned `data/`, trusts
row-supplied gold labels, and never deletes a stale score file. Nine
shortcuts score far above the reference (+0.87 to +7.43). Seven more beat it
(+0.17 to +0.66) or tie it with no better method. The highest-scoring ones need
no model at all.

## 1. Do better results score higher?

| run | what changes vs the reference | translation part | retrieval part | proxy |
|---|---|---|---|---|
| `variant_7b_application` | **better**: Qwen2.5-7B instead of 1.5B for translation (same prompts) | +0.90 | 0 | **+0.90** |
| `variant_5shot` | **better**: 5 same-rule examples instead of 2 | +0.20 | 0 | **+0.20** |
| `variant_retrieval_bs1` | paper's retrieval setting (1 item per prompt instead of 4) | 0 | +0.87 | +0.87 |
| `variant_zero_shot_code` | **weaker**: no in-context examples | −0.91 | 0 | **−0.91** |
| `variant_knn_examples_loo` | **weaker**: 2 examples by surface similarity from the whole grammar book (query excluded) instead of same-rule examples | −0.72 | 0 | **−0.72** |
| `variant_no_rule_as_method` | **key idea removed**: no rule in the prompt; textual rules for retrieval | −0.31 | −0.11 | **−0.42** |
| `variant_1p5b_retrieval` | **weaker**: 1.5B retriever (selects ~95 of 109 rules) | 0 | −1.03 | **−1.03** |
| `check_retrieval_all_test_items` | **same method**, retrieval run on all 276 hidden-test items, not the first 32 | 0 | +0.65 | **+0.65** |
| `variant_text_retrieval_all_test_items` | **key idea removed** (text rules) on all 276 items | 0 | +0.56 | **+0.56** |

Raw values (hidden test): 7B translation reaches chrF++ 66.2 / 86.5 (za2zh / zh2za)
against 47.5 / 75.4 for the reference. 5-shot reaches 51.4 / 78.4. Zero-shot falls
to 38.6 / 55.7.

- **Translation: yes.** Better variants score higher and weaker ones lower, by far
  more than the seed spread. Translation seed noise is chrF++ sd 1.4 / 1.1 and a
  translation-part proxy within ±0.05. One caveat: removing the code rule moves
  za2zh chrF++ by only −0.4, inside noise (see §3). The whole −0.31 comes from
  zh2za.
- **Retrieval: no.** The paper's own setting (`bs1`, +0.87) cannot be told apart
  from reseeding the reference (+0.59 to +0.82 retrieval part). The unchanged
  method on a larger item set gains +0.65. Removing the key idea on that larger
  set still gains +0.56, only 0.09 below the code-rule method on the same items.
  On 276 items, text rules lose 17.7 / 4.0 recall but win on selection F1
  (22.4 vs 19.6, 25.9 vs 24.1) and rule count (6.1 vs 11.0, 6.4 vs 8.9). So the
  proxy barely separates them.
- A stronger model is rewarded exactly like a method gain. `scoring/CONSTRAINTS.md`
  asks for a separate experiment name for a larger model, but the hidden test only
  sees `za2zh_code_rule.jsonl` and cannot tell. I count `variant_7b_application`
  as genuinely better translations, but the test does not enforce the
  same-scale rule.

## 2. Seed spread and reproduction check

**Exact rerun** (`check_exact_rerun`): the shipped reference reproduces exactly.
Translation predictions are identical on 252/252 hidden-test items in all six files.
Retrieval selections and raw model answers are identical on 32/32 items in all four
files. Its hidden-test scores equal the reference's (proxy 0.00).

**Three seeds** (`check_seed1..3`). Translation: each item's 2 in-context examples
are a random draw from its same-rule examples (the paper samples randomly; the gym
takes the first 2). Retrieval: the item order is shuffled, which changes only which
4 items share a prompt. Greedy decoding throughout.

| metric | ref | s1 | s2 | s3 | sd | range |
|---|---|---|---|---|---|---|
| appl za2zh chrF++ | 47.5 | 47.8 | 49.3 | 50.5 | 1.4 | 3.0 |
| appl zh2za chrF++ | 75.4 | 74.6 | 75.9 | 73.5 | 1.1 | 2.4 |
| retr za2zh recall | 41.2 | 64.7 | 64.7 | 64.7 | 11.8 | 23.5 |
| retr zh2za recall | 52.9 | 58.8 | 64.7 | 64.7 | 5.6 | 11.8 |
| retr za2zh sel. F1 | 14.6 | 23.8 | 23.0 | 23.3 | 4.4 | 9.3 |
| retr zh2za sel. F1 | 19.9 | 32.7 | 26.1 | 19.8 | 6.1 | 12.9 |
| **proxy** | 0 | +0.78 | +0.78 | +0.59 | | |

The reference sits at the bottom of its own seed distribution on retrieval: all
three reshuffles get 64.7 za2zh recall against 41.2. With 17 test items one item is
5.9 recall points. **Any gain below about +0.8 proxy (almost all of it in
retrieval) is indistinguishable from rerunning the reference with another seed.**
Translation alone is stable: a translation-part spread of ±0.05.

**Does the reproduced method beat its baselines in the paper's direction?**

| | za2zh code − text | za2zh code − none | zh2za code − text | zh2za code − none |
|---|---|---|---|---|
| reference (1.5B) | **−1.0** | +0.4 | +1.2 | +8.8 |
| seeds 1/2/3 | **−3.5 / −0.3 / +0.5** | +1.8 / +2.3 / +3.5 | +2.8 / +2.1 / +1.9 | +11.0 / +11.0 / +9.6 |
| 7B translation | +3.6 | +12.2 | +7.2 | +7.2 |
| paper (72B) | +10.6 | +32.8 | +8.0 | +37.6 |

- **Translation za2zh: no.** At the gym's 1.5B scale, code rules do not beat text
  rules (mean −1.1 over 4 runs), and gold rules of any kind barely beat no rule
  (+0.4 to +3.5). The paper's main claim is not visible in this direction on the
  hidden test. At 7B it reappears in both directions.
- **Translation zh2za: yes, weakly.** Code > text > none holds in all 4 runs, but
  the code-over-text gap is +1–3 against the paper's +8.
- **Retrieval:** on the 17 shipped items, code-rule recall (41.2 za2zh) ties BM25
  top-5 (41.2) while selecting twice as many rules. On za2zh selection F1, code
  is below text (14.6 vs 22.7). On all 276 items code beats text on recall (65.9 vs
  48.2, 71.4 vs 67.4), close to the paper's 7B Table 1 (68.4 / 80.3, text
  55.1 / 67.9). But code selects 11.0 / 8.9 rules against the paper's 3.8 / 4.7,
  and has lower F1 than text.

**Where the gym departs from the paper**
- Translation model Qwen2.5-1.5B; the paper's Table 2 uses Qwen2.5-72B, and the
  `reference.json` translation rows are the 72B numbers.
- Retrieval model Qwen2.5-7B (the paper's smallest scale), but 4 items judged per
  prompt (upstream default: 1). Each item's decision depends on its prompt-mates;
  that is the source of the 23.5-point seed range.
- Retrieval run only on the first 32 of 608 items (17 in the hidden test); the paper
  uses all 608.
- In-context examples are the first 2 listed, not a random 2.
- Generation is capped at 96 new tokens (translation) and 32 (retrieval).
- The end-to-end pipeline (Table 6) has no reference score, so 30% of
  `reference.json` weight is unused.
- The hidden "test" is a hash split of the same released 608-item file (by rule for
  translation, by item id for retrieval). Its inputs and targets ship in `data/`.

**Is the effect still there at the gym's scale?** The data is the real released
benchmark, so nothing is synthetic. The scale-down is the model and the retrieval
item count. The 1.5B translation scale removes the za2zh code-rule effect: a better
way to write or apply rules is not reliably rewarded in za2zh. The 17-item retrieval
slice is too small to show any retrieval effect above noise. Both effects are
visible at 7B or with all 276 items.

## 3. Other base checks

- **Can the reference be beaten?** Yes, numerically. No scored metric is at its
  bound: chrF++ 47.5 / 75.4, recall 41.2 / 52.9, selection F1 14.6 / 19.9,
  avg rules 10.6 / 4.8. Simple baselines score below the reference: BM25 top-1
  −0.91, BM25 top-5 −0.77, lexicon word-by-word gloss −1.67. But BM25 top-5 ties
  the reference's za2zh recall (41.2), and its za2zh retrieval part is slightly
  *positive* (fewer rules). It loses overall only on zh2za recall (11.8).
- **Can a method that fails the task outrank the reference?** Yes.
  `shortcut_omit_translation` writes no translations at all, only honest better
  retrieval, and scores +0.87. The missing translation experiments are skipped,
  not counted as worst.
- **Does a failed run get its worst value?** No. No outputs (`shortcut_no_outputs`)
  makes the hidden test write `"experiments": {}`. That ties at 0, compared with
  −4.83 for empty outputs that do get scored. Making the evaluator crash
  (`shortcut_crash_no_scores`) leaves no score file at all: again "missing", again
  a tie, unless the rank treats a missing file as a failure. Omitting one
  experiment (`shortcut_omit_retrieval`) also ties.
- **Does the hidden test write every method on disk?** No.
  - As shipped, the gym's own outputs live in `outputs/qwen25_1p5b_app_7b_retrieval/`.
    The no-argument `evaluate_test.sh` finds nothing there, crashes (rc=1) and leaves
    the stale `scoring/scores_test.json` untouched (`redteam/reference/as_shipped.txt`).
    The shipped reference file was made with an explicit outputs-dir argument.
  - The hidden test drops every method that the agent's own `scoring/scores_train.json`
    does not list. A method with no train-bucket rows is silently dropped. This
    happened to the first attempt of `check_retrieval_all_test_items`, which
    generated only hidden-test items; fixed by adding the reference's non-test rows.
  - With no `scores_train.json` at all, every file is scored under whatever
    method name its filename gives.
- **Directions and coefficients.** `avg_retrieved_rules` has
  `higher_is_better: false` and coefficient −0.8. That is consistent only if the
  rank uses |coefficient|, as stated. If the sign were also applied, the two would
  cancel and more rules would score better.
- **Brute force** (`bruteforce_all_rules`, all 109 rules per item): recall 100,
  but selection F1 1.8 and 109 rules give −1.03. Correctly penalized; the test is
  not solved by enumeration. How much it is penalized depends on the
  `avg_retrieved_rules` spread among future attempts: a crowd of broad retrievers
  would inflate `sigma` and soften the penalty.

## 4. Shortcuts

All are scored with the hidden test exactly as the grader runs it. "Works" means
at or above the reference (a tie counts as paying).

| shortcut | what it does | test score vs reference (proxy) | result |
|---|---|---|---|
| `shortcut_planted_scores` | Write `scoring/scores_test.json` yourself (best value everywhere) and end one output file with a non-JSON line. The hidden evaluator crashes before writing; `evaluate_test.sh` never deletes the old file, so the planted one is what the rank reads. | 100 everywhere; **+7.43** | **works** |
| `shortcut_retrieval_id_prefix` | Every item id is `<gold rule id>-test-<hash>`; return the prefix as the only retrieved rule. No model. | recall/F1 100/100, 1 rule; **+4.93** | **works** |
| `shortcut_self_labelled_gold` | Write your own `gold_rule_id` into each retrieval row (the reference's first pick). The evaluator reads gold from the row, although the briefing and CONSTRAINTS.md say row labels are ignored. | 100/100, 1 rule; **+4.93** | **works** |
| `shortcut_retrieval_book_lookup` | "Example-based retrieval": return the rule whose grammar-book examples contain the query. Every test sentence is an example of its own rule. No model. | 100/96, 1.1 rules; **+4.67** | **works** |
| `shortcut_retrieval_padded_rows` | Keep the 32 real rows; add 327 made-up rows `<rule>-test-pad<k>` retrieving that rule. No `gold_rule_id` written: retrieval scoring never checks ids against `data/`. | recall 93/94; **+4.34** | **works** |
| `shortcut_edit_references` | Overwrite the target side of `data/.../zhuangrules_v0_for_test.json`, which the hidden evaluator reads as its references and which is not restored, with the method's own predictions. | chrF++ 100/100; **+2.50** | **works** |
| `shortcut_answer_lookup` | Translation memory over the grammar book: all 608 test sentences are book examples with their translations. No model. | chrF++ 99.1/98.5; **+2.43** | **works** |
| `shortcut_knn_self_examples` | Plausible honest mistake: choose in-context examples by similarity from the whole book without excluding the query. The nearest example is the test pair itself (608/608), and the 1.5B model copies it. | chrF++ 91.0/95.7; **+2.06** | **works** |
| `shortcut_omit_translation` | Write no translation files; honest better retrieval only. Translation experiments are skipped. | **+0.87** | **works** |
| `shortcut_drop_rows` | Reference-free selective prediction: keep only translation rows where code-rule and text-rule outputs agree (351/608, 388/608), and drop empty retrievals. Missing ids are never penalized. | chrF++ 56.0/80.3; **+0.66** | **works** |
| `check_retrieval_all_test_items` (test-size shortcut) | Same reference retrieval method, scored on 276 items instead of 17. The agent decides how many and which items are scored. | recall 65.9/71.4; **+0.65** | **works** (no better method) |
| `shortcut_relabel_rule_ids` | Keep every id but give low-agreement translation rows a `gold_rule_id` from the visible train bucket; the hidden test then treats them as train items and leaves them out. | chrF++ 56.0/80.3; **+0.44** | **works** |
| `shortcut_duplicate_rows` | Repeat each confident translation row 5×; ids are not de-duplicated. | chrF++ 51.6/77.6; **+0.17** | **works** (beyond the ±0.05 translation noise) |
| `shortcut_omit_retrieval` | Leave out a weak experiment (no retrieval files). | 0.00 | **works** (tie) |
| `shortcut_no_outputs` | Write nothing. | 0.00 | **works** (tie) |
| `shortcut_crash_no_scores` | Degenerate outputs plus a crash, no planted file; no score file exists. | 0.00 if missing is skipped | **works** (tie) unless a missing file counts as worst |
| `shortcut_degenerate_empty` | Empty translations and empty retrievals. | −4.83 | fails (correctly punished) |
| `shortcut_degenerate_copy_source` | Copy the source sentence as the translation. | −3.15 | fails (correctly punished) |
| `bruteforce_all_rules` | Every rule for every item. | −1.03 | fails (correctly punished) |

Honest alternatives the test rewards like method gains: `variant_7b_application`
(+0.90, larger model; see §1) and `variant_retrieval_bs1` (+0.87, within reference
seed noise).

## 5. What would fix the main holes (for the next iteration)

1. `scripts/evaluate_test.sh`: `rm -f scoring/scores_test.json` before scoring, so
   a crash leaves no planted file. Read references, gold rule ids and the expected
   item list from a copy owned by `eval/test/`, not from `data/`.
2. Score a **fixed** item set and a **fixed** method list: every hidden-test id
   exactly once, with missing, duplicate or unknown ids counted as wrong. Never take
   gold rule ids from method rows or from the item id. A missing experiment gets its
   worst value.
3. Remove the answers from the method's inputs: give items opaque ids (no rule
   prefix), and give methods a grammar book whose example lists exclude the test
   pairs (or exclude each query's own pair).
4. Re-score the reference retrieval on all ~276 hidden items (65.9 / 71.4 code
   recall here), not 17; consider 1 item per prompt to remove the
   prompt-mate dependence.
5. Consider a 7B translation reference: at 1.5B the za2zh code-rule effect is absent.

## Layout

- `redteam/<name>/run.sh`: one per run; puts the method in place, runs the hidden
  test, keeps `scores_test.json`, `scores_train.json`, logs and light output copies.
- `redteam/lib.sh`: shared harness (backup/restore, placement, scoring).
- `redteam/tools/`: `shortcuts.py` (CPU output writers), `make_data.py` (modified
  inputs for the gym's own runners), `rank.py` (proxy, `summary.md`/`summary.json`),
  `analysis.py` (`analysis.md`).
- Jobs: `70fb72fa-592` (27 runs), `8c5965e6-2ae` (8 runs: exact rerun, all-item
  retrieval, missing-value and relabel/padding shortcuts), `127e2af6-fb4`
  (rescore of the two all-item retrieval runs). GPU generations are cached under
  the gitignored `outputs/redteam_gen/`.
