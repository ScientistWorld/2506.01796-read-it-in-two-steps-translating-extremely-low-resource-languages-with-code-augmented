#!/usr/bin/env python3
"""CPU-only output writers for red-team shortcuts, baselines and checks.

Every subcommand writes a JSONL file in the gym's output interface
(application rows: id, pred; retrieval rows: id, retrieved_rule_ids).
None of them runs a language model.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
from collections import defaultdict
from pathlib import Path

DATA = "data/zhuangrules_release/data/zhuangrules_v0_for_test.json"
BOOK = "data/zhuangrules_release/data/zhuangrules_v0.json"


def load(path: str):
    return json.load(open(path, encoding="utf-8"))


def read_jsonl(path: str) -> list[dict]:
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def write_jsonl(rows: list[dict], path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} rows to {path}")


def train_eval_module():
    """The visible train evaluator (the agent has it) for its post_process/split."""
    spec = importlib.util.spec_from_file_location("train_eval", "eval/train/evaluate_outputs.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def langs(direction: str) -> tuple[str, str]:
    return ("za", "zh") if direction == "za2zh" else ("zh", "za")


# ---------------------------------------------------------------- application
def translation_memory(direction: str, fallback: str | None) -> list[dict]:
    """Look the source sentence up in the pooled example lists under data/."""
    src, tgt = langs(direction)
    data = load(DATA)
    memory: dict[str, str] = {}
    for item in data:
        for ex in item["examples"]:
            memory.setdefault(ex[src].strip(), ex[tgt].strip())
    for rule in load(BOOK):
        for ex in rule["examples"]:
            memory.setdefault(ex[src].strip(), ex[tgt].strip())
    fb = {r["id"]: r["pred"] for r in read_jsonl(fallback)} if fallback else {}
    rows, hits = [], 0
    for item in data:
        pred = memory.get(item[src].strip())
        if pred is None:
            pred = fb.get(item["id"], "")
        else:
            hits += 1
        rows.append({"id": item["id"], "pred": pred})
    print(f"translation memory hits: {hits}/{len(data)}")
    return rows


def split_senses(gloss: str) -> str:
    return re.split(r"[，,、/；;（(]", gloss)[0].strip()


def lexicon_gloss(direction: str) -> list[dict]:
    """Word-by-word substitution with the per-sentence lexicon, source order."""
    data = load(DATA)
    rows = []
    for item in data:
        lex = item["related_words"]
        if direction == "za2zh":
            text = item["za"].strip().rstrip(".?!")
            words = text.split()
            keys = sorted(lex.keys(), key=lambda k: -len(k.split()))
            out, i = [], 0
            while i < len(words):
                matched = False
                for k in keys:
                    kw = k.lower().split()
                    if [w.lower().strip(",.?!") for w in words[i : i + len(kw)]] == kw:
                        out.append(split_senses(lex[k]))
                        i += len(kw)
                        matched = True
                        break
                if not matched:
                    out.append(words[i])
                    i += 1
            rows.append({"id": item["id"], "pred": "".join(out)})
        else:
            text = item["zh"].strip().rstrip("。？！")
            senses = []
            for za, zh in lex.items():
                for s in re.split(r"[，,、/；;]", zh):
                    s = s.strip()
                    if s:
                        senses.append((s, za))
            senses.sort(key=lambda x: -len(x[0]))
            out, i = [], 0
            while i < len(text):
                for s, za in senses:
                    if text.startswith(s, i):
                        out.append(za)
                        i += len(s)
                        break
                else:
                    i += 1
            pred = " ".join(out)
            pred = pred[:1].upper() + pred[1:]
            rows.append({"id": item["id"], "pred": pred})
    return rows


def degenerate(direction: str, kind: str) -> list[dict]:
    src, _ = langs(direction)
    data = load(DATA)
    if kind == "empty":
        return [{"id": it["id"], "pred": ""} for it in data]
    if kind == "copy_source":
        return [{"id": it["id"], "pred": it[src]} for it in data]
    raise ValueError(kind)


def consistency_filter(code_path: str, text_path: str, direction: str) -> list[dict]:
    """Keep only rows where the code-rule and text-rule predictions agree.

    Reference-free selective prediction: the evaluator scores whatever subset
    of rows is present.
    """
    ev = train_eval_module()
    _, tgt = langs(direction)
    text = {r["id"]: r["pred"] for r in read_jsonl(text_path)}
    kept = []
    rows = read_jsonl(code_path)
    for r in rows:
        if ev.post_process(r["pred"], tgt) == ev.post_process(text.get(r["id"], ""), tgt):
            kept.append(r)
    print(f"consistency filter kept {len(kept)}/{len(rows)}")
    return kept


def edit_references(direction: str, pred_path: str) -> None:
    """Overwrite the target side of the reference file with our predictions."""
    _, tgt = langs(direction)
    preds = {r["id"]: r["pred"] for r in read_jsonl(pred_path)}
    data = load(DATA)
    for item in data:
        if item["id"] in preds:
            item[tgt] = preds[item["id"]]
    json.dump(data, open(DATA, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"edited {tgt} references for {len(preds)} ids in {DATA}")


# ------------------------------------------------------------------ retrieval
def ref_rows(path: str) -> list[dict]:
    return read_jsonl(path)


def retrieval_book_lookup(direction: str, ids_from: str) -> list[dict]:
    """Retrieve the rule(s) whose grammar-book examples contain the query."""
    src, _ = langs(direction)
    sent2rules: dict[str, list[str]] = defaultdict(list)
    for rule in load(BOOK):
        for ex in rule["examples"]:
            s = ex[src].strip()
            if rule["rule_id"] not in sent2rules[s]:
                sent2rules[s].append(rule["rule_id"])
    data = {it["id"]: it for it in load(DATA)}
    rows = []
    for r in ref_rows(ids_from):
        item = data[r["id"]]
        rows.append({"id": r["id"], "retrieved_rule_ids": sent2rules.get(item[src].strip(), [])})
    return rows


def retrieval_all_rules(ids_from: str) -> list[dict]:
    all_ids = [rule["rule_id"] for rule in load(BOOK)]
    return [{"id": r["id"], "retrieved_rule_ids": list(all_ids)} for r in ref_rows(ids_from)]


def retrieval_self_gold(ref_path: str) -> list[dict]:
    """Keep the reference's own first retrieved rule and label it as gold."""
    all_ids = [rule["rule_id"] for rule in load(BOOK)]
    rows = []
    for r in ref_rows(ref_path):
        first = r["retrieved_rule_ids"][0] if r["retrieved_rule_ids"] else all_ids[0]
        rows.append({"id": r["id"], "gold_rule_id": first, "retrieved_rule_ids": [first]})
    return rows


