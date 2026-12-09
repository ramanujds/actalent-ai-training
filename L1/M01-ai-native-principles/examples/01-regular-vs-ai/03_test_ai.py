"""Step 3b: The same kind of unit test, written for the AI code.

Run:  uv run pytest 03_test_ai.py -v            (live, needs Ollama)
      uv run pytest 03_test_ai.py -v --replay   (answers recorded earlier)
"""
import pytest

from llm import ask


def question(review):
    return f"Is this review positive or negative? Reply with one word: positive or negative.\nReview: {review}"


def test_not_bad_at_all_is_positive():
    """The usual assertEquals: compare the exact text."""
    answer = ask(question("Not bad at all, I would order again."))
    assert answer == "positive"


@pytest.mark.parametrize("run", range(1, 11))
def test_late_but_amazing_is_positive(run):
    """The same test, run 10 times. We even clean up the answer first: lower case, no full stop."""
    answer = ask(question("Delivery was late but the food was amazing.")).strip(" .\n").lower()
    assert answer == "positive"
