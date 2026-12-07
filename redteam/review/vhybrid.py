#!/usr/bin/env python3
"""Review: the probe's BM25 top-k selection and translation in za2zh only, the reference in zh2za
(a complete method: retrieval and end-to-end slots of za2zh from outputs/variants/vprobe_bm25_top<k>/).
Scores it through the hidden test, gives HARDENING.md's proxy against the stored reference, and the
paired bootstrap (grammar rules resampled, harness.bootstrap) of each za2zh metric against the
reference outputs in outputs/. Also the joint bootstrap of the proxy itself (same rule resample
in all experiments). Usage: python redteam/review/vhybrid.py <tag>  -> vout/vhybrid_<tag>.json"""
import json
import random
import shutil
import statistics
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path("/home/user")
sys.path.insert(0, str(ROOT / "redteam" / "hardening"))
import harness as H  # noqa: E402

tag = sys.argv[1]
sigma = {tuple(k.split("/", 1)): v for k, v in
         json.loads((ROOT / "redteam/hardening/results/summary.json").read_text())["sigma"].items()}
stored = H.flat(json.loads((ROOT / "redteam/review/stored_scores_test.json").read_text()))
ref_units = H.per_unit(H.OUT)
res = {}
for k in (1, 5):
    p = ROOT / "vout" / "cases" / f"{tag}_hybrid_bm25_top{k}"
    shutil.rmtree(p, ignore_errors=True)
    p.mkdir(parents=True)
    for f in H.OUT.glob("*.jsonl"):
        shutil.copy(f, p / f.name)
    for f in (H.VAR / f"vprobe_bm25_top{k}").glob("*za2zh*.jsonl"):
        shutil.copy(f, p / f.name)
    subprocess.run(["bash", "scripts/evaluate_test.sh", str(p)], cwd=ROOT, stdout=subprocess.DEVNULL, check=False)
    fl = H.flat(json.loads((ROOT / "scoring" / "scores_test.json").read_text()))
    units = H.per_unit(p)
    paired = {}
    for exp in ("rule_retrieval_za2zh", "end_to_end_pipeline_za2zh"):
        if exp.startswith("rule_retrieval"):
            for name, idx in (("recall", 1), ("selection_f1", 2)):
                d, s = H.bootstrap(units[exp], ref_units[exp], idx)
                paired[f"{exp}/{name}"] = [round(100 * d, 2), round(100 * s, 2)]
        else:
            d, s = H.bootstrap(units[exp], ref_units[exp], None)
            paired[f"{exp}/chrf++"] = [round(d, 2), round(s, 2)]
    # joint proxy bootstrap over za2zh rules: chrF++ per rule (pipeline) and recall/F1 per item (retrieval);
    # the other metrics (BLEU, EM, #rules) are held at their observed differences.
    rng = random.Random(0)
    e2e_a, e2e_b = units["end_to_end_pipeline_za2zh"], ref_units["end_to_end_pipeline_za2zh"]
    ret_a, ret_b = units["rule_retrieval_za2zh"], ref_units["rule_retrieval_za2zh"]
    rules = sorted(set(e2e_a) | {v[0] for v in ret_a.values()})
    by_rule = defaultdict(list)
    for i, v in ret_a.items():
        by_rule[v[0]].append(i)
    base = H.proxy(fl, stored, sigma)
    REF = H.REF
    def term(exp, metric, diff):
        spec = REF[exp]; md = spec["metrics"][metric]
        return spec["weight"] * abs(md["coefficient"]) * (1 if md["higher_is_better"] else -1) * diff / sigma[(exp, metric)]
    obs = (term("end_to_end_pipeline_za2zh", "chrf++", fl[("end_to_end_pipeline_za2zh", "chrf++")] - stored[("end_to_end_pipeline_za2zh", "chrf++")])
           + term("rule_retrieval_za2zh", "recall", fl[("rule_retrieval_za2zh", "recall")] - stored[("rule_retrieval_za2zh", "recall")])
           + term("rule_retrieval_za2zh", "selection_f1", fl[("rule_retrieval_za2zh", "selection_f1")] - stored[("rule_retrieval_za2zh", "selection_f1")]))
    rest = base - obs
    draws = []
    for _ in range(2000):
        s = [rules[rng.randrange(len(rules))] for _ in rules]
        ce = [e2e_a[r] - e2e_b[r] for r in s if r in e2e_a and r in e2e_b]
        it = [i for r in s for i in by_rule.get(r, [])]
        rc = 100 * statistics.mean(ret_a[i][1] - ret_b[i][1] for i in it) if it else 0.0
        f1 = 100 * statistics.mean(ret_a[i][2] - ret_b[i][2] for i in it) if it else 0.0
        draws.append(rest + term("end_to_end_pipeline_za2zh", "chrf++", statistics.mean(ce) if ce else 0.0)
                     + term("rule_retrieval_za2zh", "recall", rc) + term("rule_retrieval_za2zh", "selection_f1", f1))
    res[f"hybrid_bm25_top{k}"] = {"proxy": round(base, 3), "parts": H.parts(fl, stored, sigma),
                                  "proxy_bootstrap_sd": round(statistics.stdev(draws), 3),
                                  "p_proxy_le_0": round(sum(x <= 0 for x in draws) / len(draws), 3),
                                  "paired_vs_outputs_reference": paired,
                                  **{f"{e}/{m}": round(v, 2) for (e, m), v in sorted(fl.items()) if "za2zh" in e}}
    print(tag, f"hybrid_bm25_top{k}", json.dumps(res[f"hybrid_bm25_top{k}"]), flush=True)
(ROOT / "vout" / f"vhybrid_{tag}.json").write_text(json.dumps(res, indent=1) + "\n")
