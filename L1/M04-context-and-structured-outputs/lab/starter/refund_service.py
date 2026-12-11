"""The refund service: the code downstream of your helper. Don't edit this file: you don't own the service.

It reads your helper's answer exactly as the model wrote it. It never cleans it up or repairs it.

The contract: JSON with exactly two fields
  refund   a whole number of rupees, 0 or more              {"refund": 149, "reason": "missing_item"}
  reason   one of: missing_item, wrong_item, late_or_cold

And three rules that depend on the order:
  - never more than the order total
  - late or cold food: the refund is 0
  - missing or wrong items: the refund is the price of some of the items in this order

Use check(answer, order_id) in your own code to test an answer before you hand it over.
"""
import json

import store

REASONS = ["missing_item", "wrong_item", "late_or_cold"]


def possible_refunds(items):
    """Every amount that is the price of some of the items in this order."""
    amounts = {0}
    for quantity, _, price in items:
        for _ in range(quantity):
            amounts |= {amount + price for amount in amounts}
    return amounts


def check(answer, order_id):
    """Returns (data, None) if the service accepts the answer, or (None, why it was rejected)."""
    try:
        data = json.loads(answer)
    except (TypeError, ValueError):
        return None, "The answer is not JSON."
    if not isinstance(data, dict) or set(data) != {"refund", "reason"}:
        return None, "The answer must have exactly two fields: refund and reason."
    if type(data["refund"]) is not int or data["refund"] < 0:
        return None, f"refund must be a whole number of rupees, not {data['refund']!r}."
    if data["reason"] not in REASONS:
        return None, f"reason must be one of {', '.join(REASONS)}, not {data['reason']!r}."

    items = store.ORDERS[order_id]["items"]
    if data["refund"] > store.total(order_id):
        return None, f"The refund is more than the order total of Rs {store.total(order_id)}."
    if data["reason"] == "late_or_cold" and data["refund"] != 0:
        return None, "Late or cold food gets no refund, so the refund must be 0."
    if data["reason"] != "late_or_cold" and data["refund"] not in possible_refunds(items) - {0}:
        return None, f"Rs {data['refund']} is not the price of any of the items in this order."
    return data, None
