META = {
    "title": "The Group Detectives",
    "chapter": 9,
    "kind": "case",
    "needs": ["pandas"],
    "concepts": ["groupby", "split-apply-combine", "agg", "named aggregation",
                 "transform", "share of total"],
    "story": (
        "Every board meeting asks the same shape of question: per district, per "
        "customer, per month. How many orders? How much revenue? Who is the top "
        "customer in each district? What share of its district's money did each order "
        "bring in? One idea answers all of them: split the table into groups, do "
        "something to each group, and put the answers back together."
    ),
    "predict": {
        "code": 'import pandas as pd\ndf = pd.DataFrame({"k": ["a", "b", "a"], "x": [1, 2, 3]})\nprint(df.groupby("k")["x"].sum().tolist(), df.groupby("k")["x"].transform("sum").tolist())',
        "answer": "[4, 2] [4, 2, 4]",
        "explain": (
            "sum() collapses each group to ONE row: a = 1 + 3 = 4 and b = 2. transform('sum') "
            "computes the same group totals but writes them back onto EVERY original row, "
            "so the result is as long as the table: [4, 2, 4]. Use transform whenever you "
            "need a group number next to each row, such as a share or a group mean."
        ),
    },
    "hints": [
        'orders_per_district: df.groupby("district").size(). revenue_by_district: '
        'df.groupby("district")["total"].sum().sort_values(ascending=False). district_summary: '
        '.agg(orders=("order_id", "count"), revenue=("total", "sum"), avg_order=("total", "mean")), '
        "then round avg_order and sort by revenue.",
        'with_share: out = df.copy(); out["share"] = (out["total"] / '
        'out.groupby("district")["total"].transform("sum")).round(3). top_customer: total per '
        "(district, customer) first, then the biggest in each district: sort and "
        '.drop_duplicates("district"), or .idxmax().',
    ],
    "variants": [
        {"id": "value_counts", "label": "Count orders with value_counts() instead of groupby",
         "require": [".value_counts("], "bonus": 10,
         "hint": 'df["district"].value_counts() counts each value; add .sort_index() so the '
                 "districts come out A to Z, then match the name the test expects.",
         "example": '''
import pandas as pd


def orders_per_district(df):
    s = df["district"].value_counts().sort_index()
    s.index.name = "district"
    return s.rename("orders")


def revenue_by_district(df):
    return df.groupby("district")["total"].sum().sort_values(ascending=False)


def district_summary(df):
    out = df.groupby("district").agg(
        orders=("order_id", "count"), revenue=("total", "sum"), avg_order=("total", "mean"))
    out["avg_order"] = out["avg_order"].round(2)
    return out.sort_values("revenue", ascending=False)


def with_share(df):
    out = df.copy()
    out["share"] = (out["total"] / out.groupby("district")["total"].transform("sum")).round(3)
    return out


def top_customer(df):
    spend = df.groupby(["district", "customer"], as_index=False)["total"].sum()
    spend = spend.rename(columns={"total": "spend"})
    best = spend.sort_values(["district", "spend"], ascending=[True, False])
    return best.drop_duplicates("district").reset_index(drop=True)
'''},
        {"id": "idxmax", "label": "Find each district's top customer with idxmax()",
         "require": [".idxmax("], "bonus": 15,
         "hint": "spend.groupby(\"district\")[\"spend\"].idxmax() gives the ROW LABEL of each "
                 "district's maximum. spend.loc[those labels] pulls the winning rows out.",
         "example": '''
import pandas as pd


def orders_per_district(df):
    return df.groupby("district").size().rename("orders")


def revenue_by_district(df):
    return df.groupby("district")["total"].sum().sort_values(ascending=False)


def district_summary(df):
    out = df.groupby("district").agg(
        orders=("order_id", "count"), revenue=("total", "sum"), avg_order=("total", "mean"))
    out["avg_order"] = out["avg_order"].round(2)
    return out.sort_values("revenue", ascending=False)


def with_share(df):
    out = df.copy()
    out["share"] = (out["total"] / out.groupby("district")["total"].transform("sum")).round(3)
    return out


def top_customer(df):
    spend = df.groupby(["district", "customer"], as_index=False)["total"].sum()
    spend = spend.rename(columns={"total": "spend"})
    winners = spend.groupby("district")["spend"].idxmax()
    return spend.loc[winners].sort_values("district").reset_index(drop=True)
'''},
    ],
    "review": [
        {"q": "What does split-apply-combine mean?",
         "a": "Split the rows into groups by a key, apply a calculation to each group, then combine the answers into one result. It is what groupby does."},
        {"q": "What is the difference between .agg('sum') and .transform('sum') after a groupby?",
         "a": "agg returns one row per GROUP. transform returns one value per ORIGINAL ROW (the group's result repeated), so it lines up with the table."},
        {"q": "How do you name the output columns of a groupby aggregation?",
         "a": "Named aggregation: .agg(revenue=('total', 'sum'), orders=('order_id', 'count'))."},
        {"q": "Which three tools from earlier chapters does groupby replace?",
         "a": "The tally dict from Case 7, the group-by-sum from Case 14, and SQL's GROUP BY from Case 30."},
    ],
}

