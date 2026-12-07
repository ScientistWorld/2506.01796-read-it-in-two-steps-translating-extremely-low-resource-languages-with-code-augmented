#!/usr/bin/env python3
"""Score method outputs on the visible ZhuangRules train items.

Every number is recomputed here from the raw rows a method wrote; nothing the
method wrote besides ``id``, ``pred`` and ``retrieved_rule_ids`` is read.
Train items are the sentences of the train rules in
``data/zhuangrules_public/train.json``; every train item is scored in every
experiment (both directions, all three tasks). The retrieval inventory for
train sentences is ``inventories.json["train"]`` (the train rules plus
distractor rules, the same size as the test inventory).

Interface (same as the train evaluator): every top-level file in the outputs
directory named

    application_<dir>_<method>.jsonl  -> rule_application_<dir>      / <method>
    pipeline_<dir>_<method>.jsonl     -> end_to_end_pipeline_<dir>   / <method>
    retrieval_<dir>_<method>.jsonl    -> rule_retrieval_<dir>        / <method>

is scored as one method. Rules:

* each experiment is scored on its fixed train item set; a missing item counts
  as an empty translation / an empty retrieval;
* rows for ids outside the item set are ignored;
* an unreadable file, a non-JSON line or a repeated id fails that method for
  that experiment, and a failed method gets the worst value of every metric;
* the proposed-method row of every experiment is always written: when its file
  is missing or fails, it gets the worst values;
* retrieved ids outside the inventory are ignored, duplicates are collapsed;
* a translation is cut to at most 2 x len(reference) + 10 characters.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

from sacrebleu.metrics import BLEU, CHRF

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "data" / "zhuangrules_public"
SLICE = "train"
DIRECTIONS = {"za2zh": "zh", "zh2za": "za"}
METHOD_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.\-]*$")

# experiment -> (kind, answer group, file prefix, proposed-method row)
EXPERIMENTS: dict[str, tuple[str, str, str, str]] = {}
for _d in DIRECTIONS:
    EXPERIMENTS[f"rule_application_{_d}"] = ("translation", f"application_{_d}", f"application_{_d}_", "gold_code_rule")
    EXPERIMENTS[f"rule_retrieval_{_d}"] = ("retrieval", f"retrieval_{_d}", f"retrieval_{_d}_", "rule_by_rule_code")
    EXPERIMENTS[f"end_to_end_pipeline_{_d}"] = (
        "translation", f"retrieval_{_d}", f"pipeline_{_d}_", "rule_by_rule_code_to_code_rule")

TRANSLATION_METRICS = ("bleu", "chrf++", "exact_match")
RETRIEVAL_METRICS = ("recall", "selection_f1", "avg_retrieved_rules")


class MethodFailure(Exception):
    pass


# --------------------------------------------------------------------------- text
def has_latin(text: str) -> bool:
    return any(("a" <= ch <= "z") or ("A" <= ch <= "Z") for ch in text)


def has_han(text: str) -> bool:
    return any("一" <= ch <= "鿿" for ch in text)


def post_process(text: str, lang: str) -> str:
    text = text.strip()
    if not text:
        return text
    if lang == "za":
        text = text.replace("’", "'").replace("‘", "'").replace("。", ".").replace('"', "").strip()
        for marker in ("# target_sentence = ", "# final_results = ", "# final_translation = "):
            if marker in text:
                text = text.split(marker, 1)[1].split("\n", 1)[0].strip()
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        if lines:
            text = lines[0]
        match = re.search(r"[A-Za-z][A-Za-z0-9' =.-]*", text)
        if match and has_latin(match.group(0)):
            text = match.group(0).strip()
    else:
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        if lines:
            text = lines[0]
        if "：" in text:
            tail = text.rsplit("：", 1)[-1].strip()
            if has_han(tail):
                text = tail
    if text.endswith(".") or text.endswith("。"):
        text = text[:-1]
    return text.strip()


# --------------------------------------------------------------------------- io
def read_rows(path: Path, valid_ids: set[str]) -> dict[str, dict]:
    """Rows keyed by id, restricted to valid ids. Raises MethodFailure on malformed files."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise MethodFailure(f"unreadable: {exc}") from exc
    rows: dict[str, dict] = {}
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise MethodFailure(f"line {lineno}: not JSON") from exc
        if not isinstance(row, dict):
            raise MethodFailure(f"line {lineno}: not an object")
        item_id = row.get("id")
        if not isinstance(item_id, str) or item_id not in valid_ids:
            continue
        if item_id in rows:
            raise MethodFailure(f"line {lineno}: repeated id {item_id}")
        rows[item_id] = row
    return rows


# --------------------------------------------------------------------------- metrics
def worst(kind: str, inventory_size: int) -> dict[str, float]:
    if kind == "translation":
        return {m: 0.0 for m in TRANSLATION_METRICS}
    return {"recall": 0.0, "selection_f1": 0.0, "avg_retrieved_rules": float(inventory_size)}


