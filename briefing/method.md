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
