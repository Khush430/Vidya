import importlib
import re

META = {
    "title": "The Department (How Files Connect)",
    "chapter": 4,
    "kind": "case",
    "files": ["cleaning.py"],
    "concepts": ["modules", "import", "from ... import", "__name__", "__main__",
                 "multi-file projects"],
    "story": (
        "The agency has grown. One giant file is chaos: three detectives editing the "
        "same 2,000 lines. So the department splits the work. Cleaning lives in its "
        "own file, statistics in another, and one main file wires them together. "
        "Your job is to build the cleaning unit and connect the whole department."
    ),
    "predict": {
        "code": '# stats_tools.py contains:  print(__name__)\n# main.py contains:         import stats_tools\n#\n# You run:  python3 main.py\n# What does stats_tools.py print?',
        "answer": "stats_tools",
        "explain": (
            "When a file is IMPORTED, Python sets its __name__ to the module's own name, "
            "here 'stats_tools'. Only the file you RUN directly gets the special name "
            "'__main__'. That is exactly what `if __name__ == \"__main__\":` checks: "
            "'am I the file that was run, or was I just imported?'"
        ),
    },
    "hints": [
        "Step 1 is in cleaning.py: loop the values, skip None, strip text and skip "
        "blanks, then try float(v) and skip anything that raises ValueError. Step 2, "
        "at the top of mission.py: from cleaning import clean, and from stats_tools "
        "import mean, spread.",
        "summarise: values = clean(raw); if not values, return the all-None dict; "
        "otherwise build it with len(values), round(mean(values), 2) and spread(values). "
        'IMPORTED_NAME is "stats_tools". RUN_NAME is "__main__".',
    ],
    "variants": [
        {"id": "module_style", "label": "Import the module itself and call cleaning.clean(...)",
         "require": ["import cleaning", "cleaning.clean("], "forbid": ["from cleaning import"],
         "bonus": 10,
         "hint": "import cleaning, then cleaning.clean(raw). The prefix tells every "
                 "reader exactly which file the function lives in.",
         "example": '''
import cleaning
from stats_tools import mean, spread


def summarise(raw):
    values = cleaning.clean(raw)
    if not values:
        return {"count": 0, "mean": None, "spread": None}
    return {"count": len(values), "mean": round(mean(values), 2), "spread": spread(values)}


IMPORTED_NAME = "stats_tools"
RUN_NAME = "__main__"
'''},
        {"id": "alias", "label": "Import stats_tools under a short alias with `as`",
         "require": ["import stats_tools as "], "bonus": 10,
         "hint": "import stats_tools as st, then st.mean(...). This is exactly why "
                 "everyone writes import pandas as pd and import numpy as np.",
         "example": '''
from cleaning import clean
import stats_tools as st


def summarise(raw):
    values = clean(raw)
    if not values:
        return {"count": 0, "mean": None, "spread": None}
    return {"count": len(values), "mean": round(st.mean(values), 2), "spread": st.spread(values)}


IMPORTED_NAME = "stats_tools"
RUN_NAME = "__main__"
'''},
    ],
    "review": [
        {"q": "What is the difference between `import cleaning` and `from cleaning import clean`?",
         "a": "The first gives you the module, so you call cleaning.clean(). The second pulls the function in directly, so you call clean()."},
        {"q": "What does `if __name__ == \"__main__\":` do?",
         "a": "Its code runs only when that file is run directly, not when another file imports it. It is where demos and entry points go."},
        {"q": "Why split a project into several files at all?",
         "a": "Each file has one job, so it is easier to find things, test them, reuse them, and let several people work at once."},
        {"q": "Where does Python look for a module when you write import cleaning?",
         "a": "First the folder of the script being run, then the installed libraries. That is why files in the same folder can import each other."},
    ],
}

