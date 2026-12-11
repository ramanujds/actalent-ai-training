# Step 3: What breaks: when a layer fails

> [Back to index](README.md) · Previous: [Step 2](02-stateless-or-stateful.md) · Next: [Step 4: Recap](04-recap.md)

| | |
| --- | --- |
| Script | [03_when_a_layer_fails.py](../../examples/01-follow-the-message/03_when_a_layer_fails.py) |
| The job | The order database stops answering for 4 of the 10 orders |
| Time | 15 minutes |

## Goal

See that a failure in one layer can show up somewhere else, as a confident answer, and that the fix belongs in the
code around the model.

## Why this matters

In regular code, a failed database call throws an exception, and someone sees it. In an AI app, the next layer is a
model, and a model answers whatever you send it. It can't tell you that a fact is missing.

## The job

The step 1 helper. `store.switch_off(...)` makes the database stop answering for 4 orders, as it would during a short
outage. Two designs of the code around the model:

| Design | When the database doesn't answer |
| --- | --- |
| Weak | Ask the model anyway, with "Order details are not available right now." Pay any answer with the right shape: there is no order to check the rules against |
| Safe | Stop. No model call. A person decides |

**Guess first:** in the weak design, how many of the 12 requests without an order raise an error, or get blocked?

## The code to look at

The whole difference is three lines in [helper.py](../../examples/01-follow-the-message/helper.py):

```python
order, context = get_context(order_id, trace)
if order is None and safe:
    return PERSON, None, trace          # no facts, no model call: a person decides
```

## Run it

```bash
uv run 03_when_a_layer_fails.py --replay
uv run 03_when_a_layer_fails.py
```

## Expected output

```text
The complaints whose order the database didn't return:
  Complaint                                      Right   Weak design paid    Safe design
  Both my lassis were missing.                     240   40, 120, 80         person, person, person
  Everything in my order was wrong. I got...       900   120, 150, 0         person, person, person
  The delivery was an hour late but the...           0   0, 0, 0             person, person, person
  I got the wrong drink.                            80   15, 30, 20          person, person, person

  The 12 requests without an order             Weak design   Safe design
  Paid, right amount                                     3             0
  Paid, wrong amount                                     9             0
  Sent to a person                                       0            12
  Blocked by the check                                   0             0
  Model calls                                           12             0
  Tokens                                             1,507             0

What the weak design's log says, for one of them:
  Context  looked up order FD-1003: the database did not answer
  Prompt   built the prompt: rules, format, facts, complaint
  Model    asked the model (llama3.1:8b, schema mode)
  Code     checked Rs 40, missing_item: shape only: pass
  Code     paid Rs 40

Regular code, for the same complaints:
  Both my lassis were missing.                  DatabaseDown: The order database did not answer.
```

## What to notice

| What you see | What it means |
| --- | --- |
| Rs 40 for Rs 240 of lassis, Rs 15 for an Rs 80 drink | With no order, the model invented prices, and stated them as calmly as real ones |
| Weak: 0 blocked, 0 errors | A dashboard of errors and rejections says all is well |
| Rs 0 for the late delivery | Right by luck. It couldn't know the delivery was late |
| Regular code: `DatabaseDown` | Regular code fails loudly. Someone sees it |
| Safe: 12 to a person, 0 model calls | Three lines of code. And it saved 12 model calls |

The failure started in the **context** layer. It showed up in the **model** layer's answer. The **code** layer paid
it. That is the pattern to look for in any AI design: for each layer, ask "what if this fails?" and follow the
answer to the place where money moves.

> A failure in one layer shows up in another, often as a confident answer. Stop it in the code layer.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| Your weak design gets more right | Live runs vary, and it is guessing | Look at the amounts: any right ones are luck |
| You expected the check to block them | Without the order, only the shape can be checked | That is the point of this step |

## Check your understanding

1. Where did the failure start, where did it show, and which layer paid it?

   <details><summary>Answer</summary>

   It started in the context layer (the database), showed in the model layer (a guessed refund) and was paid by
   the code layer.

   </details>

2. Name another layer that could fail in the refund helper, and what the safe design would do.

   <details><summary>Answer</summary>

   The model layer: the provider is down or slow. Safe: a time limit on the call, then "we'll get back to you" and a
   person. The payment: it fails after the AI said yes. Safe: don't tell the customer it's paid until it is.

   </details>

3. In your own code, where does a failed call turn into a default value that looks real?

   <details><summary>Answer</summary>

   Anywhere an exception is caught and replaced with `0`, `""` or an empty list, and the code carries on. The AI
   version is the same mistake, with a guess instead of a default.

   </details>

Next: **[Step 4: Recap](04-recap.md)**.
