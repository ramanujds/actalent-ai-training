"""Step 3a: Unit tests for the regular code. The kind of test you write every day.

Run:  uv run pytest 03_test_regular.py -v
"""
from rules import classify_review, read_order


def test_great_pizza_is_positive():
    assert classify_review("The pizza was great and arrived hot.") == "positive"


def test_worst_biryani_is_negative():
    assert classify_review("Worst biryani I have ever had.") == "negative"


def test_reads_order_number_and_amount():
    assert read_order("My order #4521 (Rs 250) never arrived.") == {"order_id": "4521", "amount": 250}
