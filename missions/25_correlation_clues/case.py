import statistics

META = {
    "title": "Correlation Clues",
    "chapter": 6,
    "kind": "case",
    "concepts": ["covariance", "Pearson correlation", "Spearman correlation",
                 "ranks", "correlation vs causation"],
    "story": (
        "The Commissioner has a theory: more street lights, fewer burglaries. The data "
        "from twelve streets seems to agree. Before anyone signs off on a million-pound "
        "lighting budget, you need to measure how strongly the two move together, and "
        "then ask the uncomfortable question: does one actually CAUSE the other?"
    ),
    "predict": {
        "code": "xs = [1, 2, 3, 4]\nys = [10, 20, 30, 40]\nzs = [40, 30, 20, 10]\n# correlation(xs, ys) is 1.0\n# what is correlation(xs, zs)?",
        "answer": "-1.0",
        "explain": (
            "zs falls in a perfectly straight line as xs rises, so the correlation is "
            "exactly -1.0. Correlation runs from -1 (perfect opposite) through 0 (no "
            "straight-line relationship) to +1 (perfect together). The sign is the "
            "direction; the size is the strength."
        ),
    },
    "hints": [
        "covariance: mean of (x - mx) * (y - my) over the pairs, using zip(xs, ys). "
        "Divide by n, or by n - 1 when sample=True. correlation = covariance divided by "
        "(std of xs * std of ys), all using the SAME divisor, so it cancels out.",
        "Raise ValueError if the lengths differ or either list is constant (std of 0). "
        "spearman: replace each value by its rank (1 = smallest), using "
        "sorted(values).index(v) + 1, then return correlation(rank_x, rank_y).",
    ],
    "variants": [
        {"id": "statistics_module", "label": "Use statistics.correlation and statistics.covariance",
         "require": ["statistics.correlation("], "bonus": 10,
         "hint": "statistics.covariance is the SAMPLE version. statistics.correlation "
                 "raises StatisticsError, which is a kind of ValueError, so your error "
                 "handling still holds.",
         "example": '''
import statistics


def covariance(xs, ys, sample=False):
    if len(xs) != len(ys):
        raise ValueError("xs and ys must be the same length")
    n = len(xs)
    cov = statistics.covariance(xs, ys)
    return cov if sample else cov * (n - 1) / n


def correlation(xs, ys):
    if len(xs) != len(ys):
        raise ValueError("xs and ys must be the same length")
    return statistics.correlation(xs, ys)


def strength(r):
    size = abs(r)
    if size < 0.1:
        return "none"
    word = "strong" if size >= 0.7 else "moderate" if size >= 0.4 else "weak"
    direction = "positive" if r > 0 else "negative"
    return f"{word} {direction}"


def _ranks(values):
    ordered = sorted(values)
    return [ordered.index(v) + 1 for v in values]


def spearman(xs, ys):
    return correlation(_ranks(xs), _ranks(ys))
'''},
    ],
    "review": [
        {"q": "What does a correlation of 0 mean, and what does it NOT mean?",
         "a": "No STRAIGHT-LINE relationship. It does not mean no relationship: a perfect U-shape can have a correlation near 0."},
        {"q": "Why does correlation not prove causation?",
         "a": "Both things may be driven by a third factor (a confounder), or the cause may run the other way. Ice cream sales and drownings both rise in summer."},
        {"q": "When is Spearman correlation better than Pearson?",
         "a": "When the relationship is consistently up or down but curved, or when outliers would distort Pearson. Spearman uses ranks, so it measures 'do they move in the same order?'."},
        {"q": "How do you read r = -0.82?",
         "a": "A strong negative relationship: as one goes up, the other tends to go down, fairly consistently."},
    ],
}

LESSON = """
LESSON 25 - Do these move together?
===================================

Covariance: do they rise and fall together?
-------------------------------------------
For each pair (x, y), ask: is x above or below ITS average, and is y above or
below ITS average?

    both above, or both below    ->  (x - mx) * (y - my) is POSITIVE
    one above, one below         ->  the product is NEGATIVE

Average those products and you get the covariance. Positive means they tend to
move together; negative means they move in opposite directions.

    covariance = sum((x - mx) * (y - my)) / n      (n - 1 for a sample)

The problem: its size depends on the units. Measure in pence instead of pounds
and the covariance becomes 100 times bigger. You cannot say whether 340 is a
lot.

Correlation: covariance on a fixed scale
----------------------------------------
Divide by both standard deviations and the units cancel out:

    r = covariance(x, y) / (std(x) * std(y))

Now r is always between -1 and +1:

    +1.0   perfect straight line, rising together
     0.0   no straight-line relationship
    -1.0   perfect straight line, one rises as the other falls

A rough guide to the size (field conventions vary, so treat these as words, not law):
    0.7 or more strong,  0.4 or more moderate,  0.1 or more weak,  below that none

Two things correlation CANNOT do
--------------------------------
1. It only sees STRAIGHT lines. y = x squared over -3..3 is a perfect U-shape
   with a correlation of 0. Always plot your data.
2. It never proves CAUSE. Ice cream sales and drownings are strongly correlated.
   Ice cream does not cause drowning: hot weather drives both. That hidden third
   factor is called a CONFOUNDER. More street lights and fewer burglaries? Maybe
   the lights work. Or maybe wealthier streets have both more lights and more
   locks. Correlation tells you where to look, never what you will find.

Spearman: correlation on RANKS
------------------------------
Replace every value with its rank (1 = smallest) and then compute the ordinary
correlation of the ranks.

    xs = [1, 2, 3, 4, 5]
    ys = [1, 4, 9, 16, 25]       always going up, but curving

    Pearson   ~ 0.98     not quite 1: the points are not on a straight line
    Spearman  = 1.0      perfect: every step up in x is a step up in y

Spearman asks "do they move in the same ORDER?", which also makes it resistant
to one wild outlier. When a relationship is consistently up or down but not a
straight line, Spearman is the honest measure.

YOUR CASE
---------
By hand, no statistics module:

    covariance(xs, ys, sample=False)  average product of deviations (n, or n - 1)
    correlation(xs, ys)               Pearson r. ValueError if the lengths differ
                                      or either list is constant
    strength(r)                       "strong positive", "moderate negative",
                                      "weak positive"... or "none"
    spearman(xs, ys)                  Pearson correlation of the ranks (assume no ties)
"""

