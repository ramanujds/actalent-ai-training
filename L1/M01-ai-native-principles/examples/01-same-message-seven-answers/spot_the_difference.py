"""Spot the Difference: send the SAME customer message to the SAME model 7 times and see what changes.

Examples:
  uv run spot_the_difference.py                          # 7 runs of message B
  uv run spot_the_difference.py --temperature 0          # "less creative": does it fix it?
  uv run spot_the_difference.py --task summary           # Bug or Feature? opener: one message, 3 summaries
  uv run spot_the_difference.py --record runs/b.json     # save the runs the night before
  uv run spot_the_difference.py --replay runs/b.json     # show saved runs in class, no model needed
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import llm
from prompts import FIELDS, REFUND_PROMPT, SUMMARY_PROMPT

HERE = Path(__file__).parent
WIDTH = 14  # characters per column in the table


def read_reply(text: str) -> tuple[dict | None, bool]:
    """Read what a reply says for each field. Returns (fields, pure).

    pure is True only when the WHOLE reply is one JSON object: the only kind a program can use as is.
    To show the room what the model said, we also dig the fields out of JSON wrapped in chat,
    JSON with // comments, and even broken JSON such as "refund_amount": 349 + 60.
    fields is None only when there is no JSON in the reply at all (for example, a refusal).
    """
    try:
        value = json.loads(text)
        if isinstance(value, dict):
            return value, True
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None, False
    block = match.group(0)
    for candidate in (block, re.sub(r"\s*//[^\n]*", "", block)):  # as written, then without // comments
        try:
            value = json.loads(candidate)
            if isinstance(value, dict):
                return value, False
        except json.JSONDecodeError:
            pass
    found = {}  # still broken: read each field's value as written on its line
    for field in FIELDS:
        line = re.search(rf'"{field}"\s*:\s*(.+?)\s*,?\s*(//[^\n]*)?\n', block + "\n")
        if line:
            raw = line.group(1).strip().strip('"')
            found[field] = "(a list)" if raw in ("[", "{") else raw
    return (found or None), False


def short(value) -> str:
    text = "-" if value is None else " ".join(str(value).split())
    return (text[: WIDTH - 2] + "..") if len(text) > WIDTH else text.ljust(WIDTH)


def collect(args) -> dict:
    """Call the model args.runs times with the same prompt."""
    provider, model = llm.settings(args.provider, args.model)
    if args.task == "summary":
        name = "long-message"
        prompt = SUMMARY_PROMPT.format(message=(HERE / "data" / "long-message.txt").read_text())
        answer = None
    else:
        name = args.message
        prompt = REFUND_PROMPT.format(message=(HERE / "data" / "messages" / f"{name}.txt").read_text())
        answer = json.loads((HERE / "data" / "answers.json").read_text()).get(name)

    runs = []
    for i in range(args.runs):
        print(f"  run {i + 1} of {args.runs} ...", end="\r", file=sys.stderr, flush=True)
        try:
            reply = llm.complete(prompt, provider=provider, model=model, temperature=args.temperature,
                                 seed=i if provider == "mock" else None, mock_answer=answer)
        except llm.ParameterRejected as reason:
            raise SystemExit(f"\n{reason}\nThis model has no 'less creative' dial at all. "
                             "Use --provider ollama to show the temperature switch.")
        runs.append(reply.__dict__)
    print(" " * 40, end="\r", file=sys.stderr)
    return {
        "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "task": args.task, "input": name, "provider": provider, "model": model,
        "temperature": args.temperature, "prompt": prompt, "runs": runs,
    }


def report_refund(session: dict) -> None:
    texts = [r["text"] for r in session["runs"]]
    read = [read_reply(t) for t in texts]
    replies = [fields for fields, _ in read]
    n = len(texts)

    # 1. One row per field, one column per run.
    header = "field".ljust(WIDTH) + " | " + " | ".join(f"run {i + 1}".ljust(WIDTH) for i in range(n))
    print(header)
    print("-" * len(header))
    changed = 0
    for field in FIELDS:
        values = [("(no JSON)" if r is None else r.get(field, "(missing)")) for r in replies]
        differs = len({json.dumps(v, sort_keys=True) for v in values}) > 1
        changed += differs
        print(field.ljust(WIDTH) + " | " + " | ".join(short(v) for v in values) + ("   <-- differs" if differs else ""))

    # 2. The numbers to read out to the room.
    right = json.loads((HERE / "data" / "answers.json").read_text()).get(session["input"], {})
    refunds = [r.get("refund_amount") if r else None for r in replies]
    print()
    print(f"Different answers:             {len(set(texts))} out of {n}")
    print(f"Fields that changed:           {changed} out of {len(FIELDS)}")
    print(f"Pure JSON a program can use:   {sum(pure for _, pure in read)} out of {n}")
    print(f"No JSON at all:                {sum(r is None for r in replies)} out of {n}")
    if right:
        print(f"Refund amounts it gave:        {' | '.join(dict.fromkeys(str(v) for v in refunds if v is not None))}")
        ok = sum(_amount(v) == right["refund_amount"] for v in refunds)
        print(f"{'Right refund (Rs ' + str(right['refund_amount']) + '):':<31}{ok} out of {n}")
        if right["order_id"] is None:
            guessed = sum(bool(r and r.get("order_id")) for r in replies)
            print(f"Picked an order number anyway: {guessed} out of {n} (the customer gave two)")
    _timing(session)


def report_summary(session: dict) -> None:
    texts = [r["text"].strip() for r in session["runs"]]
    for i, text in enumerate(texts, 1):
        print(f"Run {i}: {text}\n")
    words = [len(t.split()) for t in texts]
    print(f"Different summaries:           {len(set(texts))} out of {len(texts)}")
    print(f"Length in words:               {min(words)} to {max(words)}")
    allergy = sum("allerg" in t.lower() or "peanut" in t.lower() for t in texts)
    charged = sum(any(w in t.lower() for w in ("twice", "double", "duplicate", "two times")) for t in texts)
    print(f"Mention the allergy:           {allergy} out of {len(texts)}")
    print(f"Mention the double charge:     {charged} out of {len(texts)}")
    _timing(session)


def _amount(value):
    """60, 60.0, "60" and "Rs 60" are all 60. Anything else ("349 + 60", "about 60") is None."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    match = re.fullmatch(r"\s*(?:Rs\.?|INR)?\s*(\d+(?:\.\d+)?)\s*", str(value or ""))
    return float(match.group(1)) if match else None


