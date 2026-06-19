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
