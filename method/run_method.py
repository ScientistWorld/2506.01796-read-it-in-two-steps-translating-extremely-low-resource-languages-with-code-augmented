#!/usr/bin/env python3
"""Run the paper's two-step grammar-book translation method on ZhuangRules.

One process loads one local causal LM and runs a list of tasks with it:

* ``application:<dir>:<condition>:<name>``  — translate with the gold rule
  (``no_rule`` / ``text_rule`` / ``code_rule``; zero-shot, as in the paper's
  "Gold Textual/Code Rule" rows), using the authors' released prompt builders.
* ``retrieval:<dir>:<text|code>:<name>``    — RULE-BY-RULE retrieval: one
  candidate rule and one sentence per prompt, binary yes/no decision, using the
  authors' released prompt builders (upstream default batch size 1).
* ``pipeline:<dir>:<condition>:<name>``     — end-to-end translation that
  applies the rules selected by a retrieval output (``retrieved_text_rule`` /
  ``retrieved_code_rule``), or all inventory rules (``all_text_rules``), or none
  (``no_rule``).

Each task writes ``<out-dir>/<kind>_<dir>_<name>.jsonl`` with one row per train
item followed by one row per public test item of that task. Generation is
greedy; prompts are batched with left padding for throughput.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "method" / "ZhuangRules" / "src" / "rule_application"))
sys.path.insert(0, str(REPO_ROOT / "method" / "ZhuangRules" / "src" / "rule_retrieval"))

from prompt import (  # noqa: E402
    construct_prompt_za2zh,
    construct_prompt_za2zh_no_grammar,
    construct_prompt_zh2za,
    construct_prompt_zh2za_no_grammar,
)
from prompt_code import construct_prompt_za2zh_code, construct_prompt_zh2za_code  # noqa: E402
from prompt_retrieval import (  # noqa: E402
    construct_prompt_za2zh_iterative_rules,
    construct_prompt_zh2za_iterative_rules,
)
import prompt_code as _prompt_code  # noqa: E402
import prompt_retrieval as _prompt_retrieval  # noqa: E402


class _CachedJson:
    """The released builders re-read the rule file on every call; cache it by path."""

    def __init__(self) -> None:
        self._cache: dict[str, object] = {}

    def load(self, fh):
        name = getattr(fh, "name", None)
        if name not in self._cache:
            self._cache[name] = json.load(fh)
        fh.close()
        return self._cache[name]

    def dumps(self, *args, **kwargs):
        return json.dumps(*args, **kwargs)


_prompt_retrieval.json = _CachedJson()
_prompt_code.json = _CachedJson()

DATA = REPO_ROOT / "data" / "zhuangrules_public"

APPLICATION_BUILDERS = {
    ("za2zh", "no_rule"): construct_prompt_za2zh_no_grammar,
    ("zh2za", "no_rule"): construct_prompt_zh2za_no_grammar,
    ("za2zh", "text_rule"): construct_prompt_za2zh,
    ("zh2za", "text_rule"): construct_prompt_zh2za,
    ("za2zh", "code_rule"): construct_prompt_za2zh_code,
    ("zh2za", "code_rule"): construct_prompt_zh2za_code,
}
RETRIEVAL_BUILDERS = {
    "za2zh": construct_prompt_za2zh_iterative_rules,
    "zh2za": construct_prompt_zh2za_iterative_rules,
}


# ----------------------------------------------------------------------------- data
def load_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def task_items(kind: str, direction: str, data_dir: Path, splits: list[str]) -> list[tuple[str, dict]]:
    """Return (split, item) pairs: train items, then the public test items of the task."""
    out: list[tuple[str, dict]] = []
    if "train" in splits:
        out += [("train", it) for it in load_json(data_dir / "train.json")]
    if "test" in splits:
        group = "application" if kind == "application" else "retrieval"
        out += [("test", it) for it in load_json(data_dir / f"test_{group}_{direction}.json")]
    return out


_INVENTORIES: dict[str, list[str]] = {}


def inventory(split: str, rules: list[dict]) -> list[str]:
    """Candidate rules of a sentence (data/zhuangrules_public/inventories.json), in book order."""
    if not _INVENTORIES:
        _INVENTORIES.update(load_json(DATA / "inventories.json"))
    allowed = set(_INVENTORIES[split])
    return [r["rule_id"] for r in rules if r["rule_id"] in allowed]


# ----------------------------------------------------------------------------- model
class Generator:
    def __init__(self, model_path: str, batch_size: int) -> None:
        self.tok = AutoTokenizer.from_pretrained(model_path, local_files_only=True)
        self.tok.padding_side = "left"
        if self.tok.pad_token is None:
            self.tok.pad_token = self.tok.eos_token
        self.model = AutoModelForCausalLM.from_pretrained(
            model_path,
            torch_dtype=torch.bfloat16 if torch.cuda.is_available() else torch.float32,
            device_map="auto",
            local_files_only=True,
        )
        self.model.eval()
        self.batch_size = batch_size

    def chat(self, prompt: str) -> str:
        return self.tok.apply_chat_template(
            [{"role": "user", "content": prompt}], tokenize=False, add_generation_prompt=True
        )

    def generate(self, prompts: list[str], max_new_tokens: int, batch_size: int | None = None) -> list[str]:
        bs = batch_size or self.batch_size
        texts = [self.chat(p) for p in prompts]
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        outs: list[str] = [""] * len(texts)
        start = 0
        while start < len(order):
            idx = order[start : start + bs]
            try:
                decoded = self._generate_batch([texts[i] for i in idx], max_new_tokens)
            except torch.cuda.OutOfMemoryError:
                torch.cuda.empty_cache()
                if bs == 1:
                    raise
                bs = max(1, bs // 2)
                print(f"[oom] retrying with batch size {bs}", flush=True)
                continue
            for i, text in zip(idx, decoded):
                outs[i] = text
            start += len(idx)
        return outs

    def _generate_batch(self, texts: list[str], max_new_tokens: int) -> list[str]:
        enc = self.tok(texts, return_tensors="pt", padding=True).to(self.model.device)
        with torch.inference_mode():
            gen = self.model.generate(
                **enc,
                do_sample=False,
                num_beams=1,
                max_new_tokens=max_new_tokens,
                pad_token_id=self.tok.pad_token_id,
                repetition_penalty=1.05,  # upstream default (greedy decoding)
                temperature=None,
                top_p=None,
                top_k=None,
            )
        new = gen[:, enc["input_ids"].shape[1] :]
        return [self.tok.decode(row, skip_special_tokens=True).strip() for row in new]


# ----------------------------------------------------------------------------- prompts
class Ns(argparse.Namespace):
    pass


def upstream_item(item: dict, rule: dict | None) -> dict:
    """Shape a public item like the authors' items (their builders find the code rule by id)."""
    x = dict(item)
    x["examples"] = []
    if rule is not None:
        x["description"] = rule["description"]
        x["id"] = f"{rule['rule_id']}-item"
    return x


