#!/usr/bin/env python3
"""Review scoring: every case through the hidden test exactly as the grader runs it
(bash scripts/evaluate_test.sh <dir>), with HARDENING.md's rank proxy against the STORED
reference (redteam/review/stored_scores_test.json) and the audit's stored sigma
(redteam/hardening/results/summary.json).
A case is the reference outputs in outputs/*.jsonl with the files of outputs/variants/<name>/
swapped into the proposed-method slots, assembled under vout/cases/<case>.
Usage: python redteam/review/vscore.py <tag> [variant names...]  -> vout/vscore_<tag>.json"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/user")
sys.path.insert(0, str(ROOT / "redteam" / "hardening"))
import harness as H  # noqa: E402

tag, names = sys.argv[1], sys.argv[2:]
sigma = {tuple(k.split("/", 1)): v for k, v in
         json.loads((ROOT / "redteam/hardening/results/summary.json").read_text())["sigma"].items()}
ref = H.flat(json.loads((ROOT / "redteam/review/stored_scores_test.json").read_text()))
out = {}
for case in ["reference"] + names:
    p = ROOT / "vout" / "cases" / f"{tag}_{case}"
    shutil.rmtree(p, ignore_errors=True)
    p.mkdir(parents=True)
    for f in H.OUT.glob("*.jsonl"):
        shutil.copy(f, p / f.name)
    if case != "reference":
        for f in (H.VAR / case).glob("*.jsonl"):
            shutil.copy(f, p / f.name)
    subprocess.run(["bash", "scripts/evaluate_test.sh", str(p)], cwd=ROOT, stdout=subprocess.DEVNULL, check=False)
    s = json.loads((ROOT / "scoring" / "scores_test.json").read_text())
    f = H.flat(s)
    out[case] = {"proxy": round(H.proxy(f, ref, sigma), 3), "parts": H.parts(f, ref, sigma),
                 **{f"{e}/{m}": round(v, 2) for (e, m), v in sorted(f.items())}}
    print(f"{tag} {case:28s} proxy {out[case]['proxy']:+.3f} parts {out[case]['parts']}", flush=True)
(ROOT / "vout" / f"vscore_{tag}.json").write_text(json.dumps(out, indent=1) + "\n")
