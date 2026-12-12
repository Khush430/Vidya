import os
import sqlite3
import tempfile

META = {
    "title": "The Vault Opens",
    "chapter": 7,
    "kind": "case",
    "concepts": ["sqlite3", "CREATE TABLE", "INSERT", "SELECT", "parameters",
                 "SQL injection", "commit", "constraints"],
    "story": (
        "The agency's records outgrew files. Thousands of suspects, searched dozens of "
        "times a day, by several detectives at once. That is a job for a database. "
        "SQLite ships inside Python, so the vault is already in your toolkit. Build the "
        "suspects table, fill it, search it, and lock it against the oldest attack in "
        "the book."
    ),
    "predict": {
        "code": 'name = "x\' OR \'1\'=\'1"\nsql = "SELECT * FROM suspects WHERE name = \'" + name + "\'"\nprint(sql)',
        "answer": "SELECT * FROM suspects WHERE name = 'x' OR '1'='1'",
        "explain": (
            "Gluing user text into SQL lets the text become PART OF THE QUERY. The quote "
            "closes the name early and OR '1'='1' is always true, so this returns EVERY "
            "suspect. That is SQL injection, one of the most exploited bugs in history. "
            "The fix is never to build SQL with + or f-strings: use ? placeholders."
        ),
    },
    "hints": [
        'conn.execute("CREATE TABLE IF NOT EXISTS suspects (id INTEGER PRIMARY KEY, '
        'name TEXT NOT NULL, district TEXT, age INTEGER)"). For add_suspect: '
        'cur = conn.execute("INSERT INTO suspects (name, district, age) VALUES (?, ?, ?)", '
        "(name, district, age)), then conn.commit() and return cur.lastrowid.",
        'all_names: [row[0] for row in conn.execute("SELECT name FROM suspects ORDER BY id")]. '
        'find_by_name: conn.execute("SELECT id, name, district, age FROM suspects WHERE name = ?", '
        "(name,)).fetchone(). Note the comma: (name,) is a one-item tuple.",
    ],
    "variants": [
        {"id": "named_params", "label": "Use named placeholders (:name) instead of ?",
         "require": [":name"], "forbid": ["?"], "bonus": 10,
         "hint": 'VALUES (:name, :district, :age) with a dict {"name": name, ...}. '
                 "Clearer when a query has many parameters.",
         "example": '''
def create_tables(conn):
    conn.execute(
        "CREATE TABLE IF NOT EXISTS suspects ("
        "id INTEGER PRIMARY KEY, name TEXT NOT NULL, district TEXT, age INTEGER)"
    )
    conn.commit()


def add_suspect(conn, name, district, age):
    cur = conn.execute(
        "INSERT INTO suspects (name, district, age) VALUES (:name, :district, :age)",
        {"name": name, "district": district, "age": age},
    )
    conn.commit()
    return cur.lastrowid


def all_names(conn):
    return [row[0] for row in conn.execute("SELECT name FROM suspects ORDER BY id")]


def find_by_name(conn, name):
    return conn.execute(
        "SELECT id, name, district, age FROM suspects WHERE name = :name",
        {"name": name},
    ).fetchone()
'''},
        {"id": "with_conn", "label": "Commit with `with conn:` transactions instead of conn.commit()",
         "require": ["with conn"], "forbid": [".commit("], "bonus": 15,
         "hint": "with conn: ...execute... commits automatically when the block ends, and "
                 "ROLLS BACK if an error happens inside. All or nothing.",
         "example": '''
def create_tables(conn):
    with conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS suspects ("
            "id INTEGER PRIMARY KEY, name TEXT NOT NULL, district TEXT, age INTEGER)"
        )


def add_suspect(conn, name, district, age):
    with conn:
        cur = conn.execute(
            "INSERT INTO suspects (name, district, age) VALUES (?, ?, ?)",
            (name, district, age),
        )
    return cur.lastrowid


def all_names(conn):
    return [row[0] for row in conn.execute("SELECT name FROM suspects ORDER BY id")]


def find_by_name(conn, name):
    return conn.execute(
        "SELECT id, name, district, age FROM suspects WHERE name = ?", (name,)
    ).fetchone()
'''},
    ],
    "review": [
        {"q": "What is SQL injection and how do you prevent it?",
         "a": "When user text is glued into a SQL string it can change the query itself. Prevent it by always passing values through placeholders (? or :name), never with + or f-strings."},
        {"q": "What does conn.commit() do, and what happens if you forget it?",
         "a": "It makes your changes permanent. Forget it and other connections never see them, and they are lost when the program ends."},
        {"q": "What does INTEGER PRIMARY KEY give you in SQLite?",
         "a": "A unique id for every row, filled in automatically when you insert without one."},
        {"q": "What is a NOT NULL constraint for?",
         "a": "It makes the database itself refuse a row with that value missing, so bad data cannot get in even if the code has a bug."},
    ],
}

