# Example 01: Repeatable prompts

| | |
| --- | --- |
| Module | M3 Prompt engineering |
| Session | Fri 11 Dec 2026 (Session 3) |
| Time to run | About 1 minute per step in replay mode, about 1 to 4 minutes per step live |
| Step-by-step guide | [walkthroughs/01-repeatable-prompts](../../walkthroughs/01-repeatable-prompts/README.md) |

## The idea

A prompt that works once is not a spec. In each step we take the same job, a refund suggestion read from a
complaint, change the prompt one way, and **score it**: 10 complaints, each asked 5 times, counting how many of the
50 answers are exactly right. Regular code is the baseline.

| File | What it is |
| --- | --- |
| [rules.py](rules.py) | The regular code: fixed rules that suggest a refund |
| [refund.py](refund.py) | The job: the 10 complaints with their right refunds, the parts of a prompt, and the scoring |
| [llm.py](llm.py) | The AI code: `ask(question)`, now also with `system=`, `temperature=` and `max_tokens=` |
| `01_...` to `05_...` | One script per question. Each runs the AI with the regular code alongside |
| `recordings/` | Answers recorded on real models, used by `--replay` |

## How to run

Do the one-time setup in the [repo README](../../../../README.md) first.

```bash
cd L1/M03-prompt-engineering/examples/01-repeatable-prompts

uv run 01_works_once.py --replay      # replay: answers recorded on real models, no model needed
uv run 01_works_once.py               # live: needs Ollama with llama3.1:8b
```

Add `--replay` to any command below to run it without a model. Step 5 live also needs `llama3:8b` and `llama3.2:1b`.

| Step | Command | The question it answers |
| --- | --- | --- |
| 1 | `uv run 01_works_once.py` | Why isn't a prompt that worked once enough? |
| 2 | `uv run 02_cure_or_placebo.py` | Which fixes raise the pass rate? |
| 3 | (no script: notes only) | Where do the instructions go? See the [step 3 notes](../../walkthroughs/01-repeatable-prompts/03-system-message.md) |
| 4 | `uv run 04_few_shot.py` | Do examples help? |
| 5 | `uv run 05_temperature.py` | Does a lower temperature fix it? |

## What you should see

These are the recorded results. Live runs will differ a little: that is the point of the module.

**Step 1: A prompt that works once**

```text
Second try: add 'Reply with JSON only, like {"refund": 120}'. One complaint, asked once
  "2 lassis were missing, Rs 120 each."
  AI: {"refund": 240}   (right answer: 240, pass)

  My Rs 250 biryani never arrived.                   250   0 of 5    150, 150, 150, 150, 150
  The food came 30 minutes late and it was cold.       0   0 of 5    240, 150, 200, 150, 20
  2 lassis were missing, Rs 120 each.                240   5 of 5    240, 240, 240, 240, 240
  I got the wrong drink. I ordered a Rs 80...         80   0 of 5    440, 440, 440, 440, 440
  The Rs 300 paneer wrap was missing and the...      300   3 of 5    300, 300, 500, 300, 600

AI answers that are right:  27 out of 50 (54%)
Regular code:               8 out of 10, the same answer on every run
```

**Step 2: Cure or placebo**

```text
  Step 1 prompt (JSON only)            25 of 50  ( 50%)
  + shouting: 'VERY IMPORTANT'         25 of 50  ( 50%)    +0 pts
  + a role: 'careful support agent'    27 of 50  ( 54%)    +4 pts
  + the rules                          50 of 50  (100%)   +50 pts
  + the rules and a role               47 of 50  ( 94%)   +44 pts
```

**Step 4: Examples**

```text
  Rules and JSON only (step 2)             49 of 50  ( 98%)
  + 3 whole-order examples                 42 of 50  ( 84%)
      wrong: The Rs 300 paneer wrap was missing and...     right Rs 300 (order Rs 700), AI said 700, 350, 350, 350
  + 4 varied examples                      50 of 50  (100%)
```

**Step 5: Temperature**

```text
  0 (the least)          50 of 50       1
  default (0.8)          50 of 50       1
  1.5 (a lot)            48 of 50       2

  Temperature 0: 1 different sentence in 5 runs
  Temperature 1.0: 5 different sentences in 5 runs

  llama3.1:8b      30 of 30       10 of 10
  llama3:8b        27 of 30       10 of 10
  llama3.2:1b       3 of 30       10 of 10
```

The same prompt scored 54% in step 1 and 50% in step 2. That is normal: the AI's answers change from run to run.

## What breaks

Step 1 is the "what breaks" step. The prompt gave a right answer on the first complaint we tried, and it was right on
only 27 of 50 answers. Three kinds of complaint appear: **always right** (the order was wholly missing and the amount
was in the text), **always wrong** (the AI refunded what was left of the order, Rs 150 instead of Rs 250), and
**flipping** (a Rs 300 refund that sometimes came back as Rs 500 or Rs 600).

Step 5 shows one more: temperature 0 makes a wrong answer wrong every time.

## Try this

| Try | What you learn |
| --- | --- |
| Step 2 with your own fix added to `FIXES` | Whether your idea is a cure or a placebo, with a number |
| Move the rules into the system message: `llm.ask(question, system=...)` | Whether it changes the score on your machine |
| Step 4: write 4 examples of your own for `VARIED` | Which choice of examples gives the best score |
| Step 5 with `--model` set to a model you have pulled | The same prompt on a model of your choice |
| Any step with `LLM_PROVIDER=openai` | Whether a hosted model needs the same fixes |

To save new answers for replay, add `--record` to a live run.
