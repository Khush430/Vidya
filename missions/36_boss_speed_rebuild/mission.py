# BOSS CASE: The Speed Rebuild
# Rebuild your Chapter 6 toolkit with NumPy. NO loops anywhere in this file.

import numpy as np


def describe(values):
    # {"mean": ..., "median": ..., "std": ..., "min": ..., "max": ...}
    # std is the POPULATION std (NumPy's default). Return plain floats.
    pass   # YOUR CODE HERE


def zscores(values):
    # An array of (x - mean) / population std for every value.
    pass   # YOUR CODE HERE


def iqr_outliers(values):
    # An array of the values outside the fences
    #   Q1 - 1.5 * IQR   and   Q3 + 1.5 * IQR
    # using q1, q3 = np.percentile(values, [25, 75]).
    pass   # YOUR CODE HERE


def correlation(xs, ys):
    # Pearson r, as a float.
    pass   # YOUR CODE HERE


def fit_line(xs, ys):
    # The least-squares line: return (slope, intercept) as floats.
    pass   # YOUR CODE HERE


def simulate_dice(n, seed):
    # Roll two dice n times with rng = np.random.default_rng(seed).
    # Return an array of 11 counts: how many times each sum 2, 3, ..., 12 came up.
    pass   # YOUR CODE HERE
