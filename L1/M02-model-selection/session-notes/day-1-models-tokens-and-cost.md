# M2 Day 1: Which model, and what will it cost?

Thu 10 Dec 2026, 08:30-11:30 IST

| Time | Topic |
| --- | --- |
| 08:30 | 1. Where we left off |
| 08:40 | 2. Two kinds of model |
| 08:50 | 3. What a model can't do |
| 09:10 | 4. Prompting, retrieval or fine-tuning? |
| 09:30 | 5. Tokens and cost |
| 09:55 | Break |
| 10:10 | 6. The context window |
| 10:30 | 7. Picking a model on evidence |
| 10:50 | 8. Easy and hard choices to undo |
| 11:05 | Start the selection exercise |

Quizzes are marked **Quick quiz**. Click "Answer" to open the answer after the room has voted.

---

## 1. Where we left off

In M1 we swapped one model for another and the score dropped from 90% to 80%. Nobody changed the code.

> The model is a choice, and the choice changes the result.

Today's question: **which model, and what will it cost?**

We answer it the same way as M1: run it, measure it, compare with regular code.

---

## 2. Two kinds of model

A **foundation model** is a large, general-purpose LLM. It is trained once on a huge amount of text, then used for many
jobs: label a review, draft a reply, read a complaint.

You already make this kind of choice: a managed database in the cloud, or a Postgres you install yourself.

| | Hosted model | Open-weight model |
| --- | --- | --- |
| What it is | Runs on the provider's servers. You call an API | A file you download and run yourself |
| Example | gpt-5-nano, gpt-5-mini, gpt-5 | llama3.2:1b, llama3.1:8b (with Ollama) |
| You pay | Per token, every call | For hardware and electricity |
| Your data | Leaves your network | Stays with you |
| Who changes it | The provider, any time | You, when you choose |
| To start | An API key | A 1 GB to 5 GB download |

Neither is better. The data rules and the cost decide.

### Quick quiz

**Q1.** Which of these runs on your own laptop?

- A. gpt-5-mini
- B. llama3.1:8b
- C. Both

<details>
<summary>Answer</summary>

**B.** llama3.1:8b is a 4.9 GB file. gpt-5-mini is rented by the call.
</details>

**Q2.** True or false: "An open-weight model is free."

<details>
<summary>Answer</summary>

**False.** There is no per-token bill, but you pay for the hardware, the electricity and the people who run it.
</details>

---

## 3. What a model can't do

An LLM writes one likely next word at a time. It does not run a calculation, and it has never seen your data.

| Limit | What it means |
| --- | --- |
| No exact arithmetic | It predicts what a total looks like |
| Only knows its training | Your refund policy, your orders and today's news are not in it |
| Sounds sure when wrong | A wrong answer reads just like a right one |

### Demo: add up an 8-item bill

Regular code gives Rs 1720, every time. The AI, asked 5 times:

| Run | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| AI answer (Rs) | 2599 | 1149 | 16236 | **1720** | 15941 |

### Demo: "My food arrived 40 minutes late. Can I get my money back?"

Our rule: no money back, a Rs 50 coupon. The AI invented a "30-minute refund rule" that we never wrote. It did it
3 times out of 3.

> Use the model for language. Use regular code for exact numbers, and give the model the facts it doesn't have.

### Quick quiz

**Q3.** The AI returns Rs 2599 for a Rs 1720 bill. What is the best fix?

- A. Write a longer prompt
- B. Switch to a bigger model
- C. Let regular code add up the bill

<details>
<summary>Answer</summary>

**C.** Exact arithmetic is a job for `sum(quantity * price)`. Only regular code is right every time.
</details>

**Q4.** Predict: we ask the same bill question 5 times. How many answers are right?

<details>
<summary>Answer</summary>

**1 out of 5.** And that one came from a run that wrote out its working.
</details>

---

## 4. Prompting, retrieval or fine-tuning?

When a model gives wrong answers, there are three ways to improve it. Think of a new colleague who answered a
customer wrongly:

| Option | In plain words | Effort | Easy to undo? |
| --- | --- | --- | --- |
| **Prompting** | Give clearer instructions (M3) | Minutes | Yes |
| **Retrieval** | Find the right document and put it in the question (L2) | Days | Yes |
| **Fine-tuning** | Train the model further on your own examples (L3) | Weeks, and data | No |

