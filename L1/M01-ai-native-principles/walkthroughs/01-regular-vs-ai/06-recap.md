# Step 6 — Recap

> [Back to index](README.md) · Previous: [Step 5 — Score the AI](05-score-the-ai.md)

## The five steps on one page

| Step | Question | Regular code | AI code |
| --- | --- | --- | --- |
| 1 | Same question, same answer? | Yes, in microseconds, but "Not bad at all" is "negative" | "Positive", "Positive.", "Neutral", in about 200 ms each |
| 2 | Can other code use the answer? | Always the same shape, but finds nothing in "two hundred and fifty rupees" | Reads every message, but usable by code 0 times out of 10 |
| 3 | Does a normal unit test work? | 3 passed | `'Positive' == 'positive'` fails, and one test failed 3 runs out of 10 |
| 4 | Who keeps it safe? | Four `if` statements block Rs 360 and send Rs 900 to a person | Suggests the refund, and is tricked into Rs 100 by a fake note |
| 5 | So how do we test it? | 6 out of 10, every run | 27 out of 30 (PASS) on one model, 24 out of 30 (FAIL) on another |

> **The four ideas to keep**
>
> 1. The same question can get a different answer from an AI, and a wrong answer looks just like a right one.
> 2. An LLM returns text. Check it in code before anything uses it.
> 3. The AI suggests, the code decides. Put a person only where the risk is.
> 4. `assertEquals` can't test an AI. Known answers, many runs and a pass mark can, and you keep running them.

## Quick reference

| Idea | Where you saw it | Where it lives |
| --- | --- | --- |
| Regular code: rules we write | Every step | [rules.py](../../examples/01-regular-vs-ai/rules.py) |
| AI code: one call, text back | Every step | `ask()` in [llm.py](../../examples/01-regular-vs-ai/llm.py) |
| Deterministic vs probabilistic | Step 1 | [01_same_question.py](../../examples/01-regular-vs-ai/01_same_question.py) |
| Temperature | Step 1, "Try this" | `--temperature 0` |
| Check the output before use | Step 2 | `can_code_use_it()` in [02_use_the_output.py](../../examples/01-regular-vs-ai/02_use_the_output.py) |
| Flaky tests | Step 3 | [03_test_ai.py](../../examples/01-regular-vs-ai/03_test_ai.py) |
| The AI suggests, the code decides; human in the loop | Step 4 | `decide()` in [04_ai_suggests_code_decides.py](../../examples/01-regular-vs-ai/04_ai_suggests_code_decides.py) |
| Evaluation: known answers, runs, pass mark | Step 5 | [05_score_the_ai.py](../../examples/01-regular-vs-ai/05_score_the_ai.py) |
| The model changes, your code doesn't | Step 5, "What breaks" | `--model llama3:8b` |

## Words from this module

| Word | Meaning in one sentence |
| --- | --- |
| LLM (large language model) | An AI that writes text one word at a time, picking a likely next word each time |
| Prompt | The question and instructions our code sends to the LLM |
| Deterministic | Same input, same output, every time: regular code |
| Probabilistic | Same input, possibly a different output: an LLM |
| AI-native | An app with an LLM inside it, answering users live |
| Evaluation | Testing an AI with known answers, many runs and a pass mark |
| Human in the loop | A person checks the AI's answer before it takes effect, for the risky cases only |

## What surprised people in these runs

These all happened in the recorded runs, not in theory:

| What happened | Step | The lesson |
| --- | --- | --- |
| The AI answered "Neutral" when told to say "positive or negative" | 1 | An instruction in the prompt is a request, not a guarantee |
| The AI added "Note that I've converted the order ID and amount to numbers..." after the JSON | 2 | The model may add friendly text your code didn't ask for |
| The amount came back as `'250'` once and `250` the other times | 2 | The same field can change type between runs |
| One test failed with `mixed`, `neutral` and `negative` | 3 | A flaky test can fail in different ways each time |
| The AI suggested Rs 100 because of a fake "support team" note | 4 | Text written by a user can steer the AI |
| A different model scored 80% instead of 90% | 5 | Your tests can start failing with no change from you |

## Discussion questions

1. Think of one test in your current project. Would it still work if an LLM were inside the code it tests? Why?
2. Step 2 showed an AI that was right 10 times out of 10 and usable 0 times out of 10. Which number matters more to
   your users?
3. In step 4, who is accountable for the Rs 100 paid for a fake note: the AI, the developer, or the company? What
   would you change?
4. Step 5 passed with exactly 90%. Would you set the bar for refunds at the same level as for reviews?

## Things to try

Ordered from quickest to most involved. Questions you change need a live model, because replay only has the
recorded questions.

| # | Try this | What you'll learn |
| --- | --- | --- |
| 1 | Run every step live, twice. Compare your results with this guide and with your neighbour's | How much live answers really vary |
| 2 | Step 1 with `--temperature 0` (works in replay too) | Steadier answers aren't necessarily right ones |
| 3 | Step 5: add two reviews of your own to `REVIEWS`, with their right answers | Can you find a review that fools the AI but not a person? |
| 4 | Step 5: delete "Reply with one word: positive or negative." from `question()` | How much a small prompt change can move the score |
| 5 | Step 4: change `ASK_A_PERSON_ABOVE` from `500` to `200`, and add a complaint of your own | How the rules change who sees what |
| 6 | On paper: pick UC-1-4 or UC-1-5 from the [use cases](../../use-cases.md). Write the regular-code version, what the AI would do better, the rule in code that keeps users safe, and the pass mark you'd need | Applying all five steps to a new job |

## What's next

M2, foundation models and model selection: which model to use, and what each call costs. Step 1's 200 ms per answer
and step 5's model swap are where that starts.

[Back to the index](README.md) · [Module README](../../README.md)
