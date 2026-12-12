META = {
    "title": "The First Model",
    "chapter": 12,
    "kind": "case",
    "needs": ["numpy", "sklearn"],
    "concepts": ["machine learning", "features", "target", "train/test split", "baseline",
                 "LinearRegression", "MAE", "RMSE", "R squared"],
    "story": (
        "Head office wants to predict each store's weekly sales from its size, its "
        "footfall and whether a promotion is running. In Case 27 you fitted a line through "
        "one feature by hand. Now three features, scikit-learn, and the one rule of machine "
        "learning that matters most: judge a model ONLY on data it has never seen."
    ),
    "predict": {
        "code": "# A model scores R squared = 0.99 on the data it was TRAINED on,\n# and 0.40 on new data it has never seen.\n# Which number tells you how it will do in the real world? (train / test)",
        "answer": "test",
        "explain": (
            "The training score measures how well it MEMORISED the answers it was shown. The "
            "test score measures how well it GENERALISES to new cases, and the real world is "
            "made entirely of new cases. A big gap between the two is called overfitting."
        ),
    },
    "hints": [
        "split: train_test_split(X, y, test_size=test_size, random_state=seed) returns "
        "X_train, X_test, y_train, y_test in that order. baseline_predictions: "
        "np.full(n, np.mean(y_train)): always guess the training average. fit_linear: "
        "LinearRegression().fit(X_train, y_train).",
        "evaluate: mean_absolute_error, np.sqrt(mean_squared_error(...)) and r2_score from "
        "sklearn.metrics. compare_to_baseline: split, fit, predict X_test, then compare the "
        "model's MAE with the baseline's MAE on the SAME test rows.",
    ],
    "variants": [
        {"id": "dummy", "label": "Make the baseline with sklearn's DummyRegressor",
         "require": ["DummyRegressor"], "bonus": 10,
         "hint": "DummyRegressor(strategy=\"mean\").fit(X_train, y_train).predict(X_test). A "
                 "'model' that ignores the features: the bar every real model must clear.",
         "example": '''
import numpy as np
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


def split(X, y, test_size=0.25, seed=0):
    return train_test_split(X, y, test_size=test_size, random_state=seed)


def baseline_predictions(y_train, n):
    dummy = DummyRegressor(strategy="mean").fit(np.zeros((len(y_train), 1)), y_train)
    return dummy.predict(np.zeros((n, 1)))


def fit_linear(X_train, y_train):
    return LinearRegression().fit(X_train, y_train)


def evaluate(y_true, y_pred):
    return {"mae": float(mean_absolute_error(y_true, y_pred)),
            "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
            "r2": float(r2_score(y_true, y_pred))}


def compare_to_baseline(X, y, seed=0):
    X_train, X_test, y_train, y_test = split(X, y, seed=seed)
    model = fit_linear(X_train, y_train)
    model_scores = evaluate(y_test, model.predict(X_test))
    base_mae = evaluate(y_test, baseline_predictions(y_train, len(y_test)))["mae"]
    return {"baseline_mae": base_mae, "model_mae": model_scores["mae"],
            "improvement_pct": (base_mae - model_scores["mae"]) / base_mae * 100,
            "r2": model_scores["r2"]}
'''},
        {"id": "manual_metrics", "label": "Compute MAE, RMSE and R squared yourself with NumPy",
         "require": ["np.abs("], "forbid": ["mean_absolute_error", "mean_squared_error", "r2_score"],
         "bonus": 15,
         "hint": "err = y_true - y_pred; mae = np.mean(np.abs(err)); rmse = np.sqrt(np.mean(err ** 2)); "
                 "r2 = 1 - np.sum(err ** 2) / np.sum((y_true - y_true.mean()) ** 2). Case 27, in one line each.",
         "example": '''
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split


def split(X, y, test_size=0.25, seed=0):
    return train_test_split(X, y, test_size=test_size, random_state=seed)


def baseline_predictions(y_train, n):
    return np.full(n, np.mean(y_train))


def fit_linear(X_train, y_train):
    return LinearRegression().fit(X_train, y_train)


def evaluate(y_true, y_pred):
    y_true, y_pred = np.asarray(y_true, dtype=float), np.asarray(y_pred, dtype=float)
    err = y_true - y_pred
    return {"mae": float(np.mean(np.abs(err))),
            "rmse": float(np.sqrt(np.mean(err ** 2))),
            "r2": float(1 - np.sum(err ** 2) / np.sum((y_true - y_true.mean()) ** 2))}


def compare_to_baseline(X, y, seed=0):
    X_train, X_test, y_train, y_test = split(X, y, seed=seed)
    model = fit_linear(X_train, y_train)
    model_scores = evaluate(y_test, model.predict(X_test))
    base_mae = evaluate(y_test, baseline_predictions(y_train, len(y_test)))["mae"]
    return {"baseline_mae": base_mae, "model_mae": model_scores["mae"],
            "improvement_pct": (base_mae - model_scores["mae"]) / base_mae * 100,
            "r2": model_scores["r2"]}
'''},
    ],
    "review": [
        {"q": "Why must a model be scored on data it was not trained on?",
         "a": "Training data shows how well it memorised; only unseen data shows how well it generalises, which is what it will face in the real world."},
        {"q": "What is a baseline, and why always compute one?",
         "a": "The simplest possible guess (for example, always predict the average). If your model cannot beat it, the model adds nothing."},
        {"q": "MAE vs RMSE: what is the difference?",
         "a": "Both are typical error sizes in the target's units. RMSE squares errors first, so it punishes big misses more."},
        {"q": "What do fit and predict do in scikit-learn?",
         "a": "fit(X, y) learns the parameters from training data; predict(X) applies them to new rows. Every scikit-learn model has the same two methods."},
    ],
}