```mermaid
flowchart LR
    A[Wrong answers] --> B{Unclear instructions?}
    B -->|Yes| C[Prompting]
    B -->|No| D{Missing facts?}
    D -->|Yes| E[Retrieval]
    D -->|No| F[Fine-tuning: last resort]
```

### Demo: the same refund question, 3 runs each

| The question | Answers that match our policy |
| --- | --- |
| Without our policy | 0 out of 3 |
| With our policy pasted in | 3 out of 3 |

> Check whether the model lacked the facts before you change the model.

### Quick quiz

**Q5.** The chat invents a refund policy. What do you try first?

- A. Fine-tune the model on our past chats
- B. Put our policy into the question
- C. Move to a more expensive model

<details>
<summary>Answer</summary>

**B.** The model never saw our policy. Giving it the policy is quick, cheap and easy to undo.
</details>

**Q6.** Put these in the order you should try them: fine-tuning, prompting, retrieval.

<details>
<summary>Answer</summary>

**Prompting, then retrieval, then fine-tuning.** Quickest and easiest to undo first.
</details>

---

## 5. Tokens and cost

A **token** is a piece of a word. "biryani" may be two or three tokens.

- 100 tokens is about 75 English words. Numbers, codes, Hindi and Hinglish use more.
- Hosted models charge for **tokens in** (what you send) and **tokens out** (what it writes).
- Writing costs about 8 times more than reading.

```text
cost per day = calls per day x (tokens in x price in + tokens out x price out) / 1,000,000
```

### Worked example

2 lakh review labels a day on gpt-5-nano. 40 tokens in, 2 tokens out. Prices: $0.05 in and $0.40 out per million
tokens.

```text
200,000 x (40 x 0.05 + 2 x 0.40) / 1,000,000 = $0.56 a day
```

### Demo: one lakh calls

| Job | gpt-5-nano | gpt-5 |
| --- | --- | --- |
| Review, one-word answer | $0.27 | $6.75 |
| Review, answer with a reason | $1.87 | $46.62 |

- The biggest model costs **25 times** the smallest.
- Asking for a reason made the bill about **7 times** bigger.

Prices were checked on 10 Dec 2026. Confirm them before you quote them.

### Quick quiz

**Q7.** Which costs more: 100 tokens going in, or 100 tokens coming out?

<details>
<summary>Answer</summary>

**Coming out.** About 8 times more.
</details>

**Q8.** A model costs $1 per million tokens in and $4 per million out. Your feature makes 1,000 calls a day, with
100 tokens in and 50 out each. What is the cost per day?

<details>
<summary>Answer</summary>

```text
1,000 x (100 x 1 + 50 x 4) / 1,000,000
= 1,000 x 300 / 1,000,000
= $0.30 a day
```
</details>

**Q9.** Your manager asks for a one-line reason with every label. What do you ask back?

<details>
<summary>Answer</summary>

**"Who reads it?"** If nobody does, you pay about 7 times more for nothing.
</details>

---

## Break (15 minutes)

---

## 6. The context window

The **context window** is the most text, counted in tokens, that a model can read in one call. It holds your
question, the facts you add, **and** the answer.

Think of a whiteboard of fixed size. What doesn't fit is never read.

Two traps:

1. The model card says "128,000 tokens". The tool you use may run it with far less. Ollama's default is 4,096.
2. Text that doesn't fit can be **cut off without any error**. The answer still comes back.

A bigger window needs more memory and makes every call slower. So we don't send everything. We send the few
paragraphs that matter. That is retrieval.

### Demo: find the problem in a 400-order log

| | Tokens read | Answer |
| --- | --- | --- |
| Regular code | all of it | Order 50006 |
| AI, default window | 2,050 of 7,737 | "50400" (wrong) |
| AI, a 16,384-token window | 7,737 of 7,737 | Order 50006 |

> Check how many tokens the model actually read, not what the model card promises.

### Quick quiz

**Q10.** We send 7,737 tokens to a model that runs with a 4,096-token window. What happens?

- A. An error tells us the text is too long
- B. It reads everything anyway
- C. It reads only part, and answers without any warning

<details>
<summary>Answer</summary>

**C.** It read 2,050 of 7,737 tokens and gave a wrong answer. Hosted APIs often return an error instead, so check
how your tool behaves.
</details>

**Q11.** Why not set the window to the biggest size every time?

