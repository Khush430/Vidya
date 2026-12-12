META = {
    "title": "Cross-Validation and the Leak",
    "chapter": 12,
    "kind": "case",
    "needs": ["numpy", "sklearn"],
    "concepts": ["cross-validation", "KFold", "GridSearchCV", "hyperparameter tuning",
                 "data leakage", "pipelines"],
    "story": (
        "A consultant claims a 92% accurate model for predicting which customers will "
        "complain. You ask for their data and find 60 customers and 2,000 columns of pure "
        "random numbers: there is NOTHING to predict. Yet their process really does report "
        "92%. Find the leak, prove it, and learn the habit that makes it impossible."
    ),
    "predict": {
        "code": "# One train/test split scores 0.81. You re-split with another seed: 0.74.\n# A third seed: 0.88. What should you report?\n# (best / average)",
        "answer": "average",
        "explain": (
            "A single split is one roll of the dice: which rows landed in the test set changes "
            "the score a lot, especially with little data. Cross-validation tests on EVERY row "
            "exactly once across k folds and reports the average, plus how much the folds "
            "disagree. One lucky split is an anecdote; five folds are evidence."
        ),
    },
    "hints": [
        "cv_scores: cross_val_score(model, X, y, cv=KFold(n_splits=k, shuffle=True, "
        "random_state=seed)). cv_summary: (float(np.mean(scores)), float(np.std(scores))). "
        "tune_depth: GridSearchCV(DecisionTreeClassifier(random_state=seed), {\"max_depth\": depths}, "
        "cv=<that KFold with 5 splits>).fit(X, y), then best_params_[\"max_depth\"] and best_score_.",
        "leaky_score: X_small = SelectKBest(f_classif, k=k_features).fit_transform(X, y) on ALL the "
        "data, then cross-validate LogisticRegression(max_iter=1000) on X_small. honest_score: put "
        "SelectKBest INSIDE make_pipeline(...) with the model and cross-validate the pipeline on the "
        "full X. Use the 5-fold KFold from cv_scores for both.",
    ],
    "variants": [
        {"id": "cross_validate", "label": "Use cross_validate (which also returns timings and can return train scores)",
         "require": ["cross_validate("], "bonus": 10,
         "hint": "cross_validate(model, X, y, cv=cv, return_train_score=True) gives a dict; the "
                 "test scores are in result[\"test_score\"]. Comparing train with test scores "
                 "shows overfitting fold by fold.",
         "example": '''
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, KFold, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.tree import DecisionTreeClassifier


def _cv(k, seed):
    return KFold(n_splits=k, shuffle=True, random_state=seed)


def cv_scores(model, X, y, k=5, seed=0):
    return cross_validate(model, X, y, cv=_cv(k, seed), return_train_score=True)["test_score"]


def cv_summary(scores):
    return float(np.mean(scores)), float(np.std(scores))


def tune_depth(X, y, depths, seed=0):
    search = GridSearchCV(DecisionTreeClassifier(random_state=seed), {"max_depth": depths},
                          cv=_cv(5, seed)).fit(X, y)
    return search.best_params_["max_depth"], float(search.best_score_)


def leaky_score(X, y, k_features=20, seed=0):
    X_small = SelectKBest(f_classif, k=k_features).fit_transform(X, y)
    return float(np.mean(cv_scores(LogisticRegression(max_iter=1000), X_small, y, 5, seed)))


def honest_score(X, y, k_features=20, seed=0):
    pipe = make_pipeline(SelectKBest(f_classif, k=k_features), LogisticRegression(max_iter=1000))
    return float(np.mean(cv_scores(pipe, X, y, 5, seed)))
'''},
        {"id": "manual_kfold", "label": "Write cross-validation yourself with KFold.split and clone",
         "require": [".split(", "clone("], "forbid": ["cross_val_score", "cross_validate"], "bonus": 20,
         "hint": "for train_idx, test_idx in cv.split(X): m = clone(model).fit(X[train_idx], y[train_idx]); "
                 "scores.append(m.score(X[test_idx], y[test_idx])). clone() gives a fresh, unfitted copy "
                 "each fold, so no fold can see another fold's data.",
         "example": '''
import numpy as np
from sklearn.base import clone
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, KFold
from sklearn.pipeline import make_pipeline
from sklearn.tree import DecisionTreeClassifier


def _cv(k, seed):
    return KFold(n_splits=k, shuffle=True, random_state=seed)


def cv_scores(model, X, y, k=5, seed=0):
    X, y = np.asarray(X), np.asarray(y)
    scores = []
    for train_idx, test_idx in _cv(k, seed).split(X):
        fitted = clone(model).fit(X[train_idx], y[train_idx])
        scores.append(fitted.score(X[test_idx], y[test_idx]))
    return np.array(scores)


def cv_summary(scores):
    return float(np.mean(scores)), float(np.std(scores))


def tune_depth(X, y, depths, seed=0):
    search = GridSearchCV(DecisionTreeClassifier(random_state=seed), {"max_depth": depths},
                          cv=_cv(5, seed)).fit(X, y)
    return search.best_params_["max_depth"], float(search.best_score_)


def leaky_score(X, y, k_features=20, seed=0):
    X_small = SelectKBest(f_classif, k=k_features).fit_transform(X, y)
    return float(np.mean(cv_scores(LogisticRegression(max_iter=1000), X_small, y, 5, seed)))


def honest_score(X, y, k_features=20, seed=0):
    pipe = make_pipeline(SelectKBest(f_classif, k=k_features), LogisticRegression(max_iter=1000))
    return float(np.mean(cv_scores(pipe, X, y, 5, seed)))
'''},
    ],
    "review": [
        {"q": "What is k-fold cross-validation?",
         "a": "Split the data into k parts; train on k-1 and test on the remaining one, k times, so every row is tested exactly once. Report the mean (and spread) of the k scores."},
        {"q": "What is data leakage?",
         "a": "Information from the test data, or from the future, sneaking into training. It produces scores that are too good to be true and models that fail in production."},
        {"q": "Why must feature selection and scaling go INSIDE the pipeline?",
         "a": "So each fold learns them from its own training part only. Done on all the data first, they have already seen the test rows."},
        {"q": "What does GridSearchCV do?",
         "a": "Tries every combination of the settings you give it, scores each by cross-validation, and keeps the best."},
    ],
}

