"""What the app knows: its own data. You don't need to edit this file.

Each function returns one kind of fact as text, ready to put in front of the model. Pick the ones the AI needs.
  total_text(order_id)        the order total only
  order_text(order_id)        this order: what was bought, the price paid, and how the delivery went
  menu_text()                 today's menu, at today's prices
  policy_text()               the full refund and support policy, 15 points
  past_orders_text()          the customer's last five orders
"""

# Today's menu. Some prices went up this week, after some of these orders were placed.
MENU = {
    "Margherita pizza": 299, "Farmhouse pizza": 399, "Paneer pizza": 349, "Pepperoni pizza": 449,
    "Veg pizza": 329, "Veg burger": 149, "Chicken burger": 179, "Garlic bread": 159, "Fries": 99,
    "Brownie": 109, "Choco lava cake": 109, "Coke": 60, "Cold coffee": 139,
}

# The orders, as the app's database has them: what was bought, at the price the customer paid.
ORDERS = {
    "LB-2001": {"items": [(1, "Margherita pizza", 299), (1, "Garlic bread", 149), (2, "Coke", 60)],
                "delivery": "on time"},
    "LB-2002": {"items": [(1, "Farmhouse pizza", 399), (1, "Choco lava cake", 109)], "delivery": "on time"},
    "LB-2003": {"items": [(2, "Brownie", 99), (1, "Veg burger", 149)], "delivery": "on time"},
    "LB-2004": {"items": [(2, "Veg burger", 149), (1, "Fries", 99)], "delivery": "on time"},
    "LB-2005": {"items": [(3, "Coke", 60), (1, "Paneer pizza", 349)], "delivery": "on time"},
    "LB-2006": {"items": [(1, "Pepperoni pizza", 449), (1, "Garlic bread", 149)], "delivery": "48 minutes late"},
    "LB-2007": {"items": [(2, "Margherita pizza", 299), (2, "Coke", 60)], "delivery": "on time"},
    "LB-2008": {"items": [(1, "Chicken burger", 179), (1, "Fries", 99), (1, "Cold coffee", 129)],
                "delivery": "on time"},
    "LB-2009": {"items": [(1, "Choco lava cake", 109), (1, "Veg pizza", 329)], "delivery": "on time"},
    "LB-2010": {"items": [(1, "Cold coffee", 129), (1, "Paneer pizza", 349)], "delivery": "on time"},
    # An office party order. No complaint uses it yet: it is for the stretch goal.
    "LB-2099": {"items": [(8, "Farmhouse pizza", 399), (6, "Garlic bread", 149), (12, "Coke", 60)],
                "delivery": "on time"},
}


def total(order_id):
    return sum(quantity * price for quantity, _, price in ORDERS[order_id]["items"])


def total_text(order_id):
    return f"Order total: Rs {total(order_id)}"


def order_text(order_id):
    order = ORDERS[order_id]
    lines = [f"Order {order_id}, delivery {order['delivery']}:"]
    lines += [f"- {quantity} x {name}, Rs {price} each" for quantity, name, price in order["items"]]
    lines.append(f"Order total: Rs {total(order_id)}")
    return "\n".join(lines)


def menu_text():
    return "Today's menu:\n" + "\n".join(f"- {name}: Rs {price}" for name, price in MENU.items())


def policy_text():
    return """Refund and support policy (version 7, updated 1 December)
1. Who this applies to. This policy applies to every order placed through the app, in every city we serve.
2. Missing items. If an item the customer paid for is not in the bag, we refund the price the customer paid for it.
3. Wrong items. If the customer received a different item from the one they ordered, we refund the price of the item
   they ordered. They may keep the wrong item.
4. Wrong order. If the whole order belongs to someone else, we refund the whole order.
5. Late delivery. Late delivery is not refunded. Customers whose order is more than 30 minutes late get a Rs 50 coupon
   for their next order. The coupon is issued separately and is not part of the refund.
6. Cold food. Cold food is not refunded. Support may offer a coupon.
7. Quality complaints. Complaints about taste, spice level or portion size are passed to the restaurant and are not
   refunded by support.
8. Payment method. Refunds go back to the payment method used for the order within 5 to 7 working days. Wallet refunds
   are instant.
9. Limits. A refund can never be more than the order total. Refunds above Rs 1,000 need a supervisor's approval.
10. Abuse. Accounts with more than 5 refund requests in 30 days are reviewed by the trust and safety team.
11. Coupons. Coupons cannot be exchanged for cash and expire after 30 days.
12. Delivery partner conduct. Complaints about a delivery partner's behaviour are passed to the delivery team.
13. Packaging. Spilled or damaged packaging is treated as a missing item if the food cannot be eaten.
14. Restaurant closures. If a restaurant cancels an order, the customer gets a full refund automatically.
15. Taxes and fees. Delivery fees and packaging charges are refunded only when the whole order is refunded."""


def past_orders_text():
    past = [
        ("LB-1931", [(1, "Garlic bread", 139), (2, "Brownie", 89)]),
        ("LB-1954", [(1, "Veg burger", 139), (1, "Cold coffee", 119)]),
        ("LB-1968", [(2, "Margherita pizza", 279), (2, "Coke", 55)]),
        ("LB-1977", [(1, "Paneer pizza", 329), (1, "Fries", 89)]),
        ("LB-1989", [(1, "Choco lava cake", 99), (1, "Chicken burger", 169)]),
    ]
    lines = ["The customer's last five orders:"]
    for past_id, items in past:
        lines.append(f"- {past_id}: " + ", ".join(f"{q} x {name} Rs {price} each" for q, name, price in items))
    return "\n".join(lines)
