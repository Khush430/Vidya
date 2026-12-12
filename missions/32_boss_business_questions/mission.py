# BOSS CASE: The Business Questions
#
# One table:
#   orders(id INTEGER, customer TEXT, district TEXT, month INTEGER, amount REAL)
#
# Answer each question with ONE SQL query (CTEs and window functions encouraged).
# Run `python3 play.py check` after each function: it goes question by question.


def monthly_revenue(conn):
    # [(month, total revenue)] in month order.
    pass   # YOUR CODE HERE


def running_revenue(conn):
    # [(month, total, running total so far)] in month order.
    pass   # YOUR CODE HERE


def month_over_month(conn):
    # [(month, total, % change from the previous month, rounded to 1 dp)]
    # The first month has no previous month: its change must be None.
    pass   # YOUR CODE HERE


def top_customer_per_district(conn):
    # [(district, customer, customer's total spend)] for the single biggest
    # spender in each district, ordered by district. Ties: the name that
    # sorts first wins.
    pass   # YOUR CODE HERE


def rank_customers(conn):
    # [(customer, total spend, rank)] using RANK (tied totals share a rank),
    # highest spend first. Order by rank, then by name.
    pass   # YOUR CODE HERE


def repeat_customers(conn):
    # Names of customers who ordered in 2 or more DIFFERENT months, A to Z.
    pass   # YOUR CODE HERE


def share_by_district(conn):
    # [(district, total revenue, % of ALL revenue rounded to 1 dp)],
    # biggest share first.
    pass   # YOUR CODE HERE
