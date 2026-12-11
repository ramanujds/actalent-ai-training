# M4 Context engineering and structured outputs

| | |
| --- | --- |
| Session 4 (morning) | Sat 12 Dec 2026, 10:00-13:00 IST: the four steps below |
| Session 4 (after lunch) | Sat 12 Dec 2026, 14:00-15:00 IST: the [context lab](lab/README.md) |
| You need | Nothing in class. To run the code yourself, see [the setup](../../README.md) |

## What this module is about

In M3 we learned how to ask. This module is about the two things around the question:

- **What goes in.** The model knows nothing about your app. It only knows the facts you send with the question. These
  facts are called the **context**.
- **What comes out.** The answer goes to code, not to a person. That code needs a fixed shape, and it must never trust
  the answer without checking it.

We take one job, change one thing at a time and score each change:
[examples/01-context-and-json](examples/01-context-and-json/).

> **Step-by-step guide:** [walkthroughs/01-context-and-json](walkthroughs/01-context-and-json/README.md) explains each
> step in plain words, with the command to run and the output to expect.
>
> **Session notes:** [session-notes/context-and-json.md](session-notes/context-and-json.md) are the notes shown in
> class, with a quiz for each topic.

## The job

The refund from M3, with two changes. The complaints no longer say what things cost, and the refund service needs a
reason as well as an amount:

```text
Complaint: "My biryani never arrived."          Order FD-1001 (in the app's database)
Answer the service needs:  {"refund": 250, "reason": "missing_item"}
```

The refund service is regular code. It reads the answer exactly as the model wrote it, and rejects anything that
doesn't fit.

## Prompt engineering and context engineering

| | Prompt engineering (M3) | Context engineering (M4) |
| --- | --- | --- |
| The question | How do we ask? | Which facts do we send with the question? |
| What you change | Wording, rules, examples, format | Which data from the app goes in front of the model |
| Written | Once, by a developer | For each request, looked up by the app: this order, this customer |

## The four steps

| Step | Question | What the run showed |
| --- | --- | --- |
| 1 | **Which facts do we send?** | Total only: 23 of 50 right. Today's menu: 27. This order: 38. Everything: 42, for 7 times the tokens |
| 2 | **How do we get an answer the service accepts?** | Ask nicely: 45 of 50 accepted. JSON mode: 45. Schema mode: 50 |
| 3 | **What does a perfect shape tell us?** | Nothing about the facts: every answer accepted, 24 of 50 right |
| 4 | **What does the code do with an answer it can't trust?** | Without a check: 10 of 30 paid right. With a check and one retry: 19 of 30 |

### Step 1: Which facts do we send?

```bash
uv run 01_which_facts.py --replay
```

| Context sent with the question | Right answers | Tokens per question |
| --- | --- | --- |
| The order total only (what M3 sent) | 23 of 50 | 84 |
| Today's menu | 27 of 50 | 263 |
| **This order: what was bought and what was paid** | **38 of 50** | **126** |
| Everything: the order, the menu, the policy, past orders | 42 of 50 | 871 |
| Regular code, reading the order | 8 of 10 | no model |

The menu has real prices, but today's: the AI refunded Rs 270 for a biryani the customer bought for Rs 250. The order
made the big jump. "Everything" scored 4 more here, and tied with the order when we ran both twice more, for 7 times
the tokens on every call.

### Step 2: How do we get an answer the service accepts?

```bash
uv run 02_three_ways.py --replay
```

| How we ask | Valid JSON | Accepted by the service | Accepted and right |
| --- | --- | --- | --- |
| Ask in the prompt | 50 of 50 | 45 of 50 | 37 of 50 |
| + JSON mode | 50 of 50 | 45 of 50 | 37 of 50 |
| **+ schema mode** | **50 of 50** | **50 of 50** | **39 of 50** |
| Regular code | 10 of 10 | 10 of 10 | 8 of 10 |

