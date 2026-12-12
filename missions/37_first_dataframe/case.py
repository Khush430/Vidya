META = {
    "title": "The Spreadsheet Killer",
    "chapter": 9,
    "kind": "case",
    "needs": ["pandas"],
    "concepts": ["pandas", "DataFrame", "Series", "columns", "shape", "assign"],
    "story": (
        "The grocery chain's order book is a list of records, one dict per order. In "
        "Chapter 4 you wrote loops to pull out columns and add totals. pandas turns the "
        "whole list into a TABLE that knows its own columns, does maths on whole "
        "columns at once, and summarises itself in one line."
    ),
    "predict": {
        "code": 'import pandas as pd\ndf = pd.DataFrame({"a": [1, 2], "b": [3, 4]})\nprint(type(df["a"]).__name__, type(df[["a"]]).__name__)',
        "answer": "Series DataFrame",
        "explain": (
            "One pair of brackets with one name gives ONE column: a Series. Double brackets "
            "hold a LIST of names, so you get a smaller table: a DataFrame, even when the "
            "list has only one name in it. Single column, Series; list of columns, DataFrame."
        ),
    },
    "hints": [
        "make_frame: pd.DataFrame(records). size: df.shape. column_names: list(df.columns). "
        "one_column: df[name]. some_columns: df[names], where names is a list.",
        "add_total: out = df.copy(); out[\"total\"] = out[\"qty\"] * out[\"price\"]; return out. "
        "Column maths works on every row at once, like NumPy. summary: s = df[col], then "
        "s.mean(), s.min(), s.max() and s.count(), each converted with float() or int().",
    ],
    "variants": [
        {"id": "assign", "label": "Add the column with df.assign(...) instead of copy-then-set",
         "require": [".assign("], "bonus": 10,
         "hint": "df.assign(total=df[\"qty\"] * df[\"price\"]) returns a NEW DataFrame and never "
                 "touches the original. It also chains nicely: df.assign(...).sort_values(...).",
         "example": '''
import pandas as pd


def make_frame(records):
    return pd.DataFrame(records)


def size(df):
    return df.shape


def column_names(df):
    return list(df.columns)


def one_column(df, name):
    return df[name]


def some_columns(df, names):
    return df[names]


def add_total(df):
    return df.assign(total=df["qty"] * df["price"])


def summary(df, col):
    s = df[col]
    return {"mean": float(s.mean()), "min": float(s.min()),
            "max": float(s.max()), "count": int(s.count())}
'''},
        {"id": "describe", "label": "Build summary() from df[col].describe()",
         "require": [".describe("], "bonus": 10,
         "hint": "df[col].describe() returns count, mean, std, min, quartiles and max in one "
                 "Series. Pick the four you need out of it by name: d[\"mean\"].",
         "example": '''
import pandas as pd


def make_frame(records):
    return pd.DataFrame(records)


def size(df):
    return df.shape


def column_names(df):
    return list(df.columns)


def one_column(df, name):
    return df[name]


def some_columns(df, names):
    return df[names]


def add_total(df):
    out = df.copy()
    out["total"] = out["qty"] * out["price"]
    return out


def summary(df, col):
    d = df[col].describe()
    return {"mean": float(d["mean"]), "min": float(d["min"]),
            "max": float(d["max"]), "count": int(d["count"])}
'''},
    ],
    "review": [
        {"q": "What is the difference between a Series and a DataFrame?",
         "a": "A Series is one labelled column. A DataFrame is a table of several Series that share the same row labels (the index)."},
        {"q": "What do df['a'] and df[['a']] return?",
         "a": "df['a'] is a Series (one column). df[['a']] is a DataFrame with one column, because you passed a list."},
        {"q": "Why return a new DataFrame instead of adding a column to the one you were given?",
         "a": "Changing the caller's data behind their back causes bugs far from the cause. copy() then set, or assign(), keeps the original intact."},
        {"q": "What does df.shape give you?",
         "a": "A tuple (number of rows, number of columns)."},
    ],
}

