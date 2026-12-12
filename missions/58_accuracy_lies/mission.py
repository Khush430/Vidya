# CASE 58: When Accuracy Lies
# y = 1 for fraud (rare, about 4%), 0 for genuine payments.

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import recall_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def majority_accuracy(y):
    # The accuracy of ALWAYS predicting the most common class.
    pass   # YOUR CODE HERE


def fit_plain(X_train, y_train):
    # StandardScaler + LogisticRegression(max_iter=1000), fitted. Return it.
    pass   # YOUR CODE HERE


def fit_balanced(X_train, y_train):
    # The same, but LogisticRegression(max_iter=1000, class_weight="balanced").
    pass   # YOUR CODE HERE


def recall_at(model, X, y, threshold=0.5):
    # Recall of class 1 when predicting 1 wherever probability >= threshold.
    pass   # YOUR CODE HERE


def auc(model, X, y):
    # ROC AUC, computed from the predicted PROBABILITIES of class 1.
    pass   # YOUR CODE HERE


def cheapest_threshold(model, X, y, cost_fp, cost_fn, thresholds):
    # Try each threshold. cost = cost_fp * false_positives + cost_fn * false_negatives.
    # Return the threshold with the LOWEST cost (the first one on a tie).
    pass   # YOUR CODE HERE
