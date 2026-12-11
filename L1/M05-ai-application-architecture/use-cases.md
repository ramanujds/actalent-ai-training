# M5 use cases: the layers, and where things go wrong

Small, everyday jobs where the way the app is put together decides how slow, how costly and how safe the AI part
is. UC-5-1 to UC-5-3 run in [examples/01-follow-the-message](examples/01-follow-the-message/). UC-5-4 is covered in
notes only. UC-5-5 is the [architecture read](lab/README.md).

| Use case | App | Where it's used |
| --- | --- | --- |
| UC-5-1 Where does the customer's wait go? | Food delivery | Step 1 |
| UC-5-2 Remember what the customer said | Food delivery, support chat | Step 2 |
| UC-5-3 The order database stops answering | Food delivery | Step 3 |
| UC-5-4 Summarise a failed build | Developer tools | Recap (notes) |
| UC-5-5 Review the refund helper, version 2 | Food delivery, chat and email | Architecture read |

## UC-5-1: Where does the customer's wait go?

**Module / session:** M5, Sat 12 Dec 2026

**The situation:** the refund helper from M4 answers in about a second. The team wants it faster and cheaper, and
has ideas for every part: cache the database, shorten the prompt, rewrite the checker. Which part is worth the work?

| | How it works | Where it fails |
| --- | --- | --- |
| Regular code | Looks up the order and applies the rules | 30 requests in 0.26 ms, 0 tokens. 24 of 30 right |
| AI code | Context, prompt, model, then the check and the payment, each step timed | The model is over 99.9% of the time and all of the tokens. A retry doubles a request's time and cost |

**What makes it tricky:**

- Developers tune what they know: the database, the code. Here those are a fraction of a millisecond.
- The cost is per call, so every retry and every extra token is paid again on every request.

**What can go wrong:** a week spent caching a 3 ms database call, while each answer still takes a second and costs
the same.

**How we know it works:** the time and tokens of each layer, added up over 30 requests.

**Questions for the room:**

1. Before the run: which layer do you think takes the most time? The second most?
2. You must make the helper twice as fast. Which three things could you change?

## UC-5-2: Remember what the customer said

**Module / session:** M5, Sat 12 Dec 2026

**The situation:** the refund helper becomes a support chat. The customer reports one missing item, then another,
then asks for the final amount. The helper must say the total refund after each message.

| | How it works | Where it fails |
| --- | --- | --- |
| Regular code | Each message is a stateless request. The app keeps the running total, like a session | Right on all four turns: 250, 310, 355, 355 |
| AI code | Stateless: each message sent alone. Stateful: the app sends the whole chat again each time | Stateless 6 of 20 right, the last turn 0 of 5. Stateful 10 of 20, tokens 178 to 290 a turn, the last turn still 0 of 5 |

**What makes it tricky:**

- The model remembers nothing between calls. "Stateful" means your app sends the memory again, and pays for it.
- Even with the whole chat, the AI has to add up the total itself, and it got it wrong.

**What can go wrong:** "What is the final amount?" gets Rs 0, or Rs 400 (the whole order) instead of Rs 355.

**How we know it works:** right totals per turn over 5 runs, and the tokens read per turn.

**Questions for the room:**

1. Where does your web app keep a logged-in user's cart between two requests?
2. Which part of this chat should the code keep, and which part should the AI read?

## UC-5-3: The order database stops answering

**Module / session:** M5, Sat 12 Dec 2026 (the "what breaks" step)

**The situation:** during a short outage, the order database doesn't answer for 4 of 10 orders. Every other part of
the app works.

| | How it works | Where it fails |
| --- | --- | --- |
| Regular code | Needs the order, so it raises `DatabaseDown` | Fails loudly: an error someone sees. Nobody is paid wrongly |
| AI code | Weak design: ask the model anyway, pay any answer with the right shape. Safe design: no order, no model call, a person | Weak: 9 of 12 paid wrong, 0 blocked, 0 errors. Safe: 12 to a person, 0 model calls |

**What makes it tricky:**

- The failure is in the context layer, and it shows up as a wrong answer from the model layer.
- The model can't tell you that a fact is missing. It answers anyway, in a perfect shape.

**What can go wrong:** Rs 40 for Rs 240 of lassis, Rs 0 for a whole wrong order of Rs 900, and every log line says
"paid".

**How we know it works:** paid right, paid wrong and sent to a person, for the requests without an order, in each
design.

**Questions for the room:**

1. In your code, what happens today when a downstream service times out?
2. Why is an exception better than a confident guess here?

## UC-5-4: Summarise a failed build

**Module / session:** M5, Sat 12 Dec 2026 (notes only)

**The situation:** when a CI build fails, a bot reads the build log, asks an AI for a two-line summary of what
broke, and posts it in the team's chat. Builds fail about 40 times a day.

| | How it works | Where it fails |
| --- | --- | --- |
| Regular code | Searches the log for `ERROR` and `FAILED` and posts the first matching lines | Finds the line, can't say what it means. Long stack traces fill the channel |
| AI code | Context: the end of the log. Prompt: "summarise what broke". Model. Code: post to chat | If the log download fails, the AI summarises an empty log, confidently. A 50,000-line log costs more than the rest of the month |

**What makes it tricky:**

- The same four layers: the log is the context, the post is the code that acts.
- The weak points are the same as the refund helper's: a failed fetch, too much context, no time limit.

**What can go wrong:** the channel says "Build failed: a flaky network test" when the log never arrived. Someone
re-runs the build instead of fixing the bug.

**How we know it works:** for 20 past failed builds, count how many summaries name the real cause, and the tokens per
summary.

**Questions for the room:**

1. Which layer would you check first if the summaries were wrong? If they were slow?
2. What should the bot post when it can't fetch the log?

## UC-5-5: Review the refund helper, version 2

**Module / session:** M5, Sat 12 Dec 2026 (architecture read, the Weakest Link)

**The situation:** a team proposes the refund helper for the app's chat and the support inbox: two services, a
context builder, a hosted model, a checker and automatic payment. It worked in their demo, and nobody saw an error.

| | How it works | Where it fails |
| --- | --- | --- |
| Regular code | The services, the checker and the payment are all regular code | 6 planted weak points, in every layer |
| AI code | One call to `gpt-5` with schema mode and temperature 0 | The model call itself is fine. The weak points are around it |

**What makes it tricky:**

- Some parts look worrying and are fine (a 3 ms database call). Some look fine and lose money.
- A weak point counts only if you can say what the customer sees.

**What can go wrong:** the design ships, and wrong refunds are paid without an error, chats are lost under load,
and the bill grows with every message.

**How we know it works:** weak points found out of 6, each with the layer, what the customer sees and a number from
this week's runs.

**Questions for the room:**

1. Which weak point would a customer notice first? Which one would nobody notice?
2. You can fix only one. Which one, and why?
