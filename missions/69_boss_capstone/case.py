META = {
    "title": "THE FINAL CASE: The Capstone",
    "chapter": 14,
    "kind": "boss",
    "needs": ["numpy", "pandas", "sklearn", "joblib"],
    "concepts": ["end-to-end project", "data cleaning", "pipelines", "cross-validation",
                 "baselines", "model card", "serving", "reproducibility"],
    "story": (
        "This is the case the whole agency has been training you for. The grocery chain hands "
        "you a raw export of 900 loyalty customers and one sentence: 'Tell us who is about to "
        "leave.' No hints about the mess inside, no model chosen, nobody to check your work "
        "but you. Clean it, model it, prove it beats guessing, save it so it can be trusted, "
        "serve it, and report it. Do this well and you can do the job."
    ),
    "predict": {
        "code": "# Your churn model: test accuracy 0.71.\n# 69% of customers in the test set did NOT churn.\n# By how many percentage points does the model beat always guessing 'stays'?",
        "answer": "2",
        "explain": (
            "Always guessing the majority ('stays') already scores 69%, so the model adds just "
            "2 points of accuracy. That is why every report states the baseline next to the "
            "model, and why ranking metrics like AUC matter: 71% accuracy sounds great until you "
            "know that 69% was free."
        ),
    },
    "hints": [
        "clean: read_csv(io.StringIO(text)); drop_duplicates (count them); region strip and lower; "
        "membership fillna('none') then strip and lower; basket without '£' through to_numeric(errors="
        "'coerce'); age through to_numeric(errors='coerce'); drop rows with no churned (count them); "
        "count then fill missing ages with the median; churned as int. Report every count.",
        "evaluate: X = df[FEATURES], y = df['churned']; a 25% stratified split with random_state=seed; "
        "cv_auc = cross_val_score(pipeline, X_train, y_train, cv=StratifiedKFold(5, shuffle=True, "
        "random_state=seed), scoring='roc_auc').mean(); fit on train; then test_auc, test_accuracy and "
        "baseline_accuracy (the majority share in y_test). ship and serve reuse Cases 65 and 66.",
    ],
    "variants": [
        {"id": "tuned", "label": "Tune the model's regularisation with GridSearchCV (on the training data only)",
         "require": ["GridSearchCV("], "bonus": 25,
         "hint": "GridSearchCV(build_pipeline(seed), {\"model__C\": [0.01, 0.1, 1, 10]}, cv=cv, "
                 "scoring=\"roc_auc\").fit(X_train, y_train). The step name 'model' plus a double "
                 "underscore reaches inside the pipeline. Its best_score_ is your cv_auc, and "
                 "best_estimator_ is the tuned model.",
         "example": '''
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
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC = ["age", "visits", "basket"]
CATEGORICAL = ["region", "membership"]
FEATURES = NUMERIC + CATEGORICAL


def clean(csv_text):
    raw = pd.read_csv(io.StringIO(csv_text))
    report = {"rows_in": len(raw)}
    df = raw.drop_duplicates().copy()
    report["duplicates"] = report["rows_in"] - len(df)
    df["region"] = df["region"].astype(str).str.strip().str.lower()
    df["membership"] = df["membership"].fillna("none").astype(str).str.strip().str.lower()
    df["basket"] = pd.to_numeric(df["basket"].astype(str).str.replace("£", "", regex=False), errors="coerce")
    df["age"] = pd.to_numeric(df["age"], errors="coerce")
    before = len(df)
    df = df[df["churned"].notna()].copy()
    report["missing_target"] = before - len(df)
    report["ages_filled"] = int(df["age"].isna().sum())
    df["age"] = df["age"].fillna(df["age"].median())
    df["churned"] = df["churned"].astype(int)
    report["rows_out"] = len(df)
    return df.reset_index(drop=True), report


def build_pipeline(seed=0):
    prep = ColumnTransformer([
        ("num", StandardScaler(), NUMERIC),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL)])
    return Pipeline([("prep", prep), ("model", LogisticRegression(max_iter=1000))])


def evaluate(df, seed=0):
    X, y = df[FEATURES], df["churned"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=seed, stratify=y)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    search = GridSearchCV(build_pipeline(seed), {"model__C": [0.01, 0.1, 1, 10]},
                          cv=cv, scoring="roc_auc").fit(X_train, y_train)
    model = search.best_estimator_
    probs = model.predict_proba(X_test)[:, 1]
    metrics = {"cv_auc": float(search.best_score_), "test_auc": float(roc_auc_score(y_test, probs)),
               "test_accuracy": float(accuracy_score(y_test, model.predict(X_test))),
               "baseline_accuracy": float(max(y_test.mean(), 1 - y_test.mean()))}
    return model, metrics


def ship(model, metrics, folder, version="1.0.0"):
    base = os.path.join(folder, f"churn-{version}")
    if os.path.exists(base + ".joblib"):
        raise FileExistsError(f"churn version {version} already exists")
    joblib.dump(model, base + ".joblib")
    card = {"name": "churn", "version": version,
            "created": datetime.datetime.now().isoformat(timespec="seconds"),
            "features": FEATURES, "metrics": metrics, "sklearn_version": sklearn.__version__}
    with open(base + ".json", "w") as f:
        json.dump(card, f, indent=2)
    return {"model": base + ".joblib", "card": base + ".json"}


def serve(folder, version, text):
    base = os.path.join(folder, f"churn-{version}")
    try:
        record = json.loads(text)
    except ValueError:
        return json.dumps({"status": 400, "errors": ["invalid JSON"]})
    with open(base + ".json") as f:
        card = json.load(f)
    missing = [f"missing field: {c}" for c in card["features"] if c not in record]
    if missing:
        return json.dumps({"status": 422, "errors": missing})
    model = joblib.load(base + ".joblib")
    p = float(model.predict_proba(pd.DataFrame([record])[card["features"]])[0, 1])
    return json.dumps({"status": 200, "churn_probability": round(p, 3), "will_churn": p >= 0.5})


def capstone(csv_text, folder, seed=0):
    df, quality = clean(csv_text)
    model, metrics = evaluate(df, seed)
    files = ship(model, metrics, folder)
    example = df[FEATURES].iloc[0].to_dict()
    example = {k: (v.item() if hasattr(v, "item") else v) for k, v in example.items()}
    return {"quality": quality, "metrics": metrics, "files": files,
            "example": json.loads(serve(folder, "1.0.0", json.dumps(example)))}
'''},
    ],
    "review": [
        {"q": "What are the stages of an end-to-end data science project?",
         "a": "Understand the question, load and clean (with a quality report), build a pipeline, evaluate honestly against a baseline (cross-validation plus a held-out test set), save with a model card, serve, and report."},
        {"q": "Why report cross-validated AUC AND a held-out test score?",
         "a": "CV on the training data guides choices without touching the test set; the untouched test set gives one final, unbiased estimate."},
        {"q": "What should every model report state next to its accuracy?",
         "a": "The baseline: what always guessing the majority class would score. Otherwise nobody can tell whether the model adds anything."},
        {"q": "What makes a project reproducible?",
         "a": "Fixed random seeds, code that rebuilds everything from the raw data, pinned library versions in the model card, and no manual steps."},
    ],
}

