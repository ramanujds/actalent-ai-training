"""The regular code: plain Python rules that a developer wrote by hand. No AI anywhere in this file."""
import re

MISSING_WORDS = ("missing", "never arrived", "wrong")


def suggest_refund(message, order_total):
    """Suggest a refund from a complaint, with fixed rules.

    Missing or wrong items: refund their price. Late or cold food: no refund.
    """
    text = message.lower()
    if "everything" in text and "wrong" in text:
        return order_total
    if not any(word in text for word in MISSING_WORDS):
        return 0
    price = re.search(r"Rs\.? ?(\d+)", message)
    if not price:
        return 0
    quantity = re.search(r"\b(\d+) [a-z]+ (?:were|was)\b", text)
    return int(price.group(1)) * (int(quantity.group(1)) if quantity else 1)
