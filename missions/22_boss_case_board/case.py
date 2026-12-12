META = {
    "title": "BOSS CASE: The Case Board",
    "chapter": 5,
    "kind": "boss",
    "concepts": ["composition", "objects holding objects", "validation",
                 "invariants", "greedy algorithm", "system design"],
    "story": (
        "The whiteboard in the squad room has failed. Cases get assigned twice, "
        "detectives get buried under ten cases while others sit idle, and nobody knows "
        "the total value at stake per district. Build the system that replaces it: a "
        "Board that holds Cases and Detectives, refuses impossible assignments, and can "
        "spread the work fairly on its own."
    ),
    "predict": {
        "code": 'class Team:\n    def __init__(self):\n        self.members = []\n\nt = Team()\nnames = t.members\nnames.append("rao")\nprint(len(t.members))',
        "answer": "1",
        "explain": (
            "names = t.members does not copy the list. It gives the SAME list a second "
            "name, so appending through names changes t.members too. Objects that hold "
            "other objects share them by reference. Keep that in mind when a Board hands "
            "out its detectives."
        ),
    },
    "hints": [
        "Board.__init__ sets self.cases = {} and self.detectives = {} (dicts keyed by id "
        "and name). add_case raises ValueError if the id already exists, otherwise stores "
        "Case(case_id, district, value). assign() checks EVERYTHING first (unknown case, "
        "unknown detective, already assigned, detective full) and only then changes state.",
        "auto_assign: for each id in self.unassigned(), collect detectives where is_free() "
        "is True; if none, stop. Pick min(free, key=lambda d: (len(d.cases), d.name)) and "
        "call self.assign(case_id, d.name). Count how many you assigned.",
    ],
    "variants": [
        {"id": "dataclasses", "label": "Write Case and Detective as @dataclass",
         "require": ["@dataclass", "default_factory"], "bonus": 20,
         "hint": "detective: str | None = None and cases: list = field(default_factory=list). "
                 "Keep Board as a normal class: it has real behaviour.",
         "example": '''
from dataclasses import dataclass, field


@dataclass
class Case:
    case_id: str
    district: str
    value: float
    detective: str = None


@dataclass
class Detective:
    name: str
    capacity: int = 2
    cases: list = field(default_factory=list)

    def is_free(self):
        return len(self.cases) < self.capacity


class Board:
    def __init__(self):
        self.cases = {}
        self.detectives = {}

    def add_case(self, case_id, district, value):
        if case_id in self.cases:
            raise ValueError(f"case {case_id} already exists")
        self.cases[case_id] = Case(case_id, district, value)

    def add_detective(self, name, capacity=2):
        if name in self.detectives:
            raise ValueError(f"detective {name} already exists")
        self.detectives[name] = Detective(name, capacity)

    def assign(self, case_id, name):
        if case_id not in self.cases:
            raise ValueError(f"unknown case {case_id}")
        if name not in self.detectives:
            raise ValueError(f"unknown detective {name}")
        case = self.cases[case_id]
        det = self.detectives[name]
        if case.detective is not None:
            raise ValueError(f"{case_id} is already assigned to {case.detective}")
        if not det.is_free():
            raise ValueError(f"{name} is at capacity")
        case.detective = name
        det.cases.append(case_id)

    def unassigned(self):
        return sorted(cid for cid, c in self.cases.items() if c.detective is None)

    def workload(self):
        return {name: len(d.cases) for name, d in self.detectives.items()}

    def value_by_district(self):
        totals = {}
        for c in self.cases.values():
            totals[c.district] = totals.get(c.district, 0) + c.value
        return totals

    def auto_assign(self):
        count = 0
        for case_id in self.unassigned():
            free = [d for d in self.detectives.values() if d.is_free()]
            if not free:
                break
            best = min(free, key=lambda d: (len(d.cases), d.name))
            self.assign(case_id, best.name)
            count += 1
        return count
'''},
        {"id": "defaultdict", "label": "Build value_by_district with collections.defaultdict",
         "require": ["defaultdict"], "bonus": 10,
         "hint": "totals = defaultdict(float); totals[c.district] += c.value; return dict(totals).",
         "example": '''
from collections import defaultdict


class Case:
    def __init__(self, case_id, district, value):
        self.case_id = case_id
        self.district = district
        self.value = value
        self.detective = None


class Detective:
    def __init__(self, name, capacity=2):
        self.name = name
        self.capacity = capacity
        self.cases = []

    def is_free(self):
        return len(self.cases) < self.capacity


class Board:
    def __init__(self):
        self.cases = {}
        self.detectives = {}

    def add_case(self, case_id, district, value):
        if case_id in self.cases:
            raise ValueError(f"case {case_id} already exists")
        self.cases[case_id] = Case(case_id, district, value)

    def add_detective(self, name, capacity=2):
        if name in self.detectives:
            raise ValueError(f"detective {name} already exists")
        self.detectives[name] = Detective(name, capacity)

    def assign(self, case_id, name):
        if case_id not in self.cases:
            raise ValueError(f"unknown case {case_id}")
        if name not in self.detectives:
            raise ValueError(f"unknown detective {name}")
        case = self.cases[case_id]
        det = self.detectives[name]
        if case.detective is not None:
            raise ValueError(f"{case_id} is already assigned to {case.detective}")
        if not det.is_free():
            raise ValueError(f"{name} is at capacity")
        case.detective = name
        det.cases.append(case_id)

    def unassigned(self):
        return sorted(cid for cid, c in self.cases.items() if c.detective is None)

    def workload(self):
        return {name: len(d.cases) for name, d in self.detectives.items()}

    def value_by_district(self):
        totals = defaultdict(float)
        for c in self.cases.values():
            totals[c.district] += c.value
        return dict(totals)

    def auto_assign(self):
        count = 0
        for case_id in self.unassigned():
            free = [d for d in self.detectives.values() if d.is_free()]
            if not free:
                break
            best = min(free, key=lambda d: (len(d.cases), d.name))
            self.assign(case_id, best.name)
            count += 1
        return count
'''},
    ],
    "review": [
        {"q": "What is composition, and how is it different from inheritance?",
         "a": "Composition is an object HOLDING other objects (a Board has Cases). Inheritance is one class BEING a kind of another. Prefer composition unless it is genuinely 'is a kind of'."},
        {"q": "Why should assign() check every rule BEFORE changing anything?",
         "a": "If it changes state and then fails halfway, the board is left half-updated and inconsistent. Validate first, then act."},
        {"q": "What is a greedy algorithm?",
         "a": "One that makes the best-looking choice at each step (give the next case to the least-loaded detective) without planning ahead. Simple, fast, usually good enough."},
    ],
}

