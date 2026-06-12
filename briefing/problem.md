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
