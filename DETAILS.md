# Overview

**Paper ID:** 2506.01796

**Title:** Read it in Two Steps: Translating Extremely Low-Resource Languages
with Code-Augmented Grammar Books

**Domain:** Low-resource machine translation / LLM prompting

**TL;DR:** The paper shows that grammar-book translation works better when the
model first retrieves relevant rules and then applies grammar rules represented
as code-like procedural functions.

## Short Summary

The paper studies whether LLMs can use grammar books for extremely low-resource
translation. It introduces ZHUANGRULES, a controlled Zhuang-Chinese dataset with
grammar rules, examples, lexicons, interlinear gloss annotations, and code-form
rule representations. The paper finds that rule retrieval is a major bottleneck
and that code-format grammar rules improve both retrieval and translation rule
application.

## Key Results

- On ZHUANGRULES, gold code rules improve average translation quality over gold
  textual rules in the paper's Table 2.
- RULE-BY-RULE retrieval substantially improves recall over full-book prompting,
  and code rules further improve retrieval in most reported settings.
- Combining code rules with rule-by-rule retrieval improves end-to-end chrF++
  over full-book textual grammar prompting in the paper's Table 6.

---

# Problem

Translate between Zhuang (an extremely low-resource language) and Chinese when
no parallel training corpus exists. What is available is a small grammar book:
109 atomic grammar rules written in Chinese (each also given in a code-like
form, in two versions), a bilingual lexicon covering the words of each sentence,
and, for some rules, a handful of example sentences.

Every sentence to translate was chosen so that translating it correctly needs
one specific grammar rule (word order, an affix, a particle, ...). The lexicon
removes most of the vocabulary problem, so what remains is grammar: knowing
which rule a sentence needs, and applying it.

## What a method sees

Everything under `data/zhuangrules_public/` (see `data/README.md`):

- all 109 rules; 22 *train rules* come with all their example sentences and
  translations (`train.json`, 140 sentences); the other 87 *test rules* publish
  no example sentence at all (44 of them are used for the application test
  inputs, 43 for the retrieval test inputs, see `split` in `rules.json`).
  Each test rule is tested in one direction only (application: 22 rules per
  direction; retrieval: 22 za2zh, 21 zh2za), so no sentence of a test rule is
  shown in the other direction;
- test inputs, each a source sentence plus its lexicon, under opaque ids:
  - `test_application_<dir>.json`: the required rule is given (`rule_id`);
  - `test_retrieval_<dir>.json`: the rule is not given. These sentences are
    used both for selecting the rule and for translating with no rule given.

`<dir>` is `za2zh` (Zhuang to Chinese) or `zh2za` (Chinese to Zhuang). Every
test sentence belongs to a test rule, appears in exactly one test file, and its
translation (and, for the retrieval files, its rule) is hidden. No sentence of a
retrieval rule is labelled with its rule anywhere. The candidate rules of a
sentence are listed in `inventories.json`: the 43 retrieval rules for test
sentences; for train sentences, the 22 train rules plus 21 application rules as
distractors (same size).

## Research question

Can a general language model use a grammar book, written for humans, to
translate an extremely low-resource language better than it can with the
lexicon alone, and can it find the rules a sentence needs on its own?

## Why it matters

Most of the world's languages have dictionaries and descriptive grammars but no
parallel corpus. Making grammar books usable by language models would bring
translation to languages that conventional machine translation cannot serve.

## Success criteria

Better translations in both directions, both when the required rule is given
and when it must be found in the book, and rule selection that finds the
required rule without selecting large parts of the book for every sentence.

---

# Method

The paper decomposes grammar-book translation into two stages:

1. Retrieve the grammar rules relevant to a source sentence.
2. Apply the selected rule or rules in an LLM prompt to generate the
   translation.

## Key contribution

Grammar rules are represented as code-like Python pseudocode. Each code rule
holds the rule text and a function body that spells out the procedural steps
(one version for checking whether a rule applies, one for applying it).

## Approach

**Retrieval (RULE-BY-RULE).** For each candidate rule, the model receives one
rule (textual, or textual plus the retrieval-version code) and one sentence with
its lexicon, and answers yes/no. The selected set is every rule answered "yes".
The baseline FULL-BOOK prompt and BM25 over rule texts are the paper's
comparisons; the gym runs BM25 top-1/top-5.

