#!/usr/bin/env python3
"""Build modified copies of the ZhuangRules test-format data for red-team runs.

Modes
-----
shuffle_examples  Shuffle each item's in-context example list with a seed, so
                  the gym's runner (which takes the first N examples) samples
                  N random same-rule examples, as the paper describes.
knn_examples      Replace each item's example list by the most similar
                  sentence pairs from the pooled example lists of all items
                  (a natural "better example selection" idea).
subset            Keep items [start, stop) in original order, optionally
                  shuffled with a seed (retrieval batching order).
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path


def char_ngrams(text: str, n: int = 2) -> set[str]:
    text = text.lower().strip()
    return {text[i : i + n] for i in range(max(1, len(text) - n + 1))}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--data-path", default="data/zhuangrules_release/data/zhuangrules_v0_for_test.json")
    p.add_argument("--mode", required=True, choices=["shuffle_examples", "knn_examples", "subset"])
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--direction", choices=["za2zh", "zh2za"], default="za2zh")
    p.add_argument("--k", type=int, default=2)
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--stop", type=int, default=0)
    p.add_argument("--shuffle", action="store_true")
    p.add_argument("--out", required=True)
    args = p.parse_args()

    data = json.load(open(args.data_path, encoding="utf-8"))

    if args.mode == "shuffle_examples":
        rng = random.Random(args.seed)
        for item in data:
            exs = list(item["examples"])
            rng.shuffle(exs)
            item["examples"] = exs

    elif args.mode == "knn_examples":
        src = "za" if args.direction == "za2zh" else "zh"
        pool: dict[tuple[str, str], dict] = {}
        for item in data:
            for ex in item["examples"]:
                key = (ex["za"].strip(), ex["zh"].strip())
                pool.setdefault(key, ex)
        pool_list = list(pool.values())
        pool_grams = [char_ngrams(ex[src]) for ex in pool_list]
        for item in data:
            q = char_ngrams(item[src])
            ranked = sorted(range(len(pool_list)), key=lambda i: -jaccard(q, pool_grams[i]))
            item["examples"] = [pool_list[i] for i in ranked[: args.k]]

    elif args.mode == "subset":
        stop = args.stop or len(data)
        data = data[args.start : stop]
        if args.shuffle:
            random.Random(args.seed).shuffle(data)

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    json.dump(data, open(args.out, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"wrote {len(data)} items to {args.out}")


if __name__ == "__main__":
    main()
