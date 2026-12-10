"""Step 5: Temperature makes answers steady, not right.

Temperature is a setting that says how adventurous the model is when it picks each next word.
At 0 it always picks the likeliest word, so the same question gets the same answer. Higher means more variety.

Three small tests:
  A. The refund job at three temperatures: right answers, and how much one complaint's answer changes.
  B. A different job, writing an apology: here we want variety. Same two temperatures.
  C. The refund prompt at temperature 0 on three models: steady on all of them, right on only some.
Regular code: always the same answer. It's the standard the AI is being compared with.

Run:  uv run 05_temperature.py            (live, needs Ollama with all three models)
      uv run 05_temperature.py --replay   (answers recorded earlier)
"""
import textwrap

import llm
from refund import CASES, MAX_TOKENS, build_prompt, score

PROMPT = lambda message, total: build_prompt(message, total, rules=True, fmt=True)  # the winner from step 2
APOLOGY = "Write one sentence apologising to a customer whose food arrived 40 minutes late."
MODELS = ["llama3.1:8b", "llama3:8b", "llama3.2:1b"]
MESSAGE, ORDER_TOTAL, _ = CASES[2]

print("STEP 5: Temperature")
print(llm.mode())

print("\nA. The refund job (10 complaints x 5 runs), at three temperatures")
print(f"  {'Temperature':<22}{'Right answers':<18}Different answers when we ask one complaint 10 times")
for label, temperature in [("0 (the least)", 0), ("default (0.8)", None), ("1.5 (a lot)", 1.5)]:
    options = {} if temperature is None else {"temperature": temperature}
    counts = score(PROMPT, **options)
    answers = {llm.ask(PROMPT(MESSAGE, ORDER_TOTAL), max_tokens=MAX_TOKENS, **options).strip() for _ in range(10)}
    print(f"  {label:<22}{counts['pass']:>3} of {counts['total']}       {len(answers)}")

print(f"\nB. A job where we want variety: '{APOLOGY}'")
for label, temperature in [("0", 0), ("1.0", 1.0)]:
    sentences = [" ".join(llm.ask(APOLOGY, temperature=temperature).split()) for _ in range(5)]
    different = len(set(sentences))
    print(f"  Temperature {label}: {different} different {'sentence' if different == 1 else 'sentences'} in 5 runs. For example:")
    for sentence in sentences[:2]:
        print(textwrap.fill(sentence, width=100, initial_indent="    - ", subsequent_indent="      "))

print("\nC. The refund prompt at temperature 0, on three models (10 complaints x 3 runs)")
print(f"  {'Model':<16}{'Right answers':<18}Complaints answered the same way all 3 times")
for model in MODELS:
    counts = score(PROMPT, runs=3, model=model, temperature=0)
    answers = counts["answers"]
    same = sum(len({a["amount"] for a in answers[i:i + 3]}) == 1 for i in range(0, len(answers), 3))
    print(f"  {model:<16}{counts['pass']:>3} of {counts['total']}       {same} of {len(CASES)}")

print("""
What to notice
  A: For this job, temperature barely changed the score. At 0 the answer is exactly the same every
     time. Higher temperatures sometimes add small changes, such as extra spaces and line breaks.
  B: For writing, we want variety, so a higher temperature is the right choice.
  C: Temperature 0 gives steady answers, not right ones. The smallest model gave the same wrong answers
     every time. A prompt that scores well on one model is not a spec for another: score it again.
  Pick low temperature for jobs with one right answer, and measure.""")
