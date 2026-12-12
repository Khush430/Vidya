import types

META = {
    "title": "Test Your Code (Mutation Testing)",
    "chapter": 14,
    "kind": "case",
    "concepts": ["testing", "unit tests", "assertions", "edge cases", "mutation testing",
                 "regression"],
    "story": (
        "The till software calculates discounts, basket totals and loyalty points for every "
        "shop. Next month a developer will 'tidy it up'. Your job is NOT to write the pricing "
        "code: it already works. Your job is to write the tests that would catch them if their "
        "tidying broke it. To keep you honest, the game will secretly break the code in eight "
        "different ways and check that your tests notice every single one."
    ),
    "predict": {
        "code": "def double(x):\n    return x * 2\n\ndef test_double():\n    assert double(2) == 4\n\n# Someone 'improves' double to:  return x + 2\n# Does test_double still pass? (yes / no)",
        "answer": "yes",
        "explain": (
            "2 + 2 is 4, the same as 2 * 2, so the broken version passes the test. One happy "
            "example proves almost nothing. Good tests pick inputs that tell the right code apart "
            "from the plausible WRONG code: double(3) == 6 would have caught it."
        ),
    },
    "hints": [
        "Each test is a function whose name starts with test_ and which takes the pricing module "
        "as `p`: def test_basic(p): assert p.apply_discount(100, 10) == 90.0. Think about the edges: "
        "0%, 100%, -5% and 101% discounts; an empty basket; a negative quantity; totals of 99.99 and "
        "exactly 100.",
        "Bugs hide in rounding and boundaries. basket_total([(0.1, 3)]) must be exactly 0.3 (unrounded "
        "it is 0.30000000000000004). loyalty_points(9.99) is 9, because points are truncated, not "
        "rounded. To test that something RAISES: try the call; return on ValueError; otherwise raise "
        "AssertionError yourself.",
    ],
    "variants": [
        {"id": "table_driven", "label": "Write table-driven tests: one CASES list and a loop",
         "require": ["CASES"], "bonus": 15,
         "hint": "CASES = [(100, 10, 90.0), (50, 0, 50.0), ...]; then one test loops over the table: "
                 "for price, pct, want in CASES: assert p.apply_discount(price, pct) == want, (price, pct). "
                 "Adding a new case becomes one line.",
         "example": '''
CASES = [
    (100, 10, 90.0),
    (50, 0, 50.0),
    (50, 100, 0.0),
    (19.99, 25, 14.99),
]


def test_discount_table(p):
    for price, pct, want in CASES:
        assert p.apply_discount(price, pct) == want, (price, pct)


def test_discount_rejects_bad_pct(p):
    for bad in (-5, 101):
        try:
            p.apply_discount(10, bad)
        except ValueError:
            continue
        raise AssertionError(f"pct={bad} should raise ValueError")


def test_basket_total(p):
    assert p.basket_total([(2.5, 2), (1.0, 3)]) == 8.0
    assert p.basket_total([]) == 0.0
    assert p.basket_total([(0.1, 3)]) == 0.3


def test_basket_negative_qty(p):
    try:
        p.basket_total([(1.0, -1)])
    except ValueError:
        return
    raise AssertionError("a negative quantity should raise ValueError")


def test_loyalty_points(p):
    assert p.loyalty_points(99.99) == 99
    assert p.loyalty_points(100) == 200
    assert p.loyalty_points(9.99) == 9
'''},
        {"id": "raises_helper", "label": "Write a small raises(fn, error) helper and reuse it",
         "require": ["def raises("], "bonus": 10,
         "hint": "def raises(fn, error): try: fn() except error: return True; return False. Then "
                 "assert raises(lambda: p.basket_total([(1, -1)]), ValueError). This is what "
                 "pytest.raises does for you.",
         "example": '''
def raises(fn, error):
    try:
        fn()
    except error:
        return True
    return False


def test_discount(p):
    assert p.apply_discount(100, 10) == 90.0
    assert p.apply_discount(50, 0) == 50.0
    assert p.apply_discount(50, 100) == 0.0


def test_discount_rejects_bad_pct(p):
    assert raises(lambda: p.apply_discount(10, -5), ValueError)
    assert raises(lambda: p.apply_discount(10, 101), ValueError)


def test_basket_total(p):
    assert p.basket_total([(2.5, 2), (1.0, 3)]) == 8.0
    assert p.basket_total([]) == 0.0
    assert p.basket_total([(0.1, 3)]) == 0.3
    assert raises(lambda: p.basket_total([(1.0, -1)]), ValueError)


def test_loyalty_points(p):
    assert p.loyalty_points(99.99) == 99
    assert p.loyalty_points(100) == 200
    assert p.loyalty_points(9.99) == 9
'''},
    ],
    "review": [
        {"q": "What makes a test GOOD rather than just passing?",
         "a": "It would FAIL if the code were wrong in a plausible way. Pick inputs at the edges and boundaries that separate right code from almost-right code."},
        {"q": "What is mutation testing?",
         "a": "Deliberately introducing small bugs (mutants) into the code and checking that the test suite catches each one. Surviving mutants reveal gaps in the tests."},
        {"q": "Why test boundaries like exactly 100, 0% and 100%?",
         "a": "Off-by-one and < versus <= mistakes live exactly there. A test with 150 cannot tell > 100 from >= 100; a test with exactly 100 can."},
        {"q": "How do you test that code raises an error?",
         "a": "Call it inside try/except: succeed if the expected error is raised, and fail (raise AssertionError) if nothing was raised. pytest.raises does this for you."},
    ],
}

