"""Pricing rules for the tills.

This file is GIVEN to you. Read it carefully, but do not change it.
Your job in mission.py is to write tests that would catch it if it broke.
"""


def apply_discount(price, pct):
    """Price after a pct% discount, rounded to 2 dp. pct must be between 0 and 100."""
    if not 0 <= pct <= 100:
        raise ValueError("pct must be between 0 and 100")
    return round(price * (1 - pct / 100), 2)


def basket_total(items):
    """items is a list of (price, qty) pairs. Returns the total, rounded to 2 dp.

    An empty basket totals 0.0. A negative quantity raises ValueError.
    """
    total = 0.0
    for price, qty in items:
        if qty < 0:
            raise ValueError("quantity cannot be negative")
        total += price * qty
    return round(total, 2)


def loyalty_points(total):
    """One point per WHOLE pound spent, doubled when the total is 100 or more."""
    points = int(total)
    if total >= 100:
        return points * 2
    return points
