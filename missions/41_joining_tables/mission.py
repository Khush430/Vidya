# CASE 41: Joining the Tables
#   orders(order_id, customer_id, product_id, qty, month)
#   customers(customer_id, name, district)
#   products(product_id, product, category, price)

import pandas as pd


def enrich(orders, customers, products):
    # Every order, with its customer's and product's details added, and a new
    # column total = qty * price. Keep ALL orders, even with no matching customer.
    # It must RAISE if customers or products has a duplicated key.
    pass   # YOUR CODE HERE


def orphan_orders(orders, customers):
    # A list of order_ids whose customer_id does not exist in customers.
    pass   # YOUR CODE HERE


def customers_without_orders(orders, customers):
    # Names of customers who never placed an order, A to Z.
    pass   # YOUR CODE HERE


def revenue_by_category(enriched):
    # A Series: total revenue per product category, biggest first.
    pass   # YOUR CODE HERE


def month_by_district(enriched):
    # A grid: one row per district, one column per month, values = sum of total.
    # Where a district sold nothing in a month, show 0.
    pass   # YOUR CODE HERE


def back_to_long(wide):
    # Turn that grid back into rows with columns: district, month, total.
    # Sort by district, then month. Index 0, 1, 2...
    pass   # YOUR CODE HERE
