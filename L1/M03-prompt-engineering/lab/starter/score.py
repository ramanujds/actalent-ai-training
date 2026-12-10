"""Score your prompt: ask every complaint several times and count how often the answer is right.

Your prompt lives in prompt.txt. It can use {message} and {order_total}, which are filled in for each complaint.
If you also write a file called system.txt, its text is sent as a system message.

Run:  uv run score.py            (live, needs Ollama)
      uv run score.py --replay   (answers recorded for the starting prompt: no model needed)

Each run adds one line to scores.log, so you can show your before and after.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

import llm
from cases import CASES

RUNS = 5          # times each complaint is asked
PASS_MARK = 0.9   # share of answers that must be right
MAX_TOKENS = 30   # a clean answer like {"refund": 120} is about 10 tokens, so a longer one has failed already
HERE = Path(__file__).parent


def amount_of(answer):
    """The refund in a clean JSON answer, to show on screen. A question mark if the answer isn't clean JSON."""
    try:
        return json.loads(answer.strip())["refund"]
    except (ValueError, KeyError, TypeError):
        return "?"


def check(answer, expected):
    """Mark one answer the way the refund service would: it must be JSON, and the amount must be right."""
    try:
        refund = json.loads(answer.strip())["refund"]
    except (ValueError, KeyError, TypeError):
        return "not clean JSON"
    return "pass" if refund == expected else "wrong amount"


def fill(text, message, order_total):
    """Put the complaint into the prompt. Plain replace, so your prompt may contain { } (JSON examples) safely."""
    return text.replace("{message}", message).replace("{order_total}", str(order_total))


prompt = (HERE / "prompt.txt").read_text(encoding="utf-8")
system_file = HERE / "system.txt"
system = system_file.read_text(encoding="utf-8") if system_file.exists() else None

print("PROMPT LAB: score your prompt")
print(llm.mode())
print(f"\n{len(CASES)} complaints x {RUNS} runs. Pass mark: {PASS_MARK:.0%}\n")

counts = {"pass": 0, "wrong amount": 0, "not clean JSON": 0}
for message, order_total, expected in CASES:
    marks, amounts = [], []
    for _ in range(RUNS):
        answer = llm.ask(fill(prompt, message, order_total), system=system, max_tokens=MAX_TOKENS)
        marks.append(check(answer, expected))
        amounts.append(str(amount_of(answer)))
    for mark in marks:
        counts[mark] += 1
    print(f"  {message[:44]:<46}right {expected:>3}   {marks.count('pass')} of {RUNS}   AI said {', '.join(amounts)}")

total = len(CASES) * RUNS
rate = counts["pass"] / total
print(f"\nRight answers:      {counts['pass']} out of {total} ({rate:.0%})")
print(f"Wrong amount:       {counts['wrong amount']}")
print(f"Not clean JSON:     {counts['not clean JSON']}")
print(f"Result:             {'PASS' if rate >= PASS_MARK else 'FAIL'} (pass mark {PASS_MARK:.0%})")

if not llm.REPLAY:
    with open(HERE / "scores.log", "a", encoding="utf-8") as log:
        log.write(f"{datetime.now():%Y-%m-%d %H:%M}  {llm.MODEL}  {counts['pass']}/{total}  "
                  f"wrong amount {counts['wrong amount']}  not clean JSON {counts['not clean JSON']}\n")
