META = {
    "title": "The Sensor Log",
    "chapter": 8,
    "kind": "case",
    "needs": ["numpy"],
    "concepts": ["numpy", "array", "vectorisation", "dtype", "boolean mask"],
    "story": (
        "The crime lab's new sensors log a temperature every second, which comes to "
        "86,400 readings a day per room. Looping over them one by one in plain Python "
        "works, but it is slow and long-winded. NumPy lets you do the maths on the WHOLE "
        "log in one line, and it runs about a hundred times faster."
    ),
    "predict": {
        "code": "import numpy as np\na = [1, 2, 3]\nb = np.array([1, 2, 3])\nprint(a * 2)\nprint(b * 2)",
        "answer": "[1, 2, 3, 1, 2, 3] [2 4 6]",
        "explain": (
            "A list times 2 REPEATS the list. An array times 2 multiplies EVERY element by "
            "2. Arrays do maths element by element, and arrays print without commas. "
            "(The game ignores the line break between the two outputs.)"
        ),
    },
    "hints": [
        "to_array: np.array(values, dtype=float). Maths on an array happens to every "
        "element at once, so to_fahrenheit is just readings * 9 / 5 + 32, with no loop.",
        "above: readings > limit gives a True/False array (a 'mask'). count_above: that "
        "mask's .sum(), because True counts as 1. normalise: (x - x.min()) / (x.max() - x.min()), "
        "but if max == min return np.zeros_like(x) instead of dividing by zero.",
    ],
    "variants": [
        {"id": "count_nonzero", "label": "Count with np.count_nonzero instead of .sum()",
         "require": ["count_nonzero("], "bonus": 10,
         "hint": "np.count_nonzero(readings > limit) says exactly what you mean: how many are True.",
         "example": '''
import numpy as np


def to_array(values):
    return np.array(values, dtype=float)


def to_fahrenheit(readings):
    return readings * 9 / 5 + 32


def above(readings, limit):
    return readings > limit


def count_above(readings, limit):
    return int(np.count_nonzero(readings > limit))


def normalise(readings):
    span = readings.max() - readings.min()
    if span == 0:
        return np.zeros_like(readings, dtype=float)
    return (readings - readings.min()) / span
'''},
        {"id": "ptp", "label": "Find the range with np.ptp (peak to peak)",
         "require": ["np.ptp("], "bonus": 10,
         "hint": "np.ptp(x) is x.max() - x.min() in one call: 'peak to peak'.",
         "example": '''
import numpy as np


def to_array(values):
    return np.array(values, dtype=float)


def to_fahrenheit(readings):
    return readings * 9 / 5 + 32


def above(readings, limit):
    return readings > limit


def count_above(readings, limit):
    return int((readings > limit).sum())


def normalise(readings):
    span = np.ptp(readings)
    if span == 0:
        return np.zeros_like(readings, dtype=float)
    return (readings - readings.min()) / span
'''},
    ],
    "review": [
        {"q": "What does 'vectorised' mean in NumPy?",
         "a": "One operation is applied to every element of an array at once, without you writing a loop. It is shorter and much faster."},
        {"q": "What is the difference between [1, 2] * 2 and np.array([1, 2]) * 2?",
         "a": "The list is repeated: [1, 2, 1, 2]. The array is multiplied element by element: [2 4]."},
        {"q": "What is a boolean mask?",
         "a": "An array of True/False values made by a comparison like x > 10. Use it to count (mask.sum()) or to select (x[mask])."},
        {"q": "Why must every element of a NumPy array have the same type?",
         "a": "So NumPy can store them packed together in memory and run fast compiled maths over them. That single type is the dtype."},
    ],
}

