META = {
    "title": "The Crime Scene Notes",
    "chapter": 1,
    "kind": "case",
    "concepts": ["variables", "types", "str", "int", "float", "bool"],
    "story": (
        "Rao's corner shop was robbed last night. You arrive with a notebook. "
        "Before you can solve anything you have to write the facts down neatly, "
        "and in Python, facts live in variables."
    ),
    "predict": {
        "code": 'a = 7\nb = "7"\nprint(b + "1")',
        "answer": "71",
        "explain": (
            'b is the TEXT "7", not the number 7. Adding text to text glues it '
            'together, so "7" + "1" becomes "71". If it had been a + 1 you would '
            "get 8. The type decides what + means."
        ),
    },
    "hints": [
        'Text goes in quotes: suspect_name = "Rao". Whole numbers have no quotes '
        "and no dot: 3. Decimals have a dot: 2.5.",
        "True and False are special words: capital first letter, NO quotes. "
        "Replace each None with the right value.",
    ],
    "variants": [],
    "review": [
        {"q": "What are the four basic Python types, and an example of each?",
         "a": "str (text, in quotes), int (whole number), float (decimal), bool (True/False)."},
        {"q": "What does the = sign actually do in Python?",
         "a": "It stores the value on the right into the name on the left. It is not a maths equals."},
        {"q": 'Why is "7" + "1" equal to "71" and not 8?',
         "a": "Both are text, so + joins them. + only adds when both sides are numbers."},
    ],
}

LESSON = """
LESSON 1 - Variables are labelled boxes
=======================================

Real life: a kitchen has jars labelled "sugar", "salt", "rice". You do not
carry rice around in your hands. You reach for the jar with that label.

A variable is a labelled jar holding a value:

    shop_name = "Rao Mart"      # text            -> str
    items     = 3               # whole number    -> int
    price     = 2.5             # decimal number  -> float
    is_open   = False           # yes or no       -> bool

The = sign does NOT mean "equals" the way it does in maths.
It means: put the thing on the right INTO the box on the left.

The four types you must know
----------------------------
    str     "hello"       always in quotes
    int     42            no quotes, no dot
    float   3.14          has a dot
    bool    True / False  capital letter, no quotes

Ask Python what something is:

    print(type(price))      ->   <class 'float'>

Why the type matters
--------------------
    3 + 4        -> 7        (numbers add)
    "3" + "4"    -> "34"     (text joins)
    "3" + 4      -> ERROR    (Python refuses to guess)

Most beginner bugs are really type bugs. Get into the habit of asking
"what type is this?" before you ask anything else.

YOUR CASE
---------
The witness statement reads:

    "Mr. Rao says THREE items were taken, each worth 2.50.
     The shop door WAS locked when he left."

Open mission.py and replace each None with the right value and the right type.
"""

SOLUTION = '''suspect_name = "Rao"
items_missing = 3
price_each = 2.5
shop_was_locked = True
'''


def check(m, t):
    name = t.has(m, "suspect_name", "Keep the line that starts: suspect_name =")
    t.ok("suspect_name should be text containing Rao",
         isinstance(name, str) and "Rao" in name,
         'Put the name in quotes, like "Rao".')
    t.eq("items_missing", t.has(m, "items_missing"), 3,
         "A whole number: no quotes, no dot.")
    t.eq("price_each", t.has(m, "price_each"), 2.5,
         "A decimal number: write it as 2.5")
    t.eq("shop_was_locked", t.has(m, "shop_was_locked"), True,
         "Use True with a capital T and no quotes.")
