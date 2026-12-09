# Step 5 — Score the AI

> [Back to index](README.md) · Previous: [Step 4 — The AI suggests, the code decides](04-ai-suggests-code-decides.md) · Next: [Step 6 — Recap](06-recap.md)

| | |
| --- | --- |
| Script | [05_score_the_ai.py](../../examples/01-regular-vs-ai/05_score_the_ai.py) |
| The job | Is this review positive or negative? This time, measured properly |
| Time | 10 minutes |

## Goal

Test AI code the way it has to be tested: with a score against a pass mark. Then see the score change when only the
model changes.

## Why this matters

Step 3 showed that one test run proves very little. So we test AI code differently. This is called an
**evaluation**:

1. **Questions with known answers.** 10 reviews, each with the answer a person agreed is right.
2. **Many runs.** Each review is asked 3 times, because one run can be lucky.
3. **A score and a pass mark.** Count the right answers. Release only if the score reaches the pass mark you agreed
   in advance (90% here).

Instead of "the test passes", you can say "it was right 27 times out of 30, and our bar is 90%". That's a claim you
can check again tomorrow.

## The job

The 10 reviews and their right answers. Some are easy, and some are hard on purpose:

| Review | Right answer | What makes it hard |
| --- | --- | --- |
| "The pizza was great and arrived hot." | positive | Nothing |
| "Worst biryani I have ever had." | negative | Nothing |
| "Not bad at all, I would order again." | positive | "bad" in a happy review |
| "Great, another cold dinner. Just what I wanted." | negative | Sarcasm |
| "Five stars for the packaging, zero for the taste." | negative | Praise and complaint together |
| "I can't say I didn't enjoy it." | positive | Two negatives |
| "Not cold, not late, not wrong. Finally!" | positive | Three bad words in a happy review |
| "I was worried it would be soggy, but it was perfect." | positive | "soggy" in a happy review |
| "Wow. Just wow. 45 minutes for a cold samosa." | negative | Sarcasm |
| "The fries were missing and the burger was cold." | negative | Nothing |

**Guess first:** how many will the regular code get right? And the AI, out of 30?

## The code to look at

The AI's answer is cleaned up (lower case, no full stop) and then compared with the known answer. Every right answer
adds one to the score:

```python
ai_right, mistakes = 0, []
for review, expected in REVIEWS:
    for _ in range(RUNS):
        answer = clean(llm.ask(question(review)))
        if answer == expected:
            ai_right += 1
        else:
            mistakes.append((review, expected, answer))
```

At the top of the script: `RUNS = 3` and `PASS_MARK = 0.9`.

## Run it

```bash
uv run 05_score_the_ai.py --replay     # the recorded run shown below
uv run 05_score_the_ai.py              # live, needs Ollama
```

## Expected output

```text
STEP 5: Score the AI against known answers
Model: llama3.1:8b (replay: answers recorded earlier, no model called)

Regular code: 6 out of 10 right (the same every run)
AI code:      27 out of 30 right (10 reviews x 3 runs) = 90%
Pass mark:    90%
Result:       PASS, OK to release

Where the AI was wrong
  "I can't say I didn't enjoy it."  expected positive, got negative
  "I can't say I didn't enjoy it."  expected positive, got negative
  "I can't say I didn't enjoy it."  expected positive, got negative
```

## What breaks: the model changes

Now imagine the model provider updates its model over the weekend. You changed nothing: no code, no prompt, no
test. To simulate that, run the same script on a different model:

```bash
uv run 05_score_the_ai.py --replay --model llama3:8b     # the recorded run shown below
uv run 05_score_the_ai.py --model llama3:8b              # live, needs: ollama pull llama3:8b
```

```text
STEP 5: Score the AI against known answers
Model: llama3:8b (replay: answers recorded earlier, no model called)

Regular code: 6 out of 10 right (the same every run)
AI code:      24 out of 30 right (10 reviews x 3 runs) = 80%
Pass mark:    90%
Result:       FAIL, do not release

Where the AI was wrong
  "I can't say I didn't enjoy it."  expected positive, got negative
  "I can't say I didn't enjoy it."  expected positive, got negative
  "I can't say I didn't enjoy it."  expected positive, got negative
  "Wow. Just wow. 45 minutes for a cold samosa."  expected negative, got positive
  "Wow. Just wow. 45 minutes for a cold samosa."  expected negative, got positive
  "Wow. Just wow. 45 minutes for a cold samosa."  expected negative, got positive
```

## What to notice

| What you see | What it means |
| --- | --- |
| Regular code: 6 out of 10, the same every run | Predictable, but it gets every happy review with a "bad" word wrong ("Not bad at all", "Not cold, not late, not wrong"). It gets the sarcastic ones right only by luck: they happen to contain "cold" |
| llama3.1: 27 out of 30 (90%), PASS | Much better than the rules, and now we have a number to back that up |
| The same review wrong 3 times out of 3 | Some mistakes are consistent, not random. The score points you straight at them |
| llama3: 24 out of 30 (80%), FAIL | Same code, same test, different model: a different result. This model misses the sarcasm about the samosa |

> With AI code, behaviour can change without a deploy from you. So the evaluation isn't something you run once
> before release. You run it again after every change: a new prompt, a new model, or a provider update.

In L2 (M12) you'll build a full evaluation suite for your own application on exactly this idea.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| `Ollama said: {"error":"model 'llama3:8b' not found"}` | The second model isn't downloaded | `ollama pull llama3:8b`, or use `--replay` |
| `No recorded answer for this question with ...` | Replay only has `llama3.1:8b` and `llama3:8b`, with the questions as they are | Use one of those models, or run live |
| Your live score differs from this page | The AI varies, so the score varies a little too | Normal. That's why we set a pass mark rather than expecting an exact number |

## Check your understanding

1. The score is exactly 90% and the pass mark is 90%. Would you release?

   <details><summary>Answer</summary>

   The rule says yes, but it's right on the edge: one more wrong answer on the next run, and it fails. A good next
   step is more reviews and more runs, so that one answer moves the score less.

   </details>

2. Who should choose the pass mark, and when?

   <details><summary>Answer</summary>

   The team and the product owner, before the test runs, based on what a mistake costs. A wrong review label is
   cheap. A wrong refund costs money. Choosing the bar after you've seen the score makes the test meaningless.

   </details>

Next: **[Step 6 — Recap](06-recap.md)**.
