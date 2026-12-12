import sqlite3

META = {
    "title": "Narrowing the Suspects",
    "chapter": 7,
    "kind": "case",
    "concepts": ["WHERE", "ORDER BY", "LIMIT", "COUNT", "SUM", "AVG",
                 "GROUP BY", "HAVING", "conditional aggregation"],
    "story": (
        "The incident table holds a year of reports. Headquarters fires questions at "
        "you all morning: everything in the north, the biggest losses, how many are "
        "still unsolved, which crime types cost the most, which months were busiest. "
        "Each answer is a single SQL query. Pulling every row into Python to work it "
        "out by hand would be slower, longer and easier to get wrong."
    ),
    "predict": {
        "code": "-- incidents: 3 thefts, 2 frauds\nSELECT type, COUNT(*)\nFROM incidents\nGROUP BY type\nHAVING COUNT(*) > 2;",
        "answer": "theft 3",
        "explain": (
            "GROUP BY collapses the rows into one row per type: (theft, 3) and (fraud, 2). "
            "HAVING then filters those GROUPS, keeping only types with more than 2 rows, "
            "so only theft survives. WHERE filters rows BEFORE grouping; HAVING filters "
            "groups AFTER."
        ),
    },
    "hints": [
        'in_district: "SELECT id FROM incidents WHERE district = ? ORDER BY id". '
        'top_by_value: "SELECT id, value FROM incidents ORDER BY value DESC, id LIMIT ?". '
        'count_unsolved: "SELECT COUNT(*) FROM incidents WHERE solved = 0", then fetchone()[0].',
        'totals_by_type: "SELECT type, COUNT(*), SUM(value) FROM incidents GROUP BY type '
        'ORDER BY SUM(value) DESC". busy_months: GROUP BY month HAVING COUNT(*) >= ? ORDER BY month.',
    ],
    "variants": [
        {"id": "case_when", "label": "Count the unsolved with SUM(CASE WHEN ...) instead of WHERE",
         "require_re": [r"(?i)case\s+when"], "bonus": 15,
         "hint": "SELECT SUM(CASE WHEN solved = 0 THEN 1 ELSE 0 END) FROM incidents. This is "
                 "conditional aggregation: it lets ONE query count several different things "
                 "at once, a favourite interview trick.",
         "example": '''
def in_district(conn, district):
    rows = conn.execute(
        "SELECT id FROM incidents WHERE district = ? ORDER BY id", (district,)
    ).fetchall()
    return [r[0] for r in rows]


def top_by_value(conn, n):
    return conn.execute(
        "SELECT id, value FROM incidents ORDER BY value DESC, id LIMIT ?", (n,)
    ).fetchall()


def count_unsolved(conn):
    return conn.execute(
        "SELECT SUM(CASE WHEN solved = 0 THEN 1 ELSE 0 END) FROM incidents"
    ).fetchone()[0]


def totals_by_type(conn):
    return conn.execute(
        "SELECT type, COUNT(*), SUM(value) FROM incidents "
        "GROUP BY type ORDER BY SUM(value) DESC"
    ).fetchall()


def busy_months(conn, min_count):
    return conn.execute(
        "SELECT month, COUNT(*) FROM incidents GROUP BY month "
        "HAVING COUNT(*) >= ? ORDER BY month", (min_count,)
    ).fetchall()
'''},
        {"id": "subquery", "label": "Answer busy_months with a subquery instead of HAVING",
         "require_re": [r"(?i)from\s*\(\s*select"], "forbid_re": [r"(?i)\bhaving\b"], "bonus": 15,
         "hint": "Group first inside a subquery, then filter its result with an ordinary WHERE: "
                 "SELECT month, n FROM (SELECT month, COUNT(*) AS n FROM incidents GROUP BY month) "
                 "WHERE n >= ? ORDER BY month. Now you can see that HAVING is just a WHERE on groups.",
         "example": '''
def in_district(conn, district):
    rows = conn.execute(
        "SELECT id FROM incidents WHERE district = ? ORDER BY id", (district,)
    ).fetchall()
    return [r[0] for r in rows]


def top_by_value(conn, n):
    return conn.execute(
        "SELECT id, value FROM incidents ORDER BY value DESC, id LIMIT ?", (n,)
    ).fetchall()


def count_unsolved(conn):
    return conn.execute("SELECT COUNT(*) FROM incidents WHERE solved = 0").fetchone()[0]


def totals_by_type(conn):
    return conn.execute(
        "SELECT type, COUNT(*), SUM(value) FROM incidents "
        "GROUP BY type ORDER BY SUM(value) DESC"
    ).fetchall()


def busy_months(conn, min_count):
    return conn.execute(
        "SELECT month, n FROM (SELECT month, COUNT(*) AS n FROM incidents GROUP BY month) "
        "WHERE n >= ? ORDER BY month", (min_count,)
    ).fetchall()
'''},
    ],
    "review": [
        {"q": "What is the difference between WHERE and HAVING?",
         "a": "WHERE filters individual rows BEFORE grouping. HAVING filters whole groups AFTER GROUP BY, so it can use COUNT, SUM and so on."},
        {"q": "In what order does SQL actually evaluate a query?",
         "a": "FROM, then WHERE, then GROUP BY, then HAVING, then SELECT, then ORDER BY, then LIMIT. Not the order you write it in."},
        {"q": "Why give ORDER BY a tie-breaker, like ORDER BY value DESC, id?",
         "a": "Without it, rows with equal values can come back in any order, so the same query can return different results on different runs."},
        {"q": "What is conditional aggregation?",
         "a": "Using SUM(CASE WHEN condition THEN 1 ELSE 0 END) to count only matching rows, so one query can count several categories at once."},
    ],
}

