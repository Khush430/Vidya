import os
import tempfile
from pathlib import Path

META = {
    "title": "The JSON Dossier",
    "chapter": 4,
    "kind": "case",
    "concepts": ["json", "nested data", "serialisation", "safe navigation"],
    "story": (
        "Interpol sends case files as JSON: data inside data inside data. A case has "
        "a location, which has a city. It has a list of people, each with a role. You "
        "need to save and load these dossiers, pull out the suspects, and dig into the "
        "nesting safely, because half the files are missing fields."
    ),
    "predict": {
        "code": 'import json\ntext = json.dumps({"solved": False, "n": None})\nprint(text)',
        "answer": '{"solved": false, "n": null}',
        "explain": (
            "json.dumps turns Python into JSON TEXT. JSON is a different language with "
            "its own spellings: Python's False becomes false, and None becomes null. "
            "json.loads translates it back. JSON keys are always in double quotes."
        ),
    },
    "hints": [
        'json.dump(data, f, indent=2) writes to an open file; json.load(f) reads it '
        "back. suspects_in is a comprehension over case[\"people\"] with a filter on role.",
        "deep_get: start with current = data, then for each key: if current is a dict "
        "containing key, or a list where key is a valid int position, step into it. "
        "Otherwise return default straight away. Careful: a real value of False or 0 "
        "is NOT missing.",
    ],
    "variants": [
        {"id": "strings", "label": "Use json.dumps / json.loads with plain file text",
         "require": ["dumps(", "loads("], "forbid": ["json.dump(", "json.load("], "bonus": 10,
         "hint": "The s means STRING. f.write(json.dumps(data, indent=2)) and "
                 "json.loads(f.read()). Same result, one step more explicit.",
         "example": '''
import json


def save(path, data):
    with open(path, "w") as f:
        f.write(json.dumps(data, indent=2))


def load(path):
    with open(path) as f:
        return json.loads(f.read())


def suspects_in(case):
    return [p["name"] for p in case["people"] if p["role"] == "suspect"]


def deep_get(data, keys, default=None):
    current = data
    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        elif isinstance(current, list) and isinstance(key, int) and 0 <= key < len(current):
            current = current[key]
        else:
            return default
    return current
'''},
        {"id": "eafp", "label": "Write deep_get with try/except instead of checking first",
         "require": ["except"], "bonus": 15,
         "hint": "Just try current = current[key] for every key, and catch KeyError, "
                 "IndexError and TypeError. This style is called EAFP: easier to ask "
                 "forgiveness than permission.",
         "example": '''
import json


def save(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def load(path):
    with open(path) as f:
        return json.load(f)


def suspects_in(case):
    return [p["name"] for p in case["people"] if p["role"] == "suspect"]


def deep_get(data, keys, default=None):
    current = data
    try:
        for key in keys:
            current = current[key]
    except (KeyError, IndexError, TypeError):
        return default
    return current
'''},
    ],
    "review": [
        {"q": "What do json.dump and json.dumps do differently?",
         "a": "dump writes JSON into an open file. dumps returns the JSON as a string. Same for load / loads."},
        {"q": "How do Python's True, False and None look in JSON?",
         "a": "true, false and null."},
        {"q": "When navigating nested data, why must you not use `if not value` to detect missing?",
         "a": "A real value like False, 0 or \"\" would be treated as missing. Check whether the key exists instead."},
    ],
}

