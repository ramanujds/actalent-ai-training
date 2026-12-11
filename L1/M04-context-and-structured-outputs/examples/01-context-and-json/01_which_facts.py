"""Step 1: The AI only knows what you send. Send the right facts, not all the facts.

The job: the refund from M3, but now the complaints don't say what things cost ("My biryani never arrived.").
The prices are in the app's own data. We try four choices of context, the facts sent along with the question,
and score each one on 10 complaints x 5 runs. The prompt is the M3 winner: rules and JSON only.
Regular code: rules.py, which reads the order from the app's data.

Run:  uv run 01_which_facts.py            (live, needs Ollama)
      uv run 01_which_facts.py --replay   (answers recorded earlier)
"""
import textwrap

import llm
from refund import (CASES, ORDERS, RUNS, build_prompt, everything_text, menu_text, order_text, score,
                    total_text)
from rules import suggest_refund

CHOICES = [
    ("Total only", "the order total, as in M3", total_text),
    ("Today's menu", "every dish at today's price, and the order total",
     lambda order_id: total_text(order_id) + "\n\n" + menu_text()),
    ("This order", "what was bought, the price paid, and how late it was", order_text),
    ("Everything", "this order, the menu, the 15-point refund policy, the last 5 orders", everything_text),
]

print("STEP 1: Which facts?")
print(llm.mode())

message, order_id, expected, _ = CASES[0]
print(f'\nThe complaints no longer say what things cost. For example: "{message}" (order {order_id})')
print("The app knows more than the customer wrote. Four choices of what to send with the question:")
for label, what, _ in CHOICES:
    print(f"  {label:<14}{what}")
print('\nWhat the AI reads with "This order":')
print(textwrap.indent(order_text(order_id), "  "))

results = []
for label, _, context in CHOICES:
    counts = score(lambda message, order_id, context=context: build_prompt(message, context(order_id)))
    results.append((label, counts))

print(f"\nEach choice scored on {len(CASES)} complaints x {RUNS} runs: how many answers had the right refund")
print(f"  {'Complaint':<44}{'Right':>6}" + "".join(f"{label:>14}" for label, _ in results) + "  Regular code")
rules_right = 0
for i, (message, order_id, expected, _) in enumerate(CASES):
    cells = ""
    for _, counts in results:
        answers = counts["answers"][i * RUNS:(i + 1) * RUNS]
        cells += f"{sum(a['amount'] == expected for a in answers)} of {RUNS}".rjust(14)
    rules_ok = suggest_refund(message, ORDERS[order_id])["refund"] == expected
    rules_right += rules_ok
    print(f"  {textwrap.shorten(message, 42, placeholder='...'):<44}{expected:>6}{cells}  {'right' if rules_ok else 'WRONG'}")

print(f"\n  {'Right answers':<50}" + "".join(f"{c['pass']:>3} of {c['total']}".rjust(14) for _, c in results)
      + f"  {rules_right} of {len(CASES)}")
print(f"  {'Tokens the model read, per question':<50}" + "".join(f"{c['tokens_in'] // c['total']:>14}" for _, c in results))
print(f"  {'Seconds per answer':<50}" + "".join(f"{c['ms'] / c['total'] / 1000:>14.1f}" for _, c in results))

menu = dict(results)["Today's menu"]["answers"][:RUNS]
print(f'\nWith today\'s menu, "{CASES[0][0]}" got: {", ".join(str(a["amount"]) for a in menu)}.')
print(f"  The customer paid Rs {CASES[0][2]}. The menu says what the biryani costs today.")

print("""
What to notice
  With only the total, the AI guesses prices. With today's menu it reads real prices, but the wrong ones:
  three prices went up this week, and the menu doesn't say how many of each item the customer bought.
  This order is the right fact: what was bought, at the price paid. It made the big jump, and it is short.
  Everything (order, menu, policy, past orders) reads about 7 times the tokens, and on a hosted model you
  pay for every one. It scored a few more here. Cure or placebo? Run it again before you pay for it.
  Regular code reads the same order and gets 8 of 10, the same 8 every time.""")
