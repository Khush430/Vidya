META = {
    "title": "Forecasting Without Fooling Yourself",
    "chapter": 13,
    "kind": "case",
    "needs": ["numpy"],
    "concepts": ["time series", "naive forecast", "seasonal naive", "moving average",
                 "exponential smoothing", "backtesting"],
    "story": (
        "Each store needs tomorrow's bread order, and the next week's. Demand climbs slowly "
        "and has a strong weekly rhythm: Fridays and Saturdays are huge. Before reaching for "
        "fancy models, build the four classic simple forecasts, and test them honestly the way "
        "they would really be used: always predicting a future you had not seen."
    ),
    "predict": {
        "code": "# Daily sales with a strong weekly pattern.\n# Today is Friday. 'Seasonal naive' forecasts next Saturday using...\n# (yesterday / last Saturday)",
        "answer": "last Saturday",
        "explain": (
            "Seasonal naive copies the value from ONE SEASON AGO: for a weekly pattern, the same "
            "weekday last week. It is embarrassingly simple and very hard to beat whenever a "
            "series has a strong rhythm. Every fancy model must beat it to earn its place."
        ),
    },
    "hints": [
        "naive: np.full(horizon, train[-1]). seasonal_naive: last = train[-season:], then "
        "np.array([last[i % season] for i in range(horizon)]). moving_average: "
        "np.full(horizon, np.mean(train[-window:])). exponential_smoothing: level = train[0]; for "
        "each later x: level = alpha * x + (1 - alpha) * level; then np.full(horizon, level).",
        "backtest: for i in range(n_folds): end = len(series) - horizon * (n_folds - i); "
        "train = series[:end]; actual = series[end:end + horizon]; forecast = method(train, horizon, **params); "
        "collect the MAE; return the mean. best_method: backtest each of the four with its "
        "defaults and return the name with the lowest error.",
    ],
    "variants": [
        {"id": "tile", "label": "Build the seasonal-naive forecast with np.tile or np.resize, no loop",
         "require_re": [r"np\.(tile|resize)\("], "bonus": 10,
         "hint": "np.resize(train[-season:], horizon) repeats the last season as many times as needed "
                 "and cuts it to length.",
         "example": '''
import numpy as np


def naive(train, horizon):
    return np.full(horizon, float(train[-1]))


def seasonal_naive(train, horizon, season=7):
    return np.resize(np.asarray(train[-season:], dtype=float), horizon)


def moving_average(train, horizon, window=7):
    return np.full(horizon, float(np.mean(train[-window:])))


def exponential_smoothing(train, horizon, alpha=0.3):
    level = float(train[0])
    for x in train[1:]:
        level = alpha * x + (1 - alpha) * level
    return np.full(horizon, level)


def backtest(series, method, horizon, n_folds, **params):
    series = np.asarray(series, dtype=float)
    errors = []
    for i in range(n_folds):
        end = len(series) - horizon * (n_folds - i)
        forecast = method(series[:end], horizon, **params)
        errors.append(np.mean(np.abs(series[end:end + horizon] - forecast)))
    return float(np.mean(errors))


def best_method(series, horizon=7, n_folds=4):
    methods = {"naive": naive, "seasonal_naive": seasonal_naive,
               "moving_average": moving_average, "exponential_smoothing": exponential_smoothing}
    scores = {name: backtest(series, fn, horizon, n_folds) for name, fn in methods.items()}
    return min(scores, key=scores.get)
'''},
    ],
    "review": [
        {"q": "What is a naive forecast, and why compute it?",
         "a": "'Tomorrow equals today.' It is the baseline every forecasting model must beat; often it is surprisingly hard to beat."},
        {"q": "What does exponential smoothing's alpha control?",
         "a": "How much weight the newest observation gets. High alpha reacts fast to change; low alpha is smoother and steadier."},
        {"q": "What is backtesting?",
         "a": "Pretending to stand at several past dates, forecasting forward using only data before each date, and averaging the errors. Honest evaluation for time series."},
        {"q": "When does seasonal naive beat the plain naive forecast?",
         "a": "When the series has a strong repeating pattern, such as a weekly cycle. Copying the same day last week captures it; copying yesterday does not."},
    ],
}

LESSON = """
LESSON 63 - Forecasting without fooling yourself
================================================

A time series is one measurement per period, in order: daily bread sales. The
only rule that cannot be broken: you forecast the future from the PAST.

The four classic simple forecasts
---------------------------------
    NAIVE              tomorrow = today                       np.full(h, train[-1])
    SEASONAL NAIVE     next Saturday = last Saturday          repeat the last season
    MOVING AVERAGE     the average of the last `window` days  np.full(h, mean(last 7))
    EXPONENTIAL SMOOTHING   a weighted average where newer days count more

Exponential smoothing keeps a running "level":

    level = first value
    for each new value x:
        level = alpha * x + (1 - alpha) * level

alpha = 0.9 trusts the latest day a lot (jumpy); alpha = 0.1 barely moves
(smooth). The forecast is the final level, flat into the future.

These are not toys. They are the BASELINES that every forecasting model, up to
deep learning, must beat to justify itself, and on many real series they are
hard to beat.

Honest evaluation: backtesting
------------------------------
Hold out the last week, forecast it, measure the error? Better, but it is ONE
week: lucky or unlucky. Backtesting repeats it at several cut-off points:

    series:  [ ......... train ......... | test | ..... ]
             [ ............ train ............ | test | ]
                                                (fold after fold)

    fold i:  train = series[:end], test = the next `horizon` values
             end = len(series) - horizon * (n_folds - i)

Every forecast uses ONLY data before its cut-off, exactly like real life. The
average error across folds is the honest score. Never shuffle; never let a fold
peek at its own future.

Rhythm wins
-----------
With a strong weekly pattern, naive and the averages all smear Saturday's peak
into the other days. Seasonal naive copies the rhythm and wins, which is the
point: understand your series' structure before you choose a model.

YOUR CASE
---------
    naive(train, horizon)                          -> last value repeated
    seasonal_naive(train, horizon, season=7)       -> the last season repeated
    moving_average(train, horizon, window=7)       -> mean of the last window, repeated
    exponential_smoothing(train, horizon, alpha=0.3) -> the final smoothed level, repeated
    backtest(series, method, horizon, n_folds, **params) -> mean MAE over the folds
    best_method(series, horizon=7, n_folds=4)      -> the name of the best of the four
                                                      ("naive", "seasonal_naive",
                                                       "moving_average", "exponential_smoothing")
"""

