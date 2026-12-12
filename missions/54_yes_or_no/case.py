META = {
    "title": "Yes or No: Classification",
    "chapter": 12,
    "kind": "case",
    "needs": ["numpy", "sklearn"],
    "concepts": ["classification", "LogisticRegression", "Pipeline", "StandardScaler",
                 "confusion matrix", "precision", "recall", "F1", "threshold"],
    "story": (
        "A hospital screening programme gives each patient 30 measurements from a scan. The "
        "question is yes or no: malignant or not? A model will help doctors decide who needs "
        "a follow-up. Here 'accuracy' is not enough. A missed cancer and a false alarm are "
        "very different mistakes, so you need to count each kind separately."
    ),
    "predict": {
        "code": "# 100 patients, 10 truly malignant.\n# A lazy model says 'not malignant' for EVERYONE.\n# What is its accuracy, as a percentage?",
        "answer": "90",
        "explain": (
            "It is right about the 90 healthy patients and wrong about all 10 cancers: 90% "
            "accuracy, and it catches ZERO cancers. Its recall is 0%. Accuracy hides which "
            "mistakes you make. Precision and recall separate them."
        ),
    },
    "hints": [
        "load_data: X, y = load_breast_cancer(return_X_y=True); in this dataset 1 means BENIGN, "
        "so return X, 1 - y so that 1 means malignant, the thing we are looking for. "
        "train_classifier: Pipeline([(\"scale\", StandardScaler()), (\"model\", "
        "LogisticRegression(max_iter=1000))]).fit(X_train, y_train).",
        "confusion: tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel(). Metrics: "
        "accuracy_score, precision_score, recall_score and f1_score. predict_with_threshold: "
        "(model.predict_proba(X)[:, 1] >= threshold).astype(int).",
    ],
    "variants": [
        {"id": "make_pipeline", "label": "Build the pipeline with make_pipeline(...)",
         "require": ["make_pipeline("], "bonus": 10,
         "hint": "make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)) names the steps "
                 "for you. Same model, less typing.",
         "example": '''
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def load_data():
    X, y = load_breast_cancer(return_X_y=True)
    return X, 1 - y


def train_classifier(X_train, y_train):
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_train, y_train)


def confusion(y_true, y_pred):
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    return {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)}


def classification_metrics(y_true, y_pred):
    return {"accuracy": float(accuracy_score(y_true, y_pred)),
            "precision": float(precision_score(y_true, y_pred)),
            "recall": float(recall_score(y_true, y_pred)),
            "f1": float(f1_score(y_true, y_pred))}


def predict_with_threshold(model, X, threshold):
    return (model.predict_proba(X)[:, 1] >= threshold).astype(int)
'''},
        {"id": "manual_metrics", "label": "Compute accuracy, precision, recall and F1 from the four counts yourself",
         "forbid": ["accuracy_score", "precision_score", "recall_score", "f1_score"], "bonus": 15,
         "hint": "precision = tp / (tp + fp); recall = tp / (tp + fn); "
                 "f1 = 2 * precision * recall / (precision + recall). Build them on your confusion().",
         "example": '''
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def load_data():
    X, y = load_breast_cancer(return_X_y=True)
    return X, 1 - y


def train_classifier(X_train, y_train):
    pipe = Pipeline([("scale", StandardScaler()), ("model", LogisticRegression(max_iter=1000))])
    return pipe.fit(X_train, y_train)


def confusion(y_true, y_pred):
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    return {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)}


def classification_metrics(y_true, y_pred):
    c = confusion(y_true, y_pred)
    total = c["tn"] + c["fp"] + c["fn"] + c["tp"]
    precision = c["tp"] / (c["tp"] + c["fp"]) if c["tp"] + c["fp"] else 0.0
    recall = c["tp"] / (c["tp"] + c["fn"]) if c["tp"] + c["fn"] else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"accuracy": (c["tp"] + c["tn"]) / total, "precision": precision,
            "recall": recall, "f1": f1}


def predict_with_threshold(model, X, threshold):
    return (model.predict_proba(X)[:, 1] >= threshold).astype(int)
'''},
    ],
    "review": [
        {"q": "What do precision and recall measure?",
         "a": "Precision: of everything flagged positive, how much really was. Recall: of everything really positive, how much was caught."},
        {"q": "Why put the scaler INSIDE a Pipeline?",
         "a": "So it is fitted on the training data only and applied identically to new data. Scaling outside a pipeline easily leaks test information."},
        {"q": "What does raising the decision threshold do?",
         "a": "Fewer positives are predicted: precision usually rises and recall falls. Choose it based on which mistake costs more."},
        {"q": "What are the four cells of a confusion matrix?",
         "a": "True negatives, false positives (false alarms), false negatives (misses) and true positives."},
    ],
}

