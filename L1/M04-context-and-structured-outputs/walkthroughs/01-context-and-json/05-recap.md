# Step 5: Recap

> [Back to index](README.md) · Previous: [Step 4](04-check-at-the-boundary.md)

## The four steps on one page

| Step | Question | What the run showed |
| --- | --- | --- |
| 1 | Which facts do we send? | Total only 23 of 50. Today's menu 27. This order 38. Everything 42, for 7 times the tokens, and a tie when run again |
| 2 | How do we get an answer the service accepts? | Ask nicely: 45 of 50 accepted. JSON mode: 45. Schema mode: 50 |
| 3 | What does a perfect shape tell us? | Nothing about the facts: 50 of 50 accepted, 24 of 50 right with the total only |
| 4 | What does the code do with an answer it can't trust? | Without a check, 10 of 30 paid right. With a check and one retry, 19 of 30. Wrong amounts that break no rule still get through |

> **The four ideas to keep**
>
> 1. The AI only knows what you send. Send the right facts, not all the facts, and measure the choice.
> 2. Valid JSON is not valid data. Give the model the schema, and the service accepts every answer.
> 3. A schema checks the shape, never the facts. A wrong refund in a perfect shape goes straight to payment.
> 4. The AI suggests, the code decides. Check at the boundary, retry once with the reason, and send the rest to a
>    person.

## The whole path

```mermaid
flowchart LR
    D[(App data:<br/>the order)] --> C[Context:<br/>the right facts]
    C --> P[Prompt]
    P --> M[Model,<br/>schema mode]
    M --> V{Check at<br/>the boundary}
    V -->|OK| S[Refund service]
    V -->|Rule broken| R[Retry once,<br/>with the reason]
    R --> V
    V -->|Still broken,<br/>or above the limit| H[A person]
```

## Where the facts come from in developer work

The same choice, for jobs you do every week:

| Job | Send | Leave out |
| --- | --- | --- |
| Review a pull request | The diff, the files it touches, the team's coding rules | The whole repository |
| Write unit tests | The method, the classes it uses, an existing test as an example | Unrelated modules |
| Explain an error | The stack trace, the method it points to, the library versions | The full day's log |
| Answer a customer | This customer's order, the policy point that applies | Other customers' data |

The last column matters for cost and accuracy, and for safety: a fact you never send can't leak (M11).

## Quick reference

| Idea | Where you saw it | Where it lives |
| --- | --- | --- |
| Context choices | Step 1 | `order_text()`, `menu_text()`, `everything_text()` in [refund.py](../../examples/01-context-and-json/refund.py) |
| The schema | Steps 2 and 3 | `SCHEMA` in [service.py](../../examples/01-context-and-json/service.py) |
| JSON mode and schema mode | Step 2 | `ask(question, format=...)` in [llm.py](../../examples/01-context-and-json/llm.py) |
| The shape check | Steps 2 and 3 | `check_shape()` in [service.py](../../examples/01-context-and-json/service.py) |
| The rules check, retry and person | Step 4 | `check_rules()` in [service.py](../../examples/01-context-and-json/service.py), `with_the_check()` in [04_check_at_the_boundary.py](../../examples/01-context-and-json/04_check_at_the_boundary.py) |

## Words from this module

| Word | Meaning in one sentence |
| --- | --- |
| Context | The facts you send to the model along with the question, such as this customer's order |
| Context engineering | Choosing which facts to send for each request, and checking the choice with a score |
| Structured output | An answer in a fixed shape that a program can read, such as JSON with named fields |
| Schema | A description of that shape: the fields, their types and the values allowed |
| JSON mode, schema mode | Model settings: JSON mode only allows valid JSON; schema mode only allows JSON that fits the schema |
| Validation at the boundary | Checking an AI answer in regular code at the point where it enters the code that acts on it |

## Discussion questions

1. Think of a feature in your project that could use an LLM. Which facts would it need, and where do they live today?
2. Step 1: when is sending "everything" worth the tokens?
3. Step 3: name a place in your own code where a value has the right type and could still be wrong.
4. Step 4: which rule in your project should never depend on what an AI says?

## Things to try

| # | Try this | What you'll learn |
| --- | --- | --- |
| 1 | Run every step live and compare with this guide | Which numbers move from run to run |
| 2 | Step 1: add `order_text(o) + "\n\n" + POLICY` as a fifth choice | Whether the policy is the part of "Everything" that helps |
| 3 | Step 2 with `LLM_PROVIDER=openai` | Whether a hosted model needs schema mode too |
| 4 | Step 4: set `APPROVAL_LIMIT = 200` in service.py | How many refunds a person would have to look at |
| 5 | Read the [context lab](../../lab/README.md) and run its starter once | Getting ready for after lunch |

## What's next

After lunch, the [context lab](../../lab/README.md): you get a refund helper whose every answer is rejected, and you
make it pass with the right facts, a schema and a check. Then M5: the layers of an AI application (prompt, context,
model, and the code around them) and where time, cost and failures pile up.

[Back to the index](README.md) · [Module README](../../README.md)
