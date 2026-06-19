#!/usr/bin/env python3
"""Run the ZhuangRules rule-by-rule retrieval prompts on a local causal LM."""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
from pathlib import Path

import torch
from tqdm import tqdm
from transformers import AutoModelForCausalLM, AutoTokenizer


REPO_ROOT = Path(__file__).resolve().parents[1]
UPSTREAM_RETRIEVAL = REPO_ROOT / "method" / "ZhuangRules" / "src" / "rule_retrieval"
sys.path.insert(0, str(UPSTREAM_RETRIEVAL))

from prompt_retrieval import (  # noqa: E402
    construct_prompt_za2zh_iterative_rules,
    construct_prompt_zh2za_iterative_rules,
)


PROMPT_BUILDERS = {
    "za2zh": construct_prompt_za2zh_iterative_rules,
    "zh2za": construct_prompt_zh2za_iterative_rules,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--data-path", default="data/zhuangrules_release/data/zhuangrules_v0_for_test.json")
    parser.add_argument("--grammar-path", default="data/zhuangrules_release/data/zhuangrules_v0.json")
    parser.add_argument("--code-grammar-path", default=None)
    parser.add_argument("--direction", choices=["za2zh", "zh2za"], default="zh2za")
    parser.add_argument("--condition", choices=["text", "code"], default="code")
    parser.add_argument("--limit", type=int, default=0, help="0 means all examples")
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--max-new-tokens", type=int, default=32)
    parser.add_argument("--output-path", required=True)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def parse_yes_no(text: str, expected: int) -> list[bool]:
    """Extract one Chinese yes/no decision per queried sentence."""
    normalized = text.replace("不需要", "否").replace("需要", "是")
    decisions = re.findall(r"[是否]", normalized)
    if len(decisions) >= expected:
        return [decision == "是" for decision in decisions[:expected]]
    if "是" in normalized and "否" not in normalized:
        return [True] * expected
    if "否" in normalized and "是" not in normalized:
        return [False] * expected
    return [False] * expected


def main() -> None:
    args = parse_args()
    random.seed(args.seed)
    torch.manual_seed(args.seed)

    data = json.load(open(args.data_path, encoding="utf-8"))
    if args.limit:
        data = data[: args.limit]

    if args.code_grammar_path is None:
        args.code_grammar_path = (
            f"data/zhuangrules_release/data/code_grammars/code_grammars4retrieval_{args.direction}.json"
        )

    rules = json.load(open(args.code_grammar_path if args.condition == "code" else args.grammar_path, encoding="utf-8"))
    rule_ids = [rule["rule_id"] for rule in rules]

    # The released prompt builders expect these argparse-style attributes.
    args.use_code = args.condition == "code"
    prompt_builder = PROMPT_BUILDERS[args.direction]

    tokenizer = AutoTokenizer.from_pretrained(args.model_path, trust_remote_code=True, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        args.model_path,
        torch_dtype=torch.bfloat16 if torch.cuda.is_available() else torch.float32,
        device_map="auto",
        trust_remote_code=True,
        local_files_only=True,
    )
    model.eval()

    rows: dict[str, dict] = {
        item["id"]: {
            "id": item["id"],
            "query": item["za"] if args.direction == "za2zh" else item["zh"],
            "gold_rule_id": item["id"].rsplit("-test-", 1)[0],
            "direction": args.direction,
            "condition": f"rule_by_rule_{args.condition}",
            "retrieved_rule_ids": [],
            "raw_decisions": {},
        }
        for item in data
    }

    chunks = [data[start : start + args.batch_size] for start in range(0, len(data), args.batch_size)]
    total_steps = len(rule_ids) * len(chunks)
    with tqdm(total=total_steps, desc=f"retrieval:{args.direction}:{args.condition}") as pbar:
        for rule_idx, rule_id in enumerate(rule_ids):
            for chunk in chunks:
                prompt = prompt_builder(chunk, args, rule_idx)
                messages = [{"role": "user", "content": prompt}]
                chat_prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
                inputs = tokenizer(chat_prompt, return_tensors="pt").to(model.device)
                input_len = inputs["input_ids"].shape[-1]
                with torch.inference_mode():
                    generated = model.generate(
                        **inputs,
                        do_sample=False,
                        num_beams=1,
                        max_new_tokens=args.max_new_tokens,
                        pad_token_id=tokenizer.eos_token_id,
                    )
                raw = tokenizer.decode(generated[0][input_len:], skip_special_tokens=True).strip()
                decisions = parse_yes_no(raw, len(chunk))
                for item, is_relevant in zip(chunk, decisions):
                    row = rows[item["id"]]
                    row["raw_decisions"][rule_id] = raw
                    if is_relevant:
                        row["retrieved_rule_ids"].append(rule_id)
                pbar.update(1)

    output_path = Path(args.output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as fout:
        for item in data:
            row = rows[item["id"]]
            row["num_retrieved_rules"] = len(row["retrieved_rule_ids"])
            fout.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(
        json.dumps(
            {
                "output_path": str(output_path),
                "examples": len(data),
                "rules": len(rule_ids),
                "generations": len(rule_ids) * math.ceil(len(data) / args.batch_size),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
