import sqlite3

META = {
    "title": "BOSS CASE: The Business Questions",
    "chapter": 7,
    "kind": "boss",
    "concepts": ["CTEs (WITH)", "window functions", "running totals", "LAG",
                 "ROW_NUMBER", "RANK", "PARTITION BY", "COUNT(DISTINCT)",
                 "share of total"],
    "story": (
        "The agency has been asked to audit a grocery chain's order data, the kind of "
        "work a data scientist does on day one of a new job. The board has seven questions "
        "and wants each answered by a query they can rerun next quarter. Several of them "
        "are the exact questions that show up in data science interviews."
    ),
    "predict": {
        "code": "-- monthly totals:  month 1 = 450,  month 2 = 450,  month 3 = 530\nSELECT month,\n       SUM(total) OVER (ORDER BY month)\nFROM monthly;\n-- what is the value on the month 3 row?",
        "answer": "1430",
        "explain": (
            "SUM(...) OVER (ORDER BY month) is a RUNNING total: each row adds up everything "
            "up to and including itself, so month 3 shows 450 + 450 + 530 = 1430. A window "
            "function computes across rows WITHOUT collapsing them the way GROUP BY does. "
            "Every month keeps its own row."
        ),
    },
    "hints": [
        "Start each query with a CTE that totals per month (or per customer): "
        "WITH m AS (SELECT month, SUM(amount) AS total FROM orders GROUP BY month). Then: "
        "SUM(total) OVER (ORDER BY month) for the running total, and LAG(total) OVER "
        "(ORDER BY month) for the previous month's value.",
        "Top per district: ROW_NUMBER() OVER (PARTITION BY district ORDER BY total DESC, "
        "customer) AS rn, then keep rn = 1. RANK() gives tied customers the same rank. "
        "Repeat customers need COUNT(DISTINCT month) >= 2. Share: total * 100.0 / "
        "SUM(total) OVER (), where an empty OVER () means 'across all rows'.",
    ],
    "variants": [
        {"id": "no_window", "label": "HARD: answer everything with NO window functions, doing the windowing in Python",
         "require": ["for "], "forbid_re": [r"(?i)\bover\s*\("], "bonus": 25,
         "hint": "Fetch simple GROUP BY results, then build running totals, previous values, "
                 "per-group winners and ranks with loops. Feel how much code it takes, and "
                 "you will never forget why window functions exist.",
         "example": '''
def _fetch(conn, sql):
    return conn.execute(sql).fetchall()


def monthly_revenue(conn):
    return _fetch(conn, "SELECT month, SUM(amount) FROM orders GROUP BY month ORDER BY month")


def running_revenue(conn):
    out, running = [], 0
    for month, total in monthly_revenue(conn):
        running += total
        out.append((month, total, running))
    return out


def month_over_month(conn):
    out, prev = [], None
    for month, total in monthly_revenue(conn):
        change = None if prev is None else round((total - prev) * 100.0 / prev, 1)
        out.append((month, total, change))
        prev = total
    return out


def top_customer_per_district(conn):
    rows = _fetch(conn, "SELECT district, customer, SUM(amount) FROM orders "
                        "GROUP BY district, customer")
    best = {}
    for district, customer, total in rows:
        cur = best.get(district)
        if cur is None or (-total, customer) < (-cur[1], cur[0]):
            best[district] = (customer, total)
    return [(d, c, tot) for d, (c, tot) in sorted(best.items())]


def rank_customers(conn):
    rows = _fetch(conn, "SELECT customer, SUM(amount) FROM orders GROUP BY customer")
    rows.sort(key=lambda r: (-r[1], r[0]))
    out = []
    for i, (customer, total) in enumerate(rows):
        if i > 0 and total == rows[i - 1][1]:
            rank = out[-1][2]
        else:
            rank = i + 1
        out.append((customer, total, rank))
    return out


def repeat_customers(conn):
    rows = _fetch(conn, "SELECT customer FROM orders GROUP BY customer "
                        "HAVING COUNT(DISTINCT month) >= 2 ORDER BY customer")
    return [r[0] for r in rows]


def share_by_district(conn):
    rows = _fetch(conn, "SELECT district, SUM(amount) FROM orders GROUP BY district")
    grand = sum(total for _d, total in rows)
    out = [(d, total, round(total * 100.0 / grand, 1)) for d, total in rows]
    return sorted(out, key=lambda r: -r[2])
'''},
        {"id": "named_window", "label": "Use a named WINDOW clause instead of repeating OVER (...)",
         "require_re": [r"(?i)\bwindow\s+\w+\s+as\b"], "bonus": 10,
         "hint": "... LAG(total) OVER w ... FROM m WINDOW w AS (ORDER BY month). Define the "
                 "window once, use it as often as you like.",
         "example": '''
def monthly_revenue(conn):
    return conn.execute(
        "SELECT month, SUM(amount) FROM orders GROUP BY month ORDER BY month"
    ).fetchall()


def running_revenue(conn):
    return conn.execute(
        "WITH m AS (SELECT month, SUM(amount) AS total FROM orders GROUP BY month) "
        "SELECT month, total, SUM(total) OVER w FROM m "
        "WINDOW w AS (ORDER BY month) ORDER BY month"
    ).fetchall()


def month_over_month(conn):
    return conn.execute(
        "WITH m AS (SELECT month, SUM(amount) AS total FROM orders GROUP BY month) "
        "SELECT month, total, "
        "ROUND((total - LAG(total) OVER w) * 100.0 / LAG(total) OVER w, 1) "
        "FROM m WINDOW w AS (ORDER BY month) ORDER BY month"
    ).fetchall()


def top_customer_per_district(conn):
    return conn.execute(
        "WITH totals AS (SELECT district, customer, SUM(amount) AS total "
        "FROM orders GROUP BY district, customer), "
        "ranked AS (SELECT district, customer, total, ROW_NUMBER() OVER "
        "(PARTITION BY district ORDER BY total DESC, customer) AS rn FROM totals) "
        "SELECT district, customer, total FROM ranked WHERE rn = 1 ORDER BY district"
    ).fetchall()


def rank_customers(conn):
    return conn.execute(
        "WITH totals AS (SELECT customer, SUM(amount) AS total FROM orders GROUP BY customer) "
        "SELECT customer, total, RANK() OVER (ORDER BY total DESC) AS r "
        "FROM totals ORDER BY r, customer"
    ).fetchall()


def repeat_customers(conn):
    rows = conn.execute(
        "SELECT customer FROM orders GROUP BY customer "
        "HAVING COUNT(DISTINCT month) >= 2 ORDER BY customer"
    ).fetchall()
    return [r[0] for r in rows]


def share_by_district(conn):
    return conn.execute(
        "WITH d AS (SELECT district, SUM(amount) AS total FROM orders GROUP BY district) "
        "SELECT district, total, ROUND(total * 100.0 / SUM(total) OVER (), 1) AS pct "
        "FROM d ORDER BY pct DESC"
    ).fetchall()
'''},
    ],
    "review": [
        {"q": "What is the difference between GROUP BY and a window function?",
         "a": "GROUP BY collapses many rows into one per group. A window function computes across related rows but keeps every row, adding the result as a new column."},
        {"q": "What is the difference between ROW_NUMBER, RANK and DENSE_RANK?",
         "a": "On a tie, ROW_NUMBER still gives 1, 2, 3; RANK gives 1, 1, 3 (it skips); DENSE_RANK gives 1, 1, 2 (no gap)."},
        {"q": "How do you get the 'top N per group' in SQL?",
         "a": "ROW_NUMBER() OVER (PARTITION BY group ORDER BY value DESC) in a CTE, then keep rows where it is <= N."},
        {"q": "What is a CTE, and why use one?",
         "a": "A named temporary result introduced with WITH name AS (...). It breaks a big query into readable, testable steps."},
        {"q": "Why COUNT(DISTINCT month) rather than COUNT(*) for 'customers who came back'?",
         "a": "COUNT(*) counts orders, so two orders in the same month would wrongly look like a repeat visit. DISTINCT counts different months."},
    ],
}

