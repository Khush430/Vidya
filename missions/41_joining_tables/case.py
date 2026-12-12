META = {
    "title": "Joining the Tables",
    "chapter": 9,
    "kind": "case",
    "needs": ["pandas"],
    "concepts": ["merge", "left join", "anti-join", "validate", "pivot_table", "melt",
                 "wide vs long"],
    "story": (
        "Orders, customers and products live in three separate tables, exactly like the "
        "SQL vault. The board wants one table with everything on it, a list of orders "
        "pointing at customers who do not exist, the customers who never ordered, revenue "
        "by category, and a district-by-month grid for the slides. Then the grid has to go "
        "back to long format for the next analysis."
    ),
    "predict": {
        "code": 'import pandas as pd\nleft = pd.DataFrame({"id": [1, 2]})\nright = pd.DataFrame({"id": [1, 1], "x": ["a", "b"]})\nprint(len(left.merge(right, on="id", how="left")))',
        "answer": "3",
        "explain": (
            "id 1 appears TWICE in the right table, so the single left row with id 1 matches "
            "both and becomes TWO rows. id 2 matches nothing and stays as one row. 2 rows in, "
            "3 rows out. A duplicated key in a lookup table silently multiplies your data, "
            "and therefore your revenue. validate='many_to_one' turns that into a loud error."
        ),
    },
    "hints": [
        'enrich: orders.merge(customers, on="customer_id", how="left", validate="many_to_one"), '
        'then .merge(products, on="product_id", how="left", validate="many_to_one"), then add '
        'total = qty * price. orphan_orders: merge with indicator=True and keep rows where '
        '_merge == "left_only".',
        'customers_without_orders: the same idea the other way round: customers LEFT-joined to '
        'orders. revenue_by_category: groupby("category")["total"].sum(), biggest first. '
        'month_by_district: pivot_table(index="district", columns="month", values="total", '
        'aggfunc="sum", fill_value=0). back_to_long: wide.reset_index().melt(id_vars="district", '
        'var_name="month", value_name="total").',
    ],
    "variants": [
        {"id": "join", "label": "Build enrich() with DataFrame.join and set_index",
         "require": [".join("], "bonus": 10,
         "hint": 'orders.join(customers.set_index("customer_id"), on="customer_id", '
                 'validate="many_to_one"). join matches a column against the OTHER table\'s index.',
         "example": '''
import pandas as pd


def enrich(orders, customers, products):
    out = orders.join(customers.set_index("customer_id"), on="customer_id",
                      validate="many_to_one")
    out = out.join(products.set_index("product_id"), on="product_id",
                   validate="many_to_one")
    out["total"] = out["qty"] * out["price"]
    return out


def orphan_orders(orders, customers):
    m = orders.merge(customers, on="customer_id", how="left", indicator=True)
    return m.loc[m["_merge"] == "left_only", "order_id"].tolist()


def customers_without_orders(orders, customers):
    m = customers.merge(orders, on="customer_id", how="left", indicator=True)
    return sorted(m.loc[m["_merge"] == "left_only", "name"].tolist())


def revenue_by_category(enriched):
    return enriched.groupby("category")["total"].sum().sort_values(ascending=False)


def month_by_district(enriched):
    return enriched.pivot_table(index="district", columns="month", values="total",
                                aggfunc="sum", fill_value=0)


def back_to_long(wide):
    long = wide.reset_index().melt(id_vars="district", var_name="month", value_name="total")
    return long.sort_values(["district", "month"]).reset_index(drop=True)
'''},
        {"id": "isin", "label": "Find orphans and non-customers with ~isin(), no indicator",
         "require": ["isin("], "forbid": ["indicator"], "bonus": 10,
         "hint": '~orders["customer_id"].isin(customers["customer_id"]) is True for orders whose '
                 "customer does not exist: an anti-join in one line.",
         "example": '''
import pandas as pd


def enrich(orders, customers, products):
    out = orders.merge(customers, on="customer_id", how="left", validate="many_to_one")
    out = out.merge(products, on="product_id", how="left", validate="many_to_one")
    out["total"] = out["qty"] * out["price"]
    return out


def orphan_orders(orders, customers):
    return orders.loc[~orders["customer_id"].isin(customers["customer_id"]), "order_id"].tolist()


def customers_without_orders(orders, customers):
    return sorted(customers.loc[~customers["customer_id"].isin(orders["customer_id"]), "name"].tolist())


def revenue_by_category(enriched):
    return enriched.groupby("category")["total"].sum().sort_values(ascending=False)


def month_by_district(enriched):
    return enriched.pivot_table(index="district", columns="month", values="total",
                                aggfunc="sum", fill_value=0)


def back_to_long(wide):
    long = wide.reset_index().melt(id_vars="district", var_name="month", value_name="total")
    return long.sort_values(["district", "month"]).reset_index(drop=True)
'''},
    ],
    "review": [
        {"q": "What does how='left' keep in a merge?",
         "a": "Every row of the left table. Where there is no match on the right, the right-side columns are NaN."},
        {"q": "Why pass validate='many_to_one' when joining a lookup table?",
         "a": "It raises an error if the lookup key is duplicated, instead of silently multiplying your rows (and your totals)."},
        {"q": "What is the difference between wide and long format?",
         "a": "Wide has one column per category (e.g. one per month): good for humans and slides. Long has one row per observation with a 'month' column: good for groupby, plotting and modelling."},
        {"q": "What do pivot_table and melt do?",
         "a": "pivot_table turns long data into a wide grid (with aggregation). melt turns a wide grid back into long rows."},
    ],
}