LESSON = """
LESSON 19 - How Python files connect
====================================

So far every case was one file. Real projects are many files that use each
other. This is the skill that lets you read ANY codebase, including pandas
itself.

A module is just a .py file
---------------------------
Any file is a module. If cleaning.py sits in the same folder as mission.py,
then mission.py can use what cleaning.py defines:

    folder/
        mission.py        <- the main program
        cleaning.py       <- defines clean()
        stats_tools.py    <- defines mean() and spread()

Three ways to import
--------------------
    import cleaning
    cleaning.clean(raw)                  # the prefix says where it came from

    from cleaning import clean
    clean(raw)                           # pulled in directly, no prefix

    import stats_tools as st
    st.mean(values)                      # a short nickname

That last one is why every data scientist on earth types:

    import pandas as pd
    import numpy as np

Tracing a call across files (do this in your head)
--------------------------------------------------
When mission.py runs  summarise(raw):

    mission.py      summarise(raw)
                      calls clean(raw)  ----->   cleaning.py    clean() runs,
                                                                returns floats
                      calls mean(values) ---->   stats_tools.py mean() runs,
                                                                returns a number
                    builds the dict and returns it

Python jumps into the other file, runs the function there, and comes back with
the answer. When you read unfamiliar code and see a name you do not recognise,
look at the imports at the top: they tell you which file to open next.

What actually happens on import
-------------------------------
Python RUNS the imported file once, top to bottom, which creates its functions.
That means any loose print() in it runs too. Which is why you need...

    if __name__ == "__main__":
        print("demo")

Every file has a hidden variable called __name__:

    the file you RUN directly        __name__ == "__main__"
    a file that gets IMPORTED        __name__ == its own module name

So that if-block means: "only do this when I am the program being run, not
when I am being used as a toolbox by someone else." Open stats_tools.py and
look at the bottom. You will see exactly that.

Rules of a healthy multi-file project
-------------------------------------
  * Each file has ONE job. cleaning cleans. stats_tools computes.
  * Never copy a function into another file. Import it. One function, one home.
  * Do not give your file the same name as a library. A file called random.py
    or csv.py will shadow the real one and break your imports in confusing ways.

YOUR CASE
---------
This case uses THREE files in its folder.

  STEP 1  cleaning.py     write clean(values): turn messy raw values into
                          floats, skipping None, blanks and junk like "n/a"
  STEP 2  mission.py      import clean from cleaning, and mean and spread
                          from stats_tools (READ that file first: it is given)
  STEP 3  mission.py      write summarise(raw) using ONLY the imported functions,
                          and fill in IMPORTED_NAME and RUN_NAME

The tests check that you imported the functions rather than copying them.
"""

SOLUTION = '''from cleaning import clean
from stats_tools import mean, spread


def summarise(raw):
    values = clean(raw)
    if not values:
        return {"count": 0, "mean": None, "spread": None}
    return {"count": len(values), "mean": round(mean(values), 2), "spread": spread(values)}


IMPORTED_NAME = "stats_tools"
RUN_NAME = "__main__"
'''

SOLUTION_FILES = {
    "cleaning.py": '''"""Cleaning helpers for the department.

Other files use this with:   from cleaning import clean
"""


def clean(values):
    out = []
    for v in values:
        if v is None:
            continue
        if isinstance(v, str):
            v = v.strip()
            if v == "":
                continue
        try:
            out.append(float(v))
        except ValueError:
            continue
    return out
''',
}

RAW = [" 4 ", "", "5.5", None, "n/a", 3]


def _imports(src):
    lines = [ln.split("#", 1)[0].strip() for ln in src.splitlines()]
    return [ln for ln in lines if ln.startswith(("import ", "from "))]


def check(m, t):
    try:
        cleaning = importlib.import_module("cleaning")
    except Exception as e:
        t.ok(f"cleaning.py could not be imported ({type(e).__name__}: {e})", False,
             "Check cleaning.py for a syntax error.")
    clean = t.has(cleaning, "clean", "cleaning.py must define clean(values).")

    t.eq("cleaning.clean", clean(list(RAW)), [4.0, 5.5, 3.0],
         "Skip None, blanks and junk like 'n/a'. Strip text, then convert with float().")
    t.eq("cleaning.clean on empty", clean([]), [], "Nothing in, nothing out.")
    t.eq("cleaning.clean junk only", clean(["?", "", None, "  "]), [],
         "If nothing converts, return an empty list. Do not crash.")
    t.eq("cleaning.clean keeps zero", clean(["0", 0]), [0.0, 0.0],
         "0 is a real value, not missing. Only skip None and blank text.")

    with open(m.__file__) as f:
        src = f.read()
    imports = _imports(src)
    t.ok("mission.py must import from cleaning", any("cleaning" in ln for ln in imports),
         "Add an import at the top, e.g.  from cleaning import clean")
    t.ok("mission.py must import from stats_tools", any("stats_tools" in ln for ln in imports),
         "Add an import at the top, e.g.  from stats_tools import mean, spread")
    t.ok("do not copy clean() into mission.py", not re.search(r"\bdef\s+clean\s*\(", src),
         "Import it from cleaning.py. One function, one home.")
    t.ok("do not copy mean() or spread() into mission.py",
         not re.search(r"\bdef\s+(mean|spread)\s*\(", src),
         "They already exist in stats_tools.py. Import them.")

    summarise = t.has(m, "summarise")
    t.eq("summarise", summarise(list(RAW)), {"count": 3, "mean": 4.17, "spread": 2.5},
         "Clean first, then count, mean (rounded to 2 dp) and spread.")
    t.eq("summarise with nothing usable", summarise(["n/a", None]),
         {"count": 0, "mean": None, "spread": None},
         "If nothing survives cleaning, return count 0 and None for the others.")

    t.eq("IMPORTED_NAME", t.has(m, "IMPORTED_NAME"), "stats_tools",
         "Inside an IMPORTED file, __name__ is the module's own name.")
    t.eq("RUN_NAME", t.has(m, "RUN_NAME"), "__main__",
         "The file you run directly always has __name__ set to '__main__'.")
