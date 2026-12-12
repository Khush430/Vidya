META = {
    "title": "The Evidence Bags",
    "chapter": 2,
    "kind": "case",
    "concepts": ["lists", "indexing", "slicing", "sorting", "mutation"],
    "story": (
        "Forensics hands you a row of numbered evidence bags. You need the first "
        "one, the newest one, everything in between, and a tidy sorted copy for "
        "the file. Crucially, the original row must not be disturbed: a defence "
        "lawyer will ask."
    ),
    "predict": {
        "code": 'bags = ["a", "b", "c"]\nbags.append("d")\nprint(bags[-2])',
        "answer": "c",
        "explain": (
            "append adds to the END, so the list becomes a, b, c, d. Then [-1] "
            "would be the last item, d, so [-2] is the one before it: c. Negative "
            "positions count backwards from the end."
        ),
    },
    "hints": [
        "bag[0] is the first, bag[-1] is the last. A slice bag[1:-1] means "
        "'from position 1 up to but not including the last'.",
        "sorted(bag) gives you a NEW sorted list and leaves the original alone. "
        "bag.sort() rearranges the original in place and returns None.",
    ],
    "variants": [
        {"id": "no_negative", "label": "Find the last item using len() instead of [-1]",
         "require": ["len("], "forbid": ["[-1]"], "bonus": 10,
         "hint": "The last position is len(bag) - 1. This is what [-1] does underneath.",
         "example": '''
def first_bag(bags):
    return bags[0]


def last_bag(bags):
    return bags[len(bags) - 1]


def middle_bags(bags):
    return bags[1:len(bags) - 1]


def tidy_copy(bags):
    return sorted(bags)
'''},
        {"id": "copy_sort", "label": "Produce the sorted copy with .sort() on a copy",
         "require": [".sort()"], "forbid": ["sorted("], "bonus": 15,
         "hint": "copy = list(bag) or bag[:], then copy.sort(), then return copy.",
         "example": '''
def first_bag(bags):
    return bags[0]


def last_bag(bags):
    return bags[-1]


def middle_bags(bags):
    return bags[1:-1]


def tidy_copy(bags):
    copy = list(bags)
    copy.sort()
    return copy
'''},
    ],
    "review": [
        {"q": "What is the difference between sorted(x) and x.sort()?",
         "a": "sorted(x) returns a new sorted list and leaves x alone. x.sort() rearranges x itself and returns None."},
        {"q": "What does bags[1:-1] give you?",
         "a": "Everything from position 1 up to but not including the last item."},
        {"q": "Why is it dangerous for a function to modify the list it was given?",
         "a": "The caller's data changes behind their back, which causes bugs far from the real cause."},
    ],
}

LESSON = """
LESSON 6 - Lists: a numbered row of things
==========================================

Real life: a shelf of evidence bags, left to right, each with a position.

    bags = ["knife", "glove", "receipt"]
              0        1          2

Reaching in
-----------
    bags[0]      ->  "knife"      the first
    bags[2]      ->  "receipt"    the third
    bags[-1]     ->  "receipt"    the last, counting backwards
    bags[-2]     ->  "glove"      second from the end
    len(bags)    ->  3            how many
    bags[3]      ->  IndexError   there is no fourth

Slicing: taking a stretch of the shelf
--------------------------------------
    bags[1:3]    ->  ["glove", "receipt"]    from 1, STOP BEFORE 3
    bags[:2]     ->  ["knife", "glove"]      from the start
    bags[1:]     ->  ["glove", "receipt"]    to the end
    bags[1:-1]   ->  ["glove"]               middle, no first, no last
    bags[:]      ->  a full COPY of the list

The stop position is never included. That one rule explains most slicing
confusion.

Changing a list
---------------
    bags.append("note")     add to the end
    bags.insert(0, "hair")  add at a position
    bags.remove("glove")    remove by value
    bags.pop()              remove and return the last

The trap that catches everyone
------------------------------
    sorted(bags)    returns a NEW sorted list. bags is untouched.
    bags.sort()     rearranges bags itself and returns None.

    tidy = bags.sort()      # tidy is None! Classic bug.

A function that quietly reorders the caller's list is a bad function. The
caller handed you their data to read, not to rearrange. When in doubt, copy
first: work on list(bags) or bags[:].

This idea comes back hard in pandas, where a function changing your DataFrame
behind your back is a whole category of real-world bug.

YOUR CASE
---------
Write four functions in mission.py:

    first_bag(bags)    -> the first item
    last_bag(bags)     -> the last item
    middle_bags(bags)  -> everything except the first and the last
    tidy_copy(bags)    -> a sorted COPY, with the original left untouched
"""

SOLUTION = '''def first_bag(bags):
    return bags[0]


def last_bag(bags):
    return bags[-1]


def middle_bags(bags):
    return bags[1:-1]


def tidy_copy(bags):
    return sorted(bags)
'''


def check(m, t):
    first = t.has(m, "first_bag")
    last = t.has(m, "last_bag")
    middle = t.has(m, "middle_bags")
    tidy = t.has(m, "tidy_copy")
    row = ["knife", "glove", "receipt", "note"]
    t.eq("first_bag", first(row), "knife", "Position 0 is the first.")
    t.eq("last_bag", last(row), "note", "Use [-1], or len(bags) - 1.")
    t.eq("middle_bags", middle(row), ["glove", "receipt"],
         "Drop the first and the last: bags[1:-1].")
    t.eq("middle_bags on 2 items", middle(["a", "b"]), [],
         "With only two items there is no middle.")
    t.eq("last_bag on 1 item", last(["only"]), "only", "One item is both first and last.")

    original = ["c", "a", "b"]
    t.eq("tidy_copy", tidy(original), ["a", "b", "c"], "Sort it ascending.")
    t.eq("tidy_copy must not disturb the original", original, ["c", "a", "b"],
         "Use sorted(bags), or sort a copy. A defence lawyer would notice.")
