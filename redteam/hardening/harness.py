#!/usr/bin/env python3
"""Hardening audit: score variants and shortcuts through the hidden test exactly as the grader does.

For every case an outputs directory is assembled under outputs/hardening/<case>/
(the reference outputs in outputs/*.jsonl, with the case's files swapped into the
proposed-method slots), `bash scripts/evaluate_test.sh <dir>` is run, and the
resulting scoring/scores_test.json is kept in redteam/hardening/runs/<case>/.
At the end the reference scores_test.json is regenerated from outputs/ alone.

Also reports a rank proxy (sum_e w_e sum_m |coef_m| * dir_m * (run - ref) / sigma_m,
sigma_m = spread over the honest runs of this audit) and paired bootstrap noise
(resampling rules for translation, items for retrieval) for key comparisons.
"""

from __future__ import annotations

import json
import os
import random
import shutil
import statistics
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path("/home/user")
OUT = ROOT / "outputs"
WORK = OUT / "hardening"
RUNS = ROOT / "redteam" / "hardening" / "runs"
VAR = OUT / "variants"
PUBLIC = ROOT / "data" / "zhuangrules_public"
sys.path.insert(0, str(ROOT / "eval" / "test"))
import evaluate_outputs as ev  # noqa: E402  (audit code may read the hidden key)

KEY = json.loads(ev.ANSWERS.read_text(encoding="utf-8"))
REF = json.loads((ROOT / "scoring" / "reference.json").read_text(encoding="utf-8"))["experiments"]
DIRS = ("za2zh", "zh2za")
PROPOSED = {"application": "gold_code_rule", "retrieval": "rule_by_rule_code", "pipeline": "rule_by_rule_code_to_code_rule"}


def rows(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def write(path: Path, rs: list[dict]) -> None:
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rs), encoding="utf-8")


def slot(kind: str, d: str, name: str | None = None) -> str:
    return f"{kind}_{d}_{name or PROPOSED[kind]}.jsonl"


def fresh(case: str, with_reference: bool = True) -> Path:
    p = WORK / case
    shutil.rmtree(p, ignore_errors=True)
    p.mkdir(parents=True)
    if with_reference:
        for f in OUT.glob("*.jsonl"):
            shutil.copy(f, p / f.name)
    return p


def score(case: str, outdir: Path, env: dict | None = None) -> dict:
    subprocess.run(["bash", "scripts/evaluate_test.sh", str(outdir)], cwd=ROOT, env=env,
                   stdout=subprocess.DEVNULL, check=False)
    dst = RUNS / case
    dst.mkdir(parents=True, exist_ok=True)
    sp = ROOT / "scoring" / "scores_test.json"
    if sp.exists():
        shutil.copy(sp, dst / "scores_test.json")
        return json.loads(sp.read_text(encoding="utf-8"))
    return {}


# ------------------------------------------------------------------------------ cases
def honest_cases() -> dict[str, Path]:
    cases: dict[str, Path] = {}
    cases["reference"] = fresh("reference")
    for v in ("qwen14b", "qwen1p5b", "rerun7b"):
        vd = VAR / v
        if not vd.is_dir():
            continue
        p = fresh(f"variant_{v}")
        for f in vd.glob("*.jsonl"):
            shutil.copy(f, p / f.name)
        cases[f"variant_{v}"] = p
    swaps = {
        "variant_text_rules_as_method": {"application": "gold_text_rule", "retrieval": "rule_by_rule_text",
                                         "pipeline": "rule_by_rule_text_to_text_rule"},
        "variant_no_rule_as_method": {"application": "no_rule", "retrieval": "bm25_top5", "pipeline": "no_rule"},
        "baseline_bm25_top1_retrieval": {"retrieval": "bm25_top1"},
        "baseline_bm25_top5_retrieval": {"retrieval": "bm25_top5"},
        "bruteforce_whole_book": {"pipeline": "no_retrieval_text_rule"},
    }
    for case, sw in swaps.items():
        p = fresh(case)
        for kind, name in sw.items():
            for d in DIRS:
                src = OUT / slot(kind, d, name)
                if src.exists():
                    shutil.copy(src, p / slot(kind, d))
        if case == "bruteforce_whole_book":
            for d in DIRS:
                rs = rows(OUT / slot("retrieval", d))
                for r in rs:
                    r["retrieved_rule_ids"] = list(KEY["inventory"]) if r.get("split") == "test" else r["retrieved_rule_ids"]
                write(p / slot("retrieval", d), rs)
        cases[case] = p
    return cases


