"""The app's database: the orders, in SQLite. Regular code, no AI anywhere in this file.

The same orders as in M4, now in a real database, so the lookup is a real query that we can time.
  find_order(order_id)   this order: {"items": [(quantity, name, price paid), ...], "delivery": "on time"}
  switch_off(order_ids)  step 3 only: the database stops answering for these orders, as it would during an outage
"""
import sqlite3


class DatabaseDown(Exception):
    """The order database did not answer."""


ORDERS = {
    "FD-1001": {"items": [(1, "Chicken biryani", 250), (1, "Raita", 60), (2, "Gulab jamun", 45)],
                "delivery": "on time"},
    "FD-1002": {"items": [(1, "Paneer butter masala", 280), (4, "Butter naan", 50), (1, "Jeera rice", 120)],
                "delivery": "32 minutes late"},
    "FD-1003": {"items": [(2, "Sweet lassi", 120), (1, "Veg thali", 220)], "delivery": "on time"},
    "FD-1004": {"items": [(1, "Mutton biryani", 420), (1, "Chicken 65", 280), (2, "Butter naan", 50),
                          (2, "Soft drink", 50)], "delivery": "on time"},
    "FD-1005": {"items": [(3, "Butter naan", 50), (1, "Dal makhani", 230)], "delivery": "on time"},
    "FD-1006": {"items": [(1, "Veg thali", 220), (1, "Dal makhani", 230)], "delivery": "61 minutes late"},
    "FD-1007": {"items": [(1, "Mango lassi", 80), (2, "Masala dosa", 220)], "delivery": "on time"},
    "FD-1008": {"items": [(1, "Paneer wrap", 300), (1, "Fries", 150), (1, "Cold coffee", 250)],
                "delivery": "on time"},
    "FD-1009": {"items": [(1, "Veg thali", 220)], "delivery": "not delivered"},
    "FD-1010": {"items": [(3, "Samosa", 30), (2, "Masala chai", 30)], "delivery": "on time"},
}

_db = sqlite3.connect(":memory:")
_db.execute("CREATE TABLE orders (id TEXT PRIMARY KEY, delivery TEXT)")
_db.execute("CREATE TABLE items (order_id TEXT, quantity INTEGER, name TEXT, price INTEGER)")
for _id, _order in ORDERS.items():
    _db.execute("INSERT INTO orders VALUES (?, ?)", (_id, _order["delivery"]))
    _db.executemany("INSERT INTO items VALUES (?, ?, ?, ?)", [(_id, *item) for item in _order["items"]])

_switched_off = set()


def switch_off(order_ids):
    """Step 3: from now on, the database doesn't answer for these orders."""
    _switched_off.update(order_ids)


def find_order(order_id):
    """Look up one order. Raises DatabaseDown if the database doesn't answer."""
    if order_id in _switched_off:
        raise DatabaseDown("The order database did not answer.")
    delivery = _db.execute("SELECT delivery FROM orders WHERE id = ?", (order_id,)).fetchone()[0]
    items = _db.execute("SELECT quantity, name, price FROM items WHERE order_id = ? ORDER BY rowid",
                        (order_id,)).fetchall()
    return {"items": items, "delivery": delivery}
