"""The AI code: one function, ask(), that sends a question to an LLM and returns its answer as text.

Settings come from environment variables, so no key is ever written in the code:
  LLM_PROVIDER    ollama (default: a model on your laptop) or openai (a hosted model)
  LLM_MODEL       default llama3.1:8b for ollama, gpt-5-mini for openai
  OLLAMA_HOST     default http://localhost:11434
  OPENAI_API_KEY  needed only for openai

Flags you can add to any script in this folder, and to pytest:
  --replay          use answers recorded earlier: no model needed
  --record          call the model and save its answers, for --replay later
  --model NAME      use another model for this run, for example --model llama3:8b
  --temperature N   how adventurous the model is: 0 is the least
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

last_ms = 0  # how long the last call took, in milliseconds


def ask(question):
    """Send one question to the model and return its answer as text."""
    global last_ms
    key = f"{MODEL} | temperature {TEMPERATURE or 'default'} | {question}"
    script = Path(sys._getframe(1).f_code.co_filename).stem  # the script that called ask()
    if REPLAY:
        answer, last_ms = _replay(script, key)
        return answer

    start = time.perf_counter()
    answer = _call_openai(question) if PROVIDER == "openai" else _call_ollama(question)
    last_ms = int((time.perf_counter() - start) * 1000)
    if RECORD:
        _save(script, key, answer, last_ms)
    return answer


def mode():
    """One line that says where the answers come from, printed at the top of every script."""
    if REPLAY:
        return f"Model: {MODEL} (replay: answers recorded earlier, no model called)"
    return f"Model: {MODEL} on {PROVIDER} (live)"


# --- Talking to the model -----------------------------------------------------------------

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


def _call_openai(question):
    import openai  # only needed for the openai provider

    request = {"model": MODEL, "messages": [{"role": "user", "content": question}]}
    if TEMPERATURE is not None:
        request["temperature"] = float(TEMPERATURE)  # some models only accept their default and say so
    try:
        response = openai.OpenAI().chat.completions.create(**request)
    except openai.OpenAIError as error:
        raise SystemExit(f"OpenAI said: {error}")
    return response.choices[0].message.content or ""


# --- Recording and replay -----------------------------------------------------------------

_saved_this_run = set()
_replay_position = {}


def _load(script):
    file = RECORDINGS / f"{script}.json"
    return json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}


def _save(script, key, answer, ms):
    data = _load(script)
    if key not in _saved_this_run:  # a new recording replaces the old one for the same question
        data[key] = []
        _saved_this_run.add(key)
    data[key].append({"answer": answer, "ms": ms})
    RECORDINGS.mkdir(exist_ok=True)
    (RECORDINGS / f"{script}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _replay(script, key):
    answers = _load(script).get(key)
    if not answers:
        raise SystemExit(f"No recorded answer for this question with {MODEL}.\n"
                         "Run it once live with --record, or drop --model and --temperature.")
    position = _replay_position.get(key, 0)
    _replay_position[key] = position + 1
    saved = answers[position % len(answers)]
    return saved["answer"], saved["ms"]
