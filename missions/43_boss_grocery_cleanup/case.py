META = {
    "title": "BOSS CASE: The Grocery Clean-up",
    "chapter": 9,
    "kind": "boss",
    "needs": ["pandas"],
    "concepts": ["read_csv", "data cleaning", "data quality report", "merge", "groupby",
                 "datetime", "analysis pipeline"],
    "story": (
        "Your first week at a grocery chain. Finance exported last quarter's orders as a "
        "CSV and asked one question: revenue by store, by category and by month. The file "
        "is a mess: duplicated rows, prices written as '£2.50' or 'n/a', missing and "
        "negative quantities, store names in every capitalisation, and one product code "
        "nobody recognises. Anyone can produce a number. Your job is to produce the RIGHT "
        "number, and a note explaining exactly what you threw away and why."
    ),
    "predict": {
        "code": 'import io\nimport pandas as pd\ntext = "qty,price\\n2,£1.50\\n,2.00\\n"\ndf = pd.read_csv(io.StringIO(text))\nprint(df["qty"].tolist(), df["price"].dtype == object or str(df["price"].dtype) == "str")',
        "answer": "[2.0, nan] True",
        "explain": (
            "read_csv turns the empty qty into NaN, and because NaN is a float, the whole qty "
            "column becomes floats: 2.0, not 2. The price column contains '£1.50', which is "
            "not a number, so pandas leaves the WHOLE column as text. One bad value can "
            "change the type of an entire column."
        ),
    },
    "hints": [
        "load: pd.read_csv(io.StringIO(csv_text)). clean, step by step, counting as you go: "
        "drop_duplicates; store = store.str.strip().str.title(); unit_price = to_numeric of the "
        "text with '£' removed, errors='coerce', then drop NaN prices; qty = to_numeric(qty, "
        "errors='coerce'), then keep qty > 0 (that also drops NaN); date = pd.to_datetime.",
        "enrich: merge with products using how='left', indicator=True; count the 'left_only' "
        "rows as unknown products, drop them, add revenue = qty * unit_price. summary: groupby "
        "store and category for the sums; for months, groupby(date.dt.strftime('%Y-%m')).",
    ],
    "variants": [
        {"id": "query", "label": "Write the row filters in clean() with df.query",
         "require": [".query("], "bonus": 10,
         "hint": 'df.query("unit_price == unit_price") keeps the non-NaN prices (NaN never '
                 'equals itself), and df.query("qty > 0") keeps real quantities.',
         "example": '''
import io
import pandas as pd


def load(csv_text):
    return pd.read_csv(io.StringIO(csv_text))


def clean(df):
    report = {"rows_in": len(df)}
    out = df.drop_duplicates()
    report["duplicates"] = report["rows_in"] - len(out)
    out = out.assign(
        store=out["store"].str.strip().str.title(),
        unit_price=pd.to_numeric(out["unit_price"].astype(str).str.replace("£", "", regex=False),
                                 errors="coerce"),
        qty=pd.to_numeric(out["qty"], errors="coerce"),
        date=pd.to_datetime(out["date"]),
    )
    before = len(out)
    out = out.query("unit_price == unit_price")
    report["bad_price"] = before - len(out)
    before = len(out)
    out = out.query("qty > 0")
    report["bad_quantity"] = before - len(out)
    report["rows_out"] = len(out)
    return out.reset_index(drop=True), report


def enrich(clean_df, products):
    m = clean_df.merge(products, on="product_id", how="left", indicator=True)
    unknown = int((m["_merge"] == "left_only").sum())
    m = m[m["_merge"] == "both"].drop(columns="_merge").reset_index(drop=True)
    m["revenue"] = m["qty"] * m["unit_price"]
    return m, unknown


def summary(enriched):
    by_store = enriched.groupby("store")["revenue"].sum()
    by_cat = enriched.groupby("category")["revenue"].sum()
    by_month = enriched.groupby(enriched["date"].dt.strftime("%Y-%m"))["revenue"].sum()
    return {
        "revenue_by_store": {k: round(float(v), 2) for k, v in by_store.items()},
        "top_category": by_cat.idxmax(),
        "monthly_revenue": {k: round(float(v), 2) for k, v in by_month.items()},
        "best_month": by_month.idxmax(),
    }


def report(csv_text, products):
    cleaned, quality = clean(load(csv_text))
    enriched, unknown = enrich(cleaned, products)
    quality["unknown_product"] = unknown
    return {"quality": quality, "rows_used": len(enriched), **summary(enriched)}
'''},
        {"id": "assign_chain", "label": "Build enrich() as one chain ending in .assign(revenue=...)",
         "require": [".assign(revenue"], "bonus": 10,
         "hint": "m[m[\"_merge\"] == \"both\"].drop(columns=\"_merge\").assign(revenue=lambda d: "
                 "d[\"qty\"] * d[\"unit_price\"]). The lambda receives the table at that point in the chain.",
         "example": '''
import io
import pandas as pd


def load(csv_text):
    return pd.read_csv(io.StringIO(csv_text))


def clean(df):
    report = {"rows_in": len(df)}
    out = df.drop_duplicates().copy()
    report["duplicates"] = report["rows_in"] - len(out)
    out["store"] = out["store"].str.strip().str.title()
    prices = out["unit_price"].astype(str).str.replace("£", "", regex=False)
    out["unit_price"] = pd.to_numeric(prices, errors="coerce")
    before = len(out)
    out = out[out["unit_price"].notna()]
    report["bad_price"] = before - len(out)
    out = out.assign(qty=pd.to_numeric(out["qty"], errors="coerce"))
    before = len(out)
    out = out[out["qty"] > 0]
    report["bad_quantity"] = before - len(out)
    out = out.assign(date=pd.to_datetime(out["date"]))
    report["rows_out"] = len(out)
    return out.reset_index(drop=True), report


def enrich(clean_df, products):
    m = clean_df.merge(products, on="product_id", how="left", indicator=True)
    unknown = int((m["_merge"] == "left_only").sum())
    out = (m[m["_merge"] == "both"]
           .drop(columns="_merge")
           .reset_index(drop=True)
           .assign(revenue=lambda d: d["qty"] * d["unit_price"]))
    return out, unknown


def summary(enriched):
    by_store = enriched.groupby("store")["revenue"].sum()
    by_cat = enriched.groupby("category")["revenue"].sum()
    by_month = enriched.groupby(enriched["date"].dt.strftime("%Y-%m"))["revenue"].sum()
    return {
        "revenue_by_store": {k: round(float(v), 2) for k, v in by_store.items()},
        "top_category": by_cat.idxmax(),
        "monthly_revenue": {k: round(float(v), 2) for k, v in by_month.items()},
        "best_month": by_month.idxmax(),
    }


def report(csv_text, products):
    cleaned, quality = clean(load(csv_text))
    enriched, unknown = enrich(cleaned, products)
    quality["unknown_product"] = unknown
    return {"quality": quality, "rows_used": len(enriched), **summary(enriched)}
'''},
    ],
    "review": [
        {"q": "Why should a cleaning step report what it removed, not just return clean data?",
         "a": "So anyone can check the decision. 'We dropped 4 of 10 rows: 1 duplicate, 1 bad price, 2 bad quantities' lets people trust (or challenge) the final number."},
        {"q": "Why can one bad value change the type of a whole column in read_csv?",
         "a": "A column has one dtype. If any value is not a number (like '£1.50'), the whole column is read as text; a missing value makes an integer column float."},
        {"q": "Why drop duplicates BEFORE fixing text like store names?",
         "a": "To remove only truly identical rows. After cleaning, rows that were genuinely different may start to look the same."},
        {"q": "What is the order of a typical cleaning pipeline?",
         "a": "Load, remove exact duplicates, standardise text, convert types (coercing bad values to NaN), filter invalid rows, enrich with lookups, then aggregate."},
    ],
}

