# Example 01: Same message, seven answers

| | |
| --- | --- |
| Module | M1 AI-native engineering principles |
| Session | Session 1, Wed 9 Dec 2026, 09:00-11:00 IST |
| Used in | Bug or Feature? and Activity 1, Spot the Difference |
| Time to run | Replay: instant. A live run: about 1 minute for 7 answers on a laptop |
| You need | uv. For live runs, also Ollama with `llama3.1:8b`, or an OpenAI key. See the [setup guide](../../../../README.md#one-time-setup-about-15-minutes) |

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
| [spot_the_difference.py](spot_the_difference.py) | The program you run. It sends one message several times and compares the answers |
| [prompts.py](prompts.py) | The prompt. It is loose on purpose: no refund rule, no list of issues, no "JSON only". Session 3 fixes it |
| [data/messages/](data/messages/) | Four customer messages. **B (the angry customer)** is the one that goes wrong |
| [data/answers.json](data/answers.json) | The right answer for each message |
| [data/long-message.txt](data/long-message.txt) | The message for the Bug or Feature? opener |
| [runs/](runs/) | Answers recorded on a real model on 8 Dec 2026, for replay mode |
| [llm.py](llm.py) | A small client for Ollama, OpenAI or a mock. Settings come from environment variables |

Message B is hard for an AI, and for a person too: it is angry and sarcastic ("Great service as always :)"), it
mentions three prices, and the customer gives **two** possible order numbers.

## Run it step by step

Open a terminal in this folder. From the top of the repo:

```bash
cd L1/M01-ai-native-principles/examples/01-same-message-seven-answers
```

The first command takes a minute longer while uv downloads Python and the `openai` library. After that it's fast.

### Step 1: See the answers from class (no model needed)

```bash
uv run spot_the_difference.py --replay runs/B-llama3.1-default.json
```

**Expect:** a table with one row per field and one column per run, with `<-- differs` next to the rows that changed,
and a summary underneath. It matches [Expected output](#expected-output) below.

**Check:** find the `refund_amount` row. Is any run the right refund for message B? Read
[data/messages/B-angry-customer.txt](data/messages/B-angry-customer.txt) and decide for yourself first.

### Step 2: See what "creativity 0" does (no model needed)

```bash
uv run spot_the_difference.py --replay runs/B-llama3.1-temp0.json
```

**Expect:** `Different answers: 1 out of 7`.

**Check:** the answers are all the same now. Are they right?

### Step 3: See the Bug or Feature? summaries (no model needed)

```bash
uv run spot_the_difference.py --replay runs/summary-llama3.1-default.json
```

**Expect:** three summaries of [data/long-message.txt](data/long-message.txt), and how many mention the allergy and the
double charge.

### Step 4: Check your setup with the mock (no model needed)

```bash
uv run spot_the_difference.py --provider mock --runs 3
```

**Expect:** a 3-column table and the line `MOCK: simulated answers, not a real model.` The answers are fake; this
step only proves your setup works.

### Step 5: Your own live run

With Ollama running and `llama3.1:8b` pulled:

```bash
uv run spot_the_difference.py                        # 7 runs of message B
uv run spot_the_difference.py --temperature 0        # the same, "least creative"
```

With an OpenAI key set in your terminal:

```bash
uv run spot_the_difference.py --provider openai      # default model gpt-5-mini
```

**Expect:** a table like step 1, but with **your own** numbers. They will not match the recording, and that's the
point of the example.

### Step 6: Try the other messages

```bash
uv run spot_the_difference.py --message A-missing-item
uv run spot_the_difference.py --message C-not-a-complaint
uv run spot_the_difference.py --message D-hinglish
uv run spot_the_difference.py --message B-angry-customer --show-raw   # also print every reply in full
```

**Check:** which message does the AI find easiest? Which one does it get wrong most often? Compare with
[data/answers.json](data/answers.json).

### All the options

| Option | What it does |
| --- | --- |
| `--task refund` or `--task summary` | Fill in the refund fields (default), or write 3 summaries of the long message |
| `--message NAME` | Any file in `data/messages`, without `.txt`. Default: `B-angry-customer` |
| `--runs N` | How many times to send it. Default: 7 for refund, 3 for summary |
| `--provider ollama`, `openai` or `mock` | Where the answers come from. Default: `ollama` |
| `--model NAME` | Default: `llama3.1:8b` for Ollama, `gpt-5-mini` for OpenAI |
| `--temperature 0` | The "creativity" setting. 0 is the least creative |
| `--record FILE` | Save the answers to a file |
| `--replay FILE` | Show saved answers instead of calling a model |
| `--show-raw` | Also print every reply in full |

To keep your settings in a file instead, copy [.env.example](.env.example) to `.env`, fill it in, and run
`uv run --env-file .env spot_the_difference.py`. Never commit `.env`.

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

What to notice:

1. **The refund.** The right answer is Rs 60 (the missing Coke). The AI said 409, 429 and 489, and three times it
   wrote a sum like `349 + 60` where a number should be. At 2 lakh complaints a day, that is real money.
2. **The order number.** The customer gave two. The AI picked one in 6 of 7 runs and didn't say it was guessing.
3. **Run 4.** The AI refused: "I cannot provide a refund for a customer." The same question got a completely
   different kind of answer.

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

## Try this

Open [prompts.py](prompts.py) and read `REFUND_PROMPT`. Write down three things a new support agent would need to be
told that the prompt doesn't say. Keep your list: you'll use it in the Session 3 prompt lab.
