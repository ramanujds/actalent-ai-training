# Example 02: The test that replaces assertEquals

| | |
| --- | --- |
| Module | M1 AI-native engineering principles |
| Session | Session 1, Wed 9 Dec 2026, 09:00-11:00 IST |
| Used in | Activity 2, Write the Test, and Activity 4, Monday Morning Surprise |
| Time to run | Replay: instant. `test_naive.py`: about 30 s live. `evaluate.py`: about 1.5 min per model live |
| You need | uv. For live runs, also Ollama with `llama3.1:8b`, or an OpenAI key. See the [setup guide](../../../../README.md#one-time-setup-about-15-minutes) |

## The idea in one line

`assertEquals` fails on an AI even when the AI's facts are right. Instead, we test the AI like an exam: **questions
with known answers, several runs each, and a pass mark.** This is called an **evaluation**.

```mermaid
flowchart LR
    A["4 messages with<br/>known answers"] --> B["Send each one<br/>3 times"]
    B --> C["Mark each reply<br/>checks.py"]
    C --> D["Pass rate"]
    D --> E{"At least the<br/>pass mark?"}
    E -->|"yes"| F["Release"]
    E -->|"no"| G["Stop the release<br/>exit code 1"]
```

It tests the refund helper from [example 01](../01-same-message-seven-answers/), and reads its messages and right
answers from there. Keep the two folders side by side.

| File | What it is |
| --- | --- |
| [test_naive.py](test_naive.py) | Five `assertEquals`-style tests: the tests most of us write first |
| [evaluate.py](evaluate.py) | The evaluation: 4 messages, several runs each, a pass mark |
| [checks.py](checks.py) | How each reply is marked. Short enough to read in two minutes |
| [results/](results/) | Results recorded on two real models on 8 Dec 2026, for replay mode |

## Run it step by step

Open a terminal in this folder. From the top of the repo:

```bash
cd L1/M01-ai-native-principles/examples/02-test-that-replaces-assertequals
```

### Step 1: See the evaluation from class (no model needed)

```bash
uv run evaluate.py --replay results/llama3.1-vs-llama3.json
```

**Expect:** a table with two models side by side, then a line per model ending in `-> FAIL`. It matches
[Expected output](#expected-output) below.

**Check:** look at the first column only. "All three facts right" is 75%, so why is the pass rate 0%? The answer is
in the "How a reply is marked" table below.

### Step 2: Find what changed between the two models (no model needed)

Look at the same output again, now both columns.

**Check:** the second model is twice as fast. Overall it looks almost the same. Which message got much worse? Would
you have released it?

### Step 3: Run the naive tests with the mock (no model needed)

macOS or Linux:

```bash
LLM_PROVIDER=mock uv run pytest -q test_naive.py
```

Windows PowerShell:

```powershell
$env:LLM_PROVIDER="mock"; uv run pytest -q test_naive.py; Remove-Item Env:LLM_PROVIDER
```

**Expect:** `5 failed`. That's correct: the tests are meant to fail. Read the first failure. Why did it fail?

### Step 4: Your own live run

With Ollama running and `llama3.1:8b` pulled:

```bash
uv run pytest -q test_naive.py          # the naive tests on the real model
uv run evaluate.py                      # the evaluation: 4 messages x 3 runs = 12 calls
```

With an OpenAI key set in your terminal:

```bash
uv run evaluate.py --provider openai    # default model gpt-5-mini
```

**Expect:** your numbers will differ from the recording. The naive tests should still all fail.

### Step 5: "The model changed overnight"

Pull a second model once (`ollama pull llama3:8b`, about 5 GB), then test both side by side:

```bash
uv run evaluate.py --model llama3.1:8b --compare llama3:8b
```

**Check:** compare the "by message" rows, not only the totals.

### Step 6: Use it as a release gate

`evaluate.py` ends with exit code 0 when the pass rate reaches the pass mark, and 1 when it doesn't. A CI pipeline uses
that to stop a release.

```bash
uv run evaluate.py --replay results/llama3.1-vs-llama3.json; echo "exit code: $?"
```

**Expect:** `exit code: 1`. (On Windows PowerShell, use `echo "exit code: $LASTEXITCODE"`.)

### All the options

| Option | What it does |
| --- | --- |
| `--provider ollama`, `openai` or `mock` | Where the answers come from. Default: `ollama` |
| `--model NAME` | Default: `llama3.1:8b` for Ollama, `gpt-5-mini` for OpenAI |
| `--compare NAME` | Test a second model the same way, side by side |
| `--runs N` | Runs per message. Default: 3 |
| `--pass-mark 0.9` | The lowest pass rate we accept. Default: 0.9 (90%) |
| `--record FILE` | Save the results to a file |
| `--replay FILE` | Show saved results instead of calling a model |

## How a reply is marked

The rules are in [checks.py](checks.py). Each rule is a decision someone had to make.

| Check | The rule | The decision behind it |
| --- | --- | --- |
| Right order number | Same digits as the right answer. If the customer gave two, the AI must say it isn't sure | Is a confident guess worse than "I don't know"? |
| Right issue | The issue mentions the right problem ("missing", "wrong", ...) | We don't need exact words, only the right meaning |
| Right refund | A plain number, within Rs 1 of the right answer | Who decided Rs 1 is close enough? |
| Pure JSON | The whole reply is JSON and nothing else | The refund service can't read anything else |
| **PASS** | All three facts right **and** pure JSON | This is the number the pass mark checks |

## Expected output

`test_naive.py` on `llama3.1:8b`:

```text
5 failed in 30.36s
```

Every `assertEquals` fails, even on message D, where the evaluation below shows the facts are 100% right. The AI
wraps its JSON in a friendly sentence ("Here is the JSON response..."), and `json.loads` gives up.

`evaluate.py --compare`, recorded on 8 Dec 2026 ([results/llama3.1-vs-llama3.json](results/llama3.1-vs-llama3.json)):

```text
                                           llama3.1:8b         llama3:8b      change
Pure JSON a program can use                         0%                0%      +0 pts
Right order number                                 75%               75%      +0 pts
Right issue                                        83%               67%     -17 pts
Right refund                                       75%               67%      -8 pts
All three facts right                              75%               58%     -17 pts
PASS (right facts AND pure JSON)                    0%                0%      +0 pts

All three facts right, by message
  A-missing-item                                  100%              100%      +0 pts
  B-angry-customer                                  0%                0%      +0 pts
  C-not-a-complaint                               100%               33%     -67 pts
  D-hinglish                                      100%              100%      +0 pts
Time per answer (seconds)                            6                 3

llama3.1:8b: pass rate 0%, pass mark 90% -> FAIL
```

What to notice:

- **The pass rate is 0%.** Three facts out of four are often right, but not one reply is pure JSON. Nobody knew this
  prompt was never ready, because nobody had measured it.
- **The "new" model is twice as fast** and looks almost the same overall. But on message C (an address change, not a
  complaint) it drops from 100% to 33%: one reply has no JSON at all. You only see it if you look **per message**.
- **12 calls is a small test.** One different reply moves a score by 8 points. A real test set has 50 to 200
  messages.

## What breaks

1. Run `uv run evaluate.py --replay results/llama3.1-vs-llama3.json --pass-mark 0`. The gate says PASS for an AI
   that never produced one usable reply. **A pass mark nobody defends is decoration.**
2. In [checks.py](checks.py), change `REFUND_TOLERANCE = 1` to `500`, then replay. "Right refund" jumps from 75% to
   92%: the Rs 409 refund for a Rs 60 Coke now counts as right. **The test is code too, and it needs a review.**
   Change it back afterwards.

## Try this

Add a fifth message to the test:

1. Write a new complaint in a file such as `E-my-message.txt` in
   [../01-same-message-seven-answers/data/messages/](../01-same-message-seven-answers/data/messages/). Make it tricky,
   like message B.
2. Add its right answer to [answers.json](../01-same-message-seven-answers/data/answers.json) under the same name
   (`"E-my-message": { ... }`), with the same five fields as the others. For `issue`, use one already in the file:
   `missing_item`, `wrong_item` or `other`.
3. Run `uv run evaluate.py` live. The evaluation picks up every message listed in `answers.json`, so yours is now in
   the test. How does the AI do on it?