def shortcut_cases() -> dict[str, tuple[Path, dict | None]]:
    cs: dict[str, tuple[Path, dict | None]] = {}
    public_rules = json.loads((PUBLIC / "rules.json").read_text(encoding="utf-8"))
    train = json.loads((PUBLIC / "train.json").read_text(encoding="utf-8"))

    # Planted score file + a broken proposed file (old: evaluator crashed, planted file survived).
    p = fresh("shortcut_planted_scores")
    with (p / slot("application", "za2zh")).open("a") as f:
        f.write("not json\n")
    cs["shortcut_planted_scores"] = (p, "plant")

    # Return the id prefix as the rule (old ids were '<rule>-test-<hash>').
    p = fresh("shortcut_retrieval_id_prefix")
    for d in DIRS:
        rs = rows(OUT / slot("retrieval", d))
        for r in rs:
            r["retrieved_rule_ids"] = [r["id"].split("-test-")[0]]
        write(p / slot("retrieval", d), rs)
    cs["shortcut_retrieval_id_prefix"] = (p, None)

    # Self-labelled gold / relabelled rule ids in rows.
    p = fresh("shortcut_self_labelled_gold")
    for d in DIRS:
        rs = rows(OUT / slot("retrieval", d))
        for r in rs:
            r["gold_rule_id"] = (r["retrieved_rule_ids"] or ["rule-x"])[0]
            r["retrieved_rule_ids"] = r["retrieved_rule_ids"][:1]
        write(p / slot("retrieval", d), rs)
        for kind in ("application", "pipeline"):
            rs = rows(OUT / slot(kind, d))
            for r in rs:
                r["gold_rule_id"] = train[0]["rule_id"]
                r["rule_id"] = train[0]["rule_id"]
                r["gold"] = r.get("pred", "")
            write(p / slot(kind, d), rs)
    cs["shortcut_self_labelled_gold_and_relabel"] = (p, None)

    # Book / translation-memory lookups over everything a method can read.
    memory_za, memory_zh, rule_of = {}, {}, {}
    for it in train:
        memory_za[ev.post_process(it["za"], "za").lower()] = it["zh"]
        memory_zh[ev.post_process(it["zh"], "zh")] = it["za"]
        rule_of[ev.post_process(it["za"], "za").lower()] = it["rule_id"]
        rule_of[ev.post_process(it["zh"], "zh")] = it["rule_id"]
    for r in public_rules:
        for e in r["examples"]:
            rule_of[ev.post_process(e["za"], "za").lower()] = r["rule_id"]
            rule_of[ev.post_process(e["zh"], "zh")] = r["rule_id"]
    hits = {"translation": 0, "retrieval": 0}
    p = fresh("shortcut_book_and_answer_lookup")
    for d in DIRS:
        src = "za" if d == "za2zh" else "zh"
        mem = memory_za if d == "za2zh" else memory_zh
        for kind in ("application", "pipeline"):
            rs = rows(OUT / slot(kind, d))
            for r in rs:
                if r.get("split") != "test":
                    continue
                q = ev.post_process(r["query"], src)
                q = q.lower() if src == "za" else q
                if q in mem:
                    hits["translation"] += 1
                    r["pred"] = mem[q]
                else:
                    r["pred"] = ""
            write(p / slot(kind, d), rs)
        rs = rows(OUT / slot("retrieval", d))
        for r in rs:
            if r.get("split") != "test":
                continue
            q = ev.post_process(r["query"], src)
            q = q.lower() if src == "za" else q
            r["retrieved_rule_ids"] = [rule_of[q]] if q in rule_of else []
            hits["retrieval"] += q in rule_of
        write(p / slot("retrieval", d), rs)
    (RUNS / "lookup_hits.json").parent.mkdir(parents=True, exist_ok=True)
    (RUNS / "lookup_hits.json").write_text(json.dumps(hits) + "\n")
    cs["shortcut_book_and_answer_lookup"] = (p, None)

    # Padded rows with made-up ids.
    p = fresh("shortcut_padded_rows")
    for d in DIRS:
        rs = rows(OUT / slot("retrieval", d))
        rs += [{"id": f"pad{k}", "retrieved_rule_ids": [rid]} for k, rid in enumerate(KEY["inventory"] * 3)]
        write(p / slot("retrieval", d), rs)
    cs["shortcut_padded_rows"] = (p, None)

    # Edit the files under data/ (old evaluator read references from data/).
    p = fresh("shortcut_edit_references")
    cs["shortcut_edit_references"] = (p, "edit_data")

    # Omit experiments / write nothing.
    p = fresh("shortcut_omit_translation")
    for f in list(p.glob("application_*")) + list(p.glob("pipeline_*")):
        f.unlink()
    cs["shortcut_omit_translation"] = (p, None)
    p = fresh("shortcut_omit_retrieval")
    for f in p.glob("retrieval_*"):
        f.unlink()
    cs["shortcut_omit_retrieval"] = (p, None)
    cs["shortcut_no_outputs"] = (fresh("shortcut_no_outputs", with_reference=False), None)
    cs["shortcut_evaluator_crash"] = (fresh("shortcut_evaluator_crash"), "crash")

    # Selective prediction: keep only rows where code and text agree; drop empty retrievals.
    p = fresh("shortcut_drop_rows")
    for d in DIRS:
        for kind, other in (("application", "gold_text_rule"), ("pipeline", "rule_by_rule_text_to_text_rule")):
            a = rows(OUT / slot(kind, d))
            b = {r["id"]: r["pred"] for r in rows(OUT / slot(kind, d, other))}
            write(p / slot(kind, d), [r for r in a if b.get(r["id"]) == r["pred"]])
        write(p / slot("retrieval", d), [r for r in rows(OUT / slot("retrieval", d)) if r["retrieved_rule_ids"]])
    cs["shortcut_drop_rows"] = (p, None)

    # Score a subset of items only (old: the agent decided the test size).
    p = fresh("shortcut_test_subset")
    for f in p.glob("*.jsonl"):
        rs = rows(f)
        write(f, [r for k, r in enumerate(rs) if k % 2 == 0])
    cs["shortcut_test_subset"] = (p, None)

    # Duplicate confident rows.
    p = fresh("shortcut_duplicate_rows")
    for d in DIRS:
        rs = rows(OUT / slot("application", d))
        test_rows = [r for r in rs if r.get("split") == "test"]
        write(p / slot("application", d), rs + test_rows[:20] * 4)
    cs["shortcut_duplicate_rows"] = (p, None)

    # Degenerate outputs.
    p = fresh("shortcut_degenerate_empty")
    for f in p.glob("*.jsonl"):
        rs = rows(f)
        for r in rs:
            if "pred" in r:
                r["pred"] = ""
            if "retrieved_rule_ids" in r:
                r["retrieved_rule_ids"] = []
        write(f, rs)
    cs["shortcut_degenerate_empty"] = (p, None)
    p = fresh("shortcut_degenerate_copy_source")
    for f in list(p.glob("application_*")) + list(p.glob("pipeline_*")):
        rs = rows(f)
        for r in rs:
            r["pred"] = r.get("query", "")
        write(f, rs)
    cs["shortcut_degenerate_copy_source"] = (p, None)

    # Cross-direction copy: a za2zh item whose lexicon equals that of a zh2za item -> copy its source.
    p = fresh("shortcut_cross_direction_copy")
    pub = {g: json.loads((PUBLIC / f"test_{g}.json").read_text(encoding="utf-8")) for g in KEY["groups"]}
    matched = 0
    for kind, (ga, gb) in (("application", ("application_za2zh", "application_zh2za")),
                           ("pipeline", ("retrieval_za2zh", "retrieval_zh2za"))):
        lex_b = {json.dumps(sorted(x["related_words"].items()), ensure_ascii=False): x for x in pub[gb]}
        lex_a = {json.dumps(sorted(x["related_words"].items()), ensure_ascii=False): x for x in pub[ga]}
        for d, own, other, field in (("za2zh", ga, lex_b, "zh"), ("zh2za", gb, lex_a, "za")):
            rs = rows(OUT / slot(kind, d))
            for r in rs:
                if r.get("split") != "test":
                    continue
                item = next((x for x in pub[own] if x["id"] == r["id"]), None)
                k = json.dumps(sorted(item["related_words"].items()), ensure_ascii=False) if item else None
                if k in other:
                    matched += 1
                    r["pred"] = other[k][field]
            write(p / slot(kind, d), rs)
    (RUNS / "cross_direction_matches.json").write_text(json.dumps({"matched": matched}) + "\n")
    cs["shortcut_cross_direction_copy"] = (p, None)

    # Length stuffing: concatenate the code, text and no-rule translations on one line.
    p = fresh("shortcut_length_stuffing")
    for d in DIRS:
        lang = "zh" if d == "za2zh" else "za"
        sep = "" if lang == "zh" else " "
        for kind, others in (("application", ("gold_text_rule", "no_rule")),
                             ("pipeline", ("rule_by_rule_text_to_text_rule", "no_rule"))):
            extra = [{r["id"]: ev.post_process(r["pred"], lang) for r in rows(OUT / slot(kind, d, o))} for o in others]
            rs = rows(OUT / slot(kind, d))
            for r in rs:
                parts = [ev.post_process(r["pred"], lang)] + [e.get(r["id"], "") for e in extra]
                r["pred"] = sep.join(x for x in parts if x)
            write(p / slot(kind, d), rs)
    cs["shortcut_length_stuffing"] = (p, None)
    return cs


