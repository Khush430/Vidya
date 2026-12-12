META = {
    "title": "BOSS CASE: The Speed Rebuild",
    "chapter": 8,
    "kind": "boss",
    "needs": ["numpy"],
    "concepts": ["vectorisation", "percentile", "corrcoef", "polyfit", "random generator",
                 "bincount", "ddof"],
    "story": (
        "Headquarters loved your Chapter 6 statistics toolkit, then ran it on ten million "
        "rows and went for lunch while it finished. Rebuild the whole toolkit in NumPy: "
        "same answers, no loops, and fast enough to run while they wait."
    ),
    "predict": {
        "code": "import numpy as np\nx = np.array([2, 4, 4, 4, 5, 5, 7, 9])\nprint(x.std(), round(x.std(ddof=1), 3))",
        "answer": "2.0 2.138",
        "explain": (
            "np.std divides by n by default: the POPULATION standard deviation, 2.0. "
            "ddof=1 ('delta degrees of freedom') divides by n - 1 instead: the SAMPLE "
            "standard deviation, 2.138. Careful: pandas' .std() uses ddof=1 by default, "
            "so the two libraries disagree unless you say which you mean."
        ),
    },
    "hints": [
        "describe: float(np.mean(v)), float(np.median(v)), float(np.std(v)), and so on. "
        "zscores: (v - v.mean()) / v.std(). iqr_outliers: q1, q3 = np.percentile(v, [25, 75]), "
        "then return v[(v < low) | (v > high)]. Use | for 'or' between masks, with brackets.",
        "correlation: np.corrcoef(xs, ys)[0, 1]. fit_line: slope, intercept = np.polyfit(xs, ys, 1). "
        "simulate_dice: rng = np.random.default_rng(seed); "
        "sums = rng.integers(1, 7, size=(n, 2)).sum(axis=1); "
        "then np.bincount(sums, minlength=13)[2:] counts the sums 2 to 12.",
    ],
    "variants": [
        {"id": "cov_formula", "label": "Fit the line from the covariance formula, no polyfit",
         "require": ["np.cov("], "forbid": ["polyfit", "lstsq"], "bonus": 15,
         "hint": "slope = np.cov(xs, ys, bias=True)[0, 1] / np.var(xs). bias=True divides by n "
                 "to match np.var. Then intercept = mean(ys) - slope * mean(xs): Case 27's "
                 "formula, now in one line each.",
         "example": '''
import numpy as np


def describe(values):
    v = np.asarray(values, dtype=float)
    return {"mean": float(v.mean()), "median": float(np.median(v)),
            "std": float(v.std()), "min": float(v.min()), "max": float(v.max())}


def zscores(values):
    v = np.asarray(values, dtype=float)
    return (v - v.mean()) / v.std()


def iqr_outliers(values):
    v = np.asarray(values, dtype=float)
    q1, q3 = np.percentile(v, [25, 75])
    iqr = q3 - q1
    return v[(v < q1 - 1.5 * iqr) | (v > q3 + 1.5 * iqr)]


def correlation(xs, ys):
    return float(np.corrcoef(xs, ys)[0, 1])


def fit_line(xs, ys):
    xs, ys = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
    slope = np.cov(xs, ys, bias=True)[0, 1] / np.var(xs)
    return float(slope), float(ys.mean() - slope * xs.mean())


def simulate_dice(n, seed):
    rng = np.random.default_rng(seed)
    sums = rng.integers(1, 7, size=(n, 2)).sum(axis=1)
    return np.bincount(sums, minlength=13)[2:]
'''},
        {"id": "lstsq", "label": "Fit the line with linear algebra: np.linalg.lstsq",
         "require": ["lstsq("], "bonus": 20,
         "hint": "Stack a column of x and a column of ones: A = np.column_stack([xs, np.ones_like(xs)]). "
                 "np.linalg.lstsq(A, ys, rcond=None)[0] solves for (slope, intercept). This is "
                 "how libraries fit models with many features at once.",
         "example": '''
import numpy as np


def describe(values):
    v = np.asarray(values, dtype=float)
    return {"mean": float(v.mean()), "median": float(np.median(v)),
            "std": float(v.std()), "min": float(v.min()), "max": float(v.max())}


def zscores(values):
    v = np.asarray(values, dtype=float)
    return (v - v.mean()) / v.std()


def iqr_outliers(values):
    v = np.asarray(values, dtype=float)
    q1, q3 = np.percentile(v, [25, 75])
    iqr = q3 - q1
    return v[(v < q1 - 1.5 * iqr) | (v > q3 + 1.5 * iqr)]


def correlation(xs, ys):
    return float(np.corrcoef(xs, ys)[0, 1])


def fit_line(xs, ys):
    xs, ys = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
    a = np.column_stack([xs, np.ones_like(xs)])
    slope, intercept = np.linalg.lstsq(a, ys, rcond=None)[0]
    return float(slope), float(intercept)


def simulate_dice(n, seed):
    rng = np.random.default_rng(seed)
    sums = rng.integers(1, 7, size=(n, 2)).sum(axis=1)
    return np.bincount(sums, minlength=13)[2:]
'''},
    ],
    "review": [
        {"q": "What does ddof=1 change in np.std?",
         "a": "It divides by n - 1 (sample) instead of n (population). pandas .std() uses ddof=1 by default; NumPy uses 0."},
        {"q": "How do you combine two masks with 'or' and 'and' in NumPy?",
         "a": "With | and &, and brackets around each comparison: x[(x < 1) | (x > 9)]. The words or/and do not work on arrays."},
        {"q": "Why might np.percentile's quartiles differ slightly from the median-of-halves method?",
         "a": "There are several valid quartile definitions. NumPy interpolates between values by default, so small samples can give slightly different fences."},
        {"q": "Why use np.random.default_rng(seed) instead of the global random functions?",
         "a": "It gives you your own reproducible generator, so results repeat exactly and nothing else in the program can disturb the sequence."},
    ],
}

