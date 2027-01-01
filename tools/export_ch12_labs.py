"""Measure the real numbers behind the Play-mode stages for cases 57, 58 and 59.

Each case is measured on its OWN data generator and its OWN split, imported
straight from missions/*/case.py, so the figures shown in Play mode are the same
ones the hidden tests score. Nothing here is estimated.

Writes frontend/src/components/game/data/case58.json (the Cost Lab curve) and
prints the figures used in caseGames.ts for 57 and 59.

Run from the repo root:  python tools/export_ch12_labs.py
"""
import importlib.util
import json
import warnings

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import mean_absolute_error, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

warnings.simplefilter("ignore")


def load(mission):
    spec = importlib.util.spec_from_file_location("c", f"missions/{mission}/case.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ═══════════════════════════════════════════════════ 57: features & pipelines
print("=" * 70)
print("CASE 57 — Features and Pipelines")
c57 = load("57_features_pipelines")
df = c57.customers()
NUM = ["age", "visits", "basket"]
CAT = ["region", "membership"]
X, y = df.drop(columns="churned"), df["churned"]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)


def acc(model, Xa, ya):
    return round(float(model.score(Xa, ya)) * 100, 1)


# (a) label-encode the words as integers — invents an order that isn't there
lab_tr, lab_te = Xtr.copy(), Xte.copy()
codes = {c: {v: i for i, v in enumerate(sorted(X[c].unique()))} for c in CAT}
for c in CAT:
    lab_tr[c] = lab_tr[c].map(codes[c])
    lab_te[c] = lab_te[c].map(codes[c])
m_label = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(lab_tr, ytr)
a_label = acc(m_label, lab_te, yte)

# (b) one-hot fitted separately on train and on test — columns stop lining up
oh_tr = pd.get_dummies(Xtr, columns=CAT)
oh_te = pd.get_dummies(Xte, columns=CAT)
separate_ok = list(oh_tr.columns) == list(oh_te.columns)
m_sep = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(oh_tr, ytr)
try:
    a_sep = acc(m_sep, oh_te, yte)
    sep_err = None
except Exception as e:
    a_sep, sep_err = None, type(e).__name__

# (c) the pipeline, the way the mission builds it
prep = ColumnTransformer([
    ("num", StandardScaler(), NUM),
    ("cat", OneHotEncoder(handle_unknown="ignore"), CAT),
])
m_pipe = Pipeline([("prep", prep), ("model", LogisticRegression(max_iter=1000))]).fit(Xtr, ytr)
a_pipe = acc(m_pipe, Xte, yte)

# the unseen-category test: a customer from a region the model never saw
unseen = Xte.iloc[[0]].copy()
unseen["region"] = "mars"
results = {}
for name, fn in [
    ("label", lambda: m_label.predict(unseen.assign(**{c: unseen[c].map(codes[c]) for c in CAT}))),
    ("separate", lambda: m_sep.predict(pd.get_dummies(unseen, columns=CAT))),
    ("pipeline", lambda: m_pipe.predict(unseen)),
]:
    try:
        fn()
        results[name] = "survives"
    except Exception as e:
        results[name] = type(e).__name__

print(f"  label-encoded ints   acc {a_label}%   unseen region -> {results['label']}")
print(f"  one-hot separately   acc {a_sep}  (train/test cols match: {separate_ok}, err {sep_err})"
      f"   unseen region -> {results['separate']}")
print(f"  ColumnTransformer    acc {a_pipe}%   unseen region -> {results['pipeline']}")
print(f"  train cols {len(oh_tr.columns)} vs test cols {len(oh_te.columns)}")


# ═══════════════════════════════════════════════════════ 58: accuracy lies
print("=" * 70)
print("CASE 58 — When Accuracy Lies")
X8, y8 = make_classification(n_samples=5000, n_features=10, n_informative=5,
                             weights=[0.96, 0.04], flip_y=0.01, class_sep=1.0, random_state=3)
Xtr8, Xte8, ytr8, yte8 = train_test_split(X8, y8, test_size=0.3, random_state=0, stratify=y8)
MISS, BLOCK = 500, 20  # £ per missed fraud, £ per wrongly blocked card

plain = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr8, ytr8)
bal = make_pipeline(StandardScaler(),
                    LogisticRegression(max_iter=1000, class_weight="balanced")).fit(Xtr8, ytr8)


def costs(model, thr):
    p = (model.predict_proba(Xte8)[:, 1] >= thr).astype(int)
    fn = int(((p == 0) & (yte8 == 1)).sum())
    fp = int(((p == 1) & (yte8 == 0)).sum())
    return {
        "cost": fn * MISS + fp * BLOCK,
        "acc": round(float((p == yte8).mean()) * 100, 1),
        "recall": round(float(recall_score(yte8, p)) * 100, 1),
        "fn": fn, "fp": fp,
    }


base_fn = int((yte8 == 1).sum())
base = {"cost": base_fn * MISS, "acc": round(float((yte8 == 0).mean()) * 100, 1),
        "recall": 0.0, "fn": base_fn, "fp": 0}

THRS = [round(t, 2) for t in np.arange(0.05, 0.96, 0.05)]
curve = [{"thr": t, **costs(bal, t)} for t in THRS]
best = min(curve, key=lambda r: r["cost"])

