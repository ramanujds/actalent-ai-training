# Step 5: Temperature

> [Back to index](README.md) · Previous: [Step 4](04-few-shot.md) · Next: [Step 6: Recap](06-recap.md)

| | |
| --- | --- |
| Script | [05_temperature.py](../../examples/01-repeatable-prompts/05_temperature.py) |
| The job | The refund, and a second job: writing an apology |
| Time | 15 minutes |

## Goal

Learn what temperature does, and see that steady answers are not the same as right answers.

## Why this matters

When a model writes, it picks each next word from a list of likely ones. **Temperature** is a setting for how
adventurous that pick is. At **0** it always takes the likeliest word, so the same question gets the same answer. At a
higher value it sometimes takes a less likely word, and the answers vary.

Many people reach for temperature 0 to "make the AI reliable". It does make it **steady**. This step shows why steady
is not enough.

## The job

Three small tests:

| Test | What changes | What we look at |
| --- | --- | --- |
| A. The refund job | Temperature 0, default (0.8) and 1.5 | Right answers, and how many different answers one complaint gets in 10 runs |
| B. Writing an apology | Temperature 0 and 1.0 | How many different sentences in 5 runs |
| C. The refund job at temperature 0 | Three models | Right answers, and whether each complaint gets the same answer every time |

**Guess first:** for the refund, will temperature 0 score higher than the default?

## The code to look at

The temperature is one option on the call, so a script can compare several in one run:

```python
for label, temperature in [("0 (the least)", 0), ("default (0.8)", None), ("1.5 (a lot)", 1.5)]:
    options = {} if temperature is None else {"temperature": temperature}
    counts = score(PROMPT, **options)
```

Part C passes `model=` as well, so one run tests three models with the same prompt.

## Run it

```bash
uv run 05_temperature.py --replay
uv run 05_temperature.py            # live needs llama3.1:8b, llama3:8b and llama3.2:1b
```

## Expected output

```text
A. The refund job (10 complaints x 5 runs), at three temperatures
  Temperature           Right answers     Different answers when we ask one complaint 10 times
  0 (the least)          50 of 50       1
  default (0.8)          50 of 50       1
  1.5 (a lot)            48 of 50       2

B. A job where we want variety: 'Write one sentence apologising to a customer whose food arrived 40 minutes late.'
  Temperature 0: 1 different sentence in 5 runs.
  Temperature 1.0: 5 different sentences in 5 runs.

C. The refund prompt at temperature 0, on three models (10 complaints x 3 runs)
  Model           Right answers     Complaints answered the same way all 3 times
  llama3.1:8b      30 of 30       10 of 10
  llama3:8b        27 of 30       10 of 10
  llama3.2:1b       3 of 30       10 of 10
```

## What to notice

| What you see | What it means |
| --- | --- |
| A: 50, 50 and 48 | For this job, temperature made little difference to the score. The prompt was already doing the work |
| A: 1 different answer at 0 | Exactly the same text every time |
| B: 1 sentence at 0, 5 at 1.0 | For writing, variety is what you want, so a higher temperature fits |
| C: 10 of 10 steady on every model | Temperature 0 made all three steady |
| C: 3 of 30 right for llama3.2:1b | Steady and wrong. The same wrong answer every time |

A prompt that scored 30 of 30 on one model scored 27 on a second and 3 on a third. The prompt belongs to the model:
**score it again whenever the model changes**. This is the M1 model swap again, and the reason M2 says to keep model
choices easy to undo.

> Use a low temperature for jobs with one right answer. It makes answers steady. Only a score tells you they are right.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| Part C stops with "model not found" | You haven't pulled `llama3:8b` or `llama3.2:1b` | `ollama pull llama3:8b` and `ollama pull llama3.2:1b`, or use `--replay` |
| Temperature 0 isn't identical every time on your machine | Some hosted models are not fully steady at 0 | Normal. Treat 0 as "almost the same", and still score |

## Check your understanding

1. Your prompt gives the same wrong answer on every run at temperature 0. Is that better or worse than random wrong
   answers?

   <details><summary>Answer</summary>

   Neither. It is easier to find, because you can repeat it. It is also easier to miss if you test once, because
   every run looks fine. That is why we score on the right answers, not on steadiness.

   </details>

2. When would you choose a higher temperature?

   <details><summary>Answer</summary>

   When variety is the point: writing messages, brainstorming names, generating test data. Not for jobs with one
   right answer.

   </details>

Next: **[Step 6: Recap](06-recap.md)**.