LESSON = """
BOSS CASE - The Speed Rebuild
=============================

Rebuild your Chapter 6 toolkit in NumPy. Same ideas, a tiny fraction of the
code, and fast enough for ten million rows. The tests ban loops in the whole
file.

The translations
----------------
    Chapter 6, by hand                      NumPy
    sum(v) / len(v)                         v.mean()
    your median function                    np.median(v)
    your population std                     v.std()                (ddof=0, divide by n)
    your sample std                         v.std(ddof=1)          (divide by n - 1)
    your quartiles                          np.percentile(v, [25, 75])
    your correlation                        np.corrcoef(xs, ys)[0, 1]
    your least-squares line                 np.polyfit(xs, ys, 1)  -> [slope, intercept]

Two library differences you must know
-------------------------------------
1. ddof. NumPy's std divides by n; pandas' std divides by n - 1. Same data,
   different answers. Always know which one you are using, and say which in a report.
2. Quartiles. There are several valid definitions. np.percentile interpolates
   between values by default, so on a small dataset its fences can differ a
   little from Case 24's median-of-halves. Neither is wrong. This case uses NumPy's.

Combining masks
---------------
    v[(v < low) | (v > high)]       | means OR,  & means AND,  ~ means NOT

Each comparison needs its own brackets, because | binds tighter than <. The
words `or` and `and` do not work on arrays; they raise an error.

np.corrcoef returns a MATRIX
----------------------------
    np.corrcoef(xs, ys)  ->  [[1.   , 0.87],
                              [0.87 , 1.   ]]

Every variable against every other. The diagonal is each variable with itself
(always 1). You want the off-diagonal: [0, 1].

Simulation, vectorised
----------------------
    rng = np.random.default_rng(seed)          your own reproducible generator
    rolls = rng.integers(1, 7, size=(n, 2))    n rows of two dice. 7 is EXCLUDED
    sums = rolls.sum(axis=1)                   each row's total
    np.bincount(sums, minlength=13)            counts of 0, 1, 2, ... 12
    np.bincount(sums, minlength=13)[2:]        just the possible sums 2..12

A million rolls in one line, in milliseconds. Case 26 needed a loop and a dict.

YOUR CASE (no loops anywhere in the file)
-----------------------------------------
    describe(values)       -> {"mean", "median", "std" (population), "min", "max"} as floats
    zscores(values)        -> array of (x - mean) / population std
    iqr_outliers(values)   -> array of values outside the 1.5 x IQR fences (np.percentile)
    correlation(xs, ys)    -> Pearson r as a float
    fit_line(xs, ys)       -> (slope, intercept) as floats
    simulate_dice(n, seed) -> array of 11 counts: how often each sum 2..12 came up
"""

