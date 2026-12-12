META = {
    "title": "How Sure Are We?",
    "chapter": 11,
    "kind": "case",
    "needs": ["numpy", "scipy"],
    "concepts": ["confidence interval", "t distribution", "margin of error", "bootstrap",
                 "sample size"],
    "story": (
        "The response-time target is 9.5 minutes. Your 12 calls average 11.3. The "
        "Commissioner wants a yes or no: are we slower than target? A single number cannot "
        "answer that honestly. A RANGE can: 'we are 95% confident the true average is "
        "between X and Y'. If the whole range sits above 9.5, the answer is yes."
    ),
    "predict": {
        "code": "# A survey reports: 52% will vote yes, margin of error +/- 4 points.\n# Can you conclude that a MAJORITY will vote yes? (yes / no)",
        "answer": "no",
        "explain": (
            "The interval runs from 48% to 56%, and it includes values below 50%. The data is "
            "consistent with a majority AND with a minority, so you cannot conclude a "
            "majority. When an interval straddles the line you care about, the honest answer "
            "is 'inconclusive'."
        ),
    },
    "hints": [
        "mean_ci: n = len(v); m = v.mean(); se = v.std(ddof=1) / sqrt(n); "
        "t_crit = stats.t.ppf((1 + confidence) / 2, df=n - 1); return (m - t_crit * se, m + t_crit * se). "
        "proportion_ci: p = successes / n; z = stats.norm.ppf((1 + confidence) / 2); "
        "p plus or minus z * sqrt(p * (1 - p) / n).",
        "bootstrap_ci: rng.choice(values, size=(n_boot, len(values)), replace=True).mean(axis=1), "
        "then np.percentile at (1 - c) / 2 * 100 and (1 + c) / 2 * 100. required_sample_size: "
        "ceil((z * std / margin) ** 2). interpret: 'above' if low > target, 'below' if high < "
        "target, otherwise 'inconclusive'.",
    ],
    "variants": [
        {"id": "scipy_interval", "label": "Get the mean's interval straight from stats.t.interval",
         "require": ["t.interval("], "bonus": 10,
         "hint": "stats.t.interval(confidence, df=n - 1, loc=mean, scale=se) returns (low, high).",
         "example": '''
import math
import numpy as np
from scipy import stats


def mean_ci(values, confidence=0.95):
    v = np.asarray(values, dtype=float)
    n = len(v)
    se = v.std(ddof=1) / np.sqrt(n)
    low, high = stats.t.interval(confidence, df=n - 1, loc=v.mean(), scale=se)
    return float(low), float(high)


def proportion_ci(successes, n, confidence=0.95):
    p = successes / n
    z = stats.norm.ppf((1 + confidence) / 2)
    half = z * math.sqrt(p * (1 - p) / n)
    return p - half, p + half


def bootstrap_ci(values, n_boot, seed, confidence=0.95):
    rng = np.random.default_rng(seed)
    v = np.asarray(values, dtype=float)
    means = rng.choice(v, size=(n_boot, len(v)), replace=True).mean(axis=1)
    low, high = np.percentile(means, [(1 - confidence) / 2 * 100, (1 + confidence) / 2 * 100])
    return float(low), float(high)


def required_sample_size(std, margin, confidence=0.95):
    z = stats.norm.ppf((1 + confidence) / 2)
    return math.ceil((z * std / margin) ** 2)


def interpret(ci, target):
    low, high = ci
    if low > target:
        return "above"
    if high < target:
        return "below"
    return "inconclusive"
'''},
        {"id": "norm_interval", "label": "Get the proportion's interval from stats.norm.interval",
         "require": ["norm.interval("], "bonus": 10,
         "hint": "stats.norm.interval(confidence, loc=p, scale=sqrt(p * (1 - p) / n)).",
         "example": '''
import math
import numpy as np
from scipy import stats


def mean_ci(values, confidence=0.95):
    v = np.asarray(values, dtype=float)
    n = len(v)
    m = v.mean()
    se = v.std(ddof=1) / np.sqrt(n)
    t_crit = stats.t.ppf((1 + confidence) / 2, df=n - 1)
    return float(m - t_crit * se), float(m + t_crit * se)


def proportion_ci(successes, n, confidence=0.95):
    p = successes / n
    low, high = stats.norm.interval(confidence, loc=p, scale=math.sqrt(p * (1 - p) / n))
    return float(low), float(high)


def bootstrap_ci(values, n_boot, seed, confidence=0.95):
    rng = np.random.default_rng(seed)
    v = np.asarray(values, dtype=float)
    means = rng.choice(v, size=(n_boot, len(v)), replace=True).mean(axis=1)
    low, high = np.percentile(means, [(1 - confidence) / 2 * 100, (1 + confidence) / 2 * 100])
    return float(low), float(high)


def required_sample_size(std, margin, confidence=0.95):
    z = stats.norm.ppf((1 + confidence) / 2)
    return math.ceil((z * std / margin) ** 2)


def interpret(ci, target):
    low, high = ci
    if low > target:
        return "above"
    if high < target:
        return "below"
    return "inconclusive"
'''},
    ],
    "review": [
        {"q": "What does a 95% confidence interval actually mean?",
         "a": "If you repeated the whole study many times, about 95% of the intervals built this way would contain the true value. It is a statement about the method's reliability."},
        {"q": "Why use the t distribution instead of the normal for a small sample's mean?",
         "a": "With a small sample the std itself is uncertain. The t distribution has fatter tails to allow for that, giving slightly wider, honest intervals."},
        {"q": "What is bootstrapping?",
         "a": "Resampling your own data with replacement thousands of times and recomputing the statistic, to see how much it wobbles. It works for statistics with no simple formula."},
        {"q": "If an interval contains the target value, what can you conclude?",
         "a": "Nothing definite: the data is consistent with being above and below the target. Report it as inconclusive."},
    ],
}

