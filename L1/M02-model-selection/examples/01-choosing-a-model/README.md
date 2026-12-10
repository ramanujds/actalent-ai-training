# Example 01: Choosing a model

| | |
| --- | --- |
| Module | M2 Foundation models and model selection |
| Session | Thu 10 Dec 2026 (Session 2) |
| Time to run | About 1 minute in replay mode, about 3 minutes live |
| Step-by-step guide | [walkthroughs/01-choosing-a-model](../../walkthroughs/01-choosing-a-model/README.md) |

## The idea

Before you pick a model, you need to know four things about it: what it **can't** do, what each call **costs**, how
much text it can **read**, and how well it does **your** job. Each step measures one of them, with regular code
alongside as the baseline.

| File | What it is |
| --- | --- |
| [rules.py](rules.py) | The regular code: a bill total, a policy lookup, a log search and the M1 review rules |
| [llm.py](llm.py) | The AI code: `ask(question)`, as in M1, now also counting tokens and choosing a model per call |
| [prices.py](prices.py) | Hosted model prices per million tokens, with the date they were checked |
| `01_...` to `05_...` | One script per question. Each runs regular code and AI code side by side |
| `recordings/` | Answers recorded on real models, used by `--replay` |

## How to run

Do the one-time setup in the [repo README](../../../../README.md) first.

```bash
cd L1/M02-model-selection/examples/01-choosing-a-model

uv run 01_what_it_cant_do.py --replay      # replay: answers recorded on real models, no model needed
uv run 01_what_it_cant_do.py               # live: needs Ollama with llama3.1:8b
```

Add `--replay` to any command below to run it without a model. Step 5 live also needs `llama3.2:1b` and
`llama3:8b` (`ollama pull llama3.2:1b`, about 1.3 GB).

| Step | Command | The question it answers |
| --- | --- | --- |
| 1 | `uv run 01_what_it_cant_do.py` | What can't a model do, however good it is? |
| 2 | `uv run 02_give_it_the_facts.py` | How do we give it facts it doesn't have? |
| 3 | `uv run 03_tokens_and_cost.py` | What does each call cost? |
| 4 | `uv run 04_context_window.py` | How much text can it actually read? |
| 5 | `uv run 05_pick_a_model.py` | Which model should we use for this job? |

## What you should see

These are the recorded results. Live runs will differ a little.

**Step 1: What a model can't do**

```text
  Regular code: Rs 1720
  AI run 1:     Rs 2599  (WRONG, the AI wrote 3 tokens)
  AI run 2:     Rs 1149  (WRONG, the AI wrote 3 tokens)
  AI run 3:     Rs 16236  (WRONG, the AI wrote 3 tokens)
  AI run 4:     Rs 1720  (right, the AI wrote 115 tokens)
  AI run 5:     Rs 15941  (WRONG, the AI wrote 3 tokens)
  AI right: 1 out of 5
```

The model doesn't calculate. It writes a number that looks plausible. Asked about "our refund policy", it made up a
30-minute rule in all three runs.

**Step 2: Give the model the facts**

```text
AI code, without our policy
  Answers that match our policy: 0 out of 3
AI code, with our policy in the question
  Answers that match our policy: 3 out of 3
```

Same model, same question. The only change is the policy text pasted into the question.

**Step 3: Tokens and cost**

```text
Cost of 1 lakh (100,000) calls, in US dollars
  Job                                 gpt-5-nano  gpt-5-mini       gpt-5
  Review, one-word answer                  $0.27       $1.35       $6.75
  Review, answer with a reason             $1.87       $9.32      $46.62
  Bill total, showing the working         $12.68      $63.38     $316.88
```

The same review costs about 7 times more when the model explains itself, and the biggest model costs 25 times the
smallest.

**Step 4: The context window**

```text
AI code, with Ollama's default window
  AI run 1: '50400'  (WRONG)
  Tokens the model actually read: 2,050
AI code, with a 16,384-token window
  AI run 1: 'Order 50006'  (right)
  Tokens the model actually read: 7,737
```

**Step 5: Pick a model on evidence**

```text
  Model           Download   Right answers   Time per answer   Result
  Regular code           -     6 out of 10          0.007 ms
  llama3.2:1b       1.3 GB    24 out of 30             45 ms   FAIL
  llama3:8b         4.7 GB    24 out of 30            109 ms   FAIL
  llama3.1:8b       4.9 GB    27 out of 30            171 ms   PASS
```

## What breaks

Step 4 is the "what breaks" step. llama3.1 can read about 128,000 tokens, but Ollama runs it with a window of 4,096
tokens unless you ask for more (`ollama ps` shows the window in its CONTEXT column). The 400-order log is 7,737 tokens.
It didn't fit, so Ollama cut it down to the last 2,050 tokens, **without any error**. The problem is near the top, so
it was cut off. The model answered "50400", the last order in the log, because that's the part it could see.

Hosted APIs usually refuse a request that is too long, with an error. A local setup may cut it silently. Either way,
check how many tokens the model really read: here, 2,050 out of 7,737.

## Try this

| Try | What you learn |
| --- | --- |
| Step 4 with `BIG_WINDOW = 8_192`, then `4_096` | 8,192 is just enough: all 7,737 tokens fit. 4,096 is Ollama's default, so you're back to 2,050 tokens read and a wrong answer |
| Step 1 with "Show your working step by step." instead of "Reply with the number only." | In a test run, 5 right out of 5, but at about 250-300 output tokens each instead of 3 |
| Step 5 with your own model added to `MODELS` (`ollama pull` it first) | Every new model is one line and one run away |
| Step 3 with the prices on the provider's page today | Prices change. The way you calculate the cost doesn't |

To save new answers for replay, add `--record` to a live run.
