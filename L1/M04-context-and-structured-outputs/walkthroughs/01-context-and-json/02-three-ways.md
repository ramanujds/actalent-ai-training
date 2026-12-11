# Step 2: Three ways to get JSON

> [Back to index](README.md) · Previous: [Step 1](01-which-facts.md) · Next: [Step 3: Perfect shape, wrong facts](03-shape-not-facts.md)

| | |
| --- | --- |
| Script | [02_three_ways.py](../../examples/01-context-and-json/02_three_ways.py) |
| The job | The refund service now needs two fields. Three ways to ask the AI for them |
| Time | 30 minutes |

## Goal

See that valid JSON is not the same as valid data, and compare three ways of getting an answer the service accepts.

## Why this matters

An answer that a program reads, rather than a person, is called a **structured output**: a fixed shape, with named
fields and types. You know this from REST APIs: a client can only use a response that matches the contract.

The contract is written as a **schema**: a description of the fields, their types and the values allowed. A JSON
Schema is the same idea as a Java class, or an OpenAPI definition, for JSON.

## The job

The refund service needs:

```json
{"refund": 250, "reason": "missing_item"}
```

It reads the answer **exactly as the model wrote it**. In [service.py](../../examples/01-context-and-json/service.py):

```python
def check_shape(answer):
    try:
        data = json.loads(answer)
    except ValueError:
        return None, "not JSON"
    if not isinstance(data, dict) or set(data) != {"refund", "reason"}:
        return None, "needs exactly two fields, refund and reason"
    if type(data["refund"]) is not int or data["refund"] < 0:
        return None, f"refund must be a whole number of rupees, not {data['refund']!r}"
    if data["reason"] not in REASONS:
        return None, f"reason must be one of {', '.join(REASONS)}, not {data['reason']!r}"
    return data, None
```

Three ways to ask, all with "This order" as the context (the step 1 winner):

| Way | What we do | What it promises |
| --- | --- | --- |
| 1. Ask in the prompt | "Reply with JSON only, like {...}. The reason is one of: ..." | Nothing. The model usually follows it |
| 2. JSON mode | The same prompt, with `format="json"` | The answer is valid JSON. Nothing about the fields |
| 3. Schema mode | The same prompt, with `format=SCHEMA` | The answer has exactly the fields, types and values in the schema |

**JSON mode** and **schema mode** are settings of the model's API. In schema mode the model is only allowed to write
text that fits the schema, one token at a time. OpenAI calls it "structured outputs". Ollama supports it from
version 0.5.

**Guess first:** how many of 50 answers will the service accept with each way?

## The code to look at

The schema, in [service.py](../../examples/01-context-and-json/service.py). The service and the AI use the same one:

```python
SCHEMA = {
    "type": "object",
    "properties": {
        "refund": {"type": "integer"},
        "reason": {"type": "string", "enum": REASONS},
    },
    "required": ["refund", "reason"],
    "additionalProperties": False,
}
```

The three ways differ by one argument:

```python
WAYS = [("1. Ask in the prompt", None), ("2. + JSON mode", "json"), ("3. + schema mode", SCHEMA)]
...
answer = llm.ask(prompt, max_tokens=60, format=fmt)
```

## Run it

```bash
uv run 02_three_ways.py --replay
uv run 02_three_ways.py
```

## Expected output

```text
  How we ask                Valid JSON   Accepted by the service   Accepted and right
  1. Ask in the prompt        50 of 50                  45 of 50             37 of 50
  2. + JSON mode              50 of 50                  45 of 50             37 of 50
  3. + schema mode            50 of 50                  50 of 50             39 of 50
  Regular code                10 of 10                  10 of 10              8 of 10

Answers the service rejected (up to 5 for each way):
  1. {"refund": 350, "reason": "missing_item,wrong_item"}        reason must be one of missing_item, wrong_item, late_or_cold
  1. {"refund": 500, "reason": "missing_item,wrong_item,late_or  reason must be one of missing_item, wrong_item, late_or_cold
  1. { "refund": 550, "reason": "missing_item, late_or_cold" }   reason must be one of missing_item, wrong_item, late_or_cold
  ...
  2. { "refund": 350, "reason": "missing_item,wrong_item" }      reason must be one of missing_item, wrong_item, late_or_cold
  ...
  2. {"refund": 220, "reason": "delivery_not_delivered"}         reason must be one of missing_item, wrong_item, late_or_cold
  3. none
```

## What to notice

| What you see | What it means |
| --- | --- |
| Valid JSON: 50 of 50 for every way | This model is good at JSON. That was never the problem |
| Ask in the prompt: 5 rejected | All on one complaint: "The wrap was missing and the fries were cold". The AI put two or three reasons in one field |
| JSON mode: 5 rejected again | JSON mode promises valid JSON. These answers were valid JSON. Four were the wrap again, and one made up its own reason: `delivery_not_delivered` |
| Schema mode: 50 of 50 accepted | The model could only write one of the three reasons. The contract held on every answer |
| Regular code: 10 of 10 accepted | Code builds a Python dict, so the shape is always right. Its amounts are wrong on 2 |

In production, 5 rejected answers out of 50 is one error in ten requests: a customer waiting while support
investigates. Schema mode removed them without touching the prompt.

> Valid JSON is not valid data. Give the model the schema, not just an example.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| `Ollama said: ... format ...` | Your Ollama is older than 0.5 | Update Ollama, or use `--replay` |
| Live, way 1 is accepted 50 of 50 | The rejected answers came from one complaint, and it doesn't always go wrong | Run it again. The point is that nothing *promises* the shape |
| OpenAI: `'response_format' ... json` error | OpenAI's JSON mode needs the word "JSON" in the prompt | Our prompt has it. If you changed the prompt, add it back |

## Check your understanding

1. The service rejected `{"refund": 350, "reason": "missing_item,wrong_item"}`. Is it valid JSON?

   <details><summary>Answer</summary>

   Yes. It parses. It is not valid **data**: the reason must be one of three exact values.

   </details>

2. What does JSON mode promise, and what doesn't it promise?

   <details><summary>Answer</summary>

   It promises the answer parses as JSON. It promises nothing about which fields are there, their types or their
   values.

   </details>

3. Where have you used a schema before, without calling it that?

   <details><summary>Answer</summary>

   A Java class that Jackson maps JSON into, an OpenAPI definition, a database table's columns, a form's validation
   rules. All of them say what shape the data must have.

   </details>

Next: **[Step 3: Perfect shape, wrong facts](03-shape-not-facts.md)**.
