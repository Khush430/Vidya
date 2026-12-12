# CASE 54: Yes or No: Classification

import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def load_data():
    # (X, y) from load_breast_cancer, with y = 1 meaning MALIGNANT.
    # Careful: in the raw dataset 1 means BENIGN.
    pass   # YOUR CODE HERE


def train_classifier(X_train, y_train):
    # A Pipeline: StandardScaler, then LogisticRegression(max_iter=1000).
    # Fit it on the training data and return it.
    pass   # YOUR CODE HERE


def confusion(y_true, y_pred):
    # {"tn": ..., "fp": ..., "fn": ..., "tp": ...} as plain ints.
    pass   # YOUR CODE HERE


def classification_metrics(y_true, y_pred):
    # {"accuracy", "precision", "recall", "f1"} as floats.
    pass   # YOUR CODE HERE


def predict_with_threshold(model, X, threshold):
    # 1 where the predicted probability of class 1 is >= threshold, else 0.
    pass   # YOUR CODE HERE
