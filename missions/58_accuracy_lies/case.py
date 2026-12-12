META = {
    "title": "When Accuracy Lies",
    "chapter": 12,
    "kind": "case",
    "needs": ["numpy", "sklearn"],
    "concepts": ["imbalanced data", "class_weight", "recall", "ROC AUC", "decision threshold",
                 "cost-sensitive decisions"],
    "story": (
        "Fraud is rare: 4 card payments in every 100. A model that says 'not fraud' to "
        "everything is 96% accurate and catches nobody. The bank does not care about "
        "accuracy. A missed fraud costs £500; a wrongly blocked card costs £20 in customer "
        "service. Build the model the BANK needs, and pick the threshold that costs the least."
    ),
    "predict": {
        "code": "# A model ranks a random fraud ABOVE a random genuine payment\n# 85% of the time. What is its ROC AUC? (as a decimal)",
        "answer": "0.85",
        "explain": (
            "That is exactly what ROC AUC means: the probability that the model scores a random "
            "positive higher than a random negative. 0.5 is guessing, 1.0 is perfect ranking. It "
            "measures how well the model ORDERS cases, whatever threshold you choose later, which "
            "is why it stays honest when the classes are imbalanced."
        ),
    },
    "hints": [
        "majority_accuracy: share of the most common class: max(mean(y), 1 - mean(y)). fit_plain: "
        "make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(...). fit_balanced: "
        "the same with LogisticRegression(max_iter=1000, class_weight=\"balanced\"). recall_at: "
        "recall_score(y, (model.predict_proba(X)[:, 1] >= threshold).astype(int)).",
        "auc: roc_auc_score(y, model.predict_proba(X)[:, 1]): pass the PROBABILITIES, not 0/1 "
        "predictions. cheapest_threshold: for each threshold, predict, count fp (predicted 1, truly 0) "
        "and fn (predicted 0, truly 1), cost = cost_fp * fp + cost_fn * fn; keep the cheapest "
        "(the first one on a tie).",
    ],
    "variants": [
        {"id": "manual_weights", "label": "Compute the class weights yourself and pass a dict",
         "require": ["class_weight={"], "bonus": 10,
         "hint": "'balanced' means weight = n_rows / (2 * n_rows_in_that_class). Work out both "
                 "numbers and pass class_weight={0: w0, 1: w1}: the rare class counts for more.",
         "example": '''
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import recall_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def majority_accuracy(y):
    share = float(np.mean(y))
    return max(share, 1 - share)


def fit_plain(X_train, y_train):
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_train, y_train)


def fit_balanced(X_train, y_train):
    y = np.asarray(y_train)
    n, n1 = len(y), int(y.sum())
    n0 = n - n1
    weights = {0: n / (2 * n0), 1: n / (2 * n1)}
    model = LogisticRegression(max_iter=1000, class_weight={0: weights[0], 1: weights[1]})
    return make_pipeline(StandardScaler(), model).fit(X_train, y_train)


def recall_at(model, X, y, threshold=0.5):
    return float(recall_score(y, (model.predict_proba(X)[:, 1] >= threshold).astype(int)))


def auc(model, X, y):
    return float(roc_auc_score(y, model.predict_proba(X)[:, 1]))


def cheapest_threshold(model, X, y, cost_fp, cost_fn, thresholds):
    probs = model.predict_proba(X)[:, 1]
    y = np.asarray(y)
    best, best_cost = None, None
    for th in thresholds:
        pred = probs >= th
        cost = cost_fp * int((pred & (y == 0)).sum()) + cost_fn * int((~pred & (y == 1)).sum())
        if best_cost is None or cost < best_cost:
            best, best_cost = th, cost
    return best
'''},
        {"id": "vectorised_costs", "label": "Score every threshold at once with broadcasting, no loop",
         "require": ["argmin("], "forbid": ["for "], "bonus": 15,
         "hint": "preds = probs[None, :] >= th[:, None] makes one row per threshold. Count fp and fn "
                 "per row with .sum(axis=1), then np.argmin(costs) picks the first cheapest.",
         "example": '''
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import recall_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def majority_accuracy(y):
    share = float(np.mean(y))
    return max(share, 1 - share)


def fit_plain(X_train, y_train):
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_train, y_train)


def fit_balanced(X_train, y_train):
    model = LogisticRegression(max_iter=1000, class_weight="balanced")
    return make_pipeline(StandardScaler(), model).fit(X_train, y_train)


def recall_at(model, X, y, threshold=0.5):
    return float(recall_score(y, (model.predict_proba(X)[:, 1] >= threshold).astype(int)))


def auc(model, X, y):
    return float(roc_auc_score(y, model.predict_proba(X)[:, 1]))


def cheapest_threshold(model, X, y, cost_fp, cost_fn, thresholds):
    probs = model.predict_proba(X)[:, 1]
    y = np.asarray(y)
    th = np.asarray(thresholds, dtype=float)
    preds = probs[None, :] >= th[:, None]
    fp = (preds & (y == 0)[None, :]).sum(axis=1)
    fn = (~preds & (y == 1)[None, :]).sum(axis=1)
    return float(th[np.argmin(cost_fp * fp + cost_fn * fn)])
'''},
    ],
    "review": [
        {"q": "Why is accuracy misleading on imbalanced data?",
         "a": "Always predicting the common class scores highly while catching none of the rare cases you care about."},
        {"q": "What does class_weight='balanced' do?",
         "a": "Makes mistakes on the rare class count for more during training, so the model stops ignoring it."},
        {"q": "What does ROC AUC measure?",
         "a": "The probability that the model ranks a random positive above a random negative: ranking quality, independent of any threshold. 0.5 is random guessing."},
        {"q": "How should you choose a classification threshold?",
         "a": "From the real costs of each mistake: try many thresholds and pick the one with the lowest total cost (cost_fp x FP + cost_fn x FN)."},
    ],
}

