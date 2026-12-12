META = {
    "title": "The Verdict",
    "chapter": 3,
    "kind": "case",
    "concepts": ["boolean logic", "and/or/not", "any", "all", "truthiness", "None"],
    "story": (
        "The case goes to review. Have all the alibis been checked? Was anyone "
        "armed? Who meets the legal test for a prime suspect? And the evidence "
        "spreadsheet is full of blanks that need cleaning, but careful: some of "
        "those blanks are not blanks at all."
    ),
    "predict": {
        "code": "values = [0, 5, None, 3]\nprint(len([v for v in values if v]))",
        "answer": "2",
        "explain": (
            "if v keeps only TRUTHY values. None is falsy, but so is 0. So both None "
            "AND the perfectly real 0 get dropped, leaving just 5 and 3. In data "
            "work, accidentally deleting zeros like this is a classic silent bug."
        ),
    },
    "hints": [
        'all(s["checked"] for s in suspects) is True only if every one is True. '
        "any(...) is True if at least one is. Both work on an empty list too: think "
        "about what each should say.",
        "For prime_suspect, use brackets around the or-part: "
        "motive >= 7 and not alibi and (near_scene or has_key). For drop_missing, "
        "test v is not None and v != \"\" instead of plain `if v`.",
    ],
    "variants": [
        {"id": "loops", "label": "Write all_checked and anyone_armed as loops with an early return",
         "require": ["return False", "return True"], "forbid": ["any(", "all("], "bonus": 10,
         "hint": "all(): return False the moment you find a failure, and True after the "
                 "loop. any(): return True the moment you find a hit. That early exit is "
                 "called short-circuiting.",
         "example": '''
def all_checked(suspects):
    for s in suspects:
        if not s["checked"]:
            return False
    return True


def anyone_armed(suspects):
    for s in suspects:
        if s["armed"]:
            return True
    return False


def prime_suspect(s):
    return s["motive"] >= 7 and not s["alibi"] and (s["near_scene"] or s["has_key"])


def drop_missing(values):
    return [v for v in values if v is not None and v != ""]
'''},
        {"id": "count_bools", "label": "Count the Trues with sum() instead of any/all",
         "require": ["sum("], "forbid": ["any(", "all("], "bonus": 15,
         "hint": "True counts as 1 and False as 0, so sum(s[\"armed\"] for s in suspects) "
                 "is HOW MANY are armed. pandas does the same: df[\"armed\"].sum().",
         "example": '''
def all_checked(suspects):
    return sum(s["checked"] for s in suspects) == len(suspects)


def anyone_armed(suspects):
    return sum(s["armed"] for s in suspects) > 0


def prime_suspect(s):
    return s["motive"] >= 7 and not s["alibi"] and (s["near_scene"] or s["has_key"])


def drop_missing(values):
    return [v for v in values if v is not None and v != ""]
'''},
    ],
    "review": [
        {"q": "Which values are 'falsy' in Python?",
         "a": "False, None, 0, 0.0, empty text '', and empty containers like [], {}, set()."},
        {"q": "Why is `if value:` dangerous when cleaning data?",
         "a": "It treats 0 and False as missing and drops real data. Use `value is not None` when you mean missing."},
        {"q": "How is `a and b or c` grouped, and why should you add brackets?",
         "a": "As (a and b) or c, because and binds tighter than or. Brackets make your intent explicit."},
        {"q": "What do all([]) and any([]) return?",
         "a": "all([]) is True (nothing failed) and any([]) is False (nothing succeeded)."},
    ],
}