SOLUTION = '''def _mean(values):
    return sum(values) / len(values)


def covariance(xs, ys, sample=False):
    if len(xs) != len(ys):
        raise ValueError("xs and ys must be the same length")
    n = len(xs)
    mx, my = _mean(xs), _mean(ys)
    total = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return total / (n - 1 if sample else n)


def _std(values):
    m = _mean(values)
    return (sum((v - m) ** 2 for v in values) / len(values)) ** 0.5


def correlation(xs, ys):
    if len(xs) != len(ys):
        raise ValueError("xs and ys must be the same length")
    sx, sy = _std(xs), _std(ys)
    if sx == 0 or sy == 0:
        raise ValueError("correlation is undefined for a constant series")
    return covariance(xs, ys) / (sx * sy)


def strength(r):
    size = abs(r)
    if size < 0.1:
        return "none"
    word = "strong" if size >= 0.7 else "moderate" if size >= 0.4 else "weak"
    direction = "positive" if r > 0 else "negative"
    return f"{word} {direction}"


def _ranks(values):
    ordered = sorted(values)
    return [ordered.index(v) + 1 for v in values]


def spearman(xs, ys):
    return correlation(_ranks(xs), _ranks(ys))
'''

LIGHTS = [2, 5, 3, 8, 6, 9, 1, 7, 4, 10, 5, 8]
BURGLARIES = [14, 9, 12, 4, 8, 3, 16, 6, 10, 2, 11, 5]


def check(m, t):
    cov = t.has(m, "covariance")
    corr = t.has(m, "correlation")
    strength = t.has(m, "strength")
    spear = t.has(m, "spearman")

    xs = [1, 2, 3, 4, 5]
    ys = [2, 4, 5, 4, 5]
    pop_cov = statistics.covariance(xs, ys) * (len(xs) - 1) / len(xs)
    t.near("population covariance", cov(xs, ys), pop_cov,
           tip="Average of (x - mean_x) * (y - mean_y), dividing by n.")
    t.near("sample covariance", cov(xs, ys, sample=True), statistics.covariance(xs, ys),
           tip="Same sum, divided by n - 1.")
    t.raises("covariance of different lengths", lambda: cov([1, 2], [1]), ValueError,
             "The lists must pair up one-to-one.")

    t.near("perfect positive", corr([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
    t.near("perfect negative", corr([1, 2, 3, 4], [40, 30, 20, 10]), -1.0)
    t.near("correlation matches statistics.correlation", corr(xs, ys),
           statistics.correlation(xs, ys), tip="covariance / (std_x * std_y), same divisor throughout.")
    t.near("lights vs burglaries", corr(LIGHTS, BURGLARIES),
           statistics.correlation(LIGHTS, BURGLARIES))
    t.raises("correlation with a constant list", lambda: corr([1, 2, 3], [5, 5, 5]), ValueError,
             "A constant list has std 0, so r would divide by zero. Raise ValueError.")
    t.raises("correlation of different lengths", lambda: corr([1, 2, 3], [1, 2]), ValueError,
             "Check the lengths first.")

    t.eq("strength strong positive", strength(0.85), "strong positive", "0.7 or more is strong.")
    t.eq("strength strong negative", strength(-0.92), "strong negative", "The sign gives the direction.")
    t.eq("strength moderate", strength(0.5), "moderate positive", "0.4 to 0.7 is moderate.")
    t.eq("strength weak", strength(-0.2), "weak negative", "0.1 to 0.4 is weak.")
    t.eq("strength none", strength(0.05), "none", "Below 0.1 in size: no straight-line relationship.")
    t.eq("strength boundary 0.7", strength(0.7), "strong positive", "0.7 itself counts as strong.")
    t.eq("strength boundary 0.4", strength(-0.4), "moderate negative", "0.4 itself counts as moderate.")

    squares = [1, 4, 9, 16, 25]
    t.near("spearman on a curve that always rises", spear([1, 2, 3, 4, 5], squares), 1.0,
           tip="Ranks of both lists are 1,2,3,4,5, so their correlation is exactly 1.")
    t.ok("pearson is NOT 1 on that curve", corr([1, 2, 3, 4, 5], squares) < 0.999,
         "Pearson only sees straight lines, so the curve costs it a little.")
    t.near("spearman reversed", spear([1, 2, 3, 4], [9, 7, 4, 1]), -1.0,
           tip="Perfectly opposite ORDER gives -1.")
    t.near("spearman resists an outlier", spear([1, 2, 3, 4, 5], [1, 2, 3, 4, 1000]), 1.0,
           tip="1000 is still just rank 5. Ranks do not care how big it is.")