LESSON = """
LESSON 54 - Yes or no: classification
=====================================

Regression predicts a NUMBER. Classification predicts a CATEGORY: malignant or
not, fraud or not, will this customer leave or not.

First: what does 1 mean?
------------------------
In scikit-learn's breast-cancer dataset, 1 means BENIGN. In medicine the
"positive" you are hunting for is malignant. So flip it:

    X, y = load_breast_cancer(return_X_y=True)
    y = 1 - y                       now 1 = malignant

Always check what the labels mean before you trust any metric. It is a classic
and expensive bug.

A pipeline: scale, then model
-----------------------------
    from sklearn.pipeline import Pipeline
    model = Pipeline([
        ("scale", StandardScaler()),                       each feature -> mean 0, std 1
        ("model", LogisticRegression(max_iter=1000)),
    ]).fit(X_train, y_train)

Logistic regression is the classification cousin of the straight line: it
outputs a PROBABILITY between 0 and 1. Its features need to be on similar
scales, hence the scaler. Putting the scaler INSIDE the pipeline guarantees it
learns its averages from the training data only. (Case 56 shows what goes wrong otherwise.)

The confusion matrix: count every kind of mistake
-------------------------------------------------
                         predicted NO     predicted YES
    actually NO          TN (correct)     FP (false alarm)
    actually YES         FN (MISSED!)     TP (caught)

    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()

The metrics, in plain words
---------------------------
    accuracy   (TP + TN) / all        how often it is right overall
    precision  TP / (TP + FP)         when it says YES, how often it is right
    recall     TP / (TP + FN)         of all real YESes, how many it catches
    F1         2PR / (P + R)          one number balancing the two

A cancer screen wants HIGH RECALL: missing a cancer is far worse than an extra
scan. A spam filter wants HIGH PRECISION: binning a real email is worse than
letting one spam through. The same model can serve either, by moving its threshold.

The threshold
-------------
    model.predict(X)                       uses a probability cut-off of 0.5
    model.predict_proba(X)[:, 1]           the probability of class 1, for every row
    (probabilities >= 0.3).astype(int)     a cautious screen: flag more patients

Lower threshold: more YES predictions, recall up, precision down. Higher
threshold: the reverse. Choosing it is a business decision, not a statistical one.

YOUR CASE
---------
    load_data()                       -> (X, y) with y = 1 for MALIGNANT
    train_classifier(X_train, y_train)-> a fitted Pipeline: StandardScaler, then
                                         LogisticRegression(max_iter=1000)
    confusion(y_true, y_pred)         -> {"tn", "fp", "fn", "tp"} as ints
    classification_metrics(y_true, y_pred) -> {"accuracy", "precision", "recall", "f1"}
    predict_with_threshold(model, X, threshold) -> 0/1 predictions using that cut-off
"""

SOLUTION = '''import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def load_data():
    X, y = load_breast_cancer(return_X_y=True)
    return X, 1 - y


def train_classifier(X_train, y_train):
    pipe = Pipeline([("scale", StandardScaler()), ("model", LogisticRegression(max_iter=1000))])
    return pipe.fit(X_train, y_train)


def confusion(y_true, y_pred):
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    return {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)}


def classification_metrics(y_true, y_pred):
    return {"accuracy": float(accuracy_score(y_true, y_pred)),
            "precision": float(precision_score(y_true, y_pred)),
            "recall": float(recall_score(y_true, y_pred)),
            "f1": float(f1_score(y_true, y_pred))}


def predict_with_threshold(model, X, threshold):
    return (model.predict_proba(X)[:, 1] >= threshold).astype(int)
'''


def check(m, t):
    import numpy as np
    from sklearn.datasets import load_breast_cancer
    from sklearn.linear_model import LogisticRegression
    from sklearn import metrics
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler

    data = t.has(m, "load_data")()
    t.ok("load_data must return (X, y)", isinstance(data, tuple) and len(data) == 2, "")
    X, y = data
    t.eq("load_data shape", tuple(np.shape(X)), (569, 30), "load_breast_cancer(return_X_y=True)")
    t.eq("load_data: 1 must mean MALIGNANT", int(np.sum(y)), 212,
         "There are 212 malignant cases. In the raw data 1 means benign: return 1 - y.")

    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    model = t.has(m, "train_classifier")(Xtr, ytr)
    t.ok("train_classifier must return a fitted model", hasattr(model, "predict_proba"), "Return pipe.fit(...)")
    t.ok("train_classifier should be a Pipeline that scales first",
         hasattr(model, "steps") and isinstance(model.steps[0][1], StandardScaler),
         "Pipeline([(\"scale\", StandardScaler()), (\"model\", LogisticRegression(max_iter=1000))])")
    ref = Pipeline([("s", StandardScaler()), ("m", LogisticRegression(max_iter=1000))]).fit(Xtr, ytr)
    pred = model.predict(Xte)
    t.eq("train_classifier predictions", pred.tolist(), ref.predict(Xte).tolist(),
         "StandardScaler then LogisticRegression(max_iter=1000), fitted on the TRAINING rows.")

    c = t.has(m, "confusion")(yte, pred)
    tn, fp, fn, tp = metrics.confusion_matrix(yte, pred).ravel()
    t.eq("confusion", c, {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
         "tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()")

    s = t.has(m, "classification_metrics")(yte, pred)
    t.ok("classification_metrics keys", isinstance(s, dict) and sorted(s) == ["accuracy", "f1", "precision", "recall"], "")
    t.near("accuracy", s["accuracy"], metrics.accuracy_score(yte, pred))
    t.near("precision", s["precision"], metrics.precision_score(yte, pred), tip="tp / (tp + fp)")
    t.near("recall", s["recall"], metrics.recall_score(yte, pred), tip="tp / (tp + fn)")
    t.near("f1", s["f1"], metrics.f1_score(yte, pred))
    t.ok(f"the model should be accurate (got {s['accuracy']:.3f})", s["accuracy"] > 0.93, "")

    pwt = t.has(m, "predict_with_threshold")
    t.eq("threshold 0.5 matches predict()", pwt(ref, Xte, 0.5).tolist(), ref.predict(Xte).tolist(),
         "(model.predict_proba(X)[:, 1] >= threshold).astype(int)")
    low, high = int(pwt(ref, Xte, 0.2).sum()), int(pwt(ref, Xte, 0.8).sum())
    t.ok(f"a LOWER threshold flags MORE patients (0.2: {low}, 0.8: {high})", low > high,
         "Compare the probability of class 1 with the threshold.")
    rec_low = metrics.recall_score(yte, pwt(ref, Xte, 0.2))
    t.ok("a cautious threshold catches at least as many cancers", rec_low >= metrics.recall_score(yte, pred), "")
