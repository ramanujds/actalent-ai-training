"""Step 2: Stateless or stateful? Who remembers what the customer said?

The job: the refund helper becomes a chat. The customer writes four messages about one order, and after each one
the helper says the total refund so far. The model remembers nothing between calls. We compare two designs:
  Stateless:  each message is sent on its own, with the order. The app keeps nothing.
  Stateful:   the app keeps the conversation and sends all of it again with every new message.
Regular code: the same rules as rules.py, once on each message alone, once with the running total kept by the app.

Run:  uv run 02_stateless_or_stateful.py            (live, needs Ollama)
      uv run 02_stateless_or_stateful.py --replay   (answers recorded earlier)
"""
import llm
import store
from helper import amount_of
from refund import FORMAT, RULES, order_text
from rules import suggest_refund
from service import SCHEMA

RUNS = 5
ORDER_ID = "FD-1001"
ORDER = store.find_order(ORDER_ID)
SYSTEM = (f"You suggest refunds for a food delivery app.\n\n{RULES}\n"
          "- The refund is the total for everything the customer has reported in this conversation.\n\n"
          f"{FORMAT}\n\n{order_text(ORDER_ID, ORDER)}")

# (what the customer writes, the right total refund after this message)
TURNS = [
    ("My biryani never arrived.", 250),
    ("The raita was missing too. What is my total refund now?", 310),
    ("Sorry, one gulab jamun was also missing. What is the total now?", 355),
    ("Thanks. What is the final amount you will refund?", 355),
]


def chat(stateful):
    """One conversation. Returns the refund after each turn, and the tokens the model read for each turn."""
    history, refunds, tokens = [], [], []
    for message, _ in TURNS:
        answer = " ".join(llm.ask(message, system=SYSTEM, max_tokens=60, format=SCHEMA,
                                  history=history if stateful else None).split())
        refunds.append(amount_of(answer))
        tokens.append(llm.last_tokens_in)
        if stateful:  # the app keeps the conversation, and sends it again next time
            history += [{"role": "user", "content": message}, {"role": "assistant", "content": answer}]
    return refunds, tokens


print("STEP 2: Stateless or stateful?")
print(llm.mode())
print(f"\nA chat about one order. The system message holds the rules and the order:\n")
print("  " + order_text(ORDER_ID, ORDER).replace("\n", "\n  "))

results = {}
for design, stateful in (("Stateless", False), ("Stateful", True)):
    runs = [chat(stateful) for _ in range(RUNS)]
    results[design] = {"refunds": [[run[0][turn] for run in runs] for turn in range(len(TURNS))],
                       "tokens": runs[0][1]}

print(f"\nThe same chat, {RUNS} times with each design\n")
print(f"  {'Turn':<6}{'The customer writes':<66}{'Right':>6}   {'Stateless':<26}Stateful")
for turn, (message, right) in enumerate(TURNS):
    stateless = ", ".join(str(a) for a in results["Stateless"]["refunds"][turn])
    stateful = ", ".join(str(a) for a in results["Stateful"]["refunds"][turn])
    print(f"  {turn + 1:<6}{message:<66}{right:>6}   {stateless:<26}{stateful}")

print(f"\n  {'':<40}{'Stateless':>14}{'Stateful':>14}")
for design in ("Stateless", "Stateful"):
    results[design]["right"] = sum(answer == right for (_, right), answers in zip(TURNS, results[design]["refunds"])
                                   for answer in answers)
total = len(TURNS) * RUNS
print(f"  {'Right totals':<40}{results['Stateless']['right']:>8} of {total}"
      f"{results['Stateful']['right']:>8} of {total}")
print(f"  {'Right on the last turn':<40}"
      f"{sum(a == TURNS[-1][1] for a in results['Stateless']['refunds'][-1]):>8} of {RUNS}"
      f"{sum(a == TURNS[-1][1] for a in results['Stateful']['refunds'][-1]):>8} of {RUNS}")
for turn in range(len(TURNS)):
    print(f"  {f'Tokens the model read, turn {turn + 1}':<40}{results['Stateless']['tokens'][turn]:>14}"
          f"{results['Stateful']['tokens'][turn]:>14}")
print(f"  {'Tokens for the whole chat':<40}{sum(results['Stateless']['tokens']):>14}"
      f"{sum(results['Stateful']['tokens']):>14}")

# --- Regular code ----------------------------------------------------------------------------------------
alone = [suggest_refund(message, ORDER)["refund"] for message, _ in TURNS]
kept, running = [], 0
for message, _ in TURNS:  # the app keeps the running total, as a web app keeps a session
    running += suggest_refund(message, ORDER)["refund"]
    kept.append(running)
print(f"\nRegular code, each message alone:                  {', '.join(map(str, alone))}")
print(f"Regular code, the app keeps the total (a session): {', '.join(map(str, kept))}")

print("""
What to notice
  The model is stateless: every call starts from nothing. Sent alone, "What is the final amount?" has
  nothing to go on, and the answer is a guess.
  The stateful design remembers only because the app sends the whole conversation again, every time.
  That's why the tokens grow with every turn: you pay again for everything already said.
  Even with the history, the AI has to add up the conversation itself, and some totals came out wrong.
  Regular code works the same way: a REST call is stateless too. It's right here because the app keeps
  the total in its own data, and the code does the sum. The state lives in your app, never in the model.""")
