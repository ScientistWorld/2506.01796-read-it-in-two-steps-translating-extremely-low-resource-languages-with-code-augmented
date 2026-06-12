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