LESSON = """
LESSON 29 - The database vault
==============================

A database is a set of TABLES. A table is exactly what you built from CSVs:
rows and columns. The difference is that the database keeps it safe on disk,
searches it fast, lets many people use it at once, and refuses bad data.

SQL is the language you use to talk to it. It is asked in nearly every data
interview, and it has barely changed in 40 years, so learning it pays forever.

Connecting
----------
    import sqlite3
    conn = sqlite3.connect("agency.db")    # a file on disk
    conn = sqlite3.connect(":memory:")     # a throwaway database in memory

Creating a table
----------------
    CREATE TABLE IF NOT EXISTS suspects (
        id       INTEGER PRIMARY KEY,     -- unique, filled in automatically
        name     TEXT NOT NULL,           -- the database REFUSES a missing name
        district TEXT,
        age      INTEGER
    )

IF NOT EXISTS makes it safe to run twice. NOT NULL is a CONSTRAINT: even if
your Python has a bug, the database will not let a nameless suspect in.

Inserting, safely
-----------------
    cur = conn.execute(
        "INSERT INTO suspects (name, district, age) VALUES (?, ?, ?)",
        (name, district, age),
    )
    conn.commit()
    cur.lastrowid      # the id the new row was given

The ? marks are PLACEHOLDERS. sqlite3 slots the values in safely, quoting them
correctly. Then conn.commit() makes the change permanent. Forget to commit and
other connections never see the row, and it vanishes when the program ends.

Reading
-------
    conn.execute("SELECT name FROM suspects ORDER BY id").fetchall()
        ->  [("rao",), ("mia",)]           a list of TUPLES, one per row

    conn.execute("SELECT * FROM suspects WHERE name = ?", ("mia",)).fetchone()
        ->  (2, "mia", "south", 32)        one row, or None if there is no match

Rows always come back as tuples, even with one column, so ("rao",) not "rao".
Note the comma in ("mia",): without it, Python sees just a string in brackets.

THE ONE RULE: never build SQL out of user text
----------------------------------------------
    # NEVER
    conn.execute("SELECT * FROM suspects WHERE name = '" + name + "'")
    conn.execute(f"SELECT * FROM suspects WHERE name = '{name}'")

If name is  O'Brien , the apostrophe breaks the query. If name is
x' OR '1'='1 , the query becomes "...WHERE name = 'x' OR '1'='1'", which
is always true, and you have handed over the entire table. That is SQL
injection: decades old, and it still causes major breaches every year.

Placeholders make it impossible: the value is always treated as DATA, never as
part of the SQL. Use them every single time, even when you "know" the input is
safe.

YOUR CASE
---------
    create_tables(conn)                     the suspects table above (safe to call twice)
    add_suspect(conn, name, district, age)  insert with placeholders, commit, return the new id
    all_names(conn)                         every name, in id order, as a list of strings
    find_by_name(conn, name)                (id, name, district, age) or None
"""

SOLUTION = '''def create_tables(conn):
    conn.execute(
        "CREATE TABLE IF NOT EXISTS suspects ("
        "id INTEGER PRIMARY KEY, name TEXT NOT NULL, district TEXT, age INTEGER)"
    )
    conn.commit()


def add_suspect(conn, name, district, age):
    cur = conn.execute(
        "INSERT INTO suspects (name, district, age) VALUES (?, ?, ?)",
        (name, district, age),
    )
    conn.commit()
    return cur.lastrowid


def all_names(conn):
    return [row[0] for row in conn.execute("SELECT name FROM suspects ORDER BY id")]


def find_by_name(conn, name):
    return conn.execute(
        "SELECT id, name, district, age FROM suspects WHERE name = ?", (name,)
    ).fetchone()
'''


def check(m, t):
    create = t.has(m, "create_tables")
    add = t.has(m, "add_suspect")
    names = t.has(m, "all_names")
    find = t.has(m, "find_by_name")

    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "agency.db")
        conn = sqlite3.connect(path)
        try:
            create(conn)
            cols = [r[1] for r in conn.execute("PRAGMA table_info(suspects)")]
            t.eq("suspects table columns", cols, ["id", "name", "district", "age"],
                 "CREATE TABLE suspects (id INTEGER PRIMARY KEY, name TEXT NOT NULL, "
                 "district TEXT, age INTEGER)")
            create(conn)  # must be safe to run twice

            rid = add(conn, "rao", "north", 40)
            t.eq("add_suspect returns the new id", rid, 1, "Return cur.lastrowid.")
            t.eq("second id", add(conn, "mia", "south", 32), 2, "Ids count up automatically.")
            add(conn, "O'Brien", "east", 51)

            other = sqlite3.connect(path)
            try:
                seen = other.execute("SELECT COUNT(*) FROM suspects").fetchone()[0]
            finally:
                other.close()
            t.eq("rows must be COMMITTED", seen, 3,
                 "Another connection cannot see your rows. Call conn.commit() after inserting.")

            t.eq("all_names", names(conn), ["rao", "mia", "O'Brien"],
                 "Return plain strings in id order, not tuples.")
            t.eq("find_by_name", find(conn, "mia"), (2, "mia", "south", 32),
                 "One row as a tuple: (id, name, district, age). Use fetchone().")
            t.eq("find_by_name with no match", find(conn, "kim"), None,
                 "fetchone() gives None when nothing matches.")
            t.eq("find_by_name with an apostrophe", find(conn, "O'Brien"),
                 (3, "O'Brien", "east", 51),
                 "Gluing the name into the SQL breaks on the apostrophe. Use a ? placeholder.")
            t.eq("SQL injection must NOT work", find(conn, "x' OR '1'='1"), None,
                 "This name returned a real row: the text became part of your SQL. Use ? placeholders.")

            t.raises("a missing name is refused by the database",
                     lambda: add(conn, None, "x", 1), sqlite3.IntegrityError,
                     "Declare name as TEXT NOT NULL.")
        finally:
            conn.close()
