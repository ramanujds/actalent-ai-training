"""The refund helper: your code. It asks the AI for a refund and hands the answer to the refund service.

There are three TODOs. Do them in any order, one at a time, and run `uv run score.py` after each one.
Your prompt is in prompt.txt. It can use {context} and {message}, which are filled in for each complaint.
"""
from pathlib import Path

import llm
import refund_service  # noqa: F401  (you will use it in TODO 3)
import store

PERSON = "PERSON"  # return this to send a complaint to a person instead of the refund service
PROMPT = (Path(__file__).parent / "prompt.txt").read_text(encoding="utf-8")


def build_context(order_id):
    """The facts sent with the question.

    TODO 1: send the facts the AI needs to get the refund right, and no more.
    store.py has: total_text(order_id), order_text(order_id), menu_text(), policy_text(), past_orders_text().
    Join several with "\\n\\n" if you need more than one.
    """
    return store.total_text(order_id)


# TODO 2: describe the answer the refund service needs as a JSON Schema, then set FORMAT = SCHEMA.
# The contract is at the top of refund_service.py. The refund field is done for you: add the reason field.
SCHEMA = {
    "type": "object",
    "properties": {
        "refund": {"type": "integer"},
    },
    "required": ["refund"],
    "additionalProperties": False,
}
FORMAT = None  # None: plain text. "json": JSON mode. SCHEMA: schema mode.


def fill(message, order_id, extra=""):
    """The prompt for one complaint. Plain replace, so your prompt may contain { } (JSON examples) safely."""
    return PROMPT.replace("{context}", build_context(order_id)).replace("{message}", message) + extra


def suggest_refund(message, order_id):
    """Returns the AI's answer, exactly as the model wrote it, or PERSON.

    TODO 3: check the answer before you return it: refund_service.check(answer, order_id).
    If the service would reject it, ask the AI once more, and add to the prompt what was wrong, for example:
        "\\n\\nYour last answer was ... It was rejected: ... Answer again."
    If the second answer is rejected too, return PERSON.
    Never change the answer's text yourself: the service must get it as the model wrote it.
    """
    answer = llm.ask(fill(message, order_id), format=FORMAT, max_tokens=60)
    return answer
