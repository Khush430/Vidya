META = {
    "title": "The Interview Room",
    "chapter": 3,
    "kind": "case",
    "concepts": ["functions", "default arguments", "keyword arguments",
                 "returning tuples", "mutable defaults"],
    "story": (
        "The interview room needs a set of reliable tools: a standard greeting, a "
        "quick summary of numbers, a way to keep values inside safe limits, and a "
        "percentage-change calculator for the report. One tool was left behind by "
        "the last detective. It looks fine. It is not fine."
    ),
    "predict": {
        "code": 'def tag(name, rank="Cadet"):\n    return rank + " " + name\n\nprint(tag("Mia", rank="Chief"))',
        "answer": "Chief Mia",
        "explain": (
            'rank has a default of "Cadet", but the call passes rank="Chief" by name, '
            "which overrides it. Defaults are only used when you leave the argument out."
        ),
    },
    "hints": [
        'Defaults go in the def line: def greet(name, title="Detective"). To return '
        "several values, return a tuple: return (low, high, avg).",
        "add_note's bug: a default list is created ONCE, when Python reads the def, "
        "and then shared by every call. Default to None instead, then create a fresh "
        "list inside: if notes is None: notes = [].",
    ],
    "variants": [
        {"id": "by_hand", "label": "Find low and high with a loop, no min() or max()",
         "require": ["for "], "forbid": ["min(", "max("], "bonus": 10,
         "hint": "Start low and high at nums[0], then walk the list updating both.",
         "example": '''
def greet(name, title="Detective"):
    return f"Hello, {title} {name}"


def low_high_avg(nums):
    low = nums[0]
    high = nums[0]
    total = 0
    for n in nums:
        if n < low:
            low = n
        if n > high:
            high = n
        total += n
    return (low, high, round(total / len(nums), 2))


def clamp(value, low=0, high=100):
    if value < low:
        return low
    if value > high:
        return high
    return value


def percent_change(old, new):
    return round((new - old) / old * 100, 1)


def add_note(note, notes=None):
    if notes is None:
        notes = []
    notes.append(note)
    return notes
'''},
        {"id": "one_line_clamp", "label": "Write clamp() as a single line using min() and max()",
         "require": ["max(", "min("], "forbid": ["value < low", "value > high"], "bonus": 15,
         "hint": "max(low, min(value, high)). Read it inside out: cap at high, then floor at low.",
         "example": '''
def greet(name, title="Detective"):
    return f"Hello, {title} {name}"


def low_high_avg(nums):
    return (min(nums), max(nums), round(sum(nums) / len(nums), 2))


def clamp(value, low=0, high=100):
    return max(low, min(value, high))


def percent_change(old, new):
    return round((new - old) / old * 100, 1)


def add_note(note, notes=None):
    if notes is None:
        notes = []
    notes.append(note)
    return notes
'''},
    ],
    "review": [
        {"q": "Why is def f(items=[]) a famous bug?",
         "a": "The default list is created once and shared by every call, so values leak between calls. Use items=None and create the list inside."},
        {"q": "How do you return several values from one function?",
         "a": "Return a tuple, e.g. return (low, high, avg), and unpack it: low, high, avg = f(nums)."},
        {"q": "What is the formula for percentage change from old to new?",
         "a": "(new - old) / old * 100. It is relative to the OLD value."},
    ],
}

