# M3 Day 2: Prompt lab

Sat 12 Dec 2026, 09:00-10:00 IST

| Time | Block |
| --- | --- |
| 09:00 | 1. Warm-up quiz and the loop |
| 09:05 | 2. The lab: improve the refund prompt |
| 09:50 | 3. Readouts |
| 10:00 | What's next: M4 |

Today you don't learn anything new. You use Friday's method on a prompt that doesn't work yet.

---

## 1. Warm-up

Answer on your own, then we check together.

**Q1.** A prompt worked on the first try. Does that mean it works?

**Q2.** Which counts as a real fix: adding "this is VERY IMPORTANT", or adding the missing refund rules?

**Q3.** You change the prompt and the score goes from 48% to 50%. What do you do?

**Q4.** Three examples that all refund the whole order: help, hurt or no change?

**Q5.** Temperature 0 gives the same answer every time. Does that mean the answer is right?

<details>
<summary>Answers</summary>

1. No. Score it: 27 of 50 on a prompt that was right on the first try.
2. The missing rules. Shouting did nothing, the rules added 50 points.
3. Treat it as a placebo, or run it again. 2 points on 50 answers is within the usual swing.
4. Hurt: 84%, against 98% with none.
5. No. It is steady, not right.
</details>

### The loop

```mermaid
flowchart LR
    A[Score the prompt] --> B[Read the wrong answers]
    B --> C[Change one thing]
    C --> D{Pass rate up?}
    D -->|Yes| E[Keep it, log the score]
    D -->|No| F[Undo it, log it]
    E --> A
    F --> A
```

---

## 2. The lab

**Objective:** raise the refund prompt's pass rate from about 50% to **at least 90%** (45 of 50 answers right), and
prove it with a score for every change.

**You're done when:** two separate runs of your final prompt both score 90% or more, and your change log says which
changes were cures and which were placebos.

### Setup

```bash
cd L1/M03-prompt-engineering/lab/starter
uv sync
uv run score.py --replay     # the starting score, no model needed
uv run score.py              # your own prompt, needs Ollama with llama3.1:8b
```

### What you edit

| File | What it is |
| --- | --- |
| `prompt.txt` | The prompt you improve. `{message}` and `{order_total}` are filled in for each complaint |
| `system.txt` | Optional. If you create it, its text is sent as a system message |
| `cases.py` | The 10 complaints. You may add to them, not change them |
| `score.py` | Scores your prompt and writes a line to `scores.log` |

### Steps

1. Score the starting prompt. Write it in row 1 of the [change log](../lab/template.md).
2. Read the wrong answers (the `AI said` column). What does the AI do, and what doesn't it know?
3. Write one sentence: "The AI refunds ___ because it doesn't know ___."
4. Change **one thing**. Score. Log the change, the score and your verdict.
5. Keep the change only if the pass rate goes up.
6. Repeat until you reach 90%. Expect four to six changes.
7. Add varied examples if you haven't. Don't copy the test complaints.
8. Run the final prompt twice more. Both must be 90% or more.
9. Add two complaints of your own to `cases.py` and score again.

### Rules of the lab

- One change at a time.
- Don't edit the existing complaints to make them easier.
- Don't put the test complaints or their answers in your prompt.
- Log everything, including changes that didn't help.

### Check yourself while you work

- [ ] Row 1 of my log is the starting score
- [ ] Every row has exactly one change
- [ ] Every row has a score and a verdict
- [ ] My final prompt passed twice, not once
- [ ] None of the test complaints appears in my prompt

### Quick quiz: spot the problem

**Q6.** A teammate's log has one row: "Added a role, rules, three examples and 'be careful'. Score 94%." What is
missing?

**Q7.** Another teammate copied "I got the wrong drink. I ordered a Rs 80 mango lassi." into the prompt as an example,
with its answer. The score is 100%. Why can't we trust it?

**Q8.** A third teammate's final prompt scored 92%, once. Are they done?

<details>
<summary>Answers</summary>

6. Which change did what. Four changes at once hide the cure and the placebos. Undo some, and score each.
7. That complaint is in the test. The AI can copy the answer. The score shows copying, not understanding.
8. No. Run it twice more. One run can be lucky.
</details>

### Stretch

Run your final prompt on another model, and say what happens:

```bash
ollama pull llama3.2:1b
uv run score.py --model llama3.2:1b
uv run score.py --model llama3:8b
```

Or bring a prompt from your own work, write 5 test inputs with known right answers, and score it the same way.

---

## 3. Readouts

Two minutes each:

1. Your best change, and its score.
2. Your biggest placebo.
3. One thing you would test next.

While others present, think of one question. Good ones:

- "How do you know that change was the one that worked?"
- "Would it pass on another model?"
- "What does it get wrong now?"

### Closing quiz

**Q1.** Which kinds of change were cures for most people?

**Q2.** Your prompt now returns clean JSON with the right amount. What is still not guaranteed?

**Q3.** Where does a prompt belong in your project: a chat window, or a file?

<details>
<summary>Answers</summary>

1. Rules the AI couldn't know, and varied examples.
2. That the number is valid for the refund service, and that the AI can't be tricked. Rules in code still decide.
3. A file, in version control, with its score.
</details>

---

## What's next

M4 Context engineering and structured outputs. Your prompt now returns clean JSON. Next we ask what to put in front of
the model, and how to be sure the answer is data your code can trust.
