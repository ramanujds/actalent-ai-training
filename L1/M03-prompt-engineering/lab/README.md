# Prompt lab

| | |
| --- | --- |
| Module | M3 Prompt engineering |
| Session | Sat 12 Dec 2026, 09:00-10:00 IST |
| Who | On your own, or in pairs |
| Time box | 45 minutes to work, then 10 minutes of readouts |
| You hand in | Your final `prompt.txt`, your `scores.log` and the filled [change log](template.md) |

## Objective

Raise the refund prompt's pass rate from about 50% to **at least 90%** (45 of 50 answers right), and prove it with a
score for every change you made.

**You're done when** two separate runs of your final prompt both score 90% or more, and your change log says which
changes were cures and which were placebos.

## Starting point

The [starter](starter/) is a small project:

| File | What it is |
| --- | --- |
| `prompt.txt` | The prompt you improve. `{message}` and `{order_total}` are filled in for each complaint |
| `system.txt` | Optional. If you create it, its text is sent as a system message |
| `cases.py` | The 10 complaints, each with the refund we know is right |
| `score.py` | Asks every complaint 5 times and prints the pass rate. Adds a line to `scores.log` |
| `llm.py` | The helper from the example: no need to open it |

Set up once:

```bash
cd L1/M03-prompt-engineering/lab/starter
uv sync
uv run score.py --replay      # the starting score, recorded earlier: no model needed
```

For your own changes you need a live model, because replay only has the answers for the starting prompt:

```bash
uv run score.py               # needs Ollama with llama3.1:8b
```

A run takes about 30 seconds to 1 minute.

## Steps

1. **Score the starting prompt.** Run `uv run score.py`. Write the score in the first row of your change log.
2. **Read the wrong answers.** Look at the `AI said` column. For each complaint that fails, ask: what does the AI do,
   and what doesn't it know?
3. **Write down a guess.** One sentence: "The AI refunds ___ because it doesn't know ___."
4. **Change one thing** in `prompt.txt`. Run the score. Write the change, the score and your verdict (cure, placebo or
   worse) in the log.
5. **Keep or undo.** Keep a change only if the pass rate goes up. Undo it if it doesn't.
6. **Repeat steps 2 to 5** until you reach 90%. Expect four to six changes.
7. **Try examples.** If you haven't used examples yet, add varied ones (see step 4 of the walkthrough). Don't copy the
   test complaints into the prompt.
   **Try a system message.** Move your rules into a new `system.txt`, keep the complaint in `prompt.txt`, and compare the
   scores. Log the result either way.
8. **Check it holds.** Run the final prompt twice more. Both runs must be 90% or more.
9. **Add two complaints of your own** to the end of `cases.py`, with the refund you think is right, and score again.

## Rules of the lab

- Change **one thing at a time**. If you change three things and the score goes up, you don't know which one worked.
- Don't edit `cases.py` to make a failing complaint easier. You may only **add** complaints.
- Don't put the test complaints, or their answers, into your prompt.
- Everything you try goes in the log, including the changes that didn't help.

## Evidence to submit

- Your final `prompt.txt` (and `system.txt` if you made one).
- `scores.log`: one line per run, written for you by `score.py`.
- The [change log](template.md): what you changed, why, the score, and your verdict.
- A 2-minute readout: your best change, your biggest placebo, and one thing you would test next.

## Stretch goal

Run your final prompt on another model, and say what happens:

```bash
ollama pull llama3.2:1b
uv run score.py --model llama3.2:1b
uv run score.py --model llama3:8b
```

Or bring a prompt from your own work, write 5 test inputs with known right answers, and score it the same way.
