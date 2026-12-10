# M2 use cases: choosing a model

Small, everyday jobs where the choice of model, or of no model, matters. UC-2-1 and UC-2-2 run in
[examples/01-choosing-a-model](examples/01-choosing-a-model/). UC-2-3 to UC-2-5 are the three jobs in the
[model selection exercise](lab/README.md).

| Use case | App | Where it's used |
| --- | --- | --- |
| UC-2-1 Add up a bill | Food delivery | Step 1 |
| UC-2-2 Answer from our own refund policy | Food delivery | Steps 1, 2 and 4 |
| UC-2-3 Label 2 lakh reviews a day | Food delivery | Steps 3 and 5, selection exercise |
| UC-2-4 Suggest a refund for a complaint | Food delivery | Selection exercise |
| UC-2-5 Draft a reply in a bank's support chat | Banking | Selection exercise |

## UC-2-1: Add up a bill

**Module / session:** M2, Thu 10 Dec 2026

**The situation:** a food delivery app shows the total of each order before payment. An 8-item order has quantities
and prices, and the total has to be exact.

| | How it works | Where it fails |
| --- | --- | --- |
| Regular code | `sum(quantity * price)` | Never, for this job |
| AI code | Ask the LLM for the total | Right 1 time out of 5 when asked for the number only |

**What makes it tricky:** the AI's wrong totals look just as confident as its right ones.

**What can go wrong:** the customer is charged Rs 2599 for a Rs 1720 order.

**How we know it works:** 100% exact, every time. Only regular code gets there.

**Questions for the room:**

1. The AI was right when it showed its working. Would you use it then? What would that cost per lakh orders?
2. Where else in your current project is there arithmetic that an AI should never do?

## UC-2-2: Answer from our own refund policy

**Module / session:** M2, Thu 10 Dec 2026

**The situation:** a customer asks the support chat "My food arrived 40 minutes late. Can I get my money back?" Our
policy says no money back for late food, but a Rs 50 apology coupon.

| | How it works | Where it fails |
| --- | --- | --- |
| Regular code | Look up the rule for "late" | Only works if the question fits one of our topics |
| AI code | Ask the LLM, with our policy in the question | Without the policy it invents one. With a long manual, the policy may be cut off |

**What makes it tricky:**

- The model has never seen our policy, but it answers anyway.
- Pasting the whole help centre into every question doesn't fit in the context window, and costs tokens.

**What can go wrong:** the chat promises a full refund that the policy doesn't allow.

**How we know it works:** the answers match our policy in at least 9 out of 10 test questions.

**Questions for the room:**

1. The policy is 3 lines today. What changes when it's 80 pages?
2. Who updates the answer when the policy changes: the developer, the model, or the policy team?

## UC-2-3: Label 2 lakh reviews a day

**Module / session:** M2, Fri 11 Dec 2026 (selection exercise)

**The situation:** a food delivery app labels every review positive or negative, so restaurants see their unhappy
customers first. About 2 lakh (200,000) reviews arrive a day. Labels can wait a few minutes.

| | How it works | Where it fails |
| --- | --- | --- |
| Regular code | Count good and bad words | 6 out of 10 on our test reviews |
| AI code | Ask an LLM for one word | 24 to 27 out of 30, depending on the model |

**What makes it tricky:**

- The volume: a small cost per call becomes a big cost per month.
- A wrong label is annoying, not dangerous.

**Numbers for the exercise:** about 40 tokens in and 2 tokens out per review with a one-word answer. About 40 out if
you ask for a reason.

**What can go wrong:** a restaurant misses an angry customer because the review was labelled positive.

**How we know it works:** at least 90% right on the 10 test reviews, 3 runs each (step 5).

**Questions for the room:**

1. Does a person wait for this answer? What does that mean for latency?
2. Would you pay for a reason with every label? What would it add per day?

## UC-2-4: Suggest a refund for a complaint

**Module / session:** M2, Fri 11 Dec 2026 (selection exercise)

**The situation:** the AI reads a complaint and suggests a refund, and rules in code check it before money moves (as
in M1 step 4). About 20,000 complaints arrive a day. The customer is waiting for a reply in the app.

| | How it works | Where it fails |
| --- | --- | --- |
| Regular code | Rules: never more than the order total, over Rs 500 goes to a person | Can't read a messy complaint |
| AI code | The LLM reads the complaint and suggests an amount | Can be wrong, or tricked by what the customer writes |

**What makes it tricky:**

- Real money moves. One wrong refund can cost more than a day of model calls.
- The customer is waiting, so the answer should come in a few seconds.

**Numbers for the exercise:** about 150 tokens in (the refund rule plus the complaint) and 10 tokens out (a small JSON
answer) per complaint.

**What can go wrong:** the app pays Rs 360 on a Rs 300 order, or nothing for a missing meal.

**How we know it works:** no refund above the order total, ever, and at least 9 out of 10 test complaints get the
right amount.

**Questions for the room:**

1. Is the model's price the big number here, or is the cost of a mistake?
2. Which of your safety rules would still hold if you switched to a cheaper model?

## UC-2-5: Draft a reply in a bank's support chat

**Module / session:** M2, Fri 11 Dec 2026 (selection exercise)

**The situation:** a mid-size bank wants the AI to draft replies in its support chat. A support agent reads each
draft and sends it, or edits it first. About 50,000 chats a day. The messages include account details.

| | How it works | Where it fails |
| --- | --- | --- |
| Regular code | Canned replies picked by keywords | Sounds robotic, and misses most real questions |
| AI code | The LLM drafts a reply from the chat and the bank's help pages | Can state a wrong fee or rule, and sees customer data |

**What makes it tricky:**

- Customer data: sending it to a hosted provider needs the bank's approval and a data agreement.
- The agent is waiting: a draft that takes 10 seconds is no help.
- The model needs the bank's own rules (step 2), so each question carries help-page text.

**Numbers for the exercise:** about 800 tokens in (the chat plus the relevant help-page text) and 150 tokens out per
draft.

**What can go wrong:** the agent, under time pressure, sends a draft that quotes the wrong fee.

**How we know it works:** agents send at least 7 out of 10 drafts with no edits, and no draft states a rule that
isn't in the help pages.

**Questions for the room:**

1. Hosted or open-weight: what does the bank's data rule decide before you even look at scores?
2. The agent checks every draft. Does that let you use a cheaper model?
