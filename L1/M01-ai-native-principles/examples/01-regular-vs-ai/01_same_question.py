"""Step 1: Ask the same question 5 times. Do we get the same answer?

Regular code: rules.py counts good and bad words.
AI code:      llm.py asks an LLM.

Run:  uv run 01_same_question.py            (live, needs Ollama)
      uv run 01_same_question.py --replay   (answers recorded earlier)
"""
import time

import llm
from rules import classify_review

REVIEWS = [
    "The pizza was great and arrived hot.",
    "Not bad at all, I would order again.",
    "Delivery was late but the food was amazing.",
]
TIMES = 5


def question(review):
    return f"Is this review positive or negative? Reply with one word: positive or negative.\nReview: {review}"


print("STEP 1: Same question, asked 5 times")
print(llm.mode())

for review in REVIEWS:
    print(f'\nReview: "{review}"')

    # Regular code
    start = time.perf_counter()
    rule_answers = [classify_review(review) for _ in range(TIMES)]
    rule_ms = (time.perf_counter() - start) * 1000 / TIMES
    print(f"  Regular code: {' | '.join(rule_answers)}")
    print(f"                different answers: {len(set(rule_answers))}, time per answer: {rule_ms:.3f} ms")

    # AI code
    ai_answers, ai_ms = [], []
    for _ in range(TIMES):
        ai_answers.append(llm.ask(question(review)).strip())
        ai_ms.append(llm.last_ms)
    print(f"  AI code:      {' | '.join(ai_answers)}")
    print(f"                different answers: {len(set(ai_answers))}, time per answer: {sum(ai_ms) // TIMES} ms")

print("""
What to notice
  Regular code: the same answer every time, in well under a millisecond. But it is only as clever
                as its rules: it calls "Not bad at all" negative, every single time.
  AI code:      it understands "Not bad at all". But the same question can get a different answer,
                in different words, and each answer takes thousands of times longer.""")
