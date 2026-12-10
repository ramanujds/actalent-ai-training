"""Step 5: Pick a model on evidence, not on reputation.

The job: label 10 reviews with known answers (the same reviews as M1 step 5), 3 times each, on three models.
For each model we measure: right answers, time per answer and download size.
Regular code: the M1 word-counting rules, as the baseline.

Run:  uv run 05_pick_a_model.py            (live, needs Ollama with all three models)
      uv run 05_pick_a_model.py --replay   (answers recorded earlier)
"""
import time

import llm
from rules import classify_review

# The models to compare, with their download size from `ollama list`.
# With LLM_PROVIDER=openai, put OpenAI model names here instead (size doesn't apply).
MODELS = {
    "llama3.2:1b": "1.3 GB",
    "llama3:8b": "4.7 GB",
    "llama3.1:8b": "4.9 GB",
}
REVIEWS = [
    ("The pizza was great and arrived hot.", "positive"),
    ("Worst biryani I have ever had.", "negative"),
    ("Not bad at all, I would order again.", "positive"),
    ("Great, another cold dinner. Just what I wanted.", "negative"),
    ("Five stars for the packaging, zero for the taste.", "negative"),
    ("I can't say I didn't enjoy it.", "positive"),
    ("Not cold, not late, not wrong. Finally!", "positive"),
    ("I was worried it would be soggy, but it was perfect.", "positive"),
    ("Wow. Just wow. 45 minutes for a cold samosa.", "negative"),
    ("The fries were missing and the burger was cold.", "negative"),
]
RUNS = 3
PASS_MARK = 0.9


def question(review):
    return f"Is this review positive or negative? Reply with one word: positive or negative.\nReview: {review}"


def clean(answer):
    return answer.strip(" .!\n").lower()


print("STEP 5: Pick a model on evidence")
print(llm.mode())
print(f"\n{len(REVIEWS)} reviews x {RUNS} runs on each model. Pass mark: {PASS_MARK:.0%}")

start = time.perf_counter()
rules_right = sum(classify_review(review) == expected for review, expected in REVIEWS)
rules_ms = (time.perf_counter() - start) * 1000 / len(REVIEWS)

results = []
for model in MODELS:
    llm.ask("Reply with the word OK.", model=model)  # warm-up, so loading the model isn't timed
    right, total_ms = 0, 0
    for review, expected in REVIEWS:
        for _ in range(RUNS):
            right += clean(llm.ask(question(review), model=model)) == expected
            total_ms += llm.last_ms
    results.append((model, right, total_ms // (len(REVIEWS) * RUNS)))

total = len(REVIEWS) * RUNS
print(f"\n  {'Model':<14}{'Download':>10}{'Right answers':>16}{'Time per answer':>18}   Result")
print(f"  {'Regular code':<14}{'-':>10}{f'{rules_right} out of {len(REVIEWS)}':>16}{f'{rules_ms:.3f} ms':>18}")
for model, right, ms in results:
    result = "PASS" if right / total >= PASS_MARK else "FAIL"
    print(f"  {model:<14}{MODELS[model]:>10}{f'{right} out of {total}':>16}{f'{ms} ms':>18}   {result}")

print("""
What to notice
  Size alone doesn't predict the score: compare the 1.3 GB and 4.7 GB models above. Measure every
  candidate on your own job, then weigh the score against speed, size and cost.
  Switching models here meant changing one word in MODELS. Keep that kind of choice cheap to undo:
  the model name in one setting, and the same tests run on every model you try.""")
