"""Step 1: Follow the message. Where do the time and the money go?

The job: the refund helper from M4, cut into its layers (helper.py): context, prompt, model, and the code around
them. We follow one complaint through every layer with a stopwatch (milliseconds) and a taxi meter (tokens, and
what they would cost on a hosted model). Then we run 30 requests and add up each layer.
Regular code: the same 30 requests through rules.py, with the same database lookup and no model.

Run:  uv run 01_follow_the_message.py            (live, needs Ollama)
      uv run 01_follow_the_message.py --replay   (answers recorded earlier)
"""
import time

import llm
import store
from helper import handle
from prices import PRICES, cost
from refund import CASES
from rules import suggest_refund

RUNS = 3
LAYERS = ["Context", "Prompt", "Model", "Code"]
LAKH = 100_000


def share(part, whole):
    """A share of the time, in words a room can read: "over 99.9%", "under 0.1%" or "12.3%"."""
    if part / whole > 0.999:
        return "over 99.9%"
    return "under 0.1%" if part / whole < 0.001 else f"{part / whole:.1%}"


def ms_text(ms):
    """A time on screen: two decimals for the fast layers, whole milliseconds or seconds for the model."""
    if ms >= 1000:
        return f"{ms / 1000:.1f} s"
    return f"{ms:.0f} ms" if ms >= 10 else f"{ms:.2f} ms"


def show_trace(trace):
    print(f"  {'Layer':<9}{'What happened':<66}{'Time':>10}   Tokens")
    for step in trace:
        tokens = f"{step['tokens_in']} in, {step['tokens_out']} out" if step["tokens_in"] else ""
        print(f"  {step['layer']:<9}{step['what'][:64]:<66}{ms_text(step['ms']):>10}   {tokens}")
    print(f"  {'Total':<75}{ms_text(sum(s['ms'] for s in trace)):>10}")


print("STEP 1: Follow the message")
print(llm.mode())

message, order_id, expected = CASES[0]
print(f'\nOne complaint: "{message}"  (order {order_id}, the right refund is Rs {expected})\n')
outcome, first, trace = handle(message, order_id)
show_trace(trace)
model_ms = sum(s["ms"] for s in trace if s["layer"] == "Model")
all_ms = sum(s["ms"] for s in trace)
print(f"\n  The stopwatch: the model took {share(model_ms, all_ms)} of the time. Every other layer together: "
      f"{ms_text(all_ms - model_ms)}.")
tokens_in = sum(s["tokens_in"] for s in trace)
tokens_out = sum(s["tokens_out"] for s in trace)
print(f"  The taxi meter: only the model layer uses tokens ({tokens_in} in, {tokens_out} out).")
print("  On a hosted model, 1 lakh complaints like this one would cost:")
for model in ("gpt-5-mini", "gpt-5"):
    print(f"    {model:<12}${cost(tokens_in, tokens_out, model, LAKH):>7.2f}")

# --- 30 requests ---------------------------------------------------------------------------------------
print(f"\n{len(CASES) * RUNS} requests: {len(CASES)} complaints, {RUNS} times each")
totals = {layer: {"ms": 0.0, "steps": 0, "tokens_in": 0, "tokens_out": 0} for layer in LAYERS}
requests = []
counts = {"right": 0, "wrong": 0, "person": 0}
for message, order_id, expected in CASES:
    for _ in range(RUNS):
        outcome, first, trace = handle(message, order_id)
        for step in trace:
            layer = totals[step["layer"]]
            layer["ms"] += step["ms"]
            layer["steps"] += 1
            layer["tokens_in"] += step["tokens_in"]
            layer["tokens_out"] += step["tokens_out"]
        requests.append((sum(s["ms"] for s in trace), message, trace))
        counts["person" if outcome == "person" else "right" if outcome == expected else "wrong"] += 1

grand = sum(layer["ms"] for layer in totals.values())
print(f"\n  {'Layer':<9}{'Steps':>7}{'Total time':>14}{'Share of the time':>20}   Tokens")
for name in LAYERS:
    layer = totals[name]
    tokens = f"{layer['tokens_in']:,} in, {layer['tokens_out']:,} out" if layer["tokens_in"] else "-"
    print(f"  {name:<9}{layer['steps']:>7}{ms_text(layer['ms']):>14}{share(layer['ms'], grand):>20}   {tokens}")

calls = totals["Model"]["steps"]
retries = calls - len(requests)
print(f"\n  Model calls: {calls} for {len(requests)} requests. {retries} requests were blocked by the check"
      " and asked again.")
print(f"  Outcome: {counts['right']} paid right, {counts['wrong']} paid wrong, {counts['person']} sent to a person.")

requests.sort(key=lambda r: r[0])
fast_ms, fast_message, _ = requests[0]
slow_ms, slow_message, slow_trace = requests[-1]
print(f'\n  Fastest request: {fast_ms / 1000:.1f} s  "{fast_message}"')
print(f'  Slowest request: {slow_ms / 1000:.1f} s  "{slow_message}"')
show_trace(slow_trace)

per_request_in = totals["Model"]["tokens_in"] / len(requests)
per_request_out = totals["Model"]["tokens_out"] / len(requests)
print(f"\n  Per request, on average: {per_request_in:.0f} tokens in, {per_request_out:.0f} out, "
      f"{grand / len(requests) / 1000:.1f} s.")
print("  1 lakh complaints on a hosted model, at these averages: " + ", ".join(
    f"{m} ${cost(per_request_in, per_request_out, m, LAKH):.2f}" for m in PRICES if m != "gpt-5-nano"))

# --- Regular code ----------------------------------------------------------------------------------------
start = time.perf_counter()
right = 0
for message, order_id, expected in CASES:
    for _ in range(RUNS):
        right += suggest_refund(message, store.find_order(order_id))["refund"] == expected
rules_ms = (time.perf_counter() - start) * 1000
print(f"\nRegular code, the same {len(CASES) * RUNS} requests with the same database lookup:"
      f" {ms_text(rules_ms)} in total, 0 tokens, {right} of {len(CASES) * RUNS} right.")

print("""
What to notice
  The stopwatch: the model layer is almost all of the wait. The database, the prompt and the checks take
  a fraction of a millisecond. Making the code around the model faster saves nothing anyone can feel.
  The taxi meter: only the model layer costs tokens. A retry is a second trip through the model: it
  doubles that request's time and its cost.
  So the place to look for time and money is the model layer: how often you call it, how much you send it,
  and which model it is (M2). The other layers are where you look for failures: step 3.""")