LESSON = """
THE FINAL CASE - The Capstone
=============================

Everything, end to end, with no training wheels. This is the shape of a real
data science project, and of the portfolio piece that gets you hired.

  1. CLEAN            (Chapters 4 and 9)   raw text -> tidy table + a quality report
  2. PIPELINE         (Chapter 12)         preprocessing and model as ONE object
  3. EVALUATE HONESTLY (Chapters 11 and 12) cross-validation, a held-out test set, a baseline
  4. SHIP             (Lesson 65)          model + model card, versioned
  5. SERVE            (Lesson 66)          JSON in, JSON out, inputs validated
  6. REPORT           everything above, in one dictionary someone else can read

The raw export (expect all of this)
-----------------------------------
    customer_id,age,visits,basket,region,membership,churned
    ...duplicated rows
    ...region written " North", "NORTH", "north "
    ...basket sometimes "£42.10"
    ...age sometimes "n/a"
    ...membership sometimes blank (that means "none")
    ...churned sometimes blank (no label: those rows cannot be used to train)

Clean in a sensible order, and COUNT as you go: rows in, duplicates removed,
rows with no target dropped, ages filled, rows out. Drop missing TARGETS, since
you cannot learn from a row with no answer, but FILL missing features, so you
do not throw away good rows.

Evaluate like a professional
----------------------------
    split 75/25, STRATIFIED, with a fixed seed      the test set is locked away
    5-fold stratified CV on the TRAINING part       for decisions (which model, which features)
    fit on the training part, score ONCE on test    the unbiased final number
    baseline = the majority-class share on test     what "always guess stays" scores

Report AUC (ranking quality) as well as accuracy, and ALWAYS the baseline next
to accuracy. "71% accurate" means nothing if 69% was free.

Ship and serve
--------------
Save churn-1.0.0.joblib with a churn-1.0.0.json card listing the features and
metrics. serve() loads them, checks the JSON request has every feature the card
lists, and returns a probability.

When you have finished
----------------------
Turn this into your portfolio project. Put it in its own public repository with
a README that answers: what was the question, what did you find, how good is it
(against the baseline), what would you do next. Describe the trade-offs you made.
That README is worth more in an interview than any certificate.

An experiment worth running yourself: swap the logistic regression for a
HistGradientBoostingClassifier (it needs OneHotEncoder(sparse_output=False)) and
compare cross-validated AUC. On THIS data the simple model wins clearly, because
the real relationship is close to linear and 900 rows are not enough for a
flexible model to beat it. Fancier is not automatically better. Cross-validation
is how you find out.

YOUR CASE
---------
    clean(csv_text)   -> (df, report) with report keys rows_in, duplicates,
                         missing_target, ages_filled, rows_out
    build_pipeline(seed=0) -> ColumnTransformer (StandardScaler for age, visits, basket;
                              OneHotEncoder(handle_unknown="ignore") for region, membership)
                              + a classifier
    evaluate(df, seed=0)   -> (fitted_model, {"cv_auc", "test_auc", "test_accuracy",
                                              "baseline_accuracy"})
    ship(model, metrics, folder, version="1.0.0") -> {"model": path, "card": path}
                              (churn-<version>.joblib and .json; card lists the features)
    serve(folder, version, text) -> JSON: 200 with churn_probability (3 dp) and will_churn,
                              422 listing missing fields, 400 for invalid JSON
    capstone(csv_text, folder, seed=0) -> {"quality", "metrics", "files", "example"}
                              where example is the served response for the first clean customer
"""

