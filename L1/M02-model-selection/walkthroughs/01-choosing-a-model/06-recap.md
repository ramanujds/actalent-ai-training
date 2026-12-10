# Step 6 — Recap

> [Back to index](README.md) · Previous: [Step 5 — Pick a model](05-pick-a-model.md)

## The five steps on one page

| Step | Question | What the run showed |
| --- | --- | --- |
| 1 | What can't a model do? | Bill total right 1 time out of 5. A made-up refund policy 3 times out of 3 |
| 2 | How do we give it facts? | Policy in the question: from 0 out of 3 answers matching our policy to 3 out of 3 |
| 3 | What does a call cost? | A reason costs 7 times a one-word answer. gpt-5 costs 25 times gpt-5-nano |
| 4 | How much can it read? | Default window: 2,050 of 7,737 tokens read, a wrong answer, no error |
| 5 | Which model for this job? | 1.3 GB and 4.7 GB models tied at 24 out of 30. Only the 4.9 GB model passed |

> **The four ideas to keep**
>
> 1. A model predicts text. It can't calculate reliably, and it doesn't know your data unless you give it the facts.
> 2. You pay per token, in and out. Estimate the cost per day before you choose.
> 3. Check the context window you actually get, not the one on the model card. Text that doesn't fit can be cut
>    off without any error.
> 4. Choose on a score from your own job, and keep the choice easy to undo.

## How to choose a model

| Ask | Measure it with | Step |
| --- | --- | --- |
| Can it do the job? | A score on your own questions, against a pass mark | 1, 5 |
| Does it know what it needs to know? | Answers with and without your facts | 2 |
| What will it cost? | Tokens per call x calls per day x price | 3 |
| Will my input fit? | Tokens the model actually read | 4 |
| Is it fast enough? | Time per answer, and whether anyone is waiting | 5 |
| What if it's wrong? | What one mistake costs, and the rule in code that limits it | M1 step 4 |

## Easy to undo, hard to undo

| Easy to undo | Hard to undo |
| --- | --- |
| The model name in one setting, like `MODELS` in step 5 | A fine-tuned model: it only exists for one base model |
| Prompts kept in files, with a score to re-check them | Code that uses one provider's special features everywhere |
| One small helper, like `llm.py`, that every call goes through | Customer data sent to a provider: you can't take it back |
| Trying a hosted model first, then moving to open-weight | Stored results that only one model can read (you'll meet these in L2) |

## Quick reference

| Idea | Where you saw it | Where it lives |
| --- | --- | --- |
| Hard limits: arithmetic, your own data | Step 1 | [01_what_it_cant_do.py](../../examples/01-choosing-a-model/01_what_it_cant_do.py) |
| Giving the model facts (the idea behind retrieval) | Step 2 | `question_with_policy()` in [02_give_it_the_facts.py](../../examples/01-choosing-a-model/02_give_it_the_facts.py) |
| Tokens in and out | Step 3 | `llm.last_tokens_in`, `llm.last_tokens_out` in [llm.py](../../examples/01-choosing-a-model/llm.py) |
| Cost per call and per day | Step 3 | `cost()` in [prices.py](../../examples/01-choosing-a-model/prices.py) |
| Context window | Step 4 | `ask(question, context_window=...)`, and `ollama ps` |
| Score, latency and size per model | Step 5 | `MODELS` in [05_pick_a_model.py](../../examples/01-choosing-a-model/05_pick_a_model.py) |

## Words from this module

| Word | Meaning in one sentence |
| --- | --- |
| Foundation model | A large, general-purpose LLM that you use for many different jobs |
| Hosted / open-weight model | Rented by the call from a provider / downloaded and run on your own machines |
| Token | A piece of a word: the unit models read, write and charge for |
| Context window | The most tokens a model can read in one call, including its answer |
| Latency | How long you wait for an answer |
| Retrieval | Finding the right facts and putting them in the question |

## Discussion questions

1. Think of a feature in your current project. Would it need a hosted or an open-weight model? What decides it?
2. Step 3 showed that a reason costs 7 times a one-word answer. When is the reason worth paying for?
3. Step 4's failure gave no error. Where else in software have you seen a failure that looks like success?
4. Step 5 had one model pass. What would you do if none of them had?

## Things to try

Ordered from quickest to most involved. Questions you change need a live model, because replay only has the
recorded ones.

| # | Try this | What you'll learn |
| --- | --- | --- |
| 1 | Run every step live and compare with this guide | Which numbers move from run to run, and which don't |
| 2 | Step 3: work out the cost per day for 2 lakh reviews with a reason, on each model | The formula, by hand, before Friday's exercise |
| 3 | Step 4: set `BIG_WINDOW = 8_192`, then `4_096` | 8,192 is just enough for this log. 4,096 is Ollama's default, so the answer goes wrong again |
| 4 | Step 1: change "Reply with the number only." to "Show your working step by step." | More right answers, about 100 times the output tokens |
| 5 | Step 5: `ollama pull` another small model and add it to `MODELS` | Every new candidate is one line and one run |
| 6 | Read the [selection exercise](../../lab/README.md) and fill the first column for UC-2-3 | Getting ready for Friday |

## What's next

Friday starts with the [model selection exercise](../../lab/README.md): your team picks a model for three jobs and
defends it on cost, latency and risk. Then M3, prompt engineering: how to turn a prompt that works once into one that
works every time.

[Back to the index](README.md) · [Module README](../../README.md)
