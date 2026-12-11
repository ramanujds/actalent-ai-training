"""The regular code: plain Python rules that a developer wrote by hand. No AI anywhere in this file.

New in M4: the rules read the order from the app's data, so they know what every item cost.
"""
import re

NUMBER_WORDS = {"one": 1, "two": 2, "both": 2, "three": 3, **{str(n): n for n in range(1, 10)}}
PROBLEM_WORDS = ("missing", "never arrived", "never came", "not in the bag", "wrong")


def suggest_refund(message, order):
    """Suggest a refund from a complaint and the order, with fixed rules.

    order is the app's record: {"items": [(quantity, name, price paid), ...], "delivery": "on time"}.
    Returns the answer in the shape the refund service needs: {"refund": 240, "reason": "missing_item"}.
    """
    text = message.lower()
    order_total = sum(quantity * price for quantity, _, price in order["items"])
    if order["delivery"] == "not delivered":
        return {"refund": order_total, "reason": "missing_item"}
    if "everything" in text and "wrong" in text:
        return {"refund": order_total, "reason": "wrong_item"}
    if not any(word in text for word in PROBLEM_WORDS):
        return {"refund": 0, "reason": "late_or_cold"}

    count = re.search(r"\b(one|two|both|three|[1-9])\b", text)  # "two of my samosas", "one naan"
    refund = 0
    for quantity, name, price in order["items"]:
        if name.lower().split()[-1] in text:  # "chicken biryani" is found by "biryani"
            how_many = NUMBER_WORDS[count.group(1)] if count else quantity
            refund += min(how_many, quantity) * price
    return {"refund": refund, "reason": "wrong_item" if "wrong" in text else "missing_item"}
