# Step 0 — Before you start

> [Back to index](README.md) · Next: [Step 1 — Same question, asked 5 times](01-same-question.md)

## Goal

Get the example running, and meet the two kinds of code we compare in every step.

## Why this matters

Everything you have written so far is **regular code**: you write the rules, and the same input always gives the same
output. That's why `assertEquals` works.

An **LLM** (large language model: an AI that writes text one word at a time, like ChatGPT) works differently. Your code
sends it a question as text and gets an answer back as text. The answer is usually good, but it isn't fixed. In this
module we put both kinds of code side by side and see exactly what that changes.

```mermaid
flowchart LR
    I["The same input"] --> R["Regular code<br/>rules.py"]
    I --> A["AI code<br/>llm.py"]
    R --> O1["The same output, every time"]
    A --> M["An LLM<br/>on your laptop or online"]
    M --> O2["Text that can change"]
```

## 1. Open the example folder

```bash
cd L1/M01-ai-native-principles/examples/01-regular-vs-ai
uv sync
```

**Expected:** uv creates a `.venv` folder and installs `openai` and `pytest`, plus the libraries they depend on
(about 19 packages in all). The first time, this takes a minute while uv downloads Python.

## 2. Choose how the examples reach a model

| Mode | Add to the command | What you need | When to use it |
| --- | --- | --- | --- |
| **Replay** | `--replay` | Nothing | To see the same results as this guide |
| **Live, on your laptop** | nothing | Ollama with `llama3.1:8b` | To see your own results |
| **Live, OpenAI** | nothing, but set `LLM_PROVIDER=openai` and `OPENAI_API_KEY` | An API key | To try a hosted model |

Other flags you'll meet:

| Flag | What it does | Used in |
| --- | --- | --- |
| `--model llama3:8b` | Use a different model for this run | Step 5 |
| `--temperature 0` | Make the model less adventurous: 0 is the least | Step 1, "Try this" |
| `--record` | Save a live run's answers, so `--replay` shows them later | Only if you change a question |

## 3. Look at the regular code

[rules.py](../../examples/01-regular-vs-ai/rules.py) counts good words and bad words:

```python
POSITIVE_WORDS = {"good", "great", "tasty", "love", "loved", "amazing", "fresh", "hot", "fast", "perfect"}
NEGATIVE_WORDS = {"bad", "cold", "late", "worst", "stale", "rude", "missing", "never", "soggy", "wrong"}


def classify_review(review):
    """Return "positive" or "negative" by counting good words and bad words."""
    words = re.findall(r"[a-z]+", review.lower())
    score = sum(word in POSITIVE_WORDS for word in words) - sum(word in NEGATIVE_WORDS for word in words)
    return "positive" if score > 0 else "negative"
```

**Think about it:** what will this say for "Not bad at all"? Keep your answer for step 1.

## 4. Look at the AI code

[llm.py](../../examples/01-regular-vs-ai/llm.py) gives you one function, `ask()`. You use it like this:

```python
from llm import ask

answer = ask("Is this review positive or negative? Reply with one word: positive or negative.\nReview: Not bad at all")
```

Inside, calling an LLM is an ordinary REST call. We send JSON to Ollama's `/api/chat` endpoint and read the text
out of the reply:

```python
def _call_ollama(question):
    host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    body = {"model": MODEL, "messages": [{"role": "user", "content": question}], "stream": False}
    if TEMPERATURE is not None:
        body["options"] = {"temperature": float(TEMPERATURE)}
    request = urllib.request.Request(f"{host}/api/chat", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            return json.load(response)["message"]["content"]
    except urllib.error.HTTPError as error:
        raise SystemExit(f"Ollama said: {error.read().decode()[:200]}\nTry: ollama pull {MODEL}")
    except urllib.error.URLError:
        raise SystemExit(f"Could not reach Ollama at {host}. Start the Ollama app, or add --replay.")
```

Notice the return value: `["message"]["content"]` is **plain text**. Whatever the model wrote, that's what your code
gets. Keep that in mind for step 2.

The rest of `llm.py` handles settings and replay. You don't need to read it.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| `uv: command not found` | uv isn't installed, or the terminal was open before you installed it | Follow the [repo README](../../../../README.md), then open a new terminal |
| `Could not reach Ollama at http://localhost:11434` | Ollama isn't running | Start the Ollama app, or add `--replay` to the command |
| `Ollama said: {"error":"model 'llama3.1:8b' not found"}` | The model isn't downloaded | `ollama pull llama3.1:8b` (about 5 GB) |

Next: **[Step 1 — Same question, asked 5 times](01-same-question.md)**.
