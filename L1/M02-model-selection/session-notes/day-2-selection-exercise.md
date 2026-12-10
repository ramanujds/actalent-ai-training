# M2 Day 2: Choose a model and defend it

Fri 11 Dec 2026, 08:30-09:30 IST

| Time | Topic |
| --- | --- |
| 08:30 | 1. Warm-up quiz |
| 08:40 | 2. The method |
| 08:50 | 3. Fill in your sheet (teams of 3 or 4) |
| 09:20 | 4. Readouts: 3 minutes per team |
| 09:25 | 5. What a good answer looks like |

Today you don't learn anything new. You use Thursday's numbers to make a choice.

---

## 1. Warm-up quiz

Answer on your own, then we check together.

**Q1.** Name two things that decide the cost of a model call.

**Q2.** A model runs with a 4,096-token window. You send 7,737 tokens. What can happen?

**Q3.** Prompting, retrieval, fine-tuning: which is the last thing to try?

**Q4.** The 1.3 GB model and the 4.7 GB model both score 24 out of 30. Which should you pick?

**Q5.** True or false: "Open-weight means free."

<details>
<summary>Answers</summary>

1. Tokens (in and out), and the price per token. Also the number of calls.
2. The text can be cut off with no error, and the answer can be wrong.
3. Fine-tuning.
4. Neither passes a 90% mark. If both had passed, pick on speed, cost and data rules, not size.
5. False. You pay for hardware and people instead of per token.
</details>

---

## 2. The method

For each of the three jobs, go down the same list, in this order.

```mermaid
flowchart TD
    A[1. Who waits, and what does one mistake cost?] --> B[2. Does it need an LLM at all?]
    B --> C[3. Does it need facts it doesn't have?]
    C --> D[4. Hosted or open-weight? Check the data rules first]
    D --> E[5. Pick a model, or say what you would measure first]
    E --> F[6. Work out the cost per day]
    F --> G[7. Name the biggest risk and its control]
    G --> H[8. Easy or hard to undo? One sentence to defend it]
```

### The three jobs

| Job | App | The question |
| --- | --- | --- |
| UC-2-3 | Food delivery | Label 2 lakh reviews a day as positive or negative |
| UC-2-4 | Food delivery | Suggest a refund for a complaint |
| UC-2-5 | Banking | Draft a reply in a support chat |

The details, with calls per day and tokens per call, are in the [use cases](../use-cases.md).

### The menu

| Model | Kind | Right answers (30 tests) | Time per answer | Price per 1M tokens (in / out) |
| --- | --- | --- | --- | --- |
| Regular code | - | 6 out of 10 | 0.007 ms | free |
| llama3.2:1b | Open-weight | 24 out of 30 | 45 ms | your hardware |
| llama3.1:8b | Open-weight | 27 out of 30 | 171 ms | your hardware |
| gpt-5-nano | Hosted | not measured yet | not measured yet | $0.05 / $0.40 |
| gpt-5-mini | Hosted | not measured yet | not measured yet | $0.25 / $2.00 |
| gpt-5 | Hosted | not measured yet | not measured yet | $1.25 / $10.00 |

If a model has not been measured, don't guess its score. Write what you would measure before going live.

### Two rules for your sheet

1. **Every cost is a number.** Show calls x tokens x price.
2. **Every control is a rule in code, or a person.** "Use a better prompt" is not a control.

---

## 3. Fill in your sheet

Use the [selection sheet](../lab/template.md). The full brief is in [lab/README.md](../lab/README.md).

```text
cost per day = calls per day x (tokens in x price in + tokens out x price out) / 1,000,000
```

Check your own work:

- [ ] Each job has a cost per day in dollars
- [ ] Each job says who waits and what one mistake costs
- [ ] Each job names its biggest risk and a control that is code or a person
- [ ] Each job says whether the choice is easy or hard to undo
- [ ] You know which choice you are least sure about

### Quick quiz: spot the weak answer

A different job, so you can practise before your own: **tag 50,000 support tickets a day with the right team**.
Three teams wrote these. Which sentence is weak, and why?

1. "We chose gpt-5 because it is the best model."
2. "Cost: 50,000 x (200 x 0.05 + 5 x 0.40) / 1,000,000 = $0.60 a day on gpt-5-nano."
3. "Risk: a ticket goes to the wrong team. Control: tickets the model is unsure about go to a person."
4. "Control: we will write a better prompt."

<details>
<summary>Answer</summary>

**1 and 4 are weak.**

- 1 picks by reputation. It has no score, no cost and no reason from the job.
- 4 is a wish. A control is a rule in code or a person.
- 2 has the arithmetic. 3 has a risk and a control that is a person.
</details>

---

## 4. Readouts

Three minutes per team:

1. Your three choices, in one line each.
2. The cost per day of each.
3. The choice you are **least sure about**, and why.

While others present, think of one question to ask. Good ones:

- "What if the price doubled tomorrow?"
- "What if the data rules changed?"
- "What would you measure before going live?"

---

## 5. What a good answer looks like

Teams will not all pick the same model. A good answer has three things:

| It has | For example |
| --- | --- |
| **A number** | "$0.56 a day", with the arithmetic shown |
| **A reason from the job** | Who waits, what a mistake costs, what the data rules allow |
| **A control** | A rule in code, or a person, for the biggest risk |

### Closing quiz

**Q1.** A mistake costs real money. Is the model's price the number that matters most?

**Q2.** A person checks every draft before it is sent. Does that allow a cheaper model?

**Q3.** Customer data may not leave the bank. Which kind of model do you check first?

<details>
<summary>Answers</summary>

1. No. When a mistake costs money, the controls matter more than the price difference between models.
2. Yes, often. The person is the control, so a mid-size model can be enough. Measure how many drafts are sent
   without changes.
3. Open-weight, running on the bank's own servers. A hosted provider is only an option if the rules allow it.
</details>

---

## Next

M3 Prompt engineering: how to turn a prompt that works once into one that works every time, with numbers to prove it.
