"""Step 4: Examples in the prompt help, and they can bias the answer.

The job: the refund prompt from step 2 (rules and JSON only), with worked examples added.
A worked example is a complaint shown together with the right answer, inside the prompt.
A prompt with examples like this is called a few-shot prompt.
Three versions, each scored on 10 complaints x 5 runs:
  no examples
  3 examples that all refund the whole order
  4 examples that are different from each other

Run:  uv run 04_few_shot.py            (live, needs Ollama)
      uv run 04_few_shot.py --replay   (answers recorded earlier)
"""
import textwrap

import llm
from refund import build_prompt, score

WHOLE_ORDER = [
    ("My Rs 400 butter chicken never arrived.", 400, 400),
    ("Everything in my Rs 700 order was wrong.", 700, 700),
    ("The Rs 350 pizza was missing.", 350, 350),
]
VARIED = [
    ("My Rs 160 raita never arrived.", 480, 160),
    ("The biryani came 50 minutes late.", 450, 0),
    ("2 rotis were missing, Rs 15 each.", 300, 30),
    ("Everything in my Rs 640 order was wrong.", 640, 640),
]

print("STEP 4: Examples, and the Copycat problem")
print(llm.mode())

print("\nThe 3 examples that all refund the whole order:")
for message, order_total, refund in WHOLE_ORDER:
    print(f'  "{message}"  order Rs {order_total}  ->  {{"refund": {refund}}}')
print("The 4 varied examples:")
for message, order_total, refund in VARIED:
    print(f'  "{message}"  order Rs {order_total}  ->  {{"refund": {refund}}}')

print(f"\n  {'Prompt':<40}Right answers")
for label, examples in [("Rules and JSON only (step 2)", ()), ("+ 3 whole-order examples", WHOLE_ORDER),
                        ("+ 4 varied examples", VARIED)]:
    counts = score(lambda message, total, examples=examples: build_prompt(message, total, rules=True, fmt=True,
                                                                         examples=examples))
    rate = counts["pass"] / counts["total"]
    print(f"  {label:<40}{counts['pass']:>3} of {counts['total']}  ({rate:>4.0%})")
    wrong = {}
    for answer in counts["answers"]:
        if answer["mark"] != "pass":
            key = (answer["message"], answer["expected"], answer["order_total"])
            wrong.setdefault(key, []).append(answer["amount"])
    for (message, expected, order_total), amounts in wrong.items():
        print(f"      wrong: {textwrap.shorten(message, 44, placeholder='...'):<46}"
              f"right Rs {expected} (order Rs {order_total}), AI said {', '.join(map(str, amounts))}")

print("""
What to notice
  Examples are strong: the AI follows what it sees. That is the help and the risk in one.
  Three examples that look alike made the score worse, and the AI refunded Rs 700 for a Rs 300 item.
  Four different examples (a partial refund, a late order that gets nothing, a whole order) gave the best score.
  Pick examples the way you pick test cases: cover the different kinds of answer, not just the common one.""")
