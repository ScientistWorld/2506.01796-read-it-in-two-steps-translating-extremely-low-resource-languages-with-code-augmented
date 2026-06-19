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