LESSON = """
LESSON 13 - Logic, and the truthiness trap
==========================================

Combining conditions
--------------------
    and   both must be True
    or    at least one must be True
    not   flips True and False

    motive >= 7 and not alibi

PRECEDENCE: and binds tighter than or, like * binds tighter than +.

    a and b or c        means      (a and b) or c

That is almost never what people intend when they write a legal test like
"strong motive, no alibi, and (seen nearby or had a key)". Add the brackets.
They cost nothing and remove all doubt:

    motive >= 7 and not alibi and (near_scene or has_key)

any and all
-----------
    all(s["checked"] for s in suspects)    True only if EVERY one is True
    any(s["armed"] for s in suspects)      True if AT LEAST ONE is True

They stop early: all quits at the first False, any at the first True. That is
called short-circuiting. On an empty list, all() is True (nothing failed) and
any() is False (nothing succeeded).

Truthiness: everything can act as a True/False
-----------------------------------------------
These are FALSY, meaning they behave like False in an if:

    False   None   0   0.0   ""   []   {}   set()

Everything else is TRUTHY. That makes this convenient:

    if names:              # "if the list is not empty"

But it is a trap in data work. "Missing" and "zero" are completely different
facts: a sale of 0 items is real data, while None means we do not know.

    values = [0, 5, None, 3]
    [v for v in values if v]                  ->  [5, 3]      0 DELETED. Bug.
    [v for v in values if v is not None]      ->  [0, 5, 3]   correct

When you mean "missing", say missing: `is not None`. In pandas this exact
confusion appears as a dropped zero, a wrong average, and a wrong decision.
Precise checks beat clever ones.

Booleans are numbers
--------------------
    True + True + False     ->  2

So sum() over a list of booleans COUNTS the Trues. Remember this: it comes back
constantly as df["column"].sum() to count matches.

YOUR CASE
---------
Each suspect is a dict like:
    {"checked": True, "armed": False, "motive": 8, "alibi": False,
     "near_scene": True, "has_key": False}

    all_checked(suspects)   -> True if every suspect's alibi has been checked
    anyone_armed(suspects)  -> True if at least one suspect was armed
    prime_suspect(s)        -> True if motive is 7 or more, AND no alibi,
                               AND (seen near the scene OR had a key)
    drop_missing(values)    -> remove None and empty text "", but KEEP 0 and False
"""

SOLUTION = '''def all_checked(suspects):
    return all(s["checked"] for s in suspects)


def anyone_armed(suspects):
    return any(s["armed"] for s in suspects)


def prime_suspect(s):
    return s["motive"] >= 7 and not s["alibi"] and (s["near_scene"] or s["has_key"])


def drop_missing(values):
    return [v for v in values if v is not None and v != ""]
'''


def _s(motive, alibi, near, key):
    return {"motive": motive, "alibi": alibi, "near_scene": near, "has_key": key}


def check(m, t):
    allc = t.has(m, "all_checked")
    anya = t.has(m, "anyone_armed")
    prime = t.has(m, "prime_suspect")
    drop = t.has(m, "drop_missing")

    t.eq("all_checked all True", allc([{"checked": True}, {"checked": True}]), True,
         "Every one is checked.")
    t.eq("all_checked one False", allc([{"checked": True}, {"checked": False}]), False,
         "One unchecked alibi means not all are checked.")
    t.eq("all_checked empty", allc([]), True,
         "Nothing is unchecked in an empty list, so all() says True.")

    t.eq("anyone_armed none", anya([{"armed": False}, {"armed": False}]), False,
         "Nobody armed.")
    t.eq("anyone_armed one", anya([{"armed": False}, {"armed": True}]), True,
         "One is enough.")
    t.eq("anyone_armed empty", anya([]), False, "Nobody at all, so nobody armed.")

    t.eq("prime: near scene", prime(_s(8, False, True, False)), True,
         "Strong motive, no alibi, seen nearby.")
    t.eq("prime: had key", prime(_s(8, False, False, True)), True,
         "Strong motive, no alibi, had a key.")
    t.eq("prime: no opportunity", prime(_s(8, False, False, False)), False,
         "Needs near_scene OR has_key.")
    t.eq("prime: has alibi", prime(_s(9, True, True, True)), False,
         "An alibi clears them.")
    t.eq("prime: weak motive", prime(_s(6, False, True, True)), False,
         "Motive must be 7 or more.")
    t.eq("prime: boundary motive 7", prime(_s(7, False, True, False)), True,
         "7 counts: use >= 7.")
    t.eq("prime: alibi but has a key", prime(_s(2, True, False, True)), False,
         "Without brackets, `a and b or c` means `(a and b) or c`, so having a "
         "key alone makes them a suspect. Bracket the or-part.")
    t.ok("prime_suspect must return a real True/False",
         isinstance(prime(_s(8, False, True, False)), bool),
         "Return the comparison itself, which is already True or False.")

    t.eq("drop_missing", drop([0, None, "", "rao", False, 5]), [0, "rao", False, 5],
         "0 and False are REAL values, not missing. `if v` deletes them. "
         "Use `v is not None and v != \"\"`.")
    t.eq("drop_missing all missing", drop([None, "", None]), [], "Everything was missing.")
    t.eq("drop_missing nothing missing", drop([1, 2]), [1, 2], "Nothing to remove.")