LESSON = """
BOSS CASE - The Business Questions
==================================

orders(id, customer, district, month, amount): one row per order.

These seven questions are the bread and butter of analytics, and most of them
appear in data science interviews almost word for word.

CTEs: build a query in named steps
----------------------------------
    WITH monthly AS (
        SELECT month, SUM(amount) AS total
        FROM orders
        GROUP BY month
    )
    SELECT * FROM monthly WHERE total > 400

A CTE (Common Table Expression) is a named, temporary result. It is to SQL what
small functions are to Python: it turns one unreadable query into readable
steps. You can chain several: WITH a AS (...), b AS (...) SELECT ... FROM b.

Window functions: calculate across rows WITHOUT collapsing them
---------------------------------------------------------------
GROUP BY squashes each group into one row. A window function looks at a
"window" of related rows and writes its answer onto EVERY row:

    SUM(total) OVER (ORDER BY month)        running total, up to this row
    LAG(total) OVER (ORDER BY month)        the PREVIOUS row's value (NULL for the first)
    SUM(total) OVER ()                      the total of ALL rows, on every row
    ROW_NUMBER() OVER (PARTITION BY district ORDER BY total DESC)
                                            1, 2, 3... restarting in each district

PARTITION BY is the window's GROUP BY: it splits rows into groups, but keeps
them all.

The ranking trio
----------------
For totals 400, 300, 130, 130, 90:

    ROW_NUMBER   1  2  3  4  5      always unique, ties broken arbitrarily
    RANK         1  2  3  3  5      ties share, then a gap
    DENSE_RANK   1  2  3  3  4      ties share, no gap

Choosing wrongly is a classic interview mistake. "Top customer per district"
needs exactly one winner, so use ROW_NUMBER with a tie-breaker. "Leaderboard
position" should treat ties fairly, so use RANK.

Two traps waiting in this data
------------------------------
1. "Customers who came back" means orders in 2 or more DIFFERENT months.
   COUNT(*) counts ORDERS, so one customer who placed two orders in the same
   month would look like a repeat. Use COUNT(DISTINCT month).
2. Integer division. In some databases 3 / 4 is 0. Multiply by 100.0 (a decimal)
   before dividing, so a percentage never silently becomes 0.

Month-over-month change
-----------------------
    (this month - last month) / last month * 100

LAG gives you "last month" on the same row. The first month has no previous
month, so its change is NULL, and that is correct: do not invent a 0.

YOUR CASE
---------
    monthly_revenue(conn)            -> [(month, total)]
    running_revenue(conn)            -> [(month, total, running_total)]
    month_over_month(conn)           -> [(month, total, % change rounded to 1 dp, or None)]
    top_customer_per_district(conn)  -> [(district, customer, total)] one per district,
                                        by district; ties go to the name that sorts first
    rank_customers(conn)             -> [(customer, total, rank)] RANK by total, highest
                                        first; ordered by rank, then name
    repeat_customers(conn)           -> names with orders in 2+ DIFFERENT months, A to Z
    share_by_district(conn)          -> [(district, total, % of all revenue, 1 dp)],
                                        biggest share first
"""

