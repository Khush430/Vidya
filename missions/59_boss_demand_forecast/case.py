META = {
    "title": "BOSS CASE: The Demand Forecast",
    "chapter": 12,
    "kind": "boss",
    "needs": ["numpy", "pandas", "sklearn"],
    "concepts": ["forecasting", "lag features", "time-based split", "naive baseline",
                 "random forest", "target leakage", "error analysis"],
    "story": (
        "The grocery chain orders stock a week ahead. Order too little and shelves go empty; "
        "too much and food goes in the bin. Two years of weekly demand for three stores sit on "
        "your desk. Build a forecast that beats the planners' rule of thumb ('same as last "
        "week'), report where it is weakest, and catch the bug in a colleague's model that "
        "claims to be perfect."
    ),
    "predict": {
        "code": "# Forecasting next week's demand. Rows are store-weeks from 2 years.\n# Should the test set be a RANDOM 25% of rows, or the LAST 25 weeks?\n# (random / last)",
        "answer": "last",
        "explain": (
            "In real use you forecast the FUTURE from the past. A random split lets the model "
            "train on weeks AFTER the ones it is tested on, which is information it will never "
            "have in production. Time series must be split by time: train on the past, test on "
            "what came after."
        ),
    },
    "hints": [
        "add_lag_features: sort by store then week; g = df.groupby(\"store\")[\"demand\"]; "
        "lag_k = g.shift(k) for k = 1, 2, 3; rolling_4 = g.transform(lambda s: "
        "s.shift(1).rolling(4).mean()). The shift(1) keeps THIS week's demand out. Then "
        ".dropna().reset_index(drop=True). time_split: week < cutoff for train, >= for test.",
        "build_model: ColumnTransformer([(\"store\", OneHotEncoder(handle_unknown=\"ignore\"), "
        "[\"store\"])], remainder=\"passthrough\") then RandomForestRegressor(n_estimators=300, "
        "min_samples_leaf=2, random_state=seed). leak_demo: the same features but rolling_4 "
        "WITHOUT the shift, then LinearRegression on lag_1, lag_2, lag_3 and rolling_4, for both "
        "versions. The leaky one is 'perfect'.",
    ],
    "variants": [
        {"id": "boosting", "label": "Forecast with HistGradientBoostingRegressor instead of a forest",
         "require": ["HistGradientBoostingRegressor"], "bonus": 15,
         "hint": "HistGradientBoostingRegressor(random_state=seed) is the fast, modern boosting model, "
                 "and the usual winner of forecasting competitions on tabular data.",
         "example": '''
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

FEATURES = ["store", "week_of_year", "promo", "temperature", "lag_1", "lag_2", "lag_3", "rolling_4"]


def add_lag_features(df, leaky=False):
    out = df.sort_values(["store", "week"]).copy()
    g = out.groupby("store")["demand"]
    for k in (1, 2, 3):
        out[f"lag_{k}"] = g.shift(k)
    if leaky:
        out["rolling_4"] = g.transform(lambda s: s.rolling(4).mean())
    else:
        out["rolling_4"] = g.transform(lambda s: s.shift(1).rolling(4).mean())
    return out.dropna().reset_index(drop=True)


def time_split(df, cutoff_week):
    return df[df["week"] < cutoff_week], df[df["week"] >= cutoff_week]


def naive_mae(test):
    return float(mean_absolute_error(test["demand"], test["lag_1"]))


def build_model(seed=0):
    prep = ColumnTransformer([("store", OneHotEncoder(handle_unknown="ignore"), ["store"])],
                             remainder="passthrough")
    return Pipeline([("prep", prep), ("model", HistGradientBoostingRegressor(random_state=seed))])


def train_and_evaluate(df, cutoff_week, seed=0):
    feats = add_lag_features(df)
    train, test = time_split(feats, cutoff_week)
    model = build_model(seed).fit(train[FEATURES], train["demand"])
    test = test.assign(pred=model.predict(test[FEATURES]))
    model_mae = float(mean_absolute_error(test["demand"], test["pred"]))
    base = naive_mae(test)
    by_store = {s: float(mean_absolute_error(g["demand"], g["pred"])) for s, g in test.groupby("store")}
    return {"naive_mae": base, "model_mae": model_mae,
            "improvement_pct": (base - model_mae) / base * 100, "mae_by_store": by_store}


def leak_demo(df, cutoff_week):
    cols = ["lag_1", "lag_2", "lag_3", "rolling_4"]
    out = {}
    for name, leaky in (("honest_mae", False), ("leaky_mae", True)):
        train, test = time_split(add_lag_features(df, leaky=leaky), cutoff_week)
        model = LinearRegression().fit(train[cols], train["demand"])
        out[name] = float(mean_absolute_error(test["demand"], model.predict(test[cols])))
    return out
'''},
    ],
    "review": [
        {"q": "Why must a forecasting model be tested on the LAST weeks, not a random sample?",
         "a": "In production it only knows the past. A random split lets it learn from the future, giving an over-optimistic score."},
        {"q": "What is a lag feature?",
         "a": "A past value of the target used as an input, such as last week's demand (shift(1)). Always computed per series (groupby store)."},
        {"q": "What is target leakage, and how do you spot it?",
         "a": "A feature that secretly contains the answer, like a rolling average that includes this week. The telltale sign is a score that is too good to be true."},
        {"q": "Why report the error per store and not just overall?",
         "a": "An average can hide one store where the model is useless. Error analysis by segment shows where to improve, or where not to trust it."},
    ],
}

