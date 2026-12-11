"""The refund helper from M4, cut into its four layers. Each step is one function, and every step is timed.

  Layer     Function          What it does
  Context   get_context()     looks up this order in the database (store.py) and turns it into text
  Prompt    build_prompt()    the rules, the format, the facts and the complaint (refund.py)
  Model     call_model()      one call to the LLM, in schema mode (llm.py)
  Code      check()           the check at the boundary from M4 (service.py)
  Code      pay()             hands the refund to the payment system, or the case to a person

handle(message, order_id) runs one complaint through every step. It returns the outcome and a trace: one line per
step with what happened, how long it took and the tokens it used.

Two designs, for step 3, when the database doesn't answer:
  safe=True   stop there. A person decides. The model is never called.
  safe=False  ask the model anyway, with "Order details are not available right now.", and pay any answer with
              the right shape. There is no order to check the rules against.
"""
import time

import llm
import store
from refund import build_prompt, order_text
from service import APPROVAL_LIMIT, SCHEMA, check_rules, check_shape

PERSON = "person"
NO_ORDER = "Order details are not available right now."
PAYMENTS = []  # what the payment system was asked to pay: (order id, amount)


def _step(trace, layer, what, start=None, ms=None, tokens_in=0, tokens_out=0):
    """Add one line to the trace. Code steps are timed with the clock; model steps report the call's own time."""
    if ms is None:
        ms = (time.perf_counter() - start) * 1000
    trace.append({"layer": layer, "what": what, "ms": ms, "tokens_in": tokens_in, "tokens_out": tokens_out})


def get_context(order_id, trace):
    """Context layer: this order from the database. Returns (order, the text for the model)."""
    start = time.perf_counter()
    try:
        order = store.find_order(order_id)
    except store.DatabaseDown:
        _step(trace, "Context", f"looked up order {order_id}: the database did not answer", start)
        return None, NO_ORDER
    text = order_text(order_id, order)
    _step(trace, "Context", f"looked up order {order_id} in the database", start)
    return order, text


def call_model(prompt, trace, what="asked the model"):
    """Model layer: one call to the LLM, in schema mode."""
    answer = " ".join(llm.ask(prompt, max_tokens=60, format=SCHEMA).split())  # one line, as the model wrote it
    _step(trace, "Model", f"{what} ({llm.MODEL}, schema mode)", ms=llm.last_ms,
          tokens_in=llm.last_tokens_in, tokens_out=llm.last_tokens_out)
    return answer


def check(answer, order, trace):
    """Code layer: the check at the boundary from M4. Returns (data, None) or (data or None, what is wrong).

    Without the order (the database didn't answer), only the shape can be checked."""
    start = time.perf_counter()
    data, problem = check_shape(answer)
    if data and not problem and order:
        problem = check_rules(data, order["items"])
    rules = "shape and rules" if order else "shape only"
    said = f"Rs {data['refund']}, {data['reason']}" if data else "an answer"
    _step(trace, "Code", f"checked {said}: {rules}: {'blocked' if problem else 'pass'}", start)
    return data, problem


def pay(order_id, amount, trace):
    """Code layer: hand the refund to the payment system."""
    start = time.perf_counter()
    PAYMENTS.append((order_id, amount))
    _step(trace, "Code", f"paid Rs {amount}", start)


def handle(message, order_id, safe=True):
    """Run one complaint through every layer. Returns (what we paid or PERSON, the model's first answer, trace)."""
    trace = []
    order, context = get_context(order_id, trace)
    if order is None and safe:
        _step(trace, "Code", "no order, so no model call: sent to a person", ms=0)
        return PERSON, None, trace

    start = time.perf_counter()
    prompt = build_prompt(message, context)
    _step(trace, "Prompt", "built the prompt: rules, format, facts, complaint", start)

    answer = call_model(prompt, trace)
    first = answer
    data, problem = check(answer, order, trace)
    if problem:  # one retry, with the reason (M4)
        start = time.perf_counter()
        prompt += f"\n\nYour last answer was {answer}. It was rejected: {problem} Answer again."
        _step(trace, "Prompt", "added what was wrong, for one retry", start)
        answer = call_model(prompt, trace, "asked the model again")
        data, problem = check(answer, order, trace)
        if problem:
            _step(trace, "Code", "blocked twice: sent to a person", ms=0)
            return PERSON, first, trace
    if data["refund"] > APPROVAL_LIMIT:
        _step(trace, "Code", f"above Rs {APPROVAL_LIMIT:,}: sent to a person", ms=0)
        return PERSON, first, trace
    pay(order_id, data["refund"], trace)
    return data["refund"], first, trace


def amount_of(answer):
    """The refund in an answer, to show on screen. A question mark if there isn't one."""
    data, _ = check_shape(answer or "")
    return data["refund"] if data else "?"
