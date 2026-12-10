# Model selection exercise

| | |
| --- | --- |
| Module | M2 Foundation models and model selection |
| Session | Fri 11 Dec 2026, 08:30-09:30 IST |
| Team | 3 or 4 people |
| Time box | 30 minutes to fill the sheet, then 3 minutes per team to present |
| You hand in | One filled [selection sheet](template.md) per team |

## Objective

Choose a model, or no model, for three jobs, and defend each choice with **a cost per day, a latency and a risk**.

**You're done when** every row of your sheet has a number for cost per day, and a rule in code (or a person) for the
biggest risk.

## Starting point

- The three jobs: [UC-2-3, UC-2-4 and UC-2-5](../use-cases.md). Each one gives the calls per day and the tokens per
  call.
- The numbers from Thursday's runs, in the module [README](../README.md).
- The menu of models below.

| Model | Kind | Right answers on our 30 review tests | Time per answer | Price per 1 million tokens (in / out) |
| --- | --- | --- | --- | --- |
| Regular code | - | 6 out of 10 | 0.007 ms | free |
| llama3.2:1b | Open-weight, 1.3 GB | 24 out of 30 | 45 ms on a laptop | your own hardware |
| llama3.1:8b | Open-weight, 4.9 GB | 27 out of 30 | 171 ms on a laptop | your own hardware |
| gpt-5-nano | Hosted | not measured yet | not measured yet | $0.05 / $0.40 |
| gpt-5-mini | Hosted | not measured yet | not measured yet | $0.25 / $2.00 |
| gpt-5 | Hosted | not measured yet | not measured yet | $1.25 / $10.00 |

Hosted prices were checked on 10 Dec 2026 ([prices.py](../examples/01-choosing-a-model/prices.py)).

## Steps

1. **Read the three jobs.** For each one, write down who waits for the answer, and what one mistake costs.
2. **Ask "does this need an LLM at all?"** If regular code can do the job, or part of it, say so.
3. **Ask "does the model need facts it doesn't have?"** If yes, write what you'd put in the question (step 2).
4. **Ask "hosted or open-weight?"** Check what the data rules allow before you look at scores.
5. **Pick a model from the menu.** If its score isn't measured yet, say what you'd measure before you go live.
6. **Work out the cost per day.** Use the tokens from the use case:

   ```text
   cost per day = calls per day x (tokens in x price in + tokens out x price out) / 1,000,000
   ```

   Or let `prices.py` do the arithmetic. From the example folder:

   ```bash
   uv run python -c "from prices import cost; print(round(cost(40, 2, 'gpt-5-nano', 200_000), 2))"
   ```

   That prints `0.56`: 2 lakh one-word review labels a day on gpt-5-nano cost about 56 cents.

7. **Name the biggest risk and its control.** The control is a rule in code or a person, as in M1 step 4. "Use a
   better prompt" is not a control.
8. **Mark the choice easy or hard to undo**, and write one sentence that defends it.

## Evidence to submit

- The filled [selection sheet](template.md): one row per job, with a cost per day in dollars for each.
- A 3-minute readout: your three choices, and the one you're least sure about.

## Stretch goal

The price of the model you chose for UC-2-5 doubles overnight. What do you do, and how long does it take? Which of
your three choices would be hardest to change, and why?
