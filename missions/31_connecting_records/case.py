import sqlite3

META = {
    "title": "Connecting the Records",
    "chapter": 7,
    "kind": "case",
    "concepts": ["JOIN", "INNER JOIN", "LEFT JOIN", "NULL", "anti-join",
                 "COUNT(*) vs COUNT(col)", "COALESCE", "orphaned records"],
    "story": (
        "Cases live in one table, detectives in another, linked by a detective_id. The "
        "Superintendent wants the full picture: who is working what, which cases have "
        "nobody, how loaded each detective is, and who is working outside their own "
        "district. One warning from the records clerk: a detective retired last month and "
        "was deleted. Some of their cases still point at an id that no longer exists."
    ),
    "predict": {
        "code": "-- cases.detective_id values:  1, 2, NULL\n-- detectives.id values:        1, 2\n\nSELECT COUNT(*) FROM cases\nWHERE detective_id NOT IN (SELECT id FROM detectives);",
        "answer": "0",
        "explain": (
            "The NULL case is not counted. NULL NOT IN (1, 2) is not TRUE, it is UNKNOWN, "
            "because SQL cannot know whether a missing value equals 1 or 2, and WHERE only "
            "keeps TRUE rows. So the result is 0 even though one case has no detective. "
            "NULL means 'unknown', and comparisons with unknown are unknown."
        ),
    },
    "hints": [
        "INNER JOIN keeps only rows that match on both sides: "
        "FROM cases c JOIN detectives d ON d.id = c.detective_id. LEFT JOIN keeps EVERY "
        "case, with d.name as NULL (Python None) when there is no match. unassigned is a "
        "LEFT JOIN where you keep rows with WHERE d.id IS NULL: that catches the NULL ids "
        "AND the orphans.",
        "detective_load must start FROM detectives d LEFT JOIN cases c, so detectives with "
        "no cases still appear. Use COUNT(c.id), not COUNT(*): COUNT(*) counts the empty "
        "joined row as 1. Use COALESCE(SUM(c.value), 0) to turn NULL into 0. "
        "GROUP BY d.id, ORDER BY the count DESC, then d.name.",
    ],
    "variants": [
        {"id": "not_exists", "label": "Find unassigned cases with NOT EXISTS instead of a LEFT JOIN",
         "require_re": [r"(?i)not\s+exists"], "bonus": 15,
         "hint": "WHERE NOT EXISTS (SELECT 1 FROM detectives d WHERE d.id = c.detective_id). "
                 "Unlike NOT IN, NOT EXISTS behaves correctly with NULLs.",
         "example": '''
def cases_with_detective(conn):
    return conn.execute(
        "SELECT c.title, d.name FROM cases c "
        "JOIN detectives d ON d.id = c.detective_id ORDER BY c.id"
    ).fetchall()


def all_cases(conn):
    return conn.execute(
        "SELECT c.title, d.name FROM cases c "
        "LEFT JOIN detectives d ON d.id = c.detective_id ORDER BY c.id"
    ).fetchall()


def unassigned(conn):
    rows = conn.execute(
        "SELECT c.title FROM cases c WHERE NOT EXISTS "
        "(SELECT 1 FROM detectives d WHERE d.id = c.detective_id) ORDER BY c.id"
    ).fetchall()
    return [r[0] for r in rows]


def detective_load(conn):
    return conn.execute(
        "SELECT d.name, COUNT(c.id), COALESCE(SUM(c.value), 0) "
        "FROM detectives d LEFT JOIN cases c ON c.detective_id = d.id "
        "GROUP BY d.id ORDER BY COUNT(c.id) DESC, d.name"
    ).fetchall()


def cross_district(conn):
    return conn.execute(
        "SELECT c.title, c.district, d.district FROM cases c "
        "JOIN detectives d ON d.id = c.detective_id "
        "WHERE c.district <> d.district ORDER BY c.id"
    ).fetchall()
'''},
        {"id": "correlated_subquery", "label": "Compute detective_load with correlated subqueries, no GROUP BY",
         "require_re": [r"(?i)\(\s*select\s+count"], "forbid_re": [r"(?i)group\s+by"], "bonus": 20,
         "hint": "SELECT d.name, (SELECT COUNT(*) FROM cases c WHERE c.detective_id = d.id) AS n, "
                 "... FROM detectives d. The inner query runs once per detective, using that "
                 "detective's id. Here COUNT(*) is correct: there is no joined NULL row.",
         "example": '''
def cases_with_detective(conn):
    return conn.execute(
        "SELECT c.title, d.name FROM cases c "
        "JOIN detectives d ON d.id = c.detective_id ORDER BY c.id"
    ).fetchall()


def all_cases(conn):
    return conn.execute(
        "SELECT c.title, d.name FROM cases c "
        "LEFT JOIN detectives d ON d.id = c.detective_id ORDER BY c.id"
    ).fetchall()


def unassigned(conn):
    rows = conn.execute(
        "SELECT c.title FROM cases c "
        "LEFT JOIN detectives d ON d.id = c.detective_id "
        "WHERE d.id IS NULL ORDER BY c.id"
    ).fetchall()
    return [r[0] for r in rows]


def detective_load(conn):
    return conn.execute(
        "SELECT d.name, "
        "(SELECT COUNT(*) FROM cases c WHERE c.detective_id = d.id) AS n, "
        "(SELECT COALESCE(SUM(c.value), 0) FROM cases c WHERE c.detective_id = d.id) "
        "FROM detectives d ORDER BY n DESC, d.name"
    ).fetchall()


def cross_district(conn):
    return conn.execute(
        "SELECT c.title, c.district, d.district FROM cases c "
        "JOIN detectives d ON d.id = c.detective_id "
        "WHERE c.district <> d.district ORDER BY c.id"
    ).fetchall()
'''},
    ],
    "review": [
        {"q": "What is the difference between INNER JOIN and LEFT JOIN?",
         "a": "INNER JOIN keeps only rows with a match in both tables. LEFT JOIN keeps every row from the left table, filling the right side with NULL when there is no match."},
        {"q": "Why can `WHERE x NOT IN (subquery)` silently miss rows?",
         "a": "If x is NULL, the comparison is UNKNOWN rather than TRUE, so the row is dropped. Use NOT EXISTS or a LEFT JOIN with IS NULL instead."},
        {"q": "After a LEFT JOIN, why use COUNT(c.id) instead of COUNT(*)?",
         "a": "COUNT(*) counts rows, including the single all-NULL row a LEFT JOIN creates for no match. COUNT(column) ignores NULLs, so it correctly gives 0."},
        {"q": "What is an orphaned record?",
         "a": "A row whose foreign key points at a row that no longer exists, like a case assigned to a deleted detective. A LEFT JOIN anti-join finds them."},
    ],
}

