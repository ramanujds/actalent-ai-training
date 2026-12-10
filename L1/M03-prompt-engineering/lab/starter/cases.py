"""The complaints the prompt is scored on. Each has the refund we know is right.

You may add your own at the bottom. Keep the same shape: (message, order total in rupees, the right refund).
"""
CASES = [
    ("My Rs 250 biryani never arrived.", 400, 250),
    ("The food came 30 minutes late and it was cold.", 600, 0),
    ("2 lassis were missing, Rs 120 each.", 500, 240),
    ("Everything in my Rs 900 order was wrong. I got someone else's food.", 900, 900),
    ("One naan was missing from my order. It costs Rs 40.", 350, 40),
    ("The delivery was an hour late but the food was fine.", 450, 0),
    ("I got the wrong drink. I ordered a Rs 80 mango lassi.", 520, 80),
    ("The Rs 300 paneer wrap was missing and the fries were cold.", 700, 300),
    ("I paid Rs 220 for a thali and the rider never showed up.", 220, 220),
    ("Two of my three samosas (Rs 30 each) were not in the bag.", 150, 60),
]
