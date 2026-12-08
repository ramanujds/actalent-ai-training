"""The tests most of us would write first: assertEquals, like JUnit. Run them to fill the assertEquals graveyard.

  LLM_PROVIDER=ollama uv run pytest -q test_naive.py

6 model calls in total (about a minute on a laptop).
"""
import json
import sys
from pathlib import Path

import pytest

APP = Path(__file__).parent.parent / "01-same-message-seven-answers"
sys.path.insert(0, str(APP))

import llm  # noqa: E402
from prompts import REFUND_PROMPT  # noqa: E402

ANSWERS = json.loads((APP / "data" / "answers.json").read_text())


def refund_helper(name: str, seed: int = 0) -> str:
    """Call the refund helper on one sample message and return its raw reply."""
    provider, model = llm.settings()
    message = (APP / "data" / "messages" / f"{name}.txt").read_text()
    return llm.complete(REFUND_PROMPT.format(message=message), provider=provider, model=model,
                        seed=seed if provider == "mock" else None, mock_answer=ANSWERS[name]).text


@pytest.mark.parametrize("name", ["A-missing-item", "D-hinglish"])
def test_reply_equals_expected(name):
    """The classic: the whole reply must equal the right answer."""
    assert json.loads(refund_helper(name)) == ANSWERS[name]


@pytest.mark.parametrize("name", ["A-missing-item", "D-hinglish"])
def test_refund_equals_expected(name):
    """A kinder test: only the refund amount must be equal."""
    assert json.loads(refund_helper(name))["refund_amount"] == ANSWERS[name]["refund_amount"]


def test_same_message_same_reply():
    """A snapshot test: asking twice should give the same reply."""
    assert refund_helper("B-angry-customer", 1) == refund_helper("B-angry-customer", 2)