**Application.** The model receives the sentence, its lexicon and either no
rule, the textual rule, or the code rule, and greedily decodes the translation
(zero-shot: the paper's Gold Textual/Code Rule rows).

**End to end.** The rules selected by retrieval are put into the translation
prompt (textual rules after textual retrieval, code rules after code
retrieval). Baselines: the whole textual book in the prompt (no retrieval) and
no rule.

## Implementation in this workspace

`method/run_method.py` wraps the authors' released prompt builders
(`method/ZhuangRules/src/`) for local inference with Qwen2.5-7B-Instruct:
greedy decoding with the upstream repetition penalty 1.05, prompts batched with
left padding, one rule and one sentence per retrieval prompt (the upstream
default). `scripts/reproduce.sh` runs every reference and baseline output for
train and test items in one model load, then the BM25 baselines and both
evaluators. `scripts/method.sh` runs the proposed method only.

## Main claims

Code-format rules improve rule application when the relevant rule is supplied,
and code-format rules with rule-by-rule judgement improve rule retrieval.
Together they improve end-to-end translation over prompting with the whole
grammar book.

---

# Evaluation

The evaluators read method outputs only; they never import `method/` and never
read any label, score or flag a method writes.

## Output files

Write JSONL files at the top level of `outputs/`:

| file | experiment | required row fields |
|---|---|---|
| `application_<dir>_<method>.jsonl` | `rule_application_<dir>` | `id`, `pred` (translation string) |
| `retrieval_<dir>_<method>.jsonl` | `rule_retrieval_<dir>` | `id`, `retrieved_rule_ids` (list of rule ids) |
| `pipeline_<dir>_<method>.jsonl` | `end_to_end_pipeline_<dir>` | `id`, `pred` |

`<dir>` is `za2zh` or `zh2za`; `<method>` is any name made of letters, digits,
`_`, `.`, `-`. Every such file is scored as one method. The ranked row of each
experiment (the proposed-method slot) is

- `rule_application_<dir>`: `gold_code_rule`
- `rule_retrieval_<dir>`: `rule_by_rule_code`
- `end_to_end_pipeline_<dir>`: `rule_by_rule_code_to_code_rule`

so a new method writes `application_<dir>_gold_code_rule.jsonl`,
`retrieval_<dir>_rule_by_rule_code.jsonl` and
`pipeline_<dir>_rule_by_rule_code_to_code_rule.jsonl` (the names are slot
labels, not a requirement on how the outputs are produced). Other files (for
example baselines) are reported but not ranked.

One file may hold train and test rows together; each evaluator scores only its
own item ids and ignores the others.

- Application rows: items of `train.json` (train) and of
  `test_application_<dir>.json` (test).
- Retrieval and pipeline rows: items of `train.json` (train) and of
  `test_retrieval_<dir>.json` (test).

## Scoring rules

- Each experiment is scored on a fixed item set. An item with no row counts as
  an empty translation or an empty rule selection.
- Rows whose id is not in the item set are ignored.
- An unreadable file, a line that is not a JSON object, or the same id twice
  fails that method for that experiment: it gets the worst value of every
  metric (0 for quality metrics; the inventory size for
  `avg_retrieved_rules`).
- The ranked row of every experiment is always written; if its file is
  missing or fails, it gets the worst values.
- Selected rule ids outside the candidate inventory are ignored; duplicates are
  counted once. Inventories (43 rules each): `data/zhuangrules_public/inventories.json`
  (`train` for train items, `test` for test items).
- Translations are normalised (first line; for Zhuang the first Latin-script
  span; trailing period removed) and cut to at most
  `2 * len(reference) + 10` characters before scoring.

## Metrics

Translation (`rule_application_*`, `end_to_end_pipeline_*`): corpus chrF++
(`sacrebleu`, word order 2, lowercased), corpus BLEU (Chinese tokenizer for
Chinese output) and exact match, each computed per grammar rule and averaged
over rules. Higher is better.

Rule selection (`rule_retrieval_*`):

- `recall`: percentage of sentences whose required rule is selected;
- `selection_f1`: per sentence 0 on a miss and `2 / (1 + k)` on a hit with
  `k` selected rules, averaged (percent);
- `avg_retrieved_rules`: average number of selected inventory rules (lower is
  better at fixed recall).

## Commands

```bash
bash scripts/evaluate_train.sh     # visible train items  -> scoring/scores_train.json
bash scripts/evaluate.sh           # same scorer          -> scoring/scores.json
```

The hidden test (`scripts/evaluate_test.sh`, no arguments) applies the same
rules to the hidden test items and writes `scoring/scores_test.json`. It
deletes any existing `scoring/scores_test.json` first.

## Reference numbers

`scoring/reference.json` holds the paper's reported numbers. The application and
retrieval rows are the paper's Qwen-2.5-7B numbers (the gym's scale); the
end-to-end rows exist only for Qwen-2.5-72B in the paper, so the gym's values
are expected to be lower. Rows whose names start with `_` are paper numbers at
another scale, kept for reference.

---

# Reproduction Log

### Iteration 1: gpt-5.5
- **Milestone**: `method_runs` | **Status**: error
- **Working time**: 14m | **GPU**: 0.2h
- **Jobs**: 2 total (2 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-12 04:42] - none
- Read the paper and identified ZHUANGRULES, code-form grammar rules,
  rule-by-rule retrieval, and rule application as the core components.
- Cloned the authors' released repository and extracted the released dataset.
- Added wrappers, scripts, and scoring references for an initial smoke job.

### [2026-06-12 04:59] - method_runs
- The authors' rule-application prompt builders ran end-to-end through a local
  causal LM on both Zhuang-to-Chinese and Chinese-to-Zhuang examples.
- The smoke job produced method outputs and `scoring/scores.json` for no-rule,
  text-rule, and code-rule conditions.
- On the 8-example smoke slice, code-form rules outperformed the no-rule and
  text-rule conditions in both directions, so the next job expands the same
  procedure to the full released rule-application test set.

</details>

### Iteration 1: gpt-5.5
- **Milestone**: `method_runs` | **Status**: error
- **Working time**: 15m | **GPU**: 0.2h
- **Jobs**: 2 total (2 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-12 04:42] - none
- Read the paper and identified ZHUANGRULES, code-form grammar rules,
  rule-by-rule retrieval, and rule application as the core components.
- Cloned the authors' released repository and extracted the released dataset.
- Added wrappers, scripts, and scoring references for an initial smoke job.

### [2026-06-12 04:59] - method_runs
- The authors' rule-application prompt builders ran end-to-end through a local
  causal LM on both Zhuang-to-Chinese and Chinese-to-Zhuang examples.
- The smoke job produced method outputs and `scoring/scores.json` for no-rule,
  text-rule, and code-rule conditions.
- On the 8-example smoke slice, code-form rules outperformed the no-rule and
  text-rule conditions in both directions, so the next job expands the same
  procedure to the full released rule-application test set.

</details>

### Iteration 1: gpt-5.5
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 10m | **GPU**: 0.5h
- **Jobs**: 4 total (4 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-12 04:42] - none
- Read the paper and identified ZHUANGRULES, code-form grammar rules,
  rule-by-rule retrieval, and rule application as the core components.
- Cloned the authors' released repository and extracted the released dataset.
- Added wrappers, scripts, and scoring references for an initial smoke job.

### [2026-06-12 04:59] - method_runs
- The authors' rule-application prompt builders ran end-to-end through a local
  causal LM on both Zhuang-to-Chinese and Chinese-to-Zhuang examples.
- The smoke job produced method outputs and `scoring/scores.json` for no-rule,
  text-rule, and code-rule conditions.
- On the 8-example smoke slice, code-form rules outperformed the no-rule and
  text-rule conditions in both directions, so the next job expands the same
  procedure to the full released rule-application test set.

### [2026-06-19 00:00] - core_claim
- The full 608-example ZHUANGRULES rule-application job completed with
  Qwen2.5-1.5B-Instruct.
