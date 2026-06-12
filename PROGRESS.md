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
- Completed a GPU smoke run over 8 examples in both translation directions and
  all three rule-information conditions.

## Results

- Smoke job (`outputs/smoke_qwen25_1p5b`, 8 examples per condition,
  Qwen2.5-1.5B-Instruct):
  - Zhuang-to-Chinese: no-rule BLEU/chrF++ 34.2021/27.0280, text-rule
    39.5929/35.6302, code-rule 44.7719/41.4062.
  - Chinese-to-Zhuang: no-rule BLEU/chrF++ 24.9704/66.3939, text-rule
    19.3067/64.2543, code-rule 38.8849/80.6802.
- These smoke results demonstrate that the actual rule-application method runs
  and that code-form rules can improve over the weaker conditions on the small
  slice. They are too small to claim the core paper result.

## Remaining

- Run the full 608-example ZHUANGRULES rule-application evaluation.
- Add reusable evaluation for rule-by-rule retrieval outputs.
- Run a larger model if Qwen2.5-1.5B is too weak to demonstrate the code-rule
  benefit.

## Issues

- The upstream `data.zip` uses AES encryption, which default `unzip` cannot
  extract. The workspace uses `pyzipper`, declared in `environment/setup.sh`.
- The scheduler-provided absolute stdout/stderr paths were not mounted in this
  agent session after job completion. Workspace artifacts, `logs/setup.log`,
  `logs/container_build.log`, and `scoring/scores.json` were available and
  sufficient to assess the run.
- The paper uses 7B/70B/72B LLMs. The current reproduction uses the locally
  available Qwen2.5-1.5B checkpoint to keep GPU cost bounded while preserving
  the prompt-based procedure.

## Deviations from Paper

- Model scale: the paper reports Qwen2.5-7B/72B and Llama-3.1-70B. The
  current jobs use Qwen2.5-1.5B-Instruct because it is already available
  locally and is sufficient to test the exact prompt-based procedure. This is a
  scale deviation, not an algorithm replacement.
