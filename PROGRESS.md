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
- Completed the full released ZHUANGRULES rule-application evaluation with
  Qwen2.5-1.5B-Instruct.
- Added a batched implementation of the paper's RULE-BY-RULE retrieval
  procedure and evaluator support for retrieval recall and retrieved-rule count.

## Results

- Smoke job (`outputs/smoke_qwen25_1p5b`, 8 examples per condition,
  Qwen2.5-1.5B-Instruct):
  - Zhuang-to-Chinese: no-rule BLEU/chrF++ 34.2021/27.0280, text-rule
    39.5929/35.6302, code-rule 44.7719/41.4062.
  - Chinese-to-Zhuang: no-rule BLEU/chrF++ 24.9704/66.3939, text-rule
    19.3067/64.2543, code-rule 38.8849/80.6802.
- Full rule-application job (`outputs/full_qwen25_1p5b`, 608 examples per
  condition, Qwen2.5-1.5B-Instruct):
  - Zhuang-to-Chinese: no-rule BLEU/chrF++ 43.1892/41.6280, text-rule
    46.1667/44.2061, code-rule 47.7171/45.6939.
  - Chinese-to-Zhuang: no-rule BLEU/chrF++ 40.3687/67.5019, text-rule
    49.4821/74.6860, code-rule 53.1842/76.2680.
- These full-set results support the core rule-application claim: representing
  the grammar rule as code improves translation over both no-rule and textual
  rule conditions in both directions.

## Remaining

- Run the new rule-by-rule retrieval job and compare code-rule retrieval with
  text-rule retrieval.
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
- Local validation of `scores.json` could not be re-run in this shell because
  `sacrebleu` is installed via the container setup overlay rather than the
  login shell Python. `python validate.py --reference-only` passes, and the
  submitted job will run evaluation inside the packaged environment.

## Deviations from Paper

- Model scale: the paper reports Qwen2.5-7B/72B and Llama-3.1-70B. The
  current jobs use Qwen2.5-1.5B-Instruct because it is already available
  locally and is sufficient to test the exact prompt-based procedure. This is a
  scale deviation, not an algorithm replacement.