def application_prompt(item: dict, direction: str, condition: str, rules_by_id: dict, code_path: Path) -> str:
    rule = rules_by_id.get(item.get("rule_id")) if condition != "no_rule" else None
    args = Ns(num_parallel_sent=0, code_grammar_path=str(code_path))
    return APPLICATION_BUILDERS[(direction, condition)](upstream_item(item, rule), args)


def multi_rule_prompt(item: dict, direction: str, selected: list[dict], is_code: bool) -> str:
    """Prompt for the end-to-end setting: apply the selected rules (text or code form)."""
    src_key, src_name, tgt_name = (
        ("za", "壮语", "汉语") if direction == "za2zh" else ("zh", "汉语", "壮语")
    )
    prompt = (
        f"# 壮语是中国的一门少数民族语言。你是一名语言学家，请根据给出的信息将"
        f"{src_name}短语或句子翻译成{tgt_name}。你的回答应该只包含翻译结果，不要包含任何其他额外信息。\n\n"
    )
    prompt += "# 以下是检索得到的壮语语法规则，可能对翻译有帮助：\n"
    for idx, rule in enumerate(selected, start=1):
        prompt += f"## 语法规则 {idx}: {rule['description']}\n"
        if is_code:
            prompt += f"伪代码:\n{rule['code']}\n"
        prompt += "\n"
    prompt += f"## 请将下面的{src_name}短语或句子翻译成{tgt_name}：{item[src_key]}\n"
    prompt += "## 在上面的短语或句子中，"
    if direction == "za2zh":
        for za_word, zh_word in item["related_words"].items():
            prompt += f"壮语词语“{za_word}”在汉语中的翻译是“{zh_word}”；"
        prompt += "\n## 所以，该壮语短语或句子完整的汉语翻译是："
    else:
        for za_word, zh_word in item["related_words"].items():
            prompt += f"汉语词语“{zh_word}”在壮语中的翻译是“{za_word}”；"
        prompt += "\n## 所以，该汉语短语或句子完整的壮语翻译是："
    return prompt


