# M1 use cases: regular code vs AI code

Small, everyday jobs. Each one can be done with regular code (rules we write) or with AI code (a call to an LLM).
UC-1-1 to UC-1-3 run in [examples/01-regular-vs-ai](examples/01-regular-vs-ai/). UC-1-4 and UC-1-5 are for
practice on your own.

| Use case | App | Example step |
| --- | --- | --- |
| UC-1-1 Is this review positive or negative? | Food delivery or shopping | Steps 1, 3 and 5 |
| UC-1-2 Read the order details from a message | Customer support | Step 2 |
| UC-1-3 Suggest a refund | Food delivery | Step 4 |
| UC-1-4 Send a support email to the right team | Banking | Practice |
| UC-1-5 Put a payment in a spending category | Banking | Practice |

## UC-1-1: Is this review positive or negative?

**Module / session:** M1, Wed 9 Dec 2026

**The situation:** a food delivery app shows each restaurant's happy and unhappy reviews. Something has to decide
whether each new review is positive or negative.

| | How it works | Where it fails |
| --- | --- | --- |
| Regular code | Count good words ("great") and bad words ("cold") | "Not bad at all" counts as negative |
| AI code | Ask the LLM | The same review can get "Positive", "Positive." or "Neutral" |

**What makes it tricky:**

- People write "not bad", sarcasm ("Great, another cold dinner") and mixed reviews ("late but amazing").
- No list of words covers all of that, but the AI isn't consistent either.

**What can go wrong:** a happy customer's review shows up as a complaint, or a sarcastic one shows up as praise.

**How we know it works:** at least 90% right on 10 reviews with known answers, asked 3 times each.

**Questions for the room:**

1. Your test expects `"positive"` and the AI says `"Positive."`. Is that a bug?
2. Who decides the right answer for "Delivery was late but the food was amazing"?

## UC-1-2: Read the order details from a message

**Module / session:** M1, Wed 9 Dec 2026

**The situation:** a support inbox gets messages like "my order #4521 (Rs 250) never arrived". The refund service
needs the order number and the amount as data: `{"order_id": "4521", "amount": 250}`.

| | How it works | Where it fails |
| --- | --- | --- |
| Regular code | A regular expression looks for `#1234` and `Rs 250` | "two hundred and fifty rupees" finds nothing |
| AI code | Ask the LLM for JSON | It wraps the JSON in a sentence, or sends `"250"` as text |

**What makes it tricky:**

- Customers write numbers in many ways.
- The next service needs exact data, but an LLM always returns text.

**What can go wrong:** the refund service crashes on the AI's answer, so the customer waits.

**How we know it works:** out of 10 answers, count how many the next service can use without any fixing. The goal is
10 out of 10.

**Questions for the room:**

1. Where would you put the check: in the AI code, or in the service that receives the data?
2. If the check fails, what should happen next: ask the AI again, or send it to a person?

## UC-1-3: Suggest a refund

**Module / session:** M1, Wed 9 Dec 2026

**The situation:** a food delivery app wants to pay small refunds without a person. The AI reads the complaint and
suggests an amount. The rule: refund the price of anything missing or wrong, and give nothing for late or cold food.

| | How it works | Where it fails |
| --- | --- | --- |
| AI code | The LLM reads the complaint and suggests an amount | It can be wrong, or tricked by what the customer writes |
| Regular code | Rules check the amount: never more than the order total, over Rs 500 goes to a person | It can't spot a small wrong refund that is within the limits |

**What makes it tricky:**

- Real money moves on the AI's answer.
- A wrong refund looks exactly like a right one. Nothing crashes.

**What can go wrong:** the company quietly pays out too much, or a customer gets nothing for a missing meal.

**How we know it works:** no refund is ever more than the order total, and at least 9 out of 10 test complaints get
the right amount.

**Questions for the room:**

1. Which refunds should a person check, and which should be paid automatically?
2. If the AI is right 99% of the time and the app gets 10,000 complaints a day, how many wrong refunds is that?

## UC-1-4: Send a support email to the right team

**Module / session:** M1, Wed 9 Dec 2026 (practice)

**The situation:** a bank's support inbox gets 8,000 emails a day. Each one must go to the right team: cards, loans,
accounts or fraud. Fraud emails must be answered within 1 hour.

| | How it works | Where it fails |
| --- | --- | --- |
| Regular code | Look for words like "stolen" or "fraud" | "There's a payment I don't recognise" has neither word |
| AI code | Ask the LLM which team | It may send a fraud email to the normal queue |

**What makes it tricky:** a fraud report can look like a normal question, and a missed one costs the customer money.

**What can go wrong:** "I reported my card stolen and nobody called me for two days."

**How we know it works:** on 100 test emails with known teams, every fraud email reaches the fraud team, and at least
90% of the others reach the right team.

**Questions for the room:**

1. What rule in code makes sure no fraud email is missed, even when the AI is wrong?
2. Is it worse to send a normal email to fraud, or a fraud email to normal?

## UC-1-5: Put a payment in a spending category

**Module / session:** M1, Wed 9 Dec 2026 (practice)

**The situation:** a banking app shows "You spent Rs 6,200 on food this month". Each payment, like
`UPI-SWGY*BLR-450.00`, has to go into a category: food, travel, shopping, bills or other.

| | How it works | Where it fails |
| --- | --- | --- |
| Regular code | A lookup table: "SWGY" means food | Every new shop needs a new row in the table |
| AI code | Ask the LLM to pick a category | It may invent a category that isn't on the list, like "Snacks" |

**What makes it tricky:** payment descriptions are short and cryptic, and new shops appear every day.

**What can go wrong:** the monthly summary is wrong, and the user stops trusting the app.

**How we know it works:** at least 95% right on 50 payments with known categories, and the answer is always one of the
five categories.

**Questions for the room:**

1. What should the code do when the AI answers with a category that isn't on the list?
2. Would you use the lookup table, the AI, or both? In which order?
