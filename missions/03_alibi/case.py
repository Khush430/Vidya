META = {
    "title": "The Alibi Check",
    "chapter": 1,
    "kind": "case",
    "concepts": ["if", "elif", "else", "comparison", "functions", "return"],
    "story": (
        "The robbery happened between 22:00 and 23:59. Each suspect claims they "
        "were elsewhere at a given hour. If their hour falls inside the crime "
        "window they have no alibi and stay on your list."
    ),
    "predict": {
        "code": 'x = 10\nif x > 5:\n    print("A")\nelif x > 8:\n    print("B")\nelse:\n    print("C")',
        "answer": "A",
        "explain": (
            "Python checks top to bottom and stops at the FIRST true condition. "
            "x > 5 is true, so it prints A and never even looks at the elif, even "
            "though x > 8 is also true. Order of conditions changes the answer."
        ),
    },
    "hints": [
        "A function is a little machine: def name(input): ... return output. "
        "Inside it you need an if that asks whether hour is 22 or 23.",
        'if 22 <= hour <= 23: return "suspect", otherwise return "innocent". '
        "Python lets you chain comparisons like that.",
    ],
    "variants": [
        {"id": "membership", "label": "Decide with `in` and a tuple of hours",
         "require": ["in ("], "forbid": ["<", ">", "not in"], "bonus": 10,
         "hint": "if hour in (22, 23): ...  - reads almost like English.",
         "example": '''
def alibi_check(hour):
    if hour in (22, 23):
        return "suspect"
    return "innocent"
'''},
        {"id": "negated", "label": "Flip the logic: check the innocent case first with `not in`",
         "require": ["not in"], "forbid": ["<", ">"], "bonus": 15,
         "hint": 'if hour not in (22, 23): return "innocent"  - same answer, opposite angle.',
         "example": '''
def alibi_check(hour):
    if hour not in (22, 23):
        return "innocent"
    return "suspect"
'''},
    ],
    "review": [
        {"q": "If several elif branches are true, which one runs?",
         "a": "Only the first true one, top to bottom. The rest are skipped entirely."},
        {"q": "What is the difference between = and == ?",
         "a": "= stores a value in a name. == asks whether two values are equal and gives True or False."},
        {"q": "What does return do that print does not?",
         "a": "return hands the value back to whoever called the function so it can be used. print only shows it on screen."},
    ],
}

LESSON = """
LESSON 3 - Decisions, and your first real function
==================================================

Real life: "If it is raining, take an umbrella. Otherwise wear sunglasses."
Code makes the same kind of fork.

    if hour >= 22:
        print("late")
    elif hour >= 12:
        print("afternoon")
    else:
        print("morning")

Three rules that catch everybody at the start:

  1. Python reads top to bottom and takes the FIRST branch that is True.
     The rest are skipped even if they are also true.
  2. The colon : and the indent are not decoration. The indent is what tells
     Python which lines belong inside the branch.
  3. == asks "are these equal?". A single = stores a value. Mixing them up is
     the single most common beginner bug.

Comparisons:   ==   !=   <   >   <=   >=
Chaining:      22 <= hour <= 23     is allowed, and reads nicely.

Functions - a recipe with ingredients and a dish
------------------------------------------------
    def double(n):        # name, and the ingredient it needs
        return n * 2      # the dish it hands back

    double(4)   ->   8

return is not print. print draws something on the screen and throws it away.
return hands the value back so the rest of your program can use it:

    answer = double(4)        # answer now holds 8

If a function has no return, it quietly hands back None. A huge number of
"why is it None?" bugs are just a missing return.

YOUR CASE
---------
Finish alibi_check(hour) in mission.py:

    hour is 22 or 23   ->  return the text "suspect"   (no alibi, still on the list)
    any other hour     ->  return the text "innocent"

Return the text. Do not print it.
"""

SOLUTION = '''def alibi_check(hour):
    if 22 <= hour <= 23:
        return "suspect"
    else:
        return "innocent"
'''


def check(m, t):
    f = t.has(m, "alibi_check", "Keep the line: def alibi_check(hour):")
    t.eq("alibi_check(22)", f(22), "suspect", "22 is inside the crime window.")
    t.eq("alibi_check(23)", f(23), "suspect", "23 is inside the crime window.")
    t.eq("alibi_check(21)", f(21), "innocent", "21 is before the window.")
    t.eq("alibi_check(0)", f(0), "innocent", "Midnight is outside 22-23 here.")
    t.eq("alibi_check(15)", f(15), "innocent", "Afternoon is outside the window.")
    t.eq("alibi_check(24)", f(24), "innocent", "Careful with the upper edge.")
