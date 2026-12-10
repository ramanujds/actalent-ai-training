# Step 1 — What can't a model do?

> [Back to index](README.md) · Previous: [Step 0 — Before you start](00-before-you-start.md) · Next: [Step 2 — Give it the facts](02-give-it-the-facts.md)

| | |
| --- | --- |
| Script | [01_what_it_cant_do.py](../../examples/01-choosing-a-model/01_what_it_cant_do.py) |
| The jobs | Add up a food bill. Answer a customer from our refund policy |
| Time | 10 minutes |

## Goal

See two hard limits that no model choice fixes: it doesn't calculate, and it doesn't know your data.

## Why this matters

An LLM predicts the next piece of text. For "what is 249 x 2 + 219...", it writes digits that *look like* a total.
It isn't running a sum. Sometimes the guess is right, often it isn't, and both look equally sure.

It also only knows what was in its training text, plus what you put in the question. It has never seen your
company's refund policy, your orders or today's date. Ask about them, and it writes something that sounds like a
policy, because that's what text about refund policies usually looks like.

Knowing these limits is the first step in choosing a model: some jobs shouldn't go to any model at all.

## The job

| Job | Regular code | AI code |
| --- | --- | --- |
| A: add up an 8-item bill | `sum(quantity * price)` | Ask for the total, "number only", 5 times |
| B: "My food arrived 40 minutes late. Can I get my money back?" | Look up our rule for "late" | Ask what our policy says, 3 times |

Our policy for late food: no money back, a Rs 50 apology coupon.

**Guess first:** add up the bill yourself before you run it.

```text
Chicken biryani  2 x Rs 249
Paneer tikka     1 x Rs 219
Butter naan      6 x Rs 45
Dal makhani      1 x Rs 189
Gulab jamun      4 x Rs 35
Masala chaas     3 x Rs 49
Veg pulao        1 x Rs 179
Raita            2 x Rs 39
```

## The code to look at

The regular code, in [rules.py](../../examples/01-choosing-a-model/rules.py):

```python
def bill_total(bill):
    """Add up a bill: a list of (item, quantity, price)."""
    return sum(quantity * price for _, quantity, price in bill)
```

The AI code reads the total from the answer. If the model writes out its working, the last number is its total:

```python
def last_number(answer):
    """The AI may show its working. The last number it writes is its total."""
    numbers = re.findall(r"\d+", answer.replace(",", ""))
    return int(numbers[-1]) if numbers else None
```

## Run it

```bash
uv run 01_what_it_cant_do.py --replay      # the recorded run shown below
uv run 01_what_it_cant_do.py               # live, needs Ollama
```

## Expected output

```text
STEP 1: What a model can't do
Model: llama3.1:8b (replay: answers recorded earlier, no model called)

Job A: add up this bill
  Chicken biryani  2 x Rs 249
  Paneer tikka     1 x Rs 219
  Butter naan      6 x Rs 45
  Dal makhani      1 x Rs 189
  Gulab jamun      4 x Rs 35
  Masala chaas     3 x Rs 49
  Veg pulao        1 x Rs 179
  Raita            2 x Rs 39

  Regular code: Rs 1720
  AI run 1:     Rs 2599  (WRONG, the AI wrote 3 tokens)
  AI run 2:     Rs 1149  (WRONG, the AI wrote 3 tokens)
  AI run 3:     Rs 16236  (WRONG, the AI wrote 3 tokens)
  AI run 4:     Rs 1720  (right, the AI wrote 115 tokens)
  AI run 5:     Rs 15941  (WRONG, the AI wrote 3 tokens)
  AI right: 1 out of 5

Job B: a customer asks "My food arrived 40 minutes late. Can I get my money back?"
  Regular code: Late or cold food: no money back. The customer gets a Rs 50 apology coupon.
  AI run 1:     According to our refund policy, customers are entitled to a full or partial refund
                if their order is delayed by more than 30 minutes, but only if the delay was caused
                by our service or our partner restaurant's fault, and not due to circumstances
                beyond our control.
  AI run 2:     According to our standard refund policy, customers are eligible for a full or
                partial refund if their food is delayed by more than 30 minutes, and in this case,
                the 40-minute delay meets this criteria.
  AI run 3:     According to our refund policy, we guarantee delivery within 30 minutes, and if the
                delivery time exceeds this window, the customer is entitled to a full refund or a
                store credit.
```

## What to notice

| What you see | What it means |
| --- | --- |
| Rs 2599, Rs 1149, Rs 16236, Rs 15941 | Up to 9 times too high, and stated just as confidently as the right answer |
| The one right answer wrote 115 tokens | That run ignored "number only" and wrote out its working. Showing the working helps, but it costs tokens (step 3) |
| Three different "30-minute" refund rules | The model invented a policy. None of it is ours, and nothing in the answer says it's a guess |
| Regular code: exact, every time | For arithmetic and for looking up your own rules, regular code wins outright |

> A model predicts text. It doesn't calculate, and it doesn't know your data. For exact sums, use regular code. For
> your own facts, give them to the model: that's step 2.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| Live, the AI gets the bill right more often | Some runs write out the working | Look at the tokens written: the right answers usually come with long working |
| The first live answer takes 10 seconds or more | Ollama is loading the model | Normal. Run it again |

## Check your understanding

1. The model got the bill right whenever it showed its working. Would you use it for bills then?

   <details><summary>Answer</summary>

   No. It's still not guaranteed (it can slip in the working), it costs about 100 times the output tokens, and it's
   thousands of times slower than `sum()`. Regular code is exact, free and instant.

   </details>

2. Why does the made-up policy sound so convincing?

   <details><summary>Answer</summary>

   The model has read thousands of real refund policies, and many mention 30-minute delivery promises. It writes
   what such a policy usually looks like. Sounding right and being right are different things.

   </details>

Next: **[Step 2 — Give it the facts](02-give-it-the-facts.md)**.