LESSON = """
LESSON 53 - Your first machine-learning model
=============================================

Machine learning in one sentence: learn a rule from examples where you KNOW the
answer, so you can predict the answer for new examples.

    X   the FEATURES: what you know  (store size, footfall, promo)  one row per store-week
    y   the TARGET: what you want to predict  (weekly sales)

Case 27 did exactly this with one feature, by hand. scikit-learn does it with
any number of features, and every model in the library uses the same interface.

The golden rule: hold some data back
------------------------------------
    from sklearn.model_selection import train_test_split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=0)

The model only ever sees the TRAINING rows. The TEST rows play the part of "the
future": data it has never seen. Scoring on the training data is like marking a
student on the exact questions they revised from. random_state makes the split
reproducible.

fit, then predict
-----------------
    from sklearn.linear_model import LinearRegression
    model = LinearRegression().fit(X_train, y_train)     learn
    model.predict(X_test)                                apply to new rows
    model.coef_, model.intercept_                        what it learned

Learn those two verbs. Trees, forests, boosting, even neural networks in
scikit-learn all use fit and predict.

Always start with a baseline
----------------------------
The dumbest sensible forecast: predict the training average for every row.

    np.full(len(y_test), y_train.mean())

If your clever model cannot beat that, it is not clever. Report "model MAE 420
against baseline MAE 1,150" and people instantly understand the value.

Measuring the errors
--------------------
    MAE   mean absolute error: the typical size of a miss, in pounds
    RMSE  root mean squared error: like MAE but punishes big misses more
    R^2   share of the variation explained: 1 is perfect, 0 is no better than the average

    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
    rmse = np.sqrt(mean_squared_error(y_test, predictions))

YOUR CASE
---------
    split(X, y, test_size=0.25, seed=0)  -> (X_train, X_test, y_train, y_test)
    baseline_predictions(y_train, n)     -> an array of n copies of y_train's mean
    fit_linear(X_train, y_train)         -> a fitted LinearRegression
    evaluate(y_true, y_pred)             -> {"mae", "rmse", "r2"} as floats
    compare_to_baseline(X, y, seed=0)    -> {"baseline_mae", "model_mae",
                                             "improvement_pct", "r2"}, all on the TEST rows
"""