LESSON = """
BOSS CASE - The Grocery Clean-up
================================

This is the most realistic case in the game: a messy file, a business question,
and the need to defend your answer.

The file
--------
    order_id,date,store,product_id,qty,unit_price
    1,2026-01-05,Leeds ,P1,2,£1.50
    2,2026-01-05,leeds,P2,1,2.00
    3,2026-01-09,York,P3,3,£4.00
    3,2026-01-09,York,P3,3,£4.00       <- exact duplicate
    4,2026-01-20,LEEDS,P1,,1.50         <- missing quantity
    5,2026-02-02,York,P2,-1,2.00        <- negative quantity (a return)
    6,2026-02-03,york,P9,2,3.00         <- product P9 does not exist
    7,2026-02-10,Leeds,P3,1,n/a         <- unreadable price
    ...

Read text as if it were a file
------------------------------
    import io
    pd.read_csv(io.StringIO(csv_text))

io.StringIO makes a string behave like an open file. Handy for tests, and for
data that arrives as text from an API.

The pipeline: an order that matters
-----------------------------------
  1. DROP EXACT DUPLICATES first, before you change anything, so that only
     genuinely identical rows go.
  2. STANDARDISE TEXT: " leeds", "LEEDS", "Leeds " all become "Leeds".
  3. CONVERT TYPES, coercing anything unreadable to NaN: prices without the "£",
     quantities as numbers, dates as datetimes.
  4. FILTER INVALID ROWS: no price, or quantity not above zero. Counting a
     return as a sale would overstate revenue.
  5. ENRICH with the product table: a left join with indicator=True, so you can
     COUNT the rows whose product is unknown before dropping them.
  6. AGGREGATE: revenue by store, by category, by month.

The data quality report: the part that gets you trusted
-------------------------------------------------------
    {"rows_in": 10, "duplicates": 1, "bad_price": 1, "bad_quantity": 2,
     "rows_out": 6, "unknown_product": 1}

Count each rejection AT THE STEP that removes it (rows before minus rows
after). A finance team that sees exactly what was excluded will believe your
revenue figure. One that sees a bare number will rightly ask questions.

Notice that the counts add up: 10 - 1 - 1 - 2 = 6 rows after cleaning, then
1 unknown product leaves 5 rows used. Checking that your numbers reconcile is a
habit worth having for life.

Months as labels
----------------
    df["date"].dt.strftime("%Y-%m")       ->  "2026-01"

Formatting dates as "YYYY-MM" text gives readable month keys that also sort correctly.

YOUR CASE
---------
    load(csv_text)            -> the DataFrame, straight from the text
    clean(df)                 -> (clean_df, report) with report keys rows_in, duplicates,
                                 bad_price, bad_quantity, rows_out
    enrich(clean_df, products)-> (enriched_df, unknown_count): products joined in, unknown
                                 products dropped and counted, revenue = qty * unit_price
    summary(enriched)         -> {"revenue_by_store": {store: 2dp}, "top_category": str,
                                  "monthly_revenue": {"YYYY-MM": 2dp}, "best_month": "YYYY-MM"}
    report(csv_text, products)-> {"quality": the clean report + "unknown_product",
                                  "rows_used": int, and everything from summary}
"""