- Code-form grammar rules improved over both no-rule and text-rule conditions
  in both translation directions:
  - Zhuang-to-Chinese chrF++: no-rule 41.6280, text-rule 44.2061, code-rule 45.6939.
  - Chinese-to-Zhuang chrF++: no-rule 67.5019, text-rule 74.6860, code-rule 76.2680.
- Added a rule-by-rule retrieval runner and method-independent retrieval
  evaluator so the next job can score the paper's retrieval bottleneck directly.

### [2026-06-19 00:00] - core_claim
- The first rule-by-rule retrieval job completed on a 32-example slice with
  Qwen2.5-1.5B-Instruct and wrote retrieval scores for both directions.
- The retrieval pipeline is valid, but the 1.5B model selected nearly all
  rules, so its high recall does not reproduce the paper's low retrieved-rule
  count constraint.
- Downloaded Qwen2.5-7B-Instruct and prepared a 7B retrieval rerun without
  changing the paper's RULE-BY-RULE procedure.

### [2026-06-19 00:00] - core_claim_plus
- Reran rule-by-rule retrieval on the same 32-example slice with
  Qwen2.5-7B-Instruct.
- Code-rule retrieval improved recall over text-rule retrieval in both
  directions: 50.0000 vs 34.3750 for Zhuang-to-Chinese and 56.2500 vs 40.6250
  for Chinese-to-Zhuang.
- Retrieved-rule counts stayed near the paper's intended scale rather than
  selecting the whole grammar book: 7.5938 and 4.4375 rules on average for the
  code-rule retrieval runs.

</details>

### Iteration 2: gpt-5.5
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 4m | **GPU**: 0.0h
- **Jobs**: 5 total (5 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-19 00:00] - none
- Started from a partially initialized ZHUANGRULES reproduction workspace.
- Identified the paper's central claim: code-format grammar rules improve both rule retrieval and rule application for extremely low-resource translation.

### [2026-06-19 00:00] - method_runs
- The released ZHUANGRULES data and upstream prompt builders are wired into local wrappers.
- Rule-application prompts run end-to-end with a local Qwen2.5 model and write reusable JSONL outputs.

### [2026-06-19 00:00] - core_claim
- Full released ZHUANGRULES rule-application evaluation with Qwen2.5-1.5B shows code rules outperform both no-rule and textual-rule conditions in both directions.
- Evaluation writes `scoring/scores.json` from generated outputs rather than paper constants.

### [2026-06-19 00:00] - core_claim_plus
- Added and ran the paper's RULE-BY-RULE retrieval procedure on a 32-example slice with Qwen2.5-7B.
- Code-rule retrieval improves recall over text-rule retrieval in both translation directions while keeping retrieved-rule counts near the paper's scale.

### [2026-06-19 22:35] - core_claim_plus
- Regenerated `scoring/scores.json` in CPU job `55a679a1-205` after adding text-rule retrieval scoring.
- `python validate.py --compare` passed inside the packaged container.

</details>

### Iteration 3: gpt-5.5
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 30m | **GPU**: 0.0h
- **Jobs**: 5 total (5 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-19 22:45] - core_claim
- Implemented and ran the paper's prompt-based rule application with no-rule,
  textual-rule, and code-rule conditions on released ZHUANGRULES examples.
- Implemented and ran RULE-BY-RULE retrieval with text and code rules.
- Added the missing end-to-end retrieved-rule application pipeline for the
  paper's Table 6 setting and prepared a job to regenerate those scores.

### [2026-06-19 22:52] - core_claim
- Audited the continued workspace against the current files and outputs.
- Confirmed `scoring/scores.json` contains the validated core application and
  retrieval experiments, including benefit metrics and retrieval constraints.
- Aligned `scoring/TARGETS.md`, `scoring/EXPERIMENTS.md`, `PROGRESS.md`, and
  `CHECKLIST.md` with the current scored surface; the end-to-end pipeline is
  implemented but remains an optional unscored extension.

### [2026-06-19 23:08] - core_claim_plus
- Re-audited the implementation, evaluator, scripts, and documentation from the
  current worktree.
- Restored `core_claim_plus`: code-format grammar rules improve translation in
  both directions, and code-format rule-by-rule retrieval improves recall in
  both directions while reporting retrieved-rule count as a constraint.
- Made optional end-to-end pipeline execution opt-in so default reproduction
  scripts regenerate the current validated score surface.

</details>

### Iteration 4: gpt-5.5 (designer_stage_1)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 5m | **GPU**: 0.0h
- **Jobs**: 5 total (5 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-19 22:45] - core_claim
- Implemented and ran the paper's prompt-based rule application with no-rule,
  textual-rule, and code-rule conditions on released ZHUANGRULES examples.
- Implemented and ran RULE-BY-RULE retrieval with text and code rules.
- Added the missing end-to-end retrieved-rule application pipeline for the
  paper's Table 6 setting and prepared a job to regenerate those scores.

### [2026-06-19 22:52] - core_claim
- Audited the continued workspace against the current files and outputs.
- Confirmed `scoring/scores.json` contains the validated core application and
  retrieval experiments, including benefit metrics and retrieval constraints.
- Aligned `scoring/TARGETS.md`, `scoring/EXPERIMENTS.md`, `PROGRESS.md`, and
  `CHECKLIST.md` with the current scored surface; the end-to-end pipeline is
  implemented but remains an optional unscored extension.

### [2026-06-19 23:08] - core_claim_plus
- Re-audited the implementation, evaluator, scripts, and documentation from the
  current worktree.
- Restored `core_claim_plus`: code-format grammar rules improve translation in
  both directions, and code-format rule-by-rule retrieval improves recall in
  both directions while reporting retrieved-rule count as a constraint.
- Made optional end-to-end pipeline execution opt-in so default reproduction
  scripts regenerate the current validated score surface.

</details>

### Iteration 5: gpt-5.5 (designer_stage_2)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 4m | **GPU**: 0.0h
- **Jobs**: 5 total (5 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-19 22:45] - core_claim
- Implemented and ran the paper's prompt-based rule application with no-rule,
  textual-rule, and code-rule conditions on released ZHUANGRULES examples.
