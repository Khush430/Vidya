# CASE 53: The First Model
# X: one row per store-week, columns [store size, footfall, promo (0/1)]
# y: weekly sales

import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


def split(X, y, test_size=0.25, seed=0):
    # Return (X_train, X_test, y_train, y_test), reproducibly (random_state=seed).
    pass   # YOUR CODE HERE


def baseline_predictions(y_train, n):
    # The simplest forecast: an array of n copies of the TRAINING mean.
    pass   # YOUR CODE HERE


def fit_linear(X_train, y_train):
    # A LinearRegression fitted on the training data. Return the model.
    pass   # YOUR CODE HERE


def evaluate(y_true, y_pred):
    # {"mae": ..., "rmse": ..., "r2": ...} as plain floats.
    pass   # YOUR CODE HERE


def compare_to_baseline(X, y, seed=0):
    # Split, fit the linear model, then on the TEST rows:
    # {"baseline_mae", "model_mae",
    #  "improvement_pct": (baseline_mae - model_mae) / baseline_mae * 100,
    #  "r2": the model's r2}
    pass   # YOUR CODE HERE
