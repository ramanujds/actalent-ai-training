# Homework: AI Makeover

| | |
| --- | --- |
| Module | M1 AI-native engineering principles |
| Launched | Session 1, Wed 9 Dec 2026, 10:45-10:57 IST |
| Presented | Session 2, Thu 10 Dec 2026, 08:35-09:10 IST, 3 minutes per team |
| Team | Your Tiffin League team |
| League points | 10 for the best presentation (room vote) |

## Objective

Give an app you know an AI makeover: decide where the AI goes, name one thing it could get wrong, and write **one
rule in code** that keeps users safe when it does.

**You're done when** your one-page [AI Makeover sheet](template.md) has all three answers, and your rule is something
a developer could write as an `if` statement.

Every makeover has the same shape:

```mermaid
flowchart LR
    U["What the user does"] --> AI["The AI<br/>reads something, produces something"]
    AI --> R{"Your rule in code<br/>works even if the AI is wrong"}
    R -->|"safe"| A["The app acts"]
    R -->|"not safe"| P["Blocked, or sent to a person"]
```

## Time box

- 10 minutes in class: pick the app and decide where the AI goes.
- About 30 minutes as homework: finish the sheet and practise your 3 minutes once.

## Starting point

- One [AI Makeover sheet](template.md) per team.
- Today's refund helper as the example of a finished answer:

  | Question | Tiffin Rocket's answer |
  | --- | --- |
  | Where does the AI go? | It reads complaints and proposes the refund |
  | What could it get wrong? | It refunds Rs 409 for a missing Rs 60 Coke |
  | Rule in code | `if refund > orderTotal: reject`. Refunds over Rs 500 go to a person |

- Pick an app someone in your team knows well: one you work on, or one you use every day (banking, shopping, travel,
  HR, ticketing).

## Steps

1. **Pick the app** (2 min). One sentence: what it does and who uses it.
2. **Draw it today** (3 min). 4 to 6 boxes, from what the user does to what the app does.
3. **Add the AI** (5 min). Pick **one** place where AI would really help. Say what it reads and what it produces.
   "AI for insights" is too vague; "AI reads the support email and picks the right team" is good.
4. **What could it get wrong?** (homework) Write one mistake the AI could make, the way a **user** would notice it.
5. **One rule in code** (homework) that makes that mistake safe. It must not depend on the AI behaving well. Then
   decide: does a person check anything? If yes, which items, and how many a day?
6. **Practise** (homework) your 3 minutes once, with a timer.

## Evidence to bring

- The finished sheet (a photo of a flipchart is fine) on Thursday at 08:30.
- Your 3-minute presentation.

## Stretch goal

Write 5 test messages for your AI, each with the right answer next to it. Make at least one of them tricky, like
message B. That is the start of your own evaluation.

## How the presentations are judged (room vote, 10 points)

Vote for the team whose makeover made you think differently about your own app. If it's a tie, the instructor picks
the one with the clearest rule in code.
