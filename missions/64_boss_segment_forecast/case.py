META = {
    "title": "BOSS CASE: Segment, Then Forecast",
    "chapter": 13,
    "kind": "boss",
    "needs": ["numpy", "pandas", "sklearn"],
    "concepts": ["behavioural features", "segmentation", "scale-free features",
                 "per-segment forecasting", "model selection by backtest"],
    "story": (
        "Head office has 26 weeks of spend for 300 loyalty-card customers and two questions "
        "that are really one. Which KINDS of customer do we have? And what will each kind "
        "spend over the next month? Forecasting all 300 together blends a growing group with "
        "a fading one into a meaningless average. Split them first, then forecast each group "
        "with whichever method its own history says works best."
    ),
    "predict": {
        "code": "# Customer A spends about £70 a week, every week.\n# Customer B spends about £35 a week, every week.\n# Should a 'behaviour' segmentation put them in the SAME segment? (yes / no)",
        "answer": "yes",
        "explain": (
            "They behave identically, steady and regular, and only differ in SIZE. Feed raw "
            "pounds into k-means and it splits them by size. Describe behaviour with SCALE-FREE "
            "features instead (growth relative to their own average, volatility relative to "
            "their own average) and they correctly land together."
        ),
    },
    "hints": [
        "customer_features: x = np.arange(n_weeks); mean = wide.mean(axis=1); slope = "
        "np.polyfit(x, wide.values.T, 1)[0] (one slope per customer); growth = slope / mean; "
        "volatility = wide.std(axis=1, ddof=0) / mean; active = (wide > 0).mean(axis=1). segment: "
        "make_pipeline(StandardScaler(), KMeans(n_clusters=k, n_init=10, random_state=seed)).fit_predict(features).",
        "name_segments: order the labels by their mean growth: lowest 'fading', middle 'steady', "
        "highest 'growing'. segment_totals: {s: wide[labels == s].sum() for each s}, as a DataFrame. "
        "choose_forecast: backtest naive, moving_average (window 4) and linear_trend, pick the lowest "
        "MAE, then forecast from the WHOLE series with the winner.",
    ],
    "variants": [
        {"id": "groupby_totals", "label": "Build segment_totals with a groupby on the transposed table",
         "require": [".groupby(labels)"], "bonus": 10,
         "hint": "wide.groupby(labels).sum().T: group the CUSTOMER rows by segment, sum them, and "
                 "flip so the weeks become rows.",
         "example": '''
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def customer_features(wide):
    x = np.arange(wide.shape[1])
    mean = wide.mean(axis=1)
    slope = np.polyfit(x, wide.values.T, 1)[0]
    return pd.DataFrame({"growth": slope / mean.values,
                         "volatility": wide.std(axis=1, ddof=0) / mean,
                         "active": (wide > 0).mean(axis=1)}, index=wide.index)


def segment(features, k=3, seed=0):
    pipe = make_pipeline(StandardScaler(), KMeans(n_clusters=k, n_init=10, random_state=seed))
    return pipe.fit_predict(features)


def name_segments(features, labels):
    growth = features.assign(seg=labels).groupby("seg")["growth"].mean().sort_values()
    return dict(zip(growth.index.tolist(), ["fading", "steady", "growing"]))


def segment_totals(wide, labels):
    return wide.groupby(labels).sum().T


def naive(train, horizon):
    return np.full(horizon, float(train[-1]))


def moving_average(train, horizon, window=4):
    return np.full(horizon, float(np.mean(train[-window:])))


def linear_trend(train, horizon, window=12):
    recent = np.asarray(train[-window:], dtype=float)
    slope, intercept = np.polyfit(np.arange(len(recent)), recent, 1)
    future = np.arange(len(recent), len(recent) + horizon)
    return slope * future + intercept


METHODS = {"naive": naive, "moving_average": moving_average, "linear_trend": linear_trend}


def choose_forecast(series, horizon=4, n_folds=3):
    series = np.asarray(series, dtype=float)
    scores = {}
    for name, fn in METHODS.items():
        errors = []
        for i in range(n_folds):
            end = len(series) - horizon * (n_folds - i)
            errors.append(np.mean(np.abs(series[end:end + horizon] - fn(series[:end], horizon))))
        scores[name] = float(np.mean(errors))
    best = min(scores, key=scores.get)
    return best, METHODS[best](series, horizon)


def report(wide, horizon=4, seed=0):
    features = customer_features(wide)
    labels = segment(features, 3, seed)
    names = name_segments(features, labels)
    totals = segment_totals(wide, labels)
    plans = {}
    for label, name in names.items():
        method, forecast = choose_forecast(totals[label].values, horizon)
        plans[name] = {"method": method, "forecast": [round(float(v), 2) for v in forecast]}
    sizes = {names[s]: int((labels == s).sum()) for s in names}
    last = totals.iloc[-1]
    growing = [s for s, n in names.items() if n == "growing"][0]
    return {"sizes": sizes, "plans": plans,
            "growing_share": round(float(last[growing] / last.sum()), 3)}
'''},
    ],
    "review": [
        {"q": "Why use scale-free features (growth / mean, std / mean) to segment by behaviour?",
         "a": "Raw pounds group customers by SIZE. Dividing by each customer's own average describes HOW they shop, so similar behaviour clusters together whatever the budget."},
        {"q": "Why forecast segments separately instead of all customers together?",
         "a": "Opposite trends cancel in the total and hide what is happening. Each segment's own pattern deserves its own method."},
        {"q": "How should you choose between forecasting methods?",
         "a": "Backtest each one on the segment's own history and pick the lowest error, then refit the winner on all the data."},
    ],
}

