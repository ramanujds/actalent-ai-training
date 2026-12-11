# Context lab starter

The starting point for the [context lab](../README.md). Edit `helper.py` and `prompt.txt`, then run
`uv run score.py`.

```bash
uv sync
uv run score.py --replay    # the starting score, without a model
uv run score.py             # your own helper, needs Ollama with llama3.1:8b
```

| File | Edit it? |
| --- | --- |
| `helper.py` | Yes: the three TODOs |
| `prompt.txt` | Yes |
| `cases.py` | Only to add complaints at the bottom |
| `store.py`, `refund_service.py`, `score.py`, `llm.py` | No |

`scores.log` records every live run.