LESSON = """
LESSON 11 - Functions as reliable tools
=======================================

A good function is like a good kitchen tool: it does one job, it does it the
same way every time, and you do not have to know how it works inside to use it.

Default arguments
-----------------
    def greet(name, title="Detective"):
        return f"Hello, {title} {name}"

    greet("Rao")                 ->  "Hello, Detective Rao"
    greet("Rao", "Mr.")          ->  "Hello, Mr. Rao"
    greet("Rao", title="Dr.")    ->  "Hello, Dr. Rao"     (by name: clearest)

Arguments WITH defaults must come after the ones without.

Returning several things at once
--------------------------------
    def low_high(nums):
        return (min(nums), max(nums))      # one tuple, two values

    low, high = low_high([3, 9, 5])        # unpack it straight away

Pure functions
--------------
A pure function only uses its inputs and only gives back a return value. It
never prints, never changes a global, never edits the list you passed in. Pure
functions are trivially easy to test: same input, same output, every time.
Write them by default. It is the habit that makes big data pipelines debuggable.

THE TRAP: mutable default arguments
-----------------------------------
This looks innocent:

    def add_note(note, notes=[]):
        notes.append(note)
        return notes

    add_note("a")     ->  ["a"]
    add_note("b")     ->  ["a", "b"]     ???

The [] is created ONCE, when Python first reads the def line, and then the
SAME list is reused by every call that does not pass its own. Values leak from
one call into the next. It is one of the most famous bugs in Python, and it
appears in interviews.

The fix is to default to None and make a fresh list inside:

    def add_note(note, notes=None):
        if notes is None:
            notes = []
        notes.append(note)
        return notes

Why `is None` and not `if not notes`? Because an empty list the CALLER passed in
is falsy too, and you would wrongly throw theirs away. Precise checks beat
clever ones.

Percentage change (you will compute this constantly)
----------------------------------------------------
    (new - old) / old * 100

From 50 to 75 is +50%. From 200 to 150 is -25%. Always relative to the OLD
value. Getting the denominator wrong is a real, embarrassing business error.

YOUR CASE
---------
    greet(name, title="Detective")   -> "Hello, Detective Rao"
    low_high_avg(nums)               -> (smallest, largest, mean rounded to 2 dp)
    clamp(value, low=0, high=100)    -> value, but kept between low and high
    percent_change(old, new)         -> % change, rounded to 1 dp
    add_note(note, notes)            -> ALREADY WRITTEN. It has the bug. Fix it.
"""

SOLUTION = '''def greet(name, title="Detective"):
    return f"Hello, {title} {name}"


def low_high_avg(nums):
    return (min(nums), max(nums), round(sum(nums) / len(nums), 2))


def clamp(value, low=0, high=100):
    if value < low:
        return low
    if value > high:
        return high
    return value


def percent_change(old, new):
    return round((new - old) / old * 100, 1)


def add_note(note, notes=None):
    if notes is None:
        notes = []
    notes.append(note)
    return notes
'''


def check(m, t):
    greet = t.has(m, "greet")
    lha = t.has(m, "low_high_avg")
    clamp = t.has(m, "clamp")
    pct = t.has(m, "percent_change")
    add = t.has(m, "add_note")

    t.eq("greet default", greet("Rao"), "Hello, Detective Rao",
         'The default title is "Detective".')
    t.eq("greet with title", greet("Rao", "Mr."), "Hello, Mr. Rao", "Use the title passed in.")
    t.eq("greet by keyword", greet("Mia", title="Dr."), "Hello, Dr. Mia",
         "It must accept title= by name.")

    t.eq("low_high_avg", lha([3, 9, 5]), (3, 9, 5.67),
         "Return a TUPLE: (smallest, largest, mean rounded to 2 dp).")
    t.eq("low_high_avg single", lha([4]), (4, 4, 4.0), "One number is its own low, high and mean.")

    t.eq("clamp above", clamp(150), 100, "Default high is 100.")
    t.eq("clamp below", clamp(-5), 0, "Default low is 0.")
    t.eq("clamp inside", clamp(50), 50, "Inside the range, unchanged.")
    t.eq("clamp custom", clamp(5, 10, 20), 10, "Use low and high when given.")
    t.eq("clamp keyword", clamp(25, high=20), 20, "Accept high= by name.")

    t.eq("percent_change up", pct(50, 75), 50.0, "(new - old) / old * 100")
    t.eq("percent_change down", pct(200, 150), -25.0, "A fall is negative.")
    t.eq("percent_change rounding", pct(3, 4), 33.3, "Round to 1 decimal place.")

    first = add("first")
    second = add("second")
    t.eq("add_note called twice with no list", second, ["second"],
         "The default list is being SHARED between calls. Default to None and "
         "create a fresh list inside the function.")
    t.ok("add_note calls must not share a list", first is not second,
         "Each call without a list must get its own new list.")
    mine = []
    add("x", mine)
    t.eq("add_note into the caller's own (empty) list", mine, ["x"],
         "When the caller passes a list, append to THEIR list. Check `is None`, "
         "not `if not notes`: an empty list is falsy.")