LESSON = """
LESSON 33 - Arrays: maths on everything at once
===============================================

You have done a lot of this:

    out = []
    for r in readings:
        out.append(r * 9 / 5 + 32)

NumPy turns it into one line:

    import numpy as np
    readings = np.array([20.0, 25.5, 30.0])
    readings * 9 / 5 + 32          ->  array([68. , 77.9, 86. ])

That is VECTORISATION: the operation applies to every element at once. No loop,
no append, no index. Under the hood NumPy runs compiled C code over a tightly
packed block of numbers, so it is typically 50 to 100 times faster than a
Python loop. On a million readings, that is the difference between waiting and
not waiting.

Real life: a list is a queue of people each carrying one number, and you walk
along asking each one. An array is a spreadsheet column: you type one formula
and it fills all the way down.

The one rule: one type per array
--------------------------------
    np.array([1, 2, 3]).dtype          ->  int64
    np.array([1, 2.5]).dtype           ->  float64    (everything becomes a decimal)
    np.array(values, dtype=float)      ->  you choose

That single type, the DTYPE, is why arrays are fast. Put text and numbers in
one array and you lose all the speed.

Lists and arrays behave differently with the same symbols
---------------------------------------------------------
    [1, 2, 3] * 2                ->  [1, 2, 3, 1, 2, 3]     repeat
    np.array([1, 2, 3]) * 2      ->  [2 4 6]                multiply each
    [1, 2] + [3, 4]              ->  [1, 2, 3, 4]           join
    np.array([1, 2]) + [3, 4]    ->  [4 6]                  add each

Boolean masks: comparisons on a whole array
-------------------------------------------
    r = np.array([5, 12, 8, 20])
    r > 10                    ->  [False  True False  True]   a MASK
    (r > 10).sum()            ->  2         True counts as 1, so this COUNTS
    r[r > 10]                 ->  [12 20]   use the mask to SELECT

You will use masks constantly. In pandas, df[df["value"] > 10] is exactly this.

Whole-array summaries
---------------------
    r.sum()   r.mean()   r.min()   r.max()   r.std()   len(r)   r.shape

Min-max scaling (normalising)
-----------------------------
Squash any data into the range 0 to 1:

    (x - x.min()) / (x.max() - x.min())

The smallest value becomes 0 and the largest becomes 1. Machine-learning models
often need features on the same scale. The edge case: if every value is the
same, max - min is 0. Handle it rather than divide by zero.

THIS CASE BANS LOOPS. The tests fail if your file contains for, while or a
comprehension. That is the whole skill: learning to think in whole arrays.

YOUR CASE
---------
    to_array(values)              -> a float numpy array
    to_fahrenheit(readings)       -> every reading converted: c * 9 / 5 + 32
    above(readings, limit)        -> a boolean mask: True where reading > limit
    count_above(readings, limit)  -> how many readings are above limit
    normalise(readings)           -> min-max scaled to 0..1 (all zeros if every value
                                     is the same). Must not change the input.
"""

SOLUTION = '''import numpy as np


def to_array(values):
    return np.array(values, dtype=float)


def to_fahrenheit(readings):
    return readings * 9 / 5 + 32


def above(readings, limit):
    return readings > limit


def count_above(readings, limit):
    return int((readings > limit).sum())


def normalise(readings):
    span = readings.max() - readings.min()
    if span == 0:
        return np.zeros_like(readings, dtype=float)
    return (readings - readings.min()) / span
'''


def check(m, t):
    import numpy as np

    to_array = t.has(m, "to_array")
    a = to_array([1, 2, 3])
    t.ok("to_array must return a numpy array", isinstance(a, np.ndarray),
         "return np.array(values, dtype=float)")
    t.eq("to_array dtype", a.dtype.kind, "f", "Use dtype=float so every value is a decimal.")
    t.allclose("to_array values", a, [1.0, 2.0, 3.0])

    conv = t.has(m, "to_fahrenheit")
    out = conv(np.array([0.0, 100.0, -40.0]))
    t.ok("to_fahrenheit must return an array", isinstance(out, np.ndarray),
         "Do the maths on the whole array: readings * 9 / 5 + 32")
    t.allclose("to_fahrenheit", out, [32.0, 212.0, -40.0], tip="c * 9 / 5 + 32")

    above = t.has(m, "above")
    mask = above(np.array([5.0, 12.0, 8.0, 20.0]), 10)
    t.ok("above must return a boolean array",
         isinstance(mask, np.ndarray) and mask.dtype == bool,
         "A comparison like readings > limit gives True/False for every element.")
    t.eq("above", mask.tolist(), [False, True, False, True], "True where the reading is > limit.")

    count = t.has(m, "count_above")
    t.eq("count_above", count(np.array([5.0, 12.0, 8.0, 20.0]), 10), 2,
         "True counts as 1, so (readings > limit).sum() counts them.")
    t.eq("count_above with none above", count(np.array([1.0, 2.0]), 10), 0)
    t.eq("count_above is strict", count(np.array([10.0, 10.0]), 10), 0, "Strictly greater than.")

    norm = t.has(m, "normalise")
    t.allclose("normalise", norm(np.array([10.0, 20.0, 15.0])), [0.0, 1.0, 0.5],
               tip="(x - min) / (max - min)")
    t.allclose("normalise when every value is the same", norm(np.array([4.0, 4.0, 4.0])),
               [0.0, 0.0, 0.0], tip="max - min is 0 here: return np.zeros_like(x) instead.")
    original = np.array([10.0, 20.0, 15.0])
    norm(original)
    t.allclose("normalise must not change its input", original, [10.0, 20.0, 15.0],
               tip="Build a new array; do not write into the one you were given.")

    t.no_loops(m, tip="Every function here is one array expression. No for, while or comprehension.")