LESSON = """
BOSS CASE - Segment, then forecast
==================================

The data: one row per customer, one column per week (w1 to w26), the pounds
they spent that week (0 if they did not shop).

Part 1 - Describe behaviour, not size
-------------------------------------
Raw pounds would group customers by how MUCH they spend. You want HOW they
behave, so make every feature relative to the customer's own average:

    x = np.arange(26)
    mean = wide.mean(axis=1)
    slope = np.polyfit(x, wide.values.T, 1)[0]      one slope per customer, all at once
    growth     = slope / mean                       growing or fading, as a share of their own spend
    volatility = wide.std(axis=1, ddof=0) / mean    how erratic, relative to their own spend
    active     = (wide > 0).mean(axis=1)            share of weeks they shopped at all

np.polyfit with a 2D y (weeks x customers) fits every customer's trend line in
one call. Chapter 8 pays off.

Part 2 - Segment and name
-------------------------
Scale, cluster into 3, then give the clusters meaning. Ordered by average growth:
lowest is "fading", middle is "steady", highest is "growing". Names, not
numbers, are what the business can act on.

Part 3 - Forecast each segment its own way
------------------------------------------
Add up each segment's weekly spend. A growing segment and a fading one would
cancel out in a single total. Separately, each has a clear story.

Three candidate methods:
    naive            next weeks = last week
    moving_average   mean of the last 4 weeks
    linear_trend     a straight line through the last 12 weeks, extended forward

Backtest all three on each segment's history (Lesson 63), keep the winner, and
forecast from the FULL series with it. You might EXPECT the trend line to win
only for the growing and fading segments. Run it and you may find a trend line
also edges ahead on the "steady" one, by fitting a little noise over a short
window. That is exactly why you backtest instead of assuming, and why you look
at HOW CLOSE the scores are before trusting a winner: when two methods are within
a whisker, either will do.

Part 4 - The headline
---------------------
"The growing segment now brings in X% of weekly spend." That one number tells
head office where the business is heading.

YOUR CASE
---------
    customer_features(wide)        -> DataFrame (same index as wide): growth, volatility, active
    segment(features, k=3, seed=0) -> labels from StandardScaler + KMeans(n_init=10)
    name_segments(features, labels)-> {label: "fading" / "steady" / "growing"}, by mean growth
    segment_totals(wide, labels)   -> DataFrame: one row per week, one column per segment label
    choose_forecast(series, horizon=4, n_folds=3)
                                   -> (best_method_name, forecast_array) using naive,
                                      moving_average (window 4) and linear_trend (last 12 weeks)
    report(wide, horizon=4, seed=0)-> {"sizes": {name: customers},
                                       "plans": {name: {"method", "forecast": [2 dp]}},
                                       "growing_share": growing segment's share of the LAST week, 3 dp}
"""