LESSON = """
LESSON 31 - Joining tables together
===================================

Real data is split across tables on purpose. Detective details are stored ONCE
in a detectives table; each case just stores a detective_id pointing at a row
there. Change a detective's district in one place and every case sees it.

    detectives                 cases
    id | name | district       id | title        | district | value | detective_id
     1 | rao  | north           1 | Shop robbery | north    | 120   | 1
     2 | mia  | south           3 | Graffiti     | east     |  45   | NULL
                                6 | Arson        | east     | 500   | 9   <- no detective 9!

A JOIN puts the two back together, matching rows ON a condition.

INNER JOIN: only the matches
----------------------------
    SELECT c.title, d.name
    FROM cases c
    JOIN detectives d ON d.id = c.detective_id

The letters c and d are ALIASES, short names for the tables. Cases with no
matching detective simply disappear from the result.

LEFT JOIN: keep everything on the left
--------------------------------------
    FROM cases c LEFT JOIN detectives d ON d.id = c.detective_id

Every case appears. Where there is no matching detective, d's columns are NULL,
which arrives in Python as None. This is the join you reach for when you must
not lose rows.

NULL means UNKNOWN, and that changes everything
-----------------------------------------------
    NULL = 5          is not FALSE, it is UNKNOWN
    NULL = NULL       is UNKNOWN too
    WHERE x = NULL    matches nothing. Use:  WHERE x IS NULL

And the nastiest trap in everyday SQL:

    WHERE detective_id NOT IN (SELECT id FROM detectives)

For a NULL detective_id the answer is UNKNOWN, never TRUE, so the row is
silently skipped. Use one of these instead:

    LEFT JOIN detectives d ON ...  WHERE d.id IS NULL      the "anti-join"
    WHERE NOT EXISTS (SELECT 1 FROM detectives d WHERE d.id = c.detective_id)

Orphans
-------
Case 6 points at detective 9, who was deleted. Checking "detective_id IS NULL"
misses it, because the id is not NULL, it is just wrong. The anti-join catches
both kinds of problem: no detective, and a detective who no longer exists.
Real databases are full of orphans, and finding them is a routine cleaning job.

Counting after a LEFT JOIN
--------------------------
    FROM detectives d LEFT JOIN cases c ON c.detective_id = d.id

A detective with no cases still produces ONE row, with every c column NULL.

    COUNT(*)      counts rows        ->  1 for that detective   WRONG
    COUNT(c.id)   counts non-NULLs   ->  0                      right
    SUM(c.value)  of nothing         ->  NULL, not 0
    COALESCE(SUM(c.value), 0)        ->  0: the first value that is not NULL

YOUR CASE
---------
    cases_with_detective(conn)  -> [(title, detective_name)] only cases that have a
                                   real detective, by case id
    all_cases(conn)             -> [(title, detective_name or None)] for EVERY case, by id
    unassigned(conn)            -> titles of cases with no real detective (NULL OR
                                   orphaned), by id
    detective_load(conn)        -> [(name, number_of_cases, total_value)] for EVERY
                                   detective, even those with none; most cases first,
                                   then by name
    cross_district(conn)        -> [(title, case_district, detective_district)] where
                                   the two districts differ, by case id
"""

