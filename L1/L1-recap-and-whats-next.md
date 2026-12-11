# L1 Foundation: recap, and what comes next

| | |
| --- | --- |
| Level | L1 KNOW: Foundation, modules M1 to M5, 16 hours |
| Shown in class | Sat 12 Dec 2026, 17:15-17:45 IST, the close of Session 4 |
| Next | Gate 1 on Wed 16 Dec 2026, then L2 from Sat 19 Dec 2026 |

## What you can do now

On Wednesday you knew how to build and test regular software. Four sessions later you can:

- **Explain** why an AI can give a different answer to the same question, and why a wrong answer looks just like a
  right one.
- **Choose** a model for a job on a score, a cost per day and a context window, not on its name.
- **Write** a prompt that works every time, and prove it with a pass rate over many runs.
- **Get** an answer your code can use: the right facts in, JSON in a fixed shape out, checked before anything acts
  on it.
- **Read** an AI app's design: name its layers, find where the time and money go, and spot where it fails quietly.

## One app, all week

Every session changed one thing about the same job: read a customer's complaint and suggest a refund.

```mermaid
flowchart LR
    M1["M1<br/>Regular code vs AI code<br/>Score it, don't assert it"] --> M2["M2<br/>Pick the model<br/>Give it the facts"]
    M2 --> M3["M3<br/>A prompt that works<br/>every time"]
    M3 --> M4["M4<br/>The right facts in,<br/>the right shape out"]
    M4 --> M5["M5<br/>The layers, and where<br/>things go wrong"]
```

## The week on one page

| Module | The question | What the run showed | The idea to keep |
| --- | --- | --- | --- |
| [M1](M01-ai-native-principles/README.md) AI-native principles | What changes when an AI is inside your app? | The same test passed 7 times and failed 3. A different model dropped from 90% to 80% with no code change | Same question, different answer. Test with known answers, many runs and a pass mark |
| [M2](M02-model-selection/README.md) Model selection | Which model, and what does it cost? | The bill total was right 1 time in 5. The biggest model cost 25 times the smallest. Ollama's default window read 2,050 of 7,737 tokens, with no error | A model predicts text. Give it the facts, count the tokens, choose on a score from your own job |
| [M3](M03-prompt-engineering/README.md) Prompt engineering | How do we ask so it works every time? | Right on the first try, then 27 of 50. Shouting and a role: no change. Adding the rules: 100% | A prompt that worked once is not a spec. A fix counts only if the pass rate goes up |
| [M4](M04-context-and-structured-outputs/README.md) Context and structured outputs | Which facts go in, and what shape comes out? | This order: 38 of 50 right. Schema mode: 50 of 50 accepted. With the wrong facts: 50 of 50 accepted, 24 right | Send the right facts, not all the facts. A schema checks the shape, never the facts. Check at the boundary |
| [M5](M05-ai-application-architecture/README.md) AI application architecture | Where do time, cost and failures pile up? | The model: over 99.9% of the time. The database failed, the model guessed: 9 of 12 paid wrong, no error | Four layers. The model is the wait and the cost. A failure in one layer shows up in another, quietly |

> **L1 in eight sentences**
>
> 1. The same question can get a different answer, and a wrong answer looks just like a right one.
> 2. `assertEquals` can't test an AI. Known answers, many runs and a pass mark can.
> 3. A model predicts text. It doesn't know your data unless you send the facts.
> 4. You pay per token, in and out. Count them before you choose a model.
> 5. A prompt is code: version it, and score it before every change.
> 6. Valid JSON is not valid data, and a schema checks the shape, never the facts.
> 7. The AI suggests, the code decides. Check at the boundary, retry once, and send the rest to a person.
> 8. The model remembers nothing, and fails quietly. Keep the state and the safety in your own code.

## Words from L1

The words to know for Gate 1, one sentence each.

