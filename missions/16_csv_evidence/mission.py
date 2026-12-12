# CASE 16: The CSV Evidence
# The file looks like:
#   name,district,amount,note
#   rao,north,120.5,"seen at 9pm, near the door"
#   mia,south,,no amount recorded
#
# Use the csv module. Do NOT split lines on commas yourself.

import csv


def read_rows(path):
    # Return a list of dicts, one per record, keyed by the header row.
    pass   # YOUR CODE HERE


def column(rows, name):
    # Every value in the column called `name`, as a list.
    pass   # YOUR CODE HERE


def numeric_column(rows, name):
    # That column converted to floats. Skip cells that are blank.
    pass   # YOUR CODE HERE


def filter_rows(rows, name, value):
    # Only the rows where row[name] == value.
    pass   # YOUR CODE HERE


def write_summary(path, summary):
    # Write a CSV: a header row  key,value  then one row per item in the
    # `summary` dict, sorted by key.
    pass   # YOUR CODE HERE
