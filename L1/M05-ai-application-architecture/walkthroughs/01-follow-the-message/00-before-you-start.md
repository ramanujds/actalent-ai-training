# Step 0: Before you start

> [Back to index](README.md) · Next: [Step 1: Follow the message](01-follow-the-message.md)

## Goal

Get the example running, and see the M4 refund helper cut into its four layers.

## Why this matters

When an app is slow, costly or wrong, the first question is "which part?". You can only answer it if you can name the
parts. An AI app has the same four parts every time.

## 1. Open the example folder

```bash
cd L1/M05-ai-application-architecture/examples/01-follow-the-message
uv sync
```

## 2. Choose how the examples reach a model

| Mode | Add to the command | What you need |
| --- | --- | --- |
| **Replay** | `--replay` | Nothing |
| **Live, on your laptop** | nothing | Ollama with `llama3.1:8b`, version 0.5 or later |
| **Live, OpenAI** | nothing, but set `LLM_PROVIDER=openai` and `OPENAI_API_KEY` | An API key |

In replay mode the model's times are the ones recorded on the instructor's laptop. The other layers are timed live on
yours.

## 3. The job

The same as M4: read a complaint, look up the order, suggest a refund the refund service can use. The ten complaints
and their right refunds are in [refund.py](../../examples/01-follow-the-message/refund.py). The orders are now in a
real database, SQLite, in [store.py](../../examples/01-follow-the-message/store.py).

## 4. The four layers

An **architecture layer** is a part of the app with one job, that you can time, test and change on its own.
[helper.py](../../examples/01-follow-the-message/helper.py) has one function per layer:

| Layer | Function | What it does |
| --- | --- | --- |
| Context | `get_context()` | Looks up this order in the database and turns it into text |
| Prompt | `build_prompt()` | The rules, the JSON format, the facts and the complaint |
| Model | `call_model()` | One call to the LLM, in schema mode |
| Code | `check()`, `pay()` | The check at the boundary from M4, then pay, or send to a person |

`handle(message, order_id)` runs one complaint through all of them. Each step adds a line to a **trace**: what
happened, how long it took, and the tokens it used.

```python
order, context = get_context(order_id, trace)      # Context
prompt = build_prompt(message, context)            # Prompt
answer = call_model(prompt, trace)                 # Model
data, problem = check(answer, order, trace)        # Code
```

## 5. What's new in llm.py

One option is new, for step 2:

| Option | What it does |
| --- | --- |
| `history=[...]` | Sends the earlier messages of a conversation before the new question |

## 6. The regular code

[rules.py](../../examples/01-follow-the-message/rules.py) is the M4 baseline: fixed rules that read the order. It uses
the same database lookup, so you can compare it with the helper layer by layer.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| `Could not reach Ollama at http://localhost:11434` | Ollama isn't running | Start the Ollama app, or add `--replay` |
| `No recorded answer for this question` | You changed a prompt, a complaint or a setting, and replay only has the original | Run it live, or undo the change |
| The first live answer takes several seconds | The model is loading into memory | Normal. Run the step again |

Next: **[Step 1: Follow the message](01-follow-the-message.md)**.
