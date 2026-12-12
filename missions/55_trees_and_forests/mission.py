# CASE 55: Trees, Forests and Overfitting

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier


def depth_curve(X_train, y_train, X_test, y_test, depths, seed=0):
    # For each depth in `depths` (None means unlimited), fit
    # DecisionTreeClassifier(max_depth=depth, random_state=seed) on the training
    # data. Return [(depth, train_accuracy, test_accuracy), ...] in order.
    pass   # YOUR CODE HERE


def best_depth(curve):
    # The depth with the highest TEST accuracy. On a tie, the earlier one.
    pass   # YOUR CODE HERE


def overfit_gap(curve):
    # Train accuracy minus test accuracy, for the LAST row of the curve.
    pass   # YOUR CODE HERE


def train_forest(X_train, y_train, seed=0):
    # A fitted RandomForestClassifier(n_estimators=200, random_state=seed).
    pass   # YOUR CODE HERE


def top_features(model, names, k):
    # The NAMES of the k most important features, most important first.
    pass   # YOUR CODE HERE
