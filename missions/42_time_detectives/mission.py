# CASE 42: The Time Detectives
# df has columns: date, incidents. One row per day, in date order.
#   parse_dates and add_parts receive date as TEXT ("2026-01-01").
#   From monthly_totals onwards, date is already a real datetime.

import pandas as pd


def parse_dates(df):
    # A COPY with the date column converted to real datetimes.
    pass   # YOUR CODE HERE


def add_parts(df):
    # A COPY with three new columns:
    #   month       1..12
    #   weekday     the day name, e.g. "Saturday"
    #   is_weekend  True for Saturday and Sunday
    pass   # YOUR CODE HERE


def monthly_totals(df):
    # A Series: total incidents per calendar month, in order.
    pass   # YOUR CODE HERE


def rolling_week(df):
    # A Series: the 7-day rolling MEAN of incidents (first 6 values are NaN).
    pass   # YOUR CODE HERE


def busiest_weekday(df):
    # The day name (e.g. "Saturday") with the highest AVERAGE incidents.
    pass   # YOUR CODE HERE


def vs_last_week(df):
    # A Series: each day's incidents minus the incidents 7 days earlier.
    pass   # YOUR CODE HERE