| Module | Word | Meaning |
| --- | --- | --- |
| M1 | LLM (large language model) | An AI that writes text one word at a time, picking a likely next word each time |
| M1 | Prompt | The question and instructions our code sends to the LLM |
| M1 | Deterministic / probabilistic | Same input, same output every time (regular code) / possibly a different output (an LLM) |
| M1 | AI-native | An app with an LLM inside it, answering users live |
| M1 | Evaluation | Testing an AI with known answers, many runs and a pass mark |
| M2 | Foundation model | A large, general-purpose LLM that you use for many different jobs |
| M2 | Hosted / open-weight model | Rented by the call from a provider / downloaded and run on your own machines |
| M2 | Token | A piece of a word: the unit models read, write and charge for |
| M2 | Context window | The most tokens a model can read in one call, including its answer |
| M2 | Latency | How long you wait for an answer |
| M2 | Retrieval | Finding the right facts and putting them in the question, so the model can use them |
| M3 | Pass rate | The share of answers that are right when you ask the same questions many times |
| M3 | System message | The first message of a chat: instructions that stay the same for every request |
| M3 | Few-shot prompt | A prompt that includes worked examples: a question with its right answer |
| M3 | Temperature | A setting for how adventurous the model is: 0 gives the same answer each time |
| M3 | Prompt injection | Text in the user's input that gives the AI orders, hoping it will follow them |
| M4 | Context | The facts you send to the model along with the question |
| M4 | Structured output, schema | An answer in a fixed shape that a program can read, and the description of that shape |
| M4 | JSON mode, schema mode | Model settings: only valid JSON / only JSON that fits the schema |
| M4 | Validation at the boundary | Checking an AI answer in regular code where it enters the code that acts on it |
| M5 | Architecture layer | A part of the app with one job (prompt, context, model or code) that you can time, test and change on its own |
| M5 | Stateless / stateful | Keeps nothing between two requests / keeps something, such as the conversation so far |
| M5 | Conversation history | The earlier messages of a chat, sent to the model again with each new message |
| M5 | Reference architecture | A drawing of a typical design, used as a starting point and to review against |

## Gate 1: Wed 16 Dec 2026

Gate 1 covers M1 to M5. Your instructor will confirm the format and the pass mark before the day.

**How to revise:**

1. Read each module's README: the steps table and "the ideas to keep".
2. Run each example in replay mode (`--replay`, no model needed) and read the output before you look at the README.
3. Answer the "Check your understanding" questions at the end of each walkthrough step, then open the answers.
4. Look again at your own lab change logs (M3 and M4) and your Weakest Link worksheet: what did you change, and what
   number proved it?

## What's coming in L2

L1 was **KNOW**: you read, ran and changed code that was given to you. L2 is **DO**: you build one app, step by step,
and defend it at Gate 2.

**The L2 build:** an app that answers questions from a set of documents and shows where each answer came from. It is
the M4 lesson at a larger scale. In M4 the app looked up one order by its id. In L2 the app has to *find* the right
paragraphs among many documents before it can send them as context.

```mermaid
flowchart LR
    M6["M6<br/>Chains, routing,<br/>fallback"] --> M7["M7<br/>Read the<br/>documents"]
    M7 --> M8["M8<br/>Chunk, embed,<br/>search"]
    M8 --> M9["M9<br/>Better search:<br/>hybrid, rerank"]
    M9 --> M10["M10<br/>Answer with<br/>sources, or decline"]
    M10 --> M11["M11<br/>Attack it,<br/>harden it"]
    M11 --> M12["M12<br/>Prove it<br/>with numbers"]
```

| Module | Dates (IST) | What you'll do | Built on |
| --- | --- | --- | --- |
| M6 Prompt chaining, model routing and fallback | Sat 19 Dec | Split a job into several model calls, send easy steps to a cheaper model, and decide what happens when a call fails | M5: the model is the wait and the cost. M4: one retry, then a person |
| M7 RAG architecture and document ingestion | Sat 19 Dec | Turn a pile of messy documents (PDFs, pages, tables) into clean text with labels | M4: the AI only knows what you send. Bad text in, bad answers out |
| M8 Chunking, embeddings and vector search | Sat 19 and Mon 21 Dec | Cut documents into pieces, and search them by meaning. Pick a setup on a score | M2: the context window. M1: measure, don't inspect |
| M9 Hybrid retrieval and reranking | Mon 21 and Tue 22 Dec | Combine keyword and meaning search, and re-sort the results, to fix the questions that fail | M3: one change at a time, scored |
| M10 Grounding, citations and RAG failure modes | Tue 22 and Wed 23 Dec | Make every answer point to its source, and say "I don't know" when the documents don't have it | M4: accepted is not right. M5: no facts, no answer |
| M11 AI security for LLM applications | Sat 26 Dec | Attack your own app with the OWASP Top 10 for LLM Applications, then add a control for each attack | M3: prompt injection. M4: check at the boundary. M5: the Weakest Link |
| M12 Evaluating what you built | Sat 26 Dec | Run a question set before and after your security fixes, and show that quality held | M1: known answers, many runs, a pass mark |

