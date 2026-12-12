# BOSS CASE: The Analyst's Report
#
# Every row looks like:
#   {"district": "south", "month": 6, "hours": 105, "incidents": 90}
# 3 districts x 6 months = 18 rows.
#
# You MAY use the statistics module in this case (import statistics).
# The HARD remix asks you to do it all by hand.
#
# Build in order and run `python3 play.py check` after each function.

import statistics


def group_values(rows, key, field):
    # {group: [values of `field`, in row order]}
    # group_values(rows, "district", "incidents") -> {"north": [40, 38, ...], ...}
    pass   # YOUR CODE HERE


def group_summary(rows, key, field):
    # {group: {"mean": rounded to 2 dp,
    #          "median": the median,
    #          "std": POPULATION std rounded to 2 dp}}
    pass   # YOUR CODE HERE


def outlier_rows(rows, field):
    # The ROWS whose `field` is outside the 1.5 x IQR fences, in original order.
    # Quartiles: Q1 = median of the lower half, Q3 = median of the upper half
    # (for an odd count, leave the middle value out of both halves).
    pass   # YOUR CODE HERE


def within_group_r(rows, key, x, y):
    # {group: correlation between field x and field y inside that group, 3 dp}
    pass   # YOUR CODE HERE


def report(rows):
    # Return a dict with exactly these keys:
    #   "rows"                  number of rows
    #   "incidents_by_district" group_summary(rows, "district", "incidents")
    #   "outliers"              [(district, month), ...] for outlier_rows on "incidents"
    #   "pooled_r"              correlation of hours vs incidents over ALL rows, 3 dp
    #   "within_r"              within_group_r(rows, "district", "hours", "incidents")
    #   "within_r_clean"        the same, but with the outlier rows removed first
    #   "verdict"               "more hours, fewer incidents" if the MEAN of the
    #                           within_r_clean values is negative,
    #                           otherwise "no clear benefit"
    pass   # YOUR CODE HERE
