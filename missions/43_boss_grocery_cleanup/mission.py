# BOSS CASE: The Grocery Clean-up
#
# The CSV text has columns: order_id, date, store, product_id, qty, unit_price
# Problems inside it: a duplicated row, prices like "£1.50" and "n/a", a missing
# qty, a negative qty, store names in every capitalisation, an unknown product.
#
# products has columns: product_id, product, category
#
# Build in order and run `python3 play.py check` after each function.

import io
import pandas as pd


def load(csv_text):
    # Read the CSV TEXT into a DataFrame (hint: io.StringIO).
    pass   # YOUR CODE HERE


def clean(df):
    # Return (clean_df, report). Do these steps IN ORDER, counting removals:
    #   1. drop exact duplicate rows                  -> report["duplicates"]
    #   2. store names: strip spaces, Title Case
    #   3. unit_price -> numbers (remove "£"; unreadable becomes NaN),
    #      then drop rows with no price               -> report["bad_price"]
    #   4. qty -> numbers, keep only qty > 0          -> report["bad_quantity"]
    #   5. date -> datetime
    # report also needs "rows_in" (before) and "rows_out" (after).
    # Reset the index of clean_df.
    pass   # YOUR CODE HERE


def enrich(clean_df, products):
    # Return (enriched_df, unknown_count):
    #   join products in, count the rows whose product_id is unknown, drop
    #   them, and add revenue = qty * unit_price.
    pass   # YOUR CODE HERE


def summary(enriched):
    # {"revenue_by_store": {store: revenue rounded to 2 dp},
    #  "top_category":     the category with the most revenue,
    #  "monthly_revenue":  {"2026-01": revenue rounded to 2 dp, ...},
    #  "best_month":       the "YYYY-MM" with the most revenue}
    pass   # YOUR CODE HERE


def report(csv_text, products):
    # Use your functions. Return:
    #   {"quality": the clean() report plus "unknown_product": the count,
    #    "rows_used": rows left after enrich,
    #    ...and every key from summary()}
    pass   # YOUR CODE HERE
