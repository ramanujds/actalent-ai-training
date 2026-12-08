# Example 02: The test that replaces assertEquals

| | |
| --- | --- |
| Module | M1 AI-native engineering principles |
| Session | Session 1, Wed 9 Dec 2026, 09:00-11:00 IST |
| Used in | Activity 2, Write the Test (09:45) and Activity 4, Monday Morning Surprise (10:35) |
| Run by | The instructor |
| Time to run | `test_naive.py` about 30 s. `evaluate.py` about 1.5 min per model. Replay is instant |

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

It tests the refund helper from [example 01](../01-same-message-seven-answers/). Keep the two folders side by side.

## How to run it

```bash
cd L1/M01-ai-native-principles/examples/02-test-that-replaces-assertequals

# 1. The tests most of us write first (they all fail)
LLM_PROVIDER=ollama uv run pytest -q test_naive.py

# 2. The evaluation: 4 messages x 3 runs, pass mark 90%
uv run evaluate.py --provider ollama

# 3. "The model changed overnight": the same evaluation on two models, side by side
uv run evaluate.py --provider ollama --model llama3.1:8b --compare llama3:8b

# Show saved results, no model needed
uv run evaluate.py --replay results/llama3.1-vs-llama3.json
```

`evaluate.py` exits with code 1 when the pass rate is below the pass mark, so a CI pipeline can stop a release.

## How a reply is marked

The rules are in [checks.py](checks.py), and it is short enough to show on screen. Each rule is a decision someone
has to make.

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

What to say:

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