LESSON = """
LESSON 41 - Joining and reshaping
=================================

merge: pandas' JOIN
-------------------
Exactly the idea from Case 31, now in pandas:

    orders.merge(customers, on="customer_id", how="left")

    how="inner"   only rows that match on both sides
    how="left"    every row of the LEFT table; no match gives NaN on the right
    how="right"   every row of the right table
    how="outer"   everything from both

For "add details to my orders", you nearly always want how="left": you must
not lose orders just because a lookup is missing.

The silent multiplier
---------------------
If the right table has the same key TWICE, every matching left row is
duplicated. Revenue doubles, and nothing warns you. Defend against it:

    orders.merge(products, on="product_id", how="left", validate="many_to_one")

"Many orders to ONE product." If products has a repeated product_id, pandas now
raises a MergeError instead of quietly corrupting your numbers. Put validate=
on every lookup join you write. It costs nothing.

Anti-joins: what is MISSING?
----------------------------
    m = orders.merge(customers, on="customer_id", how="left", indicator=True)
    m[m["_merge"] == "left_only"]        orders whose customer does not exist

indicator=True adds a _merge column saying "both", "left_only" or "right_only".
The same idea, shorter:

    orders[~orders["customer_id"].isin(customers["customer_id"])]

Wide and long: two shapes for the same facts
--------------------------------------------
LONG: one row per fact. Good for groupby, plotting and models.

    district  month  total
    north     1      3.0
    north     2      21.5

WIDE: one column per category. Good for people and slides.

    month     1     2     3
    north   3.0  21.5   8.0
    south   2.0   0.0   8.0

    long  -> wide :  df.pivot_table(index="district", columns="month",
                                    values="total", aggfunc="sum", fill_value=0)
    wide  -> long :  wide.reset_index().melt(id_vars="district",
                                             var_name="month", value_name="total")

fill_value=0 matters: "south sold nothing in month 2" is a real 0, and the grid
should say so rather than show a blank.

YOUR CASE
---------
    orders(order_id, customer_id, product_id, qty, month)
    customers(customer_id, name, district)
    products(product_id, product, category, price)

    enrich(orders, customers, products)        -> every order with customer and product
                                                  details and total = qty * price. Keep ALL
                                                  orders. Raise if a lookup key is duplicated.
    orphan_orders(orders, customers)           -> order_ids whose customer does not exist
    customers_without_orders(orders, customers)-> names of customers with no orders, A to Z
    revenue_by_category(enriched)              -> Series, biggest first
    month_by_district(enriched)                -> the district x month grid of total (0 if none)
    back_to_long(wide)                         -> columns district, month, total, sorted by
                                                  district then month, index 0, 1, 2...
"""

SOLUTION = '''import pandas as pd


def enrich(orders, customers, products):
    out = orders.merge(customers, on="customer_id", how="left", validate="many_to_one")
    out = out.merge(products, on="product_id", how="left", validate="many_to_one")
    out["total"] = out["qty"] * out["price"]
    return out


def orphan_orders(orders, customers):
    m = orders.merge(customers, on="customer_id", how="left", indicator=True)
    return m.loc[m["_merge"] == "left_only", "order_id"].tolist()


def customers_without_orders(orders, customers):
    m = customers.merge(orders, on="customer_id", how="left", indicator=True)
    return sorted(m.loc[m["_merge"] == "left_only", "name"].tolist())


def revenue_by_category(enriched):
    return enriched.groupby("category")["total"].sum().sort_values(ascending=False)


def month_by_district(enriched):
    return enriched.pivot_table(index="district", columns="month", values="total",
                                aggfunc="sum", fill_value=0)


def back_to_long(wide):
    long = wide.reset_index().melt(id_vars="district", var_name="month", value_name="total")
    return long.sort_values(["district", "month"]).reset_index(drop=True)
'''


