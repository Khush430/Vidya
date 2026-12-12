META = {
    "title": "Save It, Version It, Ship It",
    "chapter": 14,
    "kind": "case",
    "needs": ["numpy", "pandas", "sklearn"],
    "concepts": ["model persistence", "joblib", "model card", "versioning",
                 "reproducibility", "schema checks"],
    "story": (
        "Your screening model works on your laptop. The hospital's system needs to load it "
        "tomorrow, next month and next year, and know exactly what it is: which version, "
        "trained when, on which features, scoring what. A model file without that information "
        "is a mystery box. Learn to save models the way professionals do, and to refuse "
        "inputs they were never trained on."
    ),
    "predict": {
        "code": "# A model was trained on columns: [\"age\", \"visits\", \"basket\"]\n# Production sends:               [\"visits\", \"age\", \"basket\"]\n# Same three columns, different order. Is that safe to predict on\n# with a NumPy array? (yes / no)",
        "answer": "no",
        "explain": (
            "A model fed a plain array only sees POSITIONS: column 0, 1, 2. Swap age and visits "
            "and it will happily treat visits as age and produce confident nonsense, with no "
            "error at all. Store the exact feature list with the model, and check every input "
            "against it before predicting."
        ),
    },
    "hints": [
        "train_model: make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X, y). "
        "save_model: build the base path folder/f\"{name}-{version}\"; raise FileExistsError if the "
        ".joblib already exists; joblib.dump(model, <base>.joblib); write the card with "
        "json.dump(card, f, indent=2) to <base>.json; return both paths.",
        "The card: {\"name\", \"version\", \"created\" (datetime.now().isoformat()), \"features\" "
        "(list of column names), \"metrics\", \"sklearn_version\" (sklearn.__version__)}. "
        "check_compatible: if list(columns) != card[\"features\"], raise ValueError naming what is "
        "missing, extra, or simply out of order.",
    ],
    "variants": [
        {"id": "pickle", "label": "Save and load with the standard-library pickle instead of joblib",
         "require": ["pickle"], "forbid": ["joblib"], "bonus": 10,
         "hint": "with open(path, \"wb\") as f: pickle.dump(model, f). joblib is pickle tuned for big "
                 "NumPy arrays. Never unpickle a file from someone you do not trust: loading can run code.",
         "example": '''
import datetime
import json
import os
import pickle

import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def train_model(X, y):
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X, y)


def save_model(model, folder, name, version, features, metrics):
    base = os.path.join(folder, f"{name}-{version}")
    model_path, card_path = base + ".pkl", base + ".json"
    if os.path.exists(model_path):
        raise FileExistsError(f"{name} version {version} already exists: bump the version")
    with open(model_path, "wb") as f:
        pickle.dump(model, f)
    card = {"name": name, "version": version,
            "created": datetime.datetime.now().isoformat(timespec="seconds"),
            "features": list(features), "metrics": metrics,
            "sklearn_version": sklearn.__version__}
    with open(card_path, "w") as f:
        json.dump(card, f, indent=2)
    return {"model": model_path, "card": card_path}


def load_model(folder, name, version):
    base = os.path.join(folder, f"{name}-{version}")
    with open(base + ".pkl", "rb") as f:
        model = pickle.load(f)
    with open(base + ".json") as f:
        card = json.load(f)
    return model, card


def check_compatible(card, columns):
    expected, got = card["features"], list(columns)
    if got == expected:
        return True
    missing = [c for c in expected if c not in got]
    extra = [c for c in got if c not in expected]
    if missing or extra:
        raise ValueError(f"feature mismatch: missing {missing}, unexpected {extra}")
    raise ValueError(f"features are in the wrong order: expected {expected}")


def predict_safely(folder, name, version, df):
    model, card = load_model(folder, name, version)
    check_compatible(card, df.columns)
    return model.predict(df)
'''},
    ],
    "review": [
        {"q": "What is a model card, and what should it contain?",
         "a": "A small document saved WITH the model: name, version, training date, the exact feature list, evaluation metrics and library versions. It makes the model understandable and auditable later."},
        {"q": "Why should saving a model version that already exists be an error?",
         "a": "A version number must always mean the same model. Overwriting silently breaks anyone who relied on it; bump the version instead."},
        {"q": "Why check input columns against the saved feature list before predicting?",
         "a": "With wrong or reordered columns the model still returns predictions, just meaningless ones. A loud error is far safer than silent nonsense."},
        {"q": "Why must you never load a pickle or joblib file from an untrusted source?",
         "a": "Loading a pickle can execute arbitrary code, so a malicious file could take over your machine."},
    ],
}

