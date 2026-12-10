# Step 5 — Pick a model

> [Back to index](README.md) · Previous: [Step 4 — The context window](04-context-window.md) · Next: [Step 6 — Recap](06-recap.md)

| | |
| --- | --- |
| Script | [05_pick_a_model.py](../../examples/01-choosing-a-model/05_pick_a_model.py) |
| The job | Label 10 reviews with known answers, 3 times each, on three models |
| Time | 10 minutes |

## Goal

Choose a model on evidence from your own job: score, speed and size side by side.

## Why this matters

It's tempting to pick the most famous model, or the biggest one you can afford. But a model that is best on public
benchmarks may be no better at *your* job, and every step up in size costs speed and money.

So we run the same test on every candidate. It's the M1 step 5 test: 10 reviews with answers a person agreed on, 3
runs each, and a 90% pass mark. Then we add the two numbers that M2 is about: how long each answer takes
(**latency**), and how big the model is.

## The job

| Model | Kind | Download |
| --- | --- | --- |
| Regular code | The M1 word-counting rules | - |
| llama3.2:1b | Open-weight, small | 1.3 GB |
| llama3:8b | Open-weight, medium, older | 4.7 GB |
| llama3.1:8b | Open-weight, medium, newer | 4.9 GB |

**Guess first:** will the small model be far behind the two bigger ones?

## The code to look at

The models to compare are one dictionary. Adding a model is one line:

```python
MODELS = {
    "llama3.2:1b": "1.3 GB",
    "llama3:8b": "4.7 GB",
    "llama3.1:8b": "4.9 GB",
}
```

Each model gets a warm-up call first, so the time it takes to load the model isn't counted. Then every review is
asked 3 times:

```python
results = []
for model in MODELS:
    llm.ask("Reply with the word OK.", model=model)  # warm-up, so loading the model isn't timed
    right, total_ms = 0, 0
    for review, expected in REVIEWS:
        for _ in range(RUNS):
            right += clean(llm.ask(question(review), model=model)) == expected
            total_ms += llm.last_ms
    results.append((model, right, total_ms // (len(REVIEWS) * RUNS)))
```

## Run it

```bash
uv run 05_pick_a_model.py --replay      # the recorded run shown below
uv run 05_pick_a_model.py               # live, needs all three models in Ollama
```

## Expected output

```text
STEP 5: Pick a model on evidence
Model: llama3.1:8b (replay: answers recorded earlier, no model called)

10 reviews x 3 runs on each model. Pass mark: 90%

  Model           Download   Right answers   Time per answer   Result
  Regular code           -     6 out of 10          0.007 ms
  llama3.2:1b       1.3 GB    24 out of 30             45 ms   FAIL
  llama3:8b         4.7 GB    24 out of 30            109 ms   FAIL
  llama3.1:8b       4.9 GB    27 out of 30            171 ms   PASS
```

The regular code's time changes slightly on every run, because it's measured on your laptop.

## What to notice

| What you see | What it means |
| --- | --- |
| llama3.2:1b and llama3:8b both 24 out of 30 | A model almost 4 times smaller did just as well. Size alone doesn't predict the score |
| llama3.2:1b at 45 ms, llama3.1:8b at 171 ms | The small model is almost 4 times faster. That matters when a person is waiting |
| Only llama3.1:8b reaches 90% | For this job and this pass mark, it's the only choice so far |
| Same score, different mistakes | In the recordings, llama3:8b got the same two reviews wrong every time. llama3.2:1b's mistakes moved from run to run |
| Switching models is one line in `MODELS` | Keep this choice easy to undo, and re-run the test on every new model |

> Choose a model on a score from your own job, then weigh speed, size and cost. The best model on a leaderboard
> isn't automatically the best model for you.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| `model 'llama3.2:1b' not found` | It isn't downloaded | `ollama pull llama3.2:1b`, or use `--replay` |
| Live scores differ from this page | Answers vary from run to run | Normal. Look at the ranking and the times, not the exact numbers |
| You want to try a hosted model | It needs an API key | Set `LLM_PROVIDER=openai` and `OPENAI_API_KEY`, and put the model names in `MODELS` |

## Check your understanding

1. You need to label 2 lakh reviews a day and nobody waits for the labels. Is llama3.1:8b too slow?

   <details><summary>Answer</summary>

   No. At 171 ms per answer, even one laptop gets through 2 lakh reviews in about 9.5 hours. Speed matters much more
   when a person is waiting for each answer.

   </details>

2. Why does it matter that the small model's mistakes moved from run to run?

   <details><summary>Answer</summary>

   You can't fix a mistake that keeps moving by changing a few test reviews or the prompt for them. Consistent
   mistakes point at something you can work on. And with random mistakes, the same score can come out differently
   tomorrow.

   </details>

Next: **[Step 6 — Recap](06-recap.md)**.