LESSON = """
BOSS CASE - The Demand Forecast
===============================

The data: one row per store per week, for 104 weeks and 3 stores.

    store  week  week_of_year  promo  temperature  demand

Step 1 - Features from the past: lags
-------------------------------------
The best predictor of next week is usually recent weeks. Build them PER STORE,
or York's history would leak into Leeds:

    g = df.groupby("store")["demand"]
    df["lag_1"] = g.shift(1)                  last week
    df["lag_2"] = g.shift(2)
    df["lag_3"] = g.shift(3)
    df["rolling_4"] = g.transform(lambda s: s.shift(1).rolling(4).mean())

The first weeks of each store have no history (NaN); drop those rows. Notice
the shift(1) BEFORE the rolling mean: it keeps THIS week's demand out of its
own feature. Remember that.

Step 2 - Split by TIME
----------------------
    train = weeks before the cutoff,   test = the cutoff week onwards

Never shuffle a time series. In production you only ever know the past.

Step 3 - The baseline to beat: "same as last week"
--------------------------------------------------
    naive prediction = lag_1

It is what planners already do, and it is surprisingly hard to beat. If your
model cannot, do not ship it.

Step 4 - The model
------------------
    ColumnTransformer: one-hot the store, pass the numeric columns through unchanged
    RandomForestRegressor(n_estimators=300, min_samples_leaf=2, random_state=seed)

Trees need no scaling, so remainder="passthrough" sends the numeric columns
straight through.

Step 5 - Error analysis
-----------------------
One overall MAE hides things. Break it down by store. A big store naturally has
bigger errors in absolute terms, so also think about error RELATIVE to its demand.

Step 6 - The colleague's "perfect" model
----------------------------------------
Your colleague computed rolling_4 WITHOUT the shift, so it includes this week's
demand. With lag_1, lag_2 and lag_3 also available, a plain linear regression can
rebuild demand EXACTLY:

    demand = 4 * rolling_4 - lag_1 - lag_2 - lag_3

The test MAE comes out as 0.0. It is not a breakthrough; it is a bug. In
production, this week's demand is exactly what you DON'T know yet. When a model
looks perfect, hunt for the leak before you celebrate.

YOUR CASE
---------
    add_lag_features(df, leaky=False) -> lag_1, lag_2, lag_3 and rolling_4 per store (rolling
                                         WITHOUT this week, unless leaky=True); rows with NaN
                                         dropped; index reset
    time_split(df, cutoff_week)       -> (train: week < cutoff, test: week >= cutoff)
    naive_mae(test)                   -> MAE of predicting lag_1
    build_model(seed=0)               -> the Pipeline described in step 4 (unfitted)
    train_and_evaluate(df, cutoff_week, seed=0)
        -> {"naive_mae", "model_mae", "improvement_pct", "mae_by_store": {store: MAE}}
           using FEATURES = store, week_of_year, promo, temperature, lag_1, lag_2, lag_3, rolling_4
    leak_demo(df, cutoff_week)        -> {"honest_mae", "leaky_mae"}: LinearRegression on
                                         lag_1, lag_2, lag_3 and rolling_4, honest vs leaky
"""

