import statistics

META = {
    "title": "The Average Lie",
    "chapter": 6,
    "kind": "case",
    "concepts": ["mean", "median", "mode", "trimmed mean", "skew", "outliers"],
    "story": (
        "Rao Mart's new owner boasts that the average customer spends 676 pounds a "
        "visit. The real figure is closer to 13. One customer bought a used car through "
        "the shop's noticeboard, and that single sale dragged the average into fantasy. "
        "Nobody lied about the arithmetic. They just picked the wrong average."
    ),
    "predict": {
        "code": "spend = [12, 15, 9, 14, 11, 4000]\nprint(round(sum(spend) / len(spend)))",
        "answer": "677",
        "explain": (
            "The mean adds everything up and divides by 6: 4061 / 6 is about 677. Five "
            "of the six customers spent under 15, but one huge value drags the mean far "
            "away from every real customer. The median, the middle value, is 13 and "
            "describes a typical shopper far better."
        ),
    },
    "hints": [
        "median: ordered = sorted(values); n = len(ordered); mid = n // 2. For odd n "
        "the answer is ordered[mid]. For even n, average ordered[mid - 1] and ordered[mid].",
        "mode is the tally pattern from Case 7 plus max(counts, key=counts.get). "
        "trimmed_mean: sort, keep ordered[cut:len(ordered) - cut], take its mean. "
        "Beware ordered[cut:-cut]: when cut is 0 that slice is EMPTY.",
    ],
    "variants": [
        {"id": "statistics_module", "label": "Now use Python's statistics module for mean, median and mode",
         "require": ["statistics."], "bonus": 10,
         "hint": "import statistics, then statistics.mean / .median / .mode. You built "
                 "them by hand first, so you know exactly what they do.",
         "example": '''
import statistics


def mean(values):
    return statistics.mean(values)


def median(values):
    return statistics.median(values)


def mode(values):
    return statistics.mode(values)


def trimmed_mean(values, cut):
    if cut * 2 >= len(values):
        raise ValueError("cut removes every value")
    ordered = sorted(values)
    return statistics.mean(ordered[cut:len(ordered) - cut])
'''},
        {"id": "most_common", "label": "Find the mode with Counter.most_common()",
         "require": ["most_common("], "bonus": 10,
         "hint": "Counter(values).most_common(1) gives [(value, count)]. Take [0][0].",
         "example": '''
from collections import Counter


def mean(values):
    return sum(values) / len(values)


def median(values):
    ordered = sorted(values)
    n = len(ordered)
    mid = n // 2
    if n % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def mode(values):
    return Counter(values).most_common(1)[0][0]


def trimmed_mean(values, cut):
    if cut * 2 >= len(values):
        raise ValueError("cut removes every value")
    ordered = sorted(values)
    return mean(ordered[cut:len(ordered) - cut])
'''},
    ],
    "review": [
        {"q": "When does the median describe 'typical' better than the mean?",
         "a": "When the data is skewed or has outliers, like incomes, house prices or spend per customer. One huge value moves the mean but barely moves the median."},
        {"q": "Which average works on categories like 'theft' and 'fraud'?",
         "a": "Only the mode: the most common value. You cannot add or sort categories."},
        {"q": "What is a trimmed mean?",
         "a": "The mean after removing a fixed number of the smallest and largest values. It resists outliers but still uses most of the data."},
        {"q": "Why is values[cut:-cut] a bug when cut is 0?",
         "a": "-0 is just 0, so the slice becomes values[0:0], which is empty. Use values[cut:len(values) - cut]."},
    ],
}