<details>
<summary>Answer</summary>

It needs much more memory and makes every call slower. Send only what is needed.
</details>

---

## 7. Picking a model on evidence

Four things decide the choice:

| Factor | The question | How we measure it |
| --- | --- | --- |
| Capability | Does it get my job right? | A score on my own questions, against a pass mark |
| Cost | What will it cost per day? | The formula from topic 5 |
| Latency | How long do I wait? | Time per answer |
| Context window | Will my input fit? | Tokens actually read |

**Latency** is the time you wait for an answer.

### Demo: label 10 reviews, 3 times each (30 answers). Pass mark: 90%

| Model | Download | Right answers | Time per answer | Result |
| --- | --- | --- | --- | --- |
| Regular code | - | 6 out of 10 | 0.007 ms | - |
| llama3.2:1b | 1.3 GB | 24 out of 30 | 45 ms | FAIL |
| llama3:8b | 4.7 GB | 24 out of 30 | 109 ms | FAIL |
| llama3.1:8b | 4.9 GB | 27 out of 30 | 171 ms | PASS |

- The 1.3 GB model tied with the 4.7 GB one. Bigger did not mean better.
- The only PASS is also the slowest.
- The 1B model's mistakes changed from run to run. llama3:8b made the same two mistakes every time.

> Choose the cheapest model that passes your own test, at a speed the job can afford.

### Quick quiz

**Q12.** The pass mark is 90% on 30 answers. How many must be right?

<details>
<summary>Answer</summary>

**27.** (90% of 30.) Only llama3.1:8b got there.
</details>

**Q13.** 2 lakh reviews a day, nobody waits for the answer. Does the 171 ms matter?

<details>
<summary>Answer</summary>

**Hardly.** Nobody is waiting, so the score decides. For a customer waiting in a chat, 171 ms plus everything else may
matter more. The job decides.
</details>

---

## 8. Easy and hard choices to undo

Prices fall, models get retired, new ones arrive. Make each choice cheap to change.

| Easy to undo | Hard to undo |
| --- | --- |
| The model name in one setting | A fine-tuned model: it only works for one base model |
| Prompts kept in files, with a score | Code that uses one provider's special features everywhere |
| One helper (`llm.py`) that every call goes through | Customer data already sent to a provider |
| Trying a hosted model first, then moving to open-weight | Stored results that only one model can read (L2) |

### Quick quiz

**Q14.** Easy or hard to undo? Say which for each.

1. The model name in a config file
2. Sending customer chats to a hosted provider
3. A model fine-tuned on our data

<details>
<summary>Answer</summary>

1. **Easy.** One line.
2. **Hard.** You can't take the data back.
3. **Hard.** It is tied to one base model.
</details>

---

## The four ideas to keep

1. A model predicts text. It can't calculate reliably, and it doesn't know your data unless you give it the facts.
2. You pay per token, in and out. Estimate the cost per day before you choose.
3. Check the context window you actually get. Text that doesn't fit can be cut off without any error.
4. Choose on a score from your own job, and keep the choice easy to undo.

## Words from today

| Word | Meaning in one sentence |
| --- | --- |
| Foundation model | A large, general-purpose LLM that you use for many different jobs |
| Hosted / open-weight model | Rented by the call from a provider / downloaded and run on your own machines |
| Token | A piece of a word: the unit models read, write and charge for |
| Context window | The most tokens a model can read in one call, including its answer |
| Latency | How long you wait for an answer |
| Retrieval | Finding the right facts and putting them in the question |

## Exit quiz: 5 questions, one minute each

1. Name one thing a model can't do reliably.
2. What does the cost per day depend on? (Three things.)
3. What can happen to text that doesn't fit in the context window?
4. A 1.3 GB model and a 4.7 GB model both score 24 out of 30. Does the bigger one win?
5. Which is easier to undo: changing a model name in a setting, or fine-tuning?

<details>
<summary>Answers</summary>

1. Exact arithmetic, or knowing your own data (any one).
2. Calls per day, tokens per call, and the price per token.
3. It can be cut off without any error.
4. No. They tie on score. Choose on speed and cost, and check the pass mark.
5. The model name in a setting.
</details>

## Tomorrow

We use today's numbers to choose a model for three jobs, and defend each choice on cost, latency and risk. Details in
the [exercise brief](../lab/README.md).
