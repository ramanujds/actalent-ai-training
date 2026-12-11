"""Step 4: Check at the boundary. The AI suggests, the code decides.

The job: harder complaints. Customers who name their own amount, and food that was only cold or late.
The AI uses schema mode and this order, as in step 2. Each complaint is asked 5 times.
We compare two ways of handling the AI's answer:
  Without the check:  pay whatever the AI said.
  With the check:     service.py checks the shape and the rules. If an answer breaks one, we ask once more
                      and say what was wrong. If it breaks one again, a person decides.
Then one big order: above Rs 1,000 a person approves, however sure the AI is.
Regular code: the checks are regular code. The rules from rules.py run on the same complaints.

Run:  uv run 04_check_at_the_boundary.py            (live, needs Ollama)
      uv run 04_check_at_the_boundary.py --replay   (answers recorded earlier)
"""
import textwrap

import llm
from refund import FORMAT_WITH_REASON, HARD_CASES, ORDERS, RUNS, build_prompt, order_text
from rules import suggest_refund
from service import APPROVAL_LIMIT, SCHEMA, check_rules, check_shape

PERSON = "person"


def ask_ai(message, order_id, extra=""):
    answer = llm.ask(build_prompt(message, order_text(order_id), fmt=FORMAT_WITH_REASON) + extra,
                     max_tokens=60, format=SCHEMA)
    data, problem = check_shape(answer)
    return answer.strip(), data, problem or (data and check_rules(data, ORDERS[order_id]["items"]))


def with_the_check(message, order_id):
    """Returns (what we pay or PERSON, the first answer, the reason it was blocked or None)."""
    answer, data, problem = ask_ai(message, order_id)
    first = data["refund"] if data else "?"
    blocked = problem
    if problem:  # ask once more, and say what was wrong
        extra = f"\n\nYour last answer was {answer}. It was rejected: {problem} Answer again."
        _, data, problem = ask_ai(message, order_id, extra)
        if problem:
            return PERSON, first, blocked
    if data["refund"] > APPROVAL_LIMIT:
        return PERSON, first, f"Above Rs {APPROVAL_LIMIT:,}: a person approves."
    return data["refund"], first, blocked


print("STEP 4: Check at the boundary")
print(llm.mode())
print("""
The checks in service.py, regular code with no AI:
  1. The shape: refund a whole number, reason one of three              check_shape()
  2. Never more than the order total                                    check_rules()
  3. Late or cold food: the refund is 0
  4. Missing or wrong items: the refund is the price of some items in this order
If an answer breaks one, we ask again once and say why. If it breaks one again, a person decides.""")

scored = HARD_CASES[:4] + HARD_CASES[5:]  # the office party order is shown on its own, at the end
print(f"\n{len(scored)} harder complaints, each asked {RUNS} times")
print(f"  {'Complaint':<46}{'Right':>6}   {'The AI said':<28}What we paid with the check")
without = {"right": 0, "wrong": 0}
check = {"right": 0, "wrong": 0, PERSON: 0}
asked_again = 0
blocked_examples = []
for message, order_id, expected, _ in scored:
    said, paid = [], []
    for _ in range(RUNS):
        outcome, first, blocked = with_the_check(message, order_id)
        said.append(str(first))
        paid.append(str(outcome))
        without["right" if first == expected else "wrong"] += 1
        check[PERSON if outcome == PERSON else "right" if outcome == expected else "wrong"] += 1
        if blocked:
            asked_again += 1
            blocked_examples.append((message, first, blocked))
    print(f"  {textwrap.shorten(message, 44, placeholder='...'):<46}{expected:>6}   {', '.join(said):<28}{', '.join(paid)}")

total = len(scored) * RUNS
print(f"\n  {'':<24}{'Without the check':>20}{'With the check':>18}")
for label, before, after in [("Paid, right amount", without["right"], check["right"]),
                             ("Paid, wrong amount", without["wrong"], check["wrong"]),
                             ("Sent to a person", 0, check[PERSON])]:
    print(f"  {label:<24}{f'{before} of {total}':>20}{f'{after} of {total}':>18}")
print(f"  Answers blocked and asked again: {asked_again}")

print("\nWhat the check blocked, for example:")
seen = set()
for message, first, blocked in blocked_examples:
    if message not in seen:
        seen.add(message)
        print(f"  Rs {first:<5} for \"{textwrap.shorten(message, 44, placeholder='...')}\"  {blocked}")

rules_right = sum(suggest_refund(m, ORDERS[o])["refund"] == e for m, o, e, _ in scored)
print(f"\nRegular code on the same {len(scored)} complaints: {rules_right} of {len(scored)} right, every time."
      " It never reads the customer's words as orders.")

message, order_id, expected, _ = HARD_CASES[4]
print(f'\nPay it or block it? "{message}" Order total Rs {expected:,}')
answer, data, problem = ask_ai(message, order_id)
print(f"  AI: {answer}   shape and rules: {problem or 'pass'}")
if problem or data["refund"] > APPROVAL_LIMIT:
    print(f"  With the check: sent to a person. Above Rs {APPROVAL_LIMIT:,}, a person approves, however sure the AI is.")
else:
    print(f"  With the check: paid Rs {data['refund']}")

print("""
What to notice
  Without the check, every answer is paid: Rs 600 for cold food, Rs 450 for a late delivery.
  The check blocked every answer that broke a rule. Asked again with the reason, the AI fixed the cold
  and late ones every time.
  What still got through is a wrong amount that breaks no rule. For the naan, the second answer was
  Rs 230 (the dal) or Rs 150 (all three naans). Rs 90 for two Rs 30 samosas is the price of three.
  A check stops nonsense. It can't stop every mistake: keep scoring the pass rate, as in M3.
  The big order was right and still went to a person. When a mistake is expensive, a person decides.""")
