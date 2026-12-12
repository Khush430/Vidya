META = {
    "title": "Features and Pipelines",
    "chapter": 12,
    "kind": "case",
    "needs": ["numpy", "pandas", "sklearn"],
    "concepts": ["feature engineering", "categorical features", "one-hot encoding",
                 "ColumnTransformer", "Pipeline", "unseen categories"],
    "story": (
        "The loyalty team wants to predict which customers will stop shopping. The table "
        "has numbers (age, visits, basket size) and words (region, membership tier). Models "
        "only understand numbers, and the words must be turned into numbers the SAME way "
        "every time, including for a customer from a region the model has never seen."
    ),
    "predict": {
        "code": 'import pandas as pd\nfrom sklearn.preprocessing import OneHotEncoder\nenc = OneHotEncoder().fit(pd.DataFrame({"tier": ["gold", "none", "silver"]}))\nprint(enc.transform(pd.DataFrame({"tier": ["silver"]})).toarray().tolist())',
        "answer": "[[0.0, 0.0, 1.0]]",
        "explain": (
            "One-hot encoding gives each category its own 0/1 column, in sorted order: gold, "
            "none, silver. 'silver' becomes [0, 0, 1]. Why not simply number them 0, 1, 2? "
            "Because that would tell the model silver is 'twice' none, an order and a size "
            "that do not exist."
        ),
    },
    "hints": [
        "split_columns: numeric = [c for c in df.select_dtypes(\"number\").columns if c != target]; "
        "categorical = every other column except the target, in table order. build_preprocessor: "
        "ColumnTransformer([(\"num\", StandardScaler(), numeric), (\"cat\", "
        "OneHotEncoder(handle_unknown=\"ignore\"), categorical)]).",
        "build_model: Pipeline([(\"prep\", build_preprocessor(...)), (\"model\", "
        "LogisticRegression(max_iter=1000))]). train_and_score: X = df.drop(columns=target), "
        "y = df[target]; train_test_split(X, y, test_size=0.25, random_state=seed, stratify=y); "
        "fit; return the test accuracy. predict_new: model.predict(pd.DataFrame(rows)).",
    ],
    "variants": [
        {"id": "make_column_transformer", "label": "Build the preprocessor with make_column_transformer",
         "require": ["make_column_transformer("], "bonus": 10,
         "hint": "make_column_transformer((StandardScaler(), numeric), "
                 "(OneHotEncoder(handle_unknown=\"ignore\"), categorical)). It names the parts for you.",
         "example": '''
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def split_columns(df, target):
    numeric = [c for c in df.select_dtypes("number").columns if c != target]
    categorical = [c for c in df.columns if c not in numeric and c != target]
    return numeric, categorical


def build_preprocessor(numeric, categorical):
    return make_column_transformer((StandardScaler(), numeric),
                                   (OneHotEncoder(handle_unknown="ignore"), categorical))


def build_model(numeric, categorical):
    return Pipeline([("prep", build_preprocessor(numeric, categorical)),
                     ("model", LogisticRegression(max_iter=1000))])


def train_and_score(df, target, seed=0):
    X, y = df.drop(columns=target), df[target]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=seed, stratify=y)
    numeric, categorical = split_columns(df, target)
    model = build_model(numeric, categorical).fit(X_train, y_train)
    return float(model.score(X_test, y_test))


def predict_new(model, rows):
    return model.predict(pd.DataFrame(rows))
'''},
        {"id": "imputer", "label": "Make the numeric branch fill missing values with SimpleImputer",
         "require": ["SimpleImputer"], "bonus": 15,
         "hint": "Pipeline([(\"fill\", SimpleImputer(strategy=\"median\")), (\"scale\", StandardScaler())]) "
                 "as the numeric part. Real data has holes; now the whole model survives them.",
         "example": '''
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def split_columns(df, target):
    numeric = [c for c in df.select_dtypes("number").columns if c != target]
    categorical = [c for c in df.columns if c not in numeric and c != target]
    return numeric, categorical


def build_preprocessor(numeric, categorical):
    num = Pipeline([("fill", SimpleImputer(strategy="median")), ("scale", StandardScaler())])
    return ColumnTransformer([("num", num, numeric),
                              ("cat", OneHotEncoder(handle_unknown="ignore"), categorical)])


def build_model(numeric, categorical):
    return Pipeline([("prep", build_preprocessor(numeric, categorical)),
                     ("model", LogisticRegression(max_iter=1000))])


def train_and_score(df, target, seed=0):
    X, y = df.drop(columns=target), df[target]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=seed, stratify=y)
    numeric, categorical = split_columns(df, target)
    model = build_model(numeric, categorical).fit(X_train, y_train)
    return float(model.score(X_test, y_test))


def predict_new(model, rows):
    return model.predict(pd.DataFrame(rows))
'''},
    ],
    "review": [
        {"q": "Why one-hot encode categories instead of numbering them 0, 1, 2?",
         "a": "Numbers imply an order and a size ('silver is twice none'). One-hot gives each category its own 0/1 column with no false order."},
        {"q": "What does ColumnTransformer do?",
         "a": "Applies different preprocessing to different columns (scale the numbers, one-hot the categories) and glues the results together."},
        {"q": "What does handle_unknown='ignore' protect you from?",
         "a": "A category in new data that training never saw. Instead of crashing, it is encoded as all zeros."},
        {"q": "Why put preprocessing and the model in ONE Pipeline?",
         "a": "Exactly the same transformations are then applied in training, cross-validation and production, with no leaks and nothing to forget."},
    ],
}

