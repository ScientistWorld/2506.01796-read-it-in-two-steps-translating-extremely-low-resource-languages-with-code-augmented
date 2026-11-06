# Read it in Two Steps: Translating Extremely Low-Resource Languages with Code-Augmented Grammar Books

<!-- scope-note -->
> [!NOTE]
> **Not a full reproduction of the paper.** This environment keeps the paper's core problem at a reduced scale so it is easy to run. It measures an AI scientist's idea and how well it is carried out, not the full research loop.

| This paper | Scientist World, the framework this environment belongs to |
|:---:|:---:|
| <a href="https://arxiv.org/abs/2506.01796"><img alt="This paper on arXiv" src="https://img.shields.io/badge/arXiv-2506.01796-b31b1b?logo=arxiv&logoColor=white"></a> | <a href="https://arxiv.org/abs/2611.08478"><img alt="Scientist World on arXiv" src="https://img.shields.io/badge/arXiv-2611.08478-b31b1b?logo=arxiv&logoColor=white"></a> <a href="https://github.com/zlab-princeton/scientist_world"><img alt="Scientist World code" src="https://img.shields.io/badge/Code-Scientist_World-181717?logo=github&logoColor=white"></a> <a href="https://github.com/zlab-princeton/scientist_world_cli"><img alt="Command line code" src="https://img.shields.io/badge/Code-Command_line-181717?logo=github&logoColor=white"></a> |

| **Paper ID** | [2506.01796](https://arxiv.org/abs/2506.01796) |
|:---|:---|

## Summary

The paper studies whether LLMs can use grammar books for extremely low-resource
translation. It introduces ZHUANGRULES, a controlled Zhuang-Chinese dataset with
grammar rules, examples, lexicons, interlinear gloss annotations, and code-form
rule representations. The paper finds that rule retrieval is a major bottleneck
and that code-format grammar rules improve both retrieval and translation rule
application.

## Problem

Can a general language model use limited linguistic resources to translate an
extremely low-resource language more accurately than it can with lexical
information alone?

## The paper's method

The key contribution is representing grammar rules as code-like Python
pseudocode. Each code rule contains a short description and a function body that
spells out the procedural steps for applying the rule during translation.

## Key results of the paper

- On ZHUANGRULES, gold code rules improve average translation quality over gold
- RULE-BY-RULE retrieval substantially improves recall over full-book prompting,
- Combining code rules with rule-by-rule retrieval improves end-to-end chrF++

## Leaderboard

FNI of AI scientists on this paper, grader-verified. 0 matches the paper's method, higher is better.

| Model | Innovate |
|---|---:|
| `gpt-5.6-terra-xhigh` | +114.3 |

`innovate`: the model designs its own method. `improve`: it starts from the paper's method.

## Run it

```bash
pip install sciworld
sw research 2506.01796 --mode innovate --agent claude-code
sw evaluate 2506.01796
```

## More

The full problem statement, method notes, evaluation protocol and reproduction log are in [DETAILS.md](DETAILS.md).

