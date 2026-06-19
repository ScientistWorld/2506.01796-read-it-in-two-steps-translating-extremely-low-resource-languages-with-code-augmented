#!/usr/bin/env python3
"""Evaluate ZhuangRules output JSONL files and write scoring/scores.json."""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

from sacrebleu.metrics import BLEU, CHRF


METHOD_MAP = {
    "no_rule": "no_rule",
    "text_rule": "gold_text_rule",
    "code_rule": "gold_code_rule",
}

PIPELINE_METHOD_MAP = {
    "text": "rule_by_rule_text_to_text_rule",
    "code": "rule_by_rule_code_to_code_rule",
}

RETRIEVAL_METHOD_MAP = {
    "text": "rule_by_rule_text",
    "code": "rule_by_rule_code",
    "bm25_top1": "bm25_top1",
    "bm25_top5": "bm25_top5",
}


def load_references(data_path: Path) -> dict[str, dict]:
    data = json.loads(data_path.read_text(encoding="utf-8"))
    return {item["id"]: item for item in data}


def has_english_char(text: str) -> bool:
    return any(("a" <= ch <= "z") or ("A" <= ch <= "Z") for ch in text)


def has_chinese_char(text: str) -> bool:
    return any("\u4e00" <= ch <= "\u9fff" for ch in text)


def post_process(text: str, lang: str) -> str:
    text = text.strip()
    if not text:
        return text
    if lang == "za":
        text = (
            text.replace("’", "'")
            .replace("‘", "'")
            .replace("。", ".")
            .replace('"', "")
            .strip()
        )
        for marker in ["# target_sentence = ", "# final_results = ", "# final_translation = "]:
            if marker in text:
                text = text.split(marker, 1)[1].split("\n", 1)[0].strip()
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        if lines:
            text = lines[0]
        match = re.search(r"[A-Za-z][A-Za-z0-9' =.-]*", text)
        if match and has_english_char(match.group(0)):
            text = match.group(0).strip()
    elif lang == "zh":
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        if lines:
            text = lines[0]
        if "：" in text:
            tail = text.rsplit("：", 1)[-1].strip()
            if has_chinese_char(tail):
                text = tail
    if text.endswith(".") or text.endswith("。"):
        text = text[:-1]
    return text.strip()


def score_file(path: Path, lang: str, references: dict[str, dict]) -> dict[str, float]:
    bleu = BLEU(lowercase=True, tokenize="zh" if lang == "zh" else None, effective_order=True)
    chrfpp = CHRF(word_order=2, lowercase=True)

    by_rule: dict[str, list[dict]] = defaultdict(list)
    for line in path.read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        item_id = item["id"]
        if item_id not in references:
            raise KeyError(f"{path} contains unknown example id: {item_id}")
        rule_id = item_id.split("-")[1]
        item["gold"] = post_process(references[item_id][lang], lang)
        item["pred"] = post_process(item["pred"], lang)
        by_rule[rule_id].append(item)

    per_rule_bleu = []
    per_rule_chrf = []
    per_rule_exact = []
    for items in by_rule.values():
        refs = [[item["gold"] for item in items]]
        preds = [item["pred"] for item in items]
        per_rule_bleu.append(bleu.corpus_score(preds, refs).score)
        per_rule_chrf.append(chrfpp.corpus_score(preds, refs).score)
        per_rule_exact.append(
            sum(1.0 for item in items if item["pred"] == item["gold"]) / len(items)
        )

    mean = lambda values: sum(values) / len(values) if values else 0.0
    return {
        "bleu": round(float(mean(per_rule_bleu)), 4),
        "chrf++": round(float(mean(per_rule_chrf)), 4),
        "exact_match": round(float(mean(per_rule_exact) * 100.0), 4),
    }


def score_retrieval_file(path: Path) -> dict[str, float]:
    recalls = []
    selection_f1s = []
    retrieved_counts = []
    for line in path.read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        retrieved_rule_ids = set(item.get("retrieved_rule_ids", item.get("predicted_rule_ids", [])))
        gold_rule_id = item["id"].split("-test-", 1)[0]
        retrieved_count = len(retrieved_rule_ids)
        hit = gold_rule_id in retrieved_rule_ids
        recalls.append(1.0 if hit else 0.0)
        precision = (1.0 / retrieved_count) if hit and retrieved_count else 0.0
        selection_f1s.append((2.0 * precision / (1.0 + precision)) if hit else 0.0)
        retrieved_counts.append(float(retrieved_count))

    mean = lambda values: sum(values) / len(values) if values else 0.0
    return {
        "recall": round(float(mean(recalls) * 100.0), 4),
        "selection_f1": round(float(mean(selection_f1s) * 100.0), 4),
        "avg_retrieved_rules": round(float(mean(retrieved_counts)), 4),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outputs-dir", default="outputs")
    parser.add_argument("--scores-path", default="scoring/scores.json")
    parser.add_argument("--data-path", default="data/zhuangrules_release/data/zhuangrules_v0_for_test.json")
    args = parser.parse_args()

    outputs_dir = Path(args.outputs_dir)
    references = load_references(Path(args.data_path))
    scores: dict[str, dict] = {"experiments": {}}
    for direction, lang in [("za2zh", "zh"), ("zh2za", "za")]:
        exp_name = f"rule_application_{direction}"
        results = {}
        for condition, method_name in METHOD_MAP.items():
            path = outputs_dir / f"{direction}_{condition}.jsonl"
            if path.exists():
                results[method_name] = score_file(path, lang, references)
        if results:
            scores["experiments"][exp_name] = {"results": results}

    for direction, lang in [("za2zh", "zh"), ("zh2za", "za")]:
        exp_name = f"end_to_end_pipeline_{direction}"
        results = {}
        for condition, method_name in PIPELINE_METHOD_MAP.items():
            path = outputs_dir / f"pipeline_{direction}_{condition}.jsonl"
            if path.exists():
                results[method_name] = score_file(path, lang, references)
        if results:
            scores["experiments"][exp_name] = {"results": results}

    for direction in ["za2zh", "zh2za"]:
        exp_name = f"rule_retrieval_{direction}"
        results = {}
        for condition, method_name in RETRIEVAL_METHOD_MAP.items():
            path = outputs_dir / f"retrieval_{direction}_{condition}.jsonl"
            if path.exists():
                results[method_name] = score_retrieval_file(path)
        if results:
            scores["experiments"][exp_name] = {"results": results}

    scores_path = Path(args.scores_path)
    scores_path.parent.mkdir(parents=True, exist_ok=True)
    scores_path.write_text(json.dumps(scores, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(scores, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
