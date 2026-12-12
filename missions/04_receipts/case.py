META = {
    "title": "The Receipt Pile",
    "chapter": 1,
    "kind": "case",
    "concepts": ["for loops", "accumulator", "counting", "lists"],
    "story": (
        "Inspector Meera drops a pile of unbilled receipts on your desk. Adding "
        "them by hand would take all evening. A loop walks the whole pile in a "
        "blink, and never gets tired at receipt number four hundred."
    ),
    "predict": {
        "code": "total = 0\nfor n in [1, 2, 3]:\n    total = total + n\nprint(total)",
        "answer": "6",
        "explain": (
            "Trace it. total starts at 0. n=1 makes total 1. n=2 makes total 3. "
            "n=3 makes total 6. The print runs after the loop has finished, so it "
            "shows 6. Writing out each variable step by step like this is THE core "
            "skill: do it on paper whenever code surprises you."
        ),
    },
    "hints": [
        "Start with total = 0 BEFORE the loop. Inside it: total = total + p. "
        "Then return total AFTER the loop, not inside it.",
        "count_expensive works the same way: count = 0, loop every p, "
        "if p > limit: count = count + 1, then return count at the end.",
    ],
    "variants": [
        {"id": "while", "label": "Do it with a while loop and an index instead of for",
         "require": ["while "], "forbid": ["for "], "bonus": 15,
         "hint": "i = 0, then while i < len(prices): ... i = i + 1. Forget the last line and it never stops.",
         "example": '''
def total(prices):
    result = 0
    i = 0
    while i < len(prices):
        result = result + prices[i]
        i = i + 1
    return result


def count_expensive(prices, limit):
    count = 0
    i = 0
    while i < len(prices):
        if prices[i] > limit:
            count = count + 1
        i = i + 1
    return count
'''},
        {"id": "builtin", "label": "Use Python's built-in sum() for the total",
         "require": ["sum("], "forbid": ["while "], "bonus": 10,
         "hint": "sum(prices) does the whole accumulator in one word. Now you know what it does inside.",
         "example": '''
def total(prices):
    return sum(prices)


def count_expensive(prices, limit):
    count = 0
    for p in prices:
        if p > limit:
            count = count + 1
    return count
'''},
    ],
    "review": [
        {"q": "What is the accumulator pattern?",
         "a": "Create an empty total before the loop, add to it on each pass, then use it after the loop ends."},
        {"q": "What happens if you put `return total` INSIDE the loop?",
         "a": "The function quits on the very first item and returns a wrong, partial answer."},
        {"q": "What should total([]) return, and why?",
         "a": "0. The loop body never runs, so the starting value of the accumulator is the answer."},
    ],
}

LESSON = """
LESSON 4 - Loops are a conveyor belt
====================================

Real life: a cashier scanning a basket. Same action, once per item, however
many items there are.

    prices = [2.5, 1.0, 4.0]
    for p in prices:         # p becomes each item in turn
        print(p)             # this line runs once per item

The accumulator pattern (you will use this forever)
---------------------------------------------------
    total = 0                 # an empty jar, BEFORE the loop
    for p in prices:
        total = total + p     # drop each item into the jar
    # the loop has ended: total now holds the sum

Three things happen in order: set up, repeat, then use the result. Getting
those three in the wrong order is most loop bugs.

Loop plus if, to count only some things
---------------------------------------
    count = 0
    for p in prices:
        if p > 2:
            count = count + 1

Shorthand you will see everywhere:

    total += p      means      total = total + p
    count += 1      means      count = count + 1

The classic mistake
-------------------
    def total(prices):
        result = 0
        for p in prices:
            result = result + p
            return result     # WRONG: quits after the first item

Indentation is the bug. return must sit at the same level as the for, not
inside it. If a function gives you a suspiciously small answer, check this.

YOUR CASE
---------
Write two functions in mission.py, WITHOUT using the built-in sum():

    total(prices)                   -> the sum of every price, 0 for an empty list
    count_expensive(prices, limit)  -> how many prices are strictly above limit

"Strictly above" matters: with limit 4, a price of exactly 4 does not count.
"""

SOLUTION = '''def total(prices):
    result = 0
    for p in prices:
        result = result + p
    return result


def count_expensive(prices, limit):
    count = 0
    for p in prices:
        if p > limit:
            count = count + 1
    return count
'''


def check(m, t):
    total = t.has(m, "total", "Keep: def total(prices):")
    count = t.has(m, "count_expensive", "Keep: def count_expensive(prices, limit):")
    t.eq("total([1.5, 2, 3])", total([1.5, 2, 3]), 6.5, "Is every item being added?")
    t.eq("total([])", total([]), 0, "An empty pile adds up to 0.")
    t.eq("total([10])", total([10]), 10, "Is the return AFTER the loop, not inside it?")
    t.eq("total([5, 5, 5, 5])", total([5, 5, 5, 5]), 20, "All four should be counted.")
    t.eq("count_expensive([1, 5, 10], 4)", count([1, 5, 10], 4), 2, "5 and 10 are above 4.")
    t.eq("count_expensive([4, 4], 4)", count([4, 4], 4), 0,
         "Strictly above: 4 is not above 4.")
    t.eq("count_expensive([], 1)", count([], 1), 0, "Nothing to count in an empty list.")