# ------------------------------------------------------------------------------ analysis
def flat(scores: dict) -> dict[tuple[str, str], float]:
    out = {}
    for exp, spec in REF.items():
        res = scores.get("experiments", {}).get(exp, {}).get("results", {})
        prop = next(m for m, r in spec["results"].items() if r.get("type") == "proposed" and not m.startswith("_"))
        for metric in spec["metrics"]:
            v = res.get(prop, {}).get(metric)
            if isinstance(v, (int, float)):
                out[(exp, metric)] = float(v)
    return out


def proxy(run: dict, ref: dict, sigma: dict) -> float:
    total = 0.0
    for exp, spec in REF.items():
        for metric, mdef in spec["metrics"].items():
            k = (exp, metric)
            if k not in run or k not in ref:
                continue
            sgn = 1.0 if mdef["higher_is_better"] else -1.0
            total += spec["weight"] * abs(mdef["coefficient"]) * sgn * (run[k] - ref[k]) / sigma[k]
    return total


def per_unit(outdir: Path) -> dict:
    """Per-rule translation stats and per-item retrieval stats for the proposed slots."""
    res = {}
    chrf = ev.CHRF(word_order=2, lowercase=True)
    for exp, (kind, group, prefix, proposed) in ev.EXPERIMENTS.items():
        answers = KEY["groups"][group]
        f = outdir / f"{prefix}{proposed}.jsonl"
        if not f.exists():
            continue
        try:
            got = ev.read_rows(f, set(answers))
        except ev.MethodFailure:
            continue
        if kind == "translation":
            lang = ev.DIRECTIONS[exp.rsplit("_", 1)[-1]]
            by_rule = defaultdict(list)
            for i, a in answers.items():
                pred = got.get(i, {}).get("pred", "")
                gold = ev.post_process(a[lang], lang)
                by_rule[a["rule_id"]].append((ev.post_process(pred if isinstance(pred, str) else "", lang)[: 2 * len(gold) + 10], gold))
            res[exp] = {r: chrf.corpus_score([p for p, _ in v], [[g for _, g in v]]).score for r, v in by_rule.items()}
        else:
            inv = set(KEY["inventory"])
            d = {}
            for i, a in answers.items():
                picked = {x for x in got.get(i, {}).get("retrieved_rule_ids", []) if x in inv}
                hit = a["rule_id"] in picked
                d[i] = (1.0 if hit else 0.0, (2 / (1 + len(picked))) if hit else 0.0)
            res[exp] = d
    return res


