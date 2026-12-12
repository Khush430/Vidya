META = {
    "title": "The Witness Timeline",
    "chapter": 2,
    "kind": "case",
    "concepts": ["tuples", "unpacking", "zip", "enumerate"],
    "story": (
        "Two clerks wrote the witness list separately: one wrote the names, the "
        "other wrote the hours each witness arrived, in the same order. You need "
        "to stitch them together, number the roll call, and find who arrived first."
    ),
    "predict": {
        "code": 'pair = ("rao", 22)\nname, hour = pair\nprint(hour - 1)',
        "answer": "21",
        "explain": (
            "name, hour = pair unpacks the tuple: the first value goes into name and "
            "the second into hour. So hour is 22, and 22 - 1 is 21. Unpacking is how "
            "you take a row apart into named pieces."
        ),
    },
    "hints": [
        "list(zip(names, hours)) walks both lists side by side and hands back "
        "pairs. enumerate(names, start=1) gives you (1, 'rao'), (2, 'mia') and so on.",
        "For swap, unpack first: a, b = pair, then return (b, a). For earliest, "
        "loop with `for name, hour in pairs` and remember the best one so far.",
    ],
    "variants": [
        {"id": "index_loop", "label": "Do pair_up and roll_call with range(len(...)) instead of zip and enumerate",
         "require": ["range(len("], "forbid": ["zip(", "enumerate("], "bonus": 10,
         "hint": "for i in range(len(names)): use names[i] and hours[i]. This is what "
                 "zip and enumerate save you from.",
         "example": '''
def pair_up(names, hours):
    out = []
    for i in range(len(names)):
        out.append((names[i], hours[i]))
    return out


def roll_call(names):
    out = []
    for i in range(len(names)):
        out.append(f"{i + 1}. {names[i]}")
    return out


def swap(pair):
    a, b = pair
    return (b, a)


def earliest(pairs):
    best_name, best_hour = pairs[0]
    for name, hour in pairs:
        if hour < best_hour:
            best_name, best_hour = name, hour
    return best_name
'''},
        {"id": "min_key", "label": "Find the earliest witness with min(..., key=...) in one line",
         "require": ["min(", "key="], "bonus": 15,
         "hint": "min(pairs, key=lambda pair: pair[1]) finds the pair with the smallest "
                 "hour. Then take [0] for the name. (lambda is a tiny unnamed "
                 "function: Chapter 3 covers it properly.)",
         "example": '''
def pair_up(names, hours):
    return list(zip(names, hours))


def roll_call(names):
    out = []
    for i, name in enumerate(names, start=1):
        out.append(f"{i}. {name}")
    return out


def swap(pair):
    a, b = pair
    return (b, a)


def earliest(pairs):
    return min(pairs, key=lambda pair: pair[1])[0]
'''},
    ],
    "review": [
        {"q": "What is the difference between a tuple and a list?",
         "a": "A tuple cannot be changed after it is made. Use it for a fixed record like (name, hour); use a list for a collection that grows."},
        {"q": "What does zip(a, b) do, and what happens if the lists are different lengths?",
         "a": "It pairs items up position by position. It stops silently at the SHORTER list, which can hide missing data."},
        {"q": "Why use enumerate(items) instead of range(len(items))?",
         "a": "It gives you the position and the item together, with no indexing and no off-by-one risk."},
    ],
}

LESSON = """
LESSON 9 - Tuples, unpacking, zip and enumerate
===============================================

A tuple: a sealed record
------------------------
    witness = ("rao", 22)

A tuple is like a list but it cannot be changed after it is made. Real life:
a stamped and sealed evidence label. Use a tuple for a fixed record, where
position 0 always means name and position 1 always means hour. Use a list for
a collection that grows.

Unpacking: open the envelope into named pieces
----------------------------------------------
    name, hour = witness       # name = "rao", hour = 22

    for name, hour in [("rao", 22), ("mia", 9)]:
        print(name, hour)

This is how you take a ROW apart. Every data row you ever process, whether
from a CSV, a database or a DataFrame, is unpacked in exactly this spirit.

Swapping two values without a temporary variable:

    a, b = b, a

zip: walk two lists side by side
--------------------------------
Real life: a zip on a jacket, two rows of teeth joining one by one.

    names = ["rao", "mia", "kim"]
    hours = [22, 9, 14]
    list(zip(names, hours))   ->  [("rao", 22), ("mia", 9), ("kim", 14)]

WARNING: zip stops at the SHORTER list, silently. If one clerk missed a
witness, zip will not complain. It just drops the extra name. Silent data loss
is the most dangerous kind of bug in data work, so when the lengths should
match, check that they do.

enumerate: counting as you go
-----------------------------
    for i, name in enumerate(names):            # 0, 1, 2...
    for i, name in enumerate(names, start=1):   # 1, 2, 3... (human numbering)

This replaces the clumsy  for i in range(len(names)): name = names[i]  and
removes a whole family of off-by-one bugs.

YOUR CASE
---------
    pair_up(names, hours)  -> a list of (name, hour) tuples
    roll_call(names)       -> ["1. rao", "2. mia", ...]  numbered from 1
    swap(pair)             -> the same pair, reversed: ("rao", 22) -> (22, "rao")
    earliest(pairs)        -> the NAME of the witness with the smallest hour
"""

SOLUTION = '''def pair_up(names, hours):
    return list(zip(names, hours))


def roll_call(names):
    out = []
    for i, name in enumerate(names, start=1):
        out.append(f"{i}. {name}")
    return out


def swap(pair):
    a, b = pair
    return (b, a)


def earliest(pairs):
    best_name, best_hour = pairs[0]
    for name, hour in pairs:
        if hour < best_hour:
            best_name, best_hour = name, hour
    return best_name
'''


def check(m, t):
    pair_up = t.has(m, "pair_up")
    roll = t.has(m, "roll_call")
    swap = t.has(m, "swap")
    early = t.has(m, "earliest")

    names = ["rao", "mia", "kim"]
    hours = [22, 9, 14]
    t.eq("pair_up", pair_up(names, hours),
         [("rao", 22), ("mia", 9), ("kim", 14)],
         "Each pair must be a tuple (name, hour), in a list.")
    t.eq("pair_up on empty", pair_up([], []), [], "Nothing to pair.")

    t.eq("roll_call", roll(names), ["1. rao", "2. mia", "3. kim"],
         "Number from 1, not 0. Format is '1. rao'.")
    t.eq("roll_call on empty", roll([]), [], "No witnesses, empty roll call.")

    t.eq("swap", swap(("rao", 22)), (22, "rao"), "Return a tuple with the order reversed.")

    t.eq("earliest", early([("rao", 22), ("mia", 9), ("kim", 14)]), "mia",
         "Return the NAME, not the hour.")
    t.eq("earliest when first is earliest", early([("lee", 1), ("kim", 5)]), "lee",
         "Start your 'best so far' from the first pair.")
    t.eq("earliest single", early([("solo", 12)]), "solo", "One witness is the earliest.")
