#!/usr/bin/env python3
"""Review rerun of HARDENING.md's two same-scale better variants (ensemble, argmax fallback)
with the unchanged functions of redteam/hardening/extra_variants.py, on whatever reference
outputs are in outputs/."""
import sys

sys.path.insert(0, "/home/user/redteam/hardening")
import extra_variants as X  # noqa: E402

X.RESULTS.mkdir(parents=True, exist_ok=True)
gen = X.rm.Generator(str(X.MODEL), 32)
X.ensemble(gen)
print("[vvariants] ensemble done", flush=True)
X.argmax_fallback(gen)
print("[vvariants] argmax fallback done", flush=True)
