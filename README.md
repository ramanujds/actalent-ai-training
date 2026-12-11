# AI and Intelligent Systems: participant guide

Start here. This page tells you how to set up your laptop once and where to find each session's material.

| Level | What you do | Dates (IST) |
| --- | --- | --- |
| L1 Foundation | Understand how AI changes the way we build and test software | Wed 9 to Sat 12 Dec 2026, Gate 1 on Wed 16 Dec |
| L2 Practitioner | Build an app that answers questions from your own documents | Sat 19 to Sat 26 Dec 2026, Gate 2 on Mon 28 Dec |

The program overview is in [intro.markdown](intro.markdown).

## Where things are

```text
L1/
  M01-ai-native-principles/      <- Session 1 starts here: read its README.md
    README.md                    what happens in the session, and how to run everything
    examples/                    small programs the instructor runs in class; you can run them too
    walkthroughs/                step-by-step guides to the examples: what to run and what to expect
    use-cases.md                 the apps we talk about
  M02-model-selection/           <- Sessions 2 and 3: choosing a model
    README.md
    examples/
    walkthroughs/
    lab/                         the model selection exercise (Fri 11 Dec) and the sheet to fill in
    use-cases.md
  M03-prompt-engineering/        <- Session 3 and the Saturday lab: writing prompts that work every time
    README.md
    examples/
    walkthroughs/
    lab/                         the prompt lab (Sat 12 Dec): a starter project and the change log to fill in
    use-cases.md
  M04-context-and-structured-outputs/   <- Session 4 (Sat 12 Dec): the right facts in, the right shape out
    README.md
    examples/
    walkthroughs/
    lab/                         the context lab (Sat 12 Dec, after lunch): a starter project and the change log
    use-cases.md
  M05-ai-application-architecture/      <- Session 4 (Sat 12 Dec, late afternoon): the layers of an AI app
    README.md
    examples/
    walkthroughs/
    lab/                         the architecture read (Weakest Link): the one-page design and the worksheet
    use-cases.md
  L1-recap-and-whats-next.md     <- the end of L1: recap, Gate 1 revision, what's in L2 and what you need for it
```

Each module has its own `README.md`. Open it first: it lists every activity, example and lab in the order you meet
them.

## One-time setup (about 15 minutes)

**You don't need a laptop for Session 1.** The instructor runs everything on screen. Set up when you want to run the
examples yourself, after the session or before Session 3.

### 1. Install uv

uv runs the Python examples. It downloads the right Python version and the libraries for you, so you don't need to
install Python yourself.

| Your laptop | Command |
| --- | --- |
| macOS | `brew install uv`, or `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| Windows (PowerShell) | `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"` |
| Linux | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |

**Check:** open a new terminal and run `uv --version`. You should see a version number.

### 2. Get the code

```bash
git clone <the repo link your instructor shares>
cd <the folder it creates>
```

### 3. Choose how the examples reach an AI model

You can run every example in **replay mode** without any model: it shows answers that were recorded on a real model.
Start there. Add a live model when you want your own results.

| Option | What you need | Good for |
| --- | --- | --- |
| **Replay** | Nothing more | Seeing the results from class again |
| **Ollama** (a model on your laptop) | [Ollama](https://ollama.com/download), about 5 GB of disk and 8 GB of RAM | Your own live runs, free, no account |
| **OpenAI** (a hosted model) | An API key, if your instructor gives you one | Comparing a hosted model with a local one |

For Ollama, install it from the link above, then download the model once:

```bash
ollama pull llama3.1:8b
```

**Check:** `ollama list` shows `llama3.1:8b`, and `ollama --version` is 0.5 or later (M4 uses its schema mode).

Optional, for comparing models in M1 step 5, M2 step 5 and M3 step 5 (about 6 GB more):

```bash
ollama pull llama3:8b
ollama pull llama3.2:1b
```

For OpenAI, set your key in the terminal you run the examples from. Never put a key in code or commit it.

| Your terminal | Command |
| --- | --- |
| macOS or Linux | `export OPENAI_API_KEY=sk-...` |
| Windows PowerShell | `$env:OPENAI_API_KEY="sk-..."` |

## If you get stuck

| Problem | What to do |
| --- | --- |
| `uv: command not found` | Close the terminal and open a new one. If it still fails, rerun the install command |
| `Connection refused` on port 11434 | Ollama isn't running. Open the Ollama app, or run `ollama serve` in another terminal |
| `model "llama3.1:8b" not found` | Run `ollama pull llama3.1:8b` |
| A live run is very slow | Normal on a laptop without a graphics card: about 6 seconds per answer. Use `--replay` instead |
| Your numbers differ from the README | Expected. AI answers change from run to run; that is what Session 1 is about |

Still stuck? Ask in the next session. Questions earn your team points.
