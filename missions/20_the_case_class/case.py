META = {
    "title": "The Case Class",
    "chapter": 5,
    "kind": "case",
    "concepts": ["classes", "__init__", "self", "attributes", "methods", "instance state"],
    "story": (
        "Every case so far was a loose bundle of variables passed around between "
        "functions. The agency wants a standard case folder: every case carries its "
        "own id, title, district, status and evidence, and knows how to summarise "
        "itself. In Python, that standard folder is a class."
    ),
    "predict": {
        "code": 'class Box:\n    def __init__(self, label):\n        self.label = label\n\na = Box("knife")\nb = Box("glove")\nprint(a.label, b.label)',
        "answer": "knife glove",
        "explain": (
            "Box is the blueprint. a and b are two separate objects built from it, and "
            "each has its OWN label stored on self. Changing one never touches the other. "
            "That independence is the whole point of objects."
        ),
    },
    "hints": [
        "def __init__(self, case_id, title, district): then store each one with "
        "self.case_id = case_id and so on. Also set self.status = \"open\" and "
        "self.evidence = [] INSIDE __init__.",
        "Methods take self first: def add_evidence(self, item, value): "
        "self.evidence.append((item, value)). close() checks self.status and raises "
        'ValueError if it is already "closed".',
    ],
    "variants": [
        {"id": "dataclass", "label": "Rebuild Case as a @dataclass",
         "require": ["@dataclass", "default_factory"], "bonus": 15,
         "hint": "from dataclasses import dataclass, field. Declare the fields, and use "
                 "evidence: list = field(default_factory=list) so every case gets its "
                 "own list. The dataclass writes __init__ for you.",
         "example": '''
from dataclasses import dataclass, field


@dataclass
class Case:
    case_id: str
    title: str
    district: str
    status: str = "open"
    evidence: list = field(default_factory=list)

    def add_evidence(self, item, value):
        self.evidence.append((item, value))

    def total_value(self):
        total = 0
        for _item, value in self.evidence:
            total += value
        return total

    def close(self):
        if self.status == "closed":
            raise ValueError("case already closed")
        self.status = "closed"

    def summary(self):
        return (f"{self.case_id} {self.title} [{self.status}] "
                f"{len(self.evidence)} items, value {self.total_value()}")
'''},
        {"id": "builtin_sum", "label": "Compute total_value in one line with sum()",
         "require": ["sum("], "bonus": 10,
         "hint": "sum(value for _item, value in self.evidence). The underscore is a "
                 "convention meaning 'I do not need this part'.",
         "example": '''
class Case:
    def __init__(self, case_id, title, district):
        self.case_id = case_id
        self.title = title
        self.district = district
        self.status = "open"
        self.evidence = []

    def add_evidence(self, item, value):
        self.evidence.append((item, value))

    def total_value(self):
        return sum(value for _item, value in self.evidence)

    def close(self):
        if self.status == "closed":
            raise ValueError("case already closed")
        self.status = "closed"

    def summary(self):
        return (f"{self.case_id} {self.title} [{self.status}] "
                f"{len(self.evidence)} items, value {self.total_value()}")
'''},
    ],
    "review": [
        {"q": "What is the difference between a class and an object?",
         "a": "A class is the blueprint. An object (instance) is one thing built from it, with its own data."},
        {"q": "What is self?",
         "a": "The particular object a method is working on. self.title means 'this case's title'."},
        {"q": "Why must self.evidence = [] go inside __init__ rather than at class level?",
         "a": "At class level one list is SHARED by every object. Inside __init__ each object gets its own."},
    ],
}

