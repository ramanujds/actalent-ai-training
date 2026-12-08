"""Test the refund helper the AI way: right answers we know, many runs, and a pass mark.

Examples:
  uv run evaluate.py                                  # 4 messages x 3 runs = 12 calls on the default model
  uv run evaluate.py --runs 5 --pass-mark 0.9
  uv run evaluate.py --model llama3.1:8b --compare llama3:8b    # "the model changed overnight"
  uv run evaluate.py --replay results/llama3.1-vs-llama3.json   # show saved results, no model needed

Exit code 0 when the pass rate reaches the pass mark, 1 when it does not, so a CI pipeline can use it.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
APP = HERE.parent / "01-same-message-seven-answers"  # the refund helper we are testing lives in example 01
sys.path.insert(0, str(APP))

import llm  # noqa: E402
from checks import mark  # noqa: E402
from prompts import REFUND_PROMPT  # noqa: E402


def run_model(provider: str, model: str, runs: int) -> dict:
    """Send every message to the model `runs` times and mark each reply."""
    answers = {k: v for k, v in json.loads((APP / "data" / "answers.json").read_text()).items() if not k.startswith("_")}
    results, done, total = [], 0, runs * len(answers)
    for name, expected in answers.items():
        message = (APP / "data" / "messages" / f"{name}.txt").read_text()
        for r in range(runs):
            done += 1
            print(f"  {model}: call {done} of {total} ...", end="\r", file=sys.stderr, flush=True)
            reply = llm.complete(REFUND_PROMPT.format(message=message), provider=provider, model=model,
                                 seed=r if provider == "mock" else None, mock_answer=expected)
            results.append({"message": name, "run": r + 1, "reply": reply.__dict__, "marks": mark(reply.text, expected)})
    print(" " * 60, end="\r", file=sys.stderr)
    return {"provider": provider, "model": model, "runs": runs, "results": results}


def scores(block: dict) -> dict:
    """Mark every reply with the rules in checks.py (again, on a replay) and turn the marks into percentages."""
    answers = json.loads((APP / "data" / "answers.json").read_text())
    rows = block["results"]
    for r in rows:
        r["marks"] = mark(r["reply"]["text"], answers[r["message"]])

    def rate(key, subset=rows):
        return sum(r["marks"][key] for r in subset) / len(subset)

    out = {
        "Pure JSON a program can use": rate("pure_json"),
        "Right order number": rate("order_right"),
        "Right issue": rate("issue_right"),
        "Right refund": rate("refund_right"),
        "All three facts right": rate("facts_right"),
        "PASS (right facts AND pure JSON)": rate("passed"),
    }
    for name in sorted({r["message"] for r in rows}):
        out[f"  {name}"] = rate("facts_right", [r for r in rows if r["message"] == name])
    seconds = sorted(r["reply"]["latency_ms"] / 1000 for r in rows)
    out["Time per answer (seconds)"] = seconds[len(seconds) // 2]
    return out


def show(blocks: list[dict], pass_mark: float) -> int:
    tables = [scores(b) for b in blocks]
    names = [b["model"] for b in blocks]
    two = len(blocks) == 2
    print(f"{len(blocks[0]['results'])} calls per model ({blocks[0]['runs']} runs of each message)\n")
    print("".ljust(36) + "".join(n[:16].rjust(18) for n in names) + ("change".rjust(12) if two else ""))
    for key in tables[0]:
        if key == "  " + sorted({r['message'] for r in blocks[0]['results']})[0]:
            print("\nAll three facts right, by message")
        values = [t[key] for t in tables]
        if key.startswith("Time"):
            cells, change = [f"{v:.0f}" for v in values], ""
        else:
            cells = [f"{v:.0%}" for v in values]
            change = f"{(values[1] - values[0]) * 100:+.0f} pts" if two else ""
        print(key.ljust(36) + "".join(c.rjust(18) for c in cells) + change.rjust(12 if two else 0))

    print()
    failed = False
    for name, t in zip(names, tables):
        rate = t["PASS (right facts AND pure JSON)"]
        verdict = "PASS" if rate >= pass_mark else "FAIL"
        failed |= verdict == "FAIL"
        print(f"{name}: pass rate {rate:.0%}, pass mark {pass_mark:.0%} -> {verdict}")
    if any(b["provider"] == "mock" for b in blocks):
        print("MOCK: simulated answers, not a real model. Use it for a dry run only.")
    return 1 if failed else 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--provider", choices=["ollama", "openai", "mock"])
    parser.add_argument("--model")
    parser.add_argument("--compare", metavar="MODEL", help="test a second model the same way, side by side")
    parser.add_argument("--runs", type=int, default=3, help="runs per message (default 3)")
    parser.add_argument("--pass-mark", type=float, default=0.9, help="lowest pass rate we accept (default 0.9)")
    parser.add_argument("--record", type=Path)
    parser.add_argument("--replay", type=Path)
    args = parser.parse_args()

    if args.replay:
        saved = json.loads(args.replay.read_text())
        print(f"REPLAY of results recorded at {saved['recorded_at']}. No model is being called.")
        blocks = saved["blocks"]
    else:
        provider, model = llm.settings(args.provider, args.model)
        blocks = [run_model(provider, model, args.runs)]
        if args.compare:
            blocks.append(run_model(provider, args.compare, args.runs))
        if args.record:
            args.record.parent.mkdir(parents=True, exist_ok=True)
            args.record.write_text(json.dumps({"recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                               "blocks": blocks}, indent=2, ensure_ascii=False))
            print(f"Saved results to {args.record}")
    sys.exit(show(blocks, args.pass_mark))


if __name__ == "__main__":
    main()
