# Walkthrough: Repeatable prompts

A step-by-step guide to running [Example 01: Repeatable prompts](../../examples/01-repeatable-prompts/README.md), with a
plain explanation of what each step shows and the output you should expect.

| | |
| --- | --- |
| Module | M3 Prompt engineering |
| Session | Fri 11 Dec 2026 (Session 3) |
| Time | About 90 minutes for all steps, or 10-15 minutes per step |
| You write | No code. You run small programs, read their output and a few lines of their code |

## What you'll see

In M2 we chose a model. Now we ask it for something. Each step takes the same small job, suggesting a refund from a
complaint, changes the prompt one way and **scores** it: 10 complaints, each asked 5 times, 50 answers. Regular code
is the baseline.

```mermaid
flowchart LR
    S1["1. Works once,<br/>fails often"] --> S2["2. Which fixes<br/>are real?"]
    S2 --> S3["3. Where do the<br/>instructions go?"]
    S3 --> S4["4. Do examples<br/>help?"]
    S4 --> S5["5. Does temperature<br/>fix it?"]
```

## Before you start

- Do the one-time setup in the [repo README](../../../../README.md). You only need **uv** for replay mode.
- A live model is optional: [Ollama](https://ollama.com/download) with `llama3.1:8b`. Step 5 also uses `llama3:8b`
  and `llama3.2:1b`.
- Every step works in **replay mode** (`--replay`), with answers recorded on real models.

## The steps

| Step | File | What you'll see | Time |
| --- | --- | --- | --- |
| 0 | [00-before-you-start.md](00-before-you-start.md) | The job, the 10 complaints and how a prompt is scored | 10 min |
| 1 | [01-works-once.md](01-works-once.md) | A prompt that is right on the first try and wrong half the time | 15 min |
| 2 | [02-cure-or-placebo.md](02-cure-or-placebo.md) | Four fixes, scored: one cure and three that do nothing | 15 min |
| 3 | [03-system-message.md](03-system-message.md) | Notes only: system and user messages, and why customer text is never an instruction | 10 min |
| 4 | [04-few-shot.md](04-few-shot.md) | Examples that help, and examples that make it worse | 15 min |
| 5 | [05-temperature.md](05-temperature.md) | Steady answers are not the same as right answers | 15 min |
| 6 | [06-recap.md](06-recap.md) | The habits to keep, discussion questions and things to try | 10 min |

## How each step page works

The same parts as in M1 and M2: **Goal**, **Why this matters**, **The job**, **The code to look at**, **Run it**,
**Expected output**, **What to notice**, **Common problems** and **Check your understanding**.

## Getting the most out of it

- **Guess before you run.** Before each score appears, write down what you expect.
- **Read the wrong answers, not only the score.** In step 1 they show what the AI is missing.
- **Step 2 is the habit to keep.** Change one thing, score it, keep it only if the number goes up.
- **Step 5 is your lead-in to the lab.** On Saturday you improve a prompt with the same method.

Start here: **[Step 0: Before you start](00-before-you-start.md)**.
