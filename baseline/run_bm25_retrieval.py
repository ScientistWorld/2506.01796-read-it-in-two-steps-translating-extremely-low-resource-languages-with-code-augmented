#!/usr/bin/env python3
"""BM25 rule-retrieval baseline for ZhuangRules.

The paper's retrieval baseline treats the test sentence as a query and ranks
grammar-book entries by lexical overlap. This script writes the same retrieval
JSONL interface used by the evaluator, so BM25 can be compared directly with
LLM rule-by-rule retrieval.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path

try:
    from rank_bm25 import BM25Okapi
except ImportError:  # pragma: no cover - exercised only in minimal local envs.
    BM25Okapi = None

try:
    import jieba
except ImportError:  # pragma: no cover - exercised only in minimal local envs.
    jieba = None


class SimpleBM25:
    """Small BM25 implementation used when rank_bm25 is unavailable."""

    def __init__(self, corpus: list[list[str]], k1: float = 1.5, b: float = 0.75) -> None:
        self.corpus = corpus
        self.k1 = k1
        self.b = b
        self.doc_len = [len(doc) for doc in corpus]
        self.avgdl = sum(self.doc_len) / len(self.doc_len) if self.doc_len else 0.0
        self.term_freqs = [Counter(doc) for doc in corpus]
        doc_freqs: Counter[str] = Counter()
        for doc in corpus:
            doc_freqs.update(set(doc))
        corpus_size = len(corpus)
        self.idf = {
            term: math.log(1.0 + (corpus_size - freq + 0.5) / (freq + 0.5))
            for term, freq in doc_freqs.items()
        }

    def get_top_n(self, query_tokens: list[str], documents: list[int], n: int) -> list[int]:
        scored = []
        for doc_index in documents:
            score = 0.0
            length = self.doc_len[doc_index]
            freqs = self.term_freqs[doc_index]
            for token in query_tokens:
                freq = freqs.get(token, 0)
                if not freq:
                    continue
                denom = freq + self.k1 * (1.0 - self.b + self.b * length / (self.avgdl or 1.0))
                score += self.idf.get(token, 0.0) * freq * (self.k1 + 1.0) / denom
            scored.append((score, doc_index))
        scored.sort(reverse=True)
        return [doc_index for _, doc_index in scored[:n]]


def tokenize(text: str) -> list[str]:
    """Tokenize mixed Chinese/Zhuang text for a lexical BM25 baseline."""
    if jieba is None:
        chinese_tokens = re.findall(r"[\u4e00-\u9fff]", text)
    else:
        chinese_tokens = [tok.strip() for tok in jieba.cut(text) if tok.strip()]
    latin_tokens = re.findall(r"[A-Za-z][A-Za-z0-9']*", text.lower())
    return chinese_tokens + latin_tokens


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-path", default="data/zhuangrules_release/data/zhuangrules_v0_for_test.json")
    parser.add_argument("--grammar-path", default="data/zhuangrules_release/data/zhuangrules_v0.json")
    parser.add_argument("--direction", choices=["za2zh", "zh2za"], required=True)
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--limit", type=int, default=0, help="0 means all examples")
    parser.add_argument("--output-path", required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    data = json.load(open(args.data_path, encoding="utf-8"))
    if args.limit:
        data = data[: args.limit]

    rules = json.load(open(args.grammar_path, encoding="utf-8"))
    rule_ids = [rule["rule_id"] for rule in rules]
    tokenized_rules = [tokenize(rule["description"]) for rule in rules]
    bm25 = BM25Okapi(tokenized_rules) if BM25Okapi is not None else SimpleBM25(tokenized_rules)

    src_key = "za" if args.direction == "za2zh" else "zh"
    output_path = Path(args.output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as fout:
        for item in data:
            query_tokens = tokenize(item[src_key])
            ranked_indexes = bm25.get_top_n(query_tokens, list(range(len(rules))), n=args.top_k)
            retrieved_rule_ids = [rule_ids[index] for index in ranked_indexes]
            fout.write(
                json.dumps(
                    {
                        "id": item["id"],
                        "query": item[src_key],
                        "gold_rule_id": item["id"].rsplit("-test-", 1)[0],
                        "direction": args.direction,
                        "condition": f"bm25_top{args.top_k}",
                        "retrieved_rule_ids": retrieved_rule_ids,
                        "num_retrieved_rules": len(retrieved_rule_ids),
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )


if __name__ == "__main__":
    main()
