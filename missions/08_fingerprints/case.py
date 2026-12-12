META = {
    "title": "The Fingerprint Match",
    "chapter": 2,
    "kind": "case",
    "concepts": ["sets", "uniqueness", "intersection", "difference"],
    "story": (
        "Forensics lifted fingerprints at two crime scenes. The raw lists are "
        "full of duplicates because people touch things more than once. You need "
        "the distinct prints, the people present at BOTH scenes, and anyone who "
        "was only at the first. Sets were made for exactly this."
    ),
    "predict": {
        "code": 'a = {"rao", "mia", "kim"}\nb = {"mia", "kim", "lee"}\nprint(len(a & b))',
        "answer": "2",
        "explain": (
            "& is intersection: what is in BOTH sets. That is mia and kim, so the "
            "length is 2. You did not need a single loop. Sets answer membership "
            "questions directly."
        ),
    },
    "hints": [
        "set(prints) throws away duplicates. Wrap it in sorted() so the answer comes "
        "back as a tidy list in a predictable order.",
        "set(a) & set(b) is 'in both'. set(a) - set(b) is 'in a but not in b'. "
        "For any_overlap, ask whether the intersection is empty.",
    ],
    "variants": [
        {"id": "set_methods", "label": "Use .intersection() and .difference() instead of & and -",
         "require": [".intersection(", ".difference("], "forbid": ["&"], "bonus": 10,
         "hint": "set(a).intersection(b) reads like English, and accepts any list as b.",
         "example": '''
def unique_prints(prints):
    return sorted(set(prints))


def at_both_scenes(scene_a, scene_b):
    return sorted(set(scene_a).intersection(scene_b))


def only_at_first(scene_a, scene_b):
    return sorted(set(scene_a).difference(scene_b))


def any_overlap(scene_a, scene_b):
    return not set(scene_a).isdisjoint(scene_b)
'''},
        {"id": "no_sets", "label": "Solve the whole case WITHOUT sets, using lists and `not in`",
         "require": ["not in"], "forbid": ["set(", "{"], "bonus": 20,
         "hint": "Keep a list called seen; only append p if p not in seen. Then feel "
                 "how much more work it is. That is why sets exist.",
         "example": '''
def unique_prints(prints):
    seen = []
    for p in prints:
        if p not in seen:
            seen.append(p)
    return sorted(seen)


def at_both_scenes(scene_a, scene_b):
    out = []
    for p in scene_a:
        if p in scene_b and p not in out:
            out.append(p)
    return sorted(out)


def only_at_first(scene_a, scene_b):
    out = []
    for p in scene_a:
        if p not in scene_b and p not in out:
            out.append(p)
    return sorted(out)


def any_overlap(scene_a, scene_b):
    for p in scene_a:
        if p in scene_b:
            return True
    return False
'''},
    ],
    "review": [
        {"q": "What does a set do that a list does not?",
         "a": "It keeps only unique items and answers 'is x in here?' almost instantly, however big it is."},
        {"q": "What do a & b, a | b and a - b mean for sets?",
         "a": "& is in both, | is in either, - is in a but not in b."},
        {"q": "Why is 'x in some_set' much faster than 'x in some_list' for big data?",
         "a": "A list is checked item by item. A set jumps straight to where x would be, like an index in a book."},
    ],
}

LESSON = """
LESSON 8 - Sets: a bag that refuses duplicates
==============================================

Real life: the guest list at a door. Someone tries to come in twice, and the
bouncer just says "already in". Order does not matter, only who is present.

    prints = ["rao", "mia", "rao", "kim", "rao"]
    set(prints)        ->   {"rao", "mia", "kim"}      duplicates gone
    len(set(prints))   ->   3                          how many DISTINCT

"How many distinct customers / products / users?" is a question you will
answer hundreds of times. It is this one line.

Sets have no order, so they have no positions. some_set[0] is an error. When
you want a stable, predictable answer, convert back: sorted(some_set).

Set algebra: comparing two groups
---------------------------------
    a = {"rao", "mia", "kim"}
    b = {"mia", "kim", "lee"}

    a & b     ->  {"mia", "kim"}               in BOTH       (intersection)
    a | b     ->  {"rao", "mia", "kim", "lee"} in EITHER     (union)
    a - b     ->  {"rao"}                      in a, NOT b   (difference)
    b - a     ->  {"lee"}                      order matters for -

Picture two overlapping circles. & is the overlap. - is one circle with the
overlap bitten out.

Why sets are fast
-----------------
    "lee" in big_list      checks every item, one by one
    "lee" in big_set       jumps straight to the answer

With a million rows the difference is seconds against microseconds. When you
only care about "is it there?", a set is the right container.

This maps straight onto SQL in Chapter 7: INNER JOIN is roughly &, and
"rows in A with no match in B" is roughly -.

YOUR CASE
---------
Write four functions in mission.py. Return SORTED LISTS, not sets, so the
answer comes back in a predictable order:

    unique_prints(prints)              -> the distinct prints, sorted
    at_both_scenes(scene_a, scene_b)   -> prints at both scenes, sorted
    only_at_first(scene_a, scene_b)    -> prints at scene_a but not scene_b, sorted
    any_overlap(scene_a, scene_b)      -> True if anyone was at both, else False
"""

SOLUTION = '''def unique_prints(prints):
    return sorted(set(prints))


def at_both_scenes(scene_a, scene_b):
    return sorted(set(scene_a) & set(scene_b))


def only_at_first(scene_a, scene_b):
    return sorted(set(scene_a) - set(scene_b))


def any_overlap(scene_a, scene_b):
    return len(set(scene_a) & set(scene_b)) > 0
'''


def check(m, t):
    uniq = t.has(m, "unique_prints")
    both = t.has(m, "at_both_scenes")
    first = t.has(m, "only_at_first")
    overlap = t.has(m, "any_overlap")

    t.eq("unique_prints", uniq(["rao", "mia", "rao", "kim", "rao"]),
         ["kim", "mia", "rao"], "set() removes duplicates; sorted() gives a list.")
    t.eq("unique_prints on empty", uniq([]), [], "Nothing in, empty list out.")

    a = ["rao", "mia", "kim", "mia"]
    b = ["kim", "lee", "mia"]
    t.eq("at_both_scenes", both(a, b), ["kim", "mia"], "Intersection: in both.")
    t.eq("only_at_first", first(a, b), ["rao"], "In the first, not the second.")
    t.eq("only_at_first reversed", first(b, a), ["lee"], "Order matters for difference.")
    t.eq("at_both_scenes, no overlap", both(["x"], ["y"]), [], "Nobody in common.")

    t.eq("any_overlap true", overlap(a, b), True, "kim and mia were at both.")
    t.eq("any_overlap false", overlap(["x"], ["y"]), False, "Nobody in common.")
    t.eq("any_overlap empty", overlap([], ["y"]), False, "An empty scene overlaps nothing.")
