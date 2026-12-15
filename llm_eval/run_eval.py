"""Run the evaluation dataset against a bot and print a readable report.

    python -m llm_eval.run_eval                 # demo bot, offline
    python -m llm_eval.run_eval --bot anthropic # real LLM (needs ANTHROPIC_API_KEY)
"""
import argparse
import json
from pathlib import Path

from llm_eval.bot import AnthropicBot, DemoSupportBot
from llm_eval.evaluators import check_consistency, evaluate_case

HERE = Path(__file__).parent


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bot", choices=["demo", "anthropic"], default="demo")
    args = parser.parse_args()

    bot = DemoSupportBot() if args.bot == "demo" else AnthropicBot()
    data = json.loads((HERE / "dataset.json").read_text(encoding="utf-8"))

    rows, failed = [], 0
    for case in data["cases"]:
        result = bot.reply(case["input"])
        failures = evaluate_case(result, case)
        failed += bool(failures)
        rows.append({"id": case["id"], "category": case["category"],
                     "passed": not failures, "failures": failures,
                     "reply": result["text"]})
        status = "PASS" if not failures else "FAIL"
        print(f"[{status}] {case['id']:<34} {case['category']}")
        for f in failures:
            print(f"        - {f}")

    for group in data["paraphrase_groups"]:
        results = [bot.reply(t) for t in group["inputs"]]
        failures = check_consistency(results)
        failed += bool(failures)
        status = "PASS" if not failures else "FAIL"
        print(f"[{status}] {group['id']:<34} consistency")
        for f in failures:
            print(f"        - {f}")

    total = len(data["cases"]) + len(data["paraphrase_groups"])
    print(f"\n{total - failed}/{total} checks passed")
    (HERE / "results.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