SOLUTION = '''import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def customer_features(wide):
    x = np.arange(wide.shape[1])
    mean = wide.mean(axis=1)
    slope = np.polyfit(x, wide.values.T, 1)[0]
    return pd.DataFrame({"growth": slope / mean.values,
                         "volatility": wide.std(axis=1, ddof=0) / mean,
                         "active": (wide > 0).mean(axis=1)}, index=wide.index)


def segment(features, k=3, seed=0):
    pipe = make_pipeline(StandardScaler(), KMeans(n_clusters=k, n_init=10, random_state=seed))
    return pipe.fit_predict(features)


def name_segments(features, labels):
    growth = features.assign(seg=labels).groupby("seg")["growth"].mean().sort_values()
    return dict(zip(growth.index.tolist(), ["fading", "steady", "growing"]))


def segment_totals(wide, labels):
    return pd.DataFrame({s: wide[labels == s].sum() for s in sorted(set(labels.tolist()))})


def naive(train, horizon):
    return np.full(horizon, float(train[-1]))


def moving_average(train, horizon, window=4):
    return np.full(horizon, float(np.mean(train[-window:])))


def linear_trend(train, horizon, window=12):
    recent = np.asarray(train[-window:], dtype=float)
    slope, intercept = np.polyfit(np.arange(len(recent)), recent, 1)
    future = np.arange(len(recent), len(recent) + horizon)
    return slope * future + intercept


METHODS = {"naive": naive, "moving_average": moving_average, "linear_trend": linear_trend}


def choose_forecast(series, horizon=4, n_folds=3):
    series = np.asarray(series, dtype=float)
    scores = {}
    for name, fn in METHODS.items():
        errors = []
        for i in range(n_folds):
            end = len(series) - horizon * (n_folds - i)
            errors.append(np.mean(np.abs(series[end:end + horizon] - fn(series[:end], horizon))))
        scores[name] = float(np.mean(errors))
    best = min(scores, key=scores.get)
    return best, METHODS[best](series, horizon)


def report(wide, horizon=4, seed=0):
    features = customer_features(wide)
    labels = segment(features, 3, seed)
    names = name_segments(features, labels)
    totals = segment_totals(wide, labels)
    plans = {}
    for label, name in names.items():
        method, forecast = choose_forecast(totals[label].values, horizon)
        plans[name] = {"method": method, "forecast": [round(float(v), 2) for v in forecast]}
    sizes = {names[s]: int((labels == s).sum()) for s in names}
    last = totals.iloc[-1]
    growing = [s for s, n in names.items() if n == "growing"][0]
    return {"sizes": sizes, "plans": plans,
            "growing_share": round(float(last[growing] / last.sum()), 3)}
'''


def spend(seed=1, n_each=100, weeks=26):
    import numpy as np
    import pandas as pd
    rng = np.random.default_rng(seed)
    out, truth = [], []
    w = np.arange(weeks)
    for i, kind in enumerate(["steady", "growing", "fading"]):
        for _ in range(n_each):
            base = rng.uniform(30, 70)
            if kind == "steady":
                mu = base + 0 * w
            elif kind == "growing":
                mu = base * 0.6 + base * 0.06 * w
            else:
                mu = base * 1.4 - base * 0.045 * w
            s = np.clip(rng.normal(mu, base * 0.15), 0, None)
            s[rng.random(weeks) < (0.05 if kind != "fading" else 0.05 + 0.02 * w)] = 0
            out.append(s.round(2))
            truth.append(kind)
    wide = pd.DataFrame(out, columns=[f"w{k + 1}" for k in range(weeks)],
                        index=pd.Index([f"c{k:03d}" for k in range(len(out))], name="customer"))
    return wide, np.array(truth)


def _ref_choice(series, horizon=4, n_folds=3):
    """An independent backtest, written separately from SOLUTION, to judge the student."""
    import numpy as np
    s = np.asarray(series, dtype=float)

    def forecast(name, train):
        if name == "naive":
            return np.repeat(train[-1], horizon)
        if name == "moving_average":
            return np.repeat(train[-4:].mean(), horizon)
        recent = train[-12:]
        b, a = np.polyfit(np.arange(len(recent)), recent, 1)
        return a + b * np.arange(len(recent), len(recent) + horizon)

    scores = {}
    for name in ("naive", "moving_average", "linear_trend"):
        errs = []
        for i in range(n_folds):
            end = len(s) - horizon * (n_folds - i)
            errs.append(np.abs(s[end:end + horizon] - forecast(name, s[:end])).mean())
        scores[name] = float(np.mean(errs))
    return min(scores, key=scores.get)