Every answer was valid JSON, and the service still rejected some: `"reason": "missing_item,wrong_item"`, or a reason
the AI made up, `"delivery_not_delivered"`. **Valid JSON is not valid data.** A **schema** describes the shape: the
fields, the types and the values allowed. In **schema mode** the model can only write text that fits it.

### Step 3: What does a perfect shape tell us?

```bash
uv run 03_shape_not_facts.py --replay
```

| Context, with schema mode on | Accepted by the service | Accepted and right |
| --- | --- | --- |
| Total only | 50 of 50 | 24 of 50 |
| Today's menu | 50 of 50 | 27 of 50 |
| This order | 50 of 50 | 36 of 50 |

This is the step that breaks. Every answer passed the shape check, and with the total only, half of them paid the
wrong amount. **A schema checks the shape, never the facts.** Regular code fed the wrong prices does the same.

### Step 4: What does the code do with an answer it can't trust?

```bash
uv run 04_check_at_the_boundary.py --replay
```

Harder complaints: customers who name their own amount, and food that was only late or cold. The check in code:
never more than the order total; late or cold means 0; missing or wrong items must cost what this order's items cost.
If an answer breaks a rule, ask once more with the reason. If it breaks one again, a person decides.

| 30 answers | Without the check | With the check |
| --- | --- | --- |
| Paid, right amount | 10 | 19 |
| Paid, wrong amount | 20 | 11 |
| Sent to a person | 0 | 0 |

The check stopped Rs 450 for a late delivery every time, and the retry fixed it every time. It couldn't stop Rs 90 for
two Rs 30 samosas: that is the price of three, a real amount, the wrong one. And a Rs 4,800 refund went to a person
although it was right: above a limit, a person decides.

## What breaks

Step 3. With schema mode on, the service accepted 50 of 50 answers, and only 24 of them were right when the AI had
the wrong facts. A rejected answer is loud: someone sees the error. A wrong answer in a perfect shape is silent: it is
paid. That's why you need all three: the right facts, the schema, and a check in code.

## How to get answers your code can trust

| Do this | Not this |
| --- | --- |
| Send this request's facts: this order, at the price paid | Send everything "just in case" |
| Score each choice of context, more than once | Trust one run where more context scored higher |
| Give the model the schema (schema mode) | Paste an example and hope |
| Check the answer in code where it enters your system | Clean it up with string replace until it parses |
| On a broken rule, retry once with the reason | Retry in a loop until it passes |
| Send expensive or unclear cases to a person | Let the AI's confidence decide |
| Keep scoring the pass rate (M3) | Treat "accepted" as "right" |

> The AI only knows what you send, and your code only knows what it checks.

## Words from this module

| Word | Meaning in one sentence |
| --- | --- |
| Context | The facts you send to the model along with the question, such as this customer's order |
| Context engineering | Choosing which facts to send for each request, and checking the choice with a score |
| Structured output | An answer in a fixed shape that a program can read, such as JSON with named fields |
| Schema | A description of that shape: the fields, their types and the values allowed |
| JSON mode, schema mode | Model settings: JSON mode only allows valid JSON; schema mode only allows JSON that fits the schema |
| Validation at the boundary | Checking an AI answer in regular code at the point where it enters the code that acts on it |

> **The four ideas to keep**
>
> 1. The AI only knows what you send. Send the right facts, not all the facts, and measure the choice.
> 2. Valid JSON is not valid data. Give the model the schema, and the service accepts every answer.
> 3. A schema checks the shape, never the facts. A wrong refund in a perfect shape goes straight to payment.
> 4. The AI suggests, the code decides. Check at the boundary, retry once with the reason, and send the rest to a
>    person.

## Context lab (Sat 12 Dec, after lunch)

You get a refund helper whose every answer the refund service rejects. You choose the facts it sends, add a schema and
a check, until at least 85% of its answers are right and none are rejected. The brief is in
[lab/README.md](lab/README.md). The [use cases](use-cases.md) describe the jobs.

Next: [M5 AI application architecture](../M05-ai-application-architecture/README.md): the layers (prompt, context,
model, and the code around them), and where time, cost and failures pile up.
