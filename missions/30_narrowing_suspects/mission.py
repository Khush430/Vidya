# CASE 30: Narrowing the Suspects
#
# The table:
#   incidents(id INTEGER, district TEXT, type TEXT, value REAL,
#             solved INTEGER (1 = solved, 0 = not), month INTEGER)
#
# Let SQL do the work. Do not fetch every row and count in Python.
# Use ? placeholders for any value that comes in as a parameter.


def in_district(conn, district):
    # List of ids in that district, in id order.  e.g. [1, 3, 5, 9]
    pass   # YOUR CODE HERE


def top_by_value(conn, n):
    # [(id, value), ...]: the n most valuable incidents, highest first.
    # Break ties by id.
    pass   # YOUR CODE HERE


def count_unsolved(conn):
    # How many incidents have solved = 0. Return a plain number.
    pass   # YOUR CODE HERE


def totals_by_type(conn):
    # [(type, count, total_value), ...] ordered by total_value, highest first.
    pass   # YOUR CODE HERE


def busy_months(conn, min_count):
    # [(month, count), ...] for months with AT LEAST min_count incidents,
    # in month order.
    pass   # YOUR CODE HERE
