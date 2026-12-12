import statistics

META = {
    "title": "The Spread of Crime",
    "chapter": 6,
    "kind": "case",
    "concepts": ["variance", "standard deviation", "sample vs population",
                 "quartiles", "IQR", "outliers", "z-scores"],
    "story": (
        "Two districts both average 20 incidents a week. In the north it is 19, 20, "
        "21, every single week. In the south it swings from 2 to 41. Same average, "
        "completely different places to live. The average tells you where the centre "
        "is. You need a second number for how wild it gets."
    ),
    "predict": {
        "code": "a = [20, 20, 20, 20]\nb = [5, 35, 5, 35]\nprint(sum(a) / 4 == sum(b) / 4)",
        "answer": "True",
        "explain": (
            "Both lists have a mean of exactly 20, so the comparison is True. Yet a never "
            "moves and b swings by 30 every week. The mean cannot see that difference. "
            "Variance and standard deviation exist precisely to measure it."
        ),
    },
    "hints": [
        "variance: m = mean; squared distances (x - m) ** 2; add them up; divide by n "
        "for a population, or by n - 1 for a sample. With sample=True and fewer than two "
        "values, raise ValueError. std_dev is just variance ** 0.5.",
        "quartiles: sort; mid = n // 2; lower = ordered[:mid]; upper = ordered[mid:] if n "
        "is even, otherwise ordered[mid + 1:]. Q1 is the median of lower, Q3 the median of "
        "upper. Outlier fences: Q1 - 1.5 * IQR and Q3 + 1.5 * IQR.",
    ],
    "variants": [
        {"id": "statistics_module", "label": "Use statistics.pvariance / variance / pstdev / stdev",
         "require": ["statistics."], "bonus": 10,
         "hint": "pvariance and pstdev are the population versions (divide by n). variance "
                 "and stdev are the sample versions (divide by n - 1). The p means population.",
         "example": '''
import statistics


def variance(values, sample=False):
    if sample:
        if len(values) < 2:
            raise ValueError("need at least two values for a sample variance")
        return statistics.variance(values)
    return statistics.pvariance(values)


def std_dev(values, sample=False):
    if sample:
        if len(values) < 2:
            raise ValueError("need at least two values for a sample variance")
        return statistics.stdev(values)
    return statistics.pstdev(values)


def _median(ordered):
    n = len(ordered)
    mid = n // 2
    if n % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def quartiles(values):
    ordered = sorted(values)
    n = len(ordered)
    mid = n // 2
    lower = ordered[:mid]
    upper = ordered[mid:] if n % 2 == 0 else ordered[mid + 1:]
    return (_median(lower), _median(ordered), _median(upper))


def iqr_outliers(values):
    q1, _q2, q3 = quartiles(values)
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return [v for v in values if v < low or v > high]


def z_scores(values):
    m = statistics.mean(values)
    s = statistics.pstdev(values)
    return [round((x - m) / s, 2) for x in values]
'''},
        {"id": "math_sqrt", "label": "Take the square root with math.sqrt instead of ** 0.5",
         "require": ["math.sqrt("], "bonus": 5,
         "hint": "import math, then math.sqrt(variance(values, sample)). Same number, and "
                 "the intent reads more clearly.",
         "example": '''
import math


def _mean(values):
    return sum(values) / len(values)


def variance(values, sample=False):
    n = len(values)
    if sample and n < 2:
        raise ValueError("need at least two values for a sample variance")
    m = _mean(values)
    squared = sum((x - m) ** 2 for x in values)
    return squared / (n - 1 if sample else n)


def std_dev(values, sample=False):
    return math.sqrt(variance(values, sample))


def _median(ordered):
    n = len(ordered)
    mid = n // 2
    if n % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def quartiles(values):
    ordered = sorted(values)
    n = len(ordered)
    mid = n // 2
    lower = ordered[:mid]
    upper = ordered[mid:] if n % 2 == 0 else ordered[mid + 1:]
    return (_median(lower), _median(ordered), _median(upper))


def iqr_outliers(values):
    q1, _q2, q3 = quartiles(values)
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return [v for v in values if v < low or v > high]


def z_scores(values):
    m = _mean(values)
    s = std_dev(values)
    return [round((x - m) / s, 2) for x in values]
'''},
    ],
    "review": [
        {"q": "Why do we square the distances from the mean when computing variance?",
         "a": "So negative and positive distances do not cancel out, and so big deviations count for much more than small ones."},
        {"q": "When do you divide by n - 1 instead of n?",
         "a": "When your data is a SAMPLE and you want to estimate the spread of the whole population. A sample sits closer to its own mean, so dividing by n underestimates the spread."},
        {"q": "What is the IQR outlier rule?",
         "a": "Anything below Q1 - 1.5 x IQR or above Q3 + 1.5 x IQR, where IQR = Q3 - Q1."},
        {"q": "What does a z-score of -2 mean?",
         "a": "The value is 2 standard deviations BELOW the mean. Unusual: in roughly bell-shaped data only about 2.5% of values are that low."},
    ],
}

