"""Step 1: Two things a model can't do well, however good it is.

Job A: add up a food bill.              Regular code: sum().        AI code: ask the LLM.
Job B: answer from our refund policy.   Regular code: look it up.   AI code: ask the LLM, which has never seen it.

Run:  uv run 01_what_it_cant_do.py            (live, needs Ollama)
      uv run 01_what_it_cant_do.py --replay   (answers recorded earlier)
"""
import re
import textwrap

import llm
from rules import bill_total, refund_rule

BILL = [
    ("Chicken biryani", 2, 249),
    ("Paneer tikka", 1, 219),
    ("Butter naan", 6, 45),
    ("Dal makhani", 1, 189),
    ("Gulab jamun", 4, 35),
    ("Masala chaas", 3, 49),
    ("Veg pulao", 1, 179),
    ("Raita", 2, 39),
]
TIMES = 5

CUSTOMER = "My food arrived 40 minutes late. Can I get my money back?"


def bill_question():
    lines = "\n".join(f"{item}: {quantity} x Rs {price}" for item, quantity, price in BILL)
    return f"Here is a food order:\n{lines}\nWhat is the total in rupees? Reply with the number only."


def policy_question():
    return (f"A customer of our food delivery app asks: '{CUSTOMER}' "
            "What does our refund policy say? Answer in one sentence.")


def last_number(answer):
    """The AI may show its working. The last number it writes is its total."""
    numbers = re.findall(r"\d+", answer.replace(",", ""))
    return int(numbers[-1]) if numbers else None


print("STEP 1: What a model can't do")
print(llm.mode())

print("\nJob A: add up this bill")
for item, quantity, price in BILL:
    print(f"  {item:<16} {quantity} x Rs {price}")
right_total = bill_total(BILL)
print(f"\n  Regular code: Rs {right_total}")
right = 0
for run in range(1, TIMES + 1):
    total = last_number(llm.ask(bill_question()))
    right += total == right_total
    verdict = "right" if total == right_total else "WRONG"
    print(f"  AI run {run}:     Rs {total}  ({verdict}, the AI wrote {llm.last_tokens_out} tokens)")
print(f"  AI right: {right} out of {TIMES}")

print(f'\nJob B: a customer asks "{CUSTOMER}"')
print(f"  Regular code: {refund_rule('late')}")
for run in range(1, 4):
    answer = " ".join(llm.ask(policy_question()).split())
    print(textwrap.fill(answer, width=100, initial_indent=f"  AI run {run}:     ", subsequent_indent=" " * 16))

print("""
What to notice
  Job A: an LLM writes text that looks like maths. It doesn't calculate. When it writes out its
         working it is usually right, but that takes about 100 tokens instead of 3, and it can still
         slip. For exact sums, use regular code.
  Job B: the model has never seen our policy, so it makes one up, and sounds just as sure as when it
         is right. A model only knows what it was trained on, plus what you put in the question.""")
