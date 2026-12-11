# Example 01: Follow the message

| | |
| --- | --- |
| Module | M5 AI application architecture |
| Session | Sat 12 Dec 2026 (Session 4), 15:15-16:15 IST |
| Time to run | Under a minute per step in replay mode, about 30-60 seconds per step live |
| Step-by-step guide | [walkthroughs/01-follow-the-message](../../walkthroughs/01-follow-the-message/README.md) |

## The idea

By the end of M4 the refund helper had four parts: the facts we send, the prompt, the model, and the code that checks
the answer and pays. Each part is an **architecture layer**: a part of the app with one job, that you can look at,
time and change on its own. This example cuts the M4 helper into its layers, and follows complaints through them
with a stopwatch and a taxi meter. Regular code is the baseline.

```mermaid
flowchart LR
    C[Complaint] --> X["Context<br/>look up the order"]
    X --> P["Prompt<br/>rules, format, facts"]
    P --> M["Model<br/>one LLM call"]
    M --> K["Code<br/>check the answer"]
    K -->|pass| Pay[Code: pay]
    K -->|blocked| P
    K -->|blocked twice| H[A person]
```

| File | What it is |
| --- | --- |
| [helper.py](helper.py) | The refund helper from M4, one function per layer. Every step is timed |
| [store.py](store.py) | The app's database: the orders, in SQLite. Step 3 switches it off for some orders |
| [refund.py](refund.py) | The job: the complaints, the right refunds and the M4 prompt |
| [service.py](service.py) | The check at the boundary from M4: the schema and the rules |
| [rules.py](rules.py) | The regular code: fixed rules that read the order and suggest a refund |
| [llm.py](llm.py) | The AI code: `ask(question)`, now also with `history=` for a conversation |
| [prices.py](prices.py) | Hosted model prices from M2, for the taxi meter |
| `01_...` to `03_...` | One script per question |
| `recordings/` | Answers recorded on `llama3.1:8b`, used by `--replay` |

## How to run

Do the one-time setup in the [repo README](../../../../README.md) first.

```bash
cd L1/M05-ai-application-architecture/examples/01-follow-the-message

uv run 01_follow_the_message.py --replay      # replay: answers recorded on a real model, no model needed
uv run 01_follow_the_message.py               # live: needs Ollama 0.5 or later with llama3.1:8b
```

| Step | Command | The question it answers |
| --- | --- | --- |
| 1 | `uv run 01_follow_the_message.py` | Where do the time and the money go? |
| 2 | `uv run 02_stateless_or_stateful.py` | Who remembers what the customer said? |
| 3 | `uv run 03_when_a_layer_fails.py` | One layer fails. Where does it show? |

## What you should see

These are the recorded results. Live runs will differ a little. The model times are from a laptop.

**Step 1: Follow the message**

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
  Slowest request: 1.7 s  "The rider never showed up."  (two trips through the model)
  1 lakh complaints on a hosted model, at these averages: gpt-5-mini $7.63, gpt-5 $38.16

Regular code, the same 30 requests with the same database lookup: 0.26 ms in total, 0 tokens, 24 of 30 right.
```

**Step 2: Stateless or stateful** (one chat of four messages, 5 times with each design)

```text
  Turn  The customer writes                                                Right   Stateless                 Stateful
  1     My biryani never arrived.                                            250   250, 250, 250, 250, 250   250, 250, 250, 250, 250
  2     The raita was missing too. What is my total refund now?              310   410, 340, 290, 400, 310   310, 310, 310, 310, 310
  3     Sorry, one gulab jamun was also missing. What is the total now?      355   45, 45, 90, 0, 15         395, 395, 310, 395, 395
  4     Thanks. What is the final amount you will refund?                    355   0, 0, 0, 0, 0             400, 400, 310, 400, 400

                                               Stateless      Stateful
  Right totals                                   6 of 20      10 of 20
  Tokens the model read, turn 1                      178           178
  Tokens the model read, turn 4                      182           290

Regular code, the app keeps the total (a session): 250, 310, 355, 355
```

**Step 3: When a layer fails** (the database doesn't answer for 4 of the 10 orders)

```text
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

Regular code, for the same complaints:
  Both my lassis were missing.                  DatabaseDown: The order database did not answer.
```

## What it means

| Step | What the run showed | What it means |
| --- | --- | --- |
| 1 | The model took over 99.9% of the time and all of the tokens. A retry doubled one request's time | Look for time and money in the model layer: how often you call it, how much you send, which model |
| 2 | Sent alone, the last message was right 0 of 5 times. With the whole chat sent again, the tokens grew from 178 to 290, and the last total was still wrong | The model is stateless. The memory lives in your app, and you pay for it on every call |
| 3 | The database failed, and the model paid Rs 40 for Rs 240 of lassis. Nothing was blocked, no error | A failure in one layer shows up as a wrong answer in another. The code around the model must stop it |

## What breaks

Step 3 is the "what breaks" step. One layer failed (the database), every other layer worked, and the weak design paid
9 wrong refunds out of 12 without a single error. The model can't tell you that a fact is missing: it answers anyway,
in a perfect shape. Regular code failed loudly with an exception. The safe design is a few lines in the code layer: no
order, no model call, a person decides.

Step 2 shows the second break: even with the whole conversation sent again, the AI's running total was wrong by
turn 4 (Rs 400, the whole order). Regular code was right because the app kept the total as data and did the sum.

## Try this

| Try | What you learn |
| --- | --- |
| Step 1 live, twice in a row, after restarting Ollama | The first call is slow while the model loads: a "cold start" |
| Step 1 with `--model llama3.2:1b` | How much of the wait a smaller model saves, and what it costs in right answers |
| Step 2: add a fifth turn to `TURNS` | How fast the tokens grow, and whether the total holds |
| Step 3: change `DOWN` to all ten orders | What a full outage looks like in each design |
| Step 1 with `LLM_PROVIDER=openai` | Whether the model is still most of the wait when it is across the internet |

To save new answers for replay, add `--record` to a live run.
