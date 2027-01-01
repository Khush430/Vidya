"""Export real sklearn output for Case 55's Depth Lab.

Uses the case's own data and split:
    make_moons(n_samples=600, noise=0.35, random_state=0)
    train_test_split(test_size=0.3, random_state=0, stratify=y)
    DecisionTreeClassifier(max_depth=d, random_state=0)  for DEPTHS
    RandomForestClassifier(n_estimators=200, random_state=0)

Everything the UI shows is measured here, never invented.
"""
import json

import numpy as np
from sklearn.datasets import load_breast_cancer, make_moons
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

DEPTHS = [1, 2, 3, 4, 6, 8, None]
RES = 64  # boundary grid resolution

X, y = make_moons(n_samples=600, noise=0.35, random_state=0)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, random_state=0, stratify=y)

pad = 0.35
x0, x1 = X[:, 0].min() - pad, X[:, 0].max() + pad
y0, y1 = X[:, 1].min() - pad, X[:, 1].max() + pad
gx, gy = np.meshgrid(np.linspace(x0, x1, RES), np.linspace(y0, y1, RES))
grid = np.column_stack([gx.ravel(), gy.ravel()])


def boundary(model):
    """Row-major '0'/'1' string, RES*RES, top row = high y (screen order)."""
    p = model.predict(grid).astype(int).reshape(RES, RES)
    return "".join("".join(str(v) for v in row) for row in p[::-1])


def pct(v):
    return round(float(v) * 100, 1)


models = []
for d in DEPTHS:
    m = DecisionTreeClassifier(max_depth=d, random_state=0).fit(Xtr, ytr)
    models.append({
        "depth": d,
        "label": "none" if d is None else str(d),
        "leaves": int(m.get_n_leaves()),
        "trainAcc": pct(m.score(Xtr, ytr)),
        "testAcc": pct(m.score(Xte, yte)),
        "grid": boundary(m),
    })

forest = RandomForestClassifier(n_estimators=200, random_state=0).fit(Xtr, ytr)
forest_out = {
    "trainAcc": pct(forest.score(Xtr, ytr)),
    "testAcc": pct(forest.score(Xte, yte)),
    "grid": boundary(forest),
}

# A depth-1 "stump" and the best depth, for the compare stage.
best = max(models, key=lambda m: m["testAcc"])

# Feature importance story (the mission's top_features, on breast cancer).
bc = load_breast_cancer()
rf = RandomForestClassifier(n_estimators=100, random_state=0).fit(bc.data, bc.target)
order = np.argsort(rf.feature_importances_)[::-1]
top = [{"name": str(bc.feature_names[i]), "importance": round(float(rf.feature_importances_[i]), 4)}
       for i in order[:5]]

out = {
    "res": RES,
    "bounds": {"x0": round(float(x0), 3), "x1": round(float(x1), 3),
               "y0": round(float(y0), 3), "y1": round(float(y1), 3)},
    "train": [[round(float(a), 3), round(float(b), 3), int(c)] for (a, b), c in zip(Xtr, ytr)],
    "test": [[round(float(a), 3), round(float(b), 3), int(c)] for (a, b), c in zip(Xte, yte)],
    "models": models,
    "forest": forest_out,
    "bestDepth": best["label"],
    "topFeatures": top,
}

path = "frontend/src/components/game/data/case55.json"  # run from the repo root
with open(path, "w") as f:
    json.dump(out, f, separators=(",", ":"))

print("wrote", path)
print("depth  leaves   train    test")
for m in models:
    print(f'{m["label"]:>5}  {m["leaves"]:>6}  {m["trainAcc"]:>6}  {m["testAcc"]:>6}')
print(f'forest      -  {forest_out["trainAcc"]:>6}  {forest_out["testAcc"]:>6}')
print("best depth by test acc:", best["label"])
print("top features:", [t["name"] for t in top[:3]])