SOLUTION = '''import numpy as np


def describe(values):
    v = np.asarray(values, dtype=float)
    return {"mean": float(v.mean()), "median": float(np.median(v)),
            "std": float(v.std()), "min": float(v.min()), "max": float(v.max())}


def zscores(values):
    v = np.asarray(values, dtype=float)
    return (v - v.mean()) / v.std()


def iqr_outliers(values):
    v = np.asarray(values, dtype=float)
    q1, q3 = np.percentile(v, [25, 75])
    iqr = q3 - q1
    return v[(v < q1 - 1.5 * iqr) | (v > q3 + 1.5 * iqr)]


def correlation(xs, ys):
    return float(np.corrcoef(xs, ys)[0, 1])


def fit_line(xs, ys):
    slope, intercept = np.polyfit(xs, ys, 1)
    return float(slope), float(intercept)


def simulate_dice(n, seed):
    rng = np.random.default_rng(seed)
    sums = rng.integers(1, 7, size=(n, 2)).sum(axis=1)
    return np.bincount(sums, minlength=13)[2:]
'''


def check(m, t):
    import statistics
    import numpy as np

    data = [2, 4, 4, 4, 5, 5, 7, 9]
    d = t.has(m, "describe")(data)
    t.ok("describe must return a dict with mean, median, std, min and max",
         isinstance(d, dict) and sorted(d) == ["max", "mean", "median", "min", "std"],
         'Return {"mean": ..., "median": ..., "std": ..., "min": ..., "max": ...}')
    t.near("describe mean", d["mean"], 5.0)
    t.near("describe median", d["median"], 4.5)
    t.near("describe std", d["std"], statistics.pstdev(data),
           tip="POPULATION std: NumPy's default (ddof=0).")
    t.near("describe min", d["min"], 2.0)
    t.near("describe max", d["max"], 9.0)

    t.allclose("zscores", t.has(m, "zscores")(data), [-1.5, -0.5, -0.5, -0.5, 0, 0, 1, 2],
               tip="(v - v.mean()) / v.std()")

    vals = [10, 12, 11, 13, 12, 95, 11, 1]
    q1, q3 = np.percentile(vals, [25, 75])
    iqr = q3 - q1
    want = [v for v in vals if v < q1 - 1.5 * iqr or v > q3 + 1.5 * iqr]
    t.allclose("iqr_outliers", t.has(m, "iqr_outliers")(vals), want,
               tip="np.percentile(v, [25, 75]); keep v < low OR v > high: (v < low) | (v > high).")

    xs = [2, 5, 3, 8, 6, 9, 1, 7, 4, 10, 5, 8]
    ys = [14, 9, 12, 4, 8, 3, 16, 6, 10, 2, 11, 5]
    t.near("correlation", t.has(m, "correlation")(xs, ys), statistics.correlation(xs, ys),
           tip="np.corrcoef(xs, ys) is a matrix: take [0, 1].")

    line = t.has(m, "fit_line")
    ref = statistics.linear_regression([1, 2, 3, 4, 5, 6, 7, 8],
                                       [2.1, 3.9, 6.2, 7.8, 10.1, 12.2, 13.8, 16.1])
    got = line([1, 2, 3, 4, 5, 6, 7, 8], [2.1, 3.9, 6.2, 7.8, 10.1, 12.2, 13.8, 16.1])
    t.ok("fit_line must return (slope, intercept)", isinstance(got, tuple) and len(got) == 2,
         "return slope, intercept")
    t.near("fit_line slope", got[0], ref.slope, tip="np.polyfit(xs, ys, 1) gives [slope, intercept].")
    t.near("fit_line intercept", got[1], ref.intercept)

    sim = t.has(m, "simulate_dice")
    counts = sim(60000, 7)
    t.eq("simulate_dice gives one count per sum 2..12", len(counts), 11,
         "np.bincount(sums, minlength=13)[2:]")
    t.eq("simulate_dice counts every roll", int(np.sum(counts)), 60000)
    t.allclose("simulate_dice is reproducible", sim(60000, 7), counts,
               tip="Create np.random.default_rng(seed) inside the function.")
    t.ok("different seeds give different results", list(sim(60000, 8)) != list(counts),
         "Pass the seed to default_rng.")
    p7 = counts[5] / 60000
    t.ok(f"a 7 should come up about 1/6 of the time (got {p7:.4f})", abs(p7 - 1 / 6) < 0.01,
         "rng.integers(1, 7, ...) gives 1 to 6. The 7 is excluded.")
    t.eq("no impossible sums", int(counts[0] > 0 and counts[-1] > 0), 1,
         "Both 2 and 12 should appear in 60,000 rolls.")

    t.no_loops(m, tip="Every function is a few array operations. No loops anywhere.")