SOLUTION = '''import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

FEATURES = ["store", "week_of_year", "promo", "temperature", "lag_1", "lag_2", "lag_3", "rolling_4"]


def add_lag_features(df, leaky=False):
    out = df.sort_values(["store", "week"]).copy()
    g = out.groupby("store")["demand"]
    for k in (1, 2, 3):
        out[f"lag_{k}"] = g.shift(k)
    if leaky:
        out["rolling_4"] = g.transform(lambda s: s.rolling(4).mean())
    else:
        out["rolling_4"] = g.transform(lambda s: s.shift(1).rolling(4).mean())
    return out.dropna().reset_index(drop=True)


def time_split(df, cutoff_week):
    return df[df["week"] < cutoff_week], df[df["week"] >= cutoff_week]


def naive_mae(test):
    return float(mean_absolute_error(test["demand"], test["lag_1"]))


def build_model(seed=0):
    prep = ColumnTransformer([("store", OneHotEncoder(handle_unknown="ignore"), ["store"])],
                             remainder="passthrough")
    model = RandomForestRegressor(n_estimators=300, min_samples_leaf=2, random_state=seed)
    return Pipeline([("prep", prep), ("model", model)])


def train_and_evaluate(df, cutoff_week, seed=0):
    feats = add_lag_features(df)
    train, test = time_split(feats, cutoff_week)
    model = build_model(seed).fit(train[FEATURES], train["demand"])
    test = test.assign(pred=model.predict(test[FEATURES]))
    model_mae = float(mean_absolute_error(test["demand"], test["pred"]))
    base = naive_mae(test)
    by_store = {s: float(mean_absolute_error(g["demand"], g["pred"])) for s, g in test.groupby("store")}
    return {"naive_mae": base, "model_mae": model_mae,
            "improvement_pct": (base - model_mae) / base * 100, "mae_by_store": by_store}


def leak_demo(df, cutoff_week):
    cols = ["lag_1", "lag_2", "lag_3", "rolling_4"]
    out = {}
    for name, leaky in (("honest_mae", False), ("leaky_mae", True)):
        train, test = time_split(add_lag_features(df, leaky=leaky), cutoff_week)
        model = LinearRegression().fit(train[cols], train["demand"])
        out[name] = float(mean_absolute_error(test["demand"], model.predict(test[cols])))
    return out
'''


def demand(seed=3):
    import numpy as np
    import pandas as pd
    rng = np.random.default_rng(seed)
    rows = []
    for store, base in {"leeds": 500, "york": 320, "hull": 210}.items():
        level = base
        for w in range(1, 105):
            woy = (w - 1) % 52 + 1
            season = 0.15 * base * np.sin(2 * np.pi * woy / 52)
            promo = int(rng.random() < 0.2)
            temp = 12 + 8 * np.sin(2 * np.pi * (woy - 10) / 52) + rng.normal(0, 2)
            level = level + rng.normal(0, base * 0.01)
            d = level + season + promo * 0.25 * base + 3 * (temp - 12) + rng.normal(0, base * 0.04)
            rows.append((store, w, woy, promo, round(temp, 1), int(round(d))))
    return pd.DataFrame(rows, columns=["store", "week", "week_of_year", "promo", "temperature", "demand"])


