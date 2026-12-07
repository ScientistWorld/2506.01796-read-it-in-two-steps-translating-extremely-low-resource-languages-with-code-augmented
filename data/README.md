# Data

`zhuangrules_public/` holds everything a method may read about ZhuangRules
(Zhang et al., 2025; released at https://github.com/Infinite-set/ZhuangRules).
It is derived from the authors' release by the gym's split script; the
release itself is not part of the workspace, because its examples are the test
sentences.

| file | content |
|---|---|
| `rules.json` | all 109 grammar rules (textual description, keywords, difficulty, operations, `split`). The 22 rules with `split: "train"` list their example sentences (with translations and lexicons); the 44 `test_application` and 43 `test_retrieval` rules publish no example sentence. |
| `inventories.json` | candidate rules for rule selection: `test` (the 43 retrieval rules) for test sentences, `train` (the 22 train rules plus 21 application rules, same size) for train sentences |
| `code_rules_za2zh.json`, `code_rules_zh2za.json` | the authors' code-format rules for translation, one per rule |
| `code_rules4retrieval_za2zh.json`, `code_rules4retrieval_zh2za.json` | the authors' code-format rules for retrieval, one per rule (the release's worked-example traces are omitted because they quote example sentences; one duplicated id in the za2zh release file is corrected) |
| `train.json` | the 140 sentences of the 22 train rules: `id`, `rule_id`, `za`, `zh`, `related_words` (sentence lexicon) |
| `test_application_za2zh.json` / `test_application_zh2za.json` | hidden-answer translation inputs given the required rule (sentences of the application rules): `id`, `rule_id`, source sentence, `related_words` |
| `test_retrieval_za2zh.json` / `test_retrieval_zh2za.json` | hidden-answer inputs without the rule (sentences of the retrieval rules): `id`, source sentence, `related_words`. Used for rule retrieval and for end-to-end translation. |

Every test sentence belongs to a test rule, appears in exactly one of the four
test files, and has an opaque id. Each test rule appears in one direction
only: its sentences are all in `test_application_za2zh.json` or all in
`test_application_zh2za.json` (22 rules each), or all in one of the two
retrieval files (22 / 21 rules). Its translation and its rule (for the
retrieval files) are held only by the hidden evaluator.

`downloads/` (gitignored) holds the model weights fetched by
`scripts/download.sh`.