LESSON = """
LESSON 56 - Cross-validation, and the leak
==========================================

One split is one roll of the dice
---------------------------------
With small data, WHICH rows land in the test set changes the score a lot.
k-fold cross-validation removes the luck:

    split the rows into 5 FOLDS
    for each fold: train on the other 4, test on this one
    report the MEAN of the 5 scores (and their spread)

Every row is tested exactly once. The spread tells you how much to trust the mean.

    from sklearn.model_selection import KFold, cross_val_score
    cv = KFold(n_splits=5, shuffle=True, random_state=0)
    scores = cross_val_score(model, X, y, cv=cv)        five numbers

Tuning: let cross-validation choose
-----------------------------------
max_depth, the number of trees, regularisation strength: these "hyperparameters"
are not learned by fit(), you pick them. GridSearchCV tries each and keeps the
best by cross-validated score:

    search = GridSearchCV(DecisionTreeClassifier(random_state=0),
                          {"max_depth": [1, 2, 3, 4, 6]}, cv=cv).fit(X, y)
    search.best_params_, search.best_score_

THE LEAK
--------
Here is the consultant's process, on 60 customers with 2,000 columns of RANDOM noise:

    1. pick the 20 columns most correlated with y      (using ALL 60 rows)
    2. cross-validate a model on those 20 columns      ->  "92% accurate!"

Step 1 looked at every row, INCLUDING the rows that later act as test rows. With
2,000 random columns, a few correlate with y purely by chance, in THIS data.
Selecting them bakes the test answers into the features. The model has not
learned anything; it has been shown the answers.

The honest version does the selection INSIDE each fold, so it only ever sees
that fold's training rows:

    pipe = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression(max_iter=1000))
    cross_val_score(pipe, X, y, cv=cv)                 ->  about 50%: a coin flip. The truth.

The rule that prevents almost every leak
----------------------------------------
ANYTHING that learns from data (scaling, filling missing values, choosing
features, encoding categories) goes INSIDE the pipeline, so cross-validation
refits it on each fold's training part. If a result looks too good to be true,
assume a leak until you have proved otherwise.

YOUR CASE
---------
    cv_scores(model, X, y, k=5, seed=0)    -> the k fold scores, using
                                              KFold(n_splits=k, shuffle=True, random_state=seed)
    cv_summary(scores)                     -> (mean, std) as floats
    tune_depth(X, y, depths, seed=0)       -> (best max_depth, its CV score), via GridSearchCV
                                              with that 5-fold KFold
    leaky_score(X, y, k_features=20, seed=0)  -> mean CV accuracy with features chosen on ALL rows
    honest_score(X, y, k_features=20, seed=0) -> mean CV accuracy with selection inside a pipeline
"""

