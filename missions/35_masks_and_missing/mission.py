# CASE 35: The Broken Sensors
# A broken sensor writes -999. A missing reading is np.nan.
#   readings = np.array([12.0, -999.0, 15.5, np.nan, 9.0, 40.0, -999.0, 11.0])
# NO loops.

import numpy as np


def clean_sentinels(readings):
    # A NEW array with every -999 replaced by np.nan. Do not change the input.
    pass   # YOUR CODE HERE


def count_missing(readings):
    # How many values are NaN?
    pass   # YOUR CODE HERE


def safe_mean(readings):
    # The mean of the real values, ignoring NaNs.
    pass   # YOUR CODE HERE


def fill_missing(readings):
    # Replace every NaN with the mean of the real values.
    pass   # YOUR CODE HERE


def clip_readings(readings, low, high):
    # Limit every value to the range low..high.
    pass   # YOUR CODE HERE


def top_k(readings, k):
    # The POSITIONS of the k largest real readings, largest first.
    # Missing (NaN) readings must never be chosen.
    pass   # YOUR CODE HERE
