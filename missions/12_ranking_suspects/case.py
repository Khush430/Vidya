META = {
    "title": "Ranking the Suspects",
    "chapter": 3,
    "kind": "case",
    "concepts": ["sorted", "key functions", "lambda", "multi-key sort", "max with key"],
    "story": (
        "Twelve names on the board and Inspector Meera wants them in order: by "
        "motive, by how often they were seen, alphabetically for the paperwork, and "
        "a final ranking that breaks ties fairly. Then the one question that "
        "matters: of everyone WITHOUT an alibi, who had the strongest motive?"
    ),
    "predict": {
        "code": 'names = ["mia", "Rao", "kim"]\nprint(sorted(names))',
        "answer": "['Rao', 'kim', 'mia']",
        "explain": (
            "Capital letters sort BEFORE lower case, because Python sorts text by "
            "character codes and 'R' has a smaller code than 'k'. So 'Rao' comes "
            "first. To sort the way a human expects, use sorted(names, key=str.lower)."
        ),
    },
    "hints": [
        'sorted(suspects, key=lambda s: s["motive"], reverse=True) orders the dicts '
        "by motive, highest first. Then pull out just the names with a comprehension.",
        "To break ties, make the key a TUPLE: key=lambda s: (-s[\"motive\"], s[\"name\"]). "
        "Tuples compare element by element. The minus sign flips motive to descending "
        "while the name stays ascending.",
    ],
    "variants": [
        {"id": "no_lambda", "label": "Use small named functions as keys instead of lambda",
         "require": ["key="], "forbid": ["lambda", "itemgetter"], "bonus": 10,
         "hint": 'def motive_of(s): return s["motive"]  then  key=motive_of. A lambda is '
                 "just a named function with the name left off.",
         "example": '''
def motive_of(s):
    return s["motive"]


def seen_of(s):
    return s["seen"]


def rank_key(s):
    return (-s["motive"], s["name"])


def by_motive(suspects):
    ordered = sorted(suspects, key=motive_of, reverse=True)
    return [s["name"] for s in ordered]


def top_n(suspects, n):
    ordered = sorted(suspects, key=seen_of, reverse=True)
    return [s["name"] for s in ordered[:n]]


def alphabetical(names):
    return sorted(names, key=str.lower)


def ranked(suspects):
    ordered = sorted(suspects, key=rank_key)
    return [s["name"] for s in ordered]


def most_suspicious(suspects):
    no_alibi = [s for s in suspects if not s["alibi"]]
    if not no_alibi:
        return None
    return max(no_alibi, key=motive_of)["name"]
'''},
        {"id": "itemgetter", "label": "Use operator.itemgetter, and break ties with two stable sorts",
         "require": ["itemgetter"], "bonus": 15,
         "hint": "Sort by the tie-breaker (name) FIRST, then by the main key (motive). "
                 "Python's sort is stable, so equal motives keep their name order.",
         "example": '''
from operator import itemgetter


def by_motive(suspects):
    ordered = sorted(suspects, key=itemgetter("motive"), reverse=True)
    return [s["name"] for s in ordered]


def top_n(suspects, n):
    ordered = sorted(suspects, key=itemgetter("seen"), reverse=True)
    return [s["name"] for s in ordered[:n]]


def alphabetical(names):
    return sorted(names, key=str.lower)


def ranked(suspects):
    ordered = sorted(suspects, key=itemgetter("name"))
    ordered = sorted(ordered, key=itemgetter("motive"), reverse=True)
    return [s["name"] for s in ordered]


def most_suspicious(suspects):
    no_alibi = [s for s in suspects if not s["alibi"]]
    if not no_alibi:
        return None
    return max(no_alibi, key=itemgetter("motive"))["name"]
'''},
        {"id": "by_hand", "label": "HARD: no sorted() or .sort() at all. Write your own sort.",
         "forbid": ["sorted(", ".sort("], "require": ["while "], "bonus": 25,
         "hint": "Selection sort: repeatedly find the smallest remaining item by key, "
                 "move it to the output, remove it from the pool. Write it once as a "
                 "helper and reuse it everywhere.",
         "example": '''
def _ordered(items, key):
    pool = list(items)
    out = []
    while pool:
        best = pool[0]
        for item in pool:
            if key(item) < key(best):
                best = item
        out.append(best)
        pool.remove(best)
    return out


def by_motive(suspects):
    return [s["name"] for s in _ordered(suspects, lambda s: -s["motive"])]


def top_n(suspects, n):
    return [s["name"] for s in _ordered(suspects, lambda s: -s["seen"])][:n]


def alphabetical(names):
    return _ordered(names, str.lower)


def ranked(suspects):
    return [s["name"] for s in _ordered(suspects, lambda s: (-s["motive"], s["name"]))]


def most_suspicious(suspects):
    no_alibi = [s for s in suspects if not s["alibi"]]
    if not no_alibi:
        return None
    return max(no_alibi, key=lambda s: s["motive"])["name"]
'''},
    ],
    "review": [
        {"q": "What does the key= argument in sorted() do?",
         "a": "It is a function applied to each item to decide its sort value. The items themselves are not changed."},
        {"q": "How do you sort by one field descending and break ties by another ascending?",
         "a": "Use a tuple key with a minus sign on the numeric field: key=lambda s: (-s['score'], s['name'])."},
        {"q": "Why does sorted(['b', 'A', 'c']) put 'A' first, and how do you sort ignoring case?",
         "a": "Uppercase letters have smaller character codes. Use key=str.lower."},
        {"q": "What is a lambda?",
         "a": "A tiny unnamed function written inline: lambda x: x * 2 is the same as a def that returns x * 2."},
    ],
}