LESSON = """
LESSON 57 - Features and pipelines
==================================

Real tables mix numbers and words:

    age  visits  basket  region  membership  churned
    34   6       42.10   north   gold        0
    61   2       18.50   east    none        1

Models only do maths, so every column must become numbers, and in EXACTLY the
same way at training time, in cross-validation, and in production.

Numbers: scale them
-------------------
StandardScaler turns each numeric column into mean 0 and std 1, so "age" (tens)
and "basket" (hundreds) are on the same footing.

Words: one-hot encode them
--------------------------
    region   ->   region_east  region_north  region_south
    north         0            1             0
    east          1            0             0

Why not north = 0, south = 1, east = 2? Because the model would read that as
"east is twice south": an order and a size that do not exist. One 0/1 column
per category says only "is it this one?".

New data will contain surprises: a customer from "west", never seen in
training. OneHotEncoder(handle_unknown="ignore") encodes it as all zeros
instead of crashing your production system at 3am.

ColumnTransformer: the right treatment for each column
------------------------------------------------------
    from sklearn.compose import ColumnTransformer
    prep = ColumnTransformer([
        ("num", StandardScaler(), ["age", "visits", "basket"]),
        ("cat", OneHotEncoder(handle_unknown="ignore"), ["region", "membership"]),
    ])

It sends each list of columns through its own transformer and glues the results
side by side: 3 scaled numbers plus 3 region columns plus 3 membership columns
gives 9 features.

One Pipeline to rule them all
-----------------------------
    model = Pipeline([("prep", prep), ("model", LogisticRegression(max_iter=1000))])
    model.fit(X_train, y_train)             learns the scaling, the categories AND the model
    model.predict(new_customers_df)         applies all of it, identically

The fitted pipeline IS your product. You save it in one piece (Case 65) and it
carries every preprocessing decision with it. This is the single most
professional habit in applied machine learning.

Finding the columns automatically
---------------------------------
    df.select_dtypes("number").columns      the numeric columns
    everything else (except the target)     categorical

YOUR CASE
---------
The target column is "churned" (1 = the customer left).

    split_columns(df, target)           -> (numeric_columns, categorical_columns), each in
                                           table order, never including the target
    build_preprocessor(numeric, categorical) -> a ColumnTransformer: StandardScaler for the
                                           numeric columns, OneHotEncoder(handle_unknown="ignore")
                                           for the categorical ones
    build_model(numeric, categorical)   -> Pipeline: preprocessor, then
                                           LogisticRegression(max_iter=1000)
    train_and_score(df, target, seed=0) -> test accuracy (25% test split, stratified, random_state=seed)
    predict_new(model, rows)            -> predictions for a list of dicts, even with unseen categories
"""

SOLUTION = '''import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def split_columns(df, target):
    numeric = [c for c in df.select_dtypes("number").columns if c != target]
    categorical = [c for c in df.columns if c not in numeric and c != target]
    return numeric, categorical


def build_preprocessor(numeric, categorical):
    return ColumnTransformer([("num", StandardScaler(), numeric),
                              ("cat", OneHotEncoder(handle_unknown="ignore"), categorical)])


def build_model(numeric, categorical):
    return Pipeline([("prep", build_preprocessor(numeric, categorical)),
                     ("model", LogisticRegression(max_iter=1000))])


def train_and_score(df, target, seed=0):
    X, y = df.drop(columns=target), df[target]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=seed, stratify=y)
    numeric, categorical = split_columns(df, target)
    model = build_model(numeric, categorical).fit(X_train, y_train)
    return float(model.score(X_test, y_test))


def predict_new(model, rows):
    return model.predict(pd.DataFrame(rows))
'''


