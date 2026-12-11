# Step 0: Before you start

> [Back to index](README.md) · Next: [Step 1: Which facts?](01-which-facts.md)

## Goal

Get the example running, and understand the job, the data the app already has, and the refund service that reads
the answer.

## Why this matters

In M3 the complaints said what things cost ("2 lassis were missing, Rs 120 each"). Real customers don't. They write
"My biryani never arrived", and the price is in the app's own database. From now on the AI only gets the facts we
choose to send, and its answer goes to code that moves money.

## 1. Open the example folder

```bash
cd L1/M04-context-and-structured-outputs/examples/01-context-and-json
uv sync
```

## 2. Choose how the examples reach a model

| Mode | Add to the command | What you need |
| --- | --- | --- |
| **Replay** | `--replay` | Nothing |
| **Live, on your laptop** | nothing | Ollama with `llama3.1:8b`, version 0.5 or later (for schema mode) |
| **Live, OpenAI** | nothing, but set `LLM_PROVIDER=openai` and `OPENAI_API_KEY` | An API key |

## 3. The job

Read a complaint and suggest a refund. The same rules as M3: refund the price of items that are missing or wrong;
late or cold food gets no refund.

The ten complaints are in [refund.py](../../examples/01-context-and-json/refund.py). Each one now points at an order:

```python
CASES = [
    # (customer message, order id, the refund we know is right, the reason we know is right)
    ("My biryani never arrived.", "FD-1001", 250, "missing_item"),
    ("The food came 30 minutes late and it was cold.", "FD-1002", 0, "late_or_cold"),
    ("Both my lassis were missing.", "FD-1003", 240, "missing_item"),
    ...
]
```

## 4. What the app knows

The app has its own data. Each kind can be turned into a few lines of text and sent with the question:

| Function in refund.py | What it gives the AI |
| --- | --- |
| `total_text(order_id)` | The order total only: what M3 sent |
| `order_text(order_id)` | This order: what was bought, the price paid, how late it was |
| `menu_text()` | Today's menu. Three prices went up this week |
| `everything_text(order_id)` | The order, the menu, the 15-point refund policy and the last 5 orders |

For order FD-1001, `order_text` gives:

```text
Order FD-1001, delivery on time:
- 1 x Chicken biryani, Rs 250 each
- 1 x Raita, Rs 60 each
- 2 x Gulab jamun, Rs 45 each
Order total: Rs 400
```

## 5. The refund service

[service.py](../../examples/01-context-and-json/service.py) is the code that reads the AI's answer. It is regular
code: no AI. It needs exactly this:

```json
{"refund": 250, "reason": "missing_item"}
```

| Field | What the service accepts |
| --- | --- |
| `refund` | A whole number of rupees, 0 or more. Not `"250"`, not `250.0`, not `"around 250"` |
| `reason` | One of `missing_item`, `wrong_item`, `late_or_cold`. Nothing else |

It reads the answer **exactly as the model wrote it**. It doesn't trim extra text or fix a field name. If the shape
is wrong, the answer is **rejected**.

## 6. What's new in llm.py

You still call `ask(question)` and get text back. One option is new:

| Option | What it does | Used in |
| --- | --- | --- |
| `format="json"` | JSON mode: the model can only write valid JSON | Step 2 |
| `format=SCHEMA` | Schema mode: the model can only write JSON with the fields and types in `SCHEMA` | Steps 2, 3 and 4 |

## 7. The regular code

[rules.py](../../examples/01-context-and-json/rules.py) is the baseline. It reads the order from the app's data,
looks for item names in the complaint ("biryani") and number words ("two", "both"), and returns a Python dict. Its
shape is always right, because code built it.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| `Could not reach Ollama at http://localhost:11434` | Ollama isn't running | Start the Ollama app, or add `--replay` |
| `No recorded answer for this question` | You changed a prompt, a context or a setting, and replay only has the original | Run it live, or undo the change |
| `Ollama said: ... format ...` | Your Ollama is older than 0.5 and doesn't know schema mode | Update Ollama, or use `--replay` |

Next: **[Step 1: Which facts?](01-which-facts.md)**.
