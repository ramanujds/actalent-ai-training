# Walkthrough 03: AI Makeover homework

| | |
| --- | --- |
| Covers | [AI Makeover homework](../lab/) |
| Module | M1 AI-native engineering principles |
| Session | Launched Session 1, Wed 9 Dec 2026, 10:45; presented Session 2, Thu 10 Dec 2026, 08:35 |
| Time | 10 minutes in class, about 30 minutes homework |

This guide helps your team fill in the [AI Makeover sheet](../lab/template.md). It asks questions; the answers are
yours.

## Step 1: Pick the app (2 min)

**Goal:** an app someone in your team can draw from memory.

**Do:** each person names one app in 10 seconds. Pick the one where a mistake would matter to a real user.

**Check:** can you say in one sentence what it does and who uses it? If not, pick another.

## Step 2: Draw it today (3 min)

**Goal:** 4 to 6 boxes, from what the user does to what the app does.

**Expect:** something like this, for a food delivery app before any AI:

```mermaid
flowchart LR
    A["Customer complains"] --> B["Agent reads it"] --> C["Agent decides the refund"] --> D["Refund paid"]
```


**Check:** every box has a verb ("check", "send", "pay"), not a team name.

## Step 3: Add the AI (5 min)

**Goal:** one place where AI would really help.

**Check:** can you finish these two sentences? "The AI reads ..." and "The AI produces ..." If the answer is "insights",
be more specific.

## Step 4: What could it get wrong? (homework)

**Goal:** one mistake, described the way a user would notice it.

**Check:** remember message B. The AI didn't crash; it gave a confident, wrong refund. What is the confident, wrong
answer in your app?

## Step 5: One rule in code (homework)

**Goal:** a rule that keeps the user safe **even when the AI is wrong**.

**Check:**

- Could a developer write it as an `if` statement? "Tell the AI to be careful" is a request, not a rule.
- If a person checks something, remember the 60-second approver: how many items a day, and how many seconds each?

## Step 6: Practise (homework)

**Goal:** 3 minutes, practised once with a timer.

**Expect:** the app in one sentence, where the AI goes, what it could get wrong, your rule.

**Check:** bring the sheet (a photo is fine) on Thursday at 08:30.
