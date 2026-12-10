# Walkthrough: Choosing a model

A step-by-step guide to running [Example 01: Choosing a model](../../examples/01-choosing-a-model/README.md), with a
plain explanation of what each step shows and the output you should expect.

| | |
| --- | --- |
| Module | M2 Foundation models and model selection |
| Session | Thu 10 Dec 2026 (Session 2) |
| Time | About 75 minutes for all steps, or 10-15 minutes per step |
| You write | No code. You run small programs, read their output and a few lines of their code |

## What you'll see

In M1 we saw what changes when there's an AI inside your code. Now the question is **which** AI. Each step measures
one thing you need to know before you choose a model, with regular code alongside as the baseline:

```mermaid
flowchart LR
    S1["1. What can't<br/>it do?"] --> S2["2. How do we<br/>give it facts?"]
    S2 --> S3["3. What does<br/>a call cost?"]
    S3 --> S4["4. How much<br/>can it read?"]
    S4 --> S5["5. Which model<br/>for this job?"]
```

## Before you start

- Do the one-time setup in the [repo README](../../../../README.md). You only need **uv** for replay mode.
- A live model is optional: [Ollama](https://ollama.com/download) with `llama3.1:8b`. Step 5 also uses `llama3:8b`
  and `llama3.2:1b`.
- Every step works in **replay mode** (`--replay`), with answers recorded on real models.

## The steps

| Step | File | What you'll see | Time |
| --- | --- | --- | --- |
| 0 | [00-before-you-start.md](00-before-you-start.md) | What's new in the code since M1, and how to run it | 10 min |
| 1 | [01-what-it-cant-do.md](01-what-it-cant-do.md) | The model gets a bill wrong and makes up a refund policy | 10 min |
| 2 | [02-give-it-the-facts.md](02-give-it-the-facts.md) | The same model answers correctly once the policy is in the question | 10 min |
| 3 | [03-tokens-and-cost.md](03-tokens-and-cost.md) | What each call costs, and how the same job can cost 7 times more | 15 min |
| 4 | [04-context-window.md](04-context-window.md) | The model reads only part of a long log, with no error | 10 min |
| 5 | [05-pick-a-model.md](05-pick-a-model.md) | Three models on the same test: score, speed and size | 10 min |
| 6 | [06-recap.md](06-recap.md) | How to choose a model, discussion questions and things to try | 10 min |

## How each step page works

The same parts as in M1: **Goal**, **Why this matters**, **The job**, **The code to look at**, **Run it**, **Expected
output**, **What to notice**, **Common problems** and **Check your understanding**.

## Getting the most out of it

- **Guess before you run.** Add up the bill in step 1 yourself. Predict step 4's answer before you see it.
- **Keep a running cost in your head.** From step 3 on, ask "what would this cost at 2 lakh calls a day?"
- **Step 4 is the one to remember.** It's a failure that gives no error at all.
- **Step 5 is your evidence for Friday's exercise.** Note the numbers.

Start here: **[Step 0 — Before you start](00-before-you-start.md)**.
