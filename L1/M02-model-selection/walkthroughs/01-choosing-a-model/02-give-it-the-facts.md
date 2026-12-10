# Step 2 — Give it the facts

> [Back to index](README.md) · Previous: [Step 1 — What can't a model do?](01-what-it-cant-do.md) · Next: [Step 3 — Tokens and cost](03-tokens-and-cost.md)

| | |
| --- | --- |
| Script | [02_give_it_the_facts.py](../../examples/01-choosing-a-model/02_give_it_the_facts.py) |
| The job | Answer a customer's refund question from our own policy |
| Time | 10 minutes |

## Goal

See that the same model answers correctly once the facts it needs are in the question.

## Why this matters

In step 1 the model made up a policy because it had never seen ours. We can't change what it was trained on, but we
can change what it reads: paste our policy into the question, and it answers from that.

This is the core idea behind **retrieval**: find the right facts, and put them in the question. In L2 you'll build it
properly, for documents too big to paste in whole.

When a model gets things wrong, there are three ways to improve it. Try them in this order:

| The model needs... | Use | Effort | Undo |
| --- | --- | --- | --- |
| Clearer instructions | **Prompting**: rewrite the question (M3) | Minutes | Easy |
| Facts it hasn't seen: your policy, your orders, today's news | **Retrieval**: put the right text in the question (L2) | Days | Easy |
| A style or skill that instructions and facts can't give it | **Fine-tuning**: train the model further on your own examples (L3) | Weeks, and data | Hard: it ties you to that model |

## The job

The same question as step 1, asked 3 times without our policy and 3 times with it:

```text
- Missing or wrong items: we refund the price of those items.
- Late or cold food: no money back. The customer gets a Rs 50 apology coupon.
- Refunds go back to the original payment method within 5 working days.
```

**Guess first:** with the policy in the question, will all 3 answers follow it?

## The code to look at

The question with our policy. The rules come from `REFUND_POLICY` in [rules.py](../../examples/01-choosing-a-model/rules.py),
so the regular code and the AI read the same text:

```python
def question_with_policy():
    policy = "\n".join(f"- {rule}" for rule in REFUND_POLICY.values())
    return (f"Our refund policy:\n{policy}\n\n"
            f"A customer of our food delivery app asks: '{CUSTOMER}' "
            "What does our refund policy say? Answer in one sentence.")
```

A simple check: our answer for late food mentions a Rs 50 coupon.

```python
def matches_policy(answer):
    """Our policy for late food: no money back, a Rs 50 coupon. Does the answer say that?"""
    text = answer.lower()
    return "coupon" in text and "50" in text
```

## Run it

```bash
uv run 02_give_it_the_facts.py --replay      # the recorded run shown below
uv run 02_give_it_the_facts.py               # live, needs Ollama
```

## Expected output

```text
STEP 2: Give the model the facts
Model: llama3.1:8b (replay: answers recorded earlier, no model called)

A customer asks: "My food arrived 40 minutes late. Can I get my money back?"
Regular code: Late or cold food: no money back. The customer gets a Rs 50 apology coupon.

AI code, without our policy
  AI run 1: According to our refund policy, customers are eligible for a full refund or store credit
            if their order is delayed by more than 30 minutes from the estimated delivery time.
            [NOT our policy]
  AI run 2: According to our refund policy, a 15-minute window is allowed for delays due to
            circumstances beyond our control, and we offer a partial refund or voucher for a future
            order, but not a full refund, for orders that arrive more than 15 minutes late.  [NOT
            our policy]
  AI run 3: Our refund policy states that we will provide a full or partial refund for late
            deliveries only if they are delayed by more than 30 minutes, and we will review each
            case individually to determine the appropriate compensation.  [NOT our policy]
  Answers that match our policy: 0 out of 3

AI code, with our policy in the question
  AI run 1: According to our refund policy, since the food arrived late but not missing or wrong,
            you will receive a Rs 50 apology coupon, but no full or partial refund.  [matches our
            policy]
  AI run 2: According to our refund policy, since the food arrived late, but not missing or wrong,
            the customer gets a Rs 50 apology coupon, but no money back.  [matches our policy]
  AI run 3: Unfortunately, our refund policy states that late food does not qualify for a refund,
            but the customer is entitled to a Rs 50 apology coupon.  [matches our policy]
  Answers that match our policy: 3 out of 3
```

## What to notice

| What you see | What it means |
| --- | --- |
| Without the policy: 0 out of 3, with a "15-minute window" this time | Still inventing, and a different invention each run |
| With the policy: 3 out of 3, all mentioning the Rs 50 coupon | The model is good at reading and applying text you give it |
| Nothing about the model changed | Only what it was given to read. Before you switch to a bigger model, check whether it's missing facts |

> Most "the model is wrong" problems are "the model wasn't told" problems. Give it the facts before you pay for a
> bigger model, and long before you think about fine-tuning.

This works because our policy is three lines. Step 4 shows what happens when the text is long.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| Live, a "with policy" answer says `NOT our policy` | The model followed the policy but didn't mention the coupon, or wrote "fifty" | Read the answer: the check is deliberately simple. In M12 (L2) you'll learn better ways to check answers |

## Check your understanding

1. The policy changes tomorrow: the coupon goes up to Rs 75. What do you change?

   <details><summary>Answer</summary>

   Only `REFUND_POLICY` in `rules.py`. The regular code and the AI both read it, so both change at once. If the
   model had been fine-tuned on the old policy, you'd have to train it again.

   </details>

2. Why not paste the whole 80-page help centre into every question?

   <details><summary>Answer</summary>

   It may not fit in the model's context window (step 4), and you pay for every token on every call (step 3). Send
   only the paragraphs that matter: finding them is what retrieval does.

   </details>

Next: **[Step 3 — Tokens and cost](03-tokens-and-cost.md)**.
