# Step 2 — Can other code use the answer?

> [Back to index](README.md) · Previous: [Step 1 — Same question, asked 5 times](01-same-question.md) · Next: [Step 3 — Does a normal unit test work?](03-unit-tests.md)

| | |
| --- | --- |
| Script | [02_use_the_output.py](../../examples/01-regular-vs-ai/02_use_the_output.py) |
| The job | Read the order number and the amount from a customer message |
| Time | 10 minutes |

## Goal

See that an LLM always returns text, and that code can't use that text until it has been checked.

## Why this matters

In real apps, the AI's answer rarely goes straight to a person. It goes to **other code**: a refund service, a
database, another API. That code needs exact data, like `{"order_id": "4521", "amount": 250}`.

Regular code builds that data itself, so its shape never changes. An LLM writes text that *looks* like the data you
asked for. It might add a friendly sentence, wrap the JSON in a code block, or send the amount as `"250"` (text)
instead of `250` (a number). To the next service, each of those is a crash.

```mermaid
flowchart LR
    M["Customer message"] --> AI["LLM"]
    AI --> T["Text answer"]
    T --> C{"Can code read it?<br/>json.loads, then the fields"}
    C -->|"yes"| S["Refund service"]
    C -->|"no"| X["Crash, or the customer waits"]
```

## The job

| Message | Regular code | AI code |
| --- | --- | --- |
| "Hi, my order #4521 (1 chicken biryani, Rs 250) never arrived. Please refund." | A regular expression finds `#4521` and `Rs 250` | Asks the LLM for JSON, 5 times |
| "Order number 4521 - I paid two hundred and fifty rupees for a biryani that never came!!" | The same regular expression | Asks the LLM for JSON, 5 times |

**Guess first:** what will the regular expression find in the second message?

## The code to look at

The question asks clearly for JSON with two keys:

```python
def question(message):
    return ("Get the order id and the amount paid from this customer message. "
            "Reply in JSON with the keys order_id and amount.\n"
            f"Message: {message}")
```

These are the checks a refund service would do before it uses the answer:

```python
def can_code_use_it(answer):
    """The checks a refund service would do before it uses the answer: json.loads, then the fields."""
    try:
        data = json.loads(answer)
    except ValueError:
        return "NO, sentences around the JSON" if "{" in answer else "NO, there is no JSON"
    if not isinstance(data, dict) or "order_id" not in data or "amount" not in data:
        return "NO, keys are missing"
    if not isinstance(data["amount"], (int, float)):
        return "NO, amount is not a number"
    return "yes"
```

The script also prints what's inside the JSON, wherever the AI put it, so you can see the values the AI found.

## Run it

```bash
uv run 02_use_the_output.py --replay     # the recorded run shown below
uv run 02_use_the_output.py              # live, needs Ollama
```

## Expected output

```text
STEP 2: Can the next piece of code use the answer?
Model: llama3.1:8b (replay: answers recorded earlier, no model called)

Message: "Hi, my order #4521 (1 chicken biryani, Rs 250) never arrived. Please refund."
  Regular code: {'order_id': '4521', 'amount': 250}
  AI run 1:     usable: NO, sentences around the JSON    inside: order_id='4521'  amount='250'
  AI run 2:     usable: NO, sentences around the JSON    inside: order_id=4521  amount=250
  AI run 3:     usable: NO, sentences around the JSON    inside: order_id=4521  amount=250
  AI run 4:     usable: NO, sentences around the JSON    inside: order_id=4521  amount=250
  AI run 5:     usable: NO, sentences around the JSON    inside: order_id=4521  amount=250

Message: "Order number 4521 - I paid two hundred and fifty rupees for a biryani that never came!!"
  Regular code: {'order_id': None, 'amount': None}
  AI run 1:     usable: NO, sentences around the JSON    inside: order_id=4521  amount=250
  AI run 2:     usable: NO, sentences around the JSON    inside: order_id=4521  amount=250
  AI run 3:     usable: NO, sentences around the JSON    inside: order_id=4521  amount=250
  AI run 4:     usable: NO, sentences around the JSON    inside: order_id=4521  amount=250
  AI run 5:     usable: NO, sentences around the JSON    inside: order_id=4521  amount=250

AI answers the refund service could use: 0 out of 10
```

This is the full text of one AI answer (message 1, run 2). The model added a sentence before the JSON, put the JSON in
a code block, and added a note after it:

````text
Here is the reply in JSON format:

```json
{
  "order_id": 4521,
  "amount": 250
}
```

Note that I've converted the order ID and amount to numbers, as the original message contains these values in their string format.
````

## What to notice

| What you see | What it means |
| --- | --- |
| Regular code, message 2: `None, None` | Rules are rigid. The amount written in words doesn't match the pattern, so it finds nothing |
| AI code: the right values every time, even in words | The AI understands messages the rules can't |
| `usable: NO` in 10 out of 10 runs | The AI understood the message but didn't follow the format. `json.loads` fails on the extra sentence |
| `order_id='4521'` in run 1, `order_id=4521` in run 2 | The same field came back as text one time and as a number the next |

> The AI was right 10 times out of 10, and the next service could use it 0 times out of 10. An LLM returns text,
> and code has to check that text before anything uses it.

In M4 you'll learn how to get much cleaner output (structured outputs). The check in code stays, though, because
"usually" isn't "always".

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| Your live run shows some `usable: yes` | Live answers vary: sometimes the model sends clean JSON | Normal. Count your own score out of 10 and compare |
| `inside: no JSON found` | The model answered without any `{ }` at all | Also normal. It's one more way the format can go wrong |

## Check your understanding

1. The refund service gets `{"order_id": 4521, "amount": "250"}`. What could go wrong?

   <details><summary>Answer</summary>

   Code that adds or compares amounts expects a number. In Python, `"250" + 50` and `"250" > 100` both raise a
   `TypeError`, so the service crashes. In some languages, like JavaScript, they quietly give a wrong result
   instead (`"250" + 50` is `"25050"`), which is worse.

   </details>

2. Where would you put the check: next to the AI call, or in the refund service?

   <details><summary>Answer</summary>

   As close to the AI call as possible, before the answer goes anywhere else. That's the boundary between text you
   can't trust and data your code relies on. If the check fails, retry or send the case to a person.

   </details>

Next: **[Step 3 — Does a normal unit test work?](03-unit-tests.md)**.
