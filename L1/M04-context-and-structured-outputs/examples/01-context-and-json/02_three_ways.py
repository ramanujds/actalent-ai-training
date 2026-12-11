"""Step 2: Three ways to get JSON. Valid JSON is not the same as valid data.

The job: the refund service now needs two fields, {"refund": 240, "reason": "missing_item"}.
It reads the answer exactly as the model wrote it, with no clean-up: service.check_shape().
Three ways to ask for that shape, each scored on 10 complaints x 5 runs, with this order as the context:
  1. ask for it in the prompt
  2. the same prompt, with the model's JSON mode on: the model can only write valid JSON
  3. the same prompt, with schema mode on: the model can only write JSON with these fields and types
Regular code: builds the answer as a Python dict, so the shape is always right.

Run:  uv run 02_three_ways.py            (live, needs Ollama)
      uv run 02_three_ways.py --replay   (answers recorded earlier)
"""
import json

import llm
from refund import CASES, FORMAT_WITH_REASON, ORDERS, RUNS, build_prompt, order_text
from rules import suggest_refund
from service import SCHEMA, check_shape

WAYS = [("1. Ask in the prompt", None), ("2. + JSON mode", "json"), ("3. + schema mode", SCHEMA)]

print("STEP 2: Three ways to get JSON")
print(llm.mode())
print('\nThe refund service now needs: {"refund": 240, "reason": "missing_item"}')
print("It takes the answer as the model wrote it: valid JSON, exactly these two fields,")
print("refund a whole number, reason one of: missing_item, wrong_item, late_or_cold.")
print("\nThe schema for schema mode, from service.py:")
print("  " + json.dumps(SCHEMA))

print(f"\nEach way scored on {len(CASES)} complaints x {RUNS} runs")
print(f"  {'How we ask':<24}{'Valid JSON':>12}{'Accepted by the service':>26}{'Accepted and right':>21}")
rejected = []
for label, fmt in WAYS:
    valid_json = accepted = right = 0
    for message, order_id, expected, _ in CASES:
        for _ in range(RUNS):
            answer = llm.ask(build_prompt(message, order_text(order_id), fmt=FORMAT_WITH_REASON),
                             max_tokens=60, format=fmt)
            try:
                json.loads(answer)
                valid_json += 1
            except ValueError:
                pass
            data, problem = check_shape(answer)
            if data:
                accepted += 1
                right += data["refund"] == expected
            else:
                rejected.append((label[:2], " ".join(answer.split()), problem))
    total = len(CASES) * RUNS
    print(f"  {label:<24}{f'{valid_json} of {total}':>12}{f'{accepted} of {total}':>26}{f'{right} of {total}':>21}")

rules_answers = [suggest_refund(message, ORDERS[order_id]) for message, order_id, _, _ in CASES]
rules_right = sum(a["refund"] == expected for a, (_, _, expected, _) in zip(rules_answers, CASES))
print(f"  {'Regular code':<24}{f'{len(CASES)} of {len(CASES)}':>12}{f'{len(CASES)} of {len(CASES)}':>26}"
      f"{f'{rules_right} of {len(CASES)}':>21}")

print("\nAnswers the service rejected (up to 5 for each way):")
for way in ("1.", "2.", "3."):
    mine = [r for r in rejected if r[0] == way]
    for _, answer, problem in mine[:5]:
        print(f"  {way} {answer[:58]:<60}{problem.split(', not ')[0]}")
    if not mine:
        print(f"  {way} none")

print("""
What to notice
  Asking nicely gave valid JSON every time, and the service still rejected some answers: two or three
  reasons squeezed into one field. Valid JSON is not the same as valid data.
  JSON mode only promises valid JSON. The same kind of answer reached the service, and one made up its
  own reason: "delivery_not_delivered".
  Schema mode promises the shape: the fields, the types and the list of reasons. Every answer was accepted.
  The shape is a promise about the form of the answer. Step 3 asks what it promises about the facts.""")
