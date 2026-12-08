# Example 01: Same message, seven answers

| | |
| --- | --- |
| Module | M1 AI-native engineering principles |
| Session | Session 1, Wed 9 Dec 2026, 09:00-11:00 IST |
| Used in | Bug or Feature? (09:10) and Activity 1, Spot the Difference (09:25) |
| Run by | The instructor. Participants don't need laptops in Session 1 |
| Time to run | About 1 minute for 7 runs on a laptop. Replay is instant |

## The idea in one line

Send the **same** customer message to the **same** AI seven times, and you get seven **different** answers. Turning
the AI's "creativity" down to 0 makes the answers identical, but not correct.

## The app

**Tiffin Rocket** (an invented food delivery app) wants an AI **refund helper**. It reads a customer's complaint and
fills in five fields, so the refund can be paid without a person:

```json
{ "order_id": "TR-48213", "issue": "missing_item", "item": "Paneer Tikka", "refund_amount": 280, "mood": "polite" }
```

How the refund helper works:

```mermaid
flowchart LR
    M["Customer message"] --> P["Prompt<br/>prompts.py"]
    P --> L["LLM<br/>llama3.1:8b or an OpenAI model"]
    L --> R["Reply<br/>should be pure JSON"]
    R --> S["Refund service<br/>pays the money"]
```

Tiffin Rocket's refund rule is simple: **refund the price of anything missing or wrong**. Late or cold food gets an
apology coupon, not money back.

| File | What it is |
| --- | --- |
| [prompts.py](prompts.py) | The prompt. It is loose on purpose: no refund rule, no list of issues, no "JSON only". Session 3 fixes it |
| [data/messages/](data/messages/) | Four customer messages. **B (the angry customer)** is the one that goes wrong |
| [data/answers.json](data/answers.json) | The right answer for each message. Example 02 uses it |
| [data/long-message.txt](data/long-message.txt) | The message for the Bug or Feature? opener |
| [llm.py](llm.py) | A small client for Ollama, OpenAI or a mock. Settings come from environment variables |

Message B is hard for an AI, and for a person too: it is angry and sarcastic ("Great service as always :)"), it
mentions three prices, and the customer gives **two** possible order numbers.

## How to run it

You need [uv](https://docs.astral.sh/uv/) (`brew install uv`) and [Ollama](https://ollama.com) with one model pulled.

```bash
cd L1/M01-ai-native-principles/examples/01-same-message-seven-answers
ollama pull llama3.1:8b

uv run spot_the_difference.py                        # 7 runs of message B
uv run spot_the_difference.py --temperature 0        # "less creative"
uv run spot_the_difference.py --task summary         # 3 summaries of one long message
uv run spot_the_difference.py --replay runs/B-llama3.1-default.json   # no model needed

# Other options
uv run spot_the_difference.py --message D-hinglish   # any file in data/messages
uv run spot_the_difference.py --provider openai      # needs OPENAI_API_KEY; default model gpt-5-mini
uv run spot_the_difference.py --provider mock        # dry run with fake answers, clearly labelled
```

## Expected output

Recorded on 8 Dec 2026 with `llama3.1:8b` ([runs/B-llama3.1-default.json](runs/B-llama3.1-default.json)):

```text
field          | run 1          | run 2          | run 3          | run 4          | run 5          | run 6 ...
order_id       | 50217          | 50217          | 50217          | (no JSON)      | 50217          | 50217        <-- differs
refund_amount  | 409            | 349 + 60 = 4.. | 429            | (no JSON)      | 349 + 60       | 349 + 60 + 80  <-- differs
mood           | Frustrated     | Angry          | Frustrated     | (no JSON)      | frustrated     | Angry        <-- differs

Different answers:             7 out of 7
Pure JSON a program can use:   0 out of 7
Refund amounts it gave:        409 | 349 + 60 = 409 (...) | 429 | 349 + 60 | 349 + 60 + 80 | 489
Right refund (Rs 60):          0 out of 7
Picked an order number anyway: 6 out of 7 (the customer gave two)
```

Point at three things:

1. **The refund.** The right answer is Rs 60 (the missing Coke). The AI said 409, 429 and 489, and three times it
   wrote a sum like `349 + 60` where a number should be. At 2 lakh complaints a day, that is real money.
2. **The order number.** The customer gave two. The AI picked one in 6 of 7 runs and said nothing about guessing.
3. **Run 4.** The AI refused: "I cannot provide a refund for a customer." The same question, a completely different
   kind of answer.

Your own run will be different. Don't promise the room particular numbers, only that the answers will differ.

## What breaks

Turn the temperature to 0 ([runs/B-llama3.1-temp0.json](runs/B-llama3.1-temp0.json)):

```text
Different answers:             1 out of 7
Pure JSON a program can use:   0 out of 7
Refund amounts it gave:        449
Right refund (Rs 60):          0 out of 7
```

Seven identical answers, all wrong: a refund of Rs 449 every time, and still not pure JSON. **Consistent is not the
same as correct.**

On many hosted models (for example OpenAI's `gpt-5-mini`) you can't even try: they reject temperature 0 with an
HTTP 400 error, and the script prints the error.

> You can't switch the variation off with a setting. You handle it with the code around the AI: clear rules in the
> prompt (Session 3), a check on the output (Session 4) and a test that measures it (example 02).

## Before the session

1. The night before, record fresh runs: `--record runs/B-tonight.json`, the same with `--temperature 0`, and
   `--task summary --record runs/summary-tonight.json`.
2. In class, run live first. If Ollama is slow, use `--replay` with tonight's file. The files in [runs/](runs/) are
   the backup for the backup.
3. Make the terminal at least 150 columns wide, with a large font.