SOLUTION = '''def monthly_revenue(conn):
    return conn.execute(
        "SELECT month, SUM(amount) FROM orders GROUP BY month ORDER BY month"
    ).fetchall()


def running_revenue(conn):
    return conn.execute(
        "WITH m AS (SELECT month, SUM(amount) AS total FROM orders GROUP BY month) "
        "SELECT month, total, SUM(total) OVER (ORDER BY month) FROM m ORDER BY month"
    ).fetchall()


def month_over_month(conn):
    return conn.execute(
        "WITH m AS (SELECT month, SUM(amount) AS total FROM orders GROUP BY month) "
        "SELECT month, total, "
        "ROUND((total - LAG(total) OVER (ORDER BY month)) * 100.0 "
        "/ LAG(total) OVER (ORDER BY month), 1) "
        "FROM m ORDER BY month"
    ).fetchall()


def top_customer_per_district(conn):
    return conn.execute(
        "WITH totals AS (SELECT district, customer, SUM(amount) AS total "
        "FROM orders GROUP BY district, customer), "
        "ranked AS (SELECT district, customer, total, ROW_NUMBER() OVER "
        "(PARTITION BY district ORDER BY total DESC, customer) AS rn FROM totals) "
        "SELECT district, customer, total FROM ranked WHERE rn = 1 ORDER BY district"
    ).fetchall()


def rank_customers(conn):
    return conn.execute(
        "WITH totals AS (SELECT customer, SUM(amount) AS total FROM orders GROUP BY customer) "
        "SELECT customer, total, RANK() OVER (ORDER BY total DESC) AS r "
        "FROM totals ORDER BY r, customer"
    ).fetchall()


def repeat_customers(conn):
    rows = conn.execute(
        "SELECT customer FROM orders GROUP BY customer "
        "HAVING COUNT(DISTINCT month) >= 2 ORDER BY customer"
    ).fetchall()
    return [r[0] for r in rows]


def share_by_district(conn):
    return conn.execute(
        "WITH d AS (SELECT district, SUM(amount) AS total FROM orders GROUP BY district) "
        "SELECT district, total, ROUND(total * 100.0 / SUM(total) OVER (), 1) AS pct "
        "FROM d ORDER BY pct DESC"
    ).fetchall()
'''

