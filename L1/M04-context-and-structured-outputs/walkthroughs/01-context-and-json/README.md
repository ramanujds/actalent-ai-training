# Walkthrough: Context and JSON

A step-by-step guide to running [Example 01: Context and JSON](../../examples/01-context-and-json/README.md), with a
plain explanation of what each step shows and the output you should expect.

| | |
| --- | --- |
| Module | M4 Context engineering and structured outputs |
| Session | Sat 12 Dec 2026 (Session 4), 10:00-13:00 IST |
| Time | About 2 hours for all steps, or 15-30 minutes per step |
| You write | No code. You run small programs, read their output and a few lines of their code |

## What you'll see

In M3 we made a prompt that works every time. Now the complaints don't say what things cost, and the answer goes to
a refund service that moves money. Each step asks one question about **what goes in** (the facts) or **what comes out**
(the shape of the answer), and answers it with a number.

```mermaid
flowchart LR
    S1["1. Which facts<br/>do we send?"] --> S2["2. Three ways<br/>to get JSON"]
    S2 --> S3["3. Perfect shape,<br/>wrong facts"]
    S3 --> S4["4. Check at<br/>the boundary"]
```

## Before you start

- Do the one-time setup in the [repo README](../../../../README.md). You only need **uv** for replay mode.
- A live model is optional: [Ollama](https://ollama.com/download) 0.5 or later, with `llama3.1:8b`.
- Every step works in **replay mode** (`--replay`), with answers recorded on a real model.

## The steps

| Step | File | What you'll see | Time |
| --- | --- | --- | --- |
| 0 | [00-before-you-start.md](00-before-you-start.md) | The job, the app's data and the refund service | 10 min |
| 1 | [01-which-facts.md](01-which-facts.md) | Four choices of context, scored: the right facts, not all the facts | 30 min |
| 2 | [02-three-ways.md](02-three-ways.md) | Ask nicely, JSON mode and schema mode: how many answers the service accepts | 30 min |
| 3 | [03-shape-not-facts.md](03-shape-not-facts.md) | What breaks: every answer accepted, most of them wrong | 15 min |
| 4 | [04-check-at-the-boundary.md](04-check-at-the-boundary.md) | Rules in code, one retry, and a person for the rest | 30 min |
| 5 | [05-recap.md](05-recap.md) | The habits to keep, discussion questions and things to try | 10 min |

## How each step page works

The same parts as in M1 to M3: **Goal**, **Why this matters**, **The job**, **The code to look at**, **Run it**,
**Expected output**, **What to notice**, **Common problems** and **Check your understanding**.

## Getting the most out of it

- **Guess before you run.** Before each table appears, write down what you expect.
- **Read the wrong answers, not only the score.** They show which fact is missing.
- **Step 3 is the one to remember.** A perfect shape tells you nothing about the facts inside it.
- **Step 4 is your lead-in to the lab.** After lunch you build the same check into a helper of your own.

Start here: **[Step 0: Before you start](00-before-you-start.md)**.
