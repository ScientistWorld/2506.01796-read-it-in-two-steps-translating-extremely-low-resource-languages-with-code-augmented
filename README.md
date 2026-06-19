# Overview
# Overview

This paper studies whether LLMs can use grammar books for extremely
low-resource translation. It introduces ZHUANGRULES, a controlled Zhuang-Chinese
dataset with grammar rules, examples, lexicons, and code-form rule
representations.

The central claim is that grammar use should be split into retrieval and
application, and that code-form grammar rules improve both stages. The current
workspace packages the released data and implements the rule-application
reproduction path for no-rule, textual-rule, and code-rule prompts.
- **Paper ID:** <!-- e.g. 1706.03762 -->
- **Title:** <!-- e.g. Attention Is All You Need -->
- **Domain:** <!-- e.g. Computer Vision / Object Detection -->
- **TL;DR:** <!-- One sentence: what this paper does and why it matters -->

## Short Summary

<!-- 3-5 sentences covering the problem, approach, and main findings -->

## Key Results

<!-- 2-3 bullet points: main findings or numbers in bullet points -->

---

# Problem Definition
# Problem

Translate between Zhuang and Chinese in an extremely low-resource setting where
the model is given a sentence-level bilingual lexicon and a grammar book.

The reusable task is to produce translations for ZHUANGRULES examples. Each
example includes a source sentence, target reference, lexical translations for
the source words, and the grammar-rule metadata needed for controlled
evaluation. A method may use the grammar resources, lexicon, and examples
provided in `data/`, but evaluation only reads the method's generated JSONL
outputs.

Success is measured by translation quality on Zhuang-to-Chinese and
Chinese-to-Zhuang examples, plus rule-retrieval quality when retrieval outputs
are available.
What problem does this paper address? Write this so that someone with no knowledge of the paper can understand what needs to be solved and how success is measured.

Do NOT describe the paper's method or solution here — only the problem itself. Think about if a future scientist agent try to solve this problem from scratch without knowing what approach the paper took. If you leak the solution, you compromise the benchmark.

## Research Question

<!-- What problem or challenge does this paper tackle? What gap in existing work does it address? -->

## Why It Matters

<!-- Why is this problem important? What would a good solution enable? Make it short -->

## Success Criteria

<!-- What would a successful solution look like? What properties should it have? This is about the goal, not the paper's specific approach. Make it short -->

---

# Paper's Method
# Method

The paper decomposes grammar-book translation into two stages:

1. Retrieve the grammar rules relevant to a source sentence.
2. Apply the selected rule or rules in an LLM prompt to generate the translation.

The proposed method represents grammar rules as code-like Python pseudocode.
Each code rule has a natural-language description and a function body that
spells out the procedural translation or rule-checking steps. The best-practice
pipeline converts grammar-book rules to code, performs rule-by-rule relevance
classification over code rules, then prompts the LLM to translate using the
retrieved code rules and lexical dictionary.

This workspace uses the authors' released repository under `method/ZhuangRules`
and wraps its prompt builders in `method/run_application.py` for reproducible
local-model inference.
How the paper approaches the problem, i.e. the paper's core contributions.

## Key Contribution

<!-- What is the paper's main contribution? -->

## Approach

<!-- How does the paper solve the problem? Key ideas, architecture, algorithm. -->

## Main Claims

<!-- What are the paper's central claims? Which are primary vs. secondary? -->

---

# Evaluation
# Evaluation

Evaluation reads JSONL output files from an outputs directory. Each line must
contain `id`, `query`, `gold`, `pred`, `prompt`, `condition`, and `direction`.
`scripts/evaluate.sh` calls `eval/evaluate_outputs.py` and writes
`scoring/scores.json`.

Translation experiments use corpus BLEU and chrF++ averaged by grammar rule, as
in the paper's released evaluator. The current implemented evaluator supports:

- `rule_application_za2zh`
- `rule_application_zh2za`

The paper's reported reference values in `scoring/reference.json` also include
rule retrieval recall and average retrieved rule count from Table 1. Retrieval
output evaluation remains the next expansion after the smoke job.
How success is measured. Describe only the metrics, targets, and evaluation procedure — do NOT describe the paper's method or how they achieved these results. Think of this as a general evaluation protocal for other scientists trying to solve the same problem, where they should not see this paper's solution.

## Metrics

<!-- What metrics are used? How are they computed? What does higher/lower mean? -->

## Baselines and Targets

<!-- What performance levels exist as reference points? Include the paper's reported numbers as targets, and any standard baselines. A scientist agent should know what "good" looks like. -->

## Evaluation Protocol

<!-- How should evaluation be run? What data split, what conditions? Any important details about how to compare fairly (e.g., fixed seeds, specific test sets, averaging over runs). -->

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


---

# Reproduction Milestones

**Current: core_claim_plus**

## Stop Justification
- Completed at milestone `core_claim_plus`.