LESSON = """
LESSON 17 - JSON: data inside data
==================================

CSV is a flat table. Real data is often nested: a case HAS a location, which HAS
a city; it HAS a list of people, each of whom HAS a role. JSON is the format
for that. It is what almost every web API sends back.

    {
      "id": "C-1042",
      "location": {"city": "Leeds", "zip": "LS1"},
      "people": [
        {"name": "rao", "role": "suspect"},
        {"name": "mia", "role": "witness"}
      ],
      "solved": false
    }

If that looks exactly like a Python dict with lists inside it, good. It nearly is.

Python  <->  JSON
-----------------
    dict    object  {}          True / False   true / false
    list    array   []          None           null
    str     string  "..."       int / float    number

JSON keys must be strings in "double quotes". Single quotes are not valid JSON.

The four functions
------------------
    import json
    json.dump(data, f, indent=2)    Python  ->  JSON, written into a file
    json.load(f)                    JSON file  ->  Python
    json.dumps(data)                Python  ->  JSON text (a string)
    json.loads(text)                JSON text  ->  Python

The s stands for STRING. indent=2 makes the file readable by a human. Always
use it for files people might open.

Navigating nested data
----------------------
    case["location"]["city"]        ->  "Leeds"
    case["people"][0]["name"]       ->  "rao"

Every step can fail: a missing key gives KeyError, a bad list position gives
IndexError, and indexing into a string or a number gives TypeError. Real API
responses are missing fields ALL the time.

So you write a safe walker: step in one key at a time, and the moment a step is
impossible, return a default. Be careful about what "missing" means. If
case["solved"] is False, that is a real answer: a case that is NOT solved. It
is not a missing field. `if not value` would get this wrong.

Two styles
----------
LBYL, look before you leap: check every step before taking it.
EAFP, easier to ask forgiveness: just try it, and catch the error. Python
programmers lean towards EAFP. Both are correct. Do this case one way, then
remix it the other way.

YOUR CASE
---------
    save(path, data)                -> write data as indented JSON (indent=2)
    load(path)                      -> read it back as Python
    suspects_in(case)               -> names of people whose role is "suspect"
    deep_get(data, keys, default)   -> walk the list of keys into the nested data;
                                       return default if any step is impossible
"""

SOLUTION = '''import json


def save(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def load(path):
    with open(path) as f:
        return json.load(f)


def suspects_in(case):
    return [p["name"] for p in case["people"] if p["role"] == "suspect"]


def deep_get(data, keys, default=None):
    current = data
    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        elif isinstance(current, list) and isinstance(key, int) and 0 <= key < len(current):
            current = current[key]
        else:
            return default
    return current
'''


def _case():
    return {
        "id": "C-1042",
        "location": {"city": "Leeds", "zip": "LS1"},
        "people": [
            {"name": "rao", "role": "suspect"},
            {"name": "mia", "role": "witness"},
            {"name": "kim", "role": "suspect"},
        ],
        "solved": False,
        "reward": 0,
    }


def check(m, t):
    save = t.has(m, "save")
    load = t.has(m, "load")
    suspects = t.has(m, "suspects_in")
    deep = t.has(m, "deep_get")

    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "dossier.json")
        save(p, _case())
        t.ok("save should create the file", os.path.exists(p), "json.dump into an open file.")
        text = Path(p).read_text()
        t.ok("save should write indented JSON", '\n  "' in text,
             "Pass indent=2 so a human can read the file.")
        t.ok("save should write real JSON", "false" in text and "null" not in text,
             "Use the json module: Python False must become JSON false.")
        t.eq("load round trip", load(p), _case(), "load should give back exactly what was saved.")

    case = _case()
    t.eq("suspects_in", suspects(case), ["rao", "kim"], "Filter people by role == 'suspect'.")

    t.eq("deep_get two levels", deep(case, ["location", "city"]), "Leeds", "Step into each key in turn.")
    t.eq("deep_get through a list", deep(case, ["people", 1, "name"]), "mia",
         "An int key steps into a list position.")
    t.eq("deep_get bad list position", deep(case, ["people", 9, "name"]), None,
         "Position 9 does not exist: return the default.")
    t.eq("deep_get missing key with default", deep(case, ["location", "country"], "UK"), "UK",
         "Missing key: return the default you were given.")
    t.eq("deep_get into a string", deep(case, ["location", "city", "x"]), None,
         "You cannot step into the text 'Leeds': return the default.")
    t.eq("deep_get empty path", deep(case, []), case, "No keys at all: return the data itself.")
    t.eq("deep_get a real False", deep(case, ["solved"]), False,
         "solved is False, a REAL value, not missing. Do not use `if not value`.")
    t.eq("deep_get a real zero", deep(case, ["reward"], 99), 0,
         "0 is a real value. Only return the default when the key is genuinely absent.")
