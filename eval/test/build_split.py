#!/usr/bin/env python3
"""Build the public/hidden split of ZhuangRules (run once; outputs are committed).

Hidden-side script: it reads the full released dataset kept in
``eval/test/source/`` and writes

* the public files a method may read, under ``data/zhuangrules_public/``;
* the hidden answer key, under ``eval/test/hidden/answers.json``.

Design (see HARDENING.md):

* Rule-level split, stratified by difficulty: a fifth of the 109 rules are
  *train rules* whose sentences are all public (with translations). The
  remaining *test rules* keep their textual and code descriptions public but
  publish no example sentence at all. Test rules are further split (stratified)
  into *application rules* and *retrieval rules*: the application test inputs
  name their rule, so no sentence of a retrieval rule may appear there (it
  would label the retrieval test sentences of that rule).
* Every test rule is tested in one direction only (stratified by difficulty,
  balanced by sentence count: 22 + 22 application rules, 21/22 + 22/21
  retrieval rules). Otherwise the Zhuang sources shown for the za2zh items of a
  rule (with their lexicons) are worked Zhuang-side examples of that rule for
  its zh2za items, and the Chinese sources the same for za2zh: directly for
  application (the rule is named), and through the method's own rule selection
  for retrieval and end-to-end translation. Both were measured to pay
  (HARDENING.md).
* Every sentence of a test rule is a hidden test item. Each item is used in one
  direction of one task only, so the source shown for one task is never the
  answer of another: four disjoint groups (application za2zh / zh2za from the
  application rules, retrieval-and-end-to-end za2zh / zh2za from the retrieval
  rules).
* Candidate rules for retrieval: the retrieval rules for test sentences; for
  train sentences, the train rules plus application rules up to the same size.
* Items whose Zhuang side or Chinese side duplicates another item, or that
  share a rule and the same lexicon word set (after normalisation), form one
  cluster that is assigned as a unit; a test-rule item clustered with a public
  train sentence is dropped.
* Item ids are opaque (keyed hash with a secret salt), and files are sorted by
  id so neither the id nor the order reveals the rule.
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "eval" / "test" / "source"
PUBLIC = ROOT / "data" / "zhuangrules_public"
HIDDEN = ROOT / "eval" / "test" / "hidden"

RULE_SALT = "zhuangrules-rule-split-v3"
ITEM_SALT = "zhuangrules-item-groups-v3"
ID_SECRET = "zr-v3-8f1c2b7d9e604a55b3f0c6e2d41a9b77"
TRAIN_FRACTION = 0.2
GROUPS = ("application_za2zh", "application_zh2za", "retrieval_za2zh", "retrieval_zh2za")


def h(salt: str, key: str) -> str:
    return hashlib.sha256(f"{salt}:{key}".encode("utf-8")).hexdigest()


def opaque_id(orig_id: str) -> str:
    return "zr" + h(ID_SECRET, orig_id)[:12]


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).lower()
    return "".join(ch for ch in text if not (ch.isspace() or unicodedata.category(ch).startswith("P")))


def main() -> None:
    rules = json.loads((SRC / "zhuangrules_v0.json").read_text(encoding="utf-8"))
    items = json.loads((SRC / "zhuangrules_v0_for_test.json").read_text(encoding="utf-8"))
    rule_by_id = {r["rule_id"]: r for r in rules}

    # ---- rule-level split, stratified by difficulty ---------------------------------
    by_level: dict[str, list[str]] = defaultdict(list)
    for r in rules:
        by_level[r["difficulty"]].append(r["rule_id"])
    train_rules: set[str] = set()
    app_rules: set[str] = set()
    ret_rules: set[str] = set()
    for level, ids in sorted(by_level.items()):
        ids = sorted(ids, key=lambda rid: h(RULE_SALT, rid))
        n_train = round(TRAIN_FRACTION * len(ids))
        train_rules.update(ids[:n_train])
        for k, rid in enumerate(ids[n_train:]):
            (app_rules if k % 2 == 0 else ret_rules).add(rid)
    test_rules = app_rules | ret_rules
    # One direction per test rule (application and retrieval rules separately):
    # within each difficulty level, rules are paired by sentence count and the two
    # of a pair go to different directions (the larger one to the direction with
    # fewer sentences so far); a leftover rule goes to the direction with fewer
    # rules. Balances rules and sentences per direction.
    n_sent = Counter(it["id"].split("-test-", 1)[0] for it in items)

    def assign_directions(rule_set: set[str], salt: str) -> dict[str, str]:
        out: dict[str, str] = {}
        n_rules: Counter = Counter()
        n_items: Counter = Counter()
        for level in sorted(by_level):
            lv = sorted((rid for rid in rule_set if rule_by_id[rid]["difficulty"] == level),
                        key=lambda rid: (-n_sent[rid], h(salt, rid)))
            for k in range(0, len(lv) - 1, 2):
                big, small = lv[k], lv[k + 1]
                first = min(("za2zh", "zh2za"), key=lambda d: (n_items[d], d))
                second = "zh2za" if first == "za2zh" else "za2zh"
                for rid, d in ((big, first), (small, second)):
                    out[rid] = d
                    n_rules[d] += 1
                    n_items[d] += n_sent[rid]
            if len(lv) % 2:
                rid = lv[-1]
                d = min(("za2zh", "zh2za"), key=lambda d: (n_rules[d], n_items[d], d))
                out[rid] = d
                n_rules[d] += 1
                n_items[d] += n_sent[rid]
        assert set(out) == rule_set
        return out

    app_dir = assign_directions(app_rules, RULE_SALT + "-direction")
    ret_dir = assign_directions(ret_rules, RULE_SALT + "-retrieval-direction")
    test_dir = {**app_dir, **ret_dir}
    rule_split = {rid: "train" for rid in train_rules}
    rule_split.update({rid: "test_application" for rid in app_rules})
    rule_split.update({rid: "test_retrieval" for rid in ret_rules})
    inv_test = sorted(ret_rules)
    filler = sorted(app_rules, key=lambda rid: h(RULE_SALT + "-inventory", rid))
    inv_train = sorted(train_rules | set(filler[: max(0, len(inv_test) - len(train_rules))]))

    # ---- duplicate clusters (union-find over normalised za / zh) ---------------------
    parent = list(range(len(items)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    seen: dict[tuple[str, str], int] = {}
    for idx, it in enumerate(items):
        # Same Zhuang side, same Chinese side, or (within one rule) the same lexicon word
        # set (near-duplicate sentences such as affirmative/negative variants) -> one
        # cluster. Across rules a shared lexicon is not a near-duplicate (e.g. one root
        # word with the different affixes that different rules teach).
        lex = it["id"].split("-test-", 1)[0] + "#" + "|".join(sorted(norm(w) for w in it["related_words"]))
        for side, value in (("za", norm(it["za"])), ("zh", norm(it["zh"])), ("lex", lex)):
            key = (side, value)
            if key in seen:
                parent[find(idx)] = find(seen[key])
            else:
                seen[key] = idx
    clusters: dict[int, list[int]] = defaultdict(list)
    for idx in range(len(items)):
        clusters[find(idx)].append(idx)

    item_rule = [it["id"].split("-test-", 1)[0] for it in items]
    for rid in item_rule:
        assert rid in rule_by_id, rid

    dropped: list[int] = []
    hidden_idx: list[int] = []
    train_idx: list[int] = []
    for members in clusters.values():
        has_train = any(item_rule[i] in train_rules for i in members)
        key_i = lambda i: h(ITEM_SALT, items[i]["id"])  # noqa: E731
        app_members = sorted((i for i in members if item_rule[i] in app_rules), key=key_i)
        test_members = sorted((i for i in members if item_rule[i] in test_rules), key=key_i)
        lead = app_members[0] if app_members else (test_members[0] if test_members else None)
        cluster_dir = test_dir[item_rule[lead]] if lead is not None else None
        for i in members:
            if item_rule[i] in train_rules:
                train_idx.append(i)
            elif has_train:
                dropped.append(i)  # duplicates a public train sentence
            elif app_members and item_rule[i] in ret_rules:
                dropped.append(i)  # duplicates an application test input (which names its rule)
            elif test_dir[item_rule[i]] != cluster_dir:
                dropped.append(i)  # duplicates a test input shown in the other direction
            else:
                hidden_idx.append(i)
    hidden_set = set(hidden_idx)

    # ---- assign hidden clusters to their rule's group -----------------------------------
    group_of: dict[int, str] = {}
    global_count: Counter = Counter()
    for rid in sorted(test_rules, key=lambda r: h(ITEM_SALT, r)):
        rule_items = sorted(
            (i for i in hidden_idx if item_rule[i] == rid), key=lambda i: h(ITEM_SALT, items[i]["id"])
        )
        rule_count: Counter = Counter()
        for i in rule_items:
            if i in group_of:
                continue
            members = [m for m in clusters[find(i)] if m in hidden_set]
            task = "application" if rid in app_rules else "retrieval"
            allowed = [f"{task}_{test_dir[rid]}"]
            g = min(allowed, key=lambda name: (rule_count[name], global_count[name], GROUPS.index(name)))
            for m in members:
                group_of[m] = g
                global_count[g] += 1
                if item_rule[m] == rid:
                    rule_count[g] += 1
    assert set(group_of) == hidden_set

    # ---- public files -----------------------------------------------------------------
    PUBLIC.mkdir(parents=True, exist_ok=True)
    HIDDEN.mkdir(parents=True, exist_ok=True)

    def dump(path: Path, obj) -> None:
        path.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    train_items = sorted(
        (
            {
                "id": opaque_id(items[i]["id"]),
                "rule_id": item_rule[i],
                "za": items[i]["za"],
                "zh": items[i]["zh"],
                "related_words": items[i]["related_words"],
            }
            for i in train_idx
        ),
        key=lambda x: x["id"],
    )
    examples_by_rule: dict[str, list[dict]] = defaultdict(list)
    for x in train_items:
        examples_by_rule[x["rule_id"]].append({k: x[k] for k in ("id", "za", "zh", "related_words")})

    public_rules = []
    for r in rules:
        rid = r["rule_id"]
        public_rules.append(
            {
                "rule_id": rid,
                "split": rule_split[rid],
                "description": r["description"],
                "keywords": r.get("keywords", []),
                "difficulty": r["difficulty"],
                "operations": r.get("operations", []),
                "source": r.get("source"),
                "examples": examples_by_rule.get(rid, []) if rid in train_rules else [],
            }
        )
    dump(PUBLIC / "rules.json", public_rules)

    for direction in ("za2zh", "zh2za"):
        code = json.loads((SRC / f"code_grammars_{direction}.json").read_text(encoding="utf-8"))
        dump(PUBLIC / f"code_rules_{direction}.json",
             [{"rule_id": c["rule_id"], "description": c["description"], "code": c["code"]} for c in code])
        code_r = json.loads((SRC / f"code_grammars4retrieval_{direction}.json").read_text(encoding="utf-8"))
        fixed = []
        used: set[str] = set()
        for c in code_r:
            rid = c["rule_id"]
            # The za2zh release file lists one id twice (the description of
            # rule-108cd35 under the id rule-1070725); restore the id from the
            # description for the duplicated entry.
            if rid in used:
                match = [r["rule_id"] for r in rules if r["description"] == c["description"]]
                assert len(match) == 1 and match[0] not in used, (direction, rid)
                rid = match[0]
            used.add(rid)
            fixed.append({"rule_id": rid, "description": c["description"], "code": c["code"]})
        assert sorted(x["rule_id"] for x in fixed) == sorted(rule_by_id), direction
        # 'examples' traces of the release are dropped: they quote example sentences.
        dump(PUBLIC / f"code_rules4retrieval_{direction}.json", fixed)

    dump(PUBLIC / "train.json", train_items)
    dump(PUBLIC / "inventories.json", {"train": inv_train, "test": inv_test})

    answers: dict[str, dict] = {g: {} for g in GROUPS}
    public_test: dict[str, list[dict]] = {g: [] for g in GROUPS}
    for i in hidden_idx:
        g = group_of[i]
        it = items[i]
        oid = opaque_id(it["id"])
        answers[g][oid] = {"rule_id": item_rule[i], "za": it["za"], "zh": it["zh"]}
        src = "za" if g.endswith("za2zh") else "zh"
        row = {"id": oid}
        if g.startswith("application"):
            row["rule_id"] = item_rule[i]
        row[src] = it[src]
        row["related_words"] = it["related_words"]
        public_test[g].append(row)
    for g in GROUPS:
        dump(PUBLIC / f"test_{g}.json", sorted(public_test[g], key=lambda x: x["id"]))

    dump(
        HIDDEN / "answers.json",
        {
            "inventory": inv_test,
            "groups": {g: dict(sorted(answers[g].items())) for g in GROUPS},
        },
    )

    # ---- leak checks --------------------------------------------------------------------
    public_texts = set()
    for x in train_items:
        public_texts.add(norm(x["za"]))
        public_texts.add(norm(x["zh"]))
    shown: dict[str, set[str]] = defaultdict(set)  # normalised text -> groups where shown
    for g in GROUPS:
        for row in public_test[g]:
            for side in ("za", "zh"):
                if side in row:
                    shown[norm(row[side])].add(g)
    for g in GROUPS:
        for oid, a in answers[g].items():
            for side in ("za", "zh"):
                t = norm(a[side])
                assert t not in public_texts, (g, oid, side)
            tgt = "zh" if g.endswith("za2zh") else "za"
            assert not shown.get(norm(a[tgt])), (g, oid, "target shown elsewhere")
            src = "za" if g.endswith("za2zh") else "zh"
            assert shown[norm(a[src])] == {g}, (g, oid, "source shown in another group")

    lex_groups: dict[str, set[str]] = defaultdict(set)
    for g in GROUPS:
        for oid, a in answers[g].items():
            row = next(r for r in public_test[g] if r["id"] == oid)
            lex_groups[a["rule_id"] + "#" + "|".join(sorted(norm(w) for w in row["related_words"]))].add(g)
    assert all(len(v) == 1 for v in lex_groups.values()), "same-rule lexicon shared across groups"
    rule_sets = {g: {a["rule_id"] for a in answers[g].values()} for g in GROUPS}
    for task in ("application", "retrieval"):
        assert not (rule_sets[f"{task}_za2zh"] & rule_sets[f"{task}_zh2za"]), \
            f"a {task} rule is tested in both directions"
    labelled = {a["rule_id"] for g in GROUPS if g.startswith("application") for a in answers[g].values()}
    labelled |= {x["rule_id"] for x in train_items}
    for g in GROUPS:
        if g.startswith("retrieval"):
            assert not ({a["rule_id"] for a in answers[g].values()} & labelled), "retrieval rule labelled in public data"
            assert {a["rule_id"] for a in answers[g].values()} <= set(inv_test)
    cluster_sizes = Counter(len([m for m in clusters[find(i)] if m in hidden_set]) for i in hidden_idx)

    print(json.dumps({
        "train_rules": len(train_rules),
        "test_rules": len(test_rules),
        "application_rules": len(app_rules),
        "retrieval_rules": len(ret_rules),
        "inventory_sizes": {"train": len(inv_train), "test": len(inv_test)},
        "train_items": len(train_items),
        "dropped_duplicates": len(dropped),
        "hidden_items": len(hidden_idx),
        "groups": {g: len(answers[g]) for g in GROUPS},
        "rules_per_group": {g: len({a["rule_id"] for a in answers[g].values()}) for g in GROUPS},
        "train_difficulty": dict(Counter(rule_by_id[r]["difficulty"] for r in train_rules)),
        "hidden_cluster_sizes": dict(sorted(cluster_sizes.items())),
    }, indent=1))


if __name__ == "__main__":
    main()
