META = {
    "title": "When Things Break",
    "chapter": 4,
    "kind": "case",
    "concepts": ["exceptions", "try/except", "raise", "validation", "quarantine pattern"],
    "story": (
        "The front-desk feed is typed by hand at 2am. Ages arrive as '42', ' 7 ', "
        "'forty', '-3', '150' and the occasional blank. If one bad row crashes the "
        "nightly report, nobody gets a report at all. You need code that refuses bad "
        "data loudly, explains why, and sets it aside instead of dying."
    ),
    "predict": {
        "code": 'try:\n    x = int("forty")\n    print("converted")\nexcept ValueError:\n    print("bad value")\nprint("still running")',
        "answer": "bad value still running",
        "explain": (
            'int("forty") fails, so Python jumps straight to the except block. "converted" '
            'is skipped, "bad value" prints, and then the program carries on and prints '
            '"still running". Catching an exception means the program survives it. '
            "(Each print is on its own line; the game ignores the line breaks.)"
        ),
    },
    "hints": [
        "safe_divide: try: return a / b  except ZeroDivisionError: return None. "
        "parse_age: try int(text.strip()), and if THAT raises ValueError, raise your "
        'own ValueError("age must be a whole number"). Then check 0 <= age <= 120.',
        "load_ages: loop, and for each text try good.append(parse_age(text)) "
        "except ValueError: bad.append(text). Return good, bad. require_fields: build a "
        'sorted list of missing fields, and if it is not empty raise ValueError('
        '"missing fields: " + ", ".join(missing)).',
    ],
    "variants": [
        {"id": "lbyl", "label": "Validate BEFORE converting, with no try/except at all",
         "require": ["isdigit("], "forbid": ["try:", "except"], "bonus": 15,
         "hint": "Look before you leap: \"42\".isdigit() is True, \"forty\".isdigit() is "
                 "False. Check b == 0 before dividing. Write a small _valid_age helper.",
         "example": '''
def safe_divide(a, b):
    if b == 0:
        return None
    return a / b


def parse_age(text):
    cleaned = text.strip()
    if not cleaned.isdigit():
        raise ValueError("age must be a whole number")
    age = int(cleaned)
    if not 0 <= age <= 120:
        raise ValueError("age out of range")
    return age


def _valid_age(text):
    cleaned = text.strip()
    return cleaned.isdigit() and 0 <= int(cleaned) <= 120


def load_ages(texts):
    good, bad = [], []
    for text in texts:
        if _valid_age(text):
            good.append(parse_age(text))
        else:
            bad.append(text)
    return good, bad


def require_fields(record, fields):
    missing = sorted(f for f in fields if f not in record)
    if missing:
        raise ValueError("missing fields: " + ", ".join(missing))
    return True
'''},
        {"id": "try_else", "label": "Use the full try / except / else shape in safe_divide",
         "require": ["except", "else:"], "bonus": 10,
         "hint": "try: result = a / b  except ZeroDivisionError: return None  else: "
                 "return result. The else block runs only when nothing went wrong.",
         "example": '''
def safe_divide(a, b):
    try:
        result = a / b
    except ZeroDivisionError:
        return None
    else:
        return result


def parse_age(text):
    try:
        age = int(text.strip())
    except ValueError:
        raise ValueError("age must be a whole number") from None
    if not 0 <= age <= 120:
        raise ValueError("age out of range")
    return age


def load_ages(texts):
    good, bad = [], []
    for text in texts:
        try:
            good.append(parse_age(text))
        except ValueError:
            bad.append(text)
    return good, bad


def require_fields(record, fields):
    missing = sorted(f for f in fields if f not in record)
    if missing:
        raise ValueError("missing fields: " + ", ".join(missing))
    return True
'''},
    ],
    "review": [
        {"q": "Why should you never write a bare `except:` with no exception type?",
         "a": "It catches EVERYTHING, including typos in your own code and Ctrl+C, so real bugs get silently hidden."},
        {"q": "What is the quarantine pattern in data pipelines?",
         "a": "Instead of crashing on a bad record, set it aside in a 'bad' list with its original value, process the good ones, and report what was rejected."},
        {"q": "What is the difference between EAFP and LBYL?",
         "a": "EAFP tries the operation and catches the error. LBYL checks that it is safe first. Python leans towards EAFP."},
        {"q": "When should your own function RAISE an exception?",
         "a": "When it is given input it cannot sensibly handle. Fail loudly with a clear message rather than return a wrong answer."},
    ],
}

