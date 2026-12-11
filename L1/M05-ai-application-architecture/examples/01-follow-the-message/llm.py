"""The AI code: one function, ask(), that sends a question to an LLM and returns its answer as text.

The same helper as in M4, with one addition for this module:
  - ask(question, history=[...]) sends the earlier turns of a conversation before the question.
    The model remembers nothing between calls: if the app wants it to know what was said, the app sends it again.
It still has format=... (JSON mode and schema mode, M4), system=..., temperature=..., max_tokens=..., model=...
and the token counts and timings from M2 and M3: last_tokens_in, last_tokens_out and last_ms.

Settings come from environment variables, so no key is ever written in the code:
  LLM_PROVIDER    ollama (default: a model on your laptop) or openai (a hosted model)
  LLM_MODEL       default llama3.1:8b for ollama, gpt-5-mini for openai
  OLLAMA_HOST     default http://localhost:11434
  OPENAI_API_KEY  needed only for openai

Flags you can add to any script in this folder:
  --replay          use answers recorded earlier: no model needed
  --record          call the model and save its answers, for --replay later
  --model NAME      use another model for this run, for example --model llama3:8b
  --temperature N   how adventurous the model is: 0 is the least (a script can also set it per call)
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

RECORDINGS = Path(__file__).parent / "recordings"  # one file per script


def _flag(name, default=None):
    """Read a flag such as --model llama3:8b from the command line."""
    if name in sys.argv:
        position = sys.argv.index(name)
        if position + 1 < len(sys.argv):
            return sys.argv[position + 1]
    return default


REPLAY = "--replay" in sys.argv
RECORD = "--record" in sys.argv
PROVIDER = os.environ.get("LLM_PROVIDER") or "ollama"
MODEL = _flag("--model") or os.environ.get("LLM_MODEL") or ("gpt-5-mini" if PROVIDER == "openai" else "llama3.1:8b")
TEMPERATURE = _flag("--temperature")

if PROVIDER not in ("ollama", "openai"):
    raise SystemExit(f"LLM_PROVIDER is {PROVIDER!r}. Use ollama or openai.")
try:
    float(TEMPERATURE or 0)
except ValueError:
    raise SystemExit(f"--temperature needs a number, such as 0 or 0.7, not {TEMPERATURE!r}.")

last_ms = 0          # how long the last call took, in milliseconds
last_tokens_in = 0   # tokens the model read: your question, plus a few for the chat format
last_tokens_out = 0  # tokens the model wrote


def ask(question, system=None, model=None, temperature=None, context_window=None, max_tokens=None, format=None,
        history=None):
    """Send one question to the model and return its answer as text.

    system:          instructions sent as a system message, before the question. None means no system message.
    model:           use this model for this call only. None means the default model.
    temperature:     how adventurous the model is, for this call only. None means the --temperature flag,
                     or the model's own default.
    context_window:  how many tokens the model may read (Ollama only). None means Ollama's default.
    max_tokens:      stop the answer after this many tokens. None means no limit.
    format:          None for plain text, "json" for JSON mode, or a JSON Schema (a dict) for schema mode.
    history:         the earlier turns, oldest first: [{"role": "user" or "assistant", "content": "..."}, ...].
                     None means this question is sent on its own.
    """
    global last_ms, last_tokens_in, last_tokens_out
    model = model or MODEL
    temperature = temperature if temperature is not None else TEMPERATURE
    key = (f"{model} | temperature {temperature if temperature is not None else 'default'} | "
           f"context {context_window or 'default'} | max {max_tokens or 'none'} | format {_format_key(format)} | "
           f"system {system or 'none'} | history {json.dumps(history or [])} | {question}")
    script = Path(sys.argv[0]).stem  # the script you ran: one recording file per script
    if REPLAY:
        saved = _replay(script, key, model)
    else:
        start = time.perf_counter()
        if PROVIDER == "openai":
            answer, tokens_in, tokens_out = _call_openai(question, system, model, temperature, max_tokens, format,
                                                         history)
        else:
            answer, tokens_in, tokens_out = _call_ollama(question, system, model, temperature, context_window,
                                                         max_tokens, format, history)
        ms = int((time.perf_counter() - start) * 1000)
        saved = {"answer": answer, "ms": ms, "tokens_in": tokens_in, "tokens_out": tokens_out}
        if RECORD:
            _save(script, key, saved)
    last_ms, last_tokens_in, last_tokens_out = saved["ms"], saved["tokens_in"], saved["tokens_out"]
    return saved["answer"]


def mode():
    """One line that says where the answers come from, printed at the top of every script."""
    if REPLAY:
        return f"Model: {MODEL} (replay: answers recorded earlier, no model called)"
    return f"Model: {MODEL} on {PROVIDER} (live)"


# --- Talking to the model -----------------------------------------------------------------

def _format_key(format):
    """How the format is written in a recording key: none, json, or the schema itself."""
    if format is None:
        return "none"
    return format if isinstance(format, str) else "schema " + json.dumps(format, sort_keys=True)


def _messages(question, system, history=None):
    """The chat: an optional system message, the earlier turns if any, then the user's question."""
    messages = [{"role": "system", "content": system}] if system else []
    return messages + list(history or []) + [{"role": "user", "content": question}]


