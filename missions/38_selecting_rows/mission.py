# CASE 38: Narrowing the Rows
# df has columns: order_id, customer, district, month, qty, price, total

import pandas as pd


def in_district(df, d):
    # The rows whose district is d.
    pass   # YOUR CODE HERE


def big_orders(df, min_total):
    # Rows with total >= min_total, sorted by total, biggest first.
    pass   # YOUR CODE HERE


def top_n(df, n, col):
    # The n rows with the largest value in column `col`.
    pass   # YOUR CODE HERE


def district_in_months(df, d, months):
    # Rows in district d AND whose month is one of `months` (a list).
    pass   # YOUR CODE HERE


def first_match(df, d):
    # The order_id (as an int) of the FIRST order in district d.
    # Careful: after filtering, the index labels are NOT 0, 1, 2...
    pass   # YOUR CODE HERE


def order_by_id(df, order_id):
    # That order's other fields as a dict, e.g.
    #   {"customer": "dev", "district": "south", "month": 3, ...}
    pass   # YOUR CODE HERE