ORDERS = [
    (1, "ana", "north", 1, 120.0),
    (2, "ben", "north", 1, 80.0),
    (3, "cat", "south", 1, 200.0),
    (4, "ana", "north", 2, 60.0),
    (5, "dev", "south", 2, 300.0),
    (6, "cat", "south", 1, 50.0),
    (7, "eve", "east", 2, 90.0),
    (8, "ben", "north", 3, 220.0),
    (9, "dev", "south", 3, 100.0),
    (10, "eve", "east", 3, 40.0),
    (11, "fay", "east", 3, 130.0),
    (12, "ana", "north", 3, 40.0),
]


def build():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer TEXT, district TEXT, "
                 "month INTEGER, amount REAL)")
    conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", ORDERS)
    conn.commit()
    return conn


def _rows_near(t, label, got, want, tip=""):
    t.ok(f"{label} should return {len(want)} rows", isinstance(got, list) and len(got) == len(want),
         tip or "Return conn.execute(...).fetchall().")
    for i, (g, w) in enumerate(zip(got, want)):
        t.ok(f"{label} row {i + 1} should have {len(w)} columns",
             isinstance(g, (tuple, list)) and len(g) == len(w), tip)
        for j, (gv, wv) in enumerate(zip(g, w)):
            where = f"{label} row {i + 1}, column {j + 1}"
            if wv is None:
                t.eq(where, gv, None, tip)
            elif isinstance(wv, float):
                t.near(where, gv, wv, tol=1e-6, tip=tip)
            else:
                t.eq(where, gv, wv, tip)


def check(m, t):
    monthly = t.has(m, "monthly_revenue")
    running = t.has(m, "running_revenue")
    mom = t.has(m, "month_over_month")
    top = t.has(m, "top_customer_per_district")
    rank = t.has(m, "rank_customers")
    repeat = t.has(m, "repeat_customers")
    share = t.has(m, "share_by_district")

    conn = build()
    try:
        _rows_near(t, "monthly_revenue", monthly(conn),
                   [(1, 450.0), (2, 450.0), (3, 530.0)],
                   "GROUP BY month, SUM(amount), ORDER BY month.")
        _rows_near(t, "running_revenue", running(conn),
                   [(1, 450.0, 450.0), (2, 450.0, 900.0), (3, 530.0, 1430.0)],
                   "SUM(total) OVER (ORDER BY month) over the monthly totals.")
        _rows_near(t, "month_over_month", mom(conn),
                   [(1, 450.0, None), (2, 450.0, 0.0), (3, 530.0, 17.8)],
                   "Use LAG(total) for last month. The first month has no previous one, "
                   "so its change is None. Multiply by 100.0, then ROUND to 1 dp.")
        _rows_near(t, "top_customer_per_district", top(conn),
                   [("east", "eve", 130.0), ("north", "ben", 300.0), ("south", "dev", 400.0)],
                   "ROW_NUMBER() OVER (PARTITION BY district ORDER BY total DESC, customer); "
                   "keep rn = 1. eve and fay tie in the east: eve sorts first.")
        _rows_near(t, "rank_customers", rank(conn),
                   [("dev", 400.0, 1), ("ben", 300.0, 2), ("cat", 250.0, 3),
                    ("ana", 220.0, 4), ("eve", 130.0, 5), ("fay", 130.0, 5)],
                   "RANK() OVER (ORDER BY total DESC): eve and fay tie at rank 5. "
                   "Order by rank, then name.")
        got = repeat(conn)
        if isinstance(got, list) and "cat" in got:
            t.ok("cat is NOT a repeat customer", False,
                 "cat placed two orders, but both in month 1. Count DIFFERENT months: "
                 "COUNT(DISTINCT month) >= 2.")
        t.eq("repeat_customers", got, ["ana", "ben", "dev", "eve"],
             "Customers with orders in 2+ different months, A to Z, as plain names.")
        _rows_near(t, "share_by_district", share(conn),
                   [("south", 650.0, 45.5), ("north", 520.0, 36.4), ("east", 260.0, 18.2)],
                   "total * 100.0 / SUM(total) OVER (), rounded to 1 dp, biggest first.")
    finally:
        conn.close()
