# Walkthrough: Follow the message

A step-by-step guide to running [Example 01: Follow the message](../../examples/01-follow-the-message/README.md),
with a plain explanation of what each step shows and the output you should expect.

| | |
| --- | --- |
| Module | M5 AI application architecture |
| Session | Sat 12 Dec 2026 (Session 4), 15:15-16:15 IST |
| Time | About 1 hour 15 minutes for all steps, or 15-20 minutes per step |
| You write | No code. You run small programs, read their output and a few lines of their code |

## What you'll see

In M4 you built a refund helper with four parts. Now we look at it as an app: which part takes the time, which part
costs the money, who remembers the conversation, and what happens when one part fails. Each step answers one
question with a number.

```mermaid
flowchart LR
    S1["1. Where do the time<br/>and the money go?"] --> S2["2. Stateless<br/>or stateful?"]
    S2 --> S3["3. One layer<br/>fails"]
```

## Before you start

- Do the one-time setup in the [repo README](../../../../README.md). You only need **uv** for replay mode.
- A live model is optional: [Ollama](https://ollama.com/download) 0.5 or later, with `llama3.1:8b`.
- Every step works in **replay mode** (`--replay`), with answers recorded on a real model.

## The steps

| Step | File | What you'll see | Time |
| --- | --- | --- | --- |
| 0 | [00-before-you-start.md](00-before-you-start.md) | The helper cut into its four layers | 10 min |
| 1 | [01-follow-the-message.md](01-follow-the-message.md) | A stopwatch and a taxi meter on every layer | 20 min |
| 2 | [02-stateless-or-stateful.md](02-stateless-or-stateful.md) | A chat of four messages, with and without the history | 20 min |
| 3 | [03-when-a-layer-fails.md](03-when-a-layer-fails.md) | What breaks: the database stops answering, and the model guesses | 15 min |
| 4 | [04-recap.md](04-recap.md) | The habits to keep, discussion questions and things to try | 10 min |

## How each step page works

The same parts as in M1 to M4: **Goal**, **Why this matters**, **The job**, **The code to look at**, **Run it**,
**Expected output**, **What to notice**, **Common problems** and **Check your understanding**.

## Getting the most out of it

- **Guess before you run.** Which layer is slowest? Who remembers the chat? Write it down first.
- **Read the trace, not only the totals.** One line per layer shows where a request spent its time.
- **Step 3 is the one to remember.** A failure in one layer showed up as a confident answer in another.
- **Step 3 is your lead-in to the Weakest Link.** You'll hunt for the same kinds of weak points on paper.

Start here: **[Step 0: Before you start](00-before-you-start.md)**.
