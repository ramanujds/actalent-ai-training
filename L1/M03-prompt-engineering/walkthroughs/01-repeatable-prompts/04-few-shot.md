# Step 4: Few-shot examples

> [Back to index](README.md) · Previous: [Step 3](03-system-message.md) · Next: [Step 5: Temperature](05-temperature.md)

| | |
| --- | --- |
| Script | [04_few_shot.py](../../examples/01-repeatable-prompts/04_few_shot.py) |
| The job | The refund prompt with rules and JSON, plus worked examples |
| Time | 15 minutes |

## Goal

See that examples can raise the score, and that badly chosen ones can lower it.

## Why this matters

Sometimes it is easier to show than to explain. A **few-shot prompt** includes a few worked examples: a complaint and
the right answer. The AI follows the pattern. That is the help, and also the risk: it follows the pattern you showed,
including the one you didn't mean to show.

You already know the idea from testing. A good set of test cases covers the different kinds of input. A good set of
examples covers the different kinds of answer.

## The job

Three versions of the prompt from step 2 (rules and JSON only), scored on 50 answers each:

| Version | Examples added |
| --- | --- |
| No examples | none |
| Three alike | Three complaints that all get the **whole order** refunded |
| Four different | A partial refund, a late order that gets nothing, a multi-item refund, a whole order |

**Guess first:** do the three alike examples raise the score, lower it, or do nothing?

## The code to look at

```python
WHOLE_ORDER = [
    ("My Rs 400 butter chicken never arrived.", 400, 400),
    ("Everything in my Rs 700 order was wrong.", 700, 700),
    ("The Rs 350 pizza was missing.", 350, 350),
]
VARIED = [
    ("My Rs 160 raita never arrived.", 480, 160),
    ("The biryani came 50 minutes late.", 450, 0),
    ("2 rotis were missing, Rs 15 each.", 300, 30),
    ("Everything in my Rs 640 order was wrong.", 640, 640),
]
```

The examples go into the prompt as `Customer message ... Order total ... Answer: {"refund": 160}`. None of them is one
of the 10 test complaints, so the score stays honest.

## Run it

```bash
uv run 04_few_shot.py --replay
uv run 04_few_shot.py
```

## Expected output

```text
  Prompt                                  Right answers
  Rules and JSON only (step 2)             49 of 50  ( 98%)
      wrong: Two of my three samosas (Rs 30 each) were...  right Rs 60 (order Rs 150), AI said 90
  + 3 whole-order examples                 42 of 50  ( 84%)
      wrong: The Rs 300 paneer wrap was missing and...     right Rs 300 (order Rs 700), AI said 700, 350, 350, 350
      wrong: Two of my three samosas (Rs 30 each) were...  right Rs 60 (order Rs 150), AI said 90, 90, 90, 90
  + 4 varied examples                      50 of 50  (100%)
```

## What to notice

| What you see | What it means |
| --- | --- |
| Three alike examples: 84% | Worse than no examples (98%) |
| AI said `700, 350, 350, 350` for a Rs 300 item | It copied the idea of "refund the order, or a big share of it" |
| The samosa complaint went from 1 wrong to 4 wrong | The examples pushed it further from the right pattern |
| Four different examples: 100% | They showed a partial refund, a zero and a whole order |

> Pick examples the way you pick test cases: cover the different kinds of answer, not only the common one.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| Your three alike score is 92%, not 84% | The effect is real but not huge, and the answers vary | Run it twice. Look at which complaints get worse |
| You added your own example and the score fell | It may point the AI at the wrong pattern | Check that it differs from the others in the kind of answer |

## Check your understanding

1. You have room for three examples. What would you choose for the refund job?

   <details><summary>Answer</summary>

   One partial refund, one with no refund (late food) and one whole order. Each shows a different kind of answer.

   </details>

2. Why must the examples not be the same as the test complaints?

   <details><summary>Answer</summary>

   If the AI has seen the answer in the prompt, the score only shows it can copy. Keep examples and test cases apart,
   as you keep training data and test data apart.

   </details>

Next: **[Step 5: Temperature](05-temperature.md)**.
