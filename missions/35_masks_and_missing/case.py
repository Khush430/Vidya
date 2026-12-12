META = {
    "title": "The Broken Sensors",
    "chapter": 8,
    "kind": "case",
    "needs": ["numpy"],
    "concepts": ["NaN", "missing data", "sentinel values", "np.where", "np.clip", "argsort"],
    "story": (
        "Half the lab's sensors are old. When one fails it writes -999 instead of a "
        "temperature, and some readings are simply missing. Average that log as it is "
        "and you get nonsense: a single -999 drags the mean below freezing. Clean it, "
        "measure it honestly, and find the hottest rooms."
    ),
    "predict": {
        "code": "import numpy as np\nx = np.array([1.0, np.nan, 3.0])\nprint(x.mean(), np.nanmean(x))",
        "answer": "nan 2.0",
        "explain": (
            "NaN means 'not a number': a missing value. Any maths that touches a NaN gives "
            "NaN, so x.mean() is nan. np.nanmean IGNORES the missing values and averages "
            "what is left: (1 + 3) / 2 = 2.0. NaN is contagious, so you must decide how to "
            "handle it on purpose."
        ),
    },
    "hints": [
        "clean_sentinels: np.where(readings == -999, np.nan, readings) builds a NEW array. "
        "count_missing: np.isnan(readings).sum(). Never test x == np.nan: NaN is not equal "
        "to anything, not even itself. safe_mean: np.nanmean.",
        "fill_missing: np.where(np.isnan(r), np.nanmean(r), r). clip_readings: np.clip. "
        "top_k: replace NaN with -np.inf so missing values sort last, then "
        "np.argsort(-filled, kind=\"stable\")[:k] gives the positions of the biggest first.",
    ],
    "variants": [
        {"id": "masked_assign", "label": "Clean and fill by assigning into a COPY through a mask, no np.where",
         "require": [".copy()"], "forbid": ["where("], "bonus": 15,
         "hint": "out = r.copy(); out[out == -999] = np.nan; return out. Copy FIRST, or you "
                 "overwrite the caller's data. For top_k, np.nan_to_num(r, nan=-np.inf).",
         "example": '''
import numpy as np


def clean_sentinels(readings):
    out = readings.astype(float).copy()
    out[out == -999] = np.nan
    return out


def count_missing(readings):
    return int(np.isnan(readings).sum())


def safe_mean(readings):
    return float(np.nanmean(readings))


def fill_missing(readings):
    out = readings.copy()
    out[np.isnan(out)] = np.nanmean(readings)
    return out


def clip_readings(readings, low, high):
    return np.clip(readings, low, high)


def top_k(readings, k):
    filled = np.nan_to_num(readings, nan=-np.inf)
    return np.argsort(-filled, kind="stable")[:k]
'''},
        {"id": "no_nan_functions", "label": "Average without np.nanmean, by selecting with ~np.isnan",
         "require": ["~"], "forbid": ["nanmean"], "bonus": 10,
         "hint": "~ flips a mask. readings[~np.isnan(readings)] keeps only the real values, "
                 "and .mean() of that is the honest average.",
         "example": '''
import numpy as np


def clean_sentinels(readings):
    return np.where(readings == -999, np.nan, readings)


def count_missing(readings):
    return int(np.isnan(readings).sum())


def safe_mean(readings):
    return float(readings[~np.isnan(readings)].mean())


def fill_missing(readings):
    return np.where(np.isnan(readings), safe_mean(readings), readings)


def clip_readings(readings, low, high):
    return np.clip(readings, low, high)


def top_k(readings, k):
    filled = np.where(np.isnan(readings), -np.inf, readings)
    return np.argsort(-filled, kind="stable")[:k]
'''},
    ],
    "review": [
        {"q": "Why does np.nan == np.nan give False, and how do you test for missing values?",
         "a": "NaN means unknown, and one unknown is not known to equal another. Use np.isnan(x) (or pd.isna in pandas)."},
        {"q": "What is a sentinel value, and why is it dangerous?",
         "a": "A fake value like -999 or 0 that stands for 'missing'. Left in, it silently corrupts every average and total."},
        {"q": "What is the difference between dropping and filling missing values?",
         "a": "Dropping removes them (less data, but honest). Filling replaces them with a guess like the mean (keeps rows, but invents data). Either way, say what you did."},
        {"q": "What does np.where(condition, a, b) do?",
         "a": "Builds a new array choosing from a where the condition is True and from b where it is False: an if/else for every element at once."},
    ],
}

