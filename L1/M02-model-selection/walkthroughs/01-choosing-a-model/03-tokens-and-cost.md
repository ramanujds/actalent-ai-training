# Step 3 — Tokens and cost

> [Back to index](README.md) · Previous: [Step 2 — Give it the facts](02-give-it-the-facts.md) · Next: [Step 4 — The context window](04-context-window.md)

| | |
| --- | --- |
| Script | [03_tokens_and_cost.py](../../examples/01-choosing-a-model/03_tokens_and_cost.py) |
| The job | The same small jobs asked in different ways, priced at 1 lakh calls |
| Time | 15 minutes |

## Goal

Work out what an AI feature costs before you build it: tokens in, tokens out, times the price, times the calls.

## Why this matters

Models don't read words, they read **tokens**: pieces of words. "Not bad at all" is a few tokens, a number like 16236
may be two or three. For plain English, 100 tokens is about 75 words.

A hosted model charges for every token it reads (**input**) and every token it writes (**output**). Output costs
about 8 times more than input. So the same job can cost very different amounts depending on how you ask: a reason, a
long set of instructions or shown working all add tokens.

Regular code has no tokens and no per-call bill. That's worth remembering when a job doesn't need a model.

## The job

Five ways of asking, each sent 3 times, with the tokens averaged:

| Job | What changes |
| --- | --- |
| Review, one-word answer | The M1 question: short in, very short out |
| Review, answer with a reason | "Explain why in two or three sentences": more out |
| Review, long instructions | Rules and 8 example reviews before the question: more in |
| Bill total, number only | The step 1 bill |
| Bill total, showing the working | "Show your working step by step": much more out |

**Guess first:** which costs more, the long instructions (more tokens in) or the reason (more tokens out)?

## The code to look at

Each job is asked 3 times, and the token counts the model reports are averaged:

```python
counts = []
for name, question in JOBS:
    tokens_in = tokens_out = 0
    for _ in range(TIMES):
        llm.ask(question)
        tokens_in += llm.last_tokens_in
        tokens_out += llm.last_tokens_out
    tokens_in, tokens_out = round(tokens_in / TIMES), round(tokens_out / TIMES)
    counts.append((name, tokens_in, tokens_out))
    print(f"  {name:<34}{tokens_in:>10}{tokens_out:>12}")
```

Then `cost()` from [prices.py](../../examples/01-choosing-a-model/prices.py) prices 100,000 calls on each hosted model.

## Run it

```bash
uv run 03_tokens_and_cost.py --replay      # the recorded run shown below
uv run 03_tokens_and_cost.py               # live, needs Ollama
```

## Expected output

```text
STEP 3: Tokens and cost
Model: llama3.1:8b (replay: answers recorded earlier, no model called)

Tokens per call, counted by the model (average of 3 calls)
  Job                                Tokens in  Tokens out
  Regular code, any job                      0           0
  Review, one-word answer                   38           2
  Review, answer with a reason              37          42
  Review, long instructions                186           2
  Bill total, number only                  126          51
  Bill total, showing the working          127         301

Price per 1 million tokens, in US dollars (from prices.py)
  gpt-5-nano   in: $0.05   out: $0.40
  gpt-5-mini   in: $0.25   out: $2.00
  gpt-5        in: $1.25   out: $10.00

Cost of 1 lakh (100,000) calls, in US dollars
  Job                                 gpt-5-nano  gpt-5-mini       gpt-5
  Review, one-word answer                  $0.27       $1.35       $6.75
  Review, answer with a reason             $1.87       $9.32      $46.62
  Review, long instructions                $1.01       $5.05      $25.25
  Bill total, number only                  $2.67      $13.35      $66.75
  Bill total, showing the working         $12.68      $63.38     $316.88
```

The token counts come from llama3.1. OpenAI's models count tokens a little differently, so treat the dollar figures
as close estimates.

## What to notice

| What you see | What it means |
| --- | --- |
| A reason costs $1.87 against $0.27 for one word | About 7 times more, for the same review, because output tokens are expensive |
| Long instructions: 5 times the tokens in, only $1.01 | Input is cheap. Adding instructions or facts costs far less than a long answer |
| "Number only" averaged 51 tokens out, not 3 | One of three calls ignored the instruction and wrote its working. You pay for that too |
| gpt-5 costs 25 times gpt-5-nano on every row | Same tokens, different price list. Model choice multiplies everything |

To get a cost per day, multiply by your number of calls:

```text
cost per day = calls per day x (tokens in x price in + tokens out x price out) / 1,000,000
```

For example, 2 lakh one-word review labels a day on gpt-5-mini: 200,000 x (40 x 0.25 + 2 x 2) / 1,000,000 = **$2.80**.

> You pay per token, in and out, and output costs more. Ask for short answers when you can, and estimate the cost
> per day before you choose a model.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| Live token counts differ slightly from this page | The answers vary, so the tokens out vary | Normal. That's why the script averages 3 calls |
| Your cost per day is thousands of dollars | You forgot to divide by 1,000,000 | Prices are per **million** tokens |

## Check your understanding

1. Which is cheaper to add: 150 tokens of facts to every question, or 40 tokens of explanation to every answer?

   <details><summary>Answer</summary>

   The facts. On gpt-5-mini, 150 input tokens cost 150 x $0.25 and 40 output tokens cost 40 x $2.00 per million: $37.50
   against $80 per million calls. Facts often improve the answer too (step 2).

   </details>

2. A team says "the model costs $0.25". What's missing?

   <details><summary>Answer</summary>

   Per what? That's the price per million input tokens. The real cost depends on tokens in, tokens out (8 times the
   price) and calls per day. Ask for the cost per day.

   </details>

Next: **[Step 4 — The context window](04-context-window.md)**.
