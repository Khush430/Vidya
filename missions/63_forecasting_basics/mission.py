# CASE 63: Forecasting Without Fooling Yourself
# Every forecaster takes `train` (past values, in order) and `horizon`
# (how many future steps to predict), and returns a numpy array of length horizon.

import numpy as np


def naive(train, horizon):
    # Tomorrow = today: the last value, repeated.
    pass   # YOUR CODE HERE


def seasonal_naive(train, horizon, season=7):
    # Repeat the last `season` values in order, wrapping round as needed.
    pass   # YOUR CODE HERE


def moving_average(train, horizon, window=7):
    # The mean of the last `window` values, repeated.
    pass   # YOUR CODE HERE


def exponential_smoothing(train, horizon, alpha=0.3):
    # level starts at train[0]; for each later x: level = alpha*x + (1-alpha)*level
    # Return the final level, repeated.
    pass   # YOUR CODE HERE


def backtest(series, method, horizon, n_folds, **params):
    # For fold i in 0..n_folds-1:
    #   end = len(series) - horizon * (n_folds - i)
    #   train = series[:end], actual = series[end:end + horizon]
    #   forecast = method(train, horizon, **params)
    # Return the MEAN of the folds' mean absolute errors.
    pass   # YOUR CODE HERE


def best_method(series, horizon=7, n_folds=4):
    # Backtest the four forecasters (default settings) and return the NAME of
    # the best: "naive", "seasonal_naive", "moving_average" or "exponential_smoothing".
    pass   # YOUR CODE HERE
