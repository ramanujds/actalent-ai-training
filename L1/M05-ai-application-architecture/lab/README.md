# Architecture read: the Weakest Link

| | |
| --- | --- |
| Module | M5 AI application architecture |
| Session | Sat 12 Dec 2026, 16:15-17:15 IST |
| Who | Your league team (4 people) |
| Time box | 5 minutes of brief, 25 minutes to read and hunt, 15 minutes of reveal, 10 minutes for the final round |
| You hand in | The filled [worksheet](template.md), one per team |

## Objective

Read a proposed design for an AI app, name the layer of every part, and find its weak points: at least **3 of the
6** planted ones, each backed by a number from this week's examples. **3 league points for each real weak point.**

**You're done when** every box has a layer, your three weakest points are ranked, and each one names what the
customer would see and the run that shows it.

## Starting point

The [reference architecture](architecture.md): one page, the refund helper version 2, in the app's chat and in the
support email inbox. It works in the team's demo. Nobody has seen an error. The design has 6 planted weak points,
and some parts that look worrying and are fine.

You need nothing on your laptop. If you want to check an idea, the examples are where the numbers come from:

| Where | What it measured |
| --- | --- |
| M3 [examples/01-repeatable-prompts](../../M03-prompt-engineering/examples/01-repeatable-prompts/) | Prompts that pass once and fail on the next run. Cure or placebo |
| M4 [examples/01-context-and-json](../../M04-context-and-structured-outputs/examples/01-context-and-json/) | Which facts to send, at what token cost. Accepted is not right. Check at the boundary |
| M5 [examples/01-follow-the-message](../examples/01-follow-the-message/) | Where the time goes. Stateless or stateful. One layer fails |

## Steps

1. **Read the page on your own** (3 minutes). Don't talk yet.
2. **Name the layers.** For each box, A to F, write its layer: prompt, context, model or code. Some boxes have two.
3. **Follow one message.** Take "Both my lassis were missing." and walk it from the customer to the payment. At each
   box ask: what if this part is slow? What if it fails? What if it gets something wrong?
4. **Follow a chat.** Now take a chat of three messages. Where does each message go? Who remembers the first one?
5. **List every weak point.** For each one: the box, the layer, what the customer would see, and the step and number
   from the examples that shows it.
6. **Rank your three weakest.** Most harm first: wrong money beats slow, and slow beats costly.
7. **Final round: you can fix only one.** Which one, what is the fix, and why that one?

## Rules

- A weak point must say what the **customer** sees (wrong money, a long wait, a lost conversation) or what the
  **business** pays. "It uses AI" is not a weak point.
- Back each one with a run you saw this week, if there is one: the module, the step and the number.
- A part that looks worrying but costs nothing anyone can measure scores nothing. Some boxes are bait.

## Evidence to submit

- The [worksheet](template.md): the layer of each box, your weak points, your top three, your one fix.
- A 2-minute readout in the reveal: your top weak point and the number behind it.

## Stretch goal

Draw version 3: the same page with your fixes. For each fix, name the number you would watch to prove it worked
(pass rate, wrong refunds paid, seconds per answer, tokens per request, conversations lost).
