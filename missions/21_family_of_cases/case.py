META = {
    "title": "A Family of Cases",
    "chapter": 5,
    "kind": "case",
    "concepts": ["inheritance", "super()", "overriding", "polymorphism",
                 "__repr__", "__eq__", "__hash__", "__lt__"],
    "story": (
        "Not every case is the same. A big fraud needs a forensic accountant. A missing "
        "person needs everyone, now. But all cases share the basics: an id and a title. "
        "Build one family of classes, then a triage desk that sorts any mix of cases by "
        "urgency without ever asking what kind each one is."
    ),
    "predict": {
        "code": 'class Animal:\n    def sound(self):\n        return "..."\n\nclass Dog(Animal):\n    def sound(self):\n        return "woof"\n\nclass Fish(Animal):\n    pass\n\nprint(Dog().sound(), Fish().sound())',
        "answer": "woof ...",
        "explain": (
            "Dog OVERRIDES sound() with its own version. Fish defines nothing, so Python "
            "looks up the family tree, finds Animal.sound(), and uses that. Child classes "
            "inherit everything and replace only what they need to."
        ),
    },
    "hints": [
        "class FraudCase(Case): and in its __init__ call super().__init__(case_id, title) "
        "before storing self.amount. MissingPerson needs no __init__ at all: it inherits "
        "Case's. It only overrides priority().",
        "__repr__: f\"{type(self).__name__}({self.case_id!r}, {self.title!r})\". __eq__: "
        "return NotImplemented if other is not a Case, else compare case_ids. "
        "__hash__: return hash(self.case_id). triage: sort with key=lambda c: (-c.priority(), c.case_id).",
    ],
    "variants": [
        {"id": "class_attribute", "label": "Store priority as a class attribute PRIORITY",
         "require": ["PRIORITY"], "bonus": 15,
         "hint": "Case.PRIORITY = 1 and priority() returns self.PRIORITY. Then MissingPerson "
                 "only needs PRIORITY = 5: no method at all. A class attribute is shared on "
                 "purpose, which is exactly when sharing is right.",
         "example": '''
class Case:
    PRIORITY = 1

    def __init__(self, case_id, title):
        self.case_id = case_id
        self.title = title

    def priority(self):
        return self.PRIORITY

    def __repr__(self):
        return f"{type(self).__name__}({self.case_id!r}, {self.title!r})"

    def __eq__(self, other):
        if not isinstance(other, Case):
            return NotImplemented
        return self.case_id == other.case_id

    def __hash__(self):
        return hash(self.case_id)

    def __lt__(self, other):
        return self.case_id < other.case_id


class FraudCase(Case):
    def __init__(self, case_id, title, amount):
        super().__init__(case_id, title)
        self.amount = amount

    def priority(self):
        return 3 if self.amount > 10000 else 2

    def __repr__(self):
        return f"FraudCase({self.case_id!r}, {self.title!r}, {self.amount!r})"


class MissingPerson(Case):
    PRIORITY = 5


def triage(cases):
    ordered = sorted(cases, key=lambda c: (-c.priority(), c.case_id))
    return [c.case_id for c in ordered]
'''},
        {"id": "total_ordering", "label": "Add @functools.total_ordering for the full set of comparisons",
         "require": ["total_ordering"], "bonus": 10,
         "hint": "With __eq__ and __lt__ defined, @total_ordering fills in <=, > and >= "
                 "for you. Put it on the line above class Case:",
         "example": '''
from functools import total_ordering


@total_ordering
class Case:
    def __init__(self, case_id, title):
        self.case_id = case_id
        self.title = title

    def priority(self):
        return 1

    def __repr__(self):
        return f"{type(self).__name__}({self.case_id!r}, {self.title!r})"

    def __eq__(self, other):
        if not isinstance(other, Case):
            return NotImplemented
        return self.case_id == other.case_id

    def __hash__(self):
        return hash(self.case_id)

    def __lt__(self, other):
        return self.case_id < other.case_id


class FraudCase(Case):
    def __init__(self, case_id, title, amount):
        super().__init__(case_id, title)
        self.amount = amount

    def priority(self):
        return 3 if self.amount > 10000 else 2

    def __repr__(self):
        return f"FraudCase({self.case_id!r}, {self.title!r}, {self.amount!r})"


class MissingPerson(Case):
    def priority(self):
        return 5


def triage(cases):
    ordered = sorted(cases, key=lambda c: (-c.priority(), c.case_id))
    return [c.case_id for c in ordered]
'''},
    ],
    "review": [
        {"q": "What does super().__init__(...) do in a child class?",
         "a": "It runs the parent class's __init__, so the child gets all the parent's setup before adding its own."},
        {"q": "What is polymorphism, in one sentence?",
         "a": "Different classes answer the same method call in their own way, so code can call c.priority() without knowing what kind of case c is."},
        {"q": "If you define __eq__, why should you also define __hash__?",
         "a": "Defining __eq__ removes the default hash, so objects can no longer go in sets or be dict keys. Equal objects must hash the same."},
        {"q": "What is the difference between __repr__ and __str__?",
         "a": "__repr__ is the unambiguous developer view, ideally code that would rebuild the object. __str__ is the friendly display. If __str__ is missing, Python uses __repr__."},
    ],
}

