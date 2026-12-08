# M1 AI-native engineering principles: participant guide

| | |
| --- | --- |
| Session 1 | Wed 9 Dec 2026, 09:00-11:00 IST, in the classroom |
| Session 2 (first 45 minutes) | Thu 10 Dec 2026, 08:30-09:15 IST: your team presents its AI Makeover |
| What to bring | Nothing on Wednesday: no laptop needed. Your finished AI Makeover sheet on Thursday |

This page explains what happens in each activity, how to run the examples yourself, and what the homework asks for.

## The app we use all week

**Tiffin Rocket** is an invented food delivery app. It gets about 2 lakh complaints a day. It wants an **AI refund
helper**: the AI reads a customer's complaint and proposes the refund, so small refunds are paid without a person.

The refund rule: **refund the price of anything missing or wrong.** Late or cold food gets an apology coupon, not
money back.

```mermaid
flowchart LR
    C["Customer complains"] --> AI["AI refund helper<br/>reads it, proposes a refund"]
    AI --> S["Refund service<br/>pays the money"]
```

We come back to this app in every L1 session, so it's worth getting to know it today.

## Session 1 at a glance

| Time | Activity | How you take part |
| --- | --- | --- |
| 09:00 | Welcome and teams | Form a team of 4 and choose a team name |
| 09:10 | Bug or Feature? | Vote with your team |
| 09:15 | How an AI answers | Shout out words in the next-word game |
| 09:25 | 1. Spot the Difference | Team race: find differences in seven AI answers |
| 09:45 | 2. Write the Test | In pairs: write a test on a worksheet |
| 10:10 | Stretch break | |
| 10:15 | 3. The 60-Second Approver | Watch a volunteer, then discuss as a room |
| 10:35 | 4. Monday Morning Surprise | Teams shout out ideas |
| 10:45 | AI Makeover homework | Start it with your team |
| 10:57 | Exit ticket | One line on a sticky note |

```mermaid
flowchart LR
    A["How an AI answers"] --> B["1. Spot the Difference<br/>answers vary"]
    B --> C["2. Write the Test<br/>how to test that"]
    C --> D["3. 60-Second Approver<br/>who keeps it safe"]
    D --> E["4. Monday Morning Surprise<br/>when the AI changes"]
    E --> F["Homework<br/>your own app"]
```

## Before we start: two room rules

**The Tiffin League.** You stay in the same team of 4 for all of L1. Teams earn points in activities across the four
sessions, and the leaderboard stays on the whiteboard. The team with the most points on Saturday at 18:00 wins a small
prize. Good questions earn points too.

**The "What does that mean?" card.** Every table has one. Hold it up whenever you hear a word you don't know, even if
the instructor said it. The instructor has to explain it in one plain sentence. Nobody here is expected to know AI
words yet.

## The activities

### Bug or Feature?

The instructor asks the same AI to summarise the same customer message three times. You'll see three summaries in
different words.

**Your job:** with your team, vote: thumbs up if this is a **feature** (fine), thumbs down if it's a **bug**. Be
ready to say why in one sentence.

### How an AI answers (short explainer)

A 10-minute talk with a game. The instructor writes `My food arrived ___` on the board, and the room shouts out the
next word. You'll see why an AI can give a different answer to the same question.

### Activity 1: Spot the Difference

The instructor sends one angry customer message (message B) to the AI seven times and shows the seven answers side by
side.

**Your job:**

1. Before the run, work out the right refund for message B yourself. Read the message carefully: it is tricky.
2. When the seven answers appear, list **every difference** you can see, as a team. The longest correct list wins 3
   points.
3. Then find the difference that **costs money**.

The instructor then turns the AI's "creativity" down to zero and runs it again. Watch what changes, and what doesn't.

You can run this yourself later: [Example 01](examples/01-same-message-seven-answers/).

### Activity 2: Write the Test

Each pair gets a worksheet:

> The refund helper goes live on Monday. It pays real money. Write the test that would let you sleep on Sunday night.

**Your job:** in 7 minutes, write the test in pseudocode or JUnit, your choice. Then answer three questions on the
sheet:

1. What does your test check?
2. How many times does it call the refund helper?
3. When does your test say "pass"?