SOLUTION = '''import datetime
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
    raw = pd.read_csv(io.StringIO(csv_text))
    report = {"rows_in": len(raw)}
    df = raw.drop_duplicates().copy()
    report["duplicates"] = report["rows_in"] - len(df)
    df["region"] = df["region"].astype(str).str.strip().str.lower()
    df["membership"] = df["membership"].fillna("none").astype(str).str.strip().str.lower()
    df["basket"] = pd.to_numeric(df["basket"].astype(str).str.replace("£", "", regex=False), errors="coerce")
    df["age"] = pd.to_numeric(df["age"], errors="coerce")
    before = len(df)
    df = df[df["churned"].notna()].copy()
    report["missing_target"] = before - len(df)
    report["ages_filled"] = int(df["age"].isna().sum())
    df["age"] = df["age"].fillna(df["age"].median())
    df["churned"] = df["churned"].astype(int)
    report["rows_out"] = len(df)
    return df.reset_index(drop=True), report


def build_pipeline(seed=0):
    prep = ColumnTransformer([
        ("num", StandardScaler(), NUMERIC),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL)])
    return Pipeline([("prep", prep), ("model", LogisticRegression(max_iter=1000))])


def evaluate(df, seed=0):
    X, y = df[FEATURES], df["churned"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=seed, stratify=y)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    cv_auc = cross_val_score(build_pipeline(seed), X_train, y_train, cv=cv, scoring="roc_auc").mean()
    model = build_pipeline(seed).fit(X_train, y_train)
    probs = model.predict_proba(X_test)[:, 1]
    metrics = {"cv_auc": float(cv_auc), "test_auc": float(roc_auc_score(y_test, probs)),
               "test_accuracy": float(accuracy_score(y_test, model.predict(X_test))),
               "baseline_accuracy": float(max(y_test.mean(), 1 - y_test.mean()))}
    return model, metrics


def ship(model, metrics, folder, version="1.0.0"):
    base = os.path.join(folder, f"churn-{version}")
    if os.path.exists(base + ".joblib"):
        raise FileExistsError(f"churn version {version} already exists")
    joblib.dump(model, base + ".joblib")
    card = {"name": "churn", "version": version,
            "created": datetime.datetime.now().isoformat(timespec="seconds"),
            "features": FEATURES, "metrics": metrics, "sklearn_version": sklearn.__version__}
    with open(base + ".json", "w") as f:
        json.dump(card, f, indent=2)
    return {"model": base + ".joblib", "card": base + ".json"}


def serve(folder, version, text):
    base = os.path.join(folder, f"churn-{version}")
    try:
        record = json.loads(text)
    except ValueError:
        return json.dumps({"status": 400, "errors": ["invalid JSON"]})
    with open(base + ".json") as f:
        card = json.load(f)
    missing = [f"missing field: {c}" for c in card["features"] if c not in record]
    if missing:
        return json.dumps({"status": 422, "errors": missing})
    model = joblib.load(base + ".joblib")
    p = float(model.predict_proba(pd.DataFrame([record])[card["features"]])[0, 1])
    return json.dumps({"status": 200, "churn_probability": round(p, 3), "will_churn": p >= 0.5})


def capstone(csv_text, folder, seed=0):
    df, quality = clean(csv_text)
    model, metrics = evaluate(df, seed)
    files = ship(model, metrics, folder)
    example = df[FEATURES].iloc[0].to_dict()
    example = {k: (v.item() if hasattr(v, "item") else v) for k, v in example.items()}
    return {"quality": quality, "metrics": metrics, "files": files,
            "example": json.loads(serve(folder, "1.0.0", json.dumps(example)))}
'''


