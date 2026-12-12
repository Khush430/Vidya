SENTENCE = "Suspect Rao: 3 items missing, loss 7.5"

META = {
    "title": "The Loss Report",
    "chapter": 1,
    "kind": "case",
    "concepts": ["arithmetic", "f-strings", "string formatting"],
    "story": (
        "Your notes are clean. Inspector Meera wants a one-line report with the "
        "total loss, and she hates arithmetic mistakes. Let Python do the sums "
        "and write the sentence for you."
    ),
    "predict": {
        "code": 'print("ab" * 3)',
        "answer": "ababab",
        "explain": (
            "Multiplying text repeats it, so \"ab\" * 3 gives \"ababab\". The same "
            "operator behaves differently depending on the types either side of it."
        ),
    },
    "hints": [
        "total = items * price. For the sentence, put an f immediately before the "
        'opening quote and wrap each variable in curly braces: f"Hello {name}".',
        'report = f"Suspect {suspect}: {items} items missing, loss {total}" '
        "- match the wording exactly, including the colon and the comma.",
    ],
    "variants": [
        {"id": "format", "label": "Build the sentence with .format() instead of an f-string",
         "require": [".format("], "forbid": ['f"', "f'"], "bonus": 10,
         "hint": 'Older style: "Suspect {}: {} items...".format(suspect, items, total)',
         "example": '''
suspect = "Rao"
items = 3
price = 2.5

total = items * price
report = "Suspect {}: {} items missing, loss {}".format(suspect, items, total)
'''},
        {"id": "concat", "label": "Build it by joining pieces with + and str()",
         "require": ["str("], "forbid": ['f"', "f'", ".format("], "bonus": 15,
         "hint": 'Numbers must become text first: "Suspect " + suspect + ": " + str(items) + ...',
         "example": '''
suspect = "Rao"
items = 3
price = 2.5

total = items * price
report = "Suspect " + suspect + ": " + str(items) + " items missing, loss " + str(total)
'''},
    ],
    "review": [
        {"q": "What does the f do in f\"Total: {x}\"?",
         "a": "It makes it an f-string, so anything in {curly braces} is replaced by that variable's value."},
        {"q": "Why build a sentence from variables instead of typing it out?",
         "a": "If the data changes the sentence updates itself. Hard-typed text goes stale and lies."},
        {"q": "Name three ways to put a variable inside a string in Python.",
         "a": "f-strings, .format(), and joining with + plus str()."},
    ],
}

LESSON = """
LESSON 2 - Doing maths, and building sentences
==============================================

Python is a very fast calculator:

    +   add            -   subtract
    *   multiply       /   divide
    **  power          //  whole-number divide      %  remainder

    5 * 2.5    ->  12.5
    7 // 2     ->  3        (how many whole 2s fit)
    7 % 2      ->  1        (what is left over)

Real life: a receipt. Quantity times price is the line total. Python does it
instantly and never slips a decimal point.

f-strings: filling a sentence with values
-----------------------------------------
    name = "Mia"
    age = 30
    print(f"{name} is {age} years old")     ->   Mia is 30 years old

The f before the opening quote means: anything inside {curly braces} is a
variable, so swap it for its value. It is a form letter: "Dear {name}".

Why this matters more than it looks
-----------------------------------
Hard-typing the answer is a lie waiting to happen:

    report = "Suspect Rao: 3 items missing, loss 7.5"    # BAD

Change the data and that sentence silently becomes wrong. Build it from the
variables and it can never disagree with them. That idea, that output should be
derived and never duplicated, runs all the way up to professional data work.

YOUR CASE
---------
Three variables are already written for you. Create:

    total   = items multiplied by price
    report  = exactly this sentence, but BUILT from the variables:

        Suspect Rao: 3 items missing, loss 7.5

The tests reject a hand-typed sentence, so you have to build it.
"""

SOLUTION = '''suspect = "Rao"
items = 3
price = 2.5

total = items * price
report = f"Suspect {suspect}: {items} items missing, loss {total}"
'''


def check(m, t):
    t.eq("total", t.has(m, "total"), 7.5, "total = items * price")
    t.eq("report", t.has(m, "report"), SENTENCE,
         "Build the sentence from suspect, items and total.")
    with open(m.__file__) as f:
        src = f.read()
    t.ok("the report must be BUILT from the variables, not typed out",
         SENTENCE not in src,
         "Do not type the whole sentence as one string. Use the variables.")
