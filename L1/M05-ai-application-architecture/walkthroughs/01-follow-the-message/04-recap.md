# Step 4: Recap

> [Back to index](README.md) · Previous: [Step 3](03-when-a-layer-fails.md)

## The three steps on one page

| Step | Question | What the run showed |
| --- | --- | --- |
| 1 | Where do the time and the money go? | The model: over 99.9% of the time and all of the tokens. A retry doubled a request's time |
| 2 | Who remembers what the customer said? | Not the model. Stateless: 6 of 20 right. Stateful: 10 of 20, with the tokens growing from 178 to 290 a turn. Regular code with a session: all right |
| 3 | One layer fails. Where does it show? | The database failed, the model guessed, the weak design paid 9 wrong refunds out of 12 with no error |

> **The four ideas to keep**
>
> 1. Every AI app has the same four layers: prompt, context, model, and the code around them.
> 2. The time and the money pile up in the model layer. Count the calls and the tokens before you tune anything else.
> 3. The model remembers nothing. State lives in your app, as data, and code does the sums.
> 4. A failure in one layer shows up in another, often as a confident answer. Stop it in the code layer.

## The whole helper, with what each layer is for

```mermaid
flowchart LR
    U([Customer]) --> R["Code: receive<br/>keep the chat state"]
    R --> X["Context: this order<br/>no order? a person"]
    X --> P["Prompt: rules,<br/>format, facts"]
    P --> M["Model: one call<br/>the time and the cost"]
    M --> K{"Code: check<br/>shape and rules"}
    K -->|pass| Pay[Code: pay]
    K -->|blocked once| P
    K -->|blocked twice,<br/>or above the limit| H[A person]
```

## How to read any AI app's design

| Ask | Because |
| --- | --- |
| Which layer is each part? | You can't find a weak point in a box you can't name |
| How many model calls per request, with how many tokens? | That's the time and the money (step 1) |
| Who keeps the state, and where? | The model doesn't (step 2) |
| What happens when each layer fails, or is slow? | A failure shows up in a later layer, often as a confident answer (step 3) |
| Where does an AI answer turn into an action? | That's where the check belongs (M4) |

## Quick reference

| Idea | Where you saw it | Where it lives |
| --- | --- | --- |
| The four layers | All steps | `get_context()`, `build_prompt()`, `call_model()`, `check()`, `pay()` in [helper.py](../../examples/01-follow-the-message/helper.py) |
| The trace | Step 1 | `_step()` in [helper.py](../../examples/01-follow-the-message/helper.py) |
| Conversation history | Step 2 | `ask(..., history=...)` in [llm.py](../../examples/01-follow-the-message/llm.py) |
| No order, no model call | Step 3 | `handle(..., safe=True)` in [helper.py](../../examples/01-follow-the-message/helper.py) |

## Words from this module

| Word | Meaning in one sentence |
| --- | --- |
| Architecture layer | A part of the app with one job (prompt, context, model or code) that you can time, test and change on its own |
| Latency (from M2) | How long the user waits between sending a request and getting the answer |
| Stateless | Keeps nothing between two requests: every request starts from nothing |
| Stateful | Keeps something between requests, such as the conversation so far |
| Conversation history | The earlier messages of a chat, which the app sends to the model again with each new message |
| Reference architecture | A drawing of a typical design for a kind of app, used as a starting point and to review against |

## Discussion questions

1. Think of a feature in your project that could use an LLM. Draw its four layers. Which box moves money or data?
2. Step 1: your helper must answer in under half a second. What would you change?
3. Step 2: which state in your project lives in a session today? Where would an AI chat keep its own?
4. Step 3: name one call in your code that catches an exception and carries on with a default.

## Things to try

| # | Try this | What you'll learn |
| --- | --- | --- |
| 1 | Run every step live and compare with this guide | Which numbers move from run to run |
| 2 | Step 1 with `--model llama3.2:1b` | How much time a smaller model saves, and what it costs in right answers |
| 3 | Step 2: add a fifth turn to `TURNS` | How fast the tokens grow |
| 4 | Step 3: change `DOWN` to all ten orders | What a full outage looks like in each design |
| 5 | Read the [architecture read](../../lab/README.md) brief | Getting ready for the Weakest Link |

## What's next

The [Weakest Link](../../lab/README.md): a one-page design of the refund helper, version 2, with 6 planted weak
points. Then the Gate 1 briefing. Gate 1, on Wed 16 Dec, covers M1 to M5.

[Back to the index](README.md) · [Module README](../../README.md)
