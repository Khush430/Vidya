"""Statistics helpers used across the department.

This file is GIVEN to you. Read it. You do not need to change it.
Other files use it with:   from stats_tools import mean, spread
"""


def mean(values):
    """The average of a non-empty list of numbers."""
    return sum(values) / len(values)


def spread(values):
    """The largest value minus the smallest value."""
    return max(values) - min(values)


# Everything above this line runs when another file imports stats_tools:
# it simply creates the two functions.
#
# The block below is different. It runs ONLY when you run this file directly:
#     python3 stats_tools.py
# When mission.py imports this file, __name__ is "stats_tools", not "__main__",
# so this demo is skipped. Try running this file yourself and see.
if __name__ == "__main__":
    sample = [4.0, 5.5, 3.0]
    print("stats_tools demo")
    print("  values:", sample)
    print("  mean:  ", round(mean(sample), 2))
    print("  spread:", spread(sample))
    print("  __name__ is:", __name__)
