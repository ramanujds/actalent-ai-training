"""Step 2: A fix only counts when the pass rate goes up.

The job: the same refund prompt as step 1, which was right 54% of the time.
We try four fixes, one at a time. Each fix is scored on 10 complaints x 5 runs = 50 answers.
Regular code: nothing to fix. The rules give the same answer every time (8 out of 10 right).

Run:  uv run 02_cure_or_placebo.py            (live, needs Ollama)
      uv run 02_cure_or_placebo.py --replay   (answers recorded earlier)
"""
import llm
import refund
from refund import RUNS, CASES, build_prompt, score

# Each fix adds one part to the step 1 prompt, which already asks for JSON only.
FIXES = [
    ("Step 1 prompt (JSON only)", dict(fmt=True)),
    ("+ shouting: 'VERY IMPORTANT'", dict(fmt=True, shout=True)),
    ("+ a role: 'careful support agent'", dict(fmt=True, role=True)),
    ("+ the rules", dict(fmt=True, rules=True)),
    ("+ the rules and a role", dict(fmt=True, rules=True, role=True)),
]

print("STEP 2: Cure or placebo?")
print(llm.mode())
print("\nThe symptom from step 1: wrong amounts. The AI refunds what is left of the order, or invents a refund.")
print(f"Each fix is scored on {len(CASES)} complaints x {RUNS} runs.\n")
print(f"  {'Prompt':<36}{'Right answers':<18}{'Change':>8}")

base = None
for label, parts in FIXES:
    counts = score(lambda message, total, parts=parts: build_prompt(message, total, **parts))
    rate = counts["pass"] / counts["total"]
    base = rate if base is None else base
    change = "" if rate == base and label.startswith("Step 1") else f"{(rate - base) * 100:+.0f} pts"
    print(f"  {label:<36}{counts['pass']:>3} of {counts['total']}  ({rate:>4.0%}){change:>10}")

print("\nThe winning prompt, as the AI sees it:\n")
print("  " + build_prompt("<the complaint>", "<the order total>", rules=True, fmt=True).replace("\n", "\n  "))

print("""
What to notice
  Shouting and a role did nothing: the scores moved by 0 and 4 points, which is chance.
  The rules were the cure: nobody had told the AI that only missing or wrong items are refunded.
  Adding the role on top of the rules changed nothing worth keeping (94% against 100% is 3 answers).
  A fix is real when the pass rate goes up on repeated runs, not when the prompt feels better.""")
