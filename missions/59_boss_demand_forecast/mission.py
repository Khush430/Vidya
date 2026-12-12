# BOSS CASE: The Demand Forecast
# df columns: store, week (1..104), week_of_year, promo (0/1), temperature, demand

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

FEATURES = ["store", "week_of_year", "promo", "temperature", "lag_1", "lag_2", "lag_3", "rolling_4"]


def add_lag_features(df, leaky=False):
    # Sort by store, then week. Within each store add:
    #   lag_1, lag_2, lag_3   demand 1, 2 and 3 weeks earlier
    #   rolling_4             mean demand of the 4 PREVIOUS weeks (not this week!)
    #                         ...unless leaky=True, in which case INCLUDE this week
    # Drop rows with missing values and reset the index.
    pass   # YOUR CODE HERE


def time_split(df, cutoff_week):
    # (train, test): train is week < cutoff_week, test is week >= cutoff_week.
    pass   # YOUR CODE HERE


def naive_mae(test):
    # MAE of the rule of thumb "same as last week" (predict lag_1).
    pass   # YOUR CODE HERE


def build_model(seed=0):
    # An UNFITTED Pipeline:
    #   ColumnTransformer: one-hot encode "store", pass every other column through
    #   RandomForestRegressor(n_estimators=300, min_samples_leaf=2, random_state=seed)
    pass   # YOUR CODE HERE


def train_and_evaluate(df, cutoff_week, seed=0):
    # Build the features, split by time, fit on FEATURES, predict the test weeks.
    # Return {"naive_mae", "model_mae", "improvement_pct", "mae_by_store": {store: mae}}
    pass   # YOUR CODE HERE


def leak_demo(df, cutoff_week):
    # Fit LinearRegression on lag_1, lag_2, lag_3 and rolling_4 twice: once with
    # honest features and once with leaky=True. Return {"honest_mae", "leaky_mae"}.
    pass   # YOUR CODE HERE