p_plain = costs(plain, 0.5)
b_half = costs(bal, 0.5)
auc_plain = round(float(roc_auc_score(yte8, plain.predict_proba(Xte8)[:, 1])), 3)
auc_bal = round(float(roc_auc_score(yte8, bal.predict_proba(Xte8)[:, 1])), 3)

print(f"  say-no-to-everything  acc {base['acc']}%  recall 0%     cost £{base['cost']:,}")
print(f"  plain @0.50           acc {p_plain['acc']}%  recall {p_plain['recall']}%  "
      f"cost £{p_plain['cost']:,}  (fn {p_plain['fn']}, fp {p_plain['fp']})  auc {auc_plain}")
print(f"  balanced @0.50        acc {b_half['acc']}%  recall {b_half['recall']}%  "
      f"cost £{b_half['cost']:,}  (fn {b_half['fn']}, fp {b_half['fp']})  auc {auc_bal}")
print(f"  balanced @{best['thr']} BEST   acc {best['acc']}%  recall {best['recall']}%  "
      f"cost £{best['cost']:,}  (fn {best['fn']}, fp {best['fp']})")
print(f"  test rows {len(yte8)}, frauds {base_fn}")

with open("frontend/src/components/game/data/case58.json", "w") as f:
    json.dump({
        "missCost": MISS, "blockCost": BLOCK,
        "testRows": int(len(yte8)), "frauds": base_fn,
        "baseline": base, "plainHalf": p_plain, "balancedHalf": b_half,
        "best": best, "curve": curve,
        "aucPlain": auc_plain, "aucBalanced": auc_bal,
    }, f, separators=(",", ":"))
print("  wrote frontend/src/components/game/data/case58.json")


# ═══════════════════════════════════════════════════════ 59: demand forecast
print("=" * 70)
print("CASE 59 — BOSS: The Demand Forecast")
c59 = load("59_boss_demand_forecast")
raw = c59.demand()
d = raw.sort_values(["store", "week"]).copy()
g = d.groupby("store")["demand"]
d["lag_1"], d["lag_2"], d["lag_3"] = g.shift(1), g.shift(2), g.shift(3)
d["rolling_4"] = g.shift(1).rolling(4).mean().reset_index(level=0, drop=True)
d = d.dropna().reset_index(drop=True)

tr = d[d["week"] < 80]
te = d[d["week"] >= 80]
FEATS = ["lag_1", "lag_2", "lag_3", "rolling_4"]

naive_raw = float(mean_absolute_error(te["demand"], te["lag_1"]))
rf = RandomForestRegressor(n_estimators=200, random_state=0).fit(tr[FEATS], tr["demand"])
rf_raw = float(mean_absolute_error(te["demand"], rf.predict(te[FEATS])))
naive, rf_mae = round(naive_raw, 1), round(rf_raw, 1)
# computed from the UNROUNDED errors; rounding first inflates this to 1.2%
improvement = round((naive_raw - rf_raw) / naive_raw * 100, 1)

# shuffling a time series: train on the future to predict the past
rtr, rte = train_test_split(d, test_size=len(te) / len(d), random_state=0)
rf_rand = RandomForestRegressor(n_estimators=200, random_state=0).fit(rtr[FEATS], rtr["demand"])
rand_mae = round(float(mean_absolute_error(rte["demand"], rf_rand.predict(rte[FEATS]))), 1)

# The colleague's "perfect" model, exactly as the case defines the bug: rolling(4)
# WITHOUT shift(1), so the window contains the very week being predicted. A linear
# model then finds the identity demand = 4*rolling - lag_1 - lag_2 - lag_3.
d2 = raw.sort_values(["store", "week"]).copy()
g2 = d2.groupby("store")["demand"]
d2["lag_1"], d2["lag_2"], d2["lag_3"] = g2.shift(1), g2.shift(2), g2.shift(3)
d2["honest_roll"] = g2.shift(1).rolling(4).mean().reset_index(level=0, drop=True)
d2["leak_roll"] = g2.rolling(4).mean().reset_index(level=0, drop=True)
d2 = d2.dropna().reset_index(drop=True)
tr2, te2 = d2[d2["week"] < 80], d2[d2["week"] >= 80]

leak_cols = ["lag_1", "lag_2", "lag_3", "leak_roll"]
lin_leak = LinearRegression().fit(tr2[leak_cols], tr2["demand"])
leak_mae = round(float(mean_absolute_error(te2["demand"], lin_leak.predict(te2[leak_cols]))), 4)
leak_coefs = [round(float(c), 3) for c in lin_leak.coef_]

by_store = {s: round(float(mean_absolute_error(x["demand"], x["lag_1"])), 1)
            for s, x in te.groupby("store")}
mean_demand = round(float(te["demand"].mean()), 1)

print(f"  mean weekly demand in the test weeks: {mean_demand}")
print(f"  naive 'same as last week'        MAE {naive}   per store {by_store}")
print(f"  random forest + lags, time split MAE {rf_mae}   ({improvement}% better than naive)")
print(f"  SAME model, random split         MAE {rand_mae}  (shuffles time)")
print(f"  colleague's LEAKY model          MAE {leak_mae}  coefs {leak_coefs}")
print("    ^ the identity demand = 4*rolling - lag_1 - lag_2 - lag_3")
print("=" * 70)
