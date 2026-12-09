"""Step 2: Can the next piece of code use the answer?

The task: read the order number and the amount from a customer message, so a refund service can use them.
Regular code: rules.py uses a regular expression.
AI code:      llm.py asks an LLM for JSON.

Run:  uv run 02_use_the_output.py            (live, needs Ollama)
      uv run 02_use_the_output.py --replay   (answers recorded earlier)
"""
import json
import re

import llm
from rules import read_order

MESSAGES = [
    "Hi, my order #4521 (1 chicken biryani, Rs 250) never arrived. Please refund.",
    "Order number 4521 - I paid two hundred and fifty rupees for a biryani that never came!!",
]
TIMES = 5


def question(message):
    return ("Get the order id and the amount paid from this customer message. "
            "Reply in JSON with the keys order_id and amount.\n"
            f"Message: {message}")


def can_code_use_it(answer):
    """The checks a refund service would do before it uses the answer: json.loads, then the fields."""
    try:
        data = json.loads(answer)
    except ValueError:
        return "NO, sentences around the JSON" if "{" in answer else "NO, there is no JSON"
    if not isinstance(data, dict) or "order_id" not in data or "amount" not in data:
        return "NO, keys are missing"
    if not isinstance(data["amount"], (int, float)):
        return "NO, amount is not a number"
    return "yes"


def what_is_inside(answer):
    """Show the values inside the JSON, wherever the AI put it. Text values show in quotes."""
    found = re.search(r"\{.*?\}", answer, re.DOTALL)
    try:
        data = json.loads(found.group())
        return f"order_id={data.get('order_id')!r}  amount={data.get('amount')!r}"
    except (AttributeError, ValueError):
        return "no JSON found"


print("STEP 2: Can the next piece of code use the answer?")
print(llm.mode())

usable = 0
for message in MESSAGES:
    print(f'\nMessage: "{message}"')
    print(f"  Regular code: {read_order(message)}")
    for run in range(1, TIMES + 1):
        answer = llm.ask(question(message))
        verdict = can_code_use_it(answer)
        usable += verdict == "yes"
        print(f"  AI run {run}:     usable: {verdict:<32} inside: {what_is_inside(answer)}")

print(f"\nAI answers the refund service could use: {usable} out of {len(MESSAGES) * TIMES}")
print("""
What to notice
  Regular code: always the same shape, so the next service never breaks. But on the second message,
                written differently, it finds nothing at all (None).
  AI code:      it can read both messages. But the answer is text, not data. The JSON may come
                wrapped in sentences, and the same field may be text ('4521') one time and a
                number (4521) the next. Code has to check the answer before it can use it.""")
