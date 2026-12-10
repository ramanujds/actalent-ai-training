"""Step 1: A prompt that works once is not yet a spec.

The job: read a customer's complaint and suggest a refund, as JSON the refund service can read.
Regular code: rules.py, fixed rules.
AI code:      a prompt. First a loose one, then one that asks for JSON. Then we ask every complaint 5 times.

Run:  uv run 01_works_once.py            (live, needs Ollama)
      uv run 01_works_once.py --replay   (answers recorded earlier)
"""
import textwrap

import llm
from refund import CASES, MAX_TOKENS, RUNS, amount_of, build_prompt, check
from rules import suggest_refund

print("STEP 1: A prompt that works once")
print(llm.mode())

print("\nFirst try, a loose prompt: 'How much should we refund?'. Three complaints, asked once each")
for message, order_total, _ in CASES[:3]:
    answer = " ".join(llm.ask(build_prompt(message, order_total)).split())
    print(f'  "{message}"')
    print(textwrap.fill("AI: " + textwrap.shorten(answer, 130, placeholder=" ..."), width=100,
                        initial_indent="    ", subsequent_indent="        "))
print("  A person can read these. A refund service can't: it needs JSON.")

message, order_total, expected = CASES[2]
print("\nSecond try: add 'Reply with JSON only, like {\"refund\": 120}'. One complaint, asked once")
answer = llm.ask(build_prompt(message, order_total, fmt=True), max_tokens=MAX_TOKENS).strip()
print(f'  "{message}"')
print(f"  AI: {answer}   (right answer: {expected}, {check(answer, expected)})")
print("  It works! Ship it?")

print(f"\nNow the whole test: {len(CASES)} complaints, each asked {RUNS} times")
print(f"  {'Complaint':<48}{'Right':>6}   {'AI right':<10}Amounts the AI gave")
total_pass = rules_pass = 0
rules_missed = []
for message, order_total, expected in CASES:
    answers = [llm.ask(build_prompt(message, order_total, fmt=True), max_tokens=MAX_TOKENS).strip()
               for _ in range(RUNS)]
    passed = sum(check(answer, expected) == "pass" for answer in answers)
    total_pass += passed
    rules_ok = suggest_refund(message, order_total) == expected
    rules_pass += rules_ok
    if not rules_ok:
        rules_missed.append(message)
    amounts = ", ".join(str(amount_of(answer)) for answer in answers)
    print(f"  {textwrap.shorten(message, 46, placeholder='...'):<48}{expected:>6}   {f'{passed} of {RUNS}':<10}{amounts}")

total = len(CASES) * RUNS
print(f"\nAI answers that are right:  {total_pass} out of {total} ({total_pass / total:.0%})")
print(f"Regular code:               {rules_pass} out of {len(CASES)}, the same answer on every run")
print("  The rules miss: " + "; ".join(f'"{m}"' for m in rules_missed))

print("""
What to notice
  The prompt "worked" on the first complaint we tried, and about half of all its answers are wrong.
  Some complaints are always right, some are always wrong (the AI refunds what is left of the order
  instead of the missing item, or invents a refund for late food) and some flip from run to run.
  The regular code is steady but narrow: it only knows the phrases we wrote. The AI reads any phrase,
  but it needs a prompt that is tested, not just tried once. Step 2 shows how to fix it.""")