LESSON = """
LESSON 18 - When things break
=============================

An exception is Python saying "I cannot do this", loudly, and stopping. You
have already met plenty: ValueError, KeyError, ZeroDivisionError, IndexError.

    int("forty")      ->  ValueError
    10 / 0            ->  ZeroDivisionError

Catching one
------------
    try:
        age = int(text)
    except ValueError:
        age = None          # we chose what happens instead of crashing

Python runs the try block. If THAT kind of error happens, it jumps to the
except block, and then carries on as normal.

Always name the error you expect
--------------------------------
    except:                 # NEVER do this

A bare except catches everything, including typos in your own code and even
Ctrl+C. It hides real bugs. Name the exception you actually expect.

Raising your own
----------------
When your function gets input it cannot handle, fail loudly with a clear reason:

    if not 0 <= age <= 120:
        raise ValueError("age out of range")

A loud, specific error at the moment of the problem is far better than a quiet
wrong answer that surfaces three steps later. Python's own error was "invalid
literal for int() with base 10: 'forty'". Yours can say what it MEANS:

    try:
        age = int(text.strip())
    except ValueError:
        raise ValueError("age must be a whole number") from None

`from None` hides the original noisy error, so only your clear one shows.

The full shape
--------------
    try:        the risky thing
    except X:   runs only if X happened
    else:       runs only if NOTHING went wrong
    finally:    runs ALWAYS, error or not (closing things, cleaning up)

The quarantine pattern (the main idea of this case)
---------------------------------------------------
In a pipeline, one bad row must not kill ten thousand good ones. So you do not
crash, and you do not quietly drop it either. You set it aside, keeping its
ORIGINAL value so a human can look at it later:

    good, bad = [], []
    for text in texts:
        try:
            good.append(parse_age(text))
        except ValueError:
            bad.append(text)

Then you report it: "processed 9,412 records, rejected 3". Silent dropping
is how data quietly disappears. Quarantine is how it stays accountable.

YOUR CASE
---------
    safe_divide(a, b)               -> a / b, or None if b is zero
    parse_age(text)                 -> the age as an int. Raise ValueError with
                                       "age must be a whole number" if it is not one,
                                       and "age out of range" if it is not 0 to 120
    load_ages(texts)                -> (good_ages, bad_inputs): bad inputs keep their
                                       ORIGINAL text
    require_fields(record, fields)  -> True if every field is a key of the record,
                                       otherwise raise ValueError("missing fields: age, city")
                                       listing EVERY missing one, sorted
"""

SOLUTION = '''def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return None


def parse_age(text):
    try:
        age = int(text.strip())
    except ValueError:
        raise ValueError("age must be a whole number") from None
    if not 0 <= age <= 120:
        raise ValueError("age out of range")
    return age


def load_ages(texts):
    good, bad = [], []
    for text in texts:
        try:
            good.append(parse_age(text))
        except ValueError:
            bad.append(text)
    return good, bad


def require_fields(record, fields):
    missing = sorted(f for f in fields if f not in record)
    if missing:
        raise ValueError("missing fields: " + ", ".join(missing))
    return True
'''


def _message(fn):
    try:
        fn()
    except Exception as e:
        return str(e)
    return ""


def check(m, t):
    div = t.has(m, "safe_divide")
    parse = t.has(m, "parse_age")
    load = t.has(m, "load_ages")
    req = t.has(m, "require_fields")

    t.eq("safe_divide", div(10, 4), 2.5, "Just a / b when it works.")
    t.eq("safe_divide by zero", div(5, 0), None, "Catch ZeroDivisionError and return None.")

    t.eq("parse_age", parse("42"), 42, "Convert with int().")
    t.eq("parse_age with spaces", parse("  7 "), 7, "Strip the spaces first.")
    t.eq("parse_age 0 is allowed", parse("0"), 0, "0 is inside 0 to 120.")
    t.eq("parse_age 120 is allowed", parse("120"), 120, "120 is inside 0 to 120.")
    t.raises("parse_age('forty')", lambda: parse("forty"), ValueError,
             "Text that is not a whole number must raise ValueError.")
    msg = _message(lambda: parse("forty"))
    t.ok(f"parse_age('forty') should say 'whole number' (got: {msg!r})", "whole number" in msg,
         'raise ValueError("age must be a whole number")')
    t.raises("parse_age('150')", lambda: parse("150"), ValueError,
             "Ages above 120 must raise ValueError.")
    msg = _message(lambda: parse("150"))
    t.ok(f"parse_age('150') should say 'range' (got: {msg!r})", "range" in msg,
         'raise ValueError("age out of range")')
    t.raises("parse_age('-5')", lambda: parse("-5"), ValueError, "Negative ages are invalid.")
    t.raises("parse_age('')", lambda: parse(""), ValueError, "A blank is not an age.")
    t.raises("parse_age('4.5')", lambda: parse("4.5"), ValueError, "Ages are whole numbers.")

    result = load(["42", "forty", " 7 ", "150", ""])
    t.ok("load_ages should return two things: good, bad",
         isinstance(result, tuple) and len(result) == 2, "return good, bad")
    good, bad = result
    t.eq("load_ages good", good, [42, 7], "Every age that parsed, as ints.")
    t.eq("load_ages bad", bad, ["forty", "150", ""],
         "Keep the ORIGINAL text of every rejected input, in order.")
    t.eq("load_ages all good", load(["1", "2"]), ([1, 2], []), "Nothing to quarantine.")

    t.eq("require_fields all present", req({"name": "rao", "age": 4}, ["name", "age"]), True,
         "Return True when nothing is missing.")
    t.raises("require_fields missing", lambda: req({"name": "rao"}, ["name", "age", "city"]),
             ValueError, "Raise ValueError when a field is missing.")
    msg = _message(lambda: req({"name": "rao"}, ["name", "age", "city"]))
    t.eq("require_fields message", msg, "missing fields: age, city",
         'List EVERY missing field, sorted, joined with ", ".')