SOLUTION = '''def cases_with_detective(conn):
    return conn.execute(
        "SELECT c.title, d.name FROM cases c "
        "JOIN detectives d ON d.id = c.detective_id ORDER BY c.id"
    ).fetchall()


def all_cases(conn):
    return conn.execute(
        "SELECT c.title, d.name FROM cases c "
        "LEFT JOIN detectives d ON d.id = c.detective_id ORDER BY c.id"
    ).fetchall()


def unassigned(conn):
    rows = conn.execute(
        "SELECT c.title FROM cases c "
        "LEFT JOIN detectives d ON d.id = c.detective_id "
        "WHERE d.id IS NULL ORDER BY c.id"
    ).fetchall()
    return [r[0] for r in rows]


def detective_load(conn):
    return conn.execute(
        "SELECT d.name, COUNT(c.id), COALESCE(SUM(c.value), 0) "
        "FROM detectives d LEFT JOIN cases c ON c.detective_id = d.id "
        "GROUP BY d.id ORDER BY COUNT(c.id) DESC, d.name"
    ).fetchall()


def cross_district(conn):
    return conn.execute(
        "SELECT c.title, c.district, d.district FROM cases c "
        "JOIN detectives d ON d.id = c.detective_id "
        "WHERE c.district <> d.district ORDER BY c.id"
    ).fetchall()
'''

DETECTIVES = [(1, "rao", "north"), (2, "mia", "south"), (3, "kim", "east"), (4, "lee", "north")]
CASES = [
    (1, "Shop robbery", "north", 120.0, 1),
    (2, "Bank fraud", "south", 900.5, 2),
    (3, "Graffiti", "east", 45.0, None),
    (4, "Car theft", "north", 300.0, 1),
    (5, "Forgery", "south", 60.0, 3),
    (6, "Arson", "east", 500.0, 9),
    (7, "Pickpocket", "north", 15.0, 2),
]


def build():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE detectives (id INTEGER PRIMARY KEY, name TEXT, district TEXT)")
    conn.execute("CREATE TABLE cases (id INTEGER PRIMARY KEY, title TEXT, district TEXT, "
                 "value REAL, detective_id INTEGER)")
    conn.executemany("INSERT INTO detectives VALUES (?, ?, ?)", DETECTIVES)
    conn.executemany("INSERT INTO cases VALUES (?, ?, ?, ?, ?)", CASES)
    conn.commit()
    return conn


def check(m, t):
    inner = t.has(m, "cases_with_detective")
    left = t.has(m, "all_cases")
    un = t.has(m, "unassigned")
    load = t.has(m, "detective_load")
    cross = t.has(m, "cross_district")

    conn = build()
    try:
        t.eq("cases_with_detective", inner(conn),
             [("Shop robbery", "rao"), ("Bank fraud", "mia"), ("Car theft", "rao"),
              ("Forgery", "kim"), ("Pickpocket", "mia")],
             "INNER JOIN: Graffiti (NULL) and Arson (detective 9 is gone) drop out.")

        t.eq("all_cases", left(conn),
             [("Shop robbery", "rao"), ("Bank fraud", "mia"), ("Graffiti", None),
              ("Car theft", "rao"), ("Forgery", "kim"), ("Arson", None), ("Pickpocket", "mia")],
             "LEFT JOIN keeps every case; no match gives None.")

        got = un(conn)
        if got == ["Graffiti"]:
            t.ok("unassigned must also catch ORPHANED cases", False,
                 "Arson points at detective 9, who no longer exists. `detective_id IS NULL` "
                 "misses it. LEFT JOIN detectives and keep rows WHERE d.id IS NULL.")
        if got == ["Arson"]:
            t.ok("unassigned must also catch NULL detective ids", False,
                 "NOT IN never matches a NULL: the comparison is UNKNOWN. Use a LEFT JOIN "
                 "with WHERE d.id IS NULL, or NOT EXISTS.")
        t.eq("unassigned", got, ["Graffiti", "Arson"],
             "Cases with no real detective: NULL ids AND orphans, by case id. Plain titles.")

        rows = load(conn)
        t.ok("detective_load should return a list of rows", isinstance(rows, list),
             "Return conn.execute(...).fetchall().")
        t.eq("detective_load names and counts", [(r[0], r[1]) for r in rows],
             [("mia", 2), ("rao", 2), ("kim", 1), ("lee", 0)],
             "Start FROM detectives LEFT JOIN cases, so lee appears. COUNT(c.id), NOT COUNT(*): "
             "COUNT(*) counts lee's empty joined row as 1. Order by count DESC, then name.")
        for r, want in zip(rows, [915.5, 420.0, 60.0, 0]):
            t.near(f"total value for {r[0]}", r[2], want,
                   tip="SUM of nothing is NULL. Use COALESCE(SUM(c.value), 0).")

        t.eq("cross_district", cross(conn),
             [("Forgery", "south", "east"), ("Pickpocket", "north", "south")],
             "JOIN, then WHERE c.district <> d.district, by case id.")
    finally:
        conn.close()