SOLUTION = '''import io
import pandas as pd


def load(csv_text):
    return pd.read_csv(io.StringIO(csv_text))


def clean(df):
    report = {"rows_in": len(df)}
    out = df.drop_duplicates().copy()
    report["duplicates"] = report["rows_in"] - len(out)

    out["store"] = out["store"].str.strip().str.title()

    prices = out["unit_price"].astype(str).str.replace("£", "", regex=False)
    out["unit_price"] = pd.to_numeric(prices, errors="coerce")
    before = len(out)
    out = out[out["unit_price"].notna()].copy()
    report["bad_price"] = before - len(out)

    out["qty"] = pd.to_numeric(out["qty"], errors="coerce")
    before = len(out)
    out = out[out["qty"] > 0].copy()
    report["bad_quantity"] = before - len(out)

    out["date"] = pd.to_datetime(out["date"])
    report["rows_out"] = len(out)
    return out.reset_index(drop=True), report


def enrich(clean_df, products):
    m = clean_df.merge(products, on="product_id", how="left", indicator=True)
    unknown = int((m["_merge"] == "left_only").sum())
    m = m[m["_merge"] == "both"].drop(columns="_merge").reset_index(drop=True)
    m["revenue"] = m["qty"] * m["unit_price"]
    return m, unknown


def summary(enriched):
    by_store = enriched.groupby("store")["revenue"].sum()
    by_cat = enriched.groupby("category")["revenue"].sum()
    by_month = enriched.groupby(enriched["date"].dt.strftime("%Y-%m"))["revenue"].sum()
    return {
        "revenue_by_store": {k: round(float(v), 2) for k, v in by_store.items()},
        "top_category": by_cat.idxmax(),
        "monthly_revenue": {k: round(float(v), 2) for k, v in by_month.items()},
        "best_month": by_month.idxmax(),
    }


def report(csv_text, products):
    cleaned, quality = clean(load(csv_text))
    enriched, unknown = enrich(cleaned, products)
    quality["unknown_product"] = unknown
    return {"quality": quality, "rows_used": len(enriched), **summary(enriched)}
'''

CSV_TEXT = """order_id,date,store,product_id,qty,unit_price
1,2026-01-05,Leeds ,P1,2,£1.50
2,2026-01-05,leeds,P2,1,2.00
3,2026-01-09,York,P3,3,£4.00
3,2026-01-09,York,P3,3,£4.00
4,2026-01-20,LEEDS,P1,,1.50
5,2026-02-02,York,P2,-1,2.00
6,2026-02-03,york,P9,2,3.00
7,2026-02-10,Leeds,P3,1,n/a
8,2026-02-14,York ,P1,4,1.50
9,2026-02-20,Leeds,P2,5,£2.00
"""


