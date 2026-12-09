# Step 3 — Does a normal unit test work?

> [Back to index](README.md) · Previous: [Step 2 — Can other code use the answer?](02-use-the-output.md) · Next: [Step 4 — The AI suggests, the code decides](04-ai-suggests-code-decides.md)

| | |
| --- | --- |
| Test files | [03_test_regular.py](../../examples/01-regular-vs-ai/03_test_regular.py) and [03_test_ai.py](../../examples/01-regular-vs-ai/03_test_ai.py) |
| The job | Unit-test the review classifier, the way you test code at work |
| Time | 15 minutes |

## Goal

See that `assertEquals` works for regular code and breaks for AI code, in two different ways.

## Why this matters

A unit test makes one promise: same input, same expected output, pass or fail. That promise holds for regular code,
so a green build means something.

AI code breaks the promise twice:

1. **The right answer in the wrong form.** The AI means "positive" but writes `Positive`. An exact comparison fails.
2. **A flaky test.** The same test, on the same code, passes on one run and fails on the next. A test like that tells
   you nothing when it passes, and nothing when it fails.

## Before you run: write your own test

Take two minutes, on paper. The AI review classifier goes live tomorrow. Write the unit test you'd write at work for
the review "Not bad at all, I would order again." Then look at the tests below: is yours like one of them?

## The code to look at

The regular tests: ordinary pytest, one input, one exact answer.

```python
def test_great_pizza_is_positive():
    assert classify_review("The pizza was great and arrived hot.") == "positive"
```

The AI tests. The first is the same kind of test. The second runs one test 10 times, and even cleans up the answer
first (lower case, no full stop), to be fair to the AI:

```python
def test_not_bad_at_all_is_positive():
    """The usual assertEquals: compare the exact text."""
    answer = ask(question("Not bad at all, I would order again."))
    assert answer == "positive"


@pytest.mark.parametrize("run", range(1, 11))
def test_late_but_amazing_is_positive(run):
    """The same test, run 10 times. We even clean up the answer first: lower case, no full stop."""
    answer = ask(question("Delivery was late but the food was amazing.")).strip(" .\n").lower()
    assert answer == "positive"
```

## Run it

Run the two test files one after the other:

```bash
uv run pytest 03_test_regular.py -v
uv run pytest 03_test_ai.py -v --replay     # the recorded run shown below
uv run pytest 03_test_ai.py -v              # live, needs Ollama: run it twice and compare
```

## Expected output

The regular tests (the first lines of pytest's header are left out here):

```text
03_test_regular.py::test_great_pizza_is_positive PASSED                  [ 33%]
03_test_regular.py::test_worst_biryani_is_negative PASSED                [ 66%]
03_test_regular.py::test_reads_order_number_and_amount PASSED            [100%]

============================== 3 passed in 0.01s ===============================
```

The AI tests (shortened: the full output also prints the code around each failing line):

```text
03_test_ai.py::test_not_bad_at_all_is_positive FAILED                    [  9%]
03_test_ai.py::test_late_but_amazing_is_positive[1] PASSED               [ 18%]
03_test_ai.py::test_late_but_amazing_is_positive[2] PASSED               [ 27%]
03_test_ai.py::test_late_but_amazing_is_positive[3] PASSED               [ 36%]
03_test_ai.py::test_late_but_amazing_is_positive[4] FAILED               [ 45%]
03_test_ai.py::test_late_but_amazing_is_positive[5] PASSED               [ 54%]
03_test_ai.py::test_late_but_amazing_is_positive[6] FAILED               [ 63%]
03_test_ai.py::test_late_but_amazing_is_positive[7] PASSED               [ 72%]
03_test_ai.py::test_late_but_amazing_is_positive[8] PASSED               [ 81%]
03_test_ai.py::test_late_but_amazing_is_positive[9] FAILED               [ 90%]
03_test_ai.py::test_late_but_amazing_is_positive[10] PASSED              [100%]

_______________________ test_not_bad_at_all_is_positive ________________________
E       AssertionError: assert 'Positive' == 'positive'

_____________________ test_late_but_amazing_is_positive[4] _____________________
E       AssertionError: assert 'mixed' == 'positive'

_____________________ test_late_but_amazing_is_positive[6] _____________________
E       AssertionError: assert 'neutral' == 'positive'

_____________________ test_late_but_amazing_is_positive[9] _____________________
E       AssertionError: assert 'negative' == 'positive'

========================= 4 failed, 7 passed in 0.04s ==========================
```

## What to notice

| What you see | What it means |
| --- | --- |
| `03_test_regular.py`: 3 passed, every time you run it | Regular code keeps the unit-test promise |
| `'Positive' == 'positive'` fails | The AI was right. The test failed on a capital letter. Exact text is the wrong thing to check |
| Runs 1-10 of one test: 7 passed, 3 failed | A **flaky test**: same code, same input, different results |
| The three failures: `mixed`, `neutral`, `negative` | Three different wrong answers to one question, none of them allowed by the question |

> With AI code, one passing test run proves very little. If your CI runs this test once, a green build only means
> the AI happened to answer well that time.

Step 5 shows what we do instead.

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| `uv run 03_test_ai.py` prints nothing | It ran as a script, and a test file only defines test functions | Use `uv run pytest 03_test_ai.py` |
| `ModuleNotFoundError: No module named 'pytest'` | You used `python` instead of `uv run`, so the project's libraries weren't loaded | Use `uv run pytest ...` |
| Live: all 10 runs pass | The flaky failures come and go | Run it again. Seeing it pass is part of the lesson: it was just lucky |

## Check your understanding

1. You change the first test to `assert answer.lower() == "positive"`. Is the problem solved?

   <details><summary>Answer</summary>

   Only the capital letter is solved. The test would still fail on `Positive.` (full stop), `mixed` or `neutral`,
   and it would still pass or fail at random from run to run. Cleaning up the answer helps, but it doesn't make a
   single run trustworthy.

   </details>

2. Your build is green. The AI test ran once and passed. What do you actually know?

   <details><summary>Answer</summary>

   That the AI answered well once. In this recording the same test failed 3 runs out of 10, so a single pass doesn't
   tell you how often it fails. You need many runs and a score: that's step 5.

   </details>

Next: **[Step 4 — The AI suggests, the code decides](04-ai-suggests-code-decides.md)**.
