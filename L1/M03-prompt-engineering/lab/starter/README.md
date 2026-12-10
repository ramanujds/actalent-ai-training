# Prompt lab starter

The starting point for the [prompt lab](../README.md). Edit `prompt.txt`, then run `uv run score.py`.

```bash
uv sync
uv run score.py --replay    # the starting score, without a model
uv run score.py             # your own prompt, needs Ollama with llama3.1:8b
```

`scores.log` records every live run.