LESSON = """
LESSON 67 - Test your code
==========================

So far the game wrote the tests and you wrote the code. In a real job you write
both, and the tests are what let a team change code without fear.

A test is just a function that asserts
--------------------------------------
    def test_discount(p):
        assert p.apply_discount(100, 10) == 90.0

assert condition does nothing if the condition is True, and raises AssertionError
(failing the test) if it is False. Test runners such as pytest find every
function named test_* and run it. Here each test receives the pricing module as
p, so the game can secretly swap in broken versions. In a real project you would
write import pricing at the top instead.

Testing that something RAISES
-----------------------------
    def test_rejects_negative(p):
        try:
            p.basket_total([(1.0, -1)])
        except ValueError:
            return                                    good: it refused
        raise AssertionError("should have raised ValueError")

A passing test is not the same as a GOOD test
---------------------------------------------
    assert double(2) == 4

passes for x * 2 and for x + 2 and for x ** 2. It cannot tell right from wrong.
A good test chooses inputs that SEPARATE the right code from the plausible wrong
code. Where do plausible bugs live?

    BOUNDARIES     exactly 100 (>= vs >), 0% and 100% discounts (< vs <=)
    EDGES          an empty basket, a single item, zero
    INVALID INPUT  -5%, 101%, a negative quantity: must these be refused?
    ROUNDING       0.1 * 3 is 0.30000000000000004, so is the rounding really there?
    TRUNCATION     9.99 pounds gives 9 points (int) or 10 (round)?

Read the docstrings in pricing.py line by line. Every rule written there is a
promise your tests should hold the code to.

Mutation testing: testing your tests
------------------------------------
How do you know your tests are good enough? Break the code on purpose and see if
they notice. Each small deliberate bug is a MUTANT; a test that fails "kills" it.
A mutant that survives is a bug your tests would have let through to customers.

The check for this case creates EIGHT mutants of pricing.py (wrong formula, wrong
boundary, missing validation, missing rounding...). Your tests must:
    1. all PASS on the real, correct code
    2. between them, FAIL on every one of the eight mutants

The message tells you which kind of bug slipped past, but not how to catch it.
That part is the skill.

YOUR CASE
---------
In mission.py write as many test_*(p) functions as you need. Open pricing.py
first: it is given and correct.
"""

