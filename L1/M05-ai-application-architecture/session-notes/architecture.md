# M5: The layers, and where things go wrong

Sat 12 Dec 2026, 15:15-17:15 IST

| Time | Topic |
| --- | --- |
| 15:15 | 1. Four layers |
| 15:25 | 2. Follow the message: the stopwatch and the taxi meter |
| 15:35 | 3. Draw Your Machine |
| 15:50 | 4. Stateless or stateful? |
| 16:05 | 5. What breaks: one layer fails |
| 16:15 | 6. The Weakest Link |
| 17:15 | Gate 1 briefing and recap |

Quizzes are marked **Quick quiz**. Click "Answer" to open the answer after the room has voted.

---

## 1. Four layers

Your refund helper from the context lab has four parts. Each one is a **layer**: a part with one job, that you can
time, test and change on its own.

| Layer | Its job | In your helper |
| --- | --- | --- |
| **Prompt** | How we ask | The rules and the format line (M3) |
| **Context** | Which facts we send | `order_text()`: this order (M4) |
| **Model** | Reads, and writes an answer | `llama3.1:8b`, schema mode |
| **Code** | Everything else | Receive, check, retry once, pay or a person (M4) |

```mermaid
flowchart LR
    C[Complaint] --> X[Context]
    X --> P[Prompt]
    P --> M[Model]
    M --> K[Code: check]
    K -->|pass| Pay[Code: pay]
    K -->|blocked| P
    K -->|blocked twice| H[A person]
```

You already build apps in layers: controller, service, repository. Same idea. The new layer is the model, and it
behaves like no other: slow, paid per call, and sometimes wrong without an error.

### Quick quiz

**Q1.** Which layer does each belong to?

- A. "Late or cold food gets no refund." in the prompt text
- B. Looking up order FD-1001 in the database
- C. Refusing a refund above Rs 1,000 without a person
- D. Choosing `gpt-5-mini` instead of `gpt-5`

<details>
<summary>Answer</summary>

A: prompt. B: context. C: code. D: model.
</details>

---

## 2. Follow the message: the stopwatch and the taxi meter

One complaint through every layer. The stopwatch is the time. The taxi meter is the tokens, and what they cost.

**Guess first:** which layer takes the most time? Which one costs the most?

```text
  Layer    What happened                                                           Time   Tokens
  Context  looked up order FD-1001 in the database                              0.02 ms
  Prompt   built the prompt: rules, format, facts, complaint                    0.00 ms
  Model    asked the model (llama3.1:8b, schema mode)                             1.1 s   158 in, 14 out
  Code     checked Rs 250, missing_item: shape and rules: pass                  0.01 ms
  Code     paid Rs 250                                                          0.00 ms
```

The wait between sending a request and getting the answer is its **latency** (M2).

### Demo: 30 requests

| Layer | Total time | Share | Tokens |
| --- | --- | --- | --- |
| Context | 0.21 ms | under 0.1% | - |
| Prompt | 0.01 ms | under 0.1% | - |
| **Model, 33 calls** | **25.4 s** | **over 99.9%** | **5,110 in, 506 out** |
| Code | 0.15 ms | under 0.1% | - |

- 33 calls for 30 requests: 3 were blocked by the check and asked again. Each retry is a second taxi ride.
- 1 lakh complaints on a hosted model: $7.63 on `gpt-5-mini`, $38.16 on `gpt-5`.
- Regular code, the same 30 requests: 0.26 ms, 0 tokens.

> Time and money pile up in the model layer. Count the calls and the tokens before you tune anything else.

### Quick quiz

**Q2.** Your manager wants the helper twice as fast. Which helps?

- A. Cache the database lookup
- B. A smaller or faster model, fewer tokens sent, fewer retries
- C. Rewrite the checker in a faster language

<details>
<summary>Answer</summary>

**B.** A and C speed up layers that take under 0.1% of the time. Nobody would feel it.
</details>

**Q3.** Why did the slowest request take 1.7 s when most took under 1 s?

<details>
<summary>Answer</summary>

The check blocked the first answer, so the model was asked again: two trips through the slowest layer. (And the
retry turned a right Rs 220 into a wrong Rs 0. A retry isn't free, and it isn't always better.)
</details>

---

## 3. Draw Your Machine

Teams, flipchart, 15 minutes.

1. Draw your refund helper from the context lab: one box per step, labelled with its layer.
2. **Follow the Message.** One person walks "Both my lassis were missing." through the drawing. The team calls out
   the stopwatch and the taxi meter at each box, using the cards.
3. Circle the box where the time goes. Circle the box that costs money. Star the box that moves money.

Cards on each table: the stopwatch and the taxi meter numbers from the recorded run.

---

## 4. Stateless or stateful?

The refund helper becomes a chat. Four messages about one order (biryani Rs 250, raita Rs 60, two gulab jamuns at
Rs 45):

| Turn | The customer writes | Right total |
| --- | --- | --- |
| 1 | My biryani never arrived. | 250 |
| 2 | The raita was missing too. What is my total refund now? | 310 |
| 3 | Sorry, one gulab jamun was also missing. What is the total now? | 355 |
| 4 | Thanks. What is the final amount you will refund? | 355 |

| Word | Meaning |
| --- | --- |
| **Stateless** | Keeps nothing between two requests |
| **Stateful** | Keeps something between requests, such as the conversation so far |
| **Conversation history** | The earlier messages, which the app sends to the model again with each new message |

