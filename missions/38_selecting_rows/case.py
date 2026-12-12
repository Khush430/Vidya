META = {
    "title": "Narrowing the Rows",
    "chapter": 9,
    "kind": "case",
    "needs": ["pandas"],
    "concepts": ["boolean filtering", "loc", "iloc", "index", "sort_values", "nlargest", "isin"],
    "story": (
        "The board's questions arrive one after another. Show me the south. Show me "
        "every order over 20. The top three. The north, but only in months 1 and 3. And "
        "the first order from the east, which is exactly where people trip, because "
        "pandas remembers where every row CAME from."
    ),
    "predict": {
        "code": 'import pandas as pd\ndf = pd.DataFrame({"x": [10, 20, 30]})\neast = df[df["x"] > 15]\nprint(east.index.tolist())',
        "answer": "[1, 2]",
        "explain": (
            "Filtering keeps each row's ORIGINAL index label. The rows that survived were "
            "labels 1 and 2, so the index is [1, 2], not [0, 1]. That is why east.loc[0] "
            "would fail with a KeyError, while east.iloc[0] (the first POSITION) works."
        ),
    },
    "hints": [
        'A filter is a mask in square brackets: df[df["district"] == d]. Combine conditions '
        'with & and |, each in its own brackets: df[(df["district"] == d) & (df["month"].isin(months))].',
        "big_orders: filter, then .sort_values(\"total\", ascending=False). top_n: df.nlargest(n, col). "
        "first_match: filter, then .iloc[0] (POSITION 0), not .loc[0] (LABEL 0). order_by_id: "
        'df.set_index("order_id").loc[order_id].to_dict().',
    ],
    "variants": [
        {"id": "query", "label": "Write the filters with df.query(\"...\")",
         "require": [".query("], "bonus": 10,
         "hint": 'df.query("district == @d and month in @months"). The @ pulls in a Python '
                 "variable. Some people find it far easier to read.",
         "example": '''
import pandas as pd


def in_district(df, d):
    return df.query("district == @d")


def big_orders(df, min_total):
    return df.query("total >= @min_total").sort_values("total", ascending=False)


def top_n(df, n, col):
    return df.nlargest(n, col)


def district_in_months(df, d, months):
    return df.query("district == @d and month in @months")


def first_match(df, d):
    return int(df.query("district == @d").iloc[0]["order_id"])


def order_by_id(df, order_id):
    return df.set_index("order_id").loc[order_id].to_dict()
'''},
        {"id": "sort_head", "label": "Get the top n with sort_values(...).head(n), no nlargest",
         "require": [".head("], "forbid": ["nlargest"], "bonus": 10,
         "hint": "df.sort_values(col, ascending=False).head(n). nlargest is a shortcut for "
                 "exactly this.",
         "example": '''
import pandas as pd


def in_district(df, d):
    return df[df["district"] == d]


def big_orders(df, min_total):
    return df[df["total"] >= min_total].sort_values("total", ascending=False)


def top_n(df, n, col):
    return df.sort_values(col, ascending=False).head(n)


def district_in_months(df, d, months):
    return df[(df["district"] == d) & (df["month"].isin(months))]


def first_match(df, d):
    return int(df[df["district"] == d].iloc[0]["order_id"])


def order_by_id(df, order_id):
    return df.set_index("order_id").loc[order_id].to_dict()
'''},
    ],
    "review": [
        {"q": "What is the difference between .loc and .iloc?",
         "a": ".loc selects by LABEL (the index value). .iloc selects by POSITION (0, 1, 2...). After filtering they are often different."},
        {"q": "How do you filter rows matching two conditions?",
         "a": "df[(cond1) & (cond2)], with & for and, | for or, and brackets around each condition. Python's and/or do not work here."},
        {"q": "Why can df.loc[0] fail after you filter a DataFrame?",
         "a": "Filtering keeps the original labels, so label 0 may have been filtered out. Use .iloc[0] for 'the first row', or reset_index(drop=True)."},
        {"q": "What does .isin([...]) do?",
         "a": "Gives True for rows whose value is in the list: a tidy replacement for a chain of == ... | == ... ."},
    ],
}

