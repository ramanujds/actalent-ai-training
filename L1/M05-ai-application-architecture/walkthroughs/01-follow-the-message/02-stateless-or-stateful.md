# Step 2: Stateless or stateful?

> [Back to index](README.md) · Previous: [Step 1](01-follow-the-message.md) · Next: [Step 3: When a layer fails](03-when-a-layer-fails.md)

| | |
| --- | --- |
| Script | [02_stateless_or_stateful.py](../../examples/01-follow-the-message/02_stateless_or_stateful.py) |
| The job | A support chat: four messages about one order, the total refund after each |
| Time | 20 minutes |

## Goal

See that the model remembers nothing between calls, what it costs to make it "remember", and where the memory should
live.

## Why this matters

Chat looks like the model remembers you. It doesn't. A **stateless** app keeps nothing between two requests. A
**stateful** app keeps something, such as the conversation so far. Every model call is stateless: if the app wants
the model to know what was said, the app sends it again.

## The job

Order FD-1001: a biryani at Rs 250, a raita at Rs 60, two gulab jamuns at Rs 45.

| Turn | The customer writes | Right total |
| --- | --- | --- |
| 1 | My biryani never arrived. | 250 |
| 2 | The raita was missing too. What is my total refund now? | 310 |
| 3 | Sorry, one gulab jamun was also missing. What is the total now? | 355 |
| 4 | Thanks. What is the final amount you will refund? | 355 |

Two designs, each run 5 times:

| Design | What the app sends with each message |
| --- | --- |
| Stateless | The rules, the order and this message only |
| Stateful | The rules, the order, the **conversation history** (every earlier message and answer) and this message |

**Guess first:** what will the stateless design say on turn 4?

## The code to look at

The only difference is `history`:

```python
answer = llm.ask(message, system=SYSTEM, format=SCHEMA, history=history if stateful else None)
if stateful:  # the app keeps the conversation, and sends it again next time
    history += [{"role": "user", "content": message}, {"role": "assistant", "content": answer}]
```

## Run it

```bash
uv run 02_stateless_or_stateful.py --replay
uv run 02_stateless_or_stateful.py
```

## Expected output

```text
  Turn  The customer writes                                                Right   Stateless                 Stateful
  1     My biryani never arrived.                                            250   250, 250, 250, 250, 250   250, 250, 250, 250, 250
  2     The raita was missing too. What is my total refund now?              310   410, 340, 290, 400, 310   310, 310, 310, 310, 310
  3     Sorry, one gulab jamun was also missing. What is the total now?      355   45, 45, 90, 0, 15         395, 395, 310, 395, 395
  4     Thanks. What is the final amount you will refund?                    355   0, 0, 0, 0, 0             400, 400, 310, 400, 400

                                               Stateless      Stateful
  Right totals                                   6 of 20      10 of 20
  Right on the last turn                         0 of 5       0 of 5
  Tokens the model read, turn 1                      178           178
  Tokens the model read, turn 2                      186           216
  Tokens the model read, turn 3                      188           256
  Tokens the model read, turn 4                      182           290
  Tokens for the whole chat                          734           940

Regular code, each message alone:                  250, 60, 45, 0
Regular code, the app keeps the total (a session): 250, 310, 355, 355
```

## What to notice

| What you see | What it means |
| --- | --- |
| Stateless, turn 4: 0 five times | Sent alone, "What is the final amount?" has nothing to go on |
| Stateless, turn 3: 45, 45, 90, 0, 15 | It priced the gulab jamun alone. It never saw turns 1 and 2 |
| Stateful, turn 2: 310 five times | With the history, it knew about the biryani |
| Stateful, tokens 178 to 290 | Every turn resends everything said so far. You pay for it again on every call |
| Stateful, turn 4: 400 | Even with the history, the AI added up wrong: Rs 400 is the whole order |
| Regular code with a session: all right | The app kept the total as data, and code did the sum |

You already know this pattern. HTTP is stateless too: your web app keeps the cart in a session or a database, and
your code adds it up. Do the same with an AI app: the state lives in your app, never in the model.

> The model remembers nothing. State lives in your app, as data, and code does the sums.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| Your stateful run gets turn 4 right | Live runs vary | Run it twice more. Count, don't trust one run |
| The stateful tokens grow faster than shown | A longer answer in an earlier turn | Expected: the history is whatever was said |

## Check your understanding

1. A chat has 20 messages. How many times does the app pay for the first message?

   <details><summary>Answer</summary>

   20 times: it is sent again with every message. That's why long chats cost more per message than short ones.

   </details>

2. Where would you keep the conversation if your chat service runs on 3 servers behind a load balancer?

   <details><summary>Answer</summary>

   In a store all 3 servers share, such as a database or Redis, keyed by the conversation id. If each server keeps
   it in its own memory, the next message may land on a server that has never seen the chat.

   </details>

3. Which part of this chat should the code keep, and which part should the AI read?

   <details><summary>Answer</summary>

   The code keeps the facts that matter for money: which items were refunded and the running total. The AI reads
   each new message and says what it adds. Then code does the sum and the checks.

   </details>

Next: **[Step 3: When a layer fails](03-when-a-layer-fails.md)**.
