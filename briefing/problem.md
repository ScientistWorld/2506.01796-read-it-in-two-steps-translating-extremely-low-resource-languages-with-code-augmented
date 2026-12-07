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
