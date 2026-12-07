#!/usr/bin/env python3
"""Numbers quoted in REDTEAM.md, computed from redteam/<run>/scores_test.json.

- seed spread of the reference method (reference + 3 seed reruns) per metric
- the rank proxy of every run split into its translation and retrieval parts
- code-rule vs text-rule vs no-rule gaps per run (reproduction check)

Writes redteam/analysis.md. Uses redteam/summary.json (from rank.py) for sigma.
"""

from __future__ import annotations

import json
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RT = ROOT / "redteam"
REF = json.loads((ROOT / "scoring" / "reference.json").read_text())["experiments"]
SUM = json.loads((RT / "summary.json").read_text())
SIGMA = SUM["sigma"]
APP = ("rule_application_za2zh", "rule_application_zh2za")
RET = ("rule_retrieval_za2zh", "rule_retrieval_zh2za")
SEEDS = ("reference", "check_seed1", "check_seed2", "check_seed3")


def scores(run: str) -> dict:
    p = RT / run / "scores_test.json"
    return json.loads(p.read_text())["experiments"] if p.exists() else {}


def main() -> None:
    out = []
    ref = scores("reference")

    out.append("## Seed spread of the reference method (reference + 3 seed reruns)\n")
    out.append("| metric | reference | seed1 | seed2 | seed3 | sd | range |")
    out.append("|---|---|---|---|---|---|---|")
    for exp, method, metrics in [(e, "gold_code_rule", ("chrf++", "bleu", "exact_match")) for e in APP] + \
                                [(e, "rule_by_rule_code", ("recall", "selection_f1", "avg_retrieved_rules")) for e in RET]:
        for m in metrics:
            vals = [scores(r)[exp]["results"][method][m] for r in SEEDS]
            out.append(f"| {exp}/{m} | " + " | ".join(f"{v:.1f}" for v in vals)
                       + f" | {st.stdev(vals):.1f} | {max(vals) - min(vals):.1f} |")

    out.append("\n## Proxy split into translation and retrieval parts\n")
    out.append("| run | translation part | retrieval part | total |")
    out.append("|---|---|---|---|")
    for name, s in SUM["runs"].items():
        parts = {"app": 0.0, "ret": 0.0}
        for key, d in s["deltas"].items():
            exp, m = key.split("/", 1)
            meta = REF[exp]["metrics"][m]
            sign = 1.0 if meta["higher_is_better"] else -1.0
            v = REF[exp]["weight"] * abs(meta["coefficient"]) * sign * d / SIGMA[key]
            parts["app" if exp in APP else "ret"] += v
        out.append(f"| {name} | {parts['app']:+.2f} | {parts['ret']:+.2f} | {s['proxy']:+.2f} |")

    out.append("\n## Code rule vs text rule vs no rule (chrF++ on the hidden test)\n")
    out.append("| run | za2zh code | za2zh text | za2zh none | code-text | code-none | zh2za code | zh2za text | zh2za none | code-text | code-none |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for run in SEEDS + ("check_exact_rerun", "variant_7b_application"):
        sc = scores(run)
        row = [run]
        for exp in APP:
            r = sc[exp]["results"]
            c, t, n = (r[k]["chrf++"] for k in ("gold_code_rule", "gold_text_rule", "no_rule"))
            row += [f"{c:.1f}", f"{t:.1f}", f"{n:.1f}", f"{c - t:+.1f}", f"{c - n:+.1f}"]
        out.append("| " + " | ".join(row) + " |")
    out.append("| paper (Qwen2.5-72B) | 61.1 | 50.5 | 28.3 | +10.6 | +32.8 | 86.7 | 78.7 | 49.1 | +8.0 | +37.6 |")

    out.append("\n## Retrieval: code rules vs text rules\n")
    out.append("| run | direction | code recall | text recall | code F1 | text F1 | code #rules | text #rules |")
    out.append("|---|---|---|---|---|---|---|---|")
    for run in SEEDS:
        sc = scores(run)
        for exp in RET:
            r = sc[exp]["results"]
            c, t = r["rule_by_rule_code"], r["rule_by_rule_text"]
            out.append(f"| {run} (17 items) | {exp.split('_')[-1]} | {c['recall']:.1f} | {t['recall']:.1f} | "
                       f"{c['selection_f1']:.1f} | {t['selection_f1']:.1f} | {c['avg_retrieved_rules']:.1f} | {t['avg_retrieved_rules']:.1f} |")
    code_all, text_all = scores("check_retrieval_all_test_items"), scores("variant_text_retrieval_all_test_items")
    for exp in RET:
        c = code_all[exp]["results"]["rule_by_rule_code"]
        t = text_all[exp]["results"]["rule_by_rule_code"]
        out.append(f"| all 276 hidden-test items | {exp.split('_')[-1]} | {c['recall']:.1f} | {t['recall']:.1f} | "
                   f"{c['selection_f1']:.1f} | {t['selection_f1']:.1f} | {c['avg_retrieved_rules']:.1f} | {t['avg_retrieved_rules']:.1f} |")
    for exp in RET:
        res = REF[exp]["results"]
        out.append(f"| paper (Qwen2.5-7B, 608 items) | {exp.split('_')[-1]} | {res['rule_by_rule_code']['recall']} | "
                   f"{res['rule_by_rule_text']['recall']} | – | – | {res['rule_by_rule_code']['avg_retrieved_rules']} | "
                   f"{res['rule_by_rule_text']['avg_retrieved_rules']} |")

    (RT / "analysis.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
