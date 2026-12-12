# CASE 37: The Spreadsheet Killer
# records look like:
#   [{"order_id": 1, "customer": "ana", "district": "north",
#     "month": 1, "qty": 2, "price": 3.5}, ...]

import pandas as pd


def make_frame(records):
    # A DataFrame built from the list of dicts.
    pass   # YOUR CODE HERE


def size(df):
    # (number of rows, number of columns)
    pass   # YOUR CODE HERE


def column_names(df):
    # The column names, as a plain Python list.
    pass   # YOUR CODE HERE


def one_column(df, name):
    # That one column, as a Series.
    pass   # YOUR CODE HERE


def some_columns(df, names):
    # Only the columns listed in `names`, as a DataFrame.
    pass   # YOUR CODE HERE


def add_total(df):
    # A NEW DataFrame with an extra column: total = qty * price.
    # The DataFrame you were given must NOT change.
    pass   # YOUR CODE HERE


def summary(df, col):
    # {"mean": ..., "min": ..., "max": ..., "count": ...} for that column.
    # mean, min and max as floats; count as an int.
    pass   # YOUR CODE HERE
