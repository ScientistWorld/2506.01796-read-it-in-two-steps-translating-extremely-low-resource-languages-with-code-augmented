# Research Direction

## Research Problem

This benchmark studies translation for an extremely low-resource language when
only a grammar book, lexicon, and a small number of examples are available. The
scientific question is whether structured grammatical knowledge can make a
general language model translate better than ordinary in-context examples alone.

## Core Contribution

The paper's contribution is a grammar-book translation pipeline that separates
finding relevant linguistic knowledge from applying that knowledge during
translation, with the grammar represented in a form intended to be easier for
language models to follow. Future improvements should stay in this space:
better ways to select, represent, organize, or apply grammar-book information
for the same low-resource translation task.

## Approach Scope

In-bounds work may change how grammar entries are selected, how they are
serialized, how examples are paired with them, how prompts are composed, or how
translation outputs are postprocessed. It may also add lightweight local
reranking or consistency checks, provided the system still solves the same
grammar-book translation problem on the same released benchmark.

## Out of Bounds

- Replacing the task with supervised machine translation trained on external
  Zhuang-Chinese parallel data.
- Using paid APIs or remote services at inference time.
- Switching to a much larger model and claiming direct methodological
  improvement without a separate experiment name.
- Editing the evaluator or test targets to favor a particular output format.
- Solving a different low-resource task, such as dictionary induction only or
  grammar retrieval only, while omitting translation quality.