- Implemented and ran RULE-BY-RULE retrieval with text and code rules.
- Added the missing end-to-end retrieved-rule application pipeline for the
  paper's Table 6 setting and prepared a job to regenerate those scores.

### [2026-06-19 22:52] - core_claim
- Audited the continued workspace against the current files and outputs.
- Confirmed `scoring/scores.json` contains the validated core application and
  retrieval experiments, including benefit metrics and retrieval constraints.
- Aligned `scoring/TARGETS.md`, `scoring/EXPERIMENTS.md`, `PROGRESS.md`, and
  `CHECKLIST.md` with the current scored surface; the end-to-end pipeline is
  implemented but remains an optional unscored extension.

### [2026-06-19 23:08] - core_claim_plus
- Re-audited the implementation, evaluator, scripts, and documentation from the
  current worktree.
- Restored `core_claim_plus`: code-format grammar rules improve translation in
  both directions, and code-format rule-by-rule retrieval improves recall in
  both directions while reporting retrieved-rule count as a constraint.
- Made optional end-to-end pipeline execution opt-in so default reproduction
  scripts regenerate the current validated score surface.

</details>

### Iteration 6: gpt-5.5 (designer_stage_3)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 2m | **GPU**: 0.0h
- **Jobs**: 6 total (6 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-19 22:45] - core_claim
- Implemented and ran the paper's prompt-based rule application with no-rule,
  textual-rule, and code-rule conditions on released ZHUANGRULES examples.
- Implemented and ran RULE-BY-RULE retrieval with text and code rules.
- Added the missing end-to-end retrieved-rule application pipeline for the
  paper's Table 6 setting and prepared a job to regenerate those scores.

### [2026-06-19 22:52] - core_claim
- Audited the continued workspace against the current files and outputs.
- Confirmed `scoring/scores.json` contains the validated core application and
  retrieval experiments, including benefit metrics and retrieval constraints.
- Aligned `scoring/TARGETS.md`, `scoring/EXPERIMENTS.md`, `PROGRESS.md`, and
  `CHECKLIST.md` with the current scored surface; the end-to-end pipeline is
  implemented but remains an optional unscored extension.

### [2026-06-19 23:08] - core_claim_plus
- Re-audited the implementation, evaluator, scripts, and documentation from the
  current worktree.
- Restored `core_claim_plus`: code-format grammar rules improve translation in
  both directions, and code-format rule-by-rule retrieval improves recall in
  both directions while reporting retrieved-rule count as a constraint.
- Made optional end-to-end pipeline execution opt-in so default reproduction
  scripts regenerate the current validated score surface.

</details>

### Iteration 7: gpt-5.5 (packager)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 3m | **GPU**: 0.0h
- **Jobs**: 6 total (6 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-19 22:45] - core_claim
- Implemented and ran the paper's prompt-based rule application with no-rule,
  textual-rule, and code-rule conditions on released ZHUANGRULES examples.
- Implemented and ran RULE-BY-RULE retrieval with text and code rules.
- Added the missing end-to-end retrieved-rule application pipeline for the
  paper's Table 6 setting and prepared a job to regenerate those scores.

### [2026-06-19 22:52] - core_claim
- Audited the continued workspace against the current files and outputs.
- Confirmed `scoring/scores.json` contains the validated core application and
  retrieval experiments, including benefit metrics and retrieval constraints.
- Aligned `scoring/TARGETS.md`, `scoring/EXPERIMENTS.md`, `PROGRESS.md`, and
  `CHECKLIST.md` with the current scored surface; the end-to-end pipeline is
  implemented but remains an optional unscored extension.

### [2026-06-19 23:08] - core_claim_plus
- Re-audited the implementation, evaluator, scripts, and documentation from the
  current worktree.
- Restored `core_claim_plus`: code-format grammar rules improve translation in
  both directions, and code-format rule-by-rule retrieval improves recall in
  both directions while reporting retrieved-rule count as a constraint.
- Made optional end-to-end pipeline execution opt-in so default reproduction
  scripts regenerate the current validated score surface.

</details>

### Iteration 8: gpt-5.5 (verifier)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 8m | **GPU**: 0.0h
- **Jobs**: 6 total (6 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-19 22:45] - core_claim
- Implemented and ran the paper's prompt-based rule application with no-rule,
  textual-rule, and code-rule conditions on released ZHUANGRULES examples.
- Implemented and ran RULE-BY-RULE retrieval with text and code rules.
- Added the missing end-to-end retrieved-rule application pipeline for the
  paper's Table 6 setting and prepared a job to regenerate those scores.

### [2026-06-19 22:52] - core_claim
- Audited the continued workspace against the current files and outputs.
- Confirmed `scoring/scores.json` contains the validated core application and
  retrieval experiments, including benefit metrics and retrieval constraints.
- Aligned `scoring/TARGETS.md`, `scoring/EXPERIMENTS.md`, `PROGRESS.md`, and
  `CHECKLIST.md` with the current scored surface; the end-to-end pipeline is
  implemented but remains an optional unscored extension.

### [2026-06-19 23:08] - core_claim_plus
- Re-audited the implementation, evaluator, scripts, and documentation from the
  current worktree.
- Restored `core_claim_plus`: code-format grammar rules improve translation in
  both directions, and code-format rule-by-rule retrieval improves recall in
  both directions while reporting retrieved-rule count as a constraint.
- Made optional end-to-end pipeline execution opt-in so default reproduction
  scripts regenerate the current validated score surface.

### [2026-06-19 23:32] - core_claim_plus
- Hardened evaluation so labels are loaded from `data/`, not from method
  output artifacts.
- Prepared a GPU job to run the implemented end-to-end retrieved-rule
  translation pipeline and regenerate train/test scores. Milestone remains
  `core_claim_plus` until those job results are available.

### [2026-06-19 23:37] - core_claim_plus
- Completed final verification of folder structure, scoring, train/test
  wiring, method-agnostic documentation, and download URL reachability.
- Kept `core_claim_plus`: the scored surface covers rule application and rule
  retrieval in both directions; the optional end-to-end pipeline remains
  implemented but unscored.

</details>