LESSON = """
LESSON 65 - Save it, version it, ship it
========================================

A model that lives only in your notebook helps nobody. To be USED it has to be
saved, reloaded somewhere else, and trusted.

Saving and loading
------------------
    import joblib
    joblib.dump(model, "screening-1.0.0.joblib")       the whole fitted pipeline
    model = joblib.load("screening-1.0.0.joblib")      back, ready to predict

Because Case 57 put the scaler, encoder and model in ONE pipeline, a single file
carries every preprocessing decision. Nothing to forget, nothing to redo by hand.

Security note: loading a pickle/joblib file can execute code. Only ever load
model files you (or someone you trust) created.

The model card: what IS this file?
----------------------------------
Save a small JSON document next to it:

    {
      "name": "screening",
      "version": "1.0.0",
      "created": "2026-11-30T10:15:00",
      "features": ["mean radius", "mean texture", ...],
      "metrics": {"test_accuracy": 0.965, "test_recall": 0.94},
      "sklearn_version": "1.9.1"
    }

Six months from now, someone (probably you) will ask which features it needs,
how good it was, and what it was trained with. The card answers every one, and
reloading with a very different sklearn version is a known source of bugs,
which is why that is recorded too.

Versions are promises
---------------------
"screening-1.0.0" must ALWAYS mean the same model. Retrain and it is 1.1.0.
So saving a version that already exists should FAIL rather than quietly
overwrite it: raise FileExistsError. This is how you can always roll back to
the model that was running last Tuesday.

Guard the door: check the inputs
--------------------------------
A model fed the wrong columns does not crash. It predicts nonsense, confidently.
Before predicting, compare the incoming columns with the card's feature list:

    if list(df.columns) != card["features"]:
        raise ValueError("feature mismatch: missing [...], unexpected [...]")

Same names in a different order counts as a mismatch too. A loud refusal in
production beats a quiet wrong answer every single time.

YOUR CASE
---------
    train_model(X, y)        -> make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)), fitted
    save_model(model, folder, name, version, features, metrics)
                             -> write <folder>/<name>-<version>.joblib and .json (the card: name,
                                version, created, features, metrics, sklearn_version);
                                FileExistsError if that version exists; return
                                {"model": model_path, "card": card_path}
    load_model(folder, name, version)  -> (model, card)
    check_compatible(card, columns)    -> True, or ValueError for missing, extra or reordered columns
    predict_safely(folder, name, version, df) -> load, check the columns, then predict
"""

SOLUTION = '''import datetime
import json
import os

import joblib
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def train_model(X, y):
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X, y)


def save_model(model, folder, name, version, features, metrics):
    base = os.path.join(folder, f"{name}-{version}")
    model_path, card_path = base + ".joblib", base + ".json"
    if os.path.exists(model_path):
        raise FileExistsError(f"{name} version {version} already exists: bump the version")
    joblib.dump(model, model_path)
    card = {"name": name, "version": version,
            "created": datetime.datetime.now().isoformat(timespec="seconds"),
            "features": list(features), "metrics": metrics,
            "sklearn_version": sklearn.__version__}
    with open(card_path, "w") as f:
        json.dump(card, f, indent=2)
    return {"model": model_path, "card": card_path}


def load_model(folder, name, version):
    base = os.path.join(folder, f"{name}-{version}")
    model = joblib.load(base + ".joblib")
    with open(base + ".json") as f:
        card = json.load(f)
    return model, card


def check_compatible(card, columns):
    expected, got = card["features"], list(columns)
    if got == expected:
        return True
    missing = [c for c in expected if c not in got]
    extra = [c for c in got if c not in expected]
    if missing or extra:
        raise ValueError(f"feature mismatch: missing {missing}, unexpected {extra}")
    raise ValueError(f"features are in the wrong order: expected {expected}")


def predict_safely(folder, name, version, df):
    model, card = load_model(folder, name, version)
    check_compatible(card, df.columns)
    return model.predict(df)
'''