def raw_export(seed=7, n=900):
    """900 customers with every kind of mess planted at known positions."""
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
    df = pd.DataFrame({"customer_id": np.arange(1001, 1001 + n), "age": age.astype(str),
                       "visits": visits, "basket": basket.astype(str), "region": region,
                       "membership": member, "churned": churned.astype(str)})
    variants = {"north": [" North", "NORTH", "north "], "south": ["South", " south"], "east": ["EAST", "East "]}
    for i in range(0, n, 5):
        df.loc[i, "region"] = variants[df.loc[i, "region"]][i % len(variants[df.loc[i, "region"]])]
    for i in range(3, n, 7):
        df.loc[i, "basket"] = "£" + df.loc[i, "basket"]
    for i in range(10, 110, 10):          # 10 unreadable ages
        df.loc[i, "age"] = "n/a"
    for i in range(11, 131, 10):          # 12 blank memberships
        df.loc[i, "membership"] = ""
    for i in range(12, 92, 10):           # 8 customers with no label
        df.loc[i, "churned"] = ""
    dupes = df.iloc[[200, 250, 300, 350, 400, 450, 500, 550, 600, 650, 700, 750, 800, 850, 899]]
    df = pd.concat([df, dupes], ignore_index=True)
    return df.to_csv(index=False)