SOLUTION = '''import numpy as np


def naive(train, horizon):
    return np.full(horizon, float(train[-1]))


def seasonal_naive(train, horizon, season=7):
    last = np.asarray(train[-season:], dtype=float)
    return np.array([last[i % season] for i in range(horizon)])


def moving_average(train, horizon, window=7):
    return np.full(horizon, float(np.mean(train[-window:])))


def exponential_smoothing(train, horizon, alpha=0.3):
    level = float(train[0])
    for x in train[1:]:
        level = alpha * x + (1 - alpha) * level
    return np.full(horizon, level)


def backtest(series, method, horizon, n_folds, **params):
    series = np.asarray(series, dtype=float)
    errors = []
    for i in range(n_folds):
        end = len(series) - horizon * (n_folds - i)
        forecast = method(series[:end], horizon, **params)
        errors.append(np.mean(np.abs(series[end:end + horizon] - forecast)))
    return float(np.mean(errors))


def best_method(series, horizon=7, n_folds=4):
    methods = {"naive": naive, "seasonal_naive": seasonal_naive,
               "moving_average": moving_average, "exponential_smoothing": exponential_smoothing}
    scores = {name: backtest(series, fn, horizon, n_folds) for name, fn in methods.items()}
    return min(scores, key=scores.get)
'''


def bread(seed=5, days=140):
    import numpy as np
    rng = np.random.default_rng(seed)
    pattern = np.array([0, -10, -5, 0, 15, 40, 30])
    t = np.arange(days)
    return (200 + 0.3 * t + pattern[t % 7] + rng.normal(0, 6, days)).round(1)


def check(m, t):
    import numpy as np
    s = bread()
    train = s[:100]

    t.allclose("naive", t.has(m, "naive")(train, 3), [train[-1]] * 3, tip="np.full(horizon, train[-1])")
    sn = t.has(m, "seasonal_naive")(train, 10)
    t.allclose("seasonal_naive", sn, [train[-7 + (i % 7)] for i in range(10)],
               tip="Repeat the LAST 7 values in order, wrapping round as needed.")
    t.allclose("seasonal_naive with another season", m.seasonal_naive(train, 4, season=2),
               [train[-2], train[-1], train[-2], train[-1]])
    t.allclose("moving_average", t.has(m, "moving_average")(train, 2), [np.mean(train[-7:])] * 2,
               tip="np.full(horizon, np.mean(train[-window:]))")
    t.allclose("moving_average window 3", m.moving_average(train, 1, window=3), [np.mean(train[-3:])])

    level = float(train[0])
    for x in train[1:]:
        level = 0.3 * x + 0.7 * level
    t.allclose("exponential_smoothing", t.has(m, "exponential_smoothing")(train, 3), [level] * 3,
               tip="Start at the first value; level = alpha * x + (1 - alpha) * level for each later x.")
    t.allclose("exponential_smoothing with alpha 1 is naive", m.exponential_smoothing(train, 1, alpha=1.0),
               [train[-1]], tip="alpha = 1 means 'only the latest value counts'.")

    bt = t.has(m, "backtest")
    errors = []
    for i in range(4):
        end = len(s) - 7 * (4 - i)
        errors.append(np.mean(np.abs(s[end:end + 7] - np.full(7, s[end - 1]))))
    t.near("backtest of naive", bt(s, m.naive, 7, 4), float(np.mean(errors)),
           tip="fold i: end = len(series) - horizon * (n_folds - i); train = series[:end].")
    t.near("backtest passes extra settings through", bt(s, m.moving_average, 7, 2, window=3),
           float(np.mean([np.mean(np.abs(s[e:e + 7] - np.mean(s[e - 3:e]))) for e in (len(s) - 14, len(s) - 7)])),
           tip="Call method(train, horizon, **params).")

    t.eq("best_method", t.has(m, "best_method")(s), "seasonal_naive",
         "With a strong weekly rhythm, copying last week's same day wins.")
    flat = np.full(60, 100.0) + np.random.default_rng(1).normal(0, 1, 60)
    t.ok("on a series with NO rhythm, seasonal naive is not special",
         m.best_method(flat) in ("moving_average", "exponential_smoothing"),
         "Averaging beats copying when there is only noise.")
