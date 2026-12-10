# Step 6: Recap

> [Back to index](README.md) · Previous: [Step 5](05-temperature.md)

## The five steps on one page

| Step | Question | What the run showed |
| --- | --- | --- |
| 1 | Why isn't a prompt that worked once enough? | Right on the first try, right on 27 of 50 answers |
| 2 | Which fixes are real? | Shouting 50%, a role 54%, the rules 100% |
| 3 | Where do the instructions go? | Notes only: a system message keeps rules tidy. It is not a lock |
| 4 | Do examples help? | 3 alike: 84%. No examples: 98%. 4 varied: 100% |
| 5 | Does temperature fix it? | Steady everywhere. Right on llama3.1:8b (30 of 30), mostly right on llama3:8b, wrong on llama3.2:1b |

> **The four ideas to keep**
>
> 1. A prompt that worked once is not a spec. Score it on repeated runs and keep the pass rate.
> 2. A fix counts only if the pass rate goes up. Rules and varied examples were cures. Shouting and a role were not.
> 3. A system message keeps a prompt tidy, but it is not a lock. Rules in code are the guarantee.
> 4. Temperature 0 makes answers steady, not right. Score again whenever the prompt or the model changes.

## The loop

```mermaid
flowchart LR
    A[Score the prompt] --> B[Read the wrong answers]
    B --> C[Change one thing]
    C --> D{Pass rate up?}
    D -->|Yes| E[Keep it, save the score]
    D -->|No| F[Undo it]
    E --> A
    F --> A
```

## A prompt is code

| Habit for code | The same habit for a prompt |
| --- | --- |
| Keep it in version control | Keep the prompt in a file, not in a chat window |
| Write a test | A script that scores it on repeated runs |
| Run the tests before you merge | Score the prompt before you change it, and again after |
| Re-run the tests when a dependency changes | Re-score when the model changes |
| Don't trust a green test that ran once | Don't trust a prompt that worked once |

## Quick reference

| Idea | Where you saw it | Where it lives |
| --- | --- | --- |
| Scoring a prompt | Step 1 | `score()` and `check()` in [refund.py](../../examples/01-repeatable-prompts/refund.py) |
| The parts of a prompt | Step 2 | `build_prompt()` in [refund.py](../../examples/01-repeatable-prompts/refund.py) |
| System message | Step 3 | `ask(question, system=...)` in [llm.py](../../examples/01-repeatable-prompts/llm.py) |
| Few-shot examples | Step 4 | `WHOLE_ORDER` and `VARIED` in [04_few_shot.py](../../examples/01-repeatable-prompts/04_few_shot.py) |
| Temperature | Step 5 | `ask(question, temperature=...)` in [llm.py](../../examples/01-repeatable-prompts/llm.py) |

## Words from this module

| Word | Meaning in one sentence |
| --- | --- |
| Pass rate | The share of answers that are right when you ask the same questions many times |
| Role | A line that tells the model who to act as, such as "a careful support agent" |
| System message | The first message of a chat: instructions that stay the same for every request |
| Few-shot prompt | A prompt that includes worked examples: a question with its right answer |
| Temperature | A setting for how adventurous the model is: 0 gives the same answer each time |
| Prompt injection | Text in the user's input that gives the AI orders, hoping it will follow them (M11) |

## Discussion questions

1. Think of a prompt you've used at work. Do you know its pass rate? How would you find out?
2. In step 2, which fix would you have tried first before you saw the numbers?
3. Step 3: what rule in your own code should never depend on what the AI says?
4. Step 5: when the model behind a prompt changes, what should run before the change goes live?

## Things to try

| # | Try this | What you'll learn |
| --- | --- | --- |
| 1 | Run every step live and compare with this guide | Which numbers move from run to run |
| 2 | Step 2: add a fix of your own to `FIXES` | Whether your idea is a cure or a placebo |
| 3 | Lab: move your rules into `system.txt` and compare the scores | Whether a system message helps on your machine |
| 4 | Step 4: write 4 examples of your own | Whether you can beat 100% |
| 5 | Step 5: add `--model` for another model you have | Whether the prompt carries over |
| 6 | Read the [prompt lab](../../lab/README.md) and run its starter once | Getting ready for Saturday |

## What's next

On Saturday morning you get a refund prompt that scores about 50%, and you improve it to 90% with the method from steps 1
to 5. The brief is in the [prompt lab](../../lab/README.md). After that, M4: context engineering and structured
outputs.

[Back to the index](README.md) · [Module README](../../README.md)
