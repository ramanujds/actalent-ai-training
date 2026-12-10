"""The regular code: plain Python that a developer wrote by hand. No AI anywhere in this file."""
import re

REFUND_POLICY = {
    "missing": "Missing or wrong items: we refund the price of those items.",
    "late": "Late or cold food: no money back. The customer gets a Rs 50 apology coupon.",
    "payment": "Refunds go back to the original payment method within 5 working days.",
}

POSITIVE_WORDS = {"good", "great", "tasty", "love", "loved", "amazing", "fresh", "hot", "fast", "perfect"}
NEGATIVE_WORDS = {"bad", "cold", "late", "worst", "stale", "rude", "missing", "never", "soggy", "wrong"}


def bill_total(bill):
    """Add up a bill: a list of (item, quantity, price)."""
    return sum(quantity * price for _, quantity, price in bill)


def refund_rule(topic):
    """Look up our refund policy. The answer is always the one we wrote."""
    return REFUND_POLICY[topic]


def find_lines(log, word):
    """Return every line of a log that contains a word."""
    return [line for line in log.splitlines() if word in line]


def classify_review(review):
    """Return "positive" or "negative" by counting good words and bad words (the same rules as M1)."""
    words = re.findall(r"[a-z]+", review.lower())
    score = sum(word in POSITIVE_WORDS for word in words) - sum(word in NEGATIVE_WORDS for word in words)
    return "positive" if score > 0 else "negative"