**Gate 2: Mon 28 Dec 2026.** You present your app and the numbers behind it.

**A few words you'll meet in L2.** Each one gets its own explainer when it arrives; this is only a preview.

| Word | In one sentence |
| --- | --- |
| RAG (retrieval-augmented generation) | Find the right paragraphs in your documents, and send them to the model as context with the question |
| Chunk | One piece of a document, small enough to search and to send as context |
| Embedding | A list of numbers that stands for the meaning of a text, so that texts with similar meaning can be found together |
| Citation | A pointer from an answer to the document and paragraph it came from |

Agents, MCP and fine-tuning are not in L2. They come in L3 and L4.

## Before L2: what you need

### What you should already know

L2 builds on every L1 idea, and won't explain them again. Before Sat 19 Dec, you should be able to answer these
without looking. If you can't, reread the module in brackets.

1. Why can't you test an AI answer with `assertEquals`, and what do you do instead? (M1)
2. What is a token, and why does it matter for cost and for the context window? (M2)
3. How do you know whether a prompt change is a real fix? (M3)
4. What does a schema check, and what can't it check? (M4)
5. Where does an AI answer need checking in code, and what happens when the check fails? (M4)
6. Name the four layers of an AI app, and say which one takes the time. (M5)

<details>
<summary>Short answers</summary>

1. The answer can change from run to run. Use known answers, many runs, a score and a pass mark.
2. A piece of a word. You pay per token in and out, and a model can only read so many in one call: the rest can be
   cut off without an error.
3. Score it on the same questions over repeated runs, before and after. It counts only if the pass rate goes up.
4. The shape: fields, types, allowed values. It can't check the facts: a wrong refund in a perfect shape passes.
5. Where it enters the code that acts on it. Retry once with the reason, then a person decides.
6. Prompt, context, model, and the code around them. The model takes almost all of the time and all of the tokens.

</details>

### What you should be able to do

In L1 you ran and changed code. In L2 you write some of it, so be comfortable with:

| Skill | Enough for L2 | Where you practised it |
| --- | --- | --- |
| Reading and changing Python | Functions, lists, dicts, f-strings, a `for` loop, reading an error | The L1 examples and the M3 and M4 lab starters |
| The terminal | `cd`, running `uv run ...`, setting an environment variable | Every L1 example |
| JSON | Reading it, and a JSON Schema like the one in M4 | M4 `service.py` |
| git | Clone, pull, commit your own changes on a branch | Getting the course repo |
| REST and SQL basics | What a request and a response are; a simple `SELECT` | Your day job |

All L2 code is Python, kept as short and plain as in L1.

### Your laptop and your lab machine

You don't install anything for L2. Each of you gets a **cloud VM** (virtual machine: a computer in the cloud that you
log in to from your laptop) with everything already set up: Python, uv, Ollama, the models, the documents and the
course repo.

L2 is hands-on in every session, so bring a basic laptop each time. It only needs to connect to the internet and log
in to the VM: no graphics card, no extra memory or disk.

- [ ] A laptop that joins the classroom Wi-Fi
- [ ] Your VM login details, which your instructor will share before Sat 19 Dec
- [ ] Logged in to the VM once before the session, and one L1 example runs there
- [ ] Your M3 and M4 lab work, and your Weakest Link worksheet, kept somewhere you can open in class

Log in before the day: a login problem found at 09:00 on Sat 19 Dec costs you the first hour of a full day.

## One question to take with you

Think of the documents your team searches every week: runbooks, API docs, tickets, policies. If an app answered
questions from them, what would it have to do before you trusted an answer? Bring your answer to M7.
