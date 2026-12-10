# M2 Foundation models and model selection

| | |
| --- | --- |
| Session 2 | Thu 10 Dec 2026, 08:30-11:30 IST: the five steps below |
| Session 3 (start) | Fri 11 Dec 2026, 08:30-09:30 IST: the [model selection exercise](lab/README.md) |
| You need | Nothing in class. To run the code yourself, see [the setup](../../README.md) |

## What this module is about

In M1 we used one model and saw how AI code behaves differently from regular code. Now the question is: **which
model?** There are hundreds, from small ones that run on a laptop to large ones you can only rent by the call.

A **foundation model** is a large, general-purpose LLM trained on a huge amount of text, which you then use for many
different jobs. Picking one is like picking a database or a cloud instance size: you compare options on evidence,
for your own job, before you commit.

In this module we measure the four things that decide the choice, using regular code as the baseline:
[examples/01-choosing-a-model](examples/01-choosing-a-model/).

> **Session notes:** [day 1](session-notes/day-1-models-tokens-and-cost.md) and
> [day 2](session-notes/day-2-selection-exercise.md) are the notes shown in class, with a quiz for each topic.
>
> **Step-by-step guide:** [walkthroughs/01-choosing-a-model](walkthroughs/01-choosing-a-model/README.md) explains
> each step in plain words, with the command to run and the output to expect.

## Two kinds of model

| | Hosted model | Open-weight model |
| --- | --- | --- |
| What it means | It runs on the provider's servers. You call it over an API | You download the model file and run it yourself |
| Examples | gpt-5-nano, gpt-5-mini, gpt-5 (OpenAI) | llama3.2:1b, llama3.1:8b (Meta), run with Ollama |
| You pay | Per token, every call | For the hardware and electricity |
| Your data | Leaves your network, under the provider's terms | Stays on your machines |
| Who changes it | The provider can update or retire it | Only you, when you choose |
| Getting started | An API key | A download: 1.3 GB to 5 GB here, far more for the largest models |

Neither is always better. A bank may keep customer chats on its own servers. A startup may rent the best hosted
model rather than buy hardware.

## The five steps

| Step | Question | What the run showed |
| --- | --- | --- |
| 1 | **What can't a model do?** | Bill total right 1 time out of 5. It made up a refund policy 3 times out of 3 |
| 2 | **How do we give it facts?** | Policy pasted into the question: 0 out of 3 answers matched our policy without it, 3 out of 3 with it |
| 3 | **What does a call cost?** | A one-word answer is 2 tokens out, an answer with a reason is 42. The biggest model costs 25 times the smallest |
| 4 | **How much can it read?** | Ollama's default window read 2,050 of 7,737 tokens and gave a wrong answer. A bigger window got it right |
| 5 | **Which model for this job?** | On 30 review answers: 1.3 GB model 24, 4.7 GB model 24, 4.9 GB model 27 (the only PASS) |

### Step 1: What can't a model do?

```bash
uv run 01_what_it_cant_do.py --replay
```

| Job | Regular code | AI code (5 runs) |
| --- | --- | --- |
| Add up an 8-item bill | Rs 1720, every time | Rs 2599, 1149, 16236, **1720**, 15941 |
| "My food arrived 40 minutes late. Can I get my money back?" | Our rule: no money back, a Rs 50 coupon | A "30-minute refund rule" we never wrote |

An LLM predicts text. It doesn't calculate, and it only knows what it was trained on plus what's in the question.
For exact arithmetic and for your own data, use regular code or give the model the facts.

### Step 2: How do we give it facts?

```bash
uv run 02_give_it_the_facts.py --replay
```

| The same question | Answers that match our policy |
| --- | --- |
| Without our policy | 0 out of 3 |
| With our policy pasted into the question | 3 out of 3 |

When a model gives wrong answers, there are three ways to improve it. Try them in this order:

| The model needs... | Use | Effort | Undo |
| --- | --- | --- | --- |
| Clearer instructions | **Prompting**: rewrite the question (M3) | Minutes | Easy |
| Facts it hasn't seen: your policy, your orders, today's news | **Retrieval**: find the right text and put it in the question (L2) | Days | Easy |
| A style or skill that instructions and facts can't give it | **Fine-tuning**: train the model further on your own examples (L3) | Weeks, and data | Hard: it ties you to that model |

### Step 3: What does a call cost?

```bash
uv run 03_tokens_and_cost.py --replay
```

A **token** is a piece of a word: "biryani" may be two or three tokens. Models read and write tokens, and hosted
models charge for both. Writing costs about 8 times more than reading.