def check(m, t):
    import json
    import os
    import tempfile
    import pandas as pd
    import sklearn
    from sklearn.datasets import load_breast_cancer

    data = load_breast_cancer(as_frame=True)
    X = data.data.iloc[:, :6]
    y = 1 - data.target
    features = list(X.columns)

    model = t.has(m, "train_model")(X, y)
    t.ok("train_model must return a fitted model", hasattr(model, "predict"), "")
    before = model.predict(X)

    with tempfile.TemporaryDirectory() as d:
        paths = t.has(m, "save_model")(model, d, "screening", "1.0.0", features, {"accuracy": 0.9})
        t.ok("save_model must return {'model': ..., 'card': ...}",
             isinstance(paths, dict) and sorted(paths) == ["card", "model"], "")
        t.ok("save_model writes the model file", os.path.exists(paths["model"]), "joblib.dump(model, path)")
        t.ok("the model file is named <name>-<version>", os.path.basename(paths["model"]).startswith("screening-1.0.0"),
             'f"{name}-{version}.joblib"')
        t.ok("save_model writes the card", os.path.exists(paths["card"]), "json.dump(card, f, indent=2)")
        with open(paths["card"]) as f:
            card = json.load(f)
        for key in ("name", "version", "created", "features", "metrics", "sklearn_version"):
            t.ok(f"the card needs '{key}'", key in card, "")
        t.eq("card features", card["features"], features, "The exact column list, in order.")
        t.eq("card sklearn_version", card["sklearn_version"], sklearn.__version__,
             "Record the library version: reloading with a very different one is a known source of bugs.")
        t.eq("card metrics", card["metrics"], {"accuracy": 0.9}, "")

        t.raises("saving the same version twice", lambda: m.save_model(model, d, "screening", "1.0.0", features, {}),
                 FileExistsError, "A version must always mean the same model. Bump the version instead.")
        m.save_model(model, d, "screening", "1.1.0", features, {})

        res = t.has(m, "load_model")(d, "screening", "1.0.0")
        t.ok("load_model must return (model, card)", isinstance(res, tuple) and len(res) == 2, "")
        loaded, loaded_card = res
        t.eq("the loaded model predicts exactly like the original", loaded.predict(X).tolist(), before.tolist(),
             "joblib.load the same file you dumped.")
        t.eq("load_model returns the card", loaded_card["version"], "1.0.0", "")

        cc = t.has(m, "check_compatible")
        t.eq("check_compatible with the right columns", cc(card, features), True, "")
        t.raises("check_compatible with a missing column", lambda: cc(card, features[:-1]), ValueError,
                 "Refuse inputs that are missing a feature.")
        t.raises("check_compatible with an extra column", lambda: cc(card, features + ["patient_id"]), ValueError,
                 "Refuse unexpected features (a classic way for leaks to sneak in).")
        t.raises("check_compatible with the columns reordered", lambda: cc(card, features[::-1]), ValueError,
                 "Same names, different order is STILL a mismatch.")

        ps = t.has(m, "predict_safely")
        t.eq("predict_safely", list(ps(d, "screening", "1.0.0", X.iloc[:5])), before[:5].tolist(), "")
        t.raises("predict_safely refuses a reordered table",
                 lambda: ps(d, "screening", "1.0.0", X[features[::-1]].iloc[:5]), ValueError,
                 "Check the columns against the card BEFORE predicting.")
