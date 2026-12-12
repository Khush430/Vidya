# CASE 40: The Group Detectives
# df has columns: order_id, customer, district, month, qty, price, total

import pandas as pd


def orders_per_district(df):
    # A Series: how many orders in each district, districts in A-Z order.
    pass   # YOUR CODE HERE


def revenue_by_district(df):
    # A Series: total revenue per district, biggest first.
    pass   # YOUR CODE HERE


def district_summary(df):
    # A DataFrame indexed by district, with columns:
    #   orders     how many orders
    #   revenue    sum of total
    #   avg_order  mean total, rounded to 2 dp
    # Sorted by revenue, biggest first.
    pass   # YOUR CODE HERE


def with_share(df):
    # A COPY with a new column "share": each order's total divided by
    # ITS district's total revenue, rounded to 3 dp.
    pass   # YOUR CODE HERE


def top_customer(df):
    # A DataFrame with columns district, customer, spend: for each district,
    # the customer whose orders add up to the most. Districts in A-Z order.
    pass   # YOUR CODE HERE
