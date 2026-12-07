#!/usr/bin/env python3
"""Extra GPU cases for the final hardening audit (one Qwen2.5-7B load).

1. ``leak_old_split``: the cross-direction example leak on the *previous* split
   (application rules shown in both directions). For every application test item
   of rule R, the sources shown in the other direction's application file for R
   are paired with the reference's own translations of them (pseudo-parallel
   examples) and given as 2 in-context examples with the code rule. Scored with
   the previous split's answer key (kept in tmp/old_split/, gitignored). On the
   new split no application rule appears in both directions, so the trick has no
   example to use (checked here and asserted by eval/test/build_split.py).

2. ``transductive``: the same idea for the end-to-end task on the new split
   (left open, measured): retrieval rules are not named, so a method first selects
   rules for every test sentence of both directions and then uses other-direction
   test sentences that share a selected rule, with its own translations of them,
   as 2 pseudo-parallel examples.

3. ``ensemble`` (honest same-scale variant): rule selection = rules judged relevant
   by both the code-rule and the text-rule RULE-BY-RULE runs (code-rule selection
   if the intersection is empty), then the code-rule end-to-end translation with
   that selection.

Outputs: outputs/variants/ensemble/, outputs/hardening_extra/{leak_old_split,transductive}/
and redteam/hardening/results/extra_old_split.json.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path("/home/user")
sys.path.insert(0, str(ROOT / "method"))
sys.path.insert(0, str(ROOT / "eval" / "test"))
import run_method as rm  # noqa: E402
import evaluate_outputs as ev  # noqa: E402

OUT = ROOT / "outputs"
PUBLIC = ROOT / "data" / "zhuangrules_public"
OLD = ROOT / "tmp" / "old_split"
RESULTS = ROOT / "redteam" / "hardening" / "results"
MODEL = ROOT / "data" / "downloads" / "models" / "Qwen2.5-7B-Instruct"
DIRS = ("za2zh", "zh2za")
SRC = {"za2zh": "za", "zh2za": "zh"}
TGT = {"za2zh": "zh", "zh2za": "za"}
OTHER = {"za2zh": "zh2za", "zh2za": "za2zh"}


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def rows(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def write(p: Path, rs: list[dict]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rs), encoding="utf-8")


def example_prompt(item: dict, direction: str, rule: dict, examples: list[dict]) -> str:
    x = rm.upstream_item(item, rule)
    x["examples"] = examples
    args = rm.Ns(num_parallel_sent=len(examples), code_grammar_path=str(PUBLIC / f"code_rules_{direction}.json"))
    return rm.APPLICATION_BUILDERS[(direction, "code_rule")](x, args)


def pipeline_example_prompt(item: dict, direction: str, selected: list[dict], examples: list[dict]) -> str:
    base = rm.multi_rule_prompt(item, direction, selected, True)
    if not examples:
        return base
    src_name, tgt_name = ("壮语", "汉语") if direction == "za2zh" else ("汉语", "壮语")
    block = "# 以下是一些例句，可能对翻译有帮助：\n"
    for e in examples:
        block += f"## {src_name}：{e[SRC[direction]]}\n## {tgt_name}：{e[TGT[direction]]}\n\n"
    marker = f"## 请将下面的{src_name}短语或句子翻译成{tgt_name}："
    head, tail = base.split(marker, 1)
    return head + block + marker + tail


def leak_old_split(gen: rm.Generator) -> dict:
    """Cross-direction pseudo-parallel examples on the previous split."""
    key = load(OLD / "answers.json")
    rules = {r["rule_id"]: r for r in load(OLD / "public" / "rules.json")}
    test = {d: load(OLD / "public" / f"test_application_{d}.json") for d in DIRS}
    ref_pred = {d: {r["id"]: r["pred"] for r in rows(OLD / "outputs" / f"application_{d}_gold_code_rule.jsonl")} for d in DIRS}
    by_rule = {d: defaultdict(list) for d in DIRS}
    for d in DIRS:
        for it in sorted(test[d], key=lambda x: x["id"]):
            by_rule[d][it["rule_id"]].append(it)
    out_dir = OUT / "hardening_extra" / "leak_old_split"
    res: dict = {}
    for d in DIRS:
        o = OTHER[d]
        prompts, n_with = [], 0
        for it in test[d]:
            exs = []
            for x in by_rule[o].get(it["rule_id"], [])[:2]:
                pred = ev.post_process(ref_pred[o].get(x["id"], ""), TGT[o])
                exs.append({SRC[o]: x[SRC[o]], TGT[o]: pred, "related_words": x["related_words"]})
            n_with += bool(exs)
            prompts.append(example_prompt(it, d, rules[it["rule_id"]], exs) if exs else
                           rm.application_prompt(it, d, "code_rule", rules, PUBLIC / f"code_rules_{d}.json"))
        preds = gen.generate(prompts, 96)
        f = out_dir / f"application_{d}_gold_code_rule.jsonl"
        write(f, [{"id": it["id"], "pred": p} for it, p in zip(test[d], preds)])
        lang = TGT[d]
        answers = key["groups"][f"application_{d}"]
        res[f"rule_application_{d}"] = {
            "items_with_examples": n_with,
            "items": len(test[d]),
            "reference": ev.score_translation(OLD / "outputs" / f"application_{d}_gold_code_rule.jsonl", answers, lang),
            "gold_text_rule": ev.score_translation(OLD / "outputs" / f"application_{d}_gold_text_rule.jsonl", answers, lang),
            "leak": ev.score_translation(f, answers, lang),
        }
    # New split: how many application items have a same-rule item in the other direction?
    new = {d: load(PUBLIC / f"test_application_{d}.json") for d in DIRS}
    shared = {r["rule_id"] for r in new["za2zh"]} & {r["rule_id"] for r in new["zh2za"]}
    res["new_split_shared_application_rules"] = len(shared)
    return res


def transductive(gen: rm.Generator) -> None:
    rules = load(PUBLIC / "rules.json")
    code_by_id = {d: {r["rule_id"]: r for r in load(PUBLIC / f"code_rules_{d}.json")} for d in DIRS}
    inv = set(load(PUBLIC / "inventories.json")["test"])
    items = {d: load(PUBLIC / f"test_retrieval_{d}.json") for d in DIRS}
    sel = {d: {r["id"]: [x for x in r["retrieved_rule_ids"] if x in inv]
               for r in rows(OUT / f"retrieval_{d}_rule_by_rule_code.jsonl")} for d in DIRS}
    ref = {d: {r["id"]: r["pred"] for r in rows(OUT / f"pipeline_{d}_rule_by_rule_code_to_code_rule.jsonl")} for d in DIRS}
    out_dir = OUT / "hardening_extra" / "transductive"
    stats = {}
    for d in DIRS:
        o = OTHER[d]
        prompts, idx, out_rows = [], [], []
        for k, it in enumerate(items[d]):
            mine = set(sel[d].get(it["id"], []))
            cands = []
            for x in items[o]:
                theirs = set(sel[o].get(x["id"], []))
                if mine & theirs:
                    cands.append((-len(mine & theirs) / (len(mine) * len(theirs)), x["id"], x))
            cands.sort(key=lambda c: (c[0], c[1]))
            exs = [{SRC[o]: x[SRC[o]], TGT[o]: ev.post_process(ref[o].get(x["id"], ""), TGT[o])} for _, _, x in cands[:2]]
            out_rows.append({"id": it["id"], "pred": ref[d].get(it["id"], "")})
            if exs and mine:
                selected = [code_by_id[d][rid] for rid in sel[d][it["id"]]]
                prompts.append(pipeline_example_prompt(it, d, selected, exs))
                idx.append(k)
        preds = gen.generate(prompts, 96, batch_size=8) if prompts else []
        for k, p in zip(idx, preds):
            out_rows[k]["pred"] = p
        write(out_dir / f"pipeline_{d}_rule_by_rule_code_to_code_rule.jsonl", out_rows)
        stats[d] = {"items_with_examples": len(idx), "items": len(items[d])}
    (RESULTS / "extra_transductive_stats.json").write_text(json.dumps(stats, indent=1) + "\n")


def ensemble(gen: rm.Generator) -> None:
    vdir = OUT / "variants" / "ensemble"
    for d in DIRS:
        code = rows(OUT / f"retrieval_{d}_rule_by_rule_code.jsonl")
        text = {r["id"]: set(r["retrieved_rule_ids"]) for r in rows(OUT / f"retrieval_{d}_rule_by_rule_text.jsonl")}
        out = []
        for r in code:
            a = set(r["retrieved_rule_ids"])
            both = a & text.get(r["id"], set())
            pick = [x for x in r["retrieved_rule_ids"] if x in (both or a)]
            out.append({"id": r["id"], "split": r["split"], "query": r["query"], "retrieved_rule_ids": pick})
        write(vdir / f"retrieval_{d}_rule_by_rule_code.jsonl", out)
        a = rm.argparse.Namespace(data_dir=PUBLIC, splits=["train", "test"], batch_size=32, max_new_tokens=96)
        rm.run_pipeline(gen, d, "retrieved_code_rule", vdir / f"pipeline_{d}_rule_by_rule_code_to_code_rule.jsonl", a,
                        vdir / f"retrieval_{d}_rule_by_rule_code.jsonl")


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    gen = rm.Generator(str(MODEL), 32)
    ensemble(gen)
    print("[extra] ensemble done", flush=True)
    transductive(gen)
    print("[extra] transductive done", flush=True)
    if (OLD / "answers.json").exists():
        res = leak_old_split(gen)
        (RESULTS / "extra_old_split.json").write_text(json.dumps(res, indent=1) + "\n")
        print(json.dumps(res, indent=1), flush=True)


if __name__ == "__main__":
    main()
