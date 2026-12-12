META = {
    "title": "The Suspect Files",
    "chapter": 2,
    "kind": "case",
    "concepts": ["dictionaries", "key lookup", "counting", "grouping"],
    "story": (
        "The agency keeps a card for every suspect: name on the front, details on "
        "the back. You need instant lookup by name, a safe answer when the card is "
        "missing, and a tally of how many sightings each person has. That tally is "
        "the single most common operation in all of data work."
    ),
    "predict": {
        "code": 'ages = {"rao": 40}\nprint(ages.get("mia", 0))',
        "answer": "0",
        "explain": (
            'There is no "mia" key. ages["mia"] would crash with a KeyError, but '
            ".get() lets you supply a fallback, so you get 0 instead. Use .get "
            "whenever a missing key is normal rather than exceptional."
        ),
    },
    "hints": [
        'records.get(name, "unknown") returns the value if the key exists and '
        '"unknown" if it does not, instead of crashing.',
        "To count: make an empty dict, loop the items, and for each one do "
        "counts[item] = counts.get(item, 0) + 1. Read that line slowly: "
        "'whatever it was before, or 0 if new, plus one'.",
    ],
    "variants": [
        {"id": "setdefault", "label": "Count using setdefault() instead of .get()",
         "require": ["setdefault"], "forbid": ["Counter"], "bonus": 10,
         "hint": "counts.setdefault(item, 0); counts[item] += 1",
         "example": '''
def look_up(records, name):
    return records.get(name, "unknown")


def tally(items):
    counts = {}
    for item in items:
        counts.setdefault(item, 0)
        counts[item] += 1
    return counts


def most_seen(counts):
    return max(counts, key=counts.get)
'''},
        {"id": "counter", "label": "Count using collections.Counter",
         "require": ["Counter"], "bonus": 15,
         "hint": "from collections import Counter, then dict(Counter(items)). "
                 "Now you know exactly what it does for you.",
         "example": '''
from collections import Counter


def look_up(records, name):
    return records.get(name, "unknown")


def tally(items):
    return dict(Counter(items))


def most_seen(counts):
    return max(counts, key=counts.get)
'''},
        {"id": "membership", "label": "Count with an explicit `if key in counts` check",
         "require": ["in counts"], "forbid": ["setdefault", "Counter"],
         "bonus": 10,
         "hint": "if item in counts: counts[item] += 1 else: counts[item] = 1",
         "example": '''
def look_up(records, name):
    return records.get(name, "unknown")


def tally(items):
    counts = {}
    for item in items:
        if item in counts:
            counts[item] += 1
        else:
            counts[item] = 1
    return counts


def most_seen(counts):
    return max(counts, key=counts.get)
'''},
    ],
    "review": [
        {"q": "When should you use .get(key, default) instead of dict[key]?",
         "a": "When a missing key is a normal situation. dict[key] raises KeyError; .get returns the fallback."},
        {"q": "Write the one-line pattern for counting occurrences in a dictionary.",
         "a": "counts[item] = counts.get(item, 0) + 1"},
        {"q": "What can a dictionary key be, and what can it not be?",
         "a": "Anything unchangeable: text, numbers, tuples. It cannot be a list, because lists can change."},
    ],
}

LESSON = """
LESSON 7 - Dictionaries: look it up by name, not by position
============================================================

A list asks "what is in position 2?". A dictionary asks "what is filed under
'Rao'?". Real life: a phone book, or a filing cabinet with named folders.

    ages = {"rao": 40, "mia": 32}
            key      value

    ages["rao"]        ->  40
    ages["kim"]        ->  KeyError. There is no such card.
    ages.get("kim")         ->  None       no crash
    ages.get("kim", 0)      ->  0          your own fallback

Changing it
-----------
    ages["kim"] = 25        add or overwrite
    del ages["mia"]         remove
    "rao" in ages           ->  True       (checks KEYS, not values)
    len(ages)               ->  how many cards

Walking through it
------------------
    for name in ages:                 keys
    for age in ages.values():         values
    for name, age in ages.items():    both at once

THE counting pattern
--------------------
This appears in every data job you will ever have: how many of each?

    items  = ["knife", "glove", "knife"]
    counts = {}
    for item in items:
        counts[item] = counts.get(item, 0) + 1

    counts  ->  {"knife": 2, "glove": 1}

Read the key line out loud: "whatever this item's count was before, or zero if
I have never seen it, plus one." That is all a group-by is. When you reach
pandas and write df.groupby(...).count(), this is what is happening inside.

Finding the biggest
-------------------
    max(counts, key=counts.get)    ->  the key with the largest value

Keys must be unchangeable: text, numbers or tuples. A list cannot be a key,
because it could change underneath Python and break the filing system.

YOUR CASE
---------
Write three functions in mission.py:

    look_up(records, name)   -> the record, or "unknown" if there is no such key
    tally(items)             -> a dict of how many times each item appears
    most_seen(counts)        -> the key with the highest count
"""

SOLUTION = '''def look_up(records, name):
    return records.get(name, "unknown")


def tally(items):
    counts = {}
    for item in items:
        counts[item] = counts.get(item, 0) + 1
    return counts


def most_seen(counts):
    return max(counts, key=counts.get)
'''


def check(m, t):
    look = t.has(m, "look_up")
    tally = t.has(m, "tally")
    most = t.has(m, "most_seen")

    files = {"rao": "shopkeeper", "mia": "inspector"}
    t.eq("look_up existing key", look(files, "rao"), "shopkeeper", "Use .get(name, ...)")
    t.eq("look_up missing key", look(files, "kim"), "unknown",
         "A missing card must not crash. Give .get a fallback.")
    t.eq("look_up must not crash", look({}, "anyone"), "unknown",
         "Empty records should still answer 'unknown'.")

    t.eq("tally", tally(["knife", "glove", "knife"]),
         {"knife": 2, "glove": 1}, "counts[item] = counts.get(item, 0) + 1")
    t.eq("tally on empty", tally([]), {}, "Nothing in, empty dict out.")
    t.eq("tally single", tally(["a"]), {"a": 1}, "One sighting counts as 1.")
    t.eq("tally all same", tally(["x", "x", "x"]), {"x": 3}, "Three of the same.")

    t.eq("most_seen", most({"knife": 2, "glove": 5, "note": 1}), "glove",
         "Return the KEY with the biggest value, not the value.")
    t.eq("most_seen single", most({"only": 1}), "only", "One key wins by default.")
