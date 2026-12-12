# CASE 57: Features and Pipelines
# df columns: age, visits, basket (numbers), region, membership (words), churned (0/1 target)

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def split_columns(df, target):
    # (numeric_columns, categorical_columns): two lists, in table order,
    # NEVER including the target column.
    pass   # YOUR CODE HERE


def build_preprocessor(numeric, categorical):
    # A ColumnTransformer: StandardScaler for the numeric columns, and
    # OneHotEncoder(handle_unknown="ignore") for the categorical ones.
    pass   # YOUR CODE HERE


def build_model(numeric, categorical):
    # A Pipeline: the preprocessor, then LogisticRegression(max_iter=1000).
    pass   # YOUR CODE HERE


def train_and_score(df, target, seed=0):
    # Split into features and target, make a 25% STRATIFIED test split with
    # random_state=seed, fit the model, and return its accuracy on the TEST rows.
    pass   # YOUR CODE HERE


def predict_new(model, rows):
    # rows is a list of dicts (new customers). Return the model's predictions.
    pass   # YOUR CODE HERE
