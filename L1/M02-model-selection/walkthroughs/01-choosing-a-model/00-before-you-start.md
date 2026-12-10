# Step 0 — Before you start

> [Back to index](README.md) · Next: [Step 1 — What can't a model do?](01-what-it-cant-do.md)

## Goal

Get the example running, and see the three small additions to the M1 code that let us measure models.

## Why this matters

To compare models you need numbers, not impressions. In M1, `llm.py` gave us the model's answer and the time it took.
Now it also tells us **how many tokens** the model read and wrote (that's what you pay for), it lets each call use a
**different model**, and it lets us set **how much text the model may read**.

There are two kinds of model in this module:

| | Hosted model | Open-weight model |
| --- | --- | --- |
| What it means | It runs on the provider's servers. You call it over an API | You download the model file and run it yourself |
| In this example | gpt-5-nano, gpt-5-mini, gpt-5: prices only, in `prices.py` | llama3.2:1b, llama3:8b, llama3.1:8b, run with Ollama |
| You pay | Per token, every call | For your own hardware |

## 1. Open the example folder

```bash
cd L1/M02-model-selection/examples/01-choosing-a-model
uv sync
```

## 2. Choose how the examples reach a model

| Mode | Add to the command | What you need |
| --- | --- | --- |
| **Replay** | `--replay` | Nothing |
| **Live, on your laptop** | nothing | Ollama with `llama3.1:8b`. For step 5 also `ollama pull llama3.2:1b` and `ollama pull llama3:8b` |
| **Live, OpenAI** | nothing, but set `LLM_PROVIDER=openai` and `OPENAI_API_KEY` | An API key |

## 3. What's new in llm.py

You still call `ask(question)` and get text back. Three things were added.

**Tokens.** After each call, `llm.last_tokens_in` and `llm.last_tokens_out` hold the counts the model reported.
Ollama sends them back with every answer:

```python
    return data["message"]["content"], data.get("prompt_eval_count", 0), data.get("eval_count", 0)
```

**A model per call.** `ask(question, model="llama3.2:1b")` uses that model for one call. Step 5 uses this to compare
three models in one run.

**A context window per call.** `ask(question, context_window=16384)` tells Ollama how many tokens the model may read:

```python
    if context_window is not None:
        body["options"]["num_ctx"] = context_window
```

## 4. The price list

[prices.py](../../examples/01-choosing-a-model/prices.py) holds hosted prices in US dollars per 1 million tokens, and
one function that does the arithmetic:

```python
PRICES = {
    "gpt-5-nano": (0.05, 0.40),
    "gpt-5-mini": (0.25, 2.00),
    "gpt-5": (1.25, 10.00),
}


def cost(tokens_in, tokens_out, model, calls=1):
    """Dollars for a number of calls that each read tokens_in and write tokens_out."""
    price_in, price_out = PRICES[model]
    return calls * (tokens_in * price_in + tokens_out * price_out) / 1_000_000
```

These prices were checked on 10 Dec 2026. Prices change often, so check the provider's page before you quote them.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| `Could not reach Ollama at http://localhost:11434` | Ollama isn't running | Start the Ollama app, or add `--replay` |
| `Ollama said: {"error":"model 'llama3.2:1b' not found"}` | That model isn't downloaded | `ollama pull llama3.2:1b` (1.3 GB), or use `--replay` |
| `uv: command not found` | uv isn't installed, or the terminal was open before you installed it | Follow the [repo README](../../../../README.md), then open a new terminal |

Next: **[Step 1 — What can't a model do?](01-what-it-cant-do.md)**.
