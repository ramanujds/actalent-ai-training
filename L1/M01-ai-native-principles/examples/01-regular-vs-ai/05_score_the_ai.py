"""Step 5: How we test AI code instead: questions with known answers, many runs, a score and a pass mark.

Run:  uv run 05_score_the_ai.py                       (live, needs Ollama)
      uv run 05_score_the_ai.py --replay              (answers recorded earlier)
      uv run 05_score_the_ai.py --model llama3:8b     (what breaks: swap the model, change no code)
"""
import llm
from rules import classify_review

# Reviews with the answer a person agreed is right.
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
PASS_MARK = 0.9  # 90 percent


def question(review):
    return f"Is this review positive or negative? Reply with one word: positive or negative.\nReview: {review}"


def clean(answer):
    return answer.strip(" .!\n").lower()


print("STEP 5: Score the AI against known answers")
print(llm.mode())

rules_right = sum(classify_review(review) == expected for review, expected in REVIEWS)

ai_right, mistakes = 0, []
for review, expected in REVIEWS:
    for _ in range(RUNS):
        answer = clean(llm.ask(question(review)))
        if answer == expected:
            ai_right += 1
        else:
            mistakes.append((review, expected, answer))

total = len(REVIEWS) * RUNS
score = ai_right / total
print(f"\nRegular code: {rules_right} out of {len(REVIEWS)} right (the same every run)")
print(f"AI code:      {ai_right} out of {total} right ({len(REVIEWS)} reviews x {RUNS} runs) = {score:.0%}")
print(f"Pass mark:    {PASS_MARK:.0%}")
print(f"Result:       {'PASS, OK to release' if score >= PASS_MARK else 'FAIL, do not release'}")

if mistakes:
    print("\nWhere the AI was wrong")
    for review, expected, answer in mistakes:
        print(f'  "{review}"  expected {expected}, got {answer}')

print(f"""
What to notice
  For AI code we can't say "the test passes". We can say "it was right {ai_right} times out of {total},
  and our pass mark is {PASS_MARK:.0%}". Run this again after any change: a new prompt, a new model,
  or a provider update that you never deployed yourself. Try it: add --model llama3:8b""")