LESSON = """
LESSON 23 - The average lie
===========================

"Average" is not one thing. There are three, and choosing the wrong one is the
most common way honest numbers mislead people.

THE MEAN: add them all up, divide by how many
---------------------------------------------
    mean([12, 15, 9, 14, 11]) = 61 / 5 = 12.2

Real life: if everyone poured their money into one pot and shared it out
equally, the mean is what each person would get.

The weakness: every value pulls on it, including absurd ones.

    spend = [12, 15, 9, 14, 11, 4000]
    mean   ->  676.8     describes NOBODY in this list

THE MEDIAN: the middle value once sorted
----------------------------------------
    sorted:  9  11  12  14  15  4000
                    ^^^^^^
    even count: average the two middle values  ->  (12 + 14) / 2 = 13

    odd count, e.g. [3, 1, 2] -> sorted [1, 2, 3] -> the middle one, 2

Real life: line everyone up by height and pick the person in the middle. The
giant at the end does not change who is in the middle.

Income, house prices, delivery times, time-on-page: all skewed, all reported
as medians by people who know what they are doing.

THE MODE: the most common value
-------------------------------
    mode(["theft", "fraud", "theft"])  ->  "theft"

The only "average" for categories, because you cannot add or sort "theft".
Also useful for numbers that come in fixed sizes: the most common basket size.

When the mean and median disagree, the data is SKEWED
-----------------------------------------------------
    mean much bigger than median   ->  a long tail of big values (right skew)
    mean much smaller than median  ->  a long tail of small values (left skew)

Comparing the two is a ten-second health check you should run on every new
column you meet.

The compromise: a TRIMMED MEAN
------------------------------
Sort, chop off the `cut` smallest and `cut` largest values, take the mean of
what is left. Olympic judging works exactly like this: drop the highest and
lowest score so one biased judge cannot swing the result.

A sneaky slicing bug lives here:

    ordered[cut:-cut]      when cut is 0  ->  ordered[0:0]  ->  []   EMPTY
    ordered[cut:len(ordered) - cut]       ->  correct for every cut

Because -0 is just 0. Edge cases like cut = 0 are exactly where bugs hide.

YOUR CASE
---------
Write these by hand: no statistics module (that comes as a remix).

    mean(values)               the arithmetic mean
    median(values)             the middle value. Must NOT reorder the caller's list
    mode(values)               the most common value; on a tie, the one seen first.
                               Must work on text too
    trimmed_mean(values, cut)  mean after removing `cut` values from EACH end.
                               ValueError if that would remove everything
"""

SOLUTION = '''def mean(values):
    return sum(values) / len(values)


def median(values):
    ordered = sorted(values)
    n = len(ordered)
    mid = n // 2
    if n % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def mode(values):
    counts = {}
    for v in values:
        counts[v] = counts.get(v, 0) + 1
    return max(counts, key=counts.get)


def trimmed_mean(values, cut):
    if cut * 2 >= len(values):
        raise ValueError("cut removes every value")
    ordered = sorted(values)
    kept = ordered[cut:len(ordered) - cut]
    return sum(kept) / len(kept)
'''


def check(m, t):
    mean = t.has(m, "mean")
    median = t.has(m, "median")
    mode = t.has(m, "mode")
    trimmed = t.has(m, "trimmed_mean")

    t.near("mean([2, 4, 6])", mean([2, 4, 6]), 4.0, tip="Add them up, divide by how many.")
    t.near("mean([1, 2, 3, 4])", mean([1, 2, 3, 4]), 2.5)
    spend = [12, 15, 9, 14, 11, 4000]
    t.near("mean of the skewed spend", mean(spend), statistics.mean(spend))

    t.near("median, odd count", median([3, 1, 2]), 2, tip="Sort first. Odd count: the middle one.")
    t.near("median, even count", median([4, 1, 3, 2]), 2.5,
           tip="Even count: average the two middle values.")
    t.near("median of one value", median([5]), 5)
    t.near("median of the skewed spend", median(spend), statistics.median(spend),
           tip="Should be 13: the giant value barely moves the median.")
    data = [3, 1, 2]
    median(data)
    t.eq("median must not reorder the caller's list", data, [3, 1, 2],
         "Use sorted(values), which makes a copy, not values.sort().")

    t.eq("mode", mode([1, 2, 2, 3]), 2, "The value that appears most often.")
    t.eq("mode on a tie returns the one seen first", mode([1, 3, 3, 2, 2]), 3,
         "3 and 2 both appear twice; 3 appeared first. A dict remembers insertion order.")
    t.eq("mode works on text", mode(["theft", "fraud", "theft"]), "theft",
         "The mode is the only average that works on categories.")
    t.eq("mode matches the statistics module", mode([5, 5, 7, 7, 7, 1]),
         statistics.mode([5, 5, 7, 7, 7, 1]))

    t.near("trimmed_mean", trimmed([1, 2, 3, 4, 1000], 1), 3.0,
           tip="Drop 1 from each end, leaving [2, 3, 4].")
    t.near("trimmed_mean with cut 0 is the plain mean", trimmed([1, 2, 3, 4], 0), 2.5,
           tip="values[cut:-cut] is EMPTY when cut is 0. Use len(values) - cut.")
    t.near("trimmed_mean on the skewed spend", trimmed(spend, 1), 13.0,
           tip="Drop the 9 and the 4000.")
    t.raises("trimmed_mean that removes everything", lambda: trimmed([1, 2], 1), ValueError,
             "Cutting 1 from each end of 2 values leaves nothing: raise ValueError.")