LESSON = """
LESSON 24 - How spread out is it?
=================================

Two districts both average 20 incidents a week:

    north:  19  20  21  20  20       calm and predictable
    south:   2  41   5  38  14       chaos

The mean is identical. The places are not. You need a number for SPREAD.

Variance: the average squared distance from the mean
----------------------------------------------------
    data = [2, 4, 4, 4, 5, 5, 7, 9]           mean = 5

    distance from mean:  -3 -1 -1 -1  0  0  2  4
    squared:              9  1  1  1  0  0  4 16     total = 32

    variance = 32 / 8 = 4

Why square? Two reasons. Distances below the mean are negative and would
cancel the positive ones out to zero. And squaring makes a big miss count for
far more than a small one.

Standard deviation: variance, back in normal units
--------------------------------------------------
Variance is in squared units ("incidents squared" means nothing to anyone).
Take the square root and you are back in incidents:

    std = 4 ** 0.5 = 2.0       "a typical week is about 2 incidents from the average"

Population or sample? The n - 1 question
----------------------------------------
    divide by n        if you have EVERY value (the whole population)
    divide by n - 1    if you have a SAMPLE and want the population's spread

A sample tends to sit a little closer to its own mean than to the true mean, so
dividing by n underestimates the spread slightly. Dividing by n - 1 corrects
it. In practice you nearly always have a sample. (pandas' .std() uses n - 1 by
default; NumPy's np.std uses n. That surprise catches professionals.)

Quartiles and the IQR: spread that ignores the extremes
-------------------------------------------------------
Sort the data and cut it into four equal piles:

    Q1  the median of the LOWER half     25% of values are below it
    Q2  the median of everything
    Q3  the median of the UPPER half     75% of values are below it

    IQR = Q3 - Q1      the range covered by the middle half of the data

For an odd count, the middle value belongs to neither half. Like the median, the
IQR barely moves when one extreme value appears. That makes it the robust way to
FLAG outliers:

    too low:   below Q1 - 1.5 * IQR
    too high:  above Q3 + 1.5 * IQR

This is exactly what the whiskers on a box plot show.

Z-scores: how unusual is this one value?
----------------------------------------
    z = (x - mean) / std

z = 0 is perfectly average. z = 2 is two standard deviations above. In
roughly bell-shaped data about 68% of values fall within 1, 95% within 2, and
99.7% within 3. A z-score lets you compare things measured in completely
different units: a score of +2.1 is unusual whether it is pounds or minutes.

YOUR CASE
---------
By hand, no statistics module:

    variance(values, sample=False)  population (divide by n) or sample (n - 1);
                                    ValueError for a sample of fewer than 2 values
    std_dev(values, sample=False)   the square root of the variance
    quartiles(values)               (Q1, Q2, Q3) using the median of each half;
                                    for an odd count leave the middle value out of both
    iqr_outliers(values)            values beyond the 1.5 x IQR fences, original order
    z_scores(values)                (x - mean) / population std, each rounded to 2 dp
"""

