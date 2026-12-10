"""Step 2: Give the model the facts it doesn't have.

The job: answer a customer's refund question from our own policy.
Regular code: look the rule up.
AI code:      ask the LLM twice: first without our policy, then with the policy pasted into the question.

Run:  uv run 02_give_it_the_facts.py            (live, needs Ollama)
      uv run 02_give_it_the_facts.py --replay   (answers recorded earlier)
"""
import textwrap

import llm
from rules import REFUND_POLICY, refund_rule

CUSTOMER = "My food arrived 40 minutes late. Can I get my money back?"
TIMES = 3


def question_without_policy():
    return (f"A customer of our food delivery app asks: '{CUSTOMER}' "
            "What does our refund policy say? Answer in one sentence.")


def question_with_policy():
    policy = "\n".join(f"- {rule}" for rule in REFUND_POLICY.values())
    return (f"Our refund policy:\n{policy}\n\n"
            f"A customer of our food delivery app asks: '{CUSTOMER}' "
            "What does our refund policy say? Answer in one sentence.")


def matches_policy(answer):
    """Our policy for late food: no money back, a Rs 50 coupon. Does the answer say that?"""
    text = answer.lower()
    return "coupon" in text and "50" in text


def show(label, question):
    print(f"\n{label}")
    matched = 0
    for run in range(1, TIMES + 1):
        answer = " ".join(llm.ask(question).split())
        ok = matches_policy(answer)
        matched += ok
        print(textwrap.fill(f"{answer}  [{'matches our policy' if ok else 'NOT our policy'}]", width=100,
                            initial_indent=f"  AI run {run}: ", subsequent_indent=" " * 12))
    print(f"  Answers that match our policy: {matched} out of {TIMES}")


print("STEP 2: Give the model the facts")
print(llm.mode())
print(f'\nA customer asks: "{CUSTOMER}"')
print(f"Regular code: {refund_rule('late')}")

show("AI code, without our policy", question_without_policy())
show("AI code, with our policy in the question", question_with_policy())

print("""
What to notice
  Without the policy, the model invents one. With the policy in the question, it answers from our
  rules. Nothing about the model changed: only what we gave it to read.
  Pasting the right facts into the question is the idea behind retrieval, which you build in L2.
  It works while the facts are short. Step 4 shows what happens when they aren't.""")