SOLUTION = '''import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


def split(X, y, test_size=0.25, seed=0):
    return train_test_split(X, y, test_size=test_size, random_state=seed)


def baseline_predictions(y_train, n):
    return np.full(n, np.mean(y_train))


def fit_linear(X_train, y_train):
    return LinearRegression().fit(X_train, y_train)


def evaluate(y_true, y_pred):
    return {"mae": float(mean_absolute_error(y_true, y_pred)),
            "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
            "r2": float(r2_score(y_true, y_pred))}


def compare_to_baseline(X, y, seed=0):
    X_train, X_test, y_train, y_test = split(X, y, seed=seed)
    model = fit_linear(X_train, y_train)
    model_scores = evaluate(y_test, model.predict(X_test))
    base_mae = evaluate(y_test, baseline_predictions(y_train, len(y_test)))["mae"]
    return {"baseline_mae": base_mae, "model_mae": model_scores["mae"],
            "improvement_pct": (base_mae - model_scores["mae"]) / base_mae * 100,
            "r2": model_scores["r2"]}
'''


def store_data(seed=0, n=300):
    import numpy as np
    rng = np.random.default_rng(seed)
    size = rng.uniform(200, 1200, n)
    footfall = rng.uniform(500, 5000, n)
    promo = rng.integers(0, 2, n)
    sales = 2.0 * size + 1.5 * footfall + 800 * promo + rng.normal(0, 600, n)
    return np.column_stack([size, footfall, promo]), sales


def check(m, t):
    import numpy as np
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
    from sklearn.model_selection import train_test_split
    X, y = store_data()

    parts = t.has(m, "split")(X, y)
    t.ok("split must return four things", isinstance(parts, (tuple, list)) and len(parts) == 4,
         "X_train, X_test, y_train, y_test = train_test_split(...)")
    ref = train_test_split(X, y, test_size=0.25, random_state=0)
    t.eq("split sizes", [len(p) for p in parts], [225, 75, 225, 75], "test_size=0.25 of 300 rows.")
    t.allclose("split is the same split every time", parts[3], ref[3],
               tip="Pass random_state=seed so the split is reproducible.")

    base = t.has(m, "baseline_predictions")(ref[2], 75)
    t.allclose("baseline_predictions", base, [ref[2].mean()] * 75, tip="np.full(n, np.mean(y_train))")

    model = t.has(m, "fit_linear")(ref[0], ref[2])
    t.ok("fit_linear must return a fitted model", hasattr(model, "predict") and hasattr(model, "coef_"),
         "LinearRegression().fit(X_train, y_train) returns the fitted model.")
    want_model = LinearRegression().fit(ref[0], ref[2])
    t.allclose("the model learned the right coefficients", model.coef_, want_model.coef_, tol=1e-6)

    pred = want_model.predict(ref[1])
    scores = t.has(m, "evaluate")(ref[3], pred)
    t.ok("evaluate must return mae, rmse and r2", isinstance(scores, dict) and sorted(scores) == ["mae", "r2", "rmse"], "")
    t.near("evaluate mae", scores["mae"], mean_absolute_error(ref[3], pred))
    t.near("evaluate rmse", scores["rmse"], np.sqrt(mean_squared_error(ref[3], pred)),
           tip="RMSE is the SQUARE ROOT of the mean squared error.")
    t.near("evaluate r2", scores["r2"], r2_score(ref[3], pred))

    c = t.has(m, "compare_to_baseline")(X, y)
    t.ok("compare_to_baseline keys", isinstance(c, dict) and sorted(c) == ["baseline_mae", "improvement_pct", "model_mae", "r2"], "")
    want_base = mean_absolute_error(ref[3], np.full(75, ref[2].mean()))
    want_model_mae = mean_absolute_error(ref[3], pred)
    t.near("baseline_mae", c["baseline_mae"], want_base, tip="Baseline from the TRAINING mean, scored on the TEST rows.")
    t.near("model_mae", c["model_mae"], want_model_mae)
    t.near("improvement_pct", c["improvement_pct"], (want_base - want_model_mae) / want_base * 100,
           tip="(baseline_mae - model_mae) / baseline_mae * 100")
    t.ok(f"the model must beat the baseline (r2 {c['r2']:.2f})", c["model_mae"] < c["baseline_mae"], "")
