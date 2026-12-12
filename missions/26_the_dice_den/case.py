import random

META = {
    "title": "The Dice Den",
    "chapter": 6,
    "kind": "case",
    "concepts": ["probability", "simulation", "random seeds", "reproducibility",
                 "law of large numbers", "chi-square"],
    "story": (
        "A back-room gambling den is suspected of using loaded dice. To prove anything "
        "you first need to know, precisely, what FAIR dice look like. You will work it "
        "out two ways: by exact counting, and by simulating hundreds of thousands of "
        "rolls. When the two agree, you can trust your simulation, and a simulation "
        "can answer questions that exact counting cannot."
    ),
    "predict": {
        "code": "import random\na = random.Random(42)\nb = random.Random(42)\nprint(a.randint(1, 100) == b.randint(1, 100))",
        "answer": "True",
        "explain": (
            "Computer randomness is a deterministic sequence that only LOOKS random. Two "
            "generators started from the same seed produce exactly the same sequence, so "
            "the comparison is True. Seeds are how data scientists make random experiments "
            "reproducible: anyone who reruns your analysis gets your exact numbers."
        ),
    },
    "hints": [
        "roll_two(rng) returns (rng.randint(1, 6), rng.randint(1, 6)): always use the rng "
        "you were given, never the global random module. simulate: rng = random.Random(seed), "
        "then n times: add up a roll and tally the sum in a dict.",
        "exact_two_dice: loop a over 1..6 and b over 1..6 (that is 36 outcomes) and count "
        "how many have a + b == target; divide by 36. chi_square: "
        "sum((o - e) ** 2 / e for o, e in zip(observed, expected)).",
    ],
    "variants": [
        {"id": "counter", "label": "Tally the simulated sums with collections.Counter",
         "require": ["Counter"], "bonus": 10,
         "hint": "Counter(sum(roll_two(rng)) for _ in range(n)), wrapped in dict(...).",
         "example": '''
import random
from collections import Counter


def roll_two(rng):
    return (rng.randint(1, 6), rng.randint(1, 6))


def simulate(n, seed):
    rng = random.Random(seed)
    return dict(Counter(sum(roll_two(rng)) for _ in range(n)))


def estimate(counts, target):
    total = sum(counts.values())
    if total == 0:
        return 0.0
    return counts.get(target, 0) / total


def exact_two_dice(target):
    hits = 0
    for a in range(1, 7):
        for b in range(1, 7):
            if a + b == target:
                hits += 1
    return hits / 36


def chi_square(observed, expected):
    return sum((o - e) ** 2 / e for o, e in zip(observed, expected))
'''},
        {"id": "nested_comprehension", "label": "Count the exact outcomes with ONE nested comprehension",
         "require_re": [r"\bfor\b[^\n]*\bfor\b"], "bonus": 15,
         "hint": "sum(1 for a in range(1, 7) for b in range(1, 7) if a + b == target) / 36. "
                 "Two for-clauses in one line: read them left to right like nested loops.",
         "example": '''
import random


def roll_two(rng):
    return (rng.randint(1, 6), rng.randint(1, 6))


def simulate(n, seed):
    rng = random.Random(seed)
    counts = {}
    for _ in range(n):
        a, b = roll_two(rng)
        counts[a + b] = counts.get(a + b, 0) + 1
    return counts


def estimate(counts, target):
    total = sum(counts.values())
    if total == 0:
        return 0.0
    return counts.get(target, 0) / total


def exact_two_dice(target):
    return sum(1 for a in range(1, 7) for b in range(1, 7) if a + b == target) / 36


def chi_square(observed, expected):
    total = 0
    for o, e in zip(observed, expected):
        total += (o - e) ** 2 / e
    return total
'''},
    ],
    "review": [
        {"q": "Why do data scientists set a random seed?",
         "a": "So a 'random' experiment is reproducible: the same seed always gives the same sequence, so anyone can rerun the analysis and get identical numbers."},
        {"q": "What does the law of large numbers say?",
         "a": "As you repeat a random experiment more times, the observed frequency gets closer and closer to the true probability."},
        {"q": "What is the probability that two fair dice sum to 7, and why?",
         "a": "6/36 = 1/6. Of the 36 equally likely (a, b) outcomes, six add to 7: (1,6), (2,5), (3,4), (4,3), (5,2), (6,1)."},
        {"q": "What does a large chi-square value tell you?",
         "a": "The observed counts are far from what you expected, beyond what chance usually produces. Chapter 11 turns it into a formal p-value."},
    ],
}

