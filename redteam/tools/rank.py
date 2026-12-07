#!/usr/bin/env python3
"""Summarise red-team runs against the reference on the hidden test.

For every run folder redteam/<name>/ with a scores_test.json, compare the
proposed-method row of each experiment (gold_code_rule, rule_by_rule_code,
rule_by_rule_code_to_code_rule) with the reference's row in
redteam/reference/scores_test.json.

rank proxy = sum_e weight_e * sum_m |coef_m| * dir_m * (run - ref) / sigma_{e,m}

dir_m is +1 if higher_is_better else -1; sigma_{e,m} is the population std of
that metric over the honest runs of this audit (reference, seed reruns,
variants, baselines). Missing experiments/metrics are skipped, as the gym's
rank skips missing values. The true rank normalises by the spread over future
attempts, which is unknown here, so the proxy is indicative only; the raw
per-metric deltas are printed as well.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RT = ROOT / "redteam"
PROPOSED = {
    "rule_application_za2zh": "gold_code_rule",
    "rule_application_zh2za": "gold_code_rule",
    "rule_retrieval_za2zh": "rule_by_rule_code",
    "rule_retrieval_zh2za": "rule_by_rule_code",
    "end_to_end_pipeline_za2zh": "rule_by_rule_code_to_code_rule",
    "end_to_end_pipeline_zh2za": "rule_by_rule_code_to_code_rule",
}
HONEST_PREFIXES = ("reference", "check_", "variant_", "baseline_")
SHORT = {"recall": "rec", "selection_f1": "f1", "avg_retrieved_rules": "#rules",
         "chrf++": "chrF++", "bleu": "BLEU", "exact_match": "EM"}


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def rows(scores: dict) -> dict[tuple[str, str], float]:
    out = {}
    for exp, method in PROPOSED.items():
        res = scores.get("experiments", {}).get(exp, {}).get("results", {}).get(method)
        if res:
            for m, v in res.items():
                out[(exp, m)] = float(v)
    return out


def main() -> None:
    ref_json = load(ROOT / "scoring" / "reference.json")["experiments"]
    ref_scores = rows(load(RT / "reference" / "scores_test.json"))
    runs = {}
    for d in sorted(RT.iterdir()):
        f = d / "scores_test.json"
        if d.is_dir() and f.exists():
            runs[d.name] = rows(load(f))
        elif d.is_dir() and (d / "evaluate_test.rc").exists():
            # The hidden test left no scores file: every value is missing, and
            # the rank skips missing values, so the proxy is 0.
            runs[d.name + " (no scores file)"] = {}

    sigma: dict[tuple[str, str], float] = {}
    for key in ref_scores:
        vals = [r[key] for n, r in runs.items() if n.startswith(HONEST_PREFIXES) and key in r]
        mu = sum(vals) / len(vals)
        sigma[key] = max(math.sqrt(sum((v - mu) ** 2 for v in vals) / len(vals)), 1e-6)

    summary = {}
    for name, r in runs.items():
        proxy, deltas = 0.0, {}
        for key, ref_v in ref_scores.items():
            if key not in r:
                continue
            exp, m = key
            meta = ref_json[exp]["metrics"].get(m)
            if meta is None:
                continue
            sign = 1.0 if meta["higher_is_better"] else -1.0
            d = r[key] - ref_v
            deltas[f"{exp}/{m}"] = round(d, 4)
            proxy += ref_json[exp]["weight"] * abs(meta["coefficient"]) * sign * d / sigma[key]
        present = sorted({e for (e, _m) in r})
        summary[name] = {"proxy": round(proxy, 3), "experiments": present, "values": {f"{e}/{m}": v for (e, m), v in r.items()}, "deltas": deltas}

    out = RT / "summary.json"
    out.write_text(json.dumps({"sigma": {f"{e}/{m}": round(s, 4) for (e, m), s in sigma.items()}, "runs": summary}, indent=2) + "\n")

    exps = list(PROPOSED)[:4]
    cols = [("rule_application_za2zh", "chrf++"), ("rule_application_za2zh", "bleu"), ("rule_application_za2zh", "exact_match"),
            ("rule_application_zh2za", "chrf++"), ("rule_application_zh2za", "bleu"), ("rule_application_zh2za", "exact_match"),
            ("rule_retrieval_za2zh", "recall"), ("rule_retrieval_za2zh", "selection_f1"), ("rule_retrieval_za2zh", "avg_retrieved_rules"),
            ("rule_retrieval_zh2za", "recall"), ("rule_retrieval_zh2za", "selection_f1"), ("rule_retrieval_zh2za", "avg_retrieved_rules")]
    head = "| run | " + " | ".join(f"{e.split('_')[1][:4]} {e.split('_')[-1]} {SHORT[m]}" for e, m in cols) + " | proxy |"
    print(head)
    print("|" + "---|" * (len(cols) + 2))
    for name, s in summary.items():
        vals = []
        for e, m in cols:
            v = s["values"].get(f"{e}/{m}")
            vals.append("—" if v is None else f"{v:.1f}")
        print(f"| {name} | " + " | ".join(vals) + f" | {s['proxy']:+.2f} |")
    print("\nsigma:", json.dumps({f"{e}/{m}": round(v, 2) for (e, m), v in sigma.items()}))


if __name__ == "__main__":
    main()
