# THE FINAL CASE: The Capstone
#
# The raw export (CSV text) has columns:
#   customer_id, age, visits, basket, region, membership, churned
# and every kind of mess: duplicated rows, region in any case/spacing, "£" in
# basket, "n/a" ages, blank memberships (= "none"), blank churned (no label).
#
# Build it in order. `python3 play.py check` tells you which step is next.

import datetime
import io
import json
import os

import joblib
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC = ["age", "visits", "basket"]
CATEGORICAL = ["region", "membership"]
FEATURES = NUMERIC + CATEGORICAL


def clean(csv_text):
    # Return (df, report). report keys:
    #   rows_in, duplicates, missing_target, ages_filled, rows_out
    pass   # YOUR CODE HERE


def build_pipeline(seed=0):
    # UNFITTED Pipeline: ColumnTransformer (StandardScaler on NUMERIC,
    # OneHotEncoder(handle_unknown="ignore") on CATEGORICAL) + a classifier.
    pass   # YOUR CODE HERE


def evaluate(df, seed=0):
    # 25% stratified test split (random_state=seed). On the TRAINING part:
    # 5-fold StratifiedKFold(shuffle=True, random_state=seed) CV with scoring="roc_auc".
    # Fit on train, score on test. Return (model, {"cv_auc", "test_auc",
    # "test_accuracy", "baseline_accuracy"}).
    pass   # YOUR CODE HERE


def ship(model, metrics, folder, version="1.0.0"):
    # Save <folder>/churn-<version>.joblib and churn-<version>.json (a model card
    # whose "features" is FEATURES). FileExistsError if that version exists.
    # Return {"model": path, "card": path}
    pass   # YOUR CODE HERE


def serve(folder, version, text):
    # JSON in, JSON out:
    #   invalid JSON        -> {"status": 400, "errors": ["invalid JSON"]}
    #   missing features    -> {"status": 422, "errors": ["missing field: basket", ...]}
    #   otherwise           -> {"status": 200, "churn_probability": 3 dp, "will_churn": bool}
    pass   # YOUR CODE HERE


def capstone(csv_text, folder, seed=0):
    # Everything end to end. Return {"quality": report, "metrics": metrics,
    # "files": paths, "example": the served response (as a dict) for the
    # FIRST clean customer's features}.
    pass   # YOUR CODE HERE
