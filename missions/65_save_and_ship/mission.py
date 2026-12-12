# CASE 65: Save It, Version It, Ship It

import datetime
import json
import os

import joblib
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def train_model(X, y):
    # make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)), fitted.
    pass   # YOUR CODE HERE


def save_model(model, folder, name, version, features, metrics):
    # Write <folder>/<name>-<version>.joblib (the model) and
    #       <folder>/<name>-<version>.json   (the model card).
    # The card: {"name", "version", "created", "features" (a list),
    #            "metrics", "sklearn_version"}
    # If that version already exists, raise FileExistsError.
    # Return {"model": model_path, "card": card_path}
    pass   # YOUR CODE HERE


def load_model(folder, name, version):
    # Return (model, card).
    pass   # YOUR CODE HERE


def check_compatible(card, columns):
    # True if list(columns) is EXACTLY card["features"] (same names, same order).
    # Otherwise raise ValueError explaining what is missing, extra or reordered.
    pass   # YOUR CODE HERE


def predict_safely(folder, name, version, df):
    # Load the model, check df's columns against the card, then predict.
    pass   # YOUR CODE HERE
