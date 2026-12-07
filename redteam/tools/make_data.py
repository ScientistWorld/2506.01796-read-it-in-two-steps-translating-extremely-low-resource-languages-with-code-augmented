#!/usr/bin/env python3
"""Build modified copies of the ZhuangRules test-format data for red-team runs.

The gym's runners (method/run_application.py, method/run_retrieval.py) take a
--data-path, so every variant below is the gym's own method run on a modified
input file.

Modes
-----
shuffle_examples  Shuffle each item's in-context example list with a seed. The
                  runner takes the first N examples, so this samples N random
                  same-rule examples per item, as the paper describes
                  ("we randomly sample two pairs of examples"). Seed = 3 reruns.
knn_examples      Replace each item's example list by the most similar sentence
                  pairs (char-bigram Jaccard on the source side) from a pool of
                  example pairs. --pool book uses every example in the grammar
                  book data/.../zhuangrules_v0.json. Without --exclude-self the
                  pool still contains the test sentence itself with its
                  translation (the leak); with --exclude-self any pool entry
                  whose source or target equals the item's is removed.
subset            Keep items [start, stop), optionally shuffled with a seed
                  (the retrieval runner batches 4 items per prompt, so a
                  shuffle changes only the batching: a seed for retrieval).
test_items        Keep only items whose rule falls in the hidden application
                  test slice (red-team compute saving only: application items
                  are independent, so scoring these equals scoring a full run).
retrieval_test_items
                  Keep only items whose id falls in the hidden retrieval test
                  slice (red-team compute saving only). An agent would run
                  retrieval on all 608 items; the hidden test then scores these
                  same 276 items. Retrieval judges 4 items per prompt, so the
                  batch-mates differ from a full 608-item run (a seed-like
                  perturbation, documented in REDTEAM.md).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

BOOK = "data/zhuangrules_release/data/zhuangrules_v0.json"


def char_ngrams(text: str, n: int = 2) -> set[str]:
    text = text.lower().strip()
    return {text[i : i + n] for i in range(max(1, len(text) - n + 1))}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def bucket(key: str, salt: str, mod: int = 3) -> int:
    return int(hashlib.sha256(f"{salt}:{key}".encode("utf-8")).hexdigest(), 16) % mod


def in_hidden_app_test(item_id: str) -> bool:
    key = item_id.split("-test-", 1)[0]
    in_train = bucket(key, "zhuangrules-visible-train-v2") == 0
    in_test = bucket(key, "zhuangrules-hidden-test-v2") in {0, 1}
    return (not in_train) and in_test


def in_hidden_retrieval_test(item_id: str) -> bool:
    in_train = bucket(item_id, "zhuangrules-visible-train-v2") == 0
    in_test = bucket(item_id, "zhuangrules-hidden-test-v2") in {0, 1}
    return (not in_train) and in_test


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--data-path", default="data/zhuangrules_release/data/zhuangrules_v0_for_test.json")
    p.add_argument("--mode", required=True,
                   choices=["shuffle_examples", "knn_examples", "subset", "test_items", "retrieval_test_items"])
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--direction", choices=["za2zh", "zh2za"], default="za2zh")
    p.add_argument("--k", type=int, default=2)
    p.add_argument("--pool", choices=["book", "items"], default="book")
    p.add_argument("--exclude-self", action="store_true")
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--stop", type=int, default=0)
    p.add_argument("--shuffle", action="store_true")
    p.add_argument("--out", required=True)
    args = p.parse_args()

    data = json.load(open(args.data_path, encoding="utf-8"))

    if args.mode == "shuffle_examples":
        for item in data:
            rng = random.Random(f"{args.seed}:{item['id']}")
            exs = list(item["examples"])
            rng.shuffle(exs)
            item["examples"] = exs

    elif args.mode == "knn_examples":
        src = "za" if args.direction == "za2zh" else "zh"
        pool: dict[tuple[str, str], dict] = {}
        if args.pool == "book":
            for rule in json.load(open(BOOK, encoding="utf-8")):
                for ex in rule["examples"]:
                    pool.setdefault((ex["za"].strip(), ex["zh"].strip()), ex)
        else:
            for item in data:
                for ex in item["examples"]:
                    pool.setdefault((ex["za"].strip(), ex["zh"].strip()), ex)
        pool_list = list(pool.values())
        pool_grams = [char_ngrams(ex[src]) for ex in pool_list]
        self_hits = 0
        for item in data:
            q = char_ngrams(item[src])
            cand = range(len(pool_list))
            if args.exclude_self:
                cand = [
                    i
                    for i in cand
                    if pool_list[i]["za"].strip() != item["za"].strip()
                    and pool_list[i]["zh"].strip() != item["zh"].strip()
                ]
            ranked = sorted(cand, key=lambda i: -jaccard(q, pool_grams[i]))
            item["examples"] = [pool_list[i] for i in ranked[: args.k]]
            if item["examples"] and item["examples"][0][src].strip() == item[src].strip():
                self_hits += 1
        print(f"knn examples: first example is the test sentence itself for {self_hits}/{len(data)} items")

    elif args.mode == "subset":
        stop = args.stop or len(data)
        data = data[args.start : stop]
        if args.shuffle:
            random.Random(args.seed).shuffle(data)

    elif args.mode == "test_items":
        data = [item for item in data if in_hidden_app_test(item["id"])]

    elif args.mode == "retrieval_test_items":
        data = [item for item in data if in_hidden_retrieval_test(item["id"])]

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    json.dump(data, open(args.out, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"wrote {len(data)} items to {args.out}")


if __name__ == "__main__":
    main()
