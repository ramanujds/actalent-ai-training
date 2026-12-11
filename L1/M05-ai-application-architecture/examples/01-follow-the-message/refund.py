"""The job used in every step: read a complaint and suggest a refund that the refund service can use.

The same job as in M4. Shared by all the scripts:
  CASES               the complaints, each with its order and the refund we know is right
  order_text(order)   the context: this order, as text for the model
  build_prompt(...)   the M4 prompt: rules, the JSON format, the context and the complaint
"""
# (customer message, order id, the refund we know is right)
CASES = [
    ("My biryani never arrived.", "FD-1001", 250),
    ("The food came 30 minutes late and it was cold.", "FD-1002", 0),
    ("Both my lassis were missing.", "FD-1003", 240),
    ("Everything in my order was wrong. I got someone else's food.", "FD-1004", 900),
    ("One naan was missing.", "FD-1005", 50),
    ("The delivery was an hour late but the food was fine.", "FD-1006", 0),
    ("I got the wrong drink.", "FD-1007", 80),
    ("The wrap was missing and the fries were cold.", "FD-1008", 300),
    ("The rider never showed up.", "FD-1009", 220),
    ("Two of my samosas were not in the bag.", "FD-1010", 60),
]

RULES = ("Rules:\n"
         "- Refund the price of items that are missing or wrong.\n"
         "- Late or cold food gets no refund.\n"
         "- Never refund more than the order total.")
FORMAT = ('Reply with JSON only, like {"refund": 120, "reason": "missing_item"}. '
          'The reason is one of: missing_item, wrong_item, late_or_cold. No other text.')


def total(order):
    return sum(quantity * price for quantity, _, price in order["items"])


def order_text(order_id, order):
    """This order, from the database: what was bought and what was paid."""
    lines = [f"Order {order_id}, delivery {order['delivery']}:"]
    lines += [f"- {quantity} x {name}, Rs {price} each" for quantity, name, price in order["items"]]
    lines.append(f"Order total: Rs {total(order)}")
    return "\n".join(lines)


def build_prompt(message, context):
    """The M4 prompt: the rules, the format, the facts, then the complaint."""
    return f"{RULES}\n\n{FORMAT}\n\n{context}\n\nCustomer message: {message}\nHow much should we refund?"