LESSON = """
LESSON 30 - Asking the database questions
=========================================

The incidents table:

    id | district | type      | value | solved | month
     1 | north    | theft     | 120.0 |   1    |   1
     2 | south    | fraud     | 900.5 |   0    |   1
    ...

(SQLite has no true/false type, so solved is 1 or 0.)

Filtering and ordering
----------------------
    SELECT id, value
    FROM incidents
    WHERE district = 'north' AND value > 50      -- keep only some ROWS
    ORDER BY value DESC, id                      -- biggest first; ties by id
    LIMIT 3                                      -- only the first three

Always give ORDER BY a tie-breaker. Without one, equal rows can come back in a
different order on every run, and your "top 3" report quietly changes.

Aggregates: one answer from many rows
-------------------------------------
    SELECT COUNT(*), SUM(value), AVG(value), MIN(value), MAX(value)
    FROM incidents
    WHERE solved = 0

GROUP BY: one answer PER group
------------------------------
    SELECT type, COUNT(*), SUM(value)
    FROM incidents
    GROUP BY type

This is the tally pattern from Case 7 and the group-by-sum from Case 14, in one
line. You will recognise it again as df.groupby("type") in pandas. Same idea,
third language.

Every column in the SELECT must either be in the GROUP BY or be inside an
aggregate. SELECT type, value ... GROUP BY type makes no sense: which of the
group's many values would it show?

HAVING: filtering GROUPS
------------------------
    SELECT month, COUNT(*)
    FROM incidents
    GROUP BY month
    HAVING COUNT(*) >= 3

WHERE cannot do this, because when WHERE runs the groups do not exist yet.

The order SQL ACTUALLY runs in
------------------------------
You write:   SELECT ... FROM ... WHERE ... GROUP BY ... HAVING ... ORDER BY ... LIMIT
SQL runs:    FROM -> WHERE -> GROUP BY -> HAVING -> SELECT -> ORDER BY -> LIMIT

Once you know this order, most confusing SQL errors explain themselves, and
interviewers love to ask about it.

Let the database do the work
----------------------------
You COULD fetch every row and count in Python. Don't. The database is built for
exactly this, works on millions of rows without loading them into memory, and
one query is one place where the logic lives.

YOUR CASE
---------
Every function gets `conn` and returns plain Python values.

    in_district(conn, district)  -> list of ids in that district, by id
    top_by_value(conn, n)        -> [(id, value), ...] the n most valuable, highest first
                                    (ties by id)
    count_unsolved(conn)         -> a single number
    totals_by_type(conn)         -> [(type, count, total_value), ...] by total, highest first
    busy_months(conn, min_count) -> [(month, count), ...] months with at least min_count
                                    incidents, in month order
"""