Write whatever you would write at work. There is no wrong first attempt here: the room learns most from comparing
what everyone wrote. Afterwards, the instructor runs the kind of test most of us write first, and you see what
happens.

You can run this yourself later: [Example 02](examples/02-test-that-replaces-assertequals/).

### Activity 3: The 60-Second Approver

One volunteer plays a support agent with a stack of 40 refund cards that the AI proposed. They have 60 seconds to
approve or reject all of them.

**Your job:** if you volunteer, do your best. Everyone else, watch closely. Afterwards the room discusses what went
wrong, and how to fix it. Then the room plays **Can or can't?**: the instructor reads out promises about the refund
helper, and teams shout "can" or "can't". One point per correct call.

### Activity 4: Monday Morning Surprise

The instructor reads out a short story: it's Monday morning, the refund helper is acting strangely, and nobody changed
any code.

**Your job:** teams shout out what should already have been in place. Then the instructor shows the evidence of what
changed, and you decide whether you would have shipped it.

### Exit ticket

Write one line on a sticky note and stick it on the door on your way out:

> One test in your current project that would fail if AI were inside it.

## Homework: AI Makeover

Your team picks an app you know well and gives it an AI makeover in three questions:

1. Where does the AI go?
2. What could it get wrong?
3. What rule in code keeps the user safe when it does?

| | |
| --- | --- |
| Start | In class, Wed 10:45, about 10 minutes |
| Finish | As homework, about 30 minutes |
| Present | Thu 10 Dec, 08:35: **3 minutes per team** |
| Points | 10 for the best presentation, by room vote |

| File | Use it for |
| --- | --- |
| [lab/README.md](lab/README.md) | The brief: what to do and how it's judged |
| [lab/template.md](lab/template.md) | The one-page sheet to fill in (on paper or a flipchart is fine) |
| [walkthroughs/03-ai-makeover-lab.md](walkthroughs/03-ai-makeover-lab.md) | Step-by-step help if your team gets stuck |
| [use-cases.md](use-cases.md) | Two example apps, if your team can't pick one |

**Check before Thursday:** could a developer write your rule as an `if` statement? "Ask the AI to be careful" is not
a rule.

## Run the examples yourself

Both examples are small Python programs. You don't need to run them in class. Run them afterwards to look at the
results again, or try a live model. First do the one-time setup in the [repo README](../../README.md): you only need
uv for replay mode.

### Example 01: Same message, seven answers

Used in Bug or Feature? and Activity 1. Full instructions: [examples/01-same-message-seven-answers/README.md](examples/01-same-message-seven-answers/README.md).

```bash
cd L1/M01-ai-native-principles/examples/01-same-message-seven-answers

uv run spot_the_difference.py --replay runs/B-llama3.1-default.json   # the seven answers from class, no model needed
uv run spot_the_difference.py                                          # your own live run, needs Ollama
```

### Example 02: The test that replaces assertEquals

Used in Activities 2 and 4. Full instructions: [examples/02-test-that-replaces-assertequals/README.md](examples/02-test-that-replaces-assertequals/README.md).

```bash
cd L1/M01-ai-native-principles/examples/02-test-that-replaces-assertequals

uv run evaluate.py --replay results/llama3.1-vs-llama3.json   # the results from class, no model needed
uv run evaluate.py                                            # your own live run, needs Ollama
```

The first run of each example takes a minute longer while uv downloads Python and the libraries it needs.

## Words from this session

| Word | Meaning in one sentence |
| --- | --- |
| LLM (large language model) | An AI that writes text one word at a time, picking a likely next word each time |
| Prompt | The instructions and text we send to the LLM |
| Temperature | A setting for how adventurous the LLM is when it picks the next word: 0 is the least |
| AI-native | An app with AI inside it, answering users live, with nobody checking each answer |
| Evaluation | A test for an AI: messages with known answers, run several times, marked against a pass mark |
| Pass mark | The lowest score we accept before we release, for example 9 out of 10 |

## After the session: the four ideas to keep

> 1. The same question can get a different answer from an AI, and a wrong answer looks just like a right one.
> 2. `assertEquals` can't test an AI. Known answers, many runs and a pass mark can.
> 3. The AI suggests, the code decides. Put people only where the risk is.
> 4. The AI can change without a deploy from you, so the tests never stop.

Next: in Session 2 we choose which model to use, and what it costs.
