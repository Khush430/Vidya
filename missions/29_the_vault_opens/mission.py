# CASE 29: The Vault Opens
# `conn` is a sqlite3 connection. Run SQL with conn.execute(sql, params).
# NEVER build SQL by gluing text together. Always use ? placeholders.


def create_tables(conn):
    # Create the table (it must be safe to run twice: IF NOT EXISTS):
    #   suspects: id INTEGER PRIMARY KEY, name TEXT NOT NULL,
    #             district TEXT, age INTEGER
    pass   # YOUR CODE HERE


def add_suspect(conn, name, district, age):
    # INSERT one suspect using ? placeholders, commit, and return the new
    # row's id (cursor.lastrowid).
    pass   # YOUR CODE HERE


def all_names(conn):
    # Every suspect's name, in id order, as a plain list of strings.
    pass   # YOUR CODE HERE


def find_by_name(conn, name):
    # The row (id, name, district, age) for that exact name, or None.
    pass   # YOUR CODE HERE