LESSON = """
LESSON 58 - When accuracy lies
==============================

The trap
--------
Fraud is 4% of payments. The model "always say no" is 96% ACCURATE and catches
zero fraud. On imbalanced data accuracy rewards ignoring the thing you are
looking for. Step one, always:

    baseline = max(share of 1s, share of 0s)          what "always guess the majority" scores

Any model must be judged against THAT, using metrics about the rare class.

Making the model care: class weights
------------------------------------
By default every training mistake costs the same, so the model can lower its
total error by mostly ignoring the rare class. Tell it otherwise:

    LogisticRegression(max_iter=1000, class_weight="balanced")

"balanced" weights each class by n_rows / (2 * rows_in_that_class), so every
fraud now counts about 12 times as much as a normal payment. Recall on fraud
jumps. Accuracy may fall a little, and that is FINE: it was never the goal.

Ranking quality: ROC AUC
------------------------
    roc_auc_score(y, model.predict_proba(X)[:, 1])     PROBABILITIES, not 0/1 predictions

The AUC is the probability that the model scores a random fraud higher than a
random genuine payment. 0.5 is a coin flip; 1.0 is perfect. It ignores the
threshold entirely and only asks "are the frauds ranked near the top?", which is
why it stays honest under imbalance.

Choosing the threshold with MONEY
---------------------------------
The model gives probabilities. WHERE to draw the line between "block" and
"allow" is a business decision:

    a missed fraud (false negative)   costs £500
    a blocked genuine card (false positive)  costs £20

    for each candidate threshold:
        cost = 20 * FP + 500 * FN
    pick the cheapest

When misses cost 25 times more than false alarms, the best threshold is far
below 0.5: block more, apologise more, lose much less. Swap the costs (say a
spam filter, where a lost real email is the expensive mistake) and the best
threshold moves the other way. Same model, different business, different line.

YOUR CASE
---------
    majority_accuracy(y)           -> the accuracy of always predicting the most common class
    fit_plain(X_train, y_train)    -> scaler + LogisticRegression(max_iter=1000), fitted
    fit_balanced(X_train, y_train) -> the same with class_weight="balanced", fitted
    recall_at(model, X, y, threshold=0.5) -> recall of class 1 at that threshold
    auc(model, X, y)               -> ROC AUC from the predicted probabilities
    cheapest_threshold(model, X, y, cost_fp, cost_fn, thresholds)
                                   -> the threshold with the lowest total cost (the first on a tie)
"""

