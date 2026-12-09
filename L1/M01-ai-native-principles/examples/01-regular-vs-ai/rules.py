"""The regular code: plain Python rules that a developer wrote by hand. No AI anywhere in this file."""
import re

POSITIVE_WORDS = {"good", "great", "tasty", "love", "loved", "amazing", "fresh", "hot", "fast", "perfect"}
NEGATIVE_WORDS = {"bad", "cold", "late", "worst", "stale", "rude", "missing", "never", "soggy", "wrong"}


def classify_review(review):
    """Return "positive" or "negative" by counting good words and bad words."""
    words = re.findall(r"[a-z]+", review.lower())
    score = sum(word in POSITIVE_WORDS for word in words) - sum(word in NEGATIVE_WORDS for word in words)
    return "positive" if score > 0 else "negative"


def read_order(message):
    """Find the order number (#1234) and the amount (Rs 250) in a customer message."""
    order = re.search(r"#(\d+)", message)
    amount = re.search(r"Rs\.? ?(\d+)", message)
    return {
        "order_id": order.group(1) if order else None,
        "amount": int(amount.group(1)) if amount else None,
    }