LESSON = """
LESSON 21 - Inheritance and the magic methods
=============================================

Inheritance: "is a kind of"
---------------------------
A fraud case IS A case. A missing-person case IS A case. They share the basics
and differ in a few ways.

    class Case:
        def __init__(self, case_id, title):
            self.case_id = case_id
            self.title = title

        def priority(self):
            return 1

    class FraudCase(Case):                     # FraudCase inherits from Case
        def __init__(self, case_id, title, amount):
            super().__init__(case_id, title)   # run the parent's setup FIRST
            self.amount = amount               # then add what is new

        def priority(self):                    # OVERRIDE: replace the parent's version
            return 3 if self.amount > 10000 else 2

    class MissingPerson(Case):                 # no __init__: inherits Case's
        def priority(self):
            return 5

When you call a method, Python looks in the object's own class first, then walks
UP the family tree until it finds it.

Polymorphism: same question, different answers
----------------------------------------------
    for c in cases:
        c.priority()

The loop never asks "are you a fraud case?". It just asks every case for its
priority, and each class answers in its own way. Adding a new kind of case
later needs ZERO changes to the triage code. That is the real payoff.

A warning: inheritance is over-used. Use it only for a genuine "is a kind of"
relationship. When one thing just HAS another thing, use composition instead
(the Boss Case next, does exactly that).

Magic (dunder) methods: teaching Python about your objects
----------------------------------------------------------
    __repr__(self)      how the object PRINTS.   Case('C-1', 'Shop robbery')
    __eq__(self, other) what == means.           Same case_id means the same case
    __hash__(self)      lets objects go in sets and be dict keys
    __lt__(self, other) what < means, which lets sorted() work

__repr__ should look like the code that would rebuild the object. The !r inside
an f-string adds the quotes for you. Use type(self).__name__ instead of typing
"Case", so a MissingPerson prints as MissingPerson(...) automatically.

__eq__ should return NotImplemented when compared with something unrelated, so
Case(...) == "C-1" quietly gives False instead of crashing.

THE TRAP: defining __eq__ silently REMOVES the default __hash__, and the
objects can no longer go in a set. Equal objects must have equal hashes, so
hash the same thing you compare: hash(self.case_id). That is what lets a set
de-duplicate cases, and de-duplication is a daily data-cleaning job.

YOUR CASE
---------
    Case(case_id, title)          priority() returns 1
                                  __repr__  ->  Case('C-1', 'Shop robbery')
                                  __eq__ (same case_id), __hash__, __lt__ (by case_id)
    FraudCase(case_id, title, amount)
                                  a Case; priority() is 3 if amount > 10000, else 2
                                  __repr__  ->  FraudCase('C-4', 'Bank job', 50000)
    MissingPerson(case_id, title) a Case; priority() is 5
    triage(cases)                 case_ids, most urgent first; ties by case_id
"""

