# Step 0: Before you start

> [Back to index](README.md) · Next: [Step 1: A prompt that works once](01-works-once.md)

## Goal

Get the example running, and understand the job and the scoring that every step uses.

## Why this matters

In M1 and M2 we looked at single answers. A prompt has to be right on every call, so from now on we **score** it:
ask the same questions many times and count the right answers. The share of right answers is the **pass rate**.

## 1. Open the example folder

```bash
cd L1/M03-prompt-engineering/examples/01-repeatable-prompts
uv sync
```

## 2. Choose how the examples reach a model

| Mode | Add to the command | What you need |
| --- | --- | --- |
| **Replay** | `--replay` | Nothing |
| **Live, on your laptop** | nothing | Ollama with `llama3.1:8b`. For step 5 also `ollama pull llama3:8b` and `ollama pull llama3.2:1b` |
| **Live, OpenAI** | nothing, but set `LLM_PROVIDER=openai` and `OPENAI_API_KEY` | An API key |

## 3. The job

Read a complaint and suggest a refund as JSON, like `{"refund": 240}`. The refund service only accepts that.

Our rules: refund the price of items that are missing or wrong. Late or cold food gets no refund.

The ten complaints are in [refund.py](../../examples/01-repeatable-prompts/refund.py). Each has the refund we know is
right:

```python
CASES = [
    # (customer message, order total in rupees, the refund we know is right)
    ("My Rs 250 biryani never arrived.", 400, 250),
    ("The food came 30 minutes late and it was cold.", 600, 0),
    ("2 lassis were missing, Rs 120 each.", 500, 240),
    ...
]
```

## 4. How an answer is marked

An answer is right only if it is **exactly** what the refund service needs: clean JSON, with the right amount.

```python
def check(answer, expected):
    try:
        refund = json.loads(answer.strip())["refund"]
    except (ValueError, KeyError, TypeError):
        return "not clean JSON"
    return "pass" if refund == expected else "wrong amount"
```

That gives three marks: **pass**, **wrong amount** and **not clean JSON**. The second and third tell us what to fix.

## 5. What's new in llm.py

You still call `ask(question)` and get text back. Three options were added:

| Option | What it does | Used in |
| --- | --- | --- |
| `system="..."` | Sends instructions as a separate system message | Step 3 notes, the lab |
| `temperature=0` | Sets how adventurous the model is, for one call | Step 5 |
| `max_tokens=30` | Stops the answer after 30 tokens | Scoring |

`max_tokens` saves time and money. A clean answer like `{"refund": 240}` is about 10 tokens. If the model starts
chatting, it has already failed, so there is no need to wait for the rest.

## 6. The regular code

[rules.py](../../examples/01-repeatable-prompts/rules.py) is the baseline. It has no AI: it looks for words like
"missing" and "wrong", and reads the amount.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| `Could not reach Ollama at http://localhost:11434` | Ollama isn't running | Start the Ollama app, or add `--replay` |
| `No recorded answer for this question` | You changed a prompt or a setting, and replay only has the original | Run it live, or undo the change |
| `uv: command not found` | uv isn't installed, or the terminal was open before you installed it | Follow the [repo README](../../../../README.md), then open a new terminal |

Next: **[Step 1: A prompt that works once](01-works-once.md)**.