LESSON = """
LESSON 49 - Confidence intervals
================================

A single estimate ("the average is 11.3 minutes") hides how sure you are. An
interval says it honestly: "the true average is between 10.6 and 12.0, with 95%
confidence".

The recipe
----------
    estimate  +/-  critical value  x  standard error

For an average from a small sample:

    se     = np.std(v, ddof=1) / np.sqrt(n)
    t_crit = stats.t.ppf(0.975, df=n - 1)       about 2.2 when n = 12
    (mean - t_crit * se,  mean + t_crit * se)

Why t and not the familiar 1.96? With a small sample even the std is a guess,
so the t distribution has fatter tails to allow for that. As n grows, t_crit
shrinks towards 1.96. 0.975 comes from (1 + 0.95) / 2: 2.5% is cut from each tail.

For a proportion (12% of 400 customers complained):

    p = successes / n
    z = stats.norm.ppf(0.975)                    1.96
    p +/- z * sqrt(p * (1 - p) / n)

What 95% means (and does not)
-----------------------------
It means: run the whole study again and again, and about 95% of the intervals
you build this way will contain the true value. It does NOT mean "a 95% chance
the truth is in this particular interval". The truth is fixed; it is the
interval that varies. In practice, read it as "the range of plausible values".

Bootstrap: an interval for ANYTHING
-----------------------------------
No formula for your statistic? Resample your own data:

    resamples = rng.choice(values, size=(5000, len(values)), replace=True)
    means = resamples.mean(axis=1)
    np.percentile(means, [2.5, 97.5])

Each resample is "a study you might have run". The middle 95% of their answers
is the interval. It works for medians, ratios, and model scores alike, and it is
one of the most practical ideas in modern statistics.

Reading an interval against a target
------------------------------------
    whole interval ABOVE the target   ->  "above"         (confidently slower)
    whole interval BELOW the target   ->  "below"
    target INSIDE the interval        ->  "inconclusive"  (you cannot say)

"Inconclusive" is a legitimate, professional answer. Pretending otherwise is not.

How much data do you need?
--------------------------
To get the margin of error down to M:

    n = ceil( (z * std / M) ** 2 )

Halve the margin and you need four times the data: the square-root law again.

YOUR CASE
---------
    mean_ci(values, confidence=0.95)        -> (low, high) using the t distribution
    proportion_ci(successes, n, confidence) -> (low, high) using the normal approximation
    bootstrap_ci(values, n_boot, seed, confidence)
                                            -> (low, high): percentile bootstrap of the mean,
                                               with np.random.default_rng(seed)
    required_sample_size(std, margin, confidence)
                                            -> the smallest whole n: ceil((z * std / margin)**2)
    interpret(ci, target)                   -> "above", "below" or "inconclusive"
"""

