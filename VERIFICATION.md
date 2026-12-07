# Verification Report

> **Superseded (iteration 11 hardening).** This file describes an earlier state of the gym
> (Qwen2.5-1.5B translation, 32-item retrieval slice, `data/zhuangrules_release`). The current
> gym, its split, evaluator, reference settings and audit are described in `HARDENING.md`,
> `briefing/` and `scoring/`.

## Initial Assessment

The workspace claimed `core_claim_plus` and contains a working implementation
of the paper's ZHUANGRULES rule-application and rule-retrieval experiments.
The claim is justified by `scoring/scores.json`: the reproduced score surface
shows improvement for the stronger rule-use condition in both translation
directions and higher rule-retrieval recall in both retrieval directions while
also reporting retrieved-rule count as a constraint.

The optional end-to-end retrieved-rule pipeline is implemented, but no
`pipeline_*.jsonl` artifacts are present in the current scored output
directory, so it remains correctly treated as unclaimed optional work.

## Issues Found

- **Minor:** `briefing/evaluation.md` named representation-specific conditions
  too directly in a method-agnostic section. This was documentation leakage for
  from-scratch scientist agents.
- **Minor:** `scoring/scores.json` did not yet include the auxiliary
  `exact_match` and `selection_f1` metrics declared in `reference.json` and
  already implemented by the evaluator. The headline metrics were present, but
  the score file did not fully mirror the current metric contract.
- **Minor:** Local validation generated Python `__pycache__` directories under
  `eval/`.

## Fixes Applied

- Cleaned the method-agnostic wording in `briefing/evaluation.md`. The file now
  describes the evaluation settings and JSONL artifact interface without
  prescribing the paper's internal approach to future methods.
- Backfilled `exact_match` and `selection_f1` in `scoring/scores.json` from the
  existing output artifacts using the evaluator's documented formulas. No paper
  values were copied into reproduced scores.
- Removed generated Python cache directories under `eval/`.
- Rechecked portability: committed code contains no `shared/` references, and
  `scripts/download.sh` is self-contained. Concrete Hugging Face and GitHub
  URLs in the download script were verified with `curl -I -L --max-time 15`.
- Ran `python validate.py --compare`; scoring, structure, train/test, and
  method-separation checks all passed.

## Final Judgment

The workspace is ready as a research gym for the claimed score surface. The
problem/evaluation docs are method-agnostic, `eval/` does not import from
`method/`, download instructions are portable, and the scoring captures both
translation benefit metrics and retrieval breadth constraints. A direct
host-Python `scripts/evaluate.sh` invocation requires the container
dependencies from `environment/setup.sh`; the reproducible setup includes the
needed metric package.

- Milestone: core_claim_plus
- Ready for gym use: yes
- Confidence: medium
- Key limitation: end-to-end retrieved-rule translation is implemented but not
  included in the current scored surface; application scoring also uses a
  smaller local model than the largest paper setting.