SOLUTION = '''class Case:
    def __init__(self, case_id, title):
        self.case_id = case_id
        self.title = title

    def priority(self):
        return 1

    def __repr__(self):
        return f"{type(self).__name__}({self.case_id!r}, {self.title!r})"

    def __eq__(self, other):
        if not isinstance(other, Case):
            return NotImplemented
        return self.case_id == other.case_id

    def __hash__(self):
        return hash(self.case_id)

    def __lt__(self, other):
        return self.case_id < other.case_id


class FraudCase(Case):
    def __init__(self, case_id, title, amount):
        super().__init__(case_id, title)
        self.amount = amount

    def priority(self):
        return 3 if self.amount > 10000 else 2

    def __repr__(self):
        return f"FraudCase({self.case_id!r}, {self.title!r}, {self.amount!r})"


class MissingPerson(Case):
    def priority(self):
        return 5


def triage(cases):
    ordered = sorted(cases, key=lambda c: (-c.priority(), c.case_id))
    return [c.case_id for c in ordered]
'''


def check(m, t):
    # Progressive: each class is tested as soon as it exists, so you get
    # feedback on Case before you have written FraudCase.
    Case = t.has(m, "Case")
    a = Case("C-1", "Shop robbery")
    t.eq("Case priority", a.priority(), 1, "A plain case has priority 1.")
    t.eq("Case repr", repr(a), "Case('C-1', 'Shop robbery')",
         "Use {self.case_id!r}: the !r adds the quotes.")
    t.eq("printing uses repr", str(a), "Case('C-1', 'Shop robbery')",
         "With no __str__, Python falls back to __repr__.")

    t.eq("same id means equal", Case("C-1", "x") == Case("C-1", "y"), True,
         "__eq__ compares case_id only.")
    t.eq("different ids are not equal", Case("C-1", "x") == Case("C-2", "x"), False,
         "Different case_id, different case.")
    t.eq("comparing a Case with text", Case("C-1", "x") == "C-1", False,
         "Return NotImplemented when other is not a Case; Python then says False.")
    t.eq("equal cases collapse in a set",
         len({Case("C-1", "a"), Case("C-1", "b"), Case("C-2", "c")}), 2,
         "Defining __eq__ removes the default hash. Add __hash__ returning hash(self.case_id).")
    t.eq("sorted() uses __lt__",
         [c.case_id for c in sorted([Case("C-3", "a"), Case("C-1", "b"), Case("C-2", "c")])],
         ["C-1", "C-2", "C-3"], "__lt__ compares case_id.")

    Fraud = t.has(m, "FraudCase", "Case is done. Next: write class FraudCase(Case):")
    f = Fraud("C-4", "Bank job", 50000)
    t.ok("FraudCase must inherit from Case", isinstance(f, Case), "class FraudCase(Case):")
    t.eq("FraudCase keeps its title", getattr(f, "title", None), "Bank job",
         "Call super().__init__(case_id, title) in FraudCase.__init__.")
    t.eq("FraudCase amount", getattr(f, "amount", None), 50000, "Store self.amount.")
    t.eq("large fraud priority", f.priority(), 3, "Over 10000 is priority 3.")
    t.eq("small fraud priority", Fraud("C-5", "Cheque", 500).priority(), 2, "Otherwise 2.")
    t.eq("boundary: exactly 10000", Fraud("C-6", "Edge", 10000).priority(), 2,
         "Strictly MORE than 10000 for priority 3.")
    t.eq("FraudCase repr", repr(f), "FraudCase('C-4', 'Bank job', 50000)",
         "FraudCase overrides __repr__ to include the amount.")

    Missing = t.has(m, "MissingPerson", "FraudCase is done. Next: class MissingPerson(Case):")
    mp = Missing("C-9", "Lost hiker")
    t.ok("MissingPerson must inherit from Case", isinstance(mp, Case), "class MissingPerson(Case):")
    t.eq("MissingPerson priority", mp.priority(), 5, "Missing people are priority 5.")
    t.eq("MissingPerson inherits __init__", getattr(mp, "title", None), "Lost hiker",
         "It needs no __init__ of its own.")
    t.eq("MissingPerson repr uses its own class name", repr(mp), "MissingPerson('C-9', 'Lost hiker')",
         "In Case.__repr__, use type(self).__name__ instead of the word Case.")

    triage = t.has(m, "triage")
    mixed = [Case("C-1", "a"), Fraud("C-2", "b", 50000), Missing("C-3", "c"),
             Fraud("C-4", "d", 10), Case("C-0", "e")]
    t.eq("triage", triage(mixed), ["C-3", "C-2", "C-4", "C-0", "C-1"],
         "Highest priority first; equal priority sorted by case_id.")