LESSON = """
LESSON 37 - pandas: tables that think in columns
================================================

Real life: a spreadsheet. Each COLUMN has a name and one kind of data; each ROW
is one record. pandas gives Python exactly that, and it is the single most used
tool in data science.

    import pandas as pd

    records = [
        {"order_id": 1, "customer": "ana", "qty": 2, "price": 3.5},
        {"order_id": 2, "customer": "ben", "qty": 1, "price": 12.0},
    ]
    df = pd.DataFrame(records)

       order_id customer  qty  price
    0         1      ana    2    3.5
    1         2      ben    1   12.0

The numbers 0, 1 down the left are the INDEX: a label for each row.

Two kinds of object
-------------------
    df            a DataFrame: the whole table
    df["qty"]     a Series: ONE column, with the same index

A DataFrame is a set of Series stuck side by side, sharing the index.

Looking at it
-------------
    df.shape            (2, 4)       rows, columns
    df.columns          the column names
    df.head()           the first 5 rows: always look at your data first
    df.dtypes           the type of each column
    df.describe()       count, mean, std, min, quartiles and max for every number column

Choosing columns
----------------
    df["customer"]                   one column            -> Series
    df[["customer", "qty"]]          a LIST of columns     -> DataFrame

The double brackets are not special syntax. The outer pair means "select"; the
inner pair is an ordinary Python list of names.

Column maths: like NumPy, all rows at once
------------------------------------------
    df["qty"] * df["price"]          ->  a Series of every row's total

Pandas lines the rows up by INDEX, multiplies, and gives you a new Series. No
loop. (Underneath, each column IS a NumPy array.)

Adding a column, safely
-----------------------
    out = df.copy()
    out["total"] = out["qty"] * out["price"]

or, in one step that always returns a new table:

    df.assign(total=df["qty"] * df["price"])

Do not quietly add columns to a DataFrame somebody handed you. Their code may
depend on it staying as it was.

Summaries
---------
    df["total"].mean()   .median()   .min()   .max()   .sum()   .count()   .std()

These return NumPy numbers. Wrap them in float() or int() when you want plain
Python values. Note that pandas' .std() is the SAMPLE std (ddof=1), unlike NumPy.

YOUR CASE
---------
    make_frame(records)      -> a DataFrame from a list of dicts
    size(df)                 -> (rows, columns)
    column_names(df)         -> the column names as a plain list
    one_column(df, name)     -> that column as a Series
    some_columns(df, names)  -> just those columns, as a DataFrame
    add_total(df)            -> a NEW DataFrame with total = qty * price added.
                                The original must be unchanged.
    summary(df, col)         -> {"mean": float, "min": float, "max": float, "count": int}
"""

SOLUTION = '''import pandas as pd


def make_frame(records):
    return pd.DataFrame(records)


def size(df):
    return df.shape


def column_names(df):
    return list(df.columns)


def one_column(df, name):
    return df[name]


def some_columns(df, names):
    return df[names]


def add_total(df):
    out = df.copy()
    out["total"] = out["qty"] * out["price"]
    return out


def summary(df, col):
    s = df[col]
    return {"mean": float(s.mean()), "min": float(s.min()),
            "max": float(s.max()), "count": int(s.count())}
'''

ROWS = [
    (1, "ana", "north", 1, 2, 3.5), (2, "ben", "north", 1, 1, 12.0),
    (3, "cat", "south", 1, 5, 2.0), (4, "ana", "north", 2, 3, 4.0),
    (5, "dev", "south", 2, 1, 30.0), (6, "cat", "south", 2, 2, 2.5),
    (7, "eve", "east", 2, 4, 6.0), (8, "ben", "north", 3, 2, 11.0),
    (9, "dev", "south", 3, 3, 9.0), (10, "eve", "east", 3, 1, 4.0),
]
COLS = ["order_id", "customer", "district", "month", "qty", "price"]


def records():
    return [dict(zip(COLS, r)) for r in ROWS]


def check(m, t):
    import pandas as pd

    df = t.has(m, "make_frame")(records())
    t.ok("make_frame must return a DataFrame", isinstance(df, pd.DataFrame),
         "pd.DataFrame(records)")
    t.eq("make_frame rows", len(df), 10, "One row per record.")

    shape = t.has(m, "size")(df)
    t.eq("size", tuple(shape) if shape is not None else None, (10, 6), "df.shape")
    t.eq("column_names", t.has(m, "column_names")(df), COLS,
         "list(df.columns) gives a plain list.")

    col = t.has(m, "one_column")(df, "customer")
    t.ok("one_column must return a Series", isinstance(col, pd.Series), 'df["customer"]: single brackets.')
    t.eq("one_column values", col.tolist()[:3], ["ana", "ben", "cat"])

    some = t.has(m, "some_columns")(df, ["customer", "qty"])
    t.ok("some_columns must return a DataFrame", isinstance(some, pd.DataFrame),
         'df[["customer", "qty"]]: a LIST of names inside the brackets.')
    t.eq("some_columns columns", list(some.columns), ["customer", "qty"])

    before = df.copy()
    out = t.has(m, "add_total")(df)
    t.ok("add_total must return a DataFrame", isinstance(out, pd.DataFrame), "Return the new table.")
    t.ok("add_total adds a 'total' column", "total" in out.columns, 'out["total"] = ...')
    t.allclose("add_total values", out["total"].tolist(),
               [7.0, 12.0, 10.0, 12.0, 30.0, 5.0, 24.0, 22.0, 27.0, 4.0], tip="qty * price, every row at once.")
    t.ok("add_total must not change the original", "total" not in df.columns,
         "Work on df.copy(), or use df.assign(...). The caller's table must stay as it was.")
    t.frame("the original table must be untouched", df, before)

    s = t.has(m, "summary")(out, "total")
    t.ok("summary must return a dict with mean, min, max and count",
         isinstance(s, dict) and sorted(s) == ["count", "max", "mean", "min"],
         'Return {"mean": ..., "min": ..., "max": ..., "count": ...}')
    t.near("summary mean", s["mean"], 15.3)
    t.near("summary min", s["min"], 4.0)
    t.near("summary max", s["max"], 30.0)
    t.eq("summary count", s["count"], 10, "int(s.count())")
