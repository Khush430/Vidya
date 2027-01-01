"""Export real sklearn output for Case 56's Leak Lab.

Uses the case's own noise dataset and CV, exactly as its hidden tests do:
    rng = np.random.default_rng(0)
    noise_X = rng.normal(size=(60, 2000))      # pure noise
    noise_y = rng.integers(0, 2, 60)           # random labels
    cv = KFold(n_splits=5, shuffle=True, random_state=0)

    leaky  = SelectKBest(f_classif, k=20) fitted on ALL rows, then cross_val_score
    honest = make_pipeline(SelectKBest(k=20), LogisticRegression) cross_val_score

There is nothing to predict, so the only honest answer is chance (50%).
Everything the UI shows is measured here, never invented.

Run from the repo root:  python tools/export_case56_lab.py
"""
import json
import warnings

import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline

warnings.simplefilter("ignore")

rng = np.random.default_rng(0)
X = rng.normal(size=(60, 2000))
y = rng.integers(0, 2, 60)
cv = KFold(n_splits=5, shuffle=True, random_state=0)
K = 20


def lr():
    return LogisticRegression(max_iter=1000)


def leaky_folds(cols):
    """The consultant: pick the best K columns using every row, THEN cross-validate."""
    sub = X[:, :cols]
    k = min(K, cols)
    chosen = SelectKBest(f_classif, k=k).fit(sub, y)
    Xsel = chosen.transform(sub)
    return cross_val_score(lr(), Xsel, y, cv=cv), chosen.get_support(indices=True)


def honest_folds(cols):
    """Selection happens inside each fold, so the held-out rows stay unseen."""
    sub = X[:, :cols]
    k = min(K, cols)
    pipe = make_pipeline(SelectKBest(f_classif, k=k), lr())
    return cross_val_score(pipe, sub, y, cv=cv)


COLS = [25, 50, 100, 250, 500, 1000, 2000]
curve = []
for c in COLS:
    lf, _ = leaky_folds(c)
    hf = honest_folds(c)
    curve.append({
        "cols": c,
        "leaky": round(float(lf.mean()) * 100, 1),
        "honest": round(float(hf.mean()) * 100, 1),
    })

leak_scores, selected = leaky_folds(2000)
honest_scores = honest_folds(2000)

# How unstable a single split is on this same noise (the predict round's point).
split_scores = []
for seed in range(8):
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=seed, stratify=y)
    sel = SelectKBest(f_classif, k=K).fit(Xtr, ytr)
    m = lr().fit(sel.transform(Xtr), ytr)
    split_scores.append(round(float(m.score(sel.transform(Xte), yte)) * 100, 1))

out = {
    "rows": int(X.shape[0]),
    "cols": int(X.shape[1]),
    "k": K,
    "curve": curve,
    "leaky": {
        "mean": round(float(leak_scores.mean()) * 100, 1),
        "std": round(float(leak_scores.std()) * 100, 1),
        "folds": [round(float(s) * 100, 1) for s in leak_scores],
    },
    "honest": {
        "mean": round(float(honest_scores.mean()) * 100, 1),
        "std": round(float(honest_scores.std()) * 100, 1),
        "folds": [round(float(s) * 100, 1) for s in honest_scores],
    },
    "selectedColumns": [int(i) for i in selected],
    "singleSplit": {
        "scores": split_scores,
        "min": min(split_scores),
        "max": max(split_scores),
    },
}

path = "frontend/src/components/game/data/case56.json"
with open(path, "w") as f:
    json.dump(out, f, separators=(",", ":"))

print("wrote", path)
print(f'leaky  : {out["leaky"]["mean"]}%  folds {out["leaky"]["folds"]}')
print(f'honest : {out["honest"]["mean"]}%  folds {out["honest"]["folds"]}')
print(f'single split across 8 seeds: {split_scores}  (min {out["singleSplit"]["min"]}, max {out["singleSplit"]["max"]})')
print("columns searched -> leaky / honest")
for row in curve:
    print(f'  {row["cols"]:>5}  {row["leaky"]:>6} / {row["honest"]:>5}')
