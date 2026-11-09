"""Command-line entry point for the original benchmark workflow."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .storage import make_store
from .workflow import generate_outputs, judge_outputs
from .agreement import analyse


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="vietllm-bench",
        description="Vietnamese LLM benchmark: generation, judging and held-out agreement")
    parser.add_argument("--local-dir", help="Directory containing PROMPT_BANK.csv and MODEL_OUTPUTS.csv")
    sub = parser.add_subparsers(dest="command", required=True)

    generation = sub.add_parser("generate", help="Fill only empty model-response cells")
    generation.add_argument("--model", choices=["Qwen", "DeepSeek"], required=True)
    generation.add_argument("--run", type=int, choices=[1, 2])
    generation.add_argument("--limit", type=int)
    generation.add_argument("--batch-size", type=int, default=10)
    generation.add_argument("--temperature", type=float, default=0.3)
    generation.add_argument("--max-tokens", type=int, default=512)
    generation.add_argument("--execute", action="store_true", help="Actually send requests and write results")

    judge = sub.add_parser("judge", help="Evaluate Run 2; never rewrite existing labels")
    judge.add_argument("--limit", type=int)
    judge.add_argument("--batch-size", type=int, default=10)
    judge.add_argument("--execute", action="store_true", help="Actually send requests and append labels")

    analysis = sub.add_parser("agreement", help="Calculate human–Claude reliability")
    analysis.add_argument("--output", default="results/human_claude_agreement.json")

    args = parser.parse_args(argv)
    store = make_store(args)
    if args.command == "generate":
        result = generate_outputs(store, args.model, args.run, args.limit, args.execute,
                                  batch_size=args.batch_size,
                                  temperature=args.temperature, max_tokens=args.max_tokens)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "judge":
        result = judge_outputs(store, args.limit, args.execute, batch_size=args.batch_size)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(analyse(store, args.output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