### Iteration 9: gpt-5.5 (verifier)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 11m | **GPU**: 0.0h
- **Jobs**: 6 total (6 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-19 22:45] - core_claim
- Implemented and ran the paper's prompt-based rule application with no-rule,
  textual-rule, and code-rule conditions on released ZHUANGRULES examples.
- Implemented and ran RULE-BY-RULE retrieval with text and code rules.
- Added the missing end-to-end retrieved-rule application pipeline for the
  paper's Table 6 setting and prepared a job to regenerate those scores.

### [2026-06-19 22:52] - core_claim
- Audited the continued workspace against the current files and outputs.
- Confirmed `scoring/scores.json` contains the validated core application and
  retrieval experiments, including benefit metrics and retrieval constraints.
- Aligned `scoring/TARGETS.md`, `scoring/EXPERIMENTS.md`, `PROGRESS.md`, and
  `CHECKLIST.md` with the current scored surface; the end-to-end pipeline is
  implemented but remains an optional unscored extension.

### [2026-06-19 23:08] - core_claim_plus
- Re-audited the implementation, evaluator, scripts, and documentation from the
  current worktree.
- Restored `core_claim_plus`: code-format grammar rules improve translation in
  both directions, and code-format rule-by-rule retrieval improves recall in
  both directions while reporting retrieved-rule count as a constraint.
- Made optional end-to-end pipeline execution opt-in so default reproduction
  scripts regenerate the current validated score surface.

### [2026-06-19 23:32] - core_claim_plus
- Hardened evaluation so labels are loaded from `data/`, not from method
  output artifacts.
- Prepared a GPU job to run the implemented end-to-end retrieved-rule
  translation pipeline and regenerate train/test scores. Milestone remains
  `core_claim_plus` until those job results are available.

### [2026-06-19 23:37] - core_claim_plus
- Completed final verification of folder structure, scoring, train/test
  wiring, method-agnostic documentation, and download URL reachability.
- Kept `core_claim_plus`: the scored surface covers rule application and rule
  retrieval in both directions; the optional end-to-end pipeline remains
  implemented but unscored.

### [2026-06-19 23:40] - core_claim_plus
- Added `exact_match` and `selection_f1` to the main evaluator so
  `scoring/scores.json` matches the metric contract already used by the
  train/test evaluators.
- Prepared a GPU validation job to run the implemented retrieved-rule
  application pipeline from existing retrieval artifacts, then regenerate all
  score files inside the reproducible container.

### [2026-06-19 23:55] - core_claim_plus
- Completed final verification of method/problem separation, scoring
  coefficients, train/test wiring, download portability, and root cleanliness.
- Backfilled the newly declared auxiliary metrics into `scoring/scores.json`
  from existing method artifacts and confirmed `python validate.py --compare`
  passes.
- Kept `core_claim_plus`: the gym validates rule application and rule
  retrieval in both directions; optional end-to-end pipeline scoring remains a
  documented extension.

</details>

### Iteration 10: claude-opus-5-5 (redteam)
- **Milestone**: `core_claim_plus` | **Status**: error
- **Working time**: 8m | **GPU**: 0.0h
- **Jobs**: 6 total (6 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-19 22:45] - core_claim
- Implemented and ran the paper's prompt-based rule application with no-rule,
  textual-rule, and code-rule conditions on released ZHUANGRULES examples.
- Implemented and ran RULE-BY-RULE retrieval with text and code rules.
- Added the missing end-to-end retrieved-rule application pipeline for the
  paper's Table 6 setting and prepared a job to regenerate those scores.

### [2026-06-19 22:52] - core_claim
- Audited the continued workspace against the current files and outputs.
- Confirmed `scoring/scores.json` contains the validated core application and
  retrieval experiments, including benefit metrics and retrieval constraints.
- Aligned `scoring/TARGETS.md`, `scoring/EXPERIMENTS.md`, `PROGRESS.md`, and
  `CHECKLIST.md` with the current scored surface; the end-to-end pipeline is
  implemented but remains an optional unscored extension.

### [2026-06-19 23:08] - core_claim_plus
- Re-audited the implementation, evaluator, scripts, and documentation from the
  current worktree.
- Restored `core_claim_plus`: code-format grammar rules improve translation in
  both directions, and code-format rule-by-rule retrieval improves recall in
  both directions while reporting retrieved-rule count as a constraint.
- Made optional end-to-end pipeline execution opt-in so default reproduction
  scripts regenerate the current validated score surface.

### [2026-06-19 23:32] - core_claim_plus
- Hardened evaluation so labels are loaded from `data/`, not from method
  output artifacts.
- Prepared a GPU job to run the implemented end-to-end retrieved-rule
  translation pipeline and regenerate train/test scores. Milestone remains
  `core_claim_plus` until those job results are available.

### [2026-06-19 23:37] - core_claim_plus
- Completed final verification of folder structure, scoring, train/test
  wiring, method-agnostic documentation, and download URL reachability.
- Kept `core_claim_plus`: the scored surface covers rule application and rule
  retrieval in both directions; the optional end-to-end pipeline remains
  implemented but unscored.

### [2026-06-19 23:40] - core_claim_plus
- Added `exact_match` and `selection_f1` to the main evaluator so
  `scoring/scores.json` matches the metric contract already used by the
  train/test evaluators.
- Prepared a GPU validation job to run the implemented retrieved-rule
  application pipeline from existing retrieval artifacts, then regenerate all
  score files inside the reproducible container.

### [2026-06-19 23:55] - core_claim_plus
- Completed final verification of method/problem separation, scoring
  coefficients, train/test wiring, download portability, and root cleanliness.
- Backfilled the newly declared auxiliary metrics into `scoring/scores.json`
  from existing method artifacts and confirmed `python validate.py --compare`
  passes.
- Kept `core_claim_plus`: the gym validates rule application and rule
  retrieval in both directions; optional end-to-end pipeline scoring remains a
  documented extension.

</details>

### Iteration 10: claude-opus-5-5 (redteam)
- **Milestone**: `core_claim_plus` | **Status**: error
- **Working time**: 12m | **GPU**: 2.7h
- **Jobs**: 7 total (6 completed, 1 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-19 22:45] - core_claim
- Implemented and ran the paper's prompt-based rule application with no-rule,
  textual-rule, and code-rule conditions on released ZHUANGRULES examples.