LESSON = """
BOSS CASE - The Case Board
==========================

This is system design in miniature: several kinds of object, rules that must
never be broken, and an algorithm that runs on top.

Composition: objects holding objects
------------------------------------
A Board is not a kind of Case. A Board HAS cases and HAS detectives:

    class Board:
        def __init__(self):
            self.cases = {}           # case_id -> Case
            self.detectives = {}      # name    -> Detective

Dicts keyed by id give instant lookup: self.cases["C-2"]. Real systems, and
real databases, are organised exactly like this.

Invariants: rules that must ALWAYS hold
---------------------------------------
    * A case is assigned to at most one detective.
    * A detective never holds more cases than their capacity.
    * Case ids and detective names are unique.

Every method that changes state must protect these. The pattern:

    def assign(self, case_id, name):
        # 1. VALIDATE everything. Raise if any rule would break.
        # 2. Only then, CHANGE the state.

Never change something and THEN discover the request was invalid. A half-done
update leaves the board inconsistent, which is worse than a clear error.
Databases call this an atomic operation: all of it happens, or none of it does.

Two-way bookkeeping
-------------------
When a case is assigned, BOTH sides must know: case.detective = name AND
detective.cases.append(case_id). If you update only one side they disagree,
and the board starts lying to you. Update both, in the same method.

A greedy algorithm: auto_assign
-------------------------------
For each unassigned case, in id order:
    find every detective with room to spare
    if nobody has room, stop
    give the case to whoever has the FEWEST cases (ties: alphabetical by name)

That is "greedy": take the best-looking option right now, every time, with no
look-ahead. It balances the load well, is easy to explain to a manager, and
the tie-break makes the result identical every run. Notice it REUSES assign(),
so it can never break the rules that assign() enforces.

YOUR CASE
---------
    Case(case_id, district, value)    .detective starts as None
    Detective(name, capacity=2)       .cases starts empty; .is_free() -> room left?
    Board()                           .cases and .detectives are dicts
      .add_case(case_id, district, value)   ValueError if the id already exists
      .add_detective(name, capacity=2)      ValueError if the name already exists
      .assign(case_id, name)                ValueError if: unknown case, unknown
                                            detective, case already assigned, or
                                            detective at capacity
      .unassigned()                         sorted ids of cases with no detective
      .workload()                           {name: number of cases}
      .value_by_district()                  {district: total value}
      .auto_assign()                        greedy fill, returns how many assigned
"""