LESSON = """
LESSON 26 - Probability, by counting and by simulating
======================================================

Probability: how often, out of all the possibilities
----------------------------------------------------
Two dice make 6 x 6 = 36 equally likely outcomes. How many of them sum to 7?

    (1,6) (2,5) (3,4) (4,3) (5,2) (6,1)     ->  6 of 36  ->  1/6, about 16.7%

    sum to 2?   only (1,1)                  ->  1/36
    sum to 13?  impossible                  ->  0

Counting every outcome gives the EXACT answer. That works for dice. It does not
work for "will this delivery arrive late?", where nobody can list every outcome.

Simulation: let the computer play it out
----------------------------------------
Roll the dice a hundred thousand times and count. The fraction that came up 7
will be very close to 1/6. This is called a Monte Carlo simulation, and it is how
data scientists answer probability questions that are too messy to solve on paper.

The law of large numbers
------------------------
    100 rolls       you might see 7 come up 12% of the time
    10,000 rolls    about 16.5%
    1,000,000 rolls about 16.67%

More trials, closer to the truth. Small samples are noisy. That is why "we
tried it on 20 customers and it worked" should make you nervous.

Seeds: randomness you can reproduce
-----------------------------------
Computer randomness is a fixed sequence that only looks random. The SEED picks
where in the sequence you start:

    rng = random.Random(42)      # your own private generator, seeded
    rng.randint(1, 6)            # same seed, same rolls, every time

Pass that rng into your functions instead of using the global random module.
Then a test (or a colleague) can rerun your experiment and get identical
numbers. Every serious analysis and every ML model you train will have a seed.

Is it loaded? The chi-square statistic
--------------------------------------
Compare what you OBSERVED with what a fair process would EXPECT:

    chi_square = sum( (observed - expected)^2 / expected )

Near 0: the data looks just like fair dice. Large: the gaps between observed
and expected are bigger than chance usually produces. In Chapter 11 you will
turn this number into a p-value and a formal verdict.

YOUR CASE
---------
    roll_two(rng)                -> (a, b): two rolls using the rng you were given
    simulate(n, seed)            -> {sum: count} over n rolls, with random.Random(seed)
    estimate(counts, target)     -> fraction of rolls that hit target (0.0 if no rolls)
    exact_two_dice(target)       -> exact probability, by counting all 36 outcomes
    chi_square(observed, expected) -> sum of (o - e) ** 2 / e
"""

SOLUTION = '''import random


def roll_two(rng):
    return (rng.randint(1, 6), rng.randint(1, 6))


def simulate(n, seed):
    rng = random.Random(seed)
    counts = {}
    for _ in range(n):
        a, b = roll_two(rng)
        counts[a + b] = counts.get(a + b, 0) + 1
    return counts


def estimate(counts, target):
    total = sum(counts.values())
    if total == 0:
        return 0.0
    return counts.get(target, 0) / total


def exact_two_dice(target):
    hits = 0
    for a in range(1, 7):
        for b in range(1, 7):
            if a + b == target:
                hits += 1
    return hits / 36


def chi_square(observed, expected):
    total = 0
    for o, e in zip(observed, expected):
        total += (o - e) ** 2 / e
    return total
'''


def check(m, t):
    roll = t.has(m, "roll_two")
    sim = t.has(m, "simulate")
    est = t.has(m, "estimate")
    exact = t.has(m, "exact_two_dice")
    chi = t.has(m, "chi_square")

    r = roll(random.Random(1))
    t.ok("roll_two should return a pair", isinstance(r, tuple) and len(r) == 2,
         "return (first_roll, second_roll)")
    t.ok("each die is between 1 and 6", all(isinstance(v, int) and 1 <= v <= 6 for v in r),
         "rng.randint(1, 6) includes both 1 and 6.")
    a, b = random.Random(9), random.Random(9)
    t.eq("roll_two must use the rng it is given",
         [roll(a) for _ in range(20)], [roll(b) for _ in range(20)],
         "Use rng.randint, not random.randint. Same seed must mean same rolls.")

    counts = sim(1000, 42)
    t.ok("simulate should return a dict", isinstance(counts, dict), "Tally sums in a dict.")
    t.eq("simulate counts every roll", sum(counts.values()), 1000, "One tally per roll.")
    t.ok("sums are between 2 and 12", all(2 <= k <= 12 for k in counts),
         "Two dice can only sum to 2 through 12.")
    t.eq("simulate is reproducible", sim(1000, 42), counts,
         "Create random.Random(seed) INSIDE simulate, so the same seed repeats exactly.")
    t.ok("different seeds give different results", sim(1000, 7) != counts,
         "Pass the seed into random.Random(seed).")

    big = sim(60000, 3)
    t.ok(f"with 60,000 rolls, a 7 should come up about 1/6 of the time "
         f"(got {est(big, 7):.4f})", abs(est(big, 7) - 1 / 6) < 0.01,
         "The law of large numbers: lots of rolls, close to the true probability.")

    t.near("estimate", est({7: 3, 2: 1}, 7), 0.75, tip="3 hits out of 4 rolls.")
    t.near("estimate of a sum never seen", est({2: 5}, 7), 0.0, tip="Use counts.get(target, 0).")
    t.near("estimate with no rolls at all", est({}, 7), 0.0, tip="Zero rolls: return 0.0, do not divide by zero.")

    t.near("exact P(7)", exact(7), 6 / 36, tip="Six of the 36 outcomes sum to 7.")
    t.near("exact P(2)", exact(2), 1 / 36, tip="Only (1, 1).")
    t.near("exact P(12)", exact(12), 1 / 36, tip="Only (6, 6).")
    t.near("exact P(13)", exact(13), 0.0, tip="Impossible with two dice.")
    t.near("all exact probabilities sum to 1", sum(exact(s) for s in range(2, 13)), 1.0,
           tip="Every outcome has to land on some sum.")
    t.ok("the simulation agrees with the exact answer",
         abs(est(big, 7) - exact(7)) < 0.01, "Simulation and counting should match.")

    t.near("chi_square", chi([10, 20], [15, 15]), 25 / 15 + 25 / 15,
           tip="(10-15)^2/15 + (20-15)^2/15")
    t.near("chi_square of a perfect match", chi([5, 5, 5], [5, 5, 5]), 0.0,
           tip="Observed equals expected: no gap at all.")
