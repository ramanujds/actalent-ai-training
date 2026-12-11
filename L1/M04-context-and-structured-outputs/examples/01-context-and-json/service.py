"""The refund service: what it accepts, written as regular code. No AI in this file.

This is the boundary: the point where an AI answer enters code that moves money. Nothing gets past it unchecked.
  SCHEMA                 the shape the service accepts, as a JSON Schema (the model can be told to follow it)
  check_shape(answer)    the answer, as the model wrote it, must have exactly that shape. No clean-up, no repair
  check_rules(data, ...) rules the shape can't express, because they depend on this order
  APPROVAL_LIMIT         refunds above this go to a person, however sure the AI is
"""
import json

REASONS = ["missing_item", "wrong_item", "late_or_cold"]
APPROVAL_LIMIT = 1000  # rupees

SCHEMA = {
    "type": "object",
    "properties": {
        "refund": {"type": "integer"},
        "reason": {"type": "string", "enum": REASONS},
    },
    "required": ["refund", "reason"],
    "additionalProperties": False,
}


def check_shape(answer):
    """Read the answer exactly as the model wrote it. Returns (data, None) if it fits, or (None, what is wrong)."""
    try:
        data = json.loads(answer)
    except ValueError:
        return None, "not JSON"
    if not isinstance(data, dict) or set(data) != {"refund", "reason"}:
        return None, "needs exactly two fields, refund and reason"
    if type(data["refund"]) is not int or data["refund"] < 0:
        return None, f"refund must be a whole number of rupees, not {data['refund']!r}"
    if data["reason"] not in REASONS:
        return None, f"reason must be one of {', '.join(REASONS)}, not {data['reason']!r}"
    return data, None


def possible_refunds(items):
    """Every amount that is the price of some of the items in this order. Rs 300 can't be made from 250, 60, 45."""
    amounts = {0}
    for quantity, _, price in items:
        for _ in range(quantity):
            amounts |= {amount + price for amount in amounts}
    return amounts


def check_rules(data, items):
    """Rules that depend on this order. Returns None if the answer follows them all, or the first rule it breaks."""
    order_total = sum(quantity * price for quantity, _, price in items)
    if data["refund"] > order_total:
        return f"The refund is more than the order total of Rs {order_total}."
    if data["reason"] == "late_or_cold" and data["refund"] != 0:
        return "Late or cold food gets no refund, so the refund must be 0."
    if data["reason"] != "late_or_cold" and data["refund"] not in possible_refunds(items) - {0}:
        return f"Rs {data['refund']} is not the price of any of the items in this order."
    return None
