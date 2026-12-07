#!/usr/bin/env python3
"""BM25 rule-retrieval baseline for ZhuangRules (paper Table 1).

The sentence to translate is the query; the textual rule descriptions of the
candidate inventory are the documents; the top-k rules are returned. Candidate
inventories (train / test sentences) come from data/zhuangrules_public/inventories.json,
the same inventories the evaluators use.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from rank_bm25 import BM25Okapi

try:
    import jieba
except ImportError:  # pragma: no cover
    jieba = None

DATA = Path(__file__).resolve().parents[1] / "data" / "zhuangrules_public"


def tokenize(text: str) -> list[str]:
    if jieba is None:
        han = re.findall(r"[一-鿿]", text)
    else:
        han = [t.strip() for t in jieba.cut(text) if t.strip()]
    return han + re.findall(r"[A-Za-z][A-Za-z0-9']*", text.lower())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--direction", choices=["za2zh", "zh2za"], required=True)
    ap.add_argument("--top-k", type=int, default=5)
    ap.add_argument("--output-path", required=True)
    ap.add_argument("--data-dir", default=str(DATA))
    args = ap.parse_args()
    data = Path(args.data_dir)

    rules = json.loads((data / "rules.json").read_text(encoding="utf-8"))
    train = json.loads((data / "train.json").read_text(encoding="utf-8"))
    test = json.loads((data / f"test_retrieval_{args.direction}.json").read_text(encoding="utf-8"))
    src = "za" if args.direction == "za2zh" else "zh"

    def ranker(subset: list[dict]):
        return [r["rule_id"] for r in subset], BM25Okapi([tokenize(r["description"]) for r in subset])

    inv = json.loads((data / "inventories.json").read_text(encoding="utf-8"))
    inventories = {split: ranker([r for r in rules if r["rule_id"] in set(ids)]) for split, ids in inv.items()}
    out = Path(args.output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for split, items in (("train", train), ("test", test)):
            ids, bm25 = inventories[split]
            for it in items:
                scores = bm25.get_scores(tokenize(it[src]))
                top = sorted(range(len(ids)), key=lambda i: (-scores[i], i))[: args.top_k]
                f.write(json.dumps({
                    "id": it["id"], "split": split, "query": it[src],
                    "condition": f"bm25_top{args.top_k}",
                    "retrieved_rule_ids": [ids[i] for i in top],
                }, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
