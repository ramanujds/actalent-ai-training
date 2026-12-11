"""Step 3: What breaks. One layer fails. Where does it show?

The job: the refund helper from step 1. The order database stops answering for 4 of the 10 orders, as it would
during a short outage. Every other layer works. We compare two designs of the code around the model (helper.py):
  Weak design:  if the database doesn't answer, ask the model anyway, with "Order details are not available right
                now.", and pay any answer with the right shape. There is no order to check the rules against.
  Safe design:  if the database doesn't answer, stop. No model call. A person decides.
Regular code: rules.py needs the order too. We see what it does when the database doesn't answer.

Run:  uv run 03_when_a_layer_fails.py            (live, needs Ollama)
      uv run 03_when_a_layer_fails.py --replay   (answers recorded earlier)
"""
import textwrap

import llm
import store
from helper import PERSON, handle
from refund import CASES
from rules import suggest_refund

RUNS = 3
DOWN = ["FD-1003", "FD-1004", "FD-1006", "FD-1007"]

print("STEP 3: What breaks: the database stops answering")
print(llm.mode())
store.switch_off(DOWN)
print(f"\nThe order database doesn't answer for {len(DOWN)} of the {len(CASES)} orders: {', '.join(DOWN)}.")
print(f"Each of the {len(CASES)} complaints is sent {RUNS} times through each design.\n")

results = {"Weak": {}, "Safe": {}}
for design in results:
    for message, order_id, expected in CASES:
        results[design][message] = [handle(message, order_id, safe=design == "Safe") for _ in range(RUNS)]

print("The complaints whose order the database didn't return:")
print(f"  {'Complaint':<46}{'Right':>6}   {'Weak design paid':<20}Safe design")
for message, order_id, expected in CASES:
    if order_id in DOWN:
        weak = ", ".join(str(outcome) for outcome, _, _ in results["Weak"][message])
        safe = ", ".join(str(outcome) for outcome, _, _ in results["Safe"][message])
        print(f"  {textwrap.shorten(message, 44, placeholder='...'):<46}{expected:>6}   {weak:<20}{safe}")

affected = [case for case in CASES if case[1] in DOWN]
print(f"\n  The {len(affected) * RUNS} requests without an order{'':<10}{'Weak design':>14}{'Safe design':>14}")
rows = {}
for design, outcomes in results.items():
    counts = {"right": 0, "wrong": 0, PERSON: 0, "calls": 0, "tokens": 0, "blocked": 0}
    for message, order_id, expected in affected:
        for outcome, _, trace in outcomes[message]:
            counts[PERSON if outcome == PERSON else "right" if outcome == expected else "wrong"] += 1
            counts["calls"] += sum(step["layer"] == "Model" for step in trace)
            counts["tokens"] += sum(step["tokens_in"] + step["tokens_out"] for step in trace)
            counts["blocked"] += any("blocked" in step["what"] for step in trace)
    rows[design] = counts
for label, key in [("Paid, right amount", "right"), ("Paid, wrong amount", "wrong"), ("Sent to a person", PERSON),
                   ("Blocked by the check", "blocked"), ("Model calls", "calls"), ("Tokens", "tokens")]:
    print(f"  {label:<42}{rows['Weak'][key]:>14,}{rows['Safe'][key]:>14,}")
print(f"  The other {(len(CASES) - len(affected)) * RUNS} requests had their order, and went through both designs"
      " the same way.")

print("\nWhat the weak design's log says, for one of them:")
message, order_id, expected = next(case for case in CASES if case[1] in DOWN and case[2])
for step in results["Weak"][message][0][2]:
    print(f"  {step['layer']:<9}{step['what']}")

print("\nRegular code, for the same complaints:")
for message, order_id, expected in CASES:
    if order_id in DOWN:
        try:
            suggest_refund(message, store.find_order(order_id))
        except store.DatabaseDown as error:
            print(f"  {textwrap.shorten(message, 44, placeholder='...'):<46}DatabaseDown: {error}")

print("""
What to notice
  The failure was in the context layer, and it showed up as a wrong answer from the model layer. The model
  didn't know the order was missing. It answered anyway, in a perfect shape, and the weak design paid it.
  In the weak design, every request without an order was paid. No error was raised and nothing was
  blocked, so a dashboard of errors and rejections looks healthy. The Rs 0 for the late delivery was
  right by luck, not because the AI knew.
  Regular code failed loudly: an exception, which someone sees. The AI failed quietly: a confident guess.
  The safe design is a few lines of code around the model: no facts, no model call, a person decides.
  It also saved the model calls it didn't make.""")