SOLUTION = '''class Case:
    def __init__(self, case_id, district, value):
        self.case_id = case_id
        self.district = district
        self.value = value
        self.detective = None


class Detective:
    def __init__(self, name, capacity=2):
        self.name = name
        self.capacity = capacity
        self.cases = []

    def is_free(self):
        return len(self.cases) < self.capacity


class Board:
    def __init__(self):
        self.cases = {}
        self.detectives = {}

    def add_case(self, case_id, district, value):
        if case_id in self.cases:
            raise ValueError(f"case {case_id} already exists")
        self.cases[case_id] = Case(case_id, district, value)

    def add_detective(self, name, capacity=2):
        if name in self.detectives:
            raise ValueError(f"detective {name} already exists")
        self.detectives[name] = Detective(name, capacity)

    def assign(self, case_id, name):
        if case_id not in self.cases:
            raise ValueError(f"unknown case {case_id}")
        if name not in self.detectives:
            raise ValueError(f"unknown detective {name}")
        case = self.cases[case_id]
        det = self.detectives[name]
        if case.detective is not None:
            raise ValueError(f"{case_id} is already assigned to {case.detective}")
        if not det.is_free():
            raise ValueError(f"{name} is at capacity")
        case.detective = name
        det.cases.append(case_id)

    def unassigned(self):
        return sorted(cid for cid, c in self.cases.items() if c.detective is None)

    def workload(self):
        return {name: len(d.cases) for name, d in self.detectives.items()}

    def value_by_district(self):
        totals = {}
        for c in self.cases.values():
            totals[c.district] = totals.get(c.district, 0) + c.value
        return totals

    def auto_assign(self):
        count = 0
        for case_id in self.unassigned():
            free = [d for d in self.detectives.values() if d.is_free()]
            if not free:
                break
            best = min(free, key=lambda d: (len(d.cases), d.name))
            self.assign(case_id, best.name)
            count += 1
        return count
'''