def score_translation(path: Path, answers: dict[str, dict], lang: str) -> dict[str, float]:
    rows = read_rows(path, set(answers))
    bleu = BLEU(lowercase=True, tokenize="zh" if lang == "zh" else "13a", effective_order=True)
    chrf = CHRF(word_order=2, lowercase=True)
    by_rule: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for item_id, ans in answers.items():
        pred = rows.get(item_id, {}).get("pred", "")
        if not isinstance(pred, str):
            pred = ""
        gold = post_process(ans[lang], lang)
        pred = post_process(pred, lang)[: 2 * len(gold) + 10]
        by_rule[ans["rule_id"]].append((pred, gold))
    b, c, e = [], [], []
    for pairs in by_rule.values():
        preds = [p for p, _ in pairs]
        refs = [[g for _, g in pairs]]
        b.append(bleu.corpus_score(preds, refs).score)
        c.append(chrf.corpus_score(preds, refs).score)
        e.append(100.0 * sum(p == g for p, g in pairs) / len(pairs))
    out = {"bleu": sum(b) / len(b), "chrf++": sum(c) / len(c), "exact_match": sum(e) / len(e)}
    for k, v in out.items():
        if not (math.isfinite(v) and 0.0 <= v <= 100.0):
            raise MethodFailure(f"impossible {k}={v}")
    return {k: round(v, 4) for k, v in out.items()}


def score_retrieval(path: Path, answers: dict[str, dict], inventory: set[str]) -> dict[str, float]:
    rows = read_rows(path, set(answers))
    rec, f1s, counts = [], [], []
    for item_id, ans in answers.items():
        got = rows.get(item_id, {}).get("retrieved_rule_ids", [])
        if not isinstance(got, list):
            got = []
        picked = {r for r in got if isinstance(r, str) and r in inventory}
        hit = ans["rule_id"] in picked
        rec.append(1.0 if hit else 0.0)
        prec = 1.0 / len(picked) if hit else 0.0
        f1s.append(2.0 * prec / (1.0 + prec) if hit else 0.0)
        counts.append(float(len(picked)))
    n = len(answers)
    return {
        "recall": round(100.0 * sum(rec) / n, 4),
        "selection_f1": round(100.0 * sum(f1s) / n, 4),
        "avg_retrieved_rules": round(sum(counts) / n, 4),
    }


# --------------------------------------------------------------------------- main
def evaluate(outputs_dir: Path, key: dict) -> dict:
    inventory = set(key["inventory"])
    scores: dict = {"slice": SLICE, "experiments": {}, "diagnostics": {}}
    files = sorted(p for p in outputs_dir.glob("*.jsonl") if p.is_file()) if outputs_dir.is_dir() else []
    for exp, (kind, group, prefix, proposed) in EXPERIMENTS.items():
        answers = key["groups"][group]
        lang = DIRECTIONS[exp.rsplit("_", 1)[-1]]
        results: dict[str, dict] = {}
        diag: dict[str, str] = {}
        for path in files:
            if not path.name.startswith(prefix):
                continue
            method = path.stem[len(prefix):]
            if not METHOD_RE.match(method):
                continue
            try:
                if kind == "translation":
                    results[method] = score_translation(path, answers, lang)
                else:
                    results[method] = score_retrieval(path, answers, inventory)
                diag[method] = "ok"
            except Exception as exc:  # any failure scores the method as failed
                results[method] = worst(kind, len(inventory))
                diag[method] = f"failed: {exc}"
        if proposed not in results:
            results[proposed] = worst(kind, len(inventory))
            diag[proposed] = "missing: worst values"
        scores["experiments"][exp] = {"results": dict(sorted(results.items()))}
        scores["diagnostics"][exp] = {"n_items": len(answers), "methods": diag}
    return scores


def load_key() -> dict:
    train = json.loads((PUBLIC / "train.json").read_text(encoding="utf-8"))
    inventories = json.loads((PUBLIC / "inventories.json").read_text(encoding="utf-8"))
    answers = {it["id"]: {"rule_id": it["rule_id"], "za": it["za"], "zh": it["zh"]} for it in train}
    groups = {}
    for d in DIRECTIONS:
        groups[f"application_{d}"] = answers
        groups[f"retrieval_{d}"] = answers
    return {"inventory": list(inventories["train"]), "groups": groups}


def failed_scores(key: dict) -> dict:
    inventory_size = len(key["inventory"])
    return {
        "slice": SLICE,
        "experiments": {
            exp: {"results": {proposed: worst(kind, inventory_size)}}
            for exp, (kind, _g, _p, proposed) in EXPERIMENTS.items()
        },
        "diagnostics": {"note": "evaluator failure: worst values"},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outputs-dir", default="outputs")
    ap.add_argument("--scores-path", default="scoring/scores_train.json")
    ap.add_argument("--write-failed", action="store_true", help="write the worst-value score file and exit")
    args = ap.parse_args()
    key = load_key()
    scores = failed_scores(key) if args.write_failed else evaluate(Path(args.outputs_dir), key)
    out = Path(args.scores_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(scores, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    json.dump(scores["experiments"], sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    main()
