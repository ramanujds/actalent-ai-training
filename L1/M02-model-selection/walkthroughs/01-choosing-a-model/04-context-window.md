# Step 4 — The context window

> [Back to index](README.md) · Previous: [Step 3 — Tokens and cost](03-tokens-and-cost.md) · Next: [Step 5 — Pick a model](05-pick-a-model.md)

| | |
| --- | --- |
| Script | [04_context_window.py](../../examples/01-choosing-a-model/04_context_window.py) |
| The job | Find the one order with a problem in a log of 400 orders |
| Time | 10 minutes |

## Goal

See that a model reads only as much text as its context window allows, and that text which doesn't fit can be cut
off without any error.

## Why this matters

The **context window** is the most text a model can read in one call, counted in tokens. It includes your question,
any facts you add (step 2) and the model's answer.

Model cards advertise big windows: llama3.1 can handle about 128,000 tokens. But the window you actually get depends
on how the model is run. Ollama runs it with 4,096 tokens unless you ask for more, because a bigger window needs more
memory and makes every call slower.

What happens when your text is too long depends on the tool. Hosted APIs usually refuse with an error. Ollama
quietly cuts the text down, keeping the end. Your code gets an answer either way, and nothing tells you half the
input was never read.

This is the "what breaks" step of this module.

## The job

A delivery log of 400 orders. Only one has a problem, and it's near the top:

```text
Order 50006: 1 paneer roll, delivered 12:06, customer says the box seal was broken.
```

| | How it works |
| --- | --- |
| Regular code | Search every line for "seal" |
| AI code, Ollama's default window | Ask "Which order had a broken box seal?", twice |
| AI code, a 16,384-token window | The same question, with a window big enough for the whole log |

**Guess first:** with the default window, what will the model answer?

## The code to look at

The same question is asked with the default window (`None`) and with a bigger one. After each answer, the script
prints how many tokens the model actually read:

```python
for label, window in [("Ollama's default window", None), (f"a {BIG_WINDOW:,}-token window", BIG_WINDOW)]:
    print(f"\nAI code, with {label}")
    for run in range(1, TIMES + 1):
        answer = " ".join(llm.ask(QUESTION, context_window=window).split())
        verdict = "right" if "50006" in answer else "WRONG"
        print(f"  AI run {run}: {answer[:70]!r}  ({verdict})")
    print(f"  Tokens the model actually read: {llm.last_tokens_in:,}")
```

## Run it

```bash
uv run 04_context_window.py --replay      # the recorded run shown below
uv run 04_context_window.py               # live, needs Ollama: the bigger window takes about a minute
ollama ps                                 # live only: the CONTEXT column shows the window in use
```

## Expected output

```text
STEP 4: The context window
Model: llama3.1:8b (replay: answers recorded earlier, no model called)

The log: 400 orders, 3,355 words. The problem is in order 50006, near the top.

Regular code: Order 50006: 1 paneer roll, delivered 12:06, customer says the box seal was broken.

AI code, with Ollama's default window
  AI run 1: '50400'  (WRONG)
  AI run 2: '50400'  (WRONG)
  Tokens the model actually read: 2,050

AI code, with a 16,384-token window
  AI run 1: 'Order 50006'  (right)
  AI run 2: 'Order 50006'  (right)
  Tokens the model actually read: 7,737
```

## What to notice

| What you see | What it means |
| --- | --- |
| The whole question is 7,737 tokens. The model read 2,050 | The log didn't fit in the default 4,096-token window, so Ollama cut it down, keeping the end |
| The wrong answer is "50400" | That's the last order in the log: the part the model could see. Order 50006 was cut off |
| No error anywhere | Your code got a confident answer to a question the model never fully read |
| With 16,384 tokens: right, twice | The model was fine. The window was too small |
| Regular code found it at once | Searching text is a job regular code does perfectly, at any size |

> Check the context window you actually get, not the one on the model card, and check the tokens the model actually
> read. Better still, send only the text that matters: that's what retrieval does in L2.

A bigger window isn't free: every extra token costs memory and time, and on a hosted model, money (step 3).

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| Live, the bigger window takes a minute or more | Ollama reloads the model with the bigger window, and reads 7,737 tokens | Normal for the first call. Use `--replay` if you're short of time |
| Live, your default window reads a different number of tokens | A different Ollama version or setting may use a different default | Run `ollama ps` to see your window. The lesson is the same |

## Check your understanding

1. How could your code notice that the model didn't read everything?

   <details><summary>Answer</summary>

   Compare the tokens the model reports it read with what you expected to send. Here 2,050 against 7,737 is a clear
   warning. Better, set the window on purpose and keep your input well inside it.

   </details>

2. Why not always ask for the biggest window the model supports?

   <details><summary>Answer</summary>

   A bigger window needs more memory and makes each call slower, and on a hosted model you pay for every token you
   send. Sending the few paragraphs that matter is cheaper, faster and often more accurate.

   </details>

Next: **[Step 5 — Pick a model](05-pick-a-model.md)**.
