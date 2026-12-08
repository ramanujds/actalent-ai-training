"""One small client for three back ends, so the demos can run anywhere.

  ollama  A local open-weight model through Ollama's HTTP API. Needs `ollama serve` and a pulled model.
  openai  A hosted model through the OpenAI Python SDK. Needs OPENAI_API_KEY.
  mock    No model at all: simulated variation for a dry run without a network. Every mock output is
          labelled as such. Never present mock output to the room as a real model's.

Configuration comes from environment variables, so no key or endpoint is ever in the code:
  LLM_PROVIDER             ollama | openai | mock        (default: ollama)
  LLM_MODEL                model name for that provider  (default: llama3.1:8b, or gpt-5-mini for openai)
  OLLAMA_HOST              default http://localhost:11434
  OPENAI_API_KEY           required for openai
  OPENAI_REASONING_EFFORT  optional, for reasoning models only: minimal | low | medium | high
"""
from __future__ import annotations

import json
import os
import random
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

DEFAULT_MODELS = {"ollama": "llama3.1:8b", "openai": "gpt-5-mini", "mock": "mock"}


class ParameterRejected(Exception):
    """The API refused a request parameter, typically a temperature the model does not accept."""


@dataclass
class Reply:
    text: str
    model: str
    latency_ms: int
    input_tokens: int | None = None
    output_tokens: int | None = None


def settings(provider: str | None = None, model: str | None = None) -> tuple[str, str]:
    provider = provider or os.environ.get("LLM_PROVIDER") or "ollama"
    if provider not in DEFAULT_MODELS:
        raise SystemExit(f"Unknown provider {provider!r}. Use ollama, openai or mock.")
    model = model or os.environ.get("LLM_MODEL") or DEFAULT_MODELS[provider]
    return provider, model


def complete(prompt: str, *, provider: str, model: str, temperature: float | None = None,
             seed: int | None = None, mock_answer: dict | None = None) -> Reply:
    if provider == "ollama":
        return _ollama(prompt, model, temperature, seed)
    if provider == "openai":
        return _openai(prompt, model, temperature, seed)
    return _mock(prompt, temperature, seed, mock_answer)


# --- OpenAI ---------------------------------------------------------------------------------

def _openai(prompt: str, model: str, temperature: float | None, seed: int | None) -> Reply:
    import openai  # imported here so the ollama and mock paths need no SDK

    client = openai.OpenAI()  # reads OPENAI_API_KEY (and OPENAI_BASE_URL, if set) from the environment
    request: dict = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    # Only send what was asked for: reasoning models reject a temperature other than their default.
    if temperature is not None:
        request["temperature"] = temperature
    if seed is not None:
        request["seed"] = seed
    if os.environ.get("OPENAI_REASONING_EFFORT"):
        request["reasoning_effort"] = os.environ["OPENAI_REASONING_EFFORT"]
    start = time.perf_counter()
    try:
        response = client.chat.completions.create(**request)
    except openai.AuthenticationError:
        raise SystemExit("OpenAI rejected the credentials. Set OPENAI_API_KEY.")
    except openai.NotFoundError:
        raise SystemExit(f"Model {model!r} was not found, or this key has no access to it. Check LLM_MODEL.")
    except openai.RateLimitError:
        raise SystemExit("Rate limited by the API (or out of credit). Wait a minute, lower --runs, or use --replay.")
    except openai.BadRequestError as error:
        # The usual cause in this demo: a temperature the model does not accept. Show the API's own words.
        raise ParameterRejected(f"{model} rejected the request with HTTP 400: {error.message}")
    except openai.APIConnectionError:
        raise SystemExit("Could not reach the OpenAI API. Check the network, or use --replay.")
    latency = int((time.perf_counter() - start) * 1000)

    message = response.choices[0].message
    text = f"[refused by the model] {message.refusal}" if message.refusal else (message.content or "")
    usage = response.usage
    return Reply(text, response.model, latency,
                 usage.prompt_tokens if usage else None, usage.completion_tokens if usage else None)


# --- Ollama ---------------------------------------------------------------------------------

def _ollama(prompt: str, model: str, temperature: float | None, seed: int | None) -> Reply:
    host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    options = {}
    if temperature is not None:
        options["temperature"] = temperature
    if seed is not None:
        options["seed"] = seed
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": options,
    }).encode()
    request = urllib.request.Request(f"{host}/api/chat", data=body, headers={"Content-Type": "application/json"})
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            data = json.load(response)
    except urllib.error.HTTPError as error:
        raise SystemExit(f"Ollama returned HTTP {error.code}: {error.read().decode()[:200]}. Is {model!r} pulled?")
    except urllib.error.URLError:
        raise SystemExit(f"Could not reach Ollama at {host}. Start it with `ollama serve`.")
    latency = int((time.perf_counter() - start) * 1000)
    return Reply(data["message"]["content"], model, latency, data.get("prompt_eval_count"), data.get("eval_count"))


# --- Mock -----------------------------------------------------------------------------------

_MOCK_SUMMARIES = [
    "[mock] Ankit's order TR-61904 arrived 20 minutes late because of rain; the delivery partner was polite.",
    "[mock] Customer reports peanuts in noodles despite an allergy note, and says they were charged Rs 412 twice.",
    "[mock] Order TR-61904 was late and the customer was double charged. Please check the payment.",
]


def _mock(prompt: str, temperature: float | None, seed: int | None, answer: dict | None) -> Reply:
    """Simulated variation of the kinds real models show. Clearly labelled, never a model."""
    rng = random.Random(seed)
    calm = temperature == 0
    if not isinstance(answer, dict):
        text = _MOCK_SUMMARIES[0] if calm else rng.choice(_MOCK_SUMMARIES)
        return Reply(text, "mock", 0)

    out = dict(answer)
    if not calm:
        if out.get("order_id") is None and rng.random() < 0.6:
            out["order_id"] = rng.choice(["50217", "50271", "TR-50217"])  # a guess presented as a fact
        if rng.random() < 0.4:
            out["refund_amount"] = rng.choice([409, 489, f"Rs {out['refund_amount']}"])
        if rng.random() < 0.4:
            out["mood"] = rng.choice(["frustrated", "sarcastic", "happy"])
        if rng.random() < 0.3:
            out["issue"] = "Late delivery and missing item"
    text = json.dumps(out, indent=2)
    if not calm and rng.random() < 0.3:
        text = "Here is the JSON:\n```json\n" + text + "\n```"
    return Reply("[mock]\n" + text, "mock", 0)