The model is always stateless. Every call starts from nothing.

### Demo: two designs, 5 runs each

| | Stateless: each message alone | Stateful: the whole chat sent again |
| --- | --- | --- |
| Turn 2 (right: 310) | 410, 340, 290, 400, 310 | 310, 310, 310, 310, 310 |
| Turn 4 (right: 355) | 0, 0, 0, 0, 0 | 400, 400, 310, 400, 400 |
| Right totals | 6 of 20 | 10 of 20 |
| Tokens read, turn 1 to turn 4 | 178, 186, 188, 182 | 178, 216, 256, 290 |

Regular code, with the app keeping the running total (like a session): 250, 310, 355, 355. All right.

| You know it as | Here |
| --- | --- |
| HTTP is stateless | The model is stateless |
| The session or the cart, kept in a database or Redis | The conversation, kept by your app |
| Sum the cart in code, never in the browser | Keep the refund so far as data, and let code add it up |

> The model remembers nothing. State lives in your app, as data, and code does the sums.

### Quick quiz

**Q4.** Why does turn 4 cost 290 tokens with the history and 182 without?

<details>
<summary>Answer</summary>

The app sends the whole conversation again with every message. You pay for everything already said, on every turn.
A 20-message chat pays for the first message 20 times.
</details>

**Q5.** Your chat app runs on 3 servers behind a load balancer. Each server keeps its conversations in its own
memory. What does the customer see?

<details>
<summary>Answer</summary>

Their second message lands on a different server, which has never seen the first one: the helper "forgets" mid-chat.
A restart forgets every open chat. Keep the history in a shared store, keyed by conversation id.
</details>

---

## 5. What breaks: one layer fails

The order database stops answering for 4 of 10 orders. Every other layer works.

| Design | When the database doesn't answer |
| --- | --- |
| Weak | Ask the model anyway, with "Order details are not available right now." Pay any answer with the right shape |
| Safe | Stop. No model call. A person decides |

**Guess first:** in the weak design, how many of the 12 requests without an order raise an error?

### Demo

| Complaint | Right | Weak design paid | Safe design |
| --- | --- | --- | --- |
| Both my lassis were missing. | 240 | 40, 120, 80 | person x 3 |
| Everything in my order was wrong... | 900 | 120, 150, 0 | person x 3 |
| The delivery was an hour late... | 0 | 0, 0, 0 | person x 3 |
| I got the wrong drink. | 80 | 15, 30, 20 | person x 3 |

| 12 requests without an order | Weak | Safe |
| --- | --- | --- |
| Paid, wrong amount | 9 | 0 |
| Sent to a person | 0 | 12 |
| Errors, or blocked by the check | 0 | 0 |

Regular code: `DatabaseDown: The order database did not answer.` Loud.

The weak design's log for the lassis:

```text
  Context  looked up order FD-1003: the database did not answer
  Prompt   built the prompt: rules, format, facts, complaint
  Model    asked the model (llama3.1:8b, schema mode)
  Code     checked Rs 40, missing_item: shape only: pass
  Code     paid Rs 40
```

> A failure in one layer shows up in another, often as a confident answer. Stop it in the code layer.

### Quick quiz

**Q6.** Where did this failure start, and where did it show?

<details>
<summary>Answer</summary>

It started in the context layer (the database). It showed in the model layer's answer, and was paid by the code
layer. The model can't tell you a fact is missing: it answers anyway.
</details>

**Q7.** The late delivery got Rs 0 three times in the weak design: the right answer. Was the weak design right?

<details>
<summary>Answer</summary>

By luck. With no order it couldn't know the delivery was late. A right answer for the wrong reason still counts as a
weak point.
</details>

---

## 6. The Weakest Link

**The page:** the refund helper, version 2, in the app's chat and the support inbox. It worked in the team's demo.
Nobody saw an error.

| Time | What |
| --- | --- |
| 5 min | Brief. Read the page on your own |
| 25 min | Teams: name the layer of every box, find the weak points, rank your top three |
| 15 min | Reveal. 3 points for each real weak point, with what the customer sees and a number from this week |
| 10 min | Final round: "You can fix only one. Which one, and why?" |

Six weak points are planted. Some parts look worrying and are fine.

The brief: [lab/README.md](../lab/README.md). The page: [lab/architecture.md](../lab/architecture.md). The worksheet:
[lab/template.md](../lab/template.md).

---

## Wrap-up

> **The four ideas to keep**
>
> 1. Every AI app has the same four layers: prompt, context, model, and the code around them.
> 2. The time and the money pile up in the model layer. Count the calls and the tokens before you tune anything else.
> 3. The model remembers nothing. State lives in your app, as data, and code does the sums.
> 4. A failure in one layer shows up in another, often as a confident answer. Stop it in the code layer.

### Words from today

| Word | Meaning in one sentence |
| --- | --- |
| Architecture layer | A part of the app with one job (prompt, context, model or code) that you can time, test and change on its own |
| Latency (from M2) | How long the user waits between sending a request and getting the answer |
| Stateless | Keeps nothing between two requests |
| Stateful | Keeps something between requests, such as the conversation so far |
| Conversation history | The earlier messages of a chat, sent to the model again with each new message |
| Reference architecture | A drawing of a typical design, used as a starting point and to review against |