SOLUTION = '''def _mean(values):
    return sum(values) / len(values)


def variance(values, sample=False):
    n = len(values)
    if sample and n < 2:
        raise ValueError("need at least two values for a sample variance")
    m = _mean(values)
    squared = sum((x - m) ** 2 for x in values)
    return squared / (n - 1 if sample else n)


def std_dev(values, sample=False):
    return variance(values, sample) ** 0.5


def _median(ordered):
    n = len(ordered)
    mid = n // 2
    if n % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def quartiles(values):
    ordered = sorted(values)
    n = len(ordered)
    mid = n // 2
    lower = ordered[:mid]
    upper = ordered[mid:] if n % 2 == 0 else ordered[mid + 1:]
    return (_median(lower), _median(ordered), _median(upper))


def iqr_outliers(values):
    q1, _q2, q3 = quartiles(values)
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return [v for v in values if v < low or v > high]


def z_scores(values):
    m = _mean(values)
    s = std_dev(values)
    return [round((x - m) / s, 2) for x in values]
'''

DATA = [2, 4, 4, 4, 5, 5, 7, 9]


def check(m, t):
    var = t.has(m, "variance")
    std = t.has(m, "std_dev")
    quart = t.has(m, "quartiles")
    outl = t.has(m, "iqr_outliers")
    zs = t.has(m, "z_scores")

    t.near("population variance", var(DATA), statistics.pvariance(DATA),
           tip="Average squared distance from the mean, dividing by n. Should be 4.")
    t.near("sample variance", var(DATA, sample=True), statistics.variance(DATA),
           tip="Same, but divide by n - 1.")
    t.near("variance of identical values", var([7, 7, 7]), 0.0, tip="No spread at all.")
    t.raises("sample variance of one value", lambda: var([5], sample=True), ValueError,
             "n - 1 would be 0: raise ValueError for a sample of fewer than 2.")

    t.near("population std", std(DATA), statistics.pstdev(DATA), tip="Square root of the variance: 2.0.")
    t.near("sample std", std(DATA, sample=True), statistics.stdev(DATA), tip="Root of the sample variance.")

    q = quart([1, 2, 3, 4, 5, 6, 7, 8])
    t.ok("quartiles must return three numbers", isinstance(q, tuple) and len(q) == 3,
         "Return a tuple (Q1, Q2, Q3).")
    for got, want, name in zip(q, (2.5, 4.5, 6.5), ("Q1", "Q2", "Q3")):
        t.near(f"{name} of 1..8", got, want, tip="Even count: lower half [1,2,3,4], upper [5,6,7,8].")
    q = quart([1, 2, 3, 4, 5, 6, 7, 8, 9])
    for got, want, name in zip(q, (2.5, 5, 7.5), ("Q1", "Q2", "Q3")):
        t.near(f"{name} of 1..9", got, want,
               tip="Odd count: the middle value 5 belongs to NEITHER half.")
    shuffled = [7, 1, 5, 3, 8, 2, 6, 4]
    q = quart(shuffled)
    t.near("quartiles of unsorted data", q[0], 2.5, tip="Sort the values first.")

    t.eq("iqr_outliers", outl([10, 12, 11, 13, 12, 95, 11, 1]), [95, 1],
         "Q1 10.5, Q3 12.5, IQR 2: fences at 7.5 and 15.5. Keep the original order.")
    t.eq("iqr_outliers none", outl([1, 2, 3, 4, 5, 6, 7, 8]), [], "Nothing extreme here.")

    t.eq("z_scores", zs(DATA), [-1.5, -0.5, -0.5, -0.5, 0.0, 0.0, 1.0, 2.0],
         "(x - mean) / population std, rounded to 2 dp.")
