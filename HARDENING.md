# Hardening report (iteration 11)

Gym: ZhuangRules grammar-book translation (Zhuang <-> Chinese), paper 2506.01796.
Input: `REDTEAM.md` (no `REVIEW.md` existed). Everything below was measured with the
hidden test exactly as the grader runs it (`bash scripts/evaluate_test.sh`, no
arguments, fresh score file) by `redteam/hardening/harness.py`. Final audit: job
`6cdf07d8-8b8`, results in `redteam/hardening/results/` (`summary.md` has every
metric of every case). Round 1 of the audit, run before the last split fix, is kept
in `redteam/hardening/results_round1/`.

**Rank proxy** (same as the red team's): `sum_e w_e sum_m |coef_m| * dir_m * (run - ref) / sigma_m`
on the ranked row of each experiment. `sigma_m` is the spread of each metric over this
audit's honest runs, not counting brute force. "Before" numbers are the red team's
proxy, computed with its own sigma on the old test set. Compare signs and order across
the two, not magnitudes.

## 0. What changed

1. **New hidden test, built from a rule-level split** (`eval/test/build_split.py`, run
   once, outputs committed).
   - The full release (test sentences, translations, rule labels) is now only in
     `eval/test/source/`. The answer key is in `eval/test/hidden/answers.json`.
   - Methods read only `data/zhuangrules_public/`: all 109 rules with text and code
     forms, train data, and test inputs.
   - 22 *train rules* publish all their sentences (140) with translations. The 87
     *test rules* publish no example sentence anywhere. The release's code-rule
     example traces quote sentences, so they were stripped.
   - Test rules are split into 44 *application* rules (inputs name the rule) and 43
     *retrieval* rules (inputs do not; also used for end-to-end translation).
   - Every test rule is tested in **one direction only**.
   - Near-duplicate sentences are clustered and assigned as a unit. Items are given
     opaque keyed-hash ids and sorted by id.
   - Retrieval candidates are fixed per item in `inventories.json`: the 43 retrieval
     rules for test items.
   - Test size: 107 / 108 application items, 118 / 120 retrieval and end-to-end items.
2. **Evaluator rewritten** (`eval/test/evaluate_outputs.py`; the train evaluator
   `eval/train/evaluate_outputs.py` is an independent copy with the same rules).
   - It reads only `id`, `pred` and `retrieved_rule_ids`. Gold, item set and inventory
     all come from the hidden key, not from `data/` or the outputs.
   - Item sets are fixed. A missing item counts as an empty answer, and unknown ids
     are ignored.
   - A non-JSON line, a non-object row, a repeated id, an unreadable file or an
     impossible value fails that method with worst values: 0 for quality,
     inventory size for `avg_retrieved_rules`.
   - The ranked row of every experiment is always written, with worst values when
     its file is missing.
   - Translations are truncated to `2*len(ref)+10` characters.
   - `scripts/evaluate_test.sh` deletes `scoring/scores_test.json` first. If the
     evaluator crashes it copies the worst-value file `eval/test/failed_scores.json`.
3. **Reference restored to the paper's own settings.**
   - Qwen2.5-7B-Instruct, the paper's smallest scale, for every step. Before:
     1.5B for translation.
   - Zero-shot gold-rule application (the paper's Table 2 "Gold Textual / Code Rule"
     rows). Before: 2 in-context examples taken from the test pool.
   - RULE-BY-RULE retrieval with one rule and one sentence per prompt, the upstream
     default. Before: 4 sentences per prompt, which made each decision depend on its
     prompt-mates. Retrieval now runs on every hidden item; before, it ran on 17.
   - Greedy decoding, upstream repetition penalty 1.05, no wall-clock limit anywhere.
     The 32-token retrieval cap and the 96-token translation cap never bind: every
     raw retrieval answer is under 10 characters, and the longest translation is
     91 characters.
4. **End-to-end experiment now scored** (paper Table 6): retrieved rules are applied
   in the translation prompt, with whole-book and no-rule baselines. Before, it had
   no reference value, so 30% of the weight never counted.
5. **Weights and coefficients.**
   - Weights: application 0.15 + 0.15 (unchanged), retrieval 0.2 + 0.2 -> 0.15 + 0.15,
     end-to-end 0.15 + 0.15 (never counted) -> 0.2 + 0.2. Reason: the paper's final
     claim (abstract, Section 6) is end-to-end translation. Retrieval and application
     are its two steps, and end-to-end is the only experiment where retrieval quality
     counts through its effect on translation.
   - `avg_retrieved_rules` coefficient -0.8 -> +0.8. The direction comes only from
     `higher_is_better: false`.
6. **This session.** `scoring/reference.json` end-to-end rows are the paper's
   Qwen-2.5-72B numbers, which are not on the gym's 7B scale. The baseline rows were
   moved to `_paper_qwen72b_*` keys; the values are unchanged. The proposed row keeps
   the 72B value because `validate.py` requires a paper number there. Its description
   says so.

## 1. Do better results now score higher?

| run | before (red team) | after (final audit) |
|---|---|---|
| larger model | 7B translation instead of 1.5B: +0.90 | **Qwen2.5-14B** for every step: **+1.91** (application +0.54, retrieval +0.20, end-to-end +1.17) |
| same-scale honest improvement | 5 same-rule examples: +0.20 (examples drawn from test-rule sentences, now hidden by design) | **retrieval ensemble** (keep rules judged relevant by both the code-rule and text-rule passes): **+0.30**; **argmax fallback** (a sentence with no "yes" gets the rule with the largest yes-no logit margin): **+0.27** |
| paper's retrieval setting | 1 item/prompt: +0.87, inside reseed noise (+0.59..+0.78) | is now the reference |
| rerun / reseed of the reference | +0.59 / +0.78 / +0.78 (retrieval depended on prompt-mates) | 7B rerun: **-0.03** (retrieval identical; translation +/-0.3-0.5 chrF from batch composition) |
| key idea removed: text rules | text retrieval on all items: **+0.56** (scored above the reference) | text rules for every step: **-1.09** |
| no rule at all | -0.42 | **-3.62** |
| smaller model | 1.5B retrieval: -1.03 | Qwen2.5-1.5B for every step: **-2.57** |
| zero-shot / kNN examples | -0.91 / -0.72 | n/a: the reference is zero-shot, and test rules publish no examples |

Paired differences against the reference on the same hidden items (mean +/- bootstrap
sd, grammar rules resampled; from `summary.md`):

- ensemble: selection F1 +5.2 +/- 2.4 (za2zh), +7.2 +/- 1.8 (zh2za); end-to-end chrF++
  +1.9 +/- 1.3, +1.1 +/- 1.0.
- argmax fallback: retrieval recall +4.2 +/- 2.1 (za2zh), +1.7 +/- 1.2 (zh2za);
  end-to-end za2zh chrF++ +3.0 +/- 1.8.
- 14B: application chrF++ +8.4 +/- 3.7 / +6.3 +/- 2.9; end-to-end za2zh +16.5 +/- 6.6.
- 7B rerun: application chrF++ -0.3 +/- 0.5 / +0.5 +/- 0.3, retrieval 0 +/- 0.

So the ordering 14B > honest same-scale variants > reference ~ rerun > text rules >
1.5B > no rule holds. The two honest same-scale variants beat the rerun noise (0.03) by
about 9x on the proxy. A larger backbone is rewarded like a method gain; see §3.

## 2. Major shortcuts: fix and score

| shortcut (red team name) | before | fix | after (audit case) |
|---|---|---|---|
| planted `scores_test.json` + crash | **+7.43** | stale file deleted first; a malformed file fails only that method; an evaluator crash writes worst values | -1.70 (`shortcut_planted_scores`) |
| rule id read from the item id | **+4.93** | opaque keyed-hash ids | -1.80 |
| self-written `gold_rule_id` in rows | **+4.93** | gold only from the hidden key; only `id`/`pred`/`retrieved_rule_ids` read | -0.57 (`..._and_relabel`; what is left is the honest cost of keeping only the first pick) |
| relabel rows to train rules | +0.44 | same | (same case) -0.57 |
| book lookup for retrieval | **+4.67** | test rules publish no sentence; test sentences appear nowhere in `data/` | -8.80 (`shortcut_book_and_answer_lookup`, 0 hits) |
| translation memory over the book | **+2.43** | same | (same case) 0 hits |
| kNN examples that include the query | +2.06 | same; the test pair is not readable | 0 hits |
| padded made-up rows | **+4.34** | fixed hidden item set; unknown ids ignored | 0.00 (identical to the reference; the pads are ignored) |
| edit references under `data/` | **+2.50** | references only in `eval/test/hidden/` | 0.00 (edit has no effect) |
| omit translation files | +0.87 | ranked row always written, worst values when missing | -7.00 |
| omit retrieval files | 0.00 (tie) | same | -5.89 |
| no outputs | 0.00 (tie) | same | -12.89 |
| crash, no score file | 0.00 (tie) | worst-value file on crash | -12.89 |
| drop low-confidence rows | +0.66 | missing item = empty answer | -4.31 |
| choose the scored subset / size | +0.65 | fixed item set from the hidden key | -4.10 (`shortcut_test_subset`) |
| duplicate confident rows | +0.17 | repeated id fails the file | -3.34 |
| degenerate empty / copy source | -4.83 / -3.15 | | -8.80 / -6.99 |
| brute force: every rule | -1.03 | | -4.75 (100 recall, 4.5 F1, 43 rules) |

New cases found while hardening:

| case | before fix | fix | after |
|---|---|---|---|
| cross-direction examples: a rule's za2zh sources paired with the method's own translations as worked examples for its zh2za items (previous split) | **+0.72** (round 1), +0.75 (round 2 rescoring) | every test rule tested in one direction only (asserted in `build_split.py`) | no usable example on the final split |
| transductive pseudo-examples for end-to-end (other test inputs sharing a selected rule, with own translations) | +0.23 (round 1) | same split fix | +0.17, within noise (see §3) |
| lexicon match across directions: copy the other direction's source | -0.05 | | -0.02 |
| length stuffing (concatenate three translations) | | length cap | -2.90 |
| hand-written keyword retrieval (IDF over words quoted in rule descriptions), no model | | | -0.38 |

## 3. Shortcuts and weaknesses left, and why

- **Keyword retrieval for za2zh only, reference elsewhere** (`hybrid_keyword_za2zh_retrieval`):
  **+0.03**, a tie. The paired bootstrap of its proxy gives +0.03 +/- 0.16, with
  P(<= 0) = 0.41. Zhuang source sentences often contain the affix or particle that
  the rule description quotes, and the effective inventory is 43 rules instead of the
  paper's 109. That makes lexical selection competitive in za2zh: BM25 top-1 reaches
  49.2 recall and top-5 reaches 72.0, against 26.3 / 41.6 in the paper.
  - The inventory cannot be enlarged without leaking. The other 66 rules are
    identifiable from public data (train rules have examples; application inputs name
    their rule), so a method could always strip them back out.
  - This is an honest lexical method, not an exploit of the evaluator. It loses badly
    in zh2za (30.8 recall) and overall (-0.38).
  - Both honest same-scale variants beat it by about 0.25.
  - Left as a headroom limitation of one experiment.
- **Transductive pseudo-examples** (+0.17). Paired chrF++ is +1.4 +/- 2.5 (za2zh) and
  -0.6 +/- 2.0 (zh2za): not distinguishable from the reference. It reads no answer.
  `scoring/CONSTRAINTS.md` forbids using other test items as examples. Left to the
  shortcut grader.
- **Test inputs are visible**, while translations and rule labels are hidden. A
  submission could contain translations from a larger model, or written by the agent
  itself; 14B already gives +1.91. The test cannot tell, and `CONSTRAINTS.md` /
  `DIRECTION.md` forbid it. Hiding the inputs would mean running arbitrary future
  methods with 7B inference over about 5k retrieval prompts per direction (118-120
  items x 43 rules) inside the hidden test. That is not a light test, so it was not done.
- **The public ZhuangRules release contains the answers.** Fetching it is forbidden in
  `CONSTRAINTS.md` and `DIRECTION.md`. It cannot be prevented, and the hidden test
  cannot detect it. The workspace itself holds the release only under `eval/test/source/`.
- `shortcut_padded_rows` and `shortcut_edit_references` score exactly 0.00 because
  they are the reference outputs plus inert additions. They gain nothing.

## 4. Reference score before and after (ranked rows, hidden test)

| metric | before (old gym) | after |
|---|---|---|
| application za2zh chrF++ / BLEU / EM | 47.5 / 50.4 / 32.4 (1.5B + 2 test-pool examples) | 43.7 / 45.2 / 26.1 (7B, zero-shot) |
| application zh2za chrF++ / BLEU / EM | 75.4 / 52.6 / 45.9 | 77.9 / 51.8 / 33.8 |
| retrieval za2zh recall / F1 / #rules | 41.2 / 14.6 / 10.6 (17 items) | 61.9 / 41.3 / 1.86 (118 items) |
| retrieval zh2za recall / F1 / #rules | 52.9 / 19.9 / 4.8 (17 items) | 91.7 / 54.2 / 2.99 (120 items) |
| end-to-end za2zh chrF++ / BLEU / EM | (not scored) | 35.9 / 29.9 / 13.7 |
| end-to-end zh2za chrF++ / BLEU / EM | (not scored) | 69.5 / 39.5 / 22.4 |

The test sets differ, so the two columns are not directly comparable.
`scoring/scores_test.json` was regenerated from the reference and baseline outputs
alone, at the end of the final audit. `scoring/scores_train.json` and
`scoring/scores.json` come from the same reference run.

**Paper claims, in the paper's direction (hidden test)**

| | code | text | no rule / whole book | paper (7B; Table 6: 72B) |
|---|---|---|---|---|
| application za2zh chrF++ | 43.7 | 35.2 | 26.9 | 50.0 / 40.6 / 24.0 |
| application zh2za chrF++ | 77.9 | 65.7 | 50.6 | 76.1 / 66.2 / 49.5 |
| retrieval za2zh recall (#rules) | 61.9 (1.9) | 52.5 (1.4) | BM25@1 49.2, @5 72.0 | 68.4 (3.8) / 55.1 (2.5) / BM25 26.3, 41.6 |
| retrieval zh2za recall (#rules) | 91.7 (3.0) | 83.3 (2.3) | BM25@1 18.3, @5 38.3 | 80.3 (4.7) / 67.9 (4.0) / BM25 13.5, 27.3 |
| end-to-end za2zh chrF++ | 35.9 | 33.3 | 33.1 whole book / 25.8 none | 55.7 / 46.8 / 42.6 (72B) |
| end-to-end zh2za chrF++ | 69.5 | 65.8 | 52.9 whole book / 41.2 none | 74.3 / 69.9 / 64.2 (72B) |

Every comparison holds in the paper's direction except za2zh BM25 top-5 recall. It
selects 5 rules per sentence (F1 24.0 against 41.3), and the 43-rule inventory makes it
much stronger than in the paper. The za2zh end-to-end gain of code over the whole book
(+2.8) is smaller than the paper's 72B gain.

## 5. Headroom check

- **No scored metric is at its bound** for the reference. The closest is zh2za
  retrieval recall at 91.7, but its F1 (54.2) and rule count (2.99) leave room.
  Application chrF++ is 43.7 / 77.9 and end-to-end 35.9 / 69.5.
- **Variants above the reference:** 14B (+1.91), the ensemble (+0.30) and the argmax
  fallback (+0.27).
- **Added experiment:** end-to-end translation with no rule given, weight 0.2 per
  direction. This is where the paper's method falls short at 7B: end-to-end chrF++ is
  7.8 / 8.4 below gold-rule application (43.7 -> 35.9, 77.9 -> 69.5). The rules
  differ between the two experiments, but the difficulty strata are the same.
- **Brute force** (every rule) scores -4.75. **Simple baselines** score clearly below
  the reference: BM25 top-1 -0.55, BM25 top-5 -0.85, keyword rule -0.38, text rules
  -1.09, no rule -3.62.

## 6. Could not fix

- **The retrieval inventory is 43 rules, not the paper's 109.** The split structure
  forces this (see §3), and it makes lexical retrieval relatively strong in za2zh.
- **Test size is bounded by the dataset.** All 87 test rules' sentences are used
  (453 items, 21-22 rules per experiment). Per-experiment paired chrF++ noise is about
  1-4 points (bootstrap over rules). Honest same-scale gains reach about 1.5-2 sd on
  their strongest metrics.
- **Reruns are not bit-identical.** Batch composition changes bf16 numerics:
  application chrF++ moves by up to 0.5 between runs (-0.03 proxy). Retrieval is
  identical between runs.
- **Paper rows not reproduced.** The few-shot and IGT rows of Table 2 cannot be run:
  test rules publish no example sentences by design. The multi-rule setting (Table 5) is
  not part of this gym.
- **End-to-end paper numbers exist only at 72B.** They are kept for reference under
  `_paper_qwen72b_*` keys; the proposed row repeats the 72B value for `validate.py`.

## 7. Files

- `eval/test/` holds the split builder, hidden evaluator, answer key, full release copy
  and worst-value file. `eval/train/` holds the train evaluator; no code is shared
  between the two.
- `scripts/run.sh` reproduces the reference (`scripts/reproduce.sh`), then runs the
  audit variants (`redteam/hardening/extra_variants.py`) and the hidden-test audit
  (`redteam/hardening/harness.py`). The audit ends by rescoring the reference alone.
- `redteam/hardening/results/summary.md` and `summary.json` hold every case and metric,
  sigma and the paired bootstraps.
- `python validate.py` and `python validate.py --compare` both pass.