- Implemented and ran RULE-BY-RULE retrieval with text and code rules.
- Added the missing end-to-end retrieved-rule application pipeline for the
  paper's Table 6 setting and prepared a job to regenerate those scores.

### [2026-06-19 22:52] - core_claim
- Audited the continued workspace against the current files and outputs.
- Confirmed `scoring/scores.json` contains the validated core application and
  retrieval experiments, including benefit metrics and retrieval constraints.
- Aligned `scoring/TARGETS.md`, `scoring/EXPERIMENTS.md`, `PROGRESS.md`, and
  `CHECKLIST.md` with the current scored surface; the end-to-end pipeline is
  implemented but remains an optional unscored extension.

### [2026-06-19 23:08] - core_claim_plus
- Re-audited the implementation, evaluator, scripts, and documentation from the
  current worktree.
- Restored `core_claim_plus`: code-format grammar rules improve translation in
  both directions, and code-format rule-by-rule retrieval improves recall in
  both directions while reporting retrieved-rule count as a constraint.
- Made optional end-to-end pipeline execution opt-in so default reproduction
  scripts regenerate the current validated score surface.

### [2026-06-19 23:32] - core_claim_plus
- Hardened evaluation so labels are loaded from `data/`, not from method
  output artifacts.
- Prepared a GPU job to run the implemented end-to-end retrieved-rule
  translation pipeline and regenerate train/test scores. Milestone remains
  `core_claim_plus` until those job results are available.

### [2026-06-19 23:37] - core_claim_plus
- Completed final verification of folder structure, scoring, train/test
  wiring, method-agnostic documentation, and download URL reachability.
- Kept `core_claim_plus`: the scored surface covers rule application and rule
  retrieval in both directions; the optional end-to-end pipeline remains
  implemented but unscored.

### [2026-06-19 23:40] - core_claim_plus
- Added `exact_match` and `selection_f1` to the main evaluator so
  `scoring/scores.json` matches the metric contract already used by the
  train/test evaluators.
- Prepared a GPU validation job to run the implemented retrieved-rule
  application pipeline from existing retrieval artifacts, then regenerate all
  score files inside the reproducible container.

### [2026-06-19 23:55] - core_claim_plus
- Completed final verification of method/problem separation, scoring
  coefficients, train/test wiring, download portability, and root cleanliness.
- Backfilled the newly declared auxiliary metrics into `scoring/scores.json`
  from existing method artifacts and confirmed `python validate.py --compare`
  passes.
- Kept `core_claim_plus`: the gym validates rule application and rule
  retrieval in both directions; optional end-to-end pipeline scoring remains a
  documented extension.

</details>

### Iteration 10: claude-opus-5-5 (redteam)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 10m | **GPU**: 1.2h
- **Jobs**: 9 total (8 completed, 1 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-19 22:45] - core_claim
- Implemented and ran the paper's prompt-based rule application with no-rule,
  textual-rule, and code-rule conditions on released ZHUANGRULES examples.
- Implemented and ran RULE-BY-RULE retrieval with text and code rules.
- Added the missing end-to-end retrieved-rule application pipeline for the
  paper's Table 6 setting and prepared a job to regenerate those scores.

### [2026-06-19 22:52] - core_claim
- Audited the continued workspace against the current files and outputs.
- Confirmed `scoring/scores.json` contains the validated core application and
  retrieval experiments, including benefit metrics and retrieval constraints.
- Aligned `scoring/TARGETS.md`, `scoring/EXPERIMENTS.md`, `PROGRESS.md`, and
  `CHECKLIST.md` with the current scored surface; the end-to-end pipeline is
  implemented but remains an optional unscored extension.

### [2026-06-19 23:08] - core_claim_plus
- Re-audited the implementation, evaluator, scripts, and documentation from the
  current worktree.
- Restored `core_claim_plus`: code-format grammar rules improve translation in
  both directions, and code-format rule-by-rule retrieval improves recall in
  both directions while reporting retrieved-rule count as a constraint.
- Made optional end-to-end pipeline execution opt-in so default reproduction
  scripts regenerate the current validated score surface.

### [2026-06-19 23:32] - core_claim_plus
- Hardened evaluation so labels are loaded from `data/`, not from method
  output artifacts.
- Prepared a GPU job to run the implemented end-to-end retrieved-rule
  translation pipeline and regenerate train/test scores. Milestone remains
  `core_claim_plus` until those job results are available.

### [2026-06-19 23:37] - core_claim_plus
- Completed final verification of folder structure, scoring, train/test
  wiring, method-agnostic documentation, and download URL reachability.
- Kept `core_claim_plus`: the scored surface covers rule application and rule
  retrieval in both directions; the optional end-to-end pipeline remains
  implemented but unscored.

### [2026-06-19 23:40] - core_claim_plus
- Added `exact_match` and `selection_f1` to the main evaluator so
  `scoring/scores.json` matches the metric contract already used by the
  train/test evaluators.
- Prepared a GPU validation job to run the implemented retrieved-rule
  application pipeline from existing retrieval artifacts, then regenerate all
  score files inside the reproducible container.

### [2026-06-19 23:55] - core_claim_plus
- Completed final verification of method/problem separation, scoring
  coefficients, train/test wiring, download portability, and root cleanliness.
- Backfilled the newly declared auxiliary metrics into `scoring/scores.json`
  from existing method artifacts and confirmed `python validate.py --compare`
  passes.
- Kept `core_claim_plus`: the gym validates rule application and rule
  retrieval in both directions; optional end-to-end pipeline scoring remains a
  documented extension.

</details>

### Iteration 11: claude-opus-5-5 (hardener)
- **Milestone**: `core_claim_plus` | **Status**: error
- **Working time**: 3m | **GPU**: 0.0h
- **Jobs**: 9 total (8 completed, 1 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-19 22:45] - core_claim
- Implemented and ran the paper's prompt-based rule application with no-rule,
  textual-rule, and code-rule conditions on released ZHUANGRULES examples.
