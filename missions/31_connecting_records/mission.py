# CASE 31: Connecting the Records
#
# Two tables:
#   detectives(id INTEGER, name TEXT, district TEXT)
#   cases(id INTEGER, title TEXT, district TEXT, value REAL, detective_id INTEGER)
#
# cases.detective_id points at detectives.id. It can be NULL (nobody assigned),
# and some cases point at a detective who was DELETED (an "orphan").


def cases_with_detective(conn):
    # [(case title, detective name)] for cases that have a REAL detective,
    # in case id order.
    pass   # YOUR CODE HERE


def all_cases(conn):
    # [(case title, detective name or None)] for EVERY case, in case id order.
    pass   # YOUR CODE HERE


def unassigned(conn):
    # Titles of cases with no real detective: NULL ids AND orphans.
    # A plain list of strings, in case id order.
    pass   # YOUR CODE HERE


def detective_load(conn):
    # [(detective name, number of cases, total case value)] for EVERY detective,
    # including any with no cases at all (they get 0 and 0).
    # Most cases first; ties by name.
    pass   # YOUR CODE HERE


def cross_district(conn):
    # [(case title, case district, detective district)] for cases worked by a
    # detective from a DIFFERENT district, in case id order.
    pass   # YOUR CODE HERE