def customers(seed=0, n=800):
    import numpy as np
    import pandas as pd
    rng = np.random.default_rng(seed)
    age = rng.integers(18, 80, n)
    visits = rng.poisson(6, n)
    basket = rng.gamma(3, 15, n).round(2)
    region = rng.choice(["north", "south", "east"], n)
    member = rng.choice(["none", "silver", "gold"], n, p=[0.5, 0.35, 0.15])
    tier = np.select([member == "none", member == "gold"], [0.9, -1.0], 0.0)
    logit = 0.6 - 0.35 * visits + 0.02 * (age - 45) + tier + 0.7 * (region == "east") - 0.01 * basket
    churned = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
    return pd.DataFrame({"age": age, "visits": visits, "basket": basket, "region": region,
                         "membership": member, "churned": churned})


def check(m, t):
    import numpy as np
    import pandas as pd
    from sklearn.compose import ColumnTransformer
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, StandardScaler
    df = customers()

    cols = t.has(m, "split_columns")(df, "churned")
    t.ok("split_columns must return (numeric, categorical)", isinstance(cols, tuple) and len(cols) == 2, "")
    t.eq("numeric columns", list(cols[0]), ["age", "visits", "basket"],
         'df.select_dtypes("number"), WITHOUT the target column.')
    t.eq("categorical columns", list(cols[1]), ["region", "membership"],
         "Every other column except the target, in table order.")

    prep = t.has(m, "build_preprocessor")(["age", "visits", "basket"], ["region", "membership"])
    X = df.drop(columns="churned")
    out = prep.fit_transform(X)
    t.eq("the preprocessor makes 9 features", tuple(np.shape(out))[1], 9,
         "3 scaled numbers + 3 region columns + 3 membership columns.")
    dense = out.toarray() if hasattr(out, "toarray") else np.asarray(out)
    t.allclose("numeric features are scaled to mean 0", dense[:, :3].mean(axis=0), [0, 0, 0], tol=1e-6,
               tip="StandardScaler for the numeric columns, listed FIRST.")
    t.allclose("each row has exactly one region and one tier", dense[:, 3:].sum(axis=1), [2] * len(df),
               tip="OneHotEncoder for the categorical columns.")

    model = t.has(m, "build_model")(["age", "visits", "basket"], ["region", "membership"])
    t.ok("build_model must return a Pipeline ending in a classifier",
         hasattr(model, "steps") and hasattr(model.steps[-1][1], "predict_proba"),
         'Pipeline([("prep", ...), ("model", LogisticRegression(max_iter=1000))])')

    acc = t.has(m, "train_and_score")(df, "churned")
    y = df["churned"]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)
    ref = Pipeline([("prep", ColumnTransformer([
        ("num", StandardScaler(), ["age", "visits", "basket"]),
        ("cat", OneHotEncoder(handle_unknown="ignore"), ["region", "membership"])])),
        ("model", LogisticRegression(max_iter=1000))]).fit(Xtr, ytr)
    t.near("train_and_score", acc, ref.score(Xte, yte),
           tip="25% stratified test split with random_state=seed; score on the TEST rows.")
    majority = max(yte.mean(), 1 - yte.mean())
    t.ok(f"the model must beat always guessing the majority (model {acc:.3f}, majority {majority:.3f})",
         acc > majority + 0.03, "")

    new = [{"age": 40, "visits": 1, "basket": 20.0, "region": "west", "membership": "none"},
           {"age": 30, "visits": 12, "basket": 80.0, "region": "north", "membership": "gold"}]
    try:
        preds = t.has(m, "predict_new")(ref, new)
    except Exception as e:
        t.ok(f"predict_new crashed on an unseen region ({type(e).__name__})", False,
             'OneHotEncoder(handle_unknown="ignore") encodes "west" as all zeros instead.')
    t.eq("predict_new gives one prediction per row", len(preds), 2, "model.predict(pd.DataFrame(rows))")