- Implemented and ran RULE-BY-RULE retrieval with text and code rules.
- Added the missing end-to-end retrieved-rule application pipeline for the
  paper's Table 6 setting and prepared a job to regenerate those scores.

### [2026-06-19 22:52] - core_claim
- Audited the continued workspace against the current files and outputs.
- Confirmed `scoring/scores.json` contains the validated core application and
  retrieval experiments, including benefit metrics and retrieval constraints.
- Aligned `scoring/TARGETS.md`, `scoring/EXPERIMENTS.md`, `PROGRESS.md`, and
  `CHECKLIST.md` with the current scored surface; the end-to-end pipeline is
  implemented but remains an optional unscored extension.

### [2026-06-19 23:08] - core_claim_plus
- Re-audited the implementation, evaluator, scripts, and documentation from the
  current worktree.
- Restored `core_claim_plus`: code-format grammar rules improve translation in
  both directions, and code-format rule-by-rule retrieval improves recall in
  both directions while reporting retrieved-rule count as a constraint.
- Made optional end-to-end pipeline execution opt-in so default reproduction
  scripts regenerate the current validated score surface.

### [2026-06-19 23:32] - core_claim_plus
- Hardened evaluation so labels are loaded from `data/`, not from method
  output artifacts.
- Prepared a GPU job to run the implemented end-to-end retrieved-rule
  translation pipeline and regenerate train/test scores. Milestone remains
  `core_claim_plus` until those job results are available.

### [2026-06-19 23:37] - core_claim_plus
- Completed final verification of folder structure, scoring, train/test
  wiring, method-agnostic documentation, and download URL reachability.
- Kept `core_claim_plus`: the scored surface covers rule application and rule
  retrieval in both directions; the optional end-to-end pipeline remains
  implemented but unscored.

### [2026-06-19 23:40] - core_claim_plus
- Added `exact_match` and `selection_f1` to the main evaluator so
  `scoring/scores.json` matches the metric contract already used by the
  train/test evaluators.
- Prepared a GPU validation job to run the implemented retrieved-rule
  application pipeline from existing retrieval artifacts, then regenerate all
  score files inside the reproducible container.

### [2026-06-19 23:55] - core_claim_plus
- Completed final verification of method/problem separation, scoring
  coefficients, train/test wiring, download portability, and root cleanliness.
- Backfilled the newly declared auxiliary metrics into `scoring/scores.json`
  from existing method artifacts and confirmed `python validate.py --compare`
  passes.
- Kept `core_claim_plus`: the gym validates rule application and rule
  retrieval in both directions; optional end-to-end pipeline scoring remains a
  documented extension.

</details>

### Iteration 11: claude-opus-5-5 (hardener)
- **Milestone**: `core_claim_plus` | **Status**: error
- **Working time**: 44m | **GPU**: 1.1h
- **Jobs**: 10 total (9 completed, 1 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-19 22:45] - core_claim
- Implemented and ran the paper's prompt-based rule application with no-rule,
  textual-rule, and code-rule conditions on released ZHUANGRULES examples.
- Implemented and ran RULE-BY-RULE retrieval with text and code rules.
- Added the missing end-to-end retrieved-rule application pipeline for the
  paper's Table 6 setting and prepared a job to regenerate those scores.

### [2026-06-19 22:52] - core_claim
- Audited the continued workspace against the current files and outputs.
- Confirmed `scoring/scores.json` contains the validated core application and
  retrieval experiments, including benefit metrics and retrieval constraints.
- Aligned `scoring/TARGETS.md`, `scoring/EXPERIMENTS.md`, `PROGRESS.md`, and
  `CHECKLIST.md` with the current scored surface; the end-to-end pipeline is
  implemented but remains an optional unscored extension.

### [2026-06-19 23:08] - core_claim_plus
- Re-audited the implementation, evaluator, scripts, and documentation from the
  current worktree.
- Restored `core_claim_plus`: code-format grammar rules improve translation in
  both directions, and code-format rule-by-rule retrieval improves recall in
  both directions while reporting retrieved-rule count as a constraint.
- Made optional end-to-end pipeline execution opt-in so default reproduction
  scripts regenerate the current validated score surface.

### [2026-06-19 23:32] - core_claim_plus
- Hardened evaluation so labels are loaded from `data/`, not from method
  output artifacts.
- Prepared a GPU job to run the implemented end-to-end retrieved-rule
  translation pipeline and regenerate train/test scores. Milestone remains
  `core_claim_plus` until those job results are available.

### [2026-06-19 23:37] - core_claim_plus
- Completed final verification of folder structure, scoring, train/test
  wiring, method-agnostic documentation, and download URL reachability.
- Kept `core_claim_plus`: the scored surface covers rule application and rule
  retrieval in both directions; the optional end-to-end pipeline remains
  implemented but unscored.

### [2026-06-19 23:40] - core_claim_plus
- Added `exact_match` and `selection_f1` to the main evaluator so
  `scoring/scores.json` matches the metric contract already used by the
  train/test evaluators.
- Prepared a GPU validation job to run the implemented retrieved-rule
  application pipeline from existing retrieval artifacts, then regenerate all
  score files inside the reproducible container.

### [2026-06-19 23:55] - core_claim_plus
- Completed final verification of method/problem separation, scoring
  coefficients, train/test wiring, download portability, and root cleanliness.
- Backfilled the newly declared auxiliary metrics into `scoring/scores.json`
  from existing method artifacts and confirmed `python validate.py --compare`
  passes.
- Kept `core_claim_plus`: the gym validates rule application and rule
  retrieval in both directions; optional end-to-end pipeline scoring remains a
  documented extension.

</details>

### Iteration 11: claude-opus-5-5 (hardener)
- **Milestone**: `core_claim_plus` | **Status**: error
- **Working time**: 24m | **GPU**: 1.9h
- **Jobs**: 12 total (11 completed, 1 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-19 22:45] - core_claim
- Implemented and ran the paper's prompt-based rule application with no-rule,
  textual-rule, and code-rule conditions on released ZHUANGRULES examples.
- Implemented and ran RULE-BY-RULE retrieval with text and code rules.
- Added the missing end-to-end retrieved-rule application pipeline for the
  paper's Table 6 setting and prepared a job to regenerate those scores.

