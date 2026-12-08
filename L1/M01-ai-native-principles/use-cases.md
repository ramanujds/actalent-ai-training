# M1 use cases: AI-native engineering principles

Two everyday apps for Session 1. UC-1-1 is the story the whole of L1 runs on. UC-1-2 is a second app for teams that
need one for their AI Makeover homework.

## UC-1-1: AI refund helper for a food delivery app

**Module / session:** M1, Session 1, Wed 9 Dec 2026 (used again in M2 to M5)

**The situation:** Tiffin Rocket, an invented food delivery app, gets about 2 lakh complaints a day. Today, support
agents read each one and decide the refund. The company wants an AI to read the complaint and propose the refund, so
small refunds are paid automatically.

```mermaid
flowchart LR
    C["2 lakh complaints a day"] --> AI["AI refund helper<br/>proposes a refund"]
    AI --> S{"Small refund?"}
    S -->|"yes"| P["Paid automatically"]
    S -->|"no"| A["Support agent decides"]
```

**What makes it tricky:**

- Customers write messily: angry, sarcastic, in Hinglish, with several prices in one message.
- The same message can get a different refund each time the AI reads it.
- A wrong refund looks exactly like a right one. Nothing crashes.

**What can go wrong, as a user sees it:**

| What goes wrong | What the user sees |
| --- | --- |
| The AI refunds the whole order for one missing Coke | Nothing. The company quietly loses money |
| The AI guesses the order number | The refund goes to someone else's order, or fails |
| The AI wraps its answer in a friendly sentence | The refund service can't read it; the customer waits |
| The vendor updates the model | Refunds that worked on Friday fail on Monday |

**How we know it works:** at least 9 out of 10 test messages get the right refund, in clean JSON, over several runs;
and no refund is ever bigger than the order total.

**Questions for the room:**

1. Which of these mistakes would your current tests catch?
2. If the AI is right 99% of the time, how many wrong refunds is that a day at 2 lakh complaints?

## UC-1-2: AI that sorts a bank's support emails

**Module / session:** M1, Session 1, Wed 9 Dec 2026 (AI Makeover example)

**The situation:** a mid-size bank's support inbox gets 8,000 emails a day. An AI reads each email and sends it to the
right team: cards, loans, accounts or fraud. Fraud emails must be answered within 1 hour; the others within 48 hours.

```mermaid
flowchart LR
    E["8,000 emails a day"] --> AI["AI picks a team"]
    AI --> C["Cards"]
    AI --> L["Loans"]
    AI --> AC["Accounts"]
    AI --> F["Fraud<br/>answer within 1 hour"]
```

**What makes it tricky:**

- A fraud report can look like a normal question ("there's a payment I don't recognise").
- Sending a fraud email to the wrong team costs the customer real money.

**What can go wrong, as a user sees it:** "I reported my card stolen and nobody called me for two days."

**How we know it works:** on 100 test emails with known teams, every fraud email reaches the fraud queue, and at least
90% of the others reach the right team.

**Questions for the room:**

1. Which rule in code would make sure fraud emails are never missed, even when the AI is wrong?
2. Is it worse to send a normal email to fraud, or a fraud email to normal? Why?
