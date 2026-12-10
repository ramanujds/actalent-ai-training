"""Hosted model prices, in US dollars per 1 million tokens: (input, output).

Checked on 10 Dec 2026 against public price trackers. Prices change often, and providers add new models:
confirm these on https://openai.com/api/pricing before you quote them.
"""
PRICES = {
    "gpt-5-nano": (0.05, 0.40),
    "gpt-5-mini": (0.25, 2.00),
    "gpt-5": (1.25, 10.00),
}


def cost(tokens_in, tokens_out, model, calls=1):
    """Dollars for a number of calls that each read tokens_in and write tokens_out."""
    price_in, price_out = PRICES[model]
    return calls * (tokens_in * price_in + tokens_out * price_out) / 1_000_000
