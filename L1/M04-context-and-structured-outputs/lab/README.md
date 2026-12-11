# Context lab

| | |
| --- | --- |
| Module | M4 Context engineering and structured outputs |
| Session | Sat 12 Dec 2026, 14:00-15:00 IST |
| Who | On your own, or in pairs |
| Time box | 45 minutes to work, then 10 minutes of readouts |
| You hand in | Your final `helper.py` and `prompt.txt`, your `scores.log` and the filled [change log](template.md) |

## Objective

Make the refund helper's answers good enough for the refund service to use **as the model wrote them**: at least
**85% right** (43 of 50 answers), with **nothing rejected** by the service and **nothing repaired** by your code.

**You're done when** two separate runs of your final helper both pass, and your change log says which change fixed
which problem.

## Starting point

The [starter](starter/) is a small project. The job is the one from the example, on a new set of ten complaints
from a pizza and burger place. The refund service is someone else's code: you can read it, you can't change it.

| File | What it is | Edit it? |
| --- | --- | --- |
| `helper.py` | Your refund helper: builds the context, asks the AI, hands the answer over. Three TODOs | Yes |
| `prompt.txt` | The prompt. `{context}` and `{message}` are filled in for each complaint | Yes |
| `store.py` | What the app knows: orders, today's menu, the refund policy, past orders | No |
| `refund_service.py` | The refund service's check. Its contract is at the top of the file | No |
| `cases.py` | The 10 complaints, each with its order and the right refund | Only to add |
| `score.py` | Runs each complaint 5 times, hands each answer to the service, counts. Adds a line to `scores.log` | No |

Set up once:

```bash
cd L1/M04-context-and-structured-outputs/lab/starter
uv sync
uv run score.py --replay      # the starting score, recorded earlier: no model needed
```

For your own changes you need a live model, because replay only has the answers for the starting helper:

```bash
uv run score.py               # needs Ollama with llama3.1:8b
```

A run takes about 30 seconds.

## How an answer is scored

Each of the 50 answers ends up in one of five places:

| Mark | What happened | In production this means |
| --- | --- | --- |
| **right** | The service accepted it and the refund is right | The customer gets the right money |
| **wrong** | The service accepted it and the refund is wrong | The customer gets the wrong money, and nobody notices |
| **rejected** | The service refused it | An error, and an unhappy customer |
| **person** | Your helper sent it to a person | Slower, but safe |
| **repaired** | Your code changed the AI's text before handing it over | Not allowed in this lab |

## Steps

1. **Score the starting helper.** Run `uv run score.py`. Write the numbers in the first row of your change log. Read
   the line "First rejected answer" and what the service said.
2. **Fix the shape.** The service needs two fields. Change one thing at a time: the format line in `prompt.txt`,
   then TODO 2 in `helper.py` (the schema). Score after each change.
3. **Fix the facts (TODO 1).** Look at the wrong refunds. What does the AI not know? Choose the facts from `store.py`
   that it needs. Try at least two choices and log both scores.
4. **Check before you hand over (TODO 3).** Use `refund_service.check()` on the answer. If it would be rejected, ask
   once more and say what was wrong. If it's rejected again, return `PERSON`.
5. **Read what is still wrong.** Look at the `got` column. Is it a fact the AI is missing, or a rule it doesn't follow?
   Change one thing and score again.
6. **Check it holds.** Run the final helper twice more. Both runs must pass.
7. **Add two complaints of your own** to the end of `cases.py`, one of them a customer who names their own amount,
   and score again.

## Rules of the lab

- Change **one thing at a time**, and score after each change.
- **Never change the AI's text in code**: no trimming, no find-and-replace, no building the JSON yourself from parts
  of the answer. `score.py` checks, and marks it as repaired.
- Don't edit `refund_service.py`, `store.py` or `score.py`. You don't own the service or the data.
- Don't put the test complaints, or their answers, into your prompt.
- Everything you try goes in the log, including the changes that didn't help.

## Evidence to submit

- Your final `helper.py` and `prompt.txt`.
- `scores.log`: one line per run, written for you by `score.py`.
- The [change log](template.md): what you changed, why, and the numbers.
- A 2-minute readout: which facts you send and why, the change that removed the most rejections, and one wrong refund
  that the service still accepted.

## Stretch goal

Pick one:

- **The approval limit.** `store.py` has an office party order, `LB-2099`, that no complaint uses yet. Add a
  complaint about it to `cases.py` ("Everything in our party order was wrong."), and make your helper send any refund
  above Rs 1,000 to a person, however sure the AI is. The score shows it as `person`: here that is the right outcome.
- **Another model.** Run your final helper on `llama3.2:1b` and on `llama3:8b`:
  `uv run score.py --model llama3.2:1b`. Which of your three changes still holds?
- **Fewer tokens.** Find the smallest context that still passes. How many tokens does each question cost?