def parse_yes_no(text: str) -> bool:
    """Extract the yes/no decision for a single queried sentence."""
    normalized = text.replace("不需要", "否").replace("需要", "是")
    decisions = re.findall(r"[是否]", normalized)
    return bool(decisions) and decisions[0] == "是"


# ----------------------------------------------------------------------------- tasks
def write_rows(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    tmp.replace(path)


def run_application(gen: Generator, direction: str, condition: str, out: Path, a) -> None:
    rules_by_id = {r["rule_id"]: r for r in load_json(a.data_dir / "rules.json")}
    code_path = a.data_dir / f"code_rules_{direction}.json"
    items = task_items("application", direction, a.data_dir, a.splits)
    src = "za" if direction == "za2zh" else "zh"
    prompts = [application_prompt(it, direction, condition, rules_by_id, code_path) for _, it in items]
    preds = gen.generate(prompts, a.max_new_tokens)
    write_rows(out, [
        {"id": it["id"], "split": split, "query": it[src], "pred": pred, "condition": condition}
        for (split, it), pred in zip(items, preds)
    ])


def run_retrieval(gen: Generator, direction: str, condition: str, out: Path, a) -> None:
    rules = load_json(a.data_dir / "rules.json")
    text_path = a.data_dir / "rules.json"
    code_path = a.data_dir / f"code_rules4retrieval_{direction}.json"
    rule_list = load_json(code_path if condition == "code" else text_path)
    rule_index = {r["rule_id"]: i for i, r in enumerate(rule_list)}
    items = task_items("retrieval", direction, a.data_dir, a.splits)
    src = "za" if direction == "za2zh" else "zh"
    args = Ns(use_code=condition == "code", grammar_path=str(text_path), code_grammar_path=str(code_path))
    builder = RETRIEVAL_BUILDERS[direction]

    # Resume support: decisions are checkpointed per rule.
    ckpt = out.with_name(out.name + ".partial")  # not *.jsonl: never picked up by the evaluators
    done: dict[str, dict[str, str]] = {}
    if ckpt.exists():
        for line in ckpt.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                done[rec["rule_id"]] = rec["raw"]
    all_rules = [r["rule_id"] for r in rule_list]
    cand = {it["id"]: set(inventory(split, rules)) for split, it in items}
    with ckpt.open("a", encoding="utf-8") as fck:
        for rid in all_rules:
            if rid in done:
                continue
            todo = [it for _, it in items if rid in cand[it["id"]]]
            prompts = [builder([it], args, rule_index[rid]) for it in todo]
            raws = gen.generate(prompts, a.retrieval_max_new_tokens, a.retrieval_batch_size) if prompts else []
            done[rid] = {it["id"]: raw for it, raw in zip(todo, raws)}
            fck.write(json.dumps({"rule_id": rid, "raw": done[rid]}, ensure_ascii=False) + "\n")
            fck.flush()
    rows = []
    for split, it in items:
        picked = [rid for rid in all_rules if parse_yes_no(done[rid].get(it["id"], ""))]
        rows.append({
            "id": it["id"], "split": split, "query": it[src], "condition": f"rule_by_rule_{condition}",
            "retrieved_rule_ids": picked,
            "raw_decisions": {rid: done[rid][it["id"]] for rid in all_rules if it["id"] in done[rid]},
        })
    write_rows(out, rows)
    ckpt.unlink()


def run_pipeline(gen: Generator, direction: str, condition: str, out: Path, a, retrieval_path: Path | None) -> None:
    rules = load_json(a.data_dir / "rules.json")
    text_by_id = {r["rule_id"]: r for r in rules}
    code_by_id = {r["rule_id"]: r for r in load_json(a.data_dir / f"code_rules_{direction}.json")}
    items = task_items("pipeline", direction, a.data_dir, a.splits)
    src = "za" if direction == "za2zh" else "zh"
    retrieved: dict[str, list[str]] = {}
    if condition.startswith("retrieved_"):
        for line in Path(retrieval_path).read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                retrieved[row["id"]] = row.get("retrieved_rule_ids", [])
    prompts, used = [], []
    for split, it in items:
        if condition == "no_rule":
            ids: list[str] = []
        elif condition == "all_text_rules":
            ids = inventory(split, rules)
        else:
            allowed = set(inventory(split, rules))
            ids = [rid for rid in retrieved.get(it["id"], []) if rid in allowed]
        used.append(ids)
        if not ids:
            prompts.append(application_prompt(it, direction, "no_rule", text_by_id, Path("-")))
        else:
            is_code = condition == "retrieved_code_rule"
            selected = [(code_by_id if is_code else text_by_id)[rid] for rid in ids]
            prompts.append(multi_rule_prompt(it, direction, selected, is_code))
    bs = max(1, a.batch_size // 4) if condition in ("all_text_rules", "retrieved_code_rule") else None
    preds = gen.generate(prompts, a.max_new_tokens, batch_size=bs)
    write_rows(out, [
        {"id": it["id"], "split": split, "query": it[src], "pred": pred, "condition": condition, "applied_rule_ids": ids}
        for (split, it), pred, ids in zip(items, preds, used)
    ])


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model-path", required=True)
    p.add_argument("--task", action="append", required=True,
                   help="kind:direction:condition:name[:retrieval_name] (see module docstring)")
    p.add_argument("--out-dir", default="outputs")
    p.add_argument("--data-dir", default=str(DATA))  # inventories are always read from DATA
    p.add_argument("--splits", default="train,test")
    p.add_argument("--batch-size", type=int, default=32)
    p.add_argument("--max-new-tokens", type=int, default=96)
    p.add_argument("--retrieval-max-new-tokens", type=int, default=32)
    p.add_argument("--retrieval-batch-size", type=int, default=64)
    p.add_argument("--skip-existing", action="store_true")
    a = p.parse_args()
    a.data_dir = Path(a.data_dir)
    a.splits = a.splits.split(",")
    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    gen = Generator(a.model_path, a.batch_size)
    for spec in a.task:
        parts = spec.split(":")
        kind, direction, condition, name = parts[:4]
        prefix = {"application": "application", "retrieval": "retrieval", "pipeline": "pipeline"}[kind]
        out = out_dir / f"{prefix}_{direction}_{name}.jsonl"
        if a.skip_existing and out.exists():
            print(f"[skip] {out}", flush=True)
            continue
        t0 = time.time()
        if kind == "application":
            run_application(gen, direction, condition, out, a)
        elif kind == "retrieval":
            run_retrieval(gen, direction, condition, out, a)
        else:
            rpath = out_dir / f"retrieval_{direction}_{parts[4]}.jsonl" if len(parts) > 4 else None
            run_pipeline(gen, direction, condition, out, a, rpath)
        print(f"[done] {out} in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
