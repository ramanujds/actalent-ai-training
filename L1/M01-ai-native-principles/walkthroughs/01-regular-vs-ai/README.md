# Walkthrough: Regular code vs AI code

A step-by-step guide to running [Example 01: Regular code vs AI code](../../examples/01-regular-vs-ai/README.md),
with a plain explanation of what each step shows and the output you should expect.

| | |
| --- | --- |
| Module | M1 AI-native engineering principles |
| Session | Wed 9 Dec 2026 (Session 1) |
| Time | About 75 minutes for all steps, or 10-15 minutes per step |
| You write | No code. You run small programs, read their output and a few lines of their code |

## What you'll see

We take small everyday jobs, like "is this review positive or negative?", and do each one twice:

- with **regular code**: rules a developer wrote by hand, in [rules.py](../../examples/01-regular-vs-ai/rules.py)
- with **AI code**: a call to an LLM, in [llm.py](../../examples/01-regular-vs-ai/llm.py)

Then we run both side by side and look at what changes. Each step answers one question:

```mermaid
flowchart LR
    S1["1. Same question,<br/>same answer?"] --> S2["2. Can other code<br/>use the answer?"]
    S2 --> S3["3. Does a normal<br/>unit test work?"]
    S3 --> S4["4. Who keeps<br/>it safe?"]
    S4 --> S5["5. So how do<br/>we test it?"]
```

## Before you start

- Do the one-time setup in the [repo README](../../../../README.md). You only need **uv** for replay mode.
- A live model is optional: [Ollama](https://ollama.com/download) with `llama3.1:8b` (and `llama3:8b` for step 5).
- Every step works in **replay mode** (`--replay`) with answers recorded on a real model, so you can follow
  everything without a model.

## The steps

| Step | File | What you'll see | Time |
| --- | --- | --- | --- |
| 0 | [00-before-you-start.md](00-before-you-start.md) | The two kinds of code, and how to run the examples | 10 min |
| 1 | [01-same-question.md](01-same-question.md) | The same question gets different answers from the AI | 10 min |
| 2 | [02-use-the-output.md](02-use-the-output.md) | The AI's answer is text that other code can't use as it is | 10 min |
| 3 | [03-unit-tests.md](03-unit-tests.md) | `assertEquals` fails on AI code, and the same test passes or fails at random | 15 min |
| 4 | [04-ai-suggests-code-decides.md](04-ai-suggests-code-decides.md) | Rules in code keep the AI's suggestions safe | 10 min |
| 5 | [05-score-the-ai.md](05-score-the-ai.md) | Testing AI with a score and a pass mark, and what breaks when the model changes | 10 min |
| 6 | [06-recap.md](06-recap.md) | Summary, discussion questions and things to try | 10 min |

## How each step page works

Every step has the same parts, so you always know where to look:

| Part | What it gives you |
| --- | --- |
| **Goal** | The one thing this step shows |
| **Why this matters** | The idea behind it, in plain words |
| **The job** | What the program does, with regular code and with AI code |
| **The code to look at** | A few lines worth reading. You don't need to type anything |
| **Run it** | The command to copy |
| **Expected output** | What you should see, from a recorded run |
| **What to notice** | How to read the output |
| **Check your understanding** | Two questions, with answers you can open |

## Getting the most out of it

- **Guess before you run.** Each step asks you to predict the result first. A wrong guess teaches more than a right one.
- **Run replay first, then live.** Replay shows the recorded answers from this page. A live run on your laptop gives
  different answers, and that difference is the lesson.
- **In step 3, write your own test on paper first.** Then compare it with the one that fails.
- **Keep step 5's model swap for last.** It's the moment that ties all the steps together.

Start here: **[Step 0 — Before you start](00-before-you-start.md)**.
