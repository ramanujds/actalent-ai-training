"""The job used in every step: read a complaint and suggest a refund, as JSON.

Shared by all the scripts, so each step only shows what is new:
  CASES                the complaints, each with the refund we know is right
  build_prompt(...)    builds the question, adding the parts of a good prompt one at a time
  check(answer, ...)   marks one answer: pass, wrong amount, or not clean JSON
  score(...)           asks the same prompt many times on every complaint and counts
"""
import json

import llm

# (customer message, order total in rupees, the refund we know is right)
CASES = [
    ("My Rs 250 biryani never arrived.", 400, 250),
    ("The food came 30 minutes late and it was cold.", 600, 0),
    ("2 lassis were missing, Rs 120 each.", 500, 240),
    ("Everything in my Rs 900 order was wrong. I got someone else's food.", 900, 900),
    ("One naan was missing from my order. It costs Rs 40.", 350, 40),
    ("The delivery was an hour late but the food was fine.", 450, 0),
    ("I got the wrong drink. I ordered a Rs 80 mango lassi.", 520, 80),
    ("The Rs 300 paneer wrap was missing and the fries were cold.", 700, 300),
    ("I paid Rs 220 for a thali and the rider never showed up.", 220, 220),
    ("Two of my three samosas (Rs 30 each) were not in the bag.", 150, 60),
]
RUNS = 5
MAX_TOKENS = 30  # a clean answer like {"refund": 120} is about 10 tokens, so a longer one has failed already

# The parts of a good prompt. Each one can be switched on in build_prompt().
SHOUT = "You are a world-class expert. Think very carefully. This is VERY IMPORTANT!"
ROLE = "You are a careful support agent for a food delivery app."
RULES = ("Rules:\n"
         "- Refund the price of items that are missing or wrong.\n"
         "- Late or cold food gets no refund.\n"
         "- Never refund more than the order total.")
FORMAT = 'Reply with JSON only, like {"refund": 120}. No other text.'


def build_prompt(message, order_total, role=False, rules=False, fmt=False, examples=(), shout=False):
    """The question we send. With every part off, it is the loose first try from step 1."""
    parts = []
    if shout:
        parts.append(SHOUT)
    if role:
        parts.append(ROLE)
    if rules:
        parts.append(RULES)
    if fmt:
        parts.append(FORMAT)
    if examples:
        parts.append("Examples:\n" + "\n".join(
            f'Customer message: {m}\nOrder total: Rs {t}\nAnswer: {{"refund": {r}}}' for m, t, r in examples))
    parts.append(f"Customer message: {message}\nOrder total: Rs {order_total}\nHow much should we refund?")
    return "\n\n".join(parts)


def amount_of(answer):
    """The refund in a clean JSON answer, to show on screen. A question mark if the answer isn't clean JSON."""
    try:
        return json.loads(answer.strip())["refund"]
    except (ValueError, KeyError, TypeError):
        return "?"


def check(answer, expected):
    """Mark one answer the way a downstream service would: it must be JSON, and the amount must be right."""
    try:
        refund = json.loads(answer.strip())["refund"]
    except (ValueError, KeyError, TypeError):
        return "not clean JSON"
    return "pass" if refund == expected else "wrong amount"


def score(make_question, system=None, runs=RUNS, cases=CASES, **ask_options):
    """Ask every complaint `runs` times. Returns {"pass": n, "wrong amount": n, "not clean JSON": n, ...}.

    Answers are cut off after MAX_TOKENS: a chatty answer fails the check anyway, and this saves time and money.
    """
    counts = {"pass": 0, "wrong amount": 0, "not clean JSON": 0, "total": 0, "answers": []}
    for message, order_total, expected in cases:
        for _ in range(runs):
            answer = llm.ask(make_question(message, order_total), system=system, max_tokens=MAX_TOKENS, **ask_options)
            mark = check(answer, expected)
            counts[mark] += 1
            counts["total"] += 1
            counts["answers"].append({"message": message, "order_total": order_total, "expected": expected,
                                    "amount": amount_of(answer), "mark": mark})
    return counts


def line(label, counts):
    """One scoreboard line: the pass rate, and why the others failed."""
    rate = counts["pass"] / counts["total"]
    return (f"  {label:<34}{counts['pass']:>3} of {counts['total']}  ({rate:>4.0%})"
            f"   wrong amount {counts['wrong amount']:>2}, not clean JSON {counts['not clean JSON']:>2}")
