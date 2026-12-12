# BOSS CASE: Segment, Then Forecast
# wide: one row per customer (index "c000", "c001", ...), one column per week
#       ("w1" ... "w26"), values = pounds spent that week (0 if they did not shop).

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def customer_features(wide):
    # DataFrame with the same index as wide and three SCALE-FREE columns:
    #   growth      slope of a straight line through the 26 weeks / the customer's mean
    #   volatility  std (ddof=0) / mean
    #   active      share of weeks with spend > 0
    pass   # YOUR CODE HERE


def segment(features, k=3, seed=0):
    # Labels from StandardScaler + KMeans(n_clusters=k, n_init=10, random_state=seed).
    pass   # YOUR CODE HERE


def name_segments(features, labels):
    # {label: name}: order the segments by their mean growth.
    # Lowest -> "fading", middle -> "steady", highest -> "growing".
    pass   # YOUR CODE HERE


def segment_totals(wide, labels):
    # DataFrame: one row per week, one column per segment label, total spend.
    pass   # YOUR CODE HERE


def choose_forecast(series, horizon=4, n_folds=3):
    # Backtest three methods on the series (as in Case 63) and pick the lowest MAE:
    #   "naive"           last value repeated
    #   "moving_average"  mean of the last 4 values repeated
    #   "linear_trend"    straight line through the last 12 values, extended forward
    # Return (best_name, forecast of the next `horizon` values from the WHOLE series).
    pass   # YOUR CODE HERE


def report(wide, horizon=4, seed=0):
    # {"sizes": {name: number of customers},
    #  "plans": {name: {"method": ..., "forecast": [values rounded to 2 dp]}},
    #  "growing_share": the growing segment's share of the LAST week's total, 3 dp}
    pass   # YOUR CODE HERE
