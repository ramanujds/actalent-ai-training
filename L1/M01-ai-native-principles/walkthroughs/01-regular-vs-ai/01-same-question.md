# Step 1 — Same question, asked 5 times

> [Back to index](README.md) · Previous: [Step 0 — Before you start](00-before-you-start.md) · Next: [Step 2 — Can other code use the answer?](02-use-the-output.md)

| | |
| --- | --- |
| Script | [01_same_question.py](../../examples/01-regular-vs-ai/01_same_question.py) |
| The job | Is this review positive or negative? |
| Time | 10 minutes |

## Goal

See that regular code gives the same answer every time, and that AI code may not.

## Why this matters

Regular code is **deterministic**: same input, same output, every time. If it's wrong, it's wrong in the same way
every time, so you find the bug once and fix it once.

An LLM is **probabilistic**: it writes its answer one word at a time, and at each word it picks from several likely
words. Ask the same question twice, and it can pick differently. Usually the meaning is the same and only the wording
changes. Sometimes the meaning changes too.

## The job

Three reviews, each sent 5 times to both versions:

| Review | Regular code | AI code |
| --- | --- | --- |
| "The pizza was great and arrived hot." | Counts "great" and "hot": 2 good words | Asks the LLM |
| "Not bad at all, I would order again." | Counts "bad": 1 bad word | Asks the LLM |
| "Delivery was late but the food was amazing." | Counts "late" and "amazing": a tie | Asks the LLM |

**Guess first:** for each review, what will the regular code say? Will the AI say the same thing all 5 times?

## The code to look at

The question the AI gets. It even says "Reply with one word":

```python
def question(review):
    return f"Is this review positive or negative? Reply with one word: positive or negative.\nReview: {review}"
```

The AI part of the loop: ask 5 times, and time each answer:

```python
    for _ in range(TIMES):
        ai_answers.append(llm.ask(question(review)).strip())
        ai_ms.append(llm.last_ms)
```

## Run it

```bash
uv run 01_same_question.py --replay      # the recorded run shown below
uv run 01_same_question.py               # live, needs Ollama: your answers will differ
```

## Expected output

```text
STEP 1: Same question, asked 5 times
Model: llama3.1:8b (replay: answers recorded earlier, no model called)

Review: "The pizza was great and arrived hot."
  Regular code: positive | positive | positive | positive | positive
                different answers: 1, time per answer: 0.015 ms
  AI code:      Positive. | Positive. | Positive. | Positive. | Positive.
                different answers: 1, time per answer: 224 ms

Review: "Not bad at all, I would order again."
  Regular code: negative | negative | negative | negative | negative
                different answers: 1, time per answer: 0.004 ms
  AI code:      Positive. | Positive. | Positive. | Positive. | Positive.
                different answers: 1, time per answer: 200 ms

Review: "Delivery was late but the food was amazing."
  Regular code: negative | negative | negative | negative | negative
                different answers: 1, time per answer: 0.003 ms
  AI code:      Positive | Positive. | Positive | Positive. | Neutral
                different answers: 3, time per answer: 161 ms
```

The regular code's times change slightly on every run, because they're measured on your laptop. The AI's times
in replay are the ones recorded on the real model.

## What to notice

| What you see | What it means |
| --- | --- |
| Regular code: "negative" for "Not bad at all", 5 times out of 5 | The rules are predictable, but only as clever as the words we listed. "bad" counts as a bad word |
| AI code: "Positive." for "Not bad at all" | The AI understands the phrase, which the rules can't |
| AI code: "Positive", "Positive.", "Neutral" for the same review | The same question, three different answers. "Neutral" isn't even one of the two words we allowed |
| 0.003 ms against 161 ms | Each AI answer takes thousands of times longer. With a hosted model, each one also costs money |

> Regular code is predictable but rigid. AI code is flexible but not predictable. Neither is simply better.

## Try this

```bash
uv run 01_same_question.py --replay --temperature 0
```

**Temperature** is a setting for how adventurous the model is when it picks each word. At 0 it always picks the most
likely word. In the recorded run, all 15 AI answers become `Positive.`:

```text
Review: "Delivery was late but the food was amazing."
  ...
  AI code:      Positive. | Positive. | Positive. | Positive. | Positive.
                different answers: 1, time per answer: 195 ms
```

Steadier, yes. But steady is not the same as right, and a different model can still give a different steady answer.
We come back to temperature in M3.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| The first live review takes 10 seconds or more | Ollama loads the model into memory on the first call | Normal. Run it again and it's fast |
| Your live answers differ from this page | That's the point of this step | Compare them with your neighbour's |
| `No recorded answer for this question` | Replay only has the default and `--temperature 0` runs | Use one of those, or run live |

## Check your understanding

1. The regular code is wrong about "Not bad at all". Why is that easier to deal with than the AI's "Neutral"?

   <details><summary>Answer</summary>

   The regular code is wrong the same way every time, so one test finds it and one fix ends it. The AI's mistake
   shows up only sometimes, so a single test run may never see it.

   </details>

2. Your test expects `positive` and the AI says `Positive.`. Is that a bug?

   <details><summary>Answer</summary>

   The meaning is right, the text is different. Whether it counts as a bug depends on what the code that reads the
   answer expects. Step 3 shows what a normal unit test makes of it.

   </details>

Next: **[Step 2 — Can other code use the answer?](02-use-the-output.md)**.
