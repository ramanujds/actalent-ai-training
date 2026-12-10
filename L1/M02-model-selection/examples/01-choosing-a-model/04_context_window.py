"""Step 4: The context window. How much text can the model actually read?

The job: find the one order with a problem in today's delivery log of 400 orders.
Regular code: search every line for "seal".
AI code:      ask the LLM, first with Ollama's default context window, then with a bigger one.

Run:  uv run 04_context_window.py            (live, needs Ollama; the bigger window takes about a minute)
      uv run 04_context_window.py --replay   (answers recorded earlier)
"""
import llm
from rules import find_lines

ITEMS = ["1 biryani", "2 dosas", "1 thali", "3 rotis and dal", "1 pizza", "2 burgers", "1 paneer roll", "4 idlis"]
BIG_WINDOW = 16_384  # tokens
TIMES = 2


def delivery_log():
    """400 orders. Only order 50006, near the top, has a problem."""
    lines = []
    for n in range(1, 401):
        item = ITEMS[n % len(ITEMS)]
        time = f"{12 + n // 60}:{n % 60:02d}"
        problem = "customer says the box seal was broken" if n == 6 else "no issues"
        lines.append(f"Order {50000 + n}: {item}, delivered {time}, {problem}.")
    return "\n".join(lines)


LOG = delivery_log()
QUESTION = (f"Here is today's delivery log:\n{LOG}\n\n"
            "Which order had a broken box seal? Reply with the order number only.")

print("STEP 4: The context window")
print(llm.mode())
print(f"\nThe log: 400 orders, {len(LOG.split()):,} words. The problem is in order 50006, near the top.")
print(f"\nRegular code: {find_lines(LOG, 'seal')[0]}")

for label, window in [("Ollama's default window", None), (f"a {BIG_WINDOW:,}-token window", BIG_WINDOW)]:
    print(f"\nAI code, with {label}")
    for run in range(1, TIMES + 1):
        answer = " ".join(llm.ask(QUESTION, context_window=window).split())
        verdict = "right" if "50006" in answer else "WRONG"
        print(f"  AI run {run}: {answer[:70]!r}  ({verdict})")
    print(f"  Tokens the model actually read: {llm.last_tokens_in:,}")

print("""
What to notice
  The context window is the most text a model can read in one call, counted in tokens.
  llama3.1 can handle about 128,000 tokens, but Ollama runs it with a much smaller window unless you
  ask for more (4,096 tokens here: `ollama ps` shows it). The log didn't fit, so Ollama cut it down,
  keeping the end, without any error. The model answered from the part it could see.
  A bigger window fixes it, but every extra token costs time, memory and (on a hosted model) money.
  Regular code just searched every line.""")
