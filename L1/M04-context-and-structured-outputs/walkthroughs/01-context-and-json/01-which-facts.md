# Step 1: Which facts?

> [Back to index](README.md) · Previous: [Step 0](00-before-you-start.md) · Next: [Step 2: Three ways to get JSON](02-three-ways.md)

| | |
| --- | --- |
| Script | [01_which_facts.py](../../examples/01-context-and-json/01_which_facts.py) |
| The job | The M3 refund prompt, with four different choices of facts sent along with it |
| Time | 30 minutes |

## Goal

Choose the facts to send with a question by measuring, and see that the right facts beat more facts.

## Why this matters

The model knows nothing about your app: not your orders, not your prices, not your rules. It only knows what is in
the text you send. The facts you send along with the question are called the **context**. Choosing them well is
called **context engineering**.

| | Prompt engineering (M3) | Context engineering (M4) |
| --- | --- | --- |
| The question it answers | How do we ask? | What facts do we send with the question? |
| What you change | The wording, the rules, the examples, the format | Which data from the app goes in front of the model |
| Where it comes from | You write it once | The app looks it up for each request: this order, this customer |

You already do this as a developer. When you ask a colleague about a bug, you don't send the whole repository. You
send the stack trace and the method it points to.

## The job

The complaints no longer say what things cost:

```text
"My biryani never arrived."            order FD-1001
```

The prompt is M3's winner (the rules and "JSON only"). Only the context changes:

| Choice | What we send | Why it might help or hurt |
| --- | --- | --- |
| Total only | `Order total: Rs 400` | What M3 sent. No prices at all |
| Today's menu | The total and every dish at today's price | Real prices, but today's, and no quantities |
| This order | What was bought, the price paid, how late it was | Exactly this customer's facts |
| Everything | The order, the menu, the 15-point policy, the last 5 orders | All the facts, and a lot to read |

**Guess first:** which choice will score best? Which one will cost the most?

## The code to look at

Each choice is a small function that turns the app's data into text. From
[refund.py](../../examples/01-context-and-json/refund.py):

```python
def order_text(order_id):
    """This order, from the app's database: what was bought and what was paid."""
    order = ORDERS[order_id]
    lines = [f"Order {order_id}, delivery {order['delivery']}:"]
    lines += [f"- {quantity} x {name}, Rs {price} each" for quantity, name, price in order["items"]]
    lines.append(f"Order total: Rs {total(order_id)}")
    return "\n".join(lines)
```

The context is put into the prompt just before the complaint:

```python
def build_prompt(message, context, fmt=FORMAT):
    return f"{RULES}\n\n{fmt}\n\n{context}\n\nCustomer message: {message}\nHow much should we refund?"
```

## Run it

```bash
uv run 01_which_facts.py --replay
uv run 01_which_facts.py
```

## Expected output

```text
  Complaint                                    Right    Total only  Today's menu    This order    Everything  Regular code
  My biryani never arrived.                      250        0 of 5        0 of 5        3 of 5        5 of 5  right
  The food came 30 minutes late and it...          0        5 of 5        5 of 5        5 of 5        5 of 5  right
  Both my lassis were missing.                   240        0 of 5        0 of 5        5 of 5        5 of 5  right
  Everything in my order was wrong. I got...     900        5 of 5        5 of 5        5 of 5        5 of 5  right
  One naan was missing.                           50        3 of 5        5 of 5        3 of 5        3 of 5  right
  The delivery was an hour late but the...         0        5 of 5        5 of 5        5 of 5        4 of 5  right
  I got the wrong drink.                          80        0 of 5        1 of 5        5 of 5        5 of 5  WRONG
  The wrap was missing and the fries were...     300        0 of 5        0 of 5        0 of 5        0 of 5  WRONG
  The rider never showed up.                     220        5 of 5        5 of 5        5 of 5        5 of 5  right
  Two of my samosas were not in the bag.          60        0 of 5        1 of 5        2 of 5        5 of 5  right

  Right answers                                           23 of 50      27 of 50      38 of 50      42 of 50  8 of 10
  Tokens the model read, per question                           84           263           126           871
  Seconds per answer                                           0.3           0.5           0.4           1.0

With today's menu, "My biryani never arrived." got: 270, 0, 270, 270, 270.
  The customer paid Rs 250. The menu says what the biryani costs today.
```

## What to notice

| What you see | What it means |
| --- | --- |
| Total only: 23 of 50 | Without prices the AI guesses. It got the late and the whole-order complaints, which need no prices |
| Today's menu: 270 for the biryani | Real prices, wrong facts. The price went up after the customer paid Rs 250 |
| This order: 38 of 50 | The big jump, from the shortest context that has the prices |
| Everything: 42 of 50, 871 tokens | 4 more right, for 7 times the tokens. We ran both twice more and they tied (38 and 38, 40 and 38) |
| The wrap: 0 of 5 everywhere | No fact fixes it. "The fries were cold" confuses the AI. That's a prompt job (M3), not a context job |
| Regular code: 8 of 10 | It reads the same order. Steady, but it can't read "the wrong drink" |

Is "Everything" a cure or a placebo? It is the same question as M3 step 2. Four answers out of 50 is within the usual
swing, and it costs 7 times the tokens on every call. On a hosted model that is 7 times the bill (M2). Before you send
more, find out which fact helps and send only that.

> The AI only knows what you send. Send the right facts, not all the facts.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| Your live "Everything" scores below "This order" | The scores swing from run to run by a few answers | Run it again. Compare the totals of two runs, not one |
| "Everything" is much slower live | It reads 871 tokens per question instead of 126 | Expected. Look at the tokens line, not only the time |
| `No recorded answer for this question` | You changed a context function, so the prompt changed | Run it live, or undo the change |

## Check your understanding

1. What is the difference between prompt engineering and context engineering?

   <details><summary>Answer</summary>

   Prompt engineering is how you ask: the wording, rules, examples and format. Context engineering is what facts you
   send with the question, looked up for each request.

   </details>

2. The menu has the right prices for most dishes. Why did it score so badly?

   <details><summary>Answer</summary>

   It says what things cost **today**, not what this customer paid, and it doesn't say how many of each they bought.
   Close facts are still wrong facts.

   </details>

3. Your teammate wants to send the whole customer history "just in case". What do you ask for?

   <details><summary>Answer</summary>

   A score with and without it, run more than once, and the token count. Keep it only if the pass rate goes up and
   the gain is worth the cost.

   </details>

Next: **[Step 2: Three ways to get JSON](02-three-ways.md)**.
