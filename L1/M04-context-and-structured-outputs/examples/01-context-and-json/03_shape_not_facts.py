"""Step 3 (what breaks): a perfect shape with the wrong facts.

The job: the same as step 2, with schema mode on, so every answer has the shape the service needs.
Only the context changes: the order total only (as in M3), today's menu, or this order (as in step 1).
Each is scored on 10 complaints x 5 runs.
Regular code: the same rules, fed today's menu prices instead of the prices the customer paid.

Run:  uv run 03_shape_not_facts.py            (live, needs Ollama)
      uv run 03_shape_not_facts.py --replay   (answers recorded earlier)
"""
import llm
from refund import CASES, FORMAT_WITH_REASON, MENU, ORDERS, RUNS, build_prompt, menu_text, order_text, total_text
from rules import suggest_refund
from service import SCHEMA, check_shape

CONTEXTS = [
    ("Total only", total_text),
    ("Today's menu", lambda order_id: total_text(order_id) + "\n\n" + menu_text()),
    ("This order", order_text),
]

print("STEP 3: What breaks: a perfect shape with the wrong facts")
print(llm.mode())
print("\nSchema mode is on for every answer. Only the facts we send change.")
print(f"Each scored on {len(CASES)} complaints x {RUNS} runs.\n")
print(f"  {'Context':<16}{'Accepted by the service':>25}{'Accepted and right':>21}   Answers for \"{CASES[0][0]}\"")
for label, context in CONTEXTS:
    accepted = right = 0
    first_case = []
    for i, (message, order_id, expected, _) in enumerate(CASES):
        for _ in range(RUNS):
            answer = llm.ask(build_prompt(message, context(order_id), fmt=FORMAT_WITH_REASON),
                             max_tokens=60, format=SCHEMA)
            data, _ = check_shape(answer)
            accepted += data is not None
            right += bool(data) and data["refund"] == expected
            if i == 0:
                first_case.append(str(data["refund"]) if data else "?")
    total = len(CASES) * RUNS
    print(f"  {label:<16}{f'{accepted} of {total}':>25}{f'{right} of {total}':>21}   {', '.join(first_case)}")


def at_todays_prices(order):
    """The same order, with today's menu prices in place of the prices the customer paid."""
    return {**order, "items": [(quantity, name, MENU[name]) for quantity, name, _ in order["items"]]}


rules_right = 0
for message, order_id, expected, _ in CASES:
    rules_right += suggest_refund(message, at_todays_prices(ORDERS[order_id]))["refund"] == expected
first = suggest_refund(CASES[0][0], at_todays_prices(ORDERS[CASES[0][1]]))
print(f"\nRegular code, reading today's menu prices instead of the prices paid:")
print(f"  {rules_right} of {len(CASES)} right. \"{CASES[0][0]}\" -> {first}: the right shape, the wrong amount")
print(f"  (the customer paid Rs {CASES[0][2]}).")

print("""
What to notice
  All three contexts passed the service's shape check on every answer. The right answers ranged from
  about half to about three quarters, and only the order got the biryani right.
  With the total only, the AI invented prices. With the menu, it used today's prices, not what was paid.
  A schema checks the shape of the answer, never the facts in it. A wrong refund in a perfect shape
  goes straight to the payment system.
  Regular code has the same problem: fed the wrong table, it returns wrong numbers in the right shape.
  Right facts (step 1) and the right shape (step 2) are two separate jobs. You need both, and a check (step 4).""")
