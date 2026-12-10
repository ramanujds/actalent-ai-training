"""Step 3: What a call costs. Tokens in, tokens out, and the price list.

The job: the same small jobs, asked in different ways. We count the tokens each call reads and writes,
then price 1 lakh (100,000) calls on three hosted models from prices.py.
Regular code: no tokens, no bill.

Run:  uv run 03_tokens_and_cost.py            (live, needs Ollama)
      uv run 03_tokens_and_cost.py --replay   (answers recorded earlier)
"""
import llm
from prices import PRICES, cost

REVIEW = "Not bad at all, I would order again."
EXAMPLES = [
    ("The pizza was great and arrived hot.", "positive"),
    ("Worst biryani I have ever had.", "negative"),
    ("Fresh, tasty and on time. Loved it.", "positive"),
    ("The rider was rude and the bag was torn.", "negative"),
    ("Perfect packing, still warm when it came.", "positive"),
    ("Cold fries and a soggy burger.", "negative"),
    ("Quick delivery and generous portions.", "positive"),
    ("Half the order was missing.", "negative"),
]
EXAMPLE_LINES = "\n".join(f"Review: {review}\nAnswer: {label}" for review, label in EXAMPLES)
BILL = ("Here is a food order:\nChicken biryani: 2 x Rs 249\nPaneer tikka: 1 x Rs 219\nButter naan: 6 x Rs 45\n"
        "Dal makhani: 1 x Rs 189\nGulab jamun: 4 x Rs 35\nMasala chaas: 3 x Rs 49\nVeg pulao: 1 x Rs 179\n"
        "Raita: 2 x Rs 39\n")

JOBS = [
    ("Review, one-word answer",
     f"Is this review positive or negative? Reply with one word: positive or negative.\nReview: {REVIEW}"),
    ("Review, answer with a reason",
     f"Is this review positive or negative? Explain why in two or three sentences.\nReview: {REVIEW}"),
    ("Review, long instructions",
     "You label customer reviews for a food delivery app. Read each review carefully. Sarcasm counts as "
     "negative. Mixed reviews count as positive if the customer would order again. Reply with one word: "
     f"positive or negative.\n\nHere are some examples:\n{EXAMPLE_LINES}\n\nReview: {REVIEW}\nAnswer:"),
    ("Bill total, number only", BILL + "What is the total in rupees? Reply with the number only."),
    ("Bill total, showing the working", BILL + "What is the total in rupees? Show your working step by step."),
]
CALLS = 100_000  # 1 lakh
TIMES = 3  # each job is asked 3 times, and we use the average

print("STEP 3: Tokens and cost")
print(llm.mode())

print(f"\nTokens per call, counted by the model (average of {TIMES} calls)")
print(f"  {'Job':<34}{'Tokens in':>10}{'Tokens out':>12}")
print(f"  {'Regular code, any job':<34}{0:>10}{0:>12}")
counts = []
for name, question in JOBS:
    tokens_in = tokens_out = 0
    for _ in range(TIMES):
        llm.ask(question)
        tokens_in += llm.last_tokens_in
        tokens_out += llm.last_tokens_out
    tokens_in, tokens_out = round(tokens_in / TIMES), round(tokens_out / TIMES)
    counts.append((name, tokens_in, tokens_out))
    print(f"  {name:<34}{tokens_in:>10}{tokens_out:>12}")

print("\nPrice per 1 million tokens, in US dollars (from prices.py)")
for model, (price_in, price_out) in PRICES.items():
    print(f"  {model:<12} in: ${price_in:.2f}   out: ${price_out:.2f}")

print(f"\nCost of 1 lakh ({CALLS:,}) calls, in US dollars")
print(f"  {'Job':<34}" + "".join(f"{model:>12}" for model in PRICES))
for name, tokens_in, tokens_out in counts:
    print(f"  {name:<34}" + "".join(f"{'$' + format(cost(tokens_in, tokens_out, model, CALLS), '.2f'):>12}"
                                     for model in PRICES))

print("""
What to notice
  A token is a piece of a word. You pay for every token the model reads and every token it writes,
  and writing costs about 8 times more than reading.
  The same job can cost very different amounts: a reason, long instructions or shown working all
  add tokens. The biggest model costs about 25 times the smallest for the same tokens.
  Multiply by your number of calls per day before you choose.""")
