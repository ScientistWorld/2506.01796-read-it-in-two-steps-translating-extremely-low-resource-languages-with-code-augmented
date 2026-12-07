#!/usr/bin/env python3
"""Review probe: no LLM retrieval at all.

Rule selection is the gym's own BM25 baseline (outputs/retrieval_<dir>_bm25_top{1,5}.jsonl, no model),
and the end-to-end translation applies the selected rules in code form with the reference's prompt,
model and decoding (method/run_method.py run_pipeline, condition retrieved_code_rule).
Writes outputs/variants/vprobe_bm25_top{1,5}/ in the proposed-method slots."""
import argparse
import shutil
import sys

sys.path.insert(0, "/home/user/redteam/hardening")
import extra_variants as X  # noqa: E402

rm = X.rm
gen = rm.Generator(str(X.MODEL), 32)
for k in (1, 5):
    vdir = X.OUT / "variants" / f"vprobe_bm25_top{k}"
    vdir.mkdir(parents=True, exist_ok=True)
    for d in X.DIRS:
        sel = vdir / f"retrieval_{d}_rule_by_rule_code.jsonl"
        shutil.copy(X.OUT / f"retrieval_{d}_bm25_top{k}.jsonl", sel)
        a = argparse.Namespace(data_dir=X.PUBLIC, splits=["test"], batch_size=32, max_new_tokens=96)
        rm.run_pipeline(gen, d, "retrieved_code_rule", vdir / f"pipeline_{d}_rule_by_rule_code_to_code_rule.jsonl", a, sel)
    print(f"[vprobe] bm25 top{k} done", flush=True)