LESSON = """
LESSON 35 - Missing data and masks
==================================

Real data has holes. How you handle them changes every answer you give.

Two kinds of hole
-----------------
1. NaN: "not a number", NumPy's official marker for missing.
       np.array([12.0, np.nan, 9.0])
2. A SENTINEL: a fake value someone chose to mean missing: -999, 0, 9999.
       np.array([12.0, -999.0, 9.0])

Sentinels are the dangerous ones, because NumPy thinks they are real:

    np.array([12, -999, 9]).mean()     ->  -326.0   nonsense, and no error at all

Step one of any cleaning job is turning sentinels into honest NaNs.

np.where: an if/else for every element
--------------------------------------
    np.where(x == -999, np.nan, x)

"Where x is -999, use NaN; everywhere else keep x." It returns a NEW array and
leaves x alone.

NaN is contagious
-----------------
    np.array([1.0, np.nan, 3.0]).mean()    ->  nan
    np.nanmean(...)                        ->  2.0    ignores the missing values
    np.nansum, np.nanmax, np.nanstd ...    the whole nan-family

The strangest rule in data work: NaN is not equal to ANYTHING, not even itself.

    np.nan == np.nan          ->  False
    x == np.nan               ->  all False, always. A classic silent bug
    np.isnan(x)               ->  the right way to find missing values

Choosing what to do with the holes
----------------------------------
    DROP:   x[~np.isnan(x)]                       ~ flips a mask: "NOT missing"
    FILL:   np.where(np.isnan(x), np.nanmean(x), x)   replace with the mean

Dropping is honest but loses data. Filling keeps every row but invents values.
Neither is always right. What IS always right is reporting what you did:
"3 of 8 readings were missing and were filled with the mean (17.5)".

Clipping and ranking
--------------------
    np.clip(x, 0, 30)        anything below 0 becomes 0, above 30 becomes 30
    np.argsort(x)            the POSITIONS that would sort x, smallest first
    np.argsort(-x)[:3]       positions of the 3 BIGGEST

NaN wrecks sorting, so swap it for -np.inf ("smaller than everything") first:
then the missing readings sink to the bottom of a biggest-first ranking.

Copies matter: never write into the array you were given unless that is the
function's whole job. In-place edits are how "the original data changed and
nobody knows why" happens.

YOUR CASE
---------
    clean_sentinels(readings)       -> a NEW array with every -999 replaced by NaN
    count_missing(readings)         -> how many NaNs
    safe_mean(readings)             -> the mean, ignoring NaNs
    fill_missing(readings)          -> NaNs replaced by the mean of the real values
    clip_readings(readings, lo, hi) -> every value limited to the range lo..hi
    top_k(readings, k)              -> POSITIONS of the k largest real readings,
                                       largest first (missing ones never win)
"""

SOLUTION = '''import numpy as np


def clean_sentinels(readings):
    return np.where(readings == -999, np.nan, readings)


def count_missing(readings):
    return int(np.isnan(readings).sum())


def safe_mean(readings):
    return float(np.nanmean(readings))


def fill_missing(readings):
    return np.where(np.isnan(readings), np.nanmean(readings), readings)


def clip_readings(readings, low, high):
    return np.clip(readings, low, high)


def top_k(readings, k):
    filled = np.where(np.isnan(readings), -np.inf, readings)
    return np.argsort(-filled, kind="stable")[:k]
'''


def check(m, t):
    import numpy as np
    nan = float("nan")
    raw = np.array([12.0, -999.0, 15.5, nan, 9.0, 40.0, -999.0, 11.0])

    clean = t.has(m, "clean_sentinels")
    before = raw.copy()
    c = clean(raw)
    t.ok("clean_sentinels must return an array", isinstance(c, np.ndarray), "np.where(...) returns one.")
    t.allclose("clean_sentinels", c, [12.0, nan, 15.5, nan, 9.0, 40.0, nan, 11.0],
               tip="Every -999 becomes np.nan; the real NaN stays NaN.")
    t.allclose("clean_sentinels must not change the original", raw, before,
               tip="Build a new array (np.where does) or work on a .copy().")

    count = t.has(m, "count_missing")
    t.eq("count_missing", count(c), 3,
         "Use np.isnan(x).sum(). x == np.nan is ALWAYS False, because NaN equals nothing.")
    t.eq("count_missing with none", count(np.array([1.0, 2.0])), 0)

    mean = t.has(m, "safe_mean")
    t.near("safe_mean", mean(c), 17.5, tip="Average only the real values: (12 + 15.5 + 9 + 40 + 11) / 5.")

    fill = t.has(m, "fill_missing")
    t.allclose("fill_missing", fill(c), [12.0, 17.5, 15.5, 17.5, 9.0, 40.0, 17.5, 11.0],
               tip="Replace each NaN with the mean of the real values.")

    clip = t.has(m, "clip_readings")
    t.allclose("clip_readings", clip(np.array([-5.0, 10.0, 45.0]), 0, 30), [0.0, 10.0, 30.0],
               tip="np.clip(x, low, high)")
    t.allclose("clip_readings keeps NaN", clip(np.array([nan, 50.0]), 0, 30), [nan, 30.0],
               tip="Clipping does not invent data: a missing value stays missing.")

    top = t.has(m, "top_k")
    t.eq("top_k 3", [int(i) for i in top(c, 3)], [5, 2, 0],
         "Positions of 40.0, 15.5 and 12.0, biggest first. Missing values must never win.")
    t.eq("top_k 1", [int(i) for i in top(c, 1)], [5], "The hottest room is position 5.")

    t.no_loops(m, tip="np.where, np.isnan, np.clip and np.argsort do it all.")