LESSON = """
LESSON 40 - groupby: split, apply, combine
==========================================

You have done this three times already:
    Case 7     counts[item] = counts.get(item, 0) + 1          plain Python
    Case 14    totals[key] = totals.get(key, 0) + value        plain Python
    Case 30    SELECT district, SUM(total) ... GROUP BY ...     SQL

In pandas it is one line, and it is the most important line in this chapter:

    df.groupby("district")["total"].sum()

Read it as: SPLIT the rows by district, APPLY sum to each group's totals,
COMBINE the answers into one Series indexed by district.

Real life: sorting a pile of receipts into one envelope per district, adding up
each envelope, and writing the totals on a summary sheet.

The pieces
----------
    df.groupby("district").size()                  rows per group
    df.groupby("district")["total"].sum()          one column, one calculation
    df.groupby("district")["total"].mean()         .min() .max() .median() .count()
    df.groupby(["district", "month"])["total"].sum()    several keys at once

Several answers at once: named aggregation
------------------------------------------
    df.groupby("district").agg(
        orders=("order_id", "count"),
        revenue=("total", "sum"),
        avg_order=("total", "mean"),
    )

Each line is  new_name=(column, calculation). The result is a tidy table with
exactly the columns you named, one row per district.

transform: a group's answer on EVERY row
----------------------------------------
agg/sum COLLAPSE each group to one row. Sometimes you need the group's number
next to each original row, for example "what share of its district's revenue
did this order bring?":

    district_total = df.groupby("district")["total"].transform("sum")
    df["total"] / district_total

transform returns a Series as long as the table, lined up row for row. It is the
pandas version of a SQL window function: SUM(total) OVER (PARTITION BY district).

The top item per group
----------------------
1. Build the totals you rank by: spend per (district, customer).
2. Pick the biggest in each district. Either sort and keep the first row per
   district (drop_duplicates("district")), or use idxmax.

as_index=False keeps the group keys as normal columns instead of the index,
which makes the result easier to read and to merge later.

YOUR CASE
---------
Orders have order_id, customer, district, month, qty, price and total.

    orders_per_district(df)  -> Series: number of orders per district, districts A to Z
    revenue_by_district(df)  -> Series: total revenue per district, biggest first
    district_summary(df)     -> DataFrame indexed by district with columns orders,
                                revenue and avg_order (2 dp), biggest revenue first
    with_share(df)           -> a COPY with a new column `share`: each order's total
                                divided by its district's total, rounded to 3 dp
    top_customer(df)         -> DataFrame with columns district, customer, spend: the
                                biggest-spending customer in each district, districts A to Z
"""

SOLUTION = '''import pandas as pd


def orders_per_district(df):
    return df.groupby("district").size().rename("orders")


def revenue_by_district(df):
    return df.groupby("district")["total"].sum().sort_values(ascending=False)


def district_summary(df):
    out = df.groupby("district").agg(
        orders=("order_id", "count"), revenue=("total", "sum"), avg_order=("total", "mean"))
    out["avg_order"] = out["avg_order"].round(2)
    return out.sort_values("revenue", ascending=False)


def with_share(df):
    out = df.copy()
    out["share"] = (out["total"] / out.groupby("district")["total"].transform("sum")).round(3)
    return out


def top_customer(df):
    spend = df.groupby(["district", "customer"], as_index=False)["total"].sum()
    spend = spend.rename(columns={"total": "spend"})
    best = spend.sort_values(["district", "spend"], ascending=[True, False])
    return best.drop_duplicates("district").reset_index(drop=True)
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


def check(m, t):
    import pandas as pd
    df = frame()

    counts = t.has(m, "orders_per_district")(df)
    t.ok("orders_per_district must return a Series", isinstance(counts, pd.Series),
         'df.groupby("district").size()')
    t.eq("orders_per_district", {k: int(v) for k, v in counts.items()},
         {"east": 2, "north": 4, "south": 4}, "Rows per district.")
    t.eq("orders_per_district order", list(counts.index), ["east", "north", "south"],
         "Districts A to Z (groupby sorts its keys for you).")

    rev = t.has(m, "revenue_by_district")(df)
    t.ok("revenue_by_district must return a Series", isinstance(rev, pd.Series), "")
    t.eq("revenue_by_district order", list(rev.index), ["south", "north", "east"],
         "sort_values(ascending=False): biggest first.")
    t.allclose("revenue_by_district values", rev.tolist(), [72.0, 53.0, 28.0])

    summ = t.has(m, "district_summary")(df)
    want = pd.DataFrame({"orders": [4, 4, 2], "revenue": [72.0, 53.0, 28.0],
                         "avg_order": [18.0, 13.25, 14.0]},
                        index=pd.Index(["south", "north", "east"], name="district"))
    t.frame("district_summary", summ, want,
            tip='.agg(orders=("order_id", "count"), revenue=("total", "sum"), avg_order=("total", "mean")), '
                "round avg_order to 2 dp, sort by revenue (biggest first).")

    before = frame()
    shared = t.has(m, "with_share")(df)
    t.ok("with_share adds a 'share' column", isinstance(shared, pd.DataFrame) and "share" in shared,
         'out["share"] = out["total"] / <district total from transform>')
    t.allclose("with_share", shared["share"].tolist(),
               [0.132, 0.226, 0.139, 0.226, 0.417, 0.069, 0.857, 0.415, 0.375, 0.143],
               tip='Divide by groupby("district")["total"].transform("sum"), round to 3 dp.')
    t.frame("with_share must not change the original", df, before)
    sums = shared.groupby("district")["share"].sum()
    t.allclose("each district's shares add up to about 1", sums.tolist(), [1.0, 1.0, 1.0], tol=0.01)

    top = t.has(m, "top_customer")(df)
    t.ok("top_customer must return a DataFrame", isinstance(top, pd.DataFrame), "")
    t.eq("top_customer columns", list(top.columns), ["district", "customer", "spend"],
         'Use as_index=False and rename total to "spend".')
    t.eq("top_customer", [(r.district, r.customer, float(r.spend)) for r in top.itertuples()],
         [("east", "eve", 28.0), ("north", "ben", 34.0), ("south", "dev", 57.0)],
         "Total spend per (district, customer) first, then the biggest in each district. "
         "ben spent 12 + 22 = 34 in the north; ana only 19.")
