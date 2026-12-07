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

Translate between Zhuang and Chinese in an extremely low-resource setting where
no supervised training corpus is assumed. Each test item provides a source
sentence and a sentence-level bilingual lexicon; the workspace also provides a
small grammar-resource collection and example material.

The reusable task is to produce translations for the released ZHUANGRULES
examples. A method may use the grammar resources, lexicon, and examples under
`data/`, but evaluation reads only the generated JSONL outputs.

## Research Question

Can a general language model use limited linguistic resources to translate an
extremely low-resource language more accurately than it can with lexical
information alone?

## Why It Matters

Most languages do not have enough parallel data for conventional machine
translation training. A good solution would make existing dictionaries,
grammars, and small example sets useful for translation without requiring a new
large corpus.

## Success Criteria

A successful system should produce higher-quality translations in both
directions and, when it performs grammar selection, should identify relevant
grammar entries without simply selecting the whole resource for every sentence.

---

# Method

The paper decomposes grammar-book translation into two stages:

1. Retrieve the grammar rules relevant to a source sentence.
2. Apply the selected rule or rules in an LLM prompt to generate the
   translation.

## Key Contribution

The key contribution is representing grammar rules as code-like Python
pseudocode. Each code rule contains a short description and a function body that
spells out the procedural steps for applying the rule during translation.

## Approach

For rule retrieval, the paper compares full-book prompting with a
RULE-BY-RULE strategy. The latter asks the model to judge each candidate rule's
relevance to a test sentence independently, reducing the context length and
turning retrieval into repeated binary decisions.

For rule application, the model receives the test sentence, a bilingual
lexicon, optional parallel examples, and either no grammar rule, a textual
grammar rule, or a code-format grammar rule. It then greedily decodes the
translation. The proposed best-practice pipeline converts grammar entries to
code, performs rule-by-rule retrieval over the code entries, and applies the
retrieved code rules during translation.

This workspace uses the authors' released ZHUANGRULES repository under
`method/ZhuangRules` and wraps its prompt builders in
`method/run_application.py` and `method/run_retrieval.py` for local model
inference. `scripts/pipeline.sh` runs the end-to-end setting by applying the
rules selected in retrieval output files.

## Main Claims

The primary claim is that code-format grammar rules improve translation quality
when the relevant rule is supplied. A second claim is that code-format rules and
rule-by-rule retrieval improve the rule-selection bottleneck. Together these
support the end-to-end claim that grammar books are more useful when rules are
selected and represented procedurally.

---

# Evaluation

Evaluation reads method outputs from an outputs directory and writes
`scoring/scores.json`. It does not import from `method/`, so future methods can
be scored as long as they write the same JSONL formats.

Application rows must contain at least `id` and `pred`. Retrieval rows must
contain at least `id` and `retrieved_rule_ids`. The evaluator loads references
and gold grammar-rule ids independently from `data/`; any `gold` or
`gold_rule_id` fields in method outputs are ignored and kept only for
backward-compatible artifact readability.

## Metrics

Translation quality is measured with corpus BLEU and chrF++ averaged by
grammar-rule group. Higher values are better.

Grammar selection is measured with recall, the percentage of examples whose
gold grammar entry appears in the retrieved set. The evaluator also reports the
average number of retrieved rules. Higher recall is better; for a fixed recall,
fewer retrieved rules is better because selecting too many rules weakens the
selection constraint.

## Baselines and Targets

`scoring/reference.json` contains the paper's reported numbers for the
translation-quality settings, grammar-selection settings, and optional
end-to-end settings. `scoring/TARGETS.md` defines the currently claimed score
surface. The reproduced scores may use smaller local models, but should
preserve experiment names when the protocol matches and should document
model-scale deviations.

## Evaluation Protocol

Run:

```bash
bash scripts/evaluate.sh <outputs-dir>
```

The script scans for application files named like
`za2zh_code_rule.jsonl`, retrieval files named like
`retrieval_za2zh_code.jsonl`, and, when present, optional pipeline files named
like `pipeline_za2zh_code.jsonl`. It computes all available metrics and writes
the standard score file. These names are artifact interface labels; future
methods may produce them by any internal procedure that satisfies the required
row fields.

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


---

# Reproduction Milestones

**Current: core_claim_plus**
