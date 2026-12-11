# M5 AI application architecture

| | |
| --- | --- |
| Session 4 (late afternoon) | Sat 12 Dec 2026, 15:15-16:15 IST: Draw Your Machine and the three steps below |
| Session 4 (last hour) | Sat 12 Dec 2026, 16:15-17:15 IST: the [architecture read](lab/README.md), the Weakest Link |
| You need | Nothing in class. To run the code yourself, see [the setup](../../README.md) |

## What this module is about

By the end of M4 your refund helper had four parts: the facts it sends, the prompt, the model, and the code that
checks the answer and pays. This module looks at those parts as a whole app:

- **The layers.** Every AI app is built from the same four: prompt, context, model, and the code around them.
- **Where things pile up.** Which layer takes the time, which one costs the money, and where a failure starts and
  where it shows.
- **Memory.** The model remembers nothing between calls. If your app needs a conversation, your app keeps it.

We follow complaints through the M4 helper with a stopwatch and a taxi meter:
[examples/01-follow-the-message](examples/01-follow-the-message/).

> **Step-by-step guide:** [walkthroughs/01-follow-the-message](walkthroughs/01-follow-the-message/README.md) explains
> each step in plain words, with the command to run and the output to expect.
>
> **Session notes:** [session-notes/architecture.md](session-notes/architecture.md) are the notes shown in class, with
> a quiz for each topic.
>
> **Additional session:** [session-notes/testing-an-ai-app.md](session-notes/testing-an-ai-app.md) is an overview of
> evaluating AI applications and agents: how it differs from testing software, ML models and LLMs, and a map of the
> popular approaches.

## The four layers

| Layer | Its job | In the refund helper | You already know it as |
| --- | --- | --- | --- |
| **Prompt** | How we ask | The rules and the JSON format (M3) | A message template |
| **Context** | Which facts we send | This order, from the database (M4) | The data a request handler loads |
| **Model** | Reads the prompt and the facts, writes an answer | `llama3.1:8b` in schema mode | A call to another team's service |
| **Code** | Everything else: receives the request, checks the answer, pays or sends it to a person | `check_shape`, `check_rules`, the payment | Your normal application code |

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

## The three steps

| Step | Question | What the run showed |
| --- | --- | --- |
| 1 | **Where do the time and the money go?** | The model: over 99.9% of the time and all of the tokens. A retry doubled a request's time |
| 2 | **Who remembers what the customer said?** | Not the model. Sent alone, the last message was right 0 of 5. With the chat resent, tokens grew from 178 to 290 a turn |
| 3 | **One layer fails. Where does it show?** | The database failed, the model guessed: 9 of 12 paid wrong, no error. The safe design sent all 12 to a person |

### Step 1: Where do the time and the money go?

```bash
uv run 01_follow_the_message.py --replay
```

| Layer, over 30 requests | Total time | Share of the time | Tokens |
| --- | --- | --- | --- |
| Context: the database lookup | 0.21 ms | under 0.1% | - |
| Prompt | 0.01 ms | under 0.1% | - |
| **Model: 33 calls** | **25.4 s** | **over 99.9%** | **5,110 in, 506 out** |
| Code: check and pay | 0.15 ms | under 0.1% | - |
| Regular code, all 30 requests | 0.26 ms | | 0 |

The wait between a customer's message and the answer is its **latency** (from M2). Here it is almost all model. 3 of the
30 requests were blocked by the check and asked again: those took two trips through the model, twice the time and
twice the tokens. On a hosted model, 1 lakh complaints would cost $7.63 on `gpt-5-mini` and $38.16 on `gpt-5`.

### Step 2: Who remembers what the customer said?

```bash
uv run 02_stateless_or_stateful.py --replay
```

| A chat of four messages, 5 times each | Stateless: each message alone | Stateful: the whole chat sent again |
| --- | --- | --- |
| Right totals | 6 of 20 | 10 of 20 |
| "What is the final amount?" (right: Rs 355) | 0, 0, 0, 0, 0 | 400, 400, 310, 400, 400 |
| Tokens the model read, turn 1 and turn 4 | 178 and 182 | 178 and 290 |
| Regular code, the app keeps the total | | 250, 310, 355, 355: all right |

A **stateless** app keeps nothing between two requests. A **stateful** app keeps something, here the conversation so
far, called the **conversation history**. The model is always stateless. The memory lives in your app, and you pay
for it on every call.

### Step 3: One layer fails. Where does it show?

```bash
uv run 03_when_a_layer_fails.py --replay
```

The order database doesn't answer for 4 of the 10 orders. Everything else works.

| 12 requests without an order | Weak design: ask the model anyway | Safe design: no order, no model call |
| --- | --- | --- |
| Paid, right amount | 3 (by luck) | 0 |
| Paid, wrong amount | 9 | 0 |
| Sent to a person | 0 | 12 |
| Blocked by the check, or an error | 0 | 0 |

Rs 40 for Rs 240 of lassis. Regular code raised `DatabaseDown`: loud. The AI guessed: quiet.

## What breaks

Step 3. One layer failed and the weak design paid 9 wrong refunds out of 12, with no error and nothing blocked. A
failure in the context layer showed up as a wrong answer from the model layer. The fix is a few lines in the code
layer: no facts, no model call.

## How to read an AI app's design

| Ask | Because |
| --- | --- |
| Which layer is each part? | You can't find a weak point in a box you can't name |
| How many model calls per request, with how many tokens? | That's the time and the money (step 1) |
| Who keeps the state, and where? | The model doesn't (step 2) |
| What happens when each layer fails, or is slow? | A failure shows up in a later layer, often as a confident answer (step 3) |
| Where does an AI answer turn into an action? | That's where the check belongs (M4) |

> The model is one layer. The time and the cost pile up in it; the failures start around it. Design the code around
> the model as carefully as the prompt.

## Words from this module

| Word | Meaning in one sentence |
| --- | --- |
| Architecture layer | A part of the app with one job (prompt, context, model or code) that you can time, test and change on its own |
| Latency (from M2) | How long the user waits between sending a request and getting the answer |
| Stateless | Keeps nothing between two requests: every request starts from nothing |
| Stateful | Keeps something between requests, such as the conversation so far |
| Conversation history | The earlier messages of a chat, which the app sends to the model again with each new message |
| Reference architecture | A drawing of a typical design for a kind of app, used as a starting point and to review against |

> **The four ideas to keep**
>
> 1. Every AI app has the same four layers: prompt, context, model, and the code around them.
> 2. The time and the money pile up in the model layer. Count the calls and the tokens before you tune anything else.
> 3. The model remembers nothing. State lives in your app, as data, and code does the sums.
> 4. A failure in one layer shows up in another, often as a confident answer. Stop it in the code layer.

## Architecture read (Sat 12 Dec, 16:15)

Your team gets one page: the refund helper, version 2, in the app's chat and in the support inbox. Name the layer of
every part, find the 6 planted weak points, and choose the one you would fix first. The brief is in
[lab/README.md](lab/README.md), the page in [lab/architecture.md](lab/architecture.md). The
[use cases](use-cases.md) describe the jobs.

Next: the [L1 recap and what comes next](../L1-recap-and-whats-next.md). Gate 1 on Wed 16 Dec covers M1 to M5. Then
L2 starts on Sat 19 Dec with M6: chains of calls, routing between models, and what to do when a call fails.