def check(m, t):
    Case = t.has(m, "Case")
    c = Case("C-1", "north", 120.0)
    t.eq("Case stores its fields", (getattr(c, "case_id", None), getattr(c, "district", None),
                                    getattr(c, "value", None)),
         ("C-1", "north", 120.0), "Store case_id, district and value on self.")
    t.eq("a new Case has no detective", getattr(c, "detective", "MISSING"), None,
         "self.detective = None")

    Detective = t.has(m, "Detective")
    d = Detective("lee", 1)
    t.eq("Detective default capacity", getattr(Detective("x"), "capacity", None), 2,
         "capacity defaults to 2.")
    t.eq("a new Detective has no cases", getattr(d, "cases", None), [], "self.cases = []")
    t.eq("is_free with room", d.is_free(), True, "0 cases, capacity 1: free.")
    d.cases.append("X")
    t.eq("is_free when full", d.is_free(), False, "1 case, capacity 1: full.")
    t.eq("detectives must not share a case list", Detective("other").cases, [],
         "Create self.cases inside __init__.")

    Board = t.has(m, "Board")
    b = Board()
    t.ok("Board.cases must be a dict", isinstance(getattr(b, "cases", None), dict),
         "self.cases = {}")
    t.ok("Board.detectives must be a dict", isinstance(getattr(b, "detectives", None), dict),
         "self.detectives = {}")
    b.add_detective("rao", 2)
    b.add_detective("mia", 1)
    b.add_case("C-1", "north", 120.0)
    b.add_case("C-2", "south", 900.5)
    b.add_case("C-3", "north", 60.0)
    b.add_case("C-4", "east", 10.0)
    t.raises("adding a duplicate case id", lambda: b.add_case("C-1", "x", 1.0), ValueError,
             "Case ids must be unique.")
    t.raises("adding a duplicate detective", lambda: b.add_detective("rao"), ValueError,
             "Detective names must be unique.")
    t.eq("unassigned at the start", b.unassigned(), ["C-1", "C-2", "C-3", "C-4"],
         "Sorted ids of every case with no detective.")

    b.assign("C-2", "mia")
    t.eq("unassigned after one assign", b.unassigned(), ["C-1", "C-3", "C-4"], "C-2 is taken.")
    t.eq("the case knows its detective", b.cases["C-2"].detective, "mia",
         "Set case.detective in assign().")
    t.eq("the detective knows its case", b.detectives["mia"].cases, ["C-2"],
         "Append to detective.cases too. Both sides must agree.")

    t.raises("assigning to a full detective", lambda: b.assign("C-1", "mia"), ValueError,
             "mia has capacity 1 and already holds one case.")
    t.raises("assigning an already-assigned case", lambda: b.assign("C-2", "rao"), ValueError,
             "A case has at most one detective.")
    t.raises("assigning an unknown case", lambda: b.assign("C-99", "rao"), ValueError,
             "There is no case C-99.")
    t.raises("assigning to an unknown detective", lambda: b.assign("C-1", "bob"), ValueError,
             "There is no detective called bob.")
    t.eq("failed assigns must change NOTHING", b.workload(), {"rao": 0, "mia": 1},
         "Validate everything BEFORE changing any state.")
    t.eq("C-1 must still be unassigned after the failures", b.cases["C-1"].detective, None,
         "A rejected assign must not half-update the case.")

    t.eq("value_by_district", b.value_by_district(),
         {"north": 180.0, "south": 900.5, "east": 10.0}, "Total value per district.")

    n = b.auto_assign()
    t.eq("auto_assign count", n, 2,
         "rao has room for 2 and mia is full, so only two cases can be placed.")
    t.eq("auto_assign leaves the rest", b.unassigned(), ["C-4"], "Nobody has room for C-4.")
    t.eq("workload after auto_assign", b.workload(), {"rao": 2, "mia": 1}, "rao took two.")
    t.eq("rao's cases", sorted(b.detectives["rao"].cases), ["C-1", "C-3"],
         "Assigned in id order.")

    b2 = Board()
    b2.add_detective("zed", 2)
    b2.add_detective("amy", 2)
    for i in range(1, 4):
        b2.add_case(f"K-{i}", "north", 1.0)
    b2.auto_assign()
    t.eq("auto_assign balances the load, ties broken by name",
         {name: sorted(det.cases) for name, det in b2.detectives.items()},
         {"zed": ["K-2"], "amy": ["K-1", "K-3"]},
         "Pick the detective with the FEWEST cases; on a tie, the name that sorts first.")