def products():
    import pandas as pd
    return pd.DataFrame([("P1", "milk", "dairy"), ("P2", "bread", "bakery"), ("P3", "cheese", "dairy")],
                        columns=["product_id", "product", "category"])


def check(m, t):
    import pandas as pd

    df = t.has(m, "load")(CSV_TEXT)
    t.ok("load must return a DataFrame", isinstance(df, pd.DataFrame), "pd.read_csv(io.StringIO(csv_text))")
    t.eq("load rows", len(df), 10, "Ten data rows (the header is not a row).")

    result = t.has(m, "clean")(df)
    t.ok("clean must return (clean_df, report)", isinstance(result, tuple) and len(result) == 2,
         "return out, report")
    cdf, rep = result
    t.ok("the clean report must be a dict", isinstance(rep, dict), "")
    t.eq("clean report", {k: int(v) for k, v in rep.items()},
         {"rows_in": 10, "duplicates": 1, "bad_price": 1, "bad_quantity": 2, "rows_out": 6},
         "Count each removal at the step that removes it. Duplicates first, then price, then quantity.")
    t.eq("clean rows", [int(v) for v in cdf["order_id"].tolist()], [1, 2, 3, 6, 8, 9],
         "Order 4 has no qty, 5 is negative (a return), 7 has no readable price, and 3 appears twice.")
    t.eq("clean store names", sorted(set(cdf["store"].tolist())), ["Leeds", "York"],
         ".str.strip().str.title() turns 'Leeds ', 'leeds' and 'york' into two clean names.")
    t.allclose("clean prices are numbers", cdf["unit_price"].tolist(), [1.5, 2.0, 4.0, 3.0, 1.5, 2.0],
               tip="Remove the '£', then pd.to_numeric(..., errors='coerce').")
    t.ok("clean dates are datetimes", pd.api.types.is_datetime64_any_dtype(cdf["date"]),
         'pd.to_datetime(out["date"])')
    t.eq("clean must not change the loaded table", len(df), 10, "Work on copies.")

    er = t.has(m, "enrich")(cdf, products())
    t.ok("enrich must return (enriched_df, unknown_count)", isinstance(er, tuple) and len(er) == 2,
         "return out, unknown")
    edf, unknown = er
    t.eq("enrich unknown products", int(unknown), 1, "Order 6 is for product P9, which does not exist.")
    t.eq("enrich rows", [int(v) for v in edf["order_id"].tolist()], [1, 2, 3, 8, 9],
         "Drop the unknown product row after counting it.")
    t.allclose("enrich revenue", edf["revenue"].tolist(), [3.0, 2.0, 12.0, 6.0, 10.0],
               tip="revenue = qty * unit_price")

    s = t.has(m, "summary")(edf)
    t.ok("summary must return a dict", isinstance(s, dict), "")
    t.eq("summary revenue_by_store", s.get("revenue_by_store"), {"Leeds": 15.0, "York": 18.0},
         "groupby store, sum revenue, as a plain dict of rounded floats.")
    t.eq("summary top_category", s.get("top_category"), "dairy", "dairy earns 21.0 against bakery's 12.0.")
    t.eq("summary monthly_revenue", s.get("monthly_revenue"), {"2026-01": 17.0, "2026-02": 16.0},
         'Group by date.dt.strftime("%Y-%m").')
    t.eq("summary best_month", s.get("best_month"), "2026-01", "The month with the most revenue.")

    r = t.has(m, "report")(CSV_TEXT, products())
    t.ok("report must return a dict", isinstance(r, dict), "")
    t.eq("report quality", {k: int(v) for k, v in r.get("quality", {}).items()},
         {"rows_in": 10, "duplicates": 1, "bad_price": 1, "bad_quantity": 2, "rows_out": 6,
          "unknown_product": 1}, "The clean report plus unknown_product.")
    t.eq("report rows_used", r.get("rows_used"), 5, "6 clean rows minus 1 unknown product.")
    t.eq("report revenue_by_store", r.get("revenue_by_store"), {"Leeds": 15.0, "York": 18.0})
    t.eq("report best_month", r.get("best_month"), "2026-01")
    q = r["quality"]
    t.eq("the quality numbers must reconcile",
         q["rows_in"] - q["duplicates"] - q["bad_price"] - q["bad_quantity"] - q["unknown_product"],
         r["rows_used"], "Every removed row is accounted for exactly once.")