SOLUTION = '''import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import recall_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def majority_accuracy(y):
    share = float(np.mean(y))
    return max(share, 1 - share)


def fit_plain(X_train, y_train):
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_train, y_train)


def fit_balanced(X_train, y_train):
    model = LogisticRegression(max_iter=1000, class_weight="balanced")
    return make_pipeline(StandardScaler(), model).fit(X_train, y_train)


def recall_at(model, X, y, threshold=0.5):
    return float(recall_score(y, (model.predict_proba(X)[:, 1] >= threshold).astype(int)))


def auc(model, X, y):
    return float(roc_auc_score(y, model.predict_proba(X)[:, 1]))


def cheapest_threshold(model, X, y, cost_fp, cost_fn, thresholds):
    probs = model.predict_proba(X)[:, 1]
    y = np.asarray(y)
    best, best_cost = None, None
    for th in thresholds:
        pred = probs >= th
        cost = cost_fp * int((pred & (y == 0)).sum()) + cost_fn * int((~pred & (y == 1)).sum())
        if best_cost is None or cost < best_cost:
            best, best_cost = th, cost
    return best
'''

THRESHOLDS = [round(0.05 * i, 2) for i in range(1, 20)]


def check(m, t):
    import numpy as np
    from sklearn.datasets import make_classification
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import recall_score, roc_auc_score
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    X, y = make_classification(n_samples=5000, n_features=10, n_informative=5, weights=[0.96, 0.04],
                               flip_y=0.01, class_sep=1.0, random_state=3)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, random_state=0, stratify=y)

    maj = t.has(m, "majority_accuracy")(yte)
    t.near("majority_accuracy", maj, max(yte.mean(), 1 - yte.mean()),
           tip="The share of the most common class: what 'always say no' scores.")
    t.near("majority_accuracy works either way round", m.majority_accuracy([1, 1, 1, 0]), 0.75)

    plain = t.has(m, "fit_plain")(Xtr, ytr)
    balanced = t.has(m, "fit_balanced")(Xtr, ytr)
    ref_plain = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr)
    ref_bal = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced")).fit(Xtr, ytr)
    t.eq("fit_plain predictions", plain.predict(Xte).tolist(), ref_plain.predict(Xte).tolist(),
         "StandardScaler then LogisticRegression(max_iter=1000).")
    t.eq("fit_balanced predictions", balanced.predict(Xte).tolist(), ref_bal.predict(Xte).tolist(),
         'The same, with class_weight="balanced".')

    rec = t.has(m, "recall_at")
    r_plain, r_bal = rec(plain, Xte, yte), rec(balanced, Xte, yte)
    t.near("recall_at, plain model", r_plain, recall_score(yte, ref_plain.predict(Xte)))
    t.ok(f"balancing must catch MORE fraud (plain {r_plain:.2f}, balanced {r_bal:.2f})",
         r_bal > r_plain + 0.2, 'class_weight="balanced" makes each fraud count for more.')
    t.near("recall_at a custom threshold", rec(ref_plain, Xte, yte, 0.2),
           recall_score(yte, (ref_plain.predict_proba(Xte)[:, 1] >= 0.2).astype(int)),
           tip="Compare predict_proba(X)[:, 1] with the threshold.")

    a = t.has(m, "auc")(ref_plain, Xte, yte)
    t.near("auc", a, roc_auc_score(yte, ref_plain.predict_proba(Xte)[:, 1]),
           tip="Pass PROBABILITIES to roc_auc_score, not 0/1 predictions.")
    t.ok(f"the model ranks fraud well (AUC {a:.3f})", a > 0.8, "")

    cheap = t.has(m, "cheapest_threshold")
    probs = ref_plain.predict_proba(Xte)[:, 1]

    def cost(th, cfp, cfn):
        pred = probs >= th
        return cfp * int((pred & (yte == 0)).sum()) + cfn * int((~pred & (yte == 1)).sum())

    best = cheap(ref_plain, Xte, yte, 20, 500, THRESHOLDS)
    want = min(THRESHOLDS, key=lambda th: cost(th, 20, 500))
    t.near("cheapest_threshold for fraud costs", best, want,
           tip="Total cost = cost_fp * FP + cost_fn * FN; keep the lowest (first on a tie).")
    t.ok(f"expensive misses push the threshold DOWN (chose {best})", best < 0.5,
         "When a miss costs 25x a false alarm, block more.")
    flipped = cheap(ref_plain, Xte, yte, 500, 20, THRESHOLDS)
    t.ok(f"expensive false alarms push it UP (chose {flipped})", flipped > best, "Same model, different business.")