SOLUTION = '''def in_district(conn, district):
    rows = conn.execute(
        "SELECT id FROM incidents WHERE district = ? ORDER BY id", (district,)
    ).fetchall()
    return [r[0] for r in rows]


def top_by_value(conn, n):
    return conn.execute(
        "SELECT id, value FROM incidents ORDER BY value DESC, id LIMIT ?", (n,)
    ).fetchall()


def count_unsolved(conn):
    return conn.execute("SELECT COUNT(*) FROM incidents WHERE solved = 0").fetchone()[0]


def totals_by_type(conn):
    return conn.execute(
        "SELECT type, COUNT(*), SUM(value) FROM incidents "
        "GROUP BY type ORDER BY SUM(value) DESC"
    ).fetchall()


def busy_months(conn, min_count):
    return conn.execute(
        "SELECT month, COUNT(*) FROM incidents GROUP BY month "
        "HAVING COUNT(*) >= ? ORDER BY month", (min_count,)
    ).fetchall()
'''

INCIDENTS = [
    (1, "north", "theft", 120.0, 1, 1),
    (2, "south", "fraud", 900.5, 0, 1),
    (3, "north", "theft", 80.0, 1, 2),
    (4, "east", "vandalism", 45.0, 0, 2),
    (5, "north", "fraud", 300.0, 0, 2),
    (6, "south", "theft", 60.0, 1, 3),
    (7, "east", "theft", 300.0, 1, 3),
    (8, "south", "vandalism", 15.5, 0, 3),
    (9, "north", "theft", 95.0, 0, 3),
]


def build():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE incidents (id INTEGER PRIMARY KEY, district TEXT, type TEXT, "
                 "value REAL, solved INTEGER, month INTEGER)")
    conn.executemany("INSERT INTO incidents VALUES (?, ?, ?, ?, ?, ?)", INCIDENTS)
    conn.commit()
    return conn


def check(m, t):
    in_d = t.has(m, "in_district")
    top = t.has(m, "top_by_value")
    unsolved = t.has(m, "count_unsolved")
    totals = t.has(m, "totals_by_type")
    busy = t.has(m, "busy_months")

    conn = build()
    try:
        t.eq("in_district north", in_d(conn, "north"), [1, 3, 5, 9],
             "WHERE district = ? ORDER BY id, and return plain ids, not tuples.")
        t.eq("in_district with no matches", in_d(conn, "west"), [], "Nobody in the west.")

        t.eq("top_by_value 3", top(conn, 3), [(2, 900.5), (5, 300.0), (7, 300.0)],
             "ORDER BY value DESC, then id to break the 300.0 tie, then LIMIT ?.")
        t.eq("top_by_value 1", top(conn, 1), [(2, 900.5)], "Just the biggest.")

        t.eq("count_unsolved", unsolved(conn), 5,
             "Count rows where solved = 0. Return the number itself, not a tuple.")

        t.eq("totals_by_type", totals(conn),
             [("fraud", 2, 1200.5), ("theft", 5, 655.0), ("vandalism", 2, 60.5)],
             "GROUP BY type, with COUNT(*) and SUM(value), ordered by the total, highest first.")

        t.eq("busy_months at least 3", busy(conn, 3), [(2, 3), (3, 4)],
             "GROUP BY month HAVING COUNT(*) >= ?, in month order.")
        t.eq("busy_months at least 1", busy(conn, 1), [(1, 2), (2, 3), (3, 4)], "Every month.")
        t.eq("busy_months impossible", busy(conn, 10), [], "No month had 10.")
    finally:
        conn.close()