| Job (average of 3 calls) | Tokens in | Tokens out | 1 lakh calls on gpt-5-nano | on gpt-5 |
| --- | --- | --- | --- | --- |
| Review, one-word answer | 38 | 2 | $0.27 | $6.75 |
| Review, answer with a reason | 37 | 42 | $1.87 | $46.62 |
| Bill total, showing the working | 127 | 301 | $12.68 | $316.88 |

```text
cost per day = calls per day x (tokens in x price in + tokens out x price out) / 1,000,000
```

Prices are in [prices.py](examples/01-choosing-a-model/prices.py), checked on 10 Dec 2026. Confirm them on the
provider's page before you quote them.

### Step 4: How much can it read?

```bash
uv run 04_context_window.py --replay
```

The **context window** is the most text a model can read in one call, counted in tokens: your question, any facts you
add, and its answer.

| Find the problem in a 400-order log | Tokens read | Answer |
| --- | --- | --- |
| Regular code: search every line | all of it | Order 50006 |
| AI, Ollama's default window (4,096) | 2,050 of 7,737 | "50400" (wrong) |
| AI, a 16,384-token window | 7,737 of 7,737 | "Order 50006" |

The log was cut down **without any error**. This is why retrieval (step 2) sends the few paragraphs that matter, not
the whole manual.

### Step 5: Which model for this job?

```bash
uv run 05_pick_a_model.py --replay
```

| Model | Download | Right answers | Time per answer | Result (pass mark 90%) |
| --- | --- | --- | --- | --- |
| Regular code | - | 6 out of 10 | 0.007 ms | - |
| llama3.2:1b | 1.3 GB | 24 out of 30 | 45 ms | FAIL |
| llama3:8b | 4.7 GB | 24 out of 30 | 109 ms | FAIL |
| llama3.1:8b | 4.9 GB | 27 out of 30 | 171 ms | PASS |

**Latency** is the time you wait for an answer. Here the smallest model is almost 4 times faster than the one that
passes. Whether that matters depends on the job: a customer waiting in a chat, or a report that runs overnight.

## How to choose a model

| Ask | Measure it with | Step |
| --- | --- | --- |
| Can it do the job? | A score on your own questions, against a pass mark | 1, 5 |
| Does it know what it needs to know? | Answers with and without your facts | 2 |
| What will it cost? | Tokens per call x calls per day x price | 3 |
| Will my input fit? | Tokens the model actually read | 4 |
| Is it fast enough? | Time per answer | 5 |
| What if it's wrong? | What one mistake costs, and the rule in code that limits it (M1) | 1, M1 step 4 |

Some choices are easy to undo, and some aren't. Keep the expensive ones for later, when you have evidence.

| Easy to undo | Hard to undo |
| --- | --- |
| The model name in one setting, like `MODELS` in step 5 | A fine-tuned model: it only exists for that one base model |
| Prompts kept in files, with a score to re-check them | Code that uses one provider's special features everywhere |
| One small helper, like `llm.py`, that every call goes through | Customer data sent to a provider: you can't take it back |
| Trying a hosted model first, then moving to open-weight | Stored results that only one model can read (you'll meet these in L2) |

## Words from this module

| Word | Meaning in one sentence |
| --- | --- |
| Foundation model | A large, general-purpose LLM that you use for many different jobs |
| Hosted / open-weight model | Rented by the call from a provider / downloaded and run on your own machines |
| Token | A piece of a word: the unit models read, write and charge for |
| Context window | The most tokens a model can read in one call, including its answer |
| Latency | How long you wait for an answer |
| Retrieval | Finding the right facts and putting them in the question, so the model can use them |

You'll also hear **fine-tuning**: training a model further on your own examples. You only need to know when *not* to
reach for it yet. L3 covers it.

> **The four ideas to keep**
>
> 1. A model predicts text. It can't calculate reliably, and it doesn't know your data unless you give it the facts.
> 2. You pay per token, in and out. Estimate the cost per day before you choose.
> 3. Check the context window you actually get, not the one on the model card. Text that doesn't fit can be cut
>    off without any error.
> 4. Choose on a score from your own job, and keep the choice easy to undo.

## Model selection exercise (Fri 11 Dec)

Your team picks a model for three jobs and defends the choice on cost, latency and risk. The brief and the sheet to
fill in are in [lab/README.md](lab/README.md). The [use cases](use-cases.md) describe the three jobs.

Next: M3 Prompt engineering: how to turn a prompt that works once into one that works every time.