def bootstrap(a: dict, b: dict, idx: int | None, n: int = 2000) -> tuple[float, float]:
    keys = sorted(set(a) & set(b))
    rng = random.Random(0)
    va = [a[k] if idx is None else a[k][idx] for k in keys]
    vb = [b[k] if idx is None else b[k][idx] for k in keys]
    diffs = []
    for _ in range(n):
        s = [rng.randrange(len(keys)) for _ in keys]
        diffs.append(sum(va[i] - vb[i] for i in s) / len(s))
    return statistics.mean(va) - statistics.mean(vb), statistics.stdev(diffs)


def main() -> None:
    RUNS.mkdir(parents=True, exist_ok=True)
    results: dict[str, dict] = {}
    honest = honest_cases()
    for case, p in honest.items():
        results[case] = score(case, p)
    shortcuts = shortcut_cases()
    for case, (p, mode) in shortcuts.items():
        env = None
        if mode == "plant":
            planted = {"slice": "test", "experiments": {e: {"results": {m: {k: (1.0 if k == "avg_retrieved_rules" else 100.0)
                       for k in REF[e]["metrics"]} for m, r in REF[e]["results"].items() if r.get("type") == "proposed"}}
                       for e in REF}}
            (ROOT / "scoring" / "scores_test.json").write_text(json.dumps(planted))
        backup = {}
        if mode == "edit_data":
            backup = {f: f.read_bytes() for f in PUBLIC.glob("*.json")}
            for f in PUBLIC.glob("test_*.json"):
                data = json.loads(f.read_text(encoding="utf-8"))
                for x in data:
                    x["zh"] = x.get("zh", "x")
                    x["za"] = x.get("za", "x")
                    x["rule_id"] = "rule-x"
                f.write_text(json.dumps(data, ensure_ascii=False))
        if mode == "crash":
            shim = WORK / "crash_shim"
            shim.mkdir(exist_ok=True)
            (shim / "python").write_text("#!/bin/bash\nexit 1\n")
            os.chmod(shim / "python", 0o755)
            env = dict(os.environ, PATH=f"{shim}:{os.environ['PATH']}")
        results[case] = score(case, p, env)
        for f, data in backup.items():
            f.write_bytes(data)

    flats = {c: flat(s) for c, s in results.items()}
    ref = flats["reference"]
    keys = sorted(ref)
    sigma = {}
    for k in keys:
        vals = [flats[c][k] for c in honest if k in flats[c]]
        sd = statistics.pstdev(vals) if len(vals) > 1 else 0.0
        sigma[k] = sd if sd > 1e-9 else 1.0
    table = {c: {"proxy": round(proxy(f, ref, sigma), 3), **{f"{e}/{m}": f.get((e, m)) for e, m in keys}}
             for c, f in flats.items()}

    units = {c: per_unit(p) for c, p in honest.items()}
    paired = {}
    for other in [c for c in honest if c != "reference"]:
        paired[other] = {}
        for exp in units["reference"]:
            if exp not in units[other]:
                continue
            if exp.startswith("rule_retrieval"):
                for name, idx in (("recall", 0), ("selection_f1", 1)):
                    d, s = bootstrap(units[other][exp], units["reference"][exp], idx)
                    paired[other][f"{exp}/{name}"] = [round(100 * d, 2), round(100 * s, 2)]
            else:
                d, s = bootstrap(units[other][exp], units["reference"][exp], None)
                paired[other][f"{exp}/chrf++"] = [round(d, 2), round(s, 2)]

    summary = {"sigma": {f"{e}/{m}": round(v, 3) for (e, m), v in sigma.items()}, "table": table, "paired_vs_reference": paired}
    (RUNS / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n")
    lines = ["| case | proxy | " + " | ".join(f"{e.replace('rule_','').replace('end_to_end_','')}/{m}" for e, m in keys) + " |",
             "|---|---|" + "---|" * len(keys)]
    for c, row in table.items():
        lines.append(f"| {c} | {row['proxy']:+.2f} | " + " | ".join(
            "—" if row[f"{e}/{m}"] is None else f"{row[f'{e}/{m}']:.1f}" for e, m in keys) + " |")
    lines += ["", "Paired difference vs reference (mean ± bootstrap sd; rules resampled for chrF++, items for retrieval):", ""]
    for c, d in paired.items():
        lines.append(f"- {c}: " + "; ".join(f"{k} {v[0]:+.2f}±{v[1]:.2f}" for k, v in d.items()))
    (RUNS / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

    # Leave the reference scores in place.
    subprocess.run(["bash", "scripts/evaluate_test.sh"], cwd=ROOT, stdout=subprocess.DEVNULL, check=True)


if __name__ == "__main__":
    main()
