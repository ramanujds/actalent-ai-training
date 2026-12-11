# Step 1: Follow the message

> [Back to index](README.md) · Previous: [Step 0](00-before-you-start.md) · Next: [Step 2: Stateless or stateful?](02-stateless-or-stateful.md)

| | |
| --- | --- |
| Script | [01_follow_the_message.py](../../examples/01-follow-the-message/01_follow_the_message.py) |
| The job | One complaint through every layer, then 30 requests added up |
| Time | 20 minutes |

## Goal

Find out which layer takes the time and which layer costs the money, by measuring rather than guessing.

## Why this matters

**Latency** (from M2) is how long the user waits between sending a request and getting the answer. When an app is slow,
developers tune what they know: the database, the code. Before you tune anything, measure where the time goes.

## The job

The M4 helper, with a stopwatch (milliseconds per layer) and a taxi meter (tokens per layer, and what they would cost
on a hosted model at the M2 prices).

**Guess first:** which layer takes the most time? Which one costs money?

## The code to look at

Each code step is timed with the clock. The model step reports the time of the call itself:

```python
def get_context(order_id, trace):
    start = time.perf_counter()
    order = store.find_order(order_id)                       # a real SQLite query
    ...
    _step(trace, "Context", f"looked up order {order_id} in the database", start)

def call_model(prompt, trace, what="asked the model"):
    answer = llm.ask(prompt, max_tokens=60, format=SCHEMA)
    _step(trace, "Model", ..., ms=llm.last_ms, tokens_in=llm.last_tokens_in, tokens_out=llm.last_tokens_out)
```

## Run it

```bash
uv run 01_follow_the_message.py --replay
uv run 01_follow_the_message.py
```

## Expected output

```text
One complaint: "My biryani never arrived."  (order FD-1001, the right refund is Rs 250)

  Layer    What happened                                                           Time   Tokens
  Context  looked up order FD-1001 in the database                              0.02 ms
  Prompt   built the prompt: rules, format, facts, complaint                    0.00 ms
  Model    asked the model (llama3.1:8b, schema mode)                             1.1 s   158 in, 14 out
  Code     checked Rs 250, missing_item: shape and rules: pass                  0.01 ms
  Code     paid Rs 250                                                          0.00 ms
  Total                                                                           1.1 s

30 requests: 10 complaints, 3 times each

  Layer      Steps    Total time   Share of the time   Tokens
  Context       30       0.21 ms          under 0.1%   -
  Prompt        33       0.01 ms          under 0.1%   -
  Model         33        25.4 s          over 99.9%   5,110 in, 506 out
  Code          63       0.15 ms          under 0.1%   -

  Model calls: 33 for 30 requests. 3 requests were blocked by the check and asked again.

  Slowest request: 1.7 s  "The rider never showed up."
  Layer    What happened                                                           Time   Tokens
  Context  looked up order FD-1009 in the database                              0.01 ms
  Prompt   built the prompt: rules, format, facts, complaint                    0.00 ms
  Model    asked the model (llama3.1:8b, schema mode)                            711 ms   129 in, 16 out
  Code     checked Rs 220, late_or_cold: shape and rules: blocked               0.00 ms
  Prompt   added what was wrong, for one retry                                  0.00 ms
  Model    asked the model again (llama3.1:8b, schema mode)                      946 ms   172 in, 16 out
  Code     checked Rs 0, late_or_cold: shape and rules: pass                    0.00 ms
  Code     paid Rs 0                                                            0.00 ms
  Total                                                                           1.7 s

  1 lakh complaints on a hosted model, at these averages: gpt-5-mini $7.63, gpt-5 $38.16

Regular code, the same 30 requests with the same database lookup: 0.26 ms in total, 0 tokens, 24 of 30 right.
```

## What to notice

| What you see | What it means |
| --- | --- |
| Model: over 99.9% of the time | The wait is the model. The database, the prompt and the checks are a fraction of a millisecond |
| Tokens only on the model rows | The model is the only layer you pay per call. Every other layer is your normal server cost |
| 33 calls for 30 requests | 3 answers broke a rule and were asked again. Each retry is a second trip: twice the time, twice the tokens |
| The slowest request | Two model calls. And the retry turned a right Rs 220 into a wrong Rs 0 |
| Regular code: 0.26 ms for all 30 | About 100,000 times faster, and free per call. The AI earns its place only on complaints rules can't read |

So the questions for time and money are all about the model layer: how many calls per request, how many tokens per
call, and which model (M2).

> Time and money pile up in the model layer. Count the calls and the tokens before you tune anything else.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| Your model times are much bigger | No graphics card, or another app is using it | Normal on many laptops. The shares stay the same |
| The first request is several seconds | The model was loading: a "cold start" | Run it again |
| Your code layers show different times | They're timed live on your laptop | Expected. They stay well under a millisecond |

## Check your understanding

1. You must make the helper twice as fast. Name two changes that would help, and one that wouldn't.

   <details><summary>Answer</summary>

   Help: a smaller or faster model; fewer tokens in the prompt; fewer retries (a better prompt or schema). Wouldn't
   help: caching the database or rewriting the checker, which take under 0.1% of the time.

   </details>

2. The retry rate goes from 3 in 30 to 15 in 30. What happens to the cost?

   <details><summary>Answer</summary>

   Half the requests now make two model calls: about 1.5 times the calls, so about 1.5 times the tokens and the
   time. Retries are a cost you can count.

   </details>

Next: **[Step 2: Stateless or stateful?](02-stateless-or-stateful.md)**.