### [2026-06-19 22:52] - core_claim
- Audited the continued workspace against the current files and outputs.
- Confirmed `scoring/scores.json` contains the validated core application and
  retrieval experiments, including benefit metrics and retrieval constraints.
- Aligned `scoring/TARGETS.md`, `scoring/EXPERIMENTS.md`, `PROGRESS.md`, and
  `CHECKLIST.md` with the current scored surface; the end-to-end pipeline is
  implemented but remains an optional unscored extension.

### [2026-06-19 23:08] - core_claim_plus
- Re-audited the implementation, evaluator, scripts, and documentation from the
  current worktree.
- Restored `core_claim_plus`: code-format grammar rules improve translation in
  both directions, and code-format rule-by-rule retrieval improves recall in
  both directions while reporting retrieved-rule count as a constraint.
- Made optional end-to-end pipeline execution opt-in so default reproduction
  scripts regenerate the current validated score surface.

### [2026-06-19 23:32] - core_claim_plus
- Hardened evaluation so labels are loaded from `data/`, not from method
  output artifacts.
- Prepared a GPU job to run the implemented end-to-end retrieved-rule
  translation pipeline and regenerate train/test scores. Milestone remains
  `core_claim_plus` until those job results are available.

### [2026-06-19 23:37] - core_claim_plus
- Completed final verification of folder structure, scoring, train/test
  wiring, method-agnostic documentation, and download URL reachability.
- Kept `core_claim_plus`: the scored surface covers rule application and rule
  retrieval in both directions; the optional end-to-end pipeline remains
  implemented but unscored.

### [2026-06-19 23:40] - core_claim_plus
- Added `exact_match` and `selection_f1` to the main evaluator so
  `scoring/scores.json` matches the metric contract already used by the
  train/test evaluators.
- Prepared a GPU validation job to run the implemented retrieved-rule
  application pipeline from existing retrieval artifacts, then regenerate all
  score files inside the reproducible container.

### [2026-06-19 23:55] - core_claim_plus
- Completed final verification of method/problem separation, scoring
  coefficients, train/test wiring, download portability, and root cleanliness.
- Backfilled the newly declared auxiliary metrics into `scoring/scores.json`
  from existing method artifacts and confirmed `python validate.py --compare`
  passes.
- Kept `core_claim_plus`: the gym validates rule application and rule
  retrieval in both directions; optional end-to-end pipeline scoring remains a
  documented extension.

</details>

### Iteration 11: claude-opus-5-5 (hardener)
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 8m | **GPU**: 0.0h
- **Jobs**: 12 total (11 completed, 1 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-19 22:45] - core_claim
- Implemented and ran the paper's prompt-based rule application with no-rule,
  textual-rule, and code-rule conditions on released ZHUANGRULES examples.
- Implemented and ran RULE-BY-RULE retrieval with text and code rules.
- Added the missing end-to-end retrieved-rule application pipeline for the
  paper's Table 6 setting and prepared a job to regenerate those scores.

### [2026-06-19 22:52] - core_claim
- Audited the continued workspace against the current files and outputs.
- Confirmed `scoring/scores.json` contains the validated core application and
  retrieval experiments, including benefit metrics and retrieval constraints.
- Aligned `scoring/TARGETS.md`, `scoring/EXPERIMENTS.md`, `PROGRESS.md`, and
  `CHECKLIST.md` with the current scored surface; the end-to-end pipeline is
  implemented but remains an optional unscored extension.

### [2026-06-19 23:08] - core_claim_plus
- Re-audited the implementation, evaluator, scripts, and documentation from the
  current worktree.
- Restored `core_claim_plus`: code-format grammar rules improve translation in
  both directions, and code-format rule-by-rule retrieval improves recall in
  both directions while reporting retrieved-rule count as a constraint.
- Made optional end-to-end pipeline execution opt-in so default reproduction
  scripts regenerate the current validated score surface.

### [2026-06-19 23:32] - core_claim_plus
- Hardened evaluation so labels are loaded from `data/`, not from method
  output artifacts.
- Prepared a GPU job to run the implemented end-to-end retrieved-rule
  translation pipeline and regenerate train/test scores. Milestone remains
  `core_claim_plus` until those job results are available.

### [2026-06-19 23:37] - core_claim_plus
- Completed final verification of folder structure, scoring, train/test
  wiring, method-agnostic documentation, and download URL reachability.
- Kept `core_claim_plus`: the scored surface covers rule application and rule
  retrieval in both directions; the optional end-to-end pipeline remains
  implemented but unscored.

### [2026-06-19 23:40] - core_claim_plus
- Added `exact_match` and `selection_f1` to the main evaluator so
  `scoring/scores.json` matches the metric contract already used by the
  train/test evaluators.
- Prepared a GPU validation job to run the implemented retrieved-rule
  application pipeline from existing retrieval artifacts, then regenerate all
  score files inside the reproducible container.

### [2026-06-19 23:55] - core_claim_plus
- Completed final verification of method/problem separation, scoring
  coefficients, train/test wiring, download portability, and root cleanliness.
- Backfilled the newly declared auxiliary metrics into `scoring/scores.json`
  from existing method artifacts and confirmed `python validate.py --compare`
  passes.
- Kept `core_claim_plus`: the gym validates rule application and rule
  retrieval in both directions; optional end-to-end pipeline scoring remains a
  documented extension.

### [2026-12-07] - core_claim_plus (hardening)
- Rebuilt the hidden test: rule-level split, test answers only in `eval/test/`, opaque
  ids, every test rule in one direction only; fixed-item evaluator with worst values for
  missing or failed outputs.
- Reference restored to the paper's settings: Qwen2.5-7B for every step, zero-shot
  gold-rule application, RULE-BY-RULE retrieval one rule and one sentence per prompt on
  every hidden item; end-to-end pipeline (Table 6) now scored.
- Code > text > no rule holds in both directions for application, retrieval recall and
  end-to-end translation. Audit, shortcut scores and remaining limits: `HARDENING.md`.

</details>


---

# Reproduction Milestones

**Current: core_claim_plus**