def _timing(session: dict) -> None:
    seconds = sorted(r["latency_ms"] / 1000 for r in session["runs"])
    print(f"Time per answer:               about {seconds[len(seconds) // 2]:.0f} s (slowest {seconds[-1]:.0f} s)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--task", choices=["refund", "summary"], default="refund")
    parser.add_argument("--message", default="B-angry-customer", help="file name in data/messages, without .txt")
    parser.add_argument("--runs", type=int, help="default 7 for refund, 3 for summary")
    parser.add_argument("--provider", choices=["ollama", "openai", "mock"])
    parser.add_argument("--model")
    parser.add_argument("--temperature", type=float, help="0 = least creative. Works on ollama; many OpenAI models refuse it")
    parser.add_argument("--record", type=Path, help="save the runs to this file")
    parser.add_argument("--replay", type=Path, help="show runs saved earlier instead of calling a model")
    parser.add_argument("--show-raw", action="store_true", help="also print every reply in full")
    args = parser.parse_args()
    args.runs = args.runs or (3 if args.task == "summary" else 7)

    if args.replay:
        session = json.loads(args.replay.read_text())
        print(f"REPLAY of runs recorded at {session['recorded_at']}. No model is being called.")
    else:
        session = collect(args)
        if args.record:
            args.record.parent.mkdir(parents=True, exist_ok=True)
            args.record.write_text(json.dumps(session, indent=2, ensure_ascii=False))
            print(f"Saved {len(session['runs'])} runs to {args.record}")

    temperature = "default" if session["temperature"] is None else session["temperature"]
    print(f"Message: {session['input']} | model: {session['provider']} {session['model']} | "
          f"temperature: {temperature} | runs: {len(session['runs'])}")
    if session["provider"] == "mock":
        print("MOCK: simulated answers, not a real model. Use it for a dry run only.")
    print()
    if args.show_raw:
        for i, r in enumerate(session["runs"], 1):
            print(f"--- run {i} ---\n{r['text']}\n")
    (report_summary if session["task"] == "summary" else report_refund)(session)


if __name__ == "__main__":
    main()