LESSON = """
LESSON 20 - Classes: a blueprint for things
===========================================

Real life: an architect's blueprint for a house. The blueprint is not a house.
You build many houses from it, and each house has its own furniture.

    class   = the blueprint
    object  = one house built from it  (also called an INSTANCE)

    class Case:
        def __init__(self, case_id, title):
            self.case_id = case_id
            self.title = title

    a = Case("C-1", "Shop robbery")     # build one
    b = Case("C-2", "Bank fraud")       # build another

    a.title    ->  "Shop robbery"
    b.title    ->  "Bank fraud"         each object has its own data

What is self?
-------------
self is "this particular object". When you write a.title, Python finds the
title stored on a. Inside the class you do not know which object you are, so
you write self.title, meaning "my own title".

__init__ runs automatically the moment you build an object. Its job is to set
up the object's starting data. (Two underscores each side: say "dunder init".)

Methods: functions that belong to an object
-------------------------------------------
    class Case:
        def __init__(self, case_id, title):
            self.case_id = case_id
            self.title = title
            self.evidence = []

        def add_evidence(self, item):
            self.evidence.append(item)

    a.add_evidence("knife")      # Python passes a as self for you

The data and the actions that belong to it now live together. You can no
longer accidentally hand the wrong evidence list to the wrong function.

THE TRAP: class attributes are shared
-------------------------------------
    class Case:
        evidence = []                  # WRONG: written at class level

Anything assigned at class level, outside a method, belongs to the BLUEPRINT,
so every object shares that ONE list. Add evidence to case A and it appears in
case B as well. It is the same bug as the mutable default from Case 11, in a
new costume. Per-object data always goes on self, inside __init__.

Why this matters for data science
---------------------------------
A pandas DataFrame is an object. df.shape is an attribute, df.head() is a
method, and df.groupby() is a method that returns another object. Once classes
make sense, library documentation stops looking like magic.

YOUR CASE
---------
Build a Case class:

    Case(case_id, title, district)    store all three; status starts as "open";
                                      evidence starts as an empty list
    .add_evidence(item, value)        store the pair (item, value)
    .total_value()                    the sum of every evidence value
    .close()                          set status to "closed"; if it is ALREADY
                                      closed, raise ValueError
    .summary()                        "C-1 Shop robbery [open] 2 items, value 170.5"
"""

SOLUTION = '''class Case:
    def __init__(self, case_id, title, district):
        self.case_id = case_id
        self.title = title
        self.district = district
        self.status = "open"
        self.evidence = []

    def add_evidence(self, item, value):
        self.evidence.append((item, value))

    def total_value(self):
        total = 0
        for _item, value in self.evidence:
            total += value
        return total

    def close(self):
        if self.status == "closed":
            raise ValueError("case already closed")
        self.status = "closed"

    def summary(self):
        return (f"{self.case_id} {self.title} [{self.status}] "
                f"{len(self.evidence)} items, value {self.total_value()}")
'''


def check(m, t):
    Case = t.has(m, "Case", "Keep the line: class Case:")
    c = Case("C-1", "Shop robbery", "north")
    t.eq("case_id", getattr(c, "case_id", None), "C-1", "In __init__: self.case_id = case_id")
    t.eq("title", getattr(c, "title", None), "Shop robbery", "self.title = title")
    t.eq("district", getattr(c, "district", None), "north", "self.district = district")
    t.eq("a new case starts open", getattr(c, "status", None), "open", 'self.status = "open"')
    t.eq("a new case has no evidence", getattr(c, "evidence", None), [],
         "self.evidence = [] inside __init__")

    c.add_evidence("knife", 20)
    c.add_evidence("cash", 150.5)
    t.eq("evidence after two adds", c.evidence, [("knife", 20), ("cash", 150.5)],
         "Store each piece as an (item, value) tuple.")
    t.eq("total_value", c.total_value(), 170.5, "Add up the value of every piece.")

    other = Case("C-2", "Fraud", "south")
    t.eq("each case must have its OWN evidence list", other.evidence, [],
         "evidence is being SHARED between cases. Create it inside __init__ "
         "with self.evidence = [], not at class level.")
    t.eq("an empty case is worth 0", other.total_value(), 0, "No evidence, no value.")

    t.eq("summary", c.summary(), "C-1 Shop robbery [open] 2 items, value 170.5",
         'Format: "<id> <title> [<status>] <n> items, value <total>"')

    c.close()
    t.eq("close", c.status, "closed", 'close() sets status to "closed".')
    t.raises("closing an already-closed case", c.close, ValueError,
             "Closing twice is a mistake: raise ValueError.")
    t.eq("summary after closing", c.summary(), "C-1 Shop robbery [closed] 2 items, value 170.5",
         "The summary should reflect the new status.")
    t.eq("closing one case must not close another", other.status, "open",
         "status lives on self, so each case has its own.")