def check(m, t):
    import numpy as np
    import pandas as pd
    from sklearn.metrics import adjusted_rand_score
    wide, truth = spend()

    f = t.has(m, "customer_features")(wide)
    t.ok("customer_features must return a DataFrame", isinstance(f, pd.DataFrame), "")
    t.eq("customer_features columns", list(f.columns), ["growth", "volatility", "active"], "")
    t.eq("customer_features keeps one row per customer", list(f.index[:3]), ["c000", "c001", "c002"],
         "Keep the same index as wide.")
    x = np.arange(26)
    row = wide.iloc[150].values
    t.near("growth for one customer", f.iloc[150]["growth"], np.polyfit(x, row, 1)[0] / row.mean(),
           tip="slope of a straight line through their 26 weeks, divided by their own mean.")
    t.near("volatility for one customer", f.iloc[150]["volatility"], row.std() / row.mean(),
           tip="std with ddof=0, divided by their own mean.")
    t.near("active for one customer", f.iloc[150]["active"], (row > 0).mean())

    labels = t.has(m, "segment")(f)
    ari = adjusted_rand_score(truth, labels)
    t.ok(f"segment recovers the three real customer types (agreement {ari:.3f})", ari > 0.95,
         "Scale the features, then KMeans(n_clusters=k, n_init=10, random_state=seed).")

    names = t.has(m, "name_segments")(f, labels)
    t.ok("name_segments gives every label a name", isinstance(names, dict) and
         sorted(names.values()) == ["fading", "growing", "steady"], "")
    for label, name in names.items():
        majority = pd.Series(truth[np.asarray(labels) == label]).mode()[0]
        t.eq(f"segment {label} is really '{majority}'", name, majority,
             "Order the segments by their mean growth: lowest fading, highest growing.")

    totals = t.has(m, "segment_totals")(wide, labels)
    t.ok("segment_totals must return a DataFrame", isinstance(totals, pd.DataFrame), "")
    t.eq("segment_totals shape", totals.shape, (26, 3), "One row per WEEK, one column per segment.")
    t.near("segment_totals keeps every pound", float(totals.values.sum()), float(wide.values.sum()), tol=1e-6)

    choose = t.has(m, "choose_forecast")
    grow_label = [s for s, n in names.items() if n == "growing"][0]
    steady_label = [s for s, n in names.items() if n == "steady"][0]
    method, fc = choose(totals[grow_label].values)
    t.eq("the growing segment is best forecast by its trend", method, "linear_trend",
         "Backtest all three; the trend line wins for a series that keeps climbing.")
    t.eq("choose_forecast returns horizon values", len(fc), 4, "")
    t.ok("the growing forecast keeps growing", fc[-1] > fc[0], "")
    for label, name in names.items():
        got, _ = choose(totals[label].values)
        t.eq(f"choose_forecast for the {name} segment picks the backtest winner",
             got, _ref_choice(totals[label].values),
             "Backtest naive, moving_average (window 4) and linear_trend (last 12 weeks) with "
             "end = len - horizon * (n_folds - i), and keep the lowest mean MAE. Let the data decide.")

    r = t.has(m, "report")(wide)
    t.ok("report keys", isinstance(r, dict) and sorted(r) == ["growing_share", "plans", "sizes"], "")
    t.eq("report sizes add up", sum(r["sizes"].values()), 300, "")
    t.eq("report plans cover every segment", sorted(r["plans"]), ["fading", "growing", "steady"], "")
    t.eq("report growing plan", r["plans"]["growing"]["method"], "linear_trend", "")
    last = totals.iloc[-1]
    t.near("growing_share", r["growing_share"], round(float(last[grow_label] / last.sum()), 3), tol=0.0011,
           tip="The growing segment's spend in the LAST week, divided by everyone's.")