LESSON = """
LESSON 38 - Choosing rows
=========================

Filtering is a mask, just like NumPy
------------------------------------
    df["district"] == "south"        ->  a True/False Series, one value per row
    df[df["district"] == "south"]    ->  only the rows where it is True

Read the second line as "df, where district is south".

Several conditions
------------------
    df[(df["district"] == "north") & (df["month"] == 1)]      AND
    df[(df["district"] == "north") | (df["month"] == 1)]      OR
    df[~(df["district"] == "north")]                          NOT

Two rules that cause most pandas errors:
  1. Use & | ~, not and/or/not. Python's `and` cannot combine whole columns:
     "The truth value of a Series is ambiguous".
  2. Put brackets around EACH condition. & binds tighter than ==.

Handy shortcuts:
    df["month"].isin([1, 3])          month is 1 OR 3
    df["total"].between(10, 20)       10 <= total <= 20 (both ends included)

Sorting and the top N
---------------------
    df.sort_values("total", ascending=False)          biggest first
    df.sort_values(["district", "total"])             by district, then total
    df.nlargest(3, "total")                           the top 3 rows by total

The index REMEMBERS (the big trap)
----------------------------------
    df          index 0 1 2 3 4 5 6 7 8 9
    east = df[df["district"] == "east"]
    east        index 6 9                 the ORIGINAL labels are kept

    east.loc[0]     ->  KeyError: there is no row LABELLED 0 any more
    east.iloc[0]    ->  the first row by POSITION. Correct.

    .loc[...]   by LABEL (what the index says)
    .iloc[...]  by POSITION (0 = first, -1 = last), like a list

This is deliberate: pandas keeps labels so rows can be matched back to where
they came from. When you truly want a fresh 0, 1, 2..., call
.reset_index(drop=True).

Looking a row up by an id
-------------------------
    df.set_index("order_id").loc[9]              the row whose order_id is 9
    df.set_index("order_id").loc[9].to_dict()    as a plain dict

Making order_id the index turns "find the order" into an instant label lookup,
just like a dictionary key.

YOUR CASE
---------
Each order has order_id, customer, district, month, qty, price and total.

    in_district(df, d)               -> rows in district d
    big_orders(df, min_total)        -> rows with total >= min_total, biggest total first
    top_n(df, n, col)                -> the n rows with the largest col
    district_in_months(df, d, months)-> rows in district d AND whose month is in months
    first_match(df, d)               -> the order_id of the FIRST order in district d (an int)
    order_by_id(df, order_id)        -> that order's other fields as a dict
"""

SOLUTION = '''import pandas as pd


def in_district(df, d):
    return df[df["district"] == d]


def big_orders(df, min_total):
    return df[df["total"] >= min_total].sort_values("total", ascending=False)


def top_n(df, n, col):
    return df.nlargest(n, col)


def district_in_months(df, d, months):
    return df[(df["district"] == d) & (df["month"].isin(months))]


def first_match(df, d):
    return int(df[df["district"] == d].iloc[0]["order_id"])


def order_by_id(df, order_id):
    return df.set_index("order_id").loc[order_id].to_dict()
'''

ROWS = [
    (1, "ana", "north", 1, 2, 3.5), (2, "ben", "north", 1, 1, 12.0),
    (3, "cat", "south", 1, 5, 2.0), (4, "ana", "north", 2, 3, 4.0),
    (5, "dev", "south", 2, 1, 30.0), (6, "cat", "south", 2, 2, 2.5),
    (7, "eve", "east", 2, 4, 6.0), (8, "ben", "north", 3, 2, 11.0),
    (9, "dev", "south", 3, 3, 9.0), (10, "eve", "east", 3, 1, 4.0),
]


def frame():
    import pandas as pd
    df = pd.DataFrame(ROWS, columns=["order_id", "customer", "district", "month", "qty", "price"])
    df["total"] = df["qty"] * df["price"]
    return df


def _ids(t, label, got, tip=""):
    import pandas as pd
    t.ok(f"{label} must return a DataFrame", isinstance(got, pd.DataFrame), tip or "Return the filtered rows.")
    return [int(v) for v in got["order_id"].tolist()]


def check(m, t):
    df = frame()
    original = frame()

    t.eq("in_district south", _ids(t, "in_district", t.has(m, "in_district")(df, "south")),
         [3, 5, 6, 9], 'df[df["district"] == d]')
    t.eq("in_district nobody", _ids(t, "in_district", m.in_district(df, "west")), [],
         "No west orders: an empty table, not an error.")

    t.eq("big_orders", _ids(t, "big_orders", t.has(m, "big_orders")(df, 20)), [5, 9, 7, 8],
         'Keep total >= 20, then sort_values("total", ascending=False).')

    t.eq("top_n", _ids(t, "top_n", t.has(m, "top_n")(df, 3, "total")), [5, 9, 7],
         "df.nlargest(n, col)")

    t.eq("district_in_months", _ids(t, "district_in_months",
                                    t.has(m, "district_in_months")(df, "north", [1, 3])),
         [1, 2, 8], "(district == d) & (month.isin(months)), each condition in brackets.")

    got = t.has(m, "first_match")(df, "east")
    t.eq("first_match east", got, 7,
         "The first east row has LABEL 6. .loc[0] finds ana's order instead. Use .iloc[0] "
         "for the first POSITION.")
    t.eq("first_match south", m.first_match(df, "south"), 3)

    row = t.has(m, "order_by_id")(df, 9)
    t.ok("order_by_id must return a dict", isinstance(row, dict), ".loc[order_id].to_dict()")
    t.eq("order_by_id", {k: (v.item() if hasattr(v, "item") else v) for k, v in row.items()},
         {"customer": "dev", "district": "south", "month": 3, "qty": 3, "price": 9.0, "total": 27.0},
         'df.set_index("order_id").loc[order_id].to_dict()')

    t.frame("filtering must never change the original table", df, original)
