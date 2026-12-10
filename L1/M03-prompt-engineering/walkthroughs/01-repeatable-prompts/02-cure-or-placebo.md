# Step 2: Cure or placebo

> [Back to index](README.md) · Previous: [Step 1](01-works-once.md) · Next: [Step 3: System message](03-system-message.md)

| | |
| --- | --- |
| Script | [02_cure_or_placebo.py](../../examples/01-repeatable-prompts/02_cure_or_placebo.py) |
| The job | The same refund prompt, with four different fixes tried one at a time |
| Time | 15 minutes |

## Goal

Learn which prompt changes raise the pass rate, using a number and not a feeling.

## Why this matters

When a prompt gives wrong answers, the usual reaction is to add words: "be careful", "this is very important", "you
are an expert". Some of these help. Many do nothing. A **placebo** is a fix that feels like it should help and changes
nothing. The only way to tell a cure from a placebo is to score both.

## The five parts of a prompt

| Part | What it does | In this step |
| --- | --- | --- |
| Role | Says who the model should act as | "You are a careful support agent..." |
| Task | Says what to do | "How much should we refund?" |
| Rules | Says what is allowed and what is not | "Late or cold food gets no refund." |
| Examples | Shows a question with its right answer | Step 4 |
| Output format | Says exactly what to reply with | "Reply with JSON only..." (already in step 1) |

## The job

Start from the step 1 prompt (JSON only, 50% right). The symptom is **wrong amounts**: the AI refunds what is left of
the order, or invents a refund for late food. Four fixes:

| Fix | What we add |
| --- | --- |
| Shouting | "You are a world-class expert. Think very carefully. This is VERY IMPORTANT!" |
| A role | "You are a careful support agent for a food delivery app." |
| The rules | The three refund rules |
| The rules and a role | Both |

**Guess first:** which fix will raise the score the most? Which will do nothing?

## The code to look at

Each fix is a set of switches on the same prompt builder, and each is scored on the same 50 answers:

```python
FIXES = [
    ("Step 1 prompt (JSON only)", dict(fmt=True)),
    ("+ shouting: 'VERY IMPORTANT'", dict(fmt=True, shout=True)),
    ("+ a role: 'careful support agent'", dict(fmt=True, role=True)),
    ("+ the rules", dict(fmt=True, rules=True)),
    ("+ the rules and a role", dict(fmt=True, rules=True, role=True)),
]
```

## Run it

```bash
uv run 02_cure_or_placebo.py --replay
uv run 02_cure_or_placebo.py
```

## Expected output

```text
  Prompt                              Right answers       Change
  Step 1 prompt (JSON only)            25 of 50  ( 50%)
  + shouting: 'VERY IMPORTANT'         25 of 50  ( 50%)    +0 pts
  + a role: 'careful support agent'    27 of 50  ( 54%)    +4 pts
  + the rules                          50 of 50  (100%)   +50 pts
  + the rules and a role               47 of 50  ( 94%)   +44 pts

The winning prompt, as the AI sees it:

  Rules:
  - Refund the price of items that are missing or wrong.
  - Late or cold food gets no refund.
  - Never refund more than the order total.

  Reply with JSON only, like {"refund": 120}. No other text.

  Customer message: <the complaint>
  Order total: Rs <the order total>
  How much should we refund?
```

## What to notice

| What you see | What it means |
| --- | --- |
| Shouting: +0 points | A placebo. The AI wasn't ignoring the problem, it didn't know the rules |
| A role: +4 points | Within chance. 2 answers out of 50 |
| The rules: +50 points | The cure. The AI had never been told how we refund |
| Rules plus role: 94% against 100% | 3 answers apart. The role added nothing worth keeping |

The rules worked because we **read the wrong answers** in step 1: refunding what is left of the order, refunding late
food. Each wrong answer pointed at a rule nobody had written down.

> A fix only counts when the pass rate goes up on repeated runs.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| A live run shows the role at +20 points | One run can swing by 10 to 20 points for small gains | Run it twice. A real cure shows up every time |
| The rules score 96% live, not 100% | The AI's answers vary | Normal. Anything above the pass mark of 90% is a pass |

## Check your understanding

1. Your teammate adds "think step by step" and the score goes from 50% to 56%. What do you say?

   <details><summary>Answer</summary>

   "Run it again." 6 points on 50 answers is within the usual swing. Compare it with the rules fix, which moved the
   score by 50 points and did so every time.

   </details>

2. What should you add to a prompt that gives wrong answers?

   <details><summary>Answer</summary>

   What the AI doesn't know. Look at the wrong answers, find the missing rule or fact, and add that.

   </details>

Next: **[Step 3: System message](03-system-message.md)**.