SOLUTION = '''import math
import numpy as np
from scipy import stats


def mean_ci(values, confidence=0.95):
    v = np.asarray(values, dtype=float)
    n = len(v)
    m = v.mean()
    se = v.std(ddof=1) / np.sqrt(n)
    t_crit = stats.t.ppf((1 + confidence) / 2, df=n - 1)
    return float(m - t_crit * se), float(m + t_crit * se)


def proportion_ci(successes, n, confidence=0.95):
    p = successes / n
    z = stats.norm.ppf((1 + confidence) / 2)
    half = z * math.sqrt(p * (1 - p) / n)
    return p - half, p + half


def bootstrap_ci(values, n_boot, seed, confidence=0.95):
    rng = np.random.default_rng(seed)
    v = np.asarray(values, dtype=float)
    means = rng.choice(v, size=(n_boot, len(v)), replace=True).mean(axis=1)
    low, high = np.percentile(means, [(1 - confidence) / 2 * 100, (1 + confidence) / 2 * 100])
    return float(low), float(high)


def required_sample_size(std, margin, confidence=0.95):
    z = stats.norm.ppf((1 + confidence) / 2)
    return math.ceil((z * std / margin) ** 2)


def interpret(ci, target):
    low, high = ci
    if low > target:
        return "above"
    if high < target:
        return "below"
    return "inconclusive"
'''

TIMES = [12.1, 9.8, 11.4, 10.9, 13.2, 10.1, 11.7, 12.5, 9.5, 11.0, 10.6, 12.8]


def check(m, t):
    import math
    import numpy as np
    from scipy import stats

    v = np.array(TIMES)
    se = stats.sem(v)
    want = stats.t.interval(0.95, df=len(v) - 1, loc=v.mean(), scale=se)
    ci = t.has(m, "mean_ci")(TIMES)
    t.ok("mean_ci must return (low, high)", isinstance(ci, tuple) and len(ci) == 2, "return low, high")
    t.near("mean_ci low", ci[0], want[0], tip="mean - t_crit * se, with t_crit = stats.t.ppf(0.975, df=n - 1).")
    t.near("mean_ci high", ci[1], want[1])
    ci90 = m.mean_ci(TIMES, 0.90)
    t.ok("a 90% interval is NARROWER than a 95% one", (ci90[1] - ci90[0]) < (ci[1] - ci[0]),
         "Use (1 + confidence) / 2 for the critical value, not a fixed 0.975.")

    p_ci = t.has(m, "proportion_ci")(45, 120)
    z = stats.norm.ppf(0.975)
    half = z * math.sqrt(0.375 * 0.625 / 120)
    t.near("proportion_ci low", p_ci[0], 0.375 - half, tip="p - z * sqrt(p * (1 - p) / n)")
    t.near("proportion_ci high", p_ci[1], 0.375 + half)

    boot = t.has(m, "bootstrap_ci")
    b = boot(TIMES, 5000, 3)
    t.ok("bootstrap_ci must return (low, high)", isinstance(b, tuple) and len(b) == 2, "")
    t.ok("the bootstrap interval contains the sample mean", b[0] < v.mean() < b[1],
         "Resample WITH replacement, average each row, take the 2.5th and 97.5th percentiles.")
    width_ratio = (b[1] - b[0]) / (want[1] - want[0])
    t.ok(f"the bootstrap interval is close in width to the t interval (ratio {width_ratio:.2f})",
         0.65 < width_ratio < 1.3, "Each resample must be the SAME size as the data.")
    t.allclose("bootstrap_ci is reproducible", list(boot(TIMES, 5000, 3)), list(b),
               tip="Create the generator from the seed inside the function.")

    n = t.has(m, "required_sample_size")(15, 2)
    t.eq("required_sample_size", n, math.ceil((z * 15 / 2) ** 2),
         "ceil((z * std / margin) ** 2). Round UP: 216.1 people is not enough, so 217.")
    t.eq("halving the margin needs about four times the data", m.required_sample_size(15, 1),
         math.ceil((z * 15 / 1) ** 2), "The square-root law.")

    interp = t.has(m, "interpret")
    t.eq("interpret above", interp(ci, 9.5), "above", "The whole interval is above 9.5.")
    t.eq("interpret below", interp(ci, 13.0), "below", "The whole interval is below 13.")
    t.eq("interpret inconclusive", interp(ci, 11.0), "inconclusive", "11.0 is inside the interval.")
