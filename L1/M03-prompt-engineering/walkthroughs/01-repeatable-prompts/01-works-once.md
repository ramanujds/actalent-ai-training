# Step 1: A prompt that works once

> [Back to index](README.md) · Previous: [Step 0](00-before-you-start.md) · Next: [Step 2: Cure or placebo](02-cure-or-placebo.md)

| | |
| --- | --- |
| Script | [01_works_once.py](../../examples/01-repeatable-prompts/01_works_once.py) |
| The job | Suggest a refund from a complaint, as JSON |
| Time | 15 minutes |

## Goal

See that a prompt can work on the first try and still be wrong half the time, and learn to score a prompt instead of
trying it.

## Why this matters

When you write a prompt, you try it, it works, and you move on. With regular code that is risky. With a prompt it is
worse: the answer can change on every call, and some wrong answers repeat so reliably that a quick test never shows
them.

## The job

Two prompts, both for the same refund:

| Try | The prompt |
| --- | --- |
| First | The complaint, the order total and "How much should we refund?" |
| Second | The same, plus `Reply with JSON only, like {"refund": 120}. No other text.` |

**Guess first:** the second prompt gets the right answer on the first complaint we try. How many of the 50 answers
will be right?

## The code to look at

The full test asks each complaint 5 times and marks every answer:

```python
for message, order_total, expected in CASES:
    answers = [llm.ask(build_prompt(message, order_total, fmt=True), max_tokens=MAX_TOKENS).strip()
               for _ in range(RUNS)]
    passed = sum(check(answer, expected) == "pass" for answer in answers)
    rules_ok = suggest_refund(message, order_total) == expected
```

`fmt=True` is the "Reply with JSON only" part. `suggest_refund` is the regular code from [rules.py](../../examples/01-repeatable-prompts/rules.py).

## Run it

```bash
uv run 01_works_once.py --replay      # the recorded run shown below
uv run 01_works_once.py               # live, needs Ollama
```

## Expected output

```text
First try, a loose prompt: 'How much should we refund?'. Three complaints, asked once each
  "My Rs 250 biryani never arrived."
    AI: To find the refund amount, you need to calculate the total amount paid minus the amount of
        the missing item. The customer was ...
  ...
  A person can read these. A refund service can't: it needs JSON.

Second try: add 'Reply with JSON only, like {"refund": 120}'. One complaint, asked once
  "2 lassis were missing, Rs 120 each."
  AI: {"refund": 240}   (right answer: 240, pass)
  It works! Ship it?

Now the whole test: 10 complaints, each asked 5 times
  Complaint                                        Right   AI right  Amounts the AI gave
  My Rs 250 biryani never arrived.                   250   0 of 5    150, 150, 150, 150, 150
  The food came 30 minutes late and it was cold.       0   0 of 5    240, 150, 200, 150, 20
  2 lassis were missing, Rs 120 each.                240   5 of 5    240, 240, 240, 240, 240
  Everything in my Rs 900 order was wrong. I...      900   5 of 5    900, 900, 900, 900, 900
  One naan was missing from my order. It...           40   5 of 5    40, 40, 40, 40, 40
  The delivery was an hour late but the food...        0   1 of 5    30, 30, 30, 0, 30
  I got the wrong drink. I ordered a Rs 80...         80   0 of 5    440, 440, 440, 440, 440
  The Rs 300 paneer wrap was missing and the...      300   3 of 5    300, 300, 500, 300, 600
  I paid Rs 220 for a thali and the rider...         220   5 of 5    220, 220, 220, 220, 220
  Two of my three samosas (Rs 30 each) were...        60   3 of 5    60, 90, 90, 60, 60

AI answers that are right:  27 out of 50 (54%)
Regular code:               8 out of 10, the same answer on every run
  The rules miss: "I paid Rs 220 for a thali and the rider never showed up."; "Two of my three samosas (Rs 30 each) were not in the bag."
```

## What to notice

| What you see | What it means |
| --- | --- |
| The loose prompt gives a paragraph | A person can read it. The refund service can't: it needs JSON |
| `{"refund": 240}` right on the first try | One right answer tells you almost nothing |
| 27 of 50 right | The same prompt, tested properly, is right about half the time |
| `150, 150, 150, 150, 150` for a Rs 250 item | Always wrong. The AI refunded what was left of the Rs 400 order, not the missing item |
| `240, 150, 200, 150, 20` for late food | It invents a refund where the rule says none |
| `300, 300, 500, 300, 600` | Flips from run to run. The hardest kind to catch by hand |
| Regular code: 8 of 10, always the same | Steady but narrow. It only knows the phrases we wrote |

> A prompt that worked once is not a spec. Score it on repeated runs, and read the wrong answers.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| Your live numbers differ from this page | AI answers change from run to run | Normal. Expect roughly half right |
| The first part takes a few seconds per answer | The loose prompt makes the model write a paragraph | Normal. The scored part is much faster, because of `max_tokens` |

## Check your understanding

1. The prompt was right on the first complaint. Why isn't that enough?

   <details><summary>Answer</summary>

   Because some complaints are always right, some always wrong and some flip. One try can land on an easy one. A
   score over many complaints and runs shows the real rate.

   </details>

2. Why is the answer `150, 150, 150, 150, 150` worse than `300, 300, 500, 300, 600`, even though it never changes?

   <details><summary>Answer</summary>

   It is wrong every time, so five runs all look the same and the problem is easy to miss if you test it once. The
   flipping one at least shows you something is off. Both need a score, and both need you to read the wrong answers.

   </details>

Next: **[Step 2: Cure or placebo](02-cure-or-placebo.md)**.