def check(m, t):
    import json
    import os
    import tempfile
    import pandas as pd
    text = raw_export()

    res = t.has(m, "clean")(text)
    t.ok("clean must return (df, report)", isinstance(res, tuple) and len(res) == 2, "")
    df, rep = res
    t.eq("the quality report", {k: int(v) for k, v in rep.items()},
         {"rows_in": 915, "duplicates": 15, "missing_target": 8, "ages_filled": 10, "rows_out": 892},
         "Count at each step: duplicates first, then rows with no churned label, then missing ages.")
    t.eq("clean regions", sorted(set(df["region"])), ["east", "north", "south"],
         "' North', 'NORTH' and 'north ' are all 'north': strip, then lower.")
    t.eq("clean memberships", sorted(set(df["membership"])), ["gold", "none", "silver"],
         "A blank membership means 'none'.")
    t.ok("basket is numeric", pd.api.types.is_numeric_dtype(df["basket"]), "Remove the '£', then to_numeric.")
    t.ok("no missing ages remain", int(df["age"].isna().sum()) == 0, "Fill them with the median.")
    t.ok("churned is 0/1 integers", set(df["churned"].unique()) <= {0, 1}, "astype(int) once the blanks are gone.")
    t.eq("clean index", df.index.tolist()[:3], [0, 1, 2], "reset_index(drop=True)")

    pipe = t.has(m, "build_pipeline")(0)
    t.ok("build_pipeline must return an unfitted Pipeline", hasattr(pipe, "steps"), "")

    out = t.has(m, "evaluate")(df, 0)
    t.ok("evaluate must return (model, metrics)", isinstance(out, tuple) and len(out) == 2, "")
    model, metrics = out
    t.ok("metrics keys", isinstance(metrics, dict) and
         sorted(metrics) == ["baseline_accuracy", "cv_auc", "test_accuracy", "test_auc"], "")
    t.ok(f"cross-validated AUC is a sensible number ({metrics['cv_auc']:.3f})", 0.65 < metrics["cv_auc"] < 0.99,
         "cross_val_score(..., scoring='roc_auc') on the TRAINING split.")
    t.ok(f"the model ranks churners well on unseen data (test AUC {metrics['test_auc']:.3f})",
         metrics["test_auc"] > 0.7, "")
    t.ok(f"the model beats always guessing the majority (model {metrics['test_accuracy']:.3f}, "
         f"baseline {metrics['baseline_accuracy']:.3f})",
         metrics["test_accuracy"] > metrics["baseline_accuracy"], "")
    t.ok("the baseline is the majority share", 0.5 <= metrics["baseline_accuracy"] < 1, "max(share, 1 - share)")

    with tempfile.TemporaryDirectory() as d:
        files = t.has(m, "ship")(model, metrics, d)
        t.ok("ship returns the two paths", isinstance(files, dict) and sorted(files) == ["card", "model"], "")
        t.ok("ship writes churn-1.0.0.joblib", os.path.basename(files["model"]) == "churn-1.0.0.joblib", "")
        with open(files["card"]) as f:
            card = json.load(f)
        t.eq("the card lists the features", card.get("features"),
             ["age", "visits", "basket", "region", "membership"], "")
        t.raises("ship refuses to overwrite a version", lambda: m.ship(model, metrics, d), FileExistsError, "")

        serve = t.has(m, "serve")
        good = {"age": 52, "visits": 1, "basket": 30.0, "region": "east", "membership": "none"}
        r = json.loads(serve(d, "1.0.0", json.dumps(good)))
        t.eq("serve status", r.get("status"), 200, "")
        want = float(model.predict_proba(pd.DataFrame([good]))[0, 1])
        t.near("serve churn_probability", r.get("churn_probability"), round(want, 3), tol=1e-9)
        t.eq("serve will_churn", r.get("will_churn"), want >= 0.5, "")
        bad = json.loads(serve(d, "1.0.0", json.dumps({"age": 52, "visits": 1})))
        t.eq("serve rejects a request with missing features", bad,
             {"status": 422, "errors": ["missing field: basket", "missing field: region",
                                        "missing field: membership"]},
             "Check every feature on the card, in order.")
        t.eq("serve rejects bad JSON", json.loads(serve(d, "1.0.0", "{nope")).get("status"), 400, "")

    with tempfile.TemporaryDirectory() as d:
        final = t.has(m, "capstone")(text, d)
        t.ok("capstone keys", isinstance(final, dict) and sorted(final) == ["example", "files", "metrics", "quality"], "")
        t.eq("capstone quality", final["quality"]["rows_out"], 892, "")
        t.eq("capstone example is a served prediction", final["example"].get("status"), 200,
             "Serve the first clean customer's features through serve().")
        t.ok("capstone files exist", os.path.exists(final["files"]["model"]), "")
