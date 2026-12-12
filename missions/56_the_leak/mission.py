# CASE 56: Cross-Validation and the Leak

import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, KFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.tree import DecisionTreeClassifier


def cv_scores(model, X, y, k=5, seed=0):
    # The k fold scores, using KFold(n_splits=k, shuffle=True, random_state=seed).
    pass   # YOUR CODE HERE


def cv_summary(scores):
    # (mean, std) of the fold scores, as floats.
    pass   # YOUR CODE HERE


def tune_depth(X, y, depths, seed=0):
    # GridSearchCV over {"max_depth": depths} for
    # DecisionTreeClassifier(random_state=seed), with a 5-fold
    # KFold(shuffle=True, random_state=seed). Return (best depth, best score).
    pass   # YOUR CODE HERE


def leaky_score(X, y, k_features=20, seed=0):
    # THE CONSULTANT'S PROCESS (the leak): choose the k best columns with
    # SelectKBest(f_classif, k=k_features) using ALL rows, THEN cross-validate
    # LogisticRegression(max_iter=1000) on those columns. Return the mean score.
    pass   # YOUR CODE HERE


def honest_score(X, y, k_features=20, seed=0):
    # THE HONEST PROCESS: SelectKBest INSIDE a pipeline with the model,
    # cross-validated on the full X. Return the mean score.
    pass   # YOUR CODE HERE
