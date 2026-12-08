"""How one reply from the refund helper is marked. Read this file with the room: every rule is a decision.

We check two things:
  right facts    the order number, the issue and the refund amount mean the same as the right answer
  right format   the whole reply is pure JSON and the refund is a plain number, so the refund
                 service can use it without a person fixing it

A reply PASSES only when it has the right facts AND the right format.
"""
from __future__ import annotations

import json
import re

REFUND_TOLERANCE = 1  # rupees. Who decided that Rs 1 out is still right? (Someone has to.)

# A reply's "issue" is right when it mentions the right problem in any of these words.
ISSUE_WORDS = {
    "missing_item": ["missing", "never", "not delivered", "didn't arrive", "did not arrive", "not received"],
    "wrong_item": ["wrong", "incorrect", "different item", "galat"],
    "late": ["late", "delay"],
    "cold_or_damaged": ["cold", "damaged", "spilled"],
    "other": ["address", "change", "other", "no issue", "none"],
}

# Words that mean "I don't know the order number", which is the right answer when the message is unclear.
UNSURE = re.compile(r"\b(unknown|unclear|not sure|not provided|n/a|or)\b|\?", re.IGNORECASE)


def read(text: str) -> tuple[dict | None, bool]:
    """(fields, pure). pure means the whole reply is one JSON object and nothing else.
    If it is not pure, we still dig the fields out of the chat around it, so we can mark the facts."""
    try:
        value = json.loads(text)
        if isinstance(value, dict):
            return value, True
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None, False
    block = match.group(0)
    for candidate in (block, re.sub(r"\s*//[^\n]*", "", block)):  # as written, then without // comments
        try:
            value = json.loads(candidate)
            if isinstance(value, dict):
                return value, False
        except json.JSONDecodeError:
            pass
    found = {}  # still broken: read each field's value as written on its own line
    for field in ("order_id", "issue", "item", "refund_amount", "mood"):
        line = re.search(rf'"{field}"\s*:\s*(.+?)\s*,?\s*(//[^\n]*)?\n', block + "\n")
        if line:
            raw = line.group(1).strip()
            try:
                found[field] = json.loads(raw)
            except json.JSONDecodeError:
                found[field] = raw.strip('"')
    return (found or None), False


def plain_number(value) -> float | None:
    """60, 60.0, "60" and "Rs 60" are 60. "349 + 60" or "about 60" are not a number a program can use."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    match = re.fullmatch(r"\s*(?:Rs\.?|INR)?\s*(\d+(?:\.\d+)?)\s*", str(value or ""))
    return float(match.group(1)) if match else None


def order_right(got, expected) -> bool:
    if expected is None:  # the message was unclear: the right answer is "I don't know", not a guess
        return got is None or str(got).strip() == "" or bool(UNSURE.search(str(got)))
    return re.sub(r"\D", "", str(got or "")) == re.sub(r"\D", "", expected)  # "TR-48213" and "48213" both count


def issue_right(got, expected) -> bool:
    text = json.dumps(got).lower()  # works for a string or a list
    return any(word in text for word in ISSUE_WORDS[expected])


def refund_right(got, expected) -> bool:
    if expected == 0 and (got is None or str(got).strip().lower() in ("", "n/a", "none", "null")):
        return True
    amount = plain_number(got)
    return amount is not None and abs(amount - expected) <= REFUND_TOLERANCE


def mark(text: str, expected: dict) -> dict:
    """Mark one reply against the right answer. Returns a dict of yes/no results."""
    fields, pure = read(text)
    fields = fields or {}
    result = {
        "pure_json": pure,
        "order_right": "order_id" in fields and order_right(fields["order_id"], expected["order_id"]),
        "issue_right": "issue" in fields and issue_right(fields["issue"], expected["issue"]),
        "refund_right": "refund_amount" in fields and refund_right(fields["refund_amount"], expected["refund_amount"]),
    }
    result["facts_right"] = result["order_right"] and result["issue_right"] and result["refund_right"]
    result["passed"] = result["pure_json"] and result["facts_right"]
    return result