def check(m, t):
    import numpy as np
    import pandas as pd
    raw = demand()

    feats = t.has(m, "add_lag_features")(raw)
    t.ok("add_lag_features must return a DataFrame", isinstance(feats, pd.DataFrame), "")
    for col in ("lag_1", "lag_2", "lag_3", "rolling_4"):
        t.ok(f"add_lag_features needs '{col}'", col in feats.columns, "")
    t.eq("add_lag_features drops the rows with no history", len(feats), 300,
         "Each store loses its first 4 weeks (rolling_4 needs 4 PAST weeks): 3 x 100 rows.")
    t.eq("add_lag_features index", feats.index.tolist()[:3], [0, 1, 2], "reset_index(drop=True)")
    leeds = raw[raw["store"] == "leeds"].sort_values("week")["demand"].tolist()
    row = feats[(feats["store"] == "leeds") & (feats["week"] == 10)].iloc[0]
    t.near("lag_1 for leeds week 10", row["lag_1"], leeds[8], tip="Last week's demand, within the SAME store.")
    t.near("lag_3 for leeds week 10", row["lag_3"], leeds[6])
    t.near("rolling_4 for leeds week 10", row["rolling_4"], sum(leeds[5:9]) / 4,
           tip="The mean of weeks 6 to 9: shift(1) BEFORE rolling(4), so week 10 itself is excluded.")
    york_first = feats[feats["store"] == "york"].sort_values("week").iloc[0]
    t.eq("lags must never cross from one store into another", int(york_first["week"]), 5,
         "Use groupby(\"store\") before shift(), so york's history starts at york's week 1.")

    split = t.has(m, "time_split")(feats, 80)
    t.ok("time_split must return (train, test)", isinstance(split, tuple) and len(split) == 2, "")
    tr, te = split
    t.ok("time_split: train is entirely BEFORE the cutoff", int(tr["week"].max()) == 79,
         "Train on week < cutoff_week. Never shuffle a time series.")
    t.ok("time_split: test starts AT the cutoff", int(te["week"].min()) == 80, "")
    t.eq("time_split sizes", (len(tr), len(te)), (225, 75), "")

    base = t.has(m, "naive_mae")(te)
    t.near("naive_mae", base, float(np.mean(np.abs(te["demand"] - te["lag_1"]))),
           tip="Predict lag_1 ('same as last week') and take the MAE.")

    model = t.has(m, "build_model")(0)
    t.ok("build_model must return an unfitted Pipeline", hasattr(model, "steps") and hasattr(model, "fit"), "")

    res = t.has(m, "train_and_evaluate")(raw, 80)
    t.ok("train_and_evaluate keys", isinstance(res, dict) and
         sorted(res) == ["improvement_pct", "mae_by_store", "model_mae", "naive_mae"], "")
    t.near("train_and_evaluate naive_mae", res["naive_mae"], base)
    t.ok(f"the model must beat 'same as last week' clearly (model {res['model_mae']:.1f}, "
         f"naive {res['naive_mae']:.1f})", res["model_mae"] < res["naive_mae"] * 0.7, "")
    t.near("improvement_pct", res["improvement_pct"],
           (res["naive_mae"] - res["model_mae"]) / res["naive_mae"] * 100)
    t.eq("mae_by_store covers every store", sorted(res["mae_by_store"]), ["hull", "leeds", "york"], "")
    t.ok("the biggest store has the biggest absolute errors",
         max(res["mae_by_store"], key=res["mae_by_store"].get) == "leeds",
         "Leeds sells the most, so its misses are the biggest in units.")

    leak = t.has(m, "leak_demo")(raw, 80)
    t.ok("leak_demo keys", isinstance(leak, dict) and sorted(leak) == ["honest_mae", "leaky_mae"], "")
    t.ok(f"the leaky model looks 'perfect' (leaky MAE {leak['leaky_mae']:.3f})", leak["leaky_mae"] < 0.5,
         "Leaky: rolling_4 WITHOUT shift(1), so it contains this week's demand.")
    t.ok(f"the honest model shows the real difficulty (honest MAE {leak['honest_mae']:.1f})",
         leak["honest_mae"] > 10, "Honest: the rolling mean covers PAST weeks only.")