SOLUTION = '''def test_discount_basic(p):
    assert p.apply_discount(100, 10) == 90.0


def test_discount_zero_and_full(p):
    assert p.apply_discount(50, 0) == 50.0
    assert p.apply_discount(50, 100) == 0.0


def test_discount_rejects_bad_pct(p):
    for bad in (-5, 101):
        try:
            p.apply_discount(10, bad)
        except ValueError:
            continue
        raise AssertionError(f"pct={bad} should raise ValueError")


def test_basket_total(p):
    assert p.basket_total([(2.5, 2), (1.0, 3)]) == 8.0
    assert p.basket_total([]) == 0.0


def test_basket_rounding(p):
    assert p.basket_total([(0.1, 3)]) == 0.3


def test_basket_negative_qty(p):
    try:
        p.basket_total([(1.0, -1)])
    except ValueError:
        return
    raise AssertionError("a negative quantity should raise ValueError")


def test_loyalty_points(p):
    assert p.loyalty_points(99.99) == 99
    assert p.loyalty_points(100) == 200
    assert p.loyalty_points(9.99) == 9
'''

MUTANTS = [
    ("apply_discount returns the DISCOUNT AMOUNT instead of the new price",
     "round(price * (1 - pct / 100), 2)", "round(price * pct / 100, 2)"),
    ("a 0% discount is wrongly refused",
     "if not 0 <= pct <= 100:", "if not 0 < pct <= 100:"),
    ("discounts over 100% are wrongly allowed",
     "if not 0 <= pct <= 100:", "if pct < 0:"),
    ("negative quantities are wrongly accepted",
     "if qty < 0:", "if qty < -1_000_000:"),
    ("the basket total is no longer rounded",
     "return round(total, 2)", "return total"),
    ("the quantity is ignored (each item counted once)",
     "total += price * qty", "total += price"),
    ("a total of EXACTLY 100 no longer doubles the points",
     "if total >= 100:", "if total > 100:"),
    ("points are rounded up instead of counting whole pounds",
     "points = int(total)", "points = round(total)"),
]


def _module(name, src):
    mod = types.ModuleType(name)
    exec(compile(src, f"<{name}>", "exec"), mod.__dict__)
    return mod


def _run(test, module):
    try:
        test(module)
        return None
    except AssertionError as e:
        return f"AssertionError {e}".strip()
    except Exception as e:
        return f"{type(e).__name__}: {e}"


def check(m, t):
    import inspect
    from pathlib import Path

    tests = [(name, fn) for name, fn in vars(m).items()
             if name.startswith("test_") and callable(fn)]
    t.ok("write at least one test: a function whose name starts with test_", len(tests) > 0,
         "def test_something(p): assert p.apply_discount(100, 10) == 90.0")
    for name, fn in tests:
        params = list(inspect.signature(fn).parameters)
        t.ok(f"{name} must take exactly one argument, the pricing module (p)", len(params) == 1,
             f"def {name}(p): ...")

    src = (Path(m.__file__).parent / "pricing.py").read_text() if (Path(m.__file__).parent / "pricing.py").exists() \
        else (Path(__file__).parent / "pricing.py").read_text()
    correct = _module("pricing_correct", src)
    for name, fn in tests:
        err = _run(fn, correct)
        t.ok(f"{name} FAILS on the correct code ({err})", err is None,
             "The pricing code is right, so the expectation in your test must be wrong. Re-read the docstring.")

    survivors = []
    for desc, old, new in MUTANTS:
        if old not in src:
            continue
        mutant = _module("pricing_mutant", src.replace(old, new, 1))
        if all(_run(fn, mutant) is None for _name, fn in tests):
            survivors.append(desc)
    killed = len(MUTANTS) - len(survivors)
    t.ok(f"your tests caught {killed} of {len(MUTANTS)} planted bugs. Not caught: {survivors[0]}"
         if survivors else "all planted bugs caught", not survivors,
         "Add a test whose input would come out DIFFERENT under that bug. Boundaries and edges.")
