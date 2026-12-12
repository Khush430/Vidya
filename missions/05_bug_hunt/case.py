META = {
    "title": "Bug Hunt: The Sloppy Intern",
    "chapter": 1,
    "kind": "bughunt",
    "concepts": ["debugging", "off-by-one", "indexing", "tracing"],
    "story": (
        "The intern's code is producing nonsense. The average price comes out too "
        "low, and 'most expensive' is returning the cheapest item. Your job is not "
        "to rewrite it. Your job is to find the two bugs. Detectives do this all day."
    ),
    "predict": {
        "code": 'for i in range(1, 4):\n    print(i, end=" ")',
        "answer": "1 2 3",
        "explain": (
            "range(1, 4) starts AT 1 and stops BEFORE 4, so you get 1, 2, 3. Note "
            "that it never produces 0. Remember that when you look at the intern's "
            "loop, because list positions start at 0."
        ),
    },
    "hints": [
        "average(): list positions start at 0, not 1, so that loop never looks at "
        "the first price. Easiest fix is to loop over the prices directly with "
        "for p in prices.",
        "most_expensive(): look hard at the comparison symbol. To keep the BIGGEST "
        "value you want p > best. The intern wrote it the other way round.",
    ],
    "variants": [
        {"id": "builtins", "label": "Rewrite both the short, Pythonic way with built-ins",
         "require": ["sum(", "max("], "forbid": ["for "], "bonus": 15,
         "hint": "sum(prices) / len(prices), and max(prices). Now that you have built "
                 "them by hand, you are allowed the shortcut.",
         "example": '''
def average(prices):
    return sum(prices) / len(prices)


def most_expensive(prices):
    return max(prices)
'''},
    ],
    "review": [
        {"q": "What are the four steps for debugging anything?",
         "a": "Reproduce with a tiny known input, trace variables by hand, compare with what you expected, fix one thing and re-run."},
        {"q": "For prices = [2, 4, 6], what are prices[0], prices[2] and len(prices)?",
         "a": "2, 6 and 3. The first position is 0 and the last is len - 1."},
        {"q": "What is an off-by-one error?",
         "a": "A loop or index that starts or stops one step too early or too late, usually from mixing up 0-based positions with counting from 1."},
    ],
}

LESSON = """
LESSON 5 - Debugging is detective work
======================================

Real life: your car makes a noise. You do not replace the engine. You find the
one loose part.

The four-step method, which works on any bug for the rest of your career:

  1. REPRODUCE  Pick the smallest input where you already know the right answer.
                average([2, 4, 6]) must be 4. Now you have a test.
  2. TRACE      Walk the code by hand. Write down every variable after every
                line. Actually write it. Do not do it in your head.
  3. COMPARE    Find the FIRST line where your trace stops matching what you
                expected. That line, or the one before it, holds the bug.
  4. FIX ONE    Change one thing. Re-run. If it did not help, change it back.

Two bug families that cause most beginner pain
-----------------------------------------------
OFF BY ONE: positions in Python start at 0.

    prices = [2, 4, 6]
    prices[0]      -> 2       the first one
    prices[2]      -> 6       the last one
    len(prices)    -> 3       how many there are
    prices[3]      -> IndexError

    range(1, len(prices))   starts at 1, so it SKIPS the first item.
    range(len(prices))      starts at 0, so it covers everything.

FLIPPED LOGIC: < where you meant >, and where you meant or. The code runs
happily and gives a confidently wrong answer. These are the dangerous ones,
because nothing crashes.

Reading an error message
------------------------
Python tells you the file, the line number, and the type. Read the LAST line
first: that is what actually went wrong. Then look at the line number. The error
usually happened there or just above.

YOUR CASE
---------
mission.py has two functions, each with exactly one bug. Do not rewrite them
from scratch. Find the bug and change as little as possible.

    average(prices)         -> the mean of the list
    most_expensive(prices)  -> the largest price
"""

SOLUTION = '''def average(prices):
    total = 0
    for p in prices:
        total = total + p
    return total / len(prices)


def most_expensive(prices):
    best = prices[0]
    for p in prices:
        if p > best:
            best = p
    return best
'''


def check(m, t):
    avg = t.has(m, "average", "Keep: def average(prices):")
    top = t.has(m, "most_expensive", "Keep: def most_expensive(prices):")
    t.eq("average([2, 4, 6])", avg([2, 4, 6]), 4.0,
         "Is the FIRST price being counted? Trace the loop by hand.")
    t.eq("average([10])", avg([10]), 10.0, "One item: the average is that item.")
    t.eq("average([1, 2])", avg([1, 2]), 1.5, "Both items must be included.")
    t.eq("most_expensive([3, 9, 5])", top([3, 9, 5]), 9,
         "You want the BIGGEST. Check the comparison symbol.")
    t.eq("most_expensive([7])", top([7]), 7, "One item: it is the biggest.")
    t.eq("most_expensive([5, 1, 2])", top([5, 1, 2]), 5,
         "The biggest is first here, which catches the opposite mistake.")
