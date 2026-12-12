# CASE 67: Test Your Code
#
# pricing.py (in this folder) is GIVEN and CORRECT. Read it first.
# Write test functions here. Every test:
#   - has a name starting with test_
#   - takes ONE argument, p: the pricing module (so the game can swap in
#     broken versions behind your back)
#   - uses assert to state what the code MUST do
#
# Your tests must PASS on the real code, and between them catch all EIGHT bugs
# the game will plant. Here is one to get you started. It is not nearly enough.


def test_discount_basic(p):
    assert p.apply_discount(100, 10) == 90.0


# YOUR TESTS HERE. Think about: boundaries, empty inputs, invalid inputs,
# rounding, and truncation. Every sentence in pricing.py's docstrings is a promise.
