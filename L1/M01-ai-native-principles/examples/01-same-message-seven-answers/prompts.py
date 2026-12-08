"""The two prompts used in Session 1.

REFUND_PROMPT is loose on purpose. It names the fields, but it does not say:
  - what counts as an "issue" (no list of allowed values)
  - how to work out the refund (Tiffin Rocket's rule is never given)
  - what to do when the order number is unclear
  - "reply with JSON only"
That is how most people write their first prompt. It stays like this for Session 1.
In Session 3 (Prompt ER) the room fixes it.
"""

FIELDS = ["order_id", "issue", "item", "refund_amount", "mood"]

REFUND_PROMPT = """You are the refund helper for Tiffin Rocket, a food delivery app.
Read the customer message and return JSON with these fields:
order_id, issue, item, refund_amount, mood.

Customer message:
{message}"""

SUMMARY_PROMPT = """Summarise this customer message for the support agent in one or two sentences.

Customer message:
{message}"""
