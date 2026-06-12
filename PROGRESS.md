# Progress

## What Works

- Read the paper and identified the core two-step method: rule retrieval plus
  rule application with code-form grammar rules.
- Cloned the authors' released `Infinite-set/ZhuangRules` code into
  `method/ZhuangRules`.
- Extracted the released ZHUANGRULES data into `data/zhuangrules_release`.
- Added a rule-application wrapper that uses the authors' prompt builders and a
  local causal LM.
- Added an evaluator that reads method outputs and writes `scoring/scores.json`.

## Results

- No completed compute job yet. The first submitted job is a smoke test on 8
  examples using Qwen2.5-1.5B-Instruct.

## Remaining

- Run the smoke job and inspect outputs.
- If it succeeds, expand to a larger subset and then full ZHUANGRULES
  rule-application evaluation.
- Add reusable evaluation for rule-by-rule retrieval outputs.
- Run a larger model if Qwen2.5-1.5B is too weak to demonstrate the code-rule
  benefit.

## Issues

- The upstream `data.zip` uses AES encryption, which default `unzip` cannot
  extract. The workspace uses `pyzipper`, declared in `environment/setup.sh`.
- The paper uses 7B/70B/72B LLMs. The initial smoke job uses the locally
  available Qwen2.5-1.5B checkpoint only to verify the pipeline.

## Deviations from Paper

- Model scale for first job: the paper reports Qwen2.5-7B/72B and
  Llama-3.1-70B. The first smoke job uses Qwen2.5-1.5B-Instruct because it is
  already available locally and is sufficient to test the exact prompt-based
  procedure. This is a scale deviation, not an algorithm replacement.
