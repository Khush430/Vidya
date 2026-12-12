# CASE 39: The Messy Spreadsheet
# The raw sheet:
#       name    amount  district
#   0   " Rao "  "£1,200"  north
#   1   "MIA"    "35"      south
#   2   "kim"    "n/a"     east
#   3   "kim"    "n/a"     east      <- an exact duplicate of row 2
#   4   "lee "   "0"       north     <- 0 is a REAL amount
#   5   None     ""        south

import pandas as pd


def clean_names(df):
    # A COPY with every name stripped of spaces and in Title Case ("Rao").
    pass   # YOUR CODE HERE


def parse_amount(series):
    # The amounts as numbers: remove "£" and ",", then convert.
    # Anything that cannot be read ("n/a", "") must become NaN.
    pass   # YOUR CODE HERE


def missing_report(df):
    # {column name: how many missing values}  e.g. {"name": 1, ...}
    pass   # YOUR CODE HERE


def drop_exact_duplicates(df):
    # Remove rows that exactly repeat an earlier row. Renumber the index 0, 1, 2...
    pass   # YOUR CODE HERE


def fill_amounts(df):
    # A COPY where missing values in the (numeric) amount column are filled
    # with the MEDIAN amount. A 0 is real: do not touch it.
    pass   # YOUR CODE HERE


def set_value(df, row, col, value):
    # A COPY of df with the single cell (row, col) set to value.
    pass   # YOUR CODE HERE


def clean(df):
    # Everything, in this order: drop exact duplicates, clean names,
    # parse amounts, fill missing amounts with the median.
    pass   # YOUR CODE HERE
