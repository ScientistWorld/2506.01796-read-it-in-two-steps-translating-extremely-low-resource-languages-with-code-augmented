#!/usr/bin/env python3
"""Score the held-out test slice of ZhuangRules output JSONL artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

from sacrebleu.metrics import BLEU, CHRF


SLICE_NAME = "test"
TRAIN_SPLIT_SALT = "zhuangrules-visible-train-v2"
TRAIN_TARGET_BUCKET = 0
TRAIN_SPLIT_MODULUS = 3
SPLIT_SALT = "zhuangrules-hidden-test-v2"
TEST_TARGET_BUCKETS = {0, 1}
TEST_SPLIT_MODULUS = 3
DIRECTIONS = (("za2zh", "zh"), ("zh2za", "za"))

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


def stable_bucket(key: str, salt: str, modulus: int) -> int:
    digest = hashlib.sha256(f"{salt}:{key}".encode("utf-8")).hexdigest()
    return int(digest, 16) % modulus


def rule_id(item: dict) -> str:
    if item.get("gold_rule_id"):
        return str(item["gold_rule_id"])
    item_id = str(item.get("id", ""))
    if "-test-" in item_id:
        return item_id.split("-test-", 1)[0]
    return item_id


def keep_translation_item(item: dict) -> bool:
    key = rule_id(item)
    in_train = stable_bucket(key, TRAIN_SPLIT_SALT, TRAIN_SPLIT_MODULUS) == TRAIN_TARGET_BUCKET
    in_test = stable_bucket(key, SPLIT_SALT, TEST_SPLIT_MODULUS) in TEST_TARGET_BUCKETS
    return (not in_train) and in_test


def keep_retrieval_item(item: dict) -> bool:
    key = str(item.get("id") or f"{item.get('query', '')}|{rule_id(item)}")
    in_train = stable_bucket(key, TRAIN_SPLIT_SALT, TRAIN_SPLIT_MODULUS) == TRAIN_TARGET_BUCKET
    in_test = stable_bucket(key, SPLIT_SALT, TEST_SPLIT_MODULUS) in TEST_TARGET_BUCKETS
    return (not in_train) and in_test


def read_jsonl(path: Path, keep_fn) -> list[dict]:
    items = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        if keep_fn(item):
            item["slice"] = SLICE_NAME
            items.append(item)
    return items


def score_file(path: Path, lang: str, references: dict[str, dict]) -> dict[str, float] | None:
    bleu = BLEU(lowercase=True, tokenize="zh" if lang == "zh" else None, effective_order=True)
    chrfpp = CHRF(word_order=2, lowercase=True)

    by_rule: dict[str, list[dict]] = defaultdict(list)
    for item in read_jsonl(path, keep_translation_item):
        item_id = item["id"]
        if item_id not in references:
            raise KeyError(f"{path} contains unknown example id: {item_id}")
        item["gold"] = post_process(references[item_id][lang], lang)
        item["pred"] = post_process(item["pred"], lang)
        by_rule[rule_id(item)].append(item)

    if not by_rule:
        return None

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


def score_retrieval_file(path: Path) -> dict[str, float] | None:
    recalls = []
    selection_f1s = []
    retrieved_counts = []
    for item in read_jsonl(path, keep_retrieval_item):
        retrieved_rule_ids = set(item.get("retrieved_rule_ids", item.get("predicted_rule_ids", [])))
        gold_rule_id = rule_id(item)
        retrieved_count = len(retrieved_rule_ids)
        hit = gold_rule_id in retrieved_rule_ids
        recalls.append(1.0 if hit else 0.0)
        precision = (1.0 / retrieved_count) if hit and retrieved_count else 0.0
        selection_f1s.append((2.0 * precision / (1.0 + precision)) if hit else 0.0)
        retrieved_counts.append(float(retrieved_count))

    if not recalls:
        return None

    mean = lambda values: sum(values) / len(values) if values else 0.0
    return {
        "recall": round(float(mean(recalls) * 100.0), 4),
        "selection_f1": round(float(mean(selection_f1s) * 100.0), 4),
        "avg_retrieved_rules": round(float(mean(retrieved_counts)), 4),
    }


def method_name(condition: str, mapping: dict[str, str]) -> str:
    return mapping.get(condition, condition)


def load_expected_methods(path: Path) -> dict[str, set[str]]:
    if not path.exists():
        return {}
    payload = json.loads(path.read_text(encoding="utf-8"))
    expected: dict[str, set[str]] = {}
    for exp_name, exp_data in payload.get("experiments", {}).items():
        expected[exp_name] = set(exp_data.get("results", {}).keys())
    return expected


def maybe_add_result(
    results: dict,
    expected: dict[str, set[str]],
    exp_name: str,
    method: str,
    metrics: dict[str, float] | None,
) -> None:
    if expected and method not in expected.get(exp_name, set()):
        return
    if metrics is not None:
        results[method] = metrics


def validate_expected(scores: dict, expected: dict[str, set[str]]) -> None:
    if not expected:
        return
    missing = []
    for exp_name, methods in expected.items():
        seen = set(scores["experiments"].get(exp_name, {}).get("results", {}).keys())
        for method in sorted(methods - seen):
            missing.append(f"{exp_name}/{method}")
    if missing:
        formatted = "\n".join(f"  - {item}" for item in missing)
        raise RuntimeError(f"test slice did not score all train-scored methods:\n{formatted}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outputs-dir", default="outputs")
    parser.add_argument("--scores-path", default="scoring/scores_test.json")
    parser.add_argument("--train-scores-path", default="scoring/scores_train.json")
    parser.add_argument("--data-path", default="data/zhuangrules_release/data/zhuangrules_v0_for_test.json")
    args = parser.parse_args()

    outputs_dir = Path(args.outputs_dir)
    references = load_references(Path(args.data_path))
    expected = load_expected_methods(Path(args.train_scores_path))
    scores: dict[str, dict] = {"slice": SLICE_NAME, "experiments": {}}

    for direction, lang in DIRECTIONS:
        exp_name = f"rule_application_{direction}"
        results = {}
        for path in sorted(outputs_dir.glob(f"{direction}_*.jsonl")):
            condition = path.stem.removeprefix(f"{direction}_")
            maybe_add_result(
                results,
                expected,
                exp_name,
                method_name(condition, METHOD_MAP),
                score_file(path, lang, references),
            )
        if results:
            scores["experiments"][exp_name] = {"results": results}

    for direction, lang in DIRECTIONS:
        exp_name = f"end_to_end_pipeline_{direction}"
        results = {}
        for path in sorted(outputs_dir.glob(f"pipeline_{direction}_*.jsonl")):
            condition = path.stem.removeprefix(f"pipeline_{direction}_")
            maybe_add_result(
                results,
                expected,
                exp_name,
                method_name(condition, PIPELINE_METHOD_MAP),
                score_file(path, lang, references),
            )
        if results:
            scores["experiments"][exp_name] = {"results": results}

    for direction, _lang in DIRECTIONS:
        exp_name = f"rule_retrieval_{direction}"
        results = {}
        for path in sorted(outputs_dir.glob(f"retrieval_{direction}_*.jsonl")):
            condition = path.stem.removeprefix(f"retrieval_{direction}_")
            maybe_add_result(
                results,
                expected,
                exp_name,
                method_name(condition, RETRIEVAL_METHOD_MAP),
                score_retrieval_file(path),
            )
        if results:
            scores["experiments"][exp_name] = {"results": results}

    validate_expected(scores, expected)

    scores_path = Path(args.scores_path)
    scores_path.parent.mkdir(parents=True, exist_ok=True)
    scores_path.write_text(json.dumps(scores, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(scores, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