LESSON = """
LESSON 12 - Sorting with a key
==============================

sorted() on its own sorts by the items themselves. Real data is usually a list
of RECORDS (dicts), and you want to sort by one field of each record. That is
what key= is for.

    suspects = [{"name": "rao", "motive": 7},
                {"name": "mia", "motive": 9}]

    sorted(suspects, key=lambda s: s["motive"])                # lowest first
    sorted(suspects, key=lambda s: s["motive"], reverse=True)  # highest first

Read the key as: "for each suspect s, sort by s['motive']". The key is only
used to compare. The records come back whole and unchanged.

lambda: a function too small to name
------------------------------------
    lambda s: s["motive"]

is exactly the same as

    def motive_of(s):
        return s["motive"]

Use lambda for tiny throwaway keys. If it gets longer than one simple
expression, give it a proper name with def.

The case-sensitivity surprise
-----------------------------
    sorted(["mia", "Rao", "kim"])      ->  ['Rao', 'kim', 'mia']

Capitals sort before lower case (character codes). Sort the way humans expect:

    sorted(names, key=str.lower)       ->  ['kim', 'mia', 'Rao']

Breaking ties: a tuple key
--------------------------
Two suspects with motive 9? Decide the order explicitly with a TUPLE key.
Tuples compare element by element, like alphabetical order compares letter by
letter:

    key=lambda s: (-s["motive"], s["name"])

The minus sign flips motive to highest-first, while name stays A to Z. Ties are
then broken alphabetically. Leaving ties to chance is how reports end up
different every time someone runs them.

Stability
---------
Python's sort is STABLE: items with equal keys keep their original order. That
gives a second way to multi-sort: sort by the tie-breaker first, then by the
main key.

max and min take a key too
--------------------------
    max(suspects, key=lambda s: s["motive"])    ->  the WHOLE record with top motive
    max(suspects, key=lambda s: s["motive"])["name"]    ->  just the name

This exact idea becomes df.sort_values(["motive", "name"], ascending=[False, True])
in pandas, and ORDER BY motive DESC, name ASC in SQL.

YOUR CASE
---------
Each suspect is a dict with name, motive, alibi (True/False) and seen.

    by_motive(suspects)        -> names, highest motive first
    top_n(suspects, n)         -> names of the n most-seen suspects
    alphabetical(names)        -> names sorted A to Z, IGNORING case
    ranked(suspects)           -> names by motive (highest first), ties broken A to Z
    most_suspicious(suspects)  -> name of the highest-motive suspect with NO alibi,
                                  or None if everyone has an alibi
"""

SOLUTION = '''def by_motive(suspects):
    ordered = sorted(suspects, key=lambda s: s["motive"], reverse=True)
    return [s["name"] for s in ordered]


def top_n(suspects, n):
    ordered = sorted(suspects, key=lambda s: s["seen"], reverse=True)
    return [s["name"] for s in ordered[:n]]


def alphabetical(names):
    return sorted(names, key=str.lower)


def ranked(suspects):
    ordered = sorted(suspects, key=lambda s: (-s["motive"], s["name"]))
    return [s["name"] for s in ordered]


def most_suspicious(suspects):
    no_alibi = [s for s in suspects if not s["alibi"]]
    if not no_alibi:
        return None
    return max(no_alibi, key=lambda s: s["motive"])["name"]
'''

BOARD = [
    {"name": "rao", "motive": 7, "alibi": False, "seen": 3},
    {"name": "mia", "motive": 9, "alibi": True, "seen": 5},
    {"name": "kim", "motive": 4, "alibi": False, "seen": 8},
    {"name": "lee", "motive": 6, "alibi": False, "seen": 1},
]

TIES = [
    {"name": "rao", "motive": 7},
    {"name": "mia", "motive": 9},
    {"name": "lee", "motive": 9},
    {"name": "kim", "motive": 7},
]


def check(m, t):
    by_motive = t.has(m, "by_motive")
    top_n = t.has(m, "top_n")
    alpha = t.has(m, "alphabetical")
    ranked = t.has(m, "ranked")
    most = t.has(m, "most_suspicious")

    board = [dict(s) for s in BOARD]
    t.eq("by_motive", by_motive(board), ["mia", "rao", "lee", "kim"],
         "Highest motive first: reverse=True.")
    t.eq("by_motive must not reorder the board", [s["name"] for s in board],
         ["rao", "mia", "kim", "lee"], "Use sorted(), which makes a new list.")

    t.eq("top_n 2", top_n(board, 2), ["kim", "mia"], "Most seen first, then take n.")
    t.eq("top_n 1", top_n(board, 1), ["kim"], "Just the top one.")
    t.eq("top_n more than exist", top_n(board, 10), ["kim", "mia", "rao", "lee"],
         "Asking for more than exist just returns everyone.")

    t.eq("alphabetical", alpha(["mia", "Rao", "kim", "Lee"]), ["kim", "Lee", "mia", "Rao"],
         "Ignore case: key=str.lower.")

    t.eq("ranked with ties", ranked([dict(s) for s in TIES]), ["lee", "mia", "kim", "rao"],
         "Motive high to low, and equal motives broken A to Z. Try a tuple key.")

    t.eq("most_suspicious", most(board), "rao",
         "mia has the top motive but HAS an alibi. Filter first, then take the max.")
    everyone_covered = [{"name": "a", "motive": 5, "alibi": True, "seen": 1}]
    t.eq("most_suspicious when all have alibis", most(everyone_covered), None,
         "Return None when nobody is left after filtering.")