SOLUTION = '''import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, KFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.tree import DecisionTreeClassifier


def _cv(k, seed):
    return KFold(n_splits=k, shuffle=True, random_state=seed)


def cv_scores(model, X, y, k=5, seed=0):
    return cross_val_score(model, X, y, cv=_cv(k, seed))


def cv_summary(scores):
    return float(np.mean(scores)), float(np.std(scores))


def tune_depth(X, y, depths, seed=0):
    search = GridSearchCV(DecisionTreeClassifier(random_state=seed), {"max_depth": depths},
                          cv=_cv(5, seed)).fit(X, y)
    return search.best_params_["max_depth"], float(search.best_score_)


def leaky_score(X, y, k_features=20, seed=0):
    X_small = SelectKBest(f_classif, k=k_features).fit_transform(X, y)
    return float(np.mean(cv_scores(LogisticRegression(max_iter=1000), X_small, y, 5, seed)))


def honest_score(X, y, k_features=20, seed=0):
    pipe = make_pipeline(SelectKBest(f_classif, k=k_features), LogisticRegression(max_iter=1000))
    return float(np.mean(cv_scores(pipe, X, y, 5, seed)))
'''


def check(m, t):
    import warnings
    import numpy as np
    from sklearn.datasets import make_moons
    from sklearn.feature_selection import SelectKBest, f_classif
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import GridSearchCV, KFold, cross_val_score
    from sklearn.pipeline import make_pipeline
    from sklearn.tree import DecisionTreeClassifier
    warnings.simplefilter("ignore")

    X, y = make_moons(n_samples=400, noise=0.3, random_state=1)
    cv = KFold(n_splits=5, shuffle=True, random_state=0)
    model = DecisionTreeClassifier(max_depth=4, random_state=0)

    scores = t.has(m, "cv_scores")(model, X, y)
    t.eq("cv_scores gives one score per fold", len(scores), 5, "KFold(n_splits=k, shuffle=True, random_state=seed)")
    t.allclose("cv_scores", scores, cross_val_score(model, X, y, cv=cv),
               tip="cross_val_score(model, X, y, cv=KFold(...))")
    t.eq("cv_scores respects k", len(m.cv_scores(model, X, y, k=3)), 3, "")

    summ = t.has(m, "cv_summary")([0.8, 0.9, 1.0])
    t.ok("cv_summary must return (mean, std)", isinstance(summ, tuple) and len(summ) == 2, "")
    t.near("cv_summary mean", summ[0], 0.9)
    t.near("cv_summary std", summ[1], float(np.std([0.8, 0.9, 1.0])), tip="np.std (ddof=0)")

    depths = [1, 2, 3, 4, 6, 10]
    best = t.has(m, "tune_depth")(X, y, depths)
    ref = GridSearchCV(DecisionTreeClassifier(random_state=0), {"max_depth": depths}, cv=cv).fit(X, y)
    t.ok("tune_depth must return (depth, score)", isinstance(best, tuple) and len(best) == 2, "")
    t.eq("tune_depth best depth", best[0], ref.best_params_["max_depth"],
         "GridSearchCV(..., {\"max_depth\": depths}, cv=KFold(5, shuffle=True, random_state=seed))")
    t.near("tune_depth best score", best[1], ref.best_score_)

    rng = np.random.default_rng(0)
    noise_X = rng.normal(size=(60, 2000))
    noise_y = rng.integers(0, 2, 60)
    leak = t.has(m, "leaky_score")(noise_X, noise_y)
    honest = t.has(m, "honest_score")(noise_X, noise_y)
    want_leak = cross_val_score(LogisticRegression(max_iter=1000),
                                SelectKBest(f_classif, k=20).fit_transform(noise_X, noise_y),
                                noise_y, cv=cv).mean()
    want_honest = cross_val_score(make_pipeline(SelectKBest(f_classif, k=20),
                                                LogisticRegression(max_iter=1000)),
                                  noise_X, noise_y, cv=cv).mean()
    t.near("leaky_score", leak, want_leak,
           tip="Select the 20 best columns using ALL rows FIRST, then cross-validate the model on them.")
    t.near("honest_score", honest, want_honest,
           tip="Put SelectKBest inside make_pipeline with the model, and cross-validate the pipeline.")
    t.ok(f"on pure noise the leaky process looks impressive (leaky {leak:.2f})", leak > 0.75,
         "The leak shows the test rows to the feature selector.")
    t.ok(f"and the honest process reveals the truth: about a coin flip (honest {honest:.2f})",
         honest < 0.65, "Inside the pipeline, selection only sees each fold's training rows.")
