# Step 3: What breaks: a perfect shape with the wrong facts

> [Back to index](README.md) · Previous: [Step 2](02-three-ways.md) · Next: [Step 4: Check at the boundary](04-check-at-the-boundary.md)

| | |
| --- | --- |
| Script | [03_shape_not_facts.py](../../examples/01-context-and-json/03_shape_not_facts.py) |
| The job | Schema mode on for every answer. Only the facts we send change |
| Time | 15 minutes |

## Goal

See that a schema checks the shape of an answer and never the facts in it.

## Why this matters

After step 2 it is tempting to say "schema mode: done". Every answer was accepted. But "accepted" only means the
service could read it. It says nothing about whether the customer gets the right money.

## The job

The same as step 2, way 3 (schema mode). We change only the context, back to the weaker choices from step 1:

| Context | From |
| --- | --- |
| Total only | What M3 sent |
| Today's menu | Today's prices, no quantities |
| This order | The step 1 winner |

**Guess first:** how many answers will the service accept with "Total only"?

## The code to look at

The only thing that changes between the three rows is the context function:

```python
CONTEXTS = [
    ("Total only", total_text),
    ("Today's menu", lambda order_id: total_text(order_id) + "\n\n" + menu_text()),
    ("This order", order_text),
]
...
answer = llm.ask(build_prompt(message, context(order_id), fmt=FORMAT_WITH_REASON), max_tokens=60, format=SCHEMA)
```

The regular code gets the same treatment: the same rules, fed today's menu prices instead of the prices paid.

## Run it

```bash
uv run 03_shape_not_facts.py --replay
uv run 03_shape_not_facts.py
```

## Expected output

```text
  Context           Accepted by the service   Accepted and right   Answers for "My biryani never arrived."
  Total only                       50 of 50             24 of 50   400, 0, 400, 0, 0
  Today's menu                     50 of 50             27 of 50   270, 270, 270, 270, 270
  This order                       50 of 50             36 of 50   250, 250, 250, 250, 250

Regular code, reading today's menu prices instead of the prices paid:
  6 of 10 right. "My biryani never arrived." -> {'refund': 270, 'reason': 'missing_item'}: the right shape, the wrong amount
  (the customer paid Rs 250).
```

## What to notice

| What you see | What it means |
| --- | --- |
| Accepted: 50 of 50 on every row | The shape was perfect whatever we sent |
| Total only: 24 of 50 right | Half the refunds were wrong, and the service accepted all of them |
| 400 for the biryani | The whole order. Without prices, the AI refunded everything |
| 270 for the biryani | Today's price. Steady, confident and wrong: the customer paid 250 |
| Regular code: 6 of 10 | Code has the same problem. Fed the wrong table, it returns wrong numbers in the right shape |

This is the most dangerous kind of wrong answer. A rejected answer causes an error, and someone looks at it. A wrong
refund in a perfect shape goes straight to the payment system, and nobody looks at it.

| Job | Done by | Checked by |
| --- | --- | --- |
| The right facts | Context (step 1) | Scoring the pass rate |
| The right shape | Schema mode (step 2) | The schema |
| The right decision | Both, and the code around them | Rules in code (step 4) |

> A schema checks the shape, never the facts. Right facts and right shape are two separate jobs.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| "This order" scores lower than in step 2 | Different runs. 36 and 39 of 50 are within the usual swing | Compare totals over two runs |
| You expected "Total only" to be rejected | The schema can't know the prices | That is the point of this step |

## Check your understanding

1. The service accepted 50 of 50 answers. What can you say about the refunds?

   <details><summary>Answer</summary>

   Nothing yet. Accepted means the shape fits. You need the pass rate to know how many are right.

   </details>

2. Which is worse in production: a rejected answer or a wrong answer in the right shape? Why?

   <details><summary>Answer</summary>

   The wrong answer in the right shape. A rejection is loud: an error someone sees. A wrong refund is silent: it is
   paid, and nobody notices.

   </details>

3. In your own code, where does a type check pass while the value is wrong?

   <details><summary>Answer</summary>

   Anywhere a field has the right type and the wrong meaning: an `int` price in the wrong currency, a date in the
   wrong time zone, a user id from the wrong table. Types check shape, tests check meaning.

   </details>

Next: **[Step 4: Check at the boundary](04-check-at-the-boundary.md)**.
