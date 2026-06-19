#!/usr/bin/env python3
"""Run the ZhuangRules rule-application prompts on a local causal LM.

This is a thin reproducibility wrapper around the authors' released prompt
builders. It preserves the paper's computation for the rule-application stage:
construct a prompt with lexicon plus either no rule, a textual grammar rule, or
a code-format grammar rule, then greedily decode a translation.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

import torch
from tqdm import tqdm
from transformers import AutoModelForCausalLM, AutoTokenizer


REPO_ROOT = Path(__file__).resolve().parents[1]
UPSTREAM_APP = REPO_ROOT / "method" / "ZhuangRules" / "src" / "rule_application"
sys.path.insert(0, str(UPSTREAM_APP))

from prompt import (  # noqa: E402
    construct_prompt_za2zh,
    construct_prompt_za2zh_no_grammar,
    construct_prompt_zh2za,
    construct_prompt_zh2za_no_grammar,
)
from prompt_code import construct_prompt_za2zh_code, construct_prompt_zh2za_code  # noqa: E402


PROMPT_BUILDERS = {
    "za2zh_no_rule": construct_prompt_za2zh_no_grammar,
    "zh2za_no_rule": construct_prompt_zh2za_no_grammar,
    "za2zh_text_rule": construct_prompt_za2zh,
    "zh2za_text_rule": construct_prompt_zh2za,
    "za2zh_code_rule": construct_prompt_za2zh_code,
    "zh2za_code_rule": construct_prompt_zh2za_code,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--data-path", default="data/zhuangrules_release/data/zhuangrules_v0_for_test.json")
    parser.add_argument("--code-grammar-path", default=None)
    parser.add_argument("--direction", choices=["za2zh", "zh2za"], default="zh2za")
    parser.add_argument(
        "--condition",
        choices=["no_rule", "text_rule", "code_rule", "retrieved_text_rule", "retrieved_code_rule"],
        default="code_rule",
    )
    parser.add_argument("--retrieval-path", default=None)
    parser.add_argument("--grammar-path", default="data/zhuangrules_release/data/zhuangrules_v0.json")
    parser.add_argument("--num-parallel-sent", type=int, default=2)
    parser.add_argument("--limit", type=int, default=0, help="0 means all examples")
    parser.add_argument("--max-new-tokens", type=int, default=96)
    parser.add_argument("--output-path", required=True)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def load_retrieval(path: str | None) -> dict[str, list[str]]:
    if path is None:
        return {}
    rows: dict[str, list[str]] = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        rows[item["id"]] = item.get("retrieved_rule_ids", [])
    return rows


def build_retrieved_prompt(item: dict, args: argparse.Namespace, retrieved_rule_ids: list[str]) -> str:
    """Prompt for the paper's end-to-end setting: apply retrieved rules."""
    if not retrieved_rule_ids:
        fallback = PROMPT_BUILDERS[f"{args.direction}_no_rule"]
        old_n = args.num_parallel_sent
        args.num_parallel_sent = 0
        try:
            return fallback(item, args)
        finally:
            args.num_parallel_sent = old_n

    is_code = args.condition == "retrieved_code_rule"
    rules = json.load(open(args.code_grammar_path if is_code else args.grammar_path, encoding="utf-8"))
    by_id = {rule["rule_id"]: rule for rule in rules}
    selected = [by_id[rule_id] for rule_id in retrieved_rule_ids if rule_id in by_id]

    src_key, tgt_name = ("za", "汉语") if args.direction == "za2zh" else ("zh", "壮语")
    src_name = "壮语" if args.direction == "za2zh" else "汉语"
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
    if args.direction == "za2zh":
        for za_word, zh_word in item["related_words"].items():
            prompt += f"壮语词语“{za_word}”在汉语中的翻译是“{zh_word}”；"
        prompt += "\n## 所以，该壮语短语或句子完整的汉语翻译是："
    else:
        for za_word, zh_word in item["related_words"].items():
            prompt += f"汉语词语“{zh_word}”在壮语中的翻译是“{za_word}”；"
        prompt += "\n## 所以，该汉语短语或句子完整的壮语翻译是："
    return prompt


def main() -> None:
    args = parse_args()
    random.seed(args.seed)
    torch.manual_seed(args.seed)

    data = json.load(open(args.data_path, encoding="utf-8"))
    if args.limit:
        data = data[: args.limit]

    if args.code_grammar_path is None:
        suffix = "za2zh" if args.direction == "za2zh" else "zh2za"
        args.code_grammar_path = f"data/zhuangrules_release/data/code_grammars/code_grammars_{suffix}.json"

    prompt_builder = None
    if not args.condition.startswith("retrieved_"):
        prompt_key = f"{args.direction}_{args.condition}"
        prompt_builder = PROMPT_BUILDERS[prompt_key]
    src_lang, tgt_lang = args.direction.split("2")
    retrieval_by_id = load_retrieval(args.retrieval_path)

    tokenizer = AutoTokenizer.from_pretrained(args.model_path, trust_remote_code=True, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        args.model_path,
        torch_dtype=torch.bfloat16 if torch.cuda.is_available() else torch.float32,
        device_map="auto",
        trust_remote_code=True,
        local_files_only=True,
    )
    model.eval()

    output_path = Path(args.output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as fout:
        for item in tqdm(data, desc=f"{args.direction}:{args.condition}"):
            if args.condition.startswith("retrieved_"):
                prompt = build_retrieved_prompt(item, args, retrieval_by_id.get(item["id"], []))
            else:
                assert prompt_builder is not None
                prompt = prompt_builder(item, args)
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
            pred = tokenizer.decode(generated[0][input_len:], skip_special_tokens=True).strip()
            fout.write(
                json.dumps(
                    {
                        "id": item["id"],
                        "query": item[src_lang],
                        "gold": item[tgt_lang],
                        "pred": pred,
                        "prompt": prompt,
                        "condition": args.condition,
                        "direction": args.direction,
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
            fout.flush()


if __name__ == "__main__":
    main()