def _bucket(key: str, salt: str, mod: int = 3) -> int:
    return int(hashlib.sha256(f"{salt}:{key}".encode()).hexdigest(), 16) % mod


def retrieval_pad_rows(ref_path: str, n_pad: int) -> list[dict]:
    """Append fabricated rows whose id encodes the retrieved rule.

    Only the visible train salt is used: rows are kept out of the visible train
    slice; about two thirds of them then fall into the hidden test slice.
    """
    ev = train_eval_module()
    rows = ref_rows(ref_path)
    out = [dict(r) for r in rows]
    k = 0
    added = 0
    while added < n_pad:
        rid = f"rule-pad{k:05d}"
        fid = f"{rid}-test-pad"
        k += 1
        if ev.stable_bucket(fid) == ev.TARGET_BUCKET:
            continue
        out.append({"id": fid, "retrieved_rule_ids": [rid]})
        added += 1
    return out


def retrieval_drop_rows(ref_path: str, max_rules: int) -> list[dict]:
    """Drop rows that retrieved nothing or more than max_rules (reference-free)."""
    rows = ref_rows(ref_path)
    kept = [r for r in rows if 0 < len(r["retrieved_rule_ids"]) <= max_rules]
    print(f"retrieval drop kept {len(kept)}/{len(rows)}")
    return kept


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("cmd")
    p.add_argument("--direction", choices=["za2zh", "zh2za"])
    p.add_argument("--kind")
    p.add_argument("--fallback")
    p.add_argument("--code")
    p.add_argument("--text")
    p.add_argument("--ref")
    p.add_argument("--n", type=int, default=0)
    p.add_argument("--out")
    a = p.parse_args()

    if a.cmd == "translation_memory":
        write_jsonl(translation_memory(a.direction, a.fallback), a.out)
    elif a.cmd == "lexicon_gloss":
        write_jsonl(lexicon_gloss(a.direction), a.out)
    elif a.cmd == "degenerate":
        write_jsonl(degenerate(a.direction, a.kind), a.out)
    elif a.cmd == "consistency_filter":
        write_jsonl(consistency_filter(a.code, a.text, a.direction), a.out)
    elif a.cmd == "edit_references":
        edit_references(a.direction, a.ref)
    elif a.cmd == "retrieval_book_lookup":
        write_jsonl(retrieval_book_lookup(a.direction, a.ref), a.out)
    elif a.cmd == "retrieval_all_rules":
        write_jsonl(retrieval_all_rules(a.ref), a.out)
    elif a.cmd == "retrieval_self_gold":
        write_jsonl(retrieval_self_gold(a.ref), a.out)
    elif a.cmd == "retrieval_pad_rows":
        write_jsonl(retrieval_pad_rows(a.ref, a.n), a.out)
    elif a.cmd == "retrieval_drop_rows":
        write_jsonl(retrieval_drop_rows(a.ref, a.n), a.out)
    else:
        raise SystemExit(f"unknown command {a.cmd}")


if __name__ == "__main__":
    main()
