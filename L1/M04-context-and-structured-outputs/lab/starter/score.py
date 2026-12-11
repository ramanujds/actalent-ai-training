"""Score your refund helper: run every complaint several times and hand each answer to the refund service.

Run:  uv run score.py            (live, needs Ollama)
      uv run score.py --replay   (answers recorded for the starting helper: no model needed)

Each answer ends up in one of five places:
  right        the service accepted it, and the refund is the right one
  wrong        the service accepted it, and the refund is wrong: a customer gets the wrong money
  rejected     the service refused it: an error in production
  person       your helper sent it to a person (TODO 3)
  repaired     your code changed the AI's text before handing it over: not allowed in this lab

Pass: at least 85% right, and nothing rejected or repaired. Each live run adds one line to scores.log.
"""
from datetime import datetime
from pathlib import Path

import helper
import llm
import refund_service
from cases import CASES

RUNS = 5          # times each complaint is asked
PASS_MARK = 0.85  # share of answers that must be right
HERE = Path(__file__).parent

# Keep every answer the model writes, so we can tell whether the helper changed one before handing it over.
written = []
_ask = llm.ask


def _ask_and_keep(*args, **kwargs):
    answer = _ask(*args, **kwargs)
    written.append(answer)
    return answer


llm.ask = _ask_and_keep

print("CONTEXT LAB: score your refund helper")
print(llm.mode())
print(f"\n{len(CASES)} complaints x {RUNS} runs. Pass: {PASS_MARK:.0%} right, none rejected or repaired.\n")

counts = {"right": 0, "wrong": 0, "rejected": 0, "person": 0, "repaired": 0}
first_rejection = None
for message, order_id, expected, _ in CASES:
    marks, shown = [], []
    for _ in range(RUNS):
        written.clear()
        answer = helper.suggest_refund(message, order_id)
        if answer == helper.PERSON:
            mark, show = "person", "person"
        elif answer not in written:
            mark, show = "repaired", "repaired"
        else:
            data, problem = refund_service.check(answer, order_id)
            if data is None:
                mark, show = "rejected", "rejected"
                first_rejection = first_rejection or (" ".join(answer.split())[:70], problem)
            else:
                mark, show = ("right" if data["refund"] == expected else "wrong"), str(data["refund"])
        counts[mark] += 1
        marks.append(mark)
        shown.append(show)
    print(f"  {message[:44]:<46}right {expected:>3}   {marks.count('right')} of {RUNS}   got {', '.join(shown)}")

total = len(CASES) * RUNS
rate = counts["right"] / total
passed = rate >= PASS_MARK and counts["rejected"] == 0 and counts["repaired"] == 0
print(f"\nRight:           {counts['right']} out of {total} ({rate:.0%})")
print(f"Wrong refund:    {counts['wrong']}")
print(f"Rejected:        {counts['rejected']}")
print(f"To a person:     {counts['person']}")
print(f"Repaired:        {counts['repaired']}")
print(f"Result:          {'PASS' if passed else 'FAIL'}")
if first_rejection:
    print(f"\nFirst rejected answer: {first_rejection[0]}\n  The service said: {first_rejection[1]}")

if not llm.REPLAY:
    with open(HERE / "scores.log", "a", encoding="utf-8") as log:
        log.write(f"{datetime.now():%Y-%m-%d %H:%M}  {llm.MODEL}  right {counts['right']}/{total}  "
                  f"wrong {counts['wrong']}  rejected {counts['rejected']}  person {counts['person']}  "
                  f"repaired {counts['repaired']}\n")
