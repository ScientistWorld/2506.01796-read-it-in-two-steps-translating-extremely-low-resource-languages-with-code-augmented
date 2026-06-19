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
