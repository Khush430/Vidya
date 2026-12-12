COMPREHENSION = r"[\[\{\(][^\n]*\bfor\b"

META = {
    "title": "The Shortlist",
    "chapter": 2,
    "kind": "case",
    "concepts": ["list comprehensions", "dict comprehensions", "filtering", "transforming"],
    "story": (
        "The arrivals log has hundreds of entries. Inspector Meera wants a "
        "shortlist of late arrivals, a quick name-to-hour lookup, and a few "
        "transformed lists for the report. You could write a loop for each. Or "
        "you could write one readable line for each."
    ),
    "predict": {
        "code": "nums = [1, 2, 3, 4]\nprint([n * 10 for n in nums if n % 2 == 0])",
        "answer": "[20, 40]",
        "explain": (
            "Read it right to left. Go through nums, KEEP only the evens (2 and 4), "
            "then turn each one into n * 10. The result is [20, 40]. A comprehension "
            "is a loop, a filter and a transform folded into one line."
        ),
    },
    "hints": [
        "Pattern: [WHAT for ITEM in LIST if CONDITION]. So shout is "
        "[n.upper() for n in names].",
        "For pairs, unpack in the comprehension: [name for name, hour in log if hour > cutoff]. "
        "A dict comprehension uses braces and a colon: {name: hour for name, hour in log}.",
    ],
    "variants": [
        {"id": "comprehension", "label": "Use comprehensions (the method this case teaches)",
         "core": True, "require_re": [COMPREHENSION], "bonus": 10,
         "hint": "[expression for item in items if condition]"},
        {"id": "loops", "label": "Rewrite every function as a plain for-loop, no comprehensions",
         "require": [".append("], "forbid_re": [COMPREHENSION], "bonus": 15,
         "hint": "out = [], then for ... : out.append(...). Doing this proves you know "
                 "exactly what a comprehension expands into.",
         "example": '''
def shout(names):
    out = []
    for n in names:
        out.append(n.upper())
    return out


def late_arrivals(log, cutoff):
    out = []
    for name, hour in log:
        if hour > cutoff:
            out.append(name)
    return out


def hour_lookup(log):
    out = {}
    for name, hour in log:
        out[name] = hour
    return out


def squares_of_evens(nums):
    out = []
    for n in nums:
        if n % 2 == 0:
            out.append(n * n)
    return out
'''},
        {"id": "map_filter", "label": "Rewrite with map() and filter(), no comprehensions",
         "require": ["map(", "filter("], "forbid_re": [COMPREHENSION], "bonus": 20,
         "hint": "list(map(str.upper, names)) and filter(lambda n: n % 2 == 0, nums). "
                 "Also try dict(log) for the lookup: a list of pairs IS almost a dict.",
         "example": '''
def shout(names):
    return list(map(str.upper, names))


def late_arrivals(log, cutoff):
    late = filter(lambda pair: pair[1] > cutoff, log)
    return list(map(lambda pair: pair[0], late))


def hour_lookup(log):
    return dict(log)


def squares_of_evens(nums):
    evens = filter(lambda n: n % 2 == 0, nums)
    return list(map(lambda n: n * n, evens))
'''},
    ],
    "review": [
        {"q": "Write the general shape of a list comprehension with a filter.",
         "a": "[expression for item in iterable if condition]"},
        {"q": "Turn this into a comprehension: out = []; for x in xs: if x > 0: out.append(x * 2)",
         "a": "[x * 2 for x in xs if x > 0]"},
        {"q": "When should you NOT use a comprehension?",
         "a": "When it gets so long or nested that a normal loop would be easier to read. Readability wins."},
    ],
}

LESSON = """
LESSON 10 - Comprehensions: a loop in one line
==============================================

You have written this shape many times now:

    out = []
    for n in names:
        if len(n) > 3:
            out.append(n.upper())

Python lets you fold all four lines into one:

    out = [n.upper() for n in names if len(n) > 3]

How to read one (this is the trick)
-----------------------------------
Read it in this order: the middle, then the end, then the start.

    [ n.upper()      for n in names      if len(n) > 3 ]
       3. WHAT         1. LOOP OVER        2. KEEP ONLY IF
       to produce      these items         this is true

So it says: "go through names, keep the ones longer than 3, and give me each
one in upper case." The if part is optional.

Real life: an assembly line. The belt feeds items in (for), a quality
inspector throws some away (if), and a machine stamps the survivors (the
expression at the front).

Dictionary comprehensions
-------------------------
Same idea, with braces and a key: value pair:

    {name: hour for name, hour in log}
    {name: len(name) for name in names}

Unpacking works inside comprehensions too:

    [name for name, hour in log if hour > 20]

Why this matters for data science
---------------------------------
Data work is mostly three moves: FILTER rows, TRANSFORM values, and BUILD
lookups. Comprehensions are exactly those three moves. When you meet pandas,
df[df["hour"] > 20] is the same filtering idea, just on a whole table at once.

When not to use one
-------------------
If it needs two lines of explanation, or has a comprehension inside a
comprehension, write the loop. Code is read far more often than it is
written. Clever is not the goal; clear is.

YOUR CASE
---------
log is a list of (name, hour) pairs.

    shout(names)              -> every name in UPPER CASE
    late_arrivals(log, cutoff)-> names whose hour is strictly greater than cutoff
    hour_lookup(log)          -> a dict mapping name -> hour
    squares_of_evens(nums)    -> the square of every EVEN number, in order

Try to write each one as a single comprehension.
"""

SOLUTION = '''def shout(names):
    return [n.upper() for n in names]


def late_arrivals(log, cutoff):
    return [name for name, hour in log if hour > cutoff]


def hour_lookup(log):
    return {name: hour for name, hour in log}


def squares_of_evens(nums):
    return [n * n for n in nums if n % 2 == 0]
'''


def check(m, t):
    shout = t.has(m, "shout")
    late = t.has(m, "late_arrivals")
    lookup = t.has(m, "hour_lookup")
    sq = t.has(m, "squares_of_evens")

    t.eq("shout", shout(["rao", "mia"]), ["RAO", "MIA"], "Use .upper() on each name.")
    t.eq("shout on empty", shout([]), [], "Nothing in, nothing out.")

    log = [("rao", 22), ("mia", 9), ("kim", 21), ("lee", 20)]
    t.eq("late_arrivals", late(log, 20), ["rao", "kim"],
         "Strictly greater than the cutoff, and keep the original order.")
    t.eq("late_arrivals none late", late(log, 23), [], "Nobody arrived after 23.")

    t.eq("hour_lookup", lookup(log), {"rao": 22, "mia": 9, "kim": 21, "lee": 20},
         "Build a dict of name -> hour.")
    t.eq("hour_lookup on empty", lookup([]), {}, "An empty log gives an empty dict.")

    t.eq("squares_of_evens", sq([1, 2, 3, 4, 5, 6]), [4, 16, 36],
         "Keep evens (n % 2 == 0), then square them.")
    t.eq("squares_of_evens none", sq([1, 3]), [], "No even numbers here.")