def tables():
    import pandas as pd
    orders = pd.DataFrame(
        [(1, 101, "P1", 2, 1), (2, 102, "P2", 1, 1), (3, 101, "P3", 5, 2), (4, 103, "P1", 1, 2),
         (5, 999, "P2", 3, 2), (6, 102, "P3", 2, 3), (7, 103, "P2", 4, 3)],
        columns=["order_id", "customer_id", "product_id", "qty", "month"])
    customers = pd.DataFrame([(101, "ana", "north"), (102, "ben", "south"),
                              (103, "cat", "north"), (104, "dev", "east")],
                             columns=["customer_id", "name", "district"])
    products = pd.DataFrame([("P1", "milk", "dairy", 1.5), ("P2", "bread", "bakery", 2.0),
                             ("P3", "cheese", "dairy", 4.0)],
                            columns=["product_id", "product", "category", "price"])
    return orders, customers, products


def check(m, t):
    import pandas as pd
    orders, customers, products = tables()

    e = t.has(m, "enrich")(orders, customers, products)
    t.ok("enrich must return a DataFrame", isinstance(e, pd.DataFrame), "Return the merged table.")
    t.eq("enrich keeps every order", len(e), 7,
         'Use how="left": order 5 has no real customer, but it is still an order.')
    for col in ("name", "district", "category", "price", "total"):
        t.ok(f"enrich needs a '{col}' column", col in e.columns, "Merge customers AND products in.")
    e_sorted = e.sort_values("order_id")
    t.allclose("enrich total", e_sorted["total"].tolist(), [3.0, 2.0, 20.0, 1.5, 6.0, 8.0, 8.0],
               tip="total = qty * price")
    orphan_row = e_sorted[e_sorted["order_id"] == 5]
    t.ok("an order with an unknown customer has a missing name", bool(orphan_row["name"].isna().all()),
         "A left join leaves NaN where nothing matched.")

    dup_products = pd.concat([products, products.iloc[[0]]], ignore_index=True)
    t.raises("enrich must refuse a duplicated product key", lambda: m.enrich(orders, customers, dup_products),
             pd.errors.MergeError,
             "P1 appears twice, which would silently duplicate orders. Pass validate=\"many_to_one\".")

    t.eq("orphan_orders", [int(v) for v in t.has(m, "orphan_orders")(orders, customers)], [5],
         "Order 5 points at customer 999, who does not exist.")
    t.eq("customers_without_orders", t.has(m, "customers_without_orders")(orders, customers), ["dev"],
         "dev (104) never ordered. Flip the join round: customers on the left.")

    rev = t.has(m, "revenue_by_category")(e)
    t.ok("revenue_by_category must return a Series", isinstance(rev, pd.Series), "")
    t.eq("revenue_by_category order", list(rev.index), ["dairy", "bakery"], "Biggest first.")
    t.allclose("revenue_by_category", rev.tolist(), [32.5, 16.0])

    wide = t.has(m, "month_by_district")(e)
    t.ok("month_by_district must return a DataFrame", isinstance(wide, pd.DataFrame), "pivot_table(...)")
    t.eq("month_by_district rows", sorted(wide.index.tolist()), ["north", "south"],
         "Order 5 has no district, so it has no row.")
    t.eq("month_by_district columns", [int(c) for c in wide.columns], [1, 2, 3], "One column per month.")
    t.allclose("month_by_district north", wide.loc["north"].tolist(), [3.0, 21.5, 8.0])
    t.allclose("month_by_district south", wide.loc["south"].tolist(), [2.0, 0.0, 8.0],
               tip="fill_value=0: the south sold nothing in month 2, a real zero.")

    long = t.has(m, "back_to_long")(wide)
    t.ok("back_to_long must return a DataFrame", isinstance(long, pd.DataFrame), "")
    t.eq("back_to_long columns", list(long.columns), ["district", "month", "total"],
         'melt(id_vars="district", var_name="month", value_name="total")')
    t.eq("back_to_long rows", [(r.district, int(r.month), float(r.total)) for r in long.itertuples()],
         [("north", 1, 3.0), ("north", 2, 21.5), ("north", 3, 8.0),
          ("south", 1, 2.0), ("south", 2, 0.0), ("south", 3, 8.0)],
         "Sort by district then month, and reset the index.")