def _call_ollama(question, system, model, temperature, context_window, max_tokens, format, history):
    host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    body = {"model": model, "messages": _messages(question, system, history), "stream": False, "options": {}}
    if format is not None:
        body["format"] = format  # "json", or a JSON Schema: Ollama then only lets the model write matching text
    if temperature is not None:
        body["options"]["temperature"] = float(temperature)
    if context_window is not None:
        body["options"]["num_ctx"] = context_window
    if max_tokens is not None:
        body["options"]["num_predict"] = max_tokens
    request = urllib.request.Request(f"{host}/api/chat", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=600) as response:
            data = json.load(response)
    except urllib.error.HTTPError as error:
        raise SystemExit(f"Ollama said: {error.read().decode()[:200]}\nTry: ollama pull {model}")
    except urllib.error.URLError:
        raise SystemExit(f"Could not reach Ollama at {host}. Start the Ollama app, or add --replay.")
    return data["message"]["content"], data.get("prompt_eval_count", 0), data.get("eval_count", 0)


def _call_openai(question, system, model, temperature, max_tokens, format, history):
    import openai  # only needed for the openai provider

    request = {"model": model, "messages": _messages(question, system, history)}
    if format == "json":
        request["response_format"] = {"type": "json_object"}  # OpenAI needs the word "JSON" in the prompt for this
    elif format is not None:
        request["response_format"] = {"type": "json_schema",
                                      "json_schema": {"name": "answer", "schema": format, "strict": True}}
    if max_tokens is not None:
        request["max_completion_tokens"] = max_tokens
    if temperature is not None:
        request["temperature"] = float(temperature)  # some models only accept their default and say so
    try:
        response = openai.OpenAI().chat.completions.create(**request)
    except openai.OpenAIError as error:
        raise SystemExit(f"OpenAI said: {error}")
    usage = response.usage
    return (response.choices[0].message.content or "",
            usage.prompt_tokens if usage else 0, usage.completion_tokens if usage else 0)


# --- Recording and replay -----------------------------------------------------------------

_saved_this_run = set()
_replay_position = {}


def _load(script):
    file = RECORDINGS / f"{script}.json"
    return json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}


def _save(script, key, saved):
    data = _load(script)
    if key not in _saved_this_run:  # a new recording replaces the old one for the same question
        data[key] = []
        _saved_this_run.add(key)
    data[key].append(saved)
    RECORDINGS.mkdir(exist_ok=True)
    (RECORDINGS / f"{script}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n",
                                                encoding="utf-8")


def _replay(script, key, model):
    answers = _load(script).get(key)
    if not answers:
        raise SystemExit(f"No recorded answer for this question with {model}.\n"
                         "Run it once live with --record, or drop --model and --temperature.")
    position = _replay_position.get(key, 0)
    _replay_position[key] = position + 1
    return answers[position % len(answers)]
