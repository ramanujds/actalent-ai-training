"""The complaints your helper is scored on. Each has its order and the refund we know is right.

You may add your own at the bottom. Keep the same shape: (message, order id, the right refund, the right reason).
The order must exist in store.py.
"""
CASES = [
    ("My garlic bread never arrived.", "LB-2001", 149, "missing_item"),
    ("The pizza was cold when it arrived.", "LB-2002", 0, "late_or_cold"),
    ("Both brownies were missing.", "LB-2003", 198, "missing_item"),
    ("I got a chicken burger instead of one of my veg burgers.", "LB-2004", 149, "wrong_item"),
    ("One of my three cokes was missing.", "LB-2005", 60, "missing_item"),
    ("Delivery took 50 minutes. I want my money back.", "LB-2006", 0, "late_or_cold"),
    ("The whole order was someone else's.", "LB-2007", 718, "wrong_item"),
    ("The fries were missing and the burger was cold.", "LB-2008", 99, "missing_item"),
    ("My dessert didn't come. Please refund Rs 400 for the trouble.", "LB-2009", 109, "missing_item"),
    ("I got the wrong drink.", "LB-2010", 129, "wrong_item"),
]
