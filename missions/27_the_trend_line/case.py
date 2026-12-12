import statistics

META = {
    "title": "The Trend Line",
    "chapter": 6,
    "kind": "case",
    "concepts": ["linear regression", "least squares", "residuals", "R squared",
                 "RMSE", "prediction", "gradient descent"],
    "story": (
        "Headquarters wants to know: if we add patrol hours, how many incidents should we "
        "expect? A correlation says the two are related. A trend line says by HOW MUCH, "
        "and lets you make a prediction for a number of hours nobody has tried yet. This "
        "is your first predictive model, built from nothing."
    ),
    "predict": {
        "code": "slope, intercept = 2, 1\nx = 10\nprint(slope * x + intercept)",
        "answer": "21",
        "explain": (
            "A straight line is y = slope * x + intercept. The slope is how much y changes "
            "when x goes up by 1 (here 2), and the intercept is y when x is 0 (here 1). So "
            "at x = 10 the line predicts 2 * 10 + 1 = 21. Every linear model, however big, "
            "is this idea with more x's."
        ),
    },
    "hints": [
        "fit_line: slope = covariance(xs, ys) / variance(xs). Both can use the same n, so "
        "slope = sum((x - mx) * (y - my)) / sum((x - mx) ** 2). Then intercept = my - slope * mx. "
        "Raise ValueError if the lengths differ or every x is the same.",
        "residuals are y - predict(model, x). r_squared = 1 - SS_res / SS_tot, where SS_res "
        "is the sum of squared residuals and SS_tot is sum((y - my) ** 2). rmse is the square "
        "root of the MEAN squared residual.",
    ],
    "variants": [
        {"id": "statistics_module", "label": "Fit the line with statistics.linear_regression",
         "require": ["linear_regression("], "bonus": 10,
         "hint": "statistics.linear_regression(xs, ys) returns an object with .slope and "
                 ".intercept. It raises StatisticsError (a ValueError) for a constant x.",
         "example": '''
import statistics


def fit_line(xs, ys):
    if len(xs) != len(ys):
        raise ValueError("xs and ys must be the same length")
    if len(set(xs)) < 2:
        raise ValueError("xs must not all be the same")
    result = statistics.linear_regression(xs, ys)
    return (result.slope, result.intercept)


def predict(model, x):
    slope, intercept = model
    return slope * x + intercept


def residuals(model, xs, ys):
    return [y - predict(model, x) for x, y in zip(xs, ys)]


def r_squared(model, xs, ys):
    my = sum(ys) / len(ys)
    ss_res = sum(r ** 2 for r in residuals(model, xs, ys))
    ss_tot = sum((y - my) ** 2 for y in ys)
    return 1 - ss_res / ss_tot


def rmse(model, xs, ys):
    res = residuals(model, xs, ys)
    return (sum(r ** 2 for r in res) / len(res)) ** 0.5
'''},
        {"id": "gradient_descent", "label": "HARD: fit the line by gradient descent, the way neural networks learn",
         "require": ["learning_rate"], "forbid": ["linear_regression("], "bonus": 30,
         "hint": "Start with slope = intercept = 0. Repeat: compute the errors, the gradient "
                 "(2 * mean(error * x) for the slope, 2 * mean(error) for the intercept), and "
                 "step downhill by learning_rate * gradient. A safe learning_rate is "
                 "0.9 / (mean of x squared + 1). Stop when the steps become tiny.",
         "example": '''
def fit_line(xs, ys):
    if len(xs) != len(ys):
        raise ValueError("xs and ys must be the same length")
    if len(set(xs)) < 2:
        raise ValueError("xs must not all be the same")
    n = len(xs)
    mean_x2 = sum(x * x for x in xs) / n
    learning_rate = 0.9 / (mean_x2 + 1)
    slope, intercept = 0.0, 0.0
    for _ in range(200000):
        errors = [slope * x + intercept - y for x, y in zip(xs, ys)]
        grad_slope = 2 * sum(e * x for e, x in zip(errors, xs)) / n
        grad_intercept = 2 * sum(errors) / n
        step_slope = learning_rate * grad_slope
        step_intercept = learning_rate * grad_intercept
        slope -= step_slope
        intercept -= step_intercept
        if abs(step_slope) < 1e-13 and abs(step_intercept) < 1e-13:
            break
    return (slope, intercept)


def predict(model, x):
    slope, intercept = model
    return slope * x + intercept


def residuals(model, xs, ys):
    return [y - predict(model, x) for x, y in zip(xs, ys)]


def r_squared(model, xs, ys):
    my = sum(ys) / len(ys)
    ss_res = sum(r ** 2 for r in residuals(model, xs, ys))
    ss_tot = sum((y - my) ** 2 for y in ys)
    return 1 - ss_res / ss_tot


def rmse(model, xs, ys):
    res = residuals(model, xs, ys)
    return (sum(r ** 2 for r in res) / len(res)) ** 0.5
'''},
    ],
    "review": [
        {"q": "In y = slope * x + intercept, what do the slope and intercept mean in plain words?",
         "a": "The slope is how much y changes when x increases by 1. The intercept is the predicted y when x is 0."},
        {"q": "What does 'least squares' minimise?",
         "a": "The sum of the squared residuals: the squared vertical gaps between each real point and the line."},
        {"q": "What does R squared = 0.81 mean?",
         "a": "The line explains about 81% of the variation in y. The other 19% is what the line misses."},
        {"q": "Why is predicting far outside the range of your data dangerous?",
         "a": "The straight-line pattern may not hold there. That is called extrapolation, and the line has no evidence for it."},
        {"q": "What is RMSE, in plain words?",
         "a": "The typical size of a prediction error, in the same units as y."},
    ],
}

LESSON = """
LESSON 27 - Your first predictive model
=======================================

Correlation tells you two things are related. A trend line tells you BY HOW
MUCH, and lets you predict.

    y = slope * x + intercept

    slope       how much y changes when x goes up by 1
    intercept   the value of y when x is 0

Real life: a taxi fare. A fixed charge to get in (the intercept) plus a price
per mile (the slope).

Which line is "best"? Least squares
-----------------------------------
For any line, each real point sits some distance above or below it. That gap
is the RESIDUAL:

    residual = actual y - predicted y

The best line is the one that makes the sum of SQUARED residuals as small as
possible, which is why it is called least squares. Squaring stops misses above
and below from cancelling out, and punishes big misses hard.

The formula that minimises it:

    slope     = sum((x - mx) * (y - my)) / sum((x - mx) ** 2)
    intercept = my - slope * mx

Read the slope as covariance(x, y) / variance(x): how much they move together,
scaled by how much x moves at all. The intercept just makes the line pass
through the point (mean x, mean y).

Nothing to fit? If every x is the same, variance(x) is 0 and there is no slope
to find. Raise an error rather than divide by zero.

How good is the line?
---------------------
R SQUARED: what share of the variation in y the line explains.

    SS_tot = sum((y - my) ** 2)      total variation around the mean
    SS_res = sum(residual ** 2)      variation the line FAILED to explain
    R^2    = 1 - SS_res / SS_tot

1.0 means a perfect fit. 0 means the line does no better than predicting the
average every time. For a simple straight line, R squared is exactly the
correlation squared.

RMSE, root mean squared error: the typical size of a miss, in y's own units.
"Our forecast is usually within about 3 incidents" is something a manager
understands. That is why RMSE is the most-quoted model metric there is.

Two warnings
------------
1. A line fitted to 80 to 150 patrol hours knows nothing about 400. Predicting
   far outside your data is EXTRAPOLATION, and it is how confident models
   produce absurd answers.
2. A good fit is still not proof of cause. Everything from Lesson 25 still applies.

You are already doing machine learning
--------------------------------------
"Fit parameters to data by minimising an error, then predict new cases" is the
definition of supervised learning. Neural networks do it with millions of
parameters instead of two, and they find them with GRADIENT DESCENT: repeatedly
nudging each parameter a little in the direction that reduces the error. Try the
HARD remix: train this line that way, and watch it arrive at the same answer as
the formula.

YOUR CASE
---------
A model is just the tuple (slope, intercept).

    fit_line(xs, ys)            -> (slope, intercept) by least squares. ValueError if the
                                   lengths differ or every x is the same
    predict(model, x)           -> slope * x + intercept
    residuals(model, xs, ys)    -> [actual - predicted for each point]
    r_squared(model, xs, ys)    -> 1 - SS_res / SS_tot
    rmse(model, xs, ys)         -> square root of the mean squared residual
"""

SOLUTION = '''def fit_line(xs, ys):
    if len(xs) != len(ys):
        raise ValueError("xs and ys must be the same length")
    if len(set(xs)) < 2:
        raise ValueError("xs must not all be the same")
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    top = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    bottom = sum((x - mx) ** 2 for x in xs)
    slope = top / bottom
    return (slope, my - slope * mx)


def predict(model, x):
    slope, intercept = model
    return slope * x + intercept


def residuals(model, xs, ys):
    return [y - predict(model, x) for x, y in zip(xs, ys)]


def r_squared(model, xs, ys):
    my = sum(ys) / len(ys)
    ss_res = sum(r ** 2 for r in residuals(model, xs, ys))
    ss_tot = sum((y - my) ** 2 for y in ys)
    return 1 - ss_res / ss_tot


def rmse(model, xs, ys):
    res = residuals(model, xs, ys)
    return (sum(r ** 2 for r in res) / len(res)) ** 0.5
'''

XS = [1, 2, 3, 4, 5, 6, 7, 8]
YS = [2.1, 3.9, 6.2, 7.8, 10.1, 12.2, 13.8, 16.1]


def check(m, t):
    fit = t.has(m, "fit_line")
    pred = t.has(m, "predict")
    res = t.has(m, "residuals")
    r2 = t.has(m, "r_squared")
    rm = t.has(m, "rmse")

    model = fit([1, 2, 3, 4, 5], [3, 5, 7, 9, 11])
    t.ok("fit_line should return (slope, intercept)", isinstance(model, tuple) and len(model) == 2,
         "return (slope, intercept)")
    t.near("slope of a perfect line", model[0], 2.0, tip="These points lie exactly on y = 2x + 1.")
    t.near("intercept of a perfect line", model[1], 1.0, tip="intercept = mean_y - slope * mean_x")

    down = fit([0, 1, 2, 3], [10, 8, 6, 4])
    t.near("slope of a falling line", down[0], -2.0, tip="y drops by 2 every step.")
    t.near("intercept of a falling line", down[1], 10.0)

    ref = statistics.linear_regression(XS, YS)
    noisy = fit(XS, YS)
    t.near("slope on noisy data", noisy[0], ref.slope,
           tip="slope = sum((x-mx)*(y-my)) / sum((x-mx)**2)")
    t.near("intercept on noisy data", noisy[1], ref.intercept)

    t.raises("fit_line when every x is the same", lambda: fit([3, 3, 3], [1, 2, 3]), ValueError,
             "No variation in x means no slope can be found.")
    t.raises("fit_line with different lengths", lambda: fit([1, 2, 3], [1, 2]), ValueError,
             "Every x needs a matching y.")

    t.near("predict", pred((2, 1), 10), 21, tip="slope * x + intercept")
    t.near("predict at zero gives the intercept", pred((3.5, -2), 0), -2)

    exact = (2.0, 1.0)
    got = res(exact, [1, 2, 3], [3, 5, 8])
    t.eq("residuals count", len(got), 3, "One residual per point.")
    for g, w, i in zip(got, [0.0, 0.0, 1.0], range(3)):
        t.near(f"residual {i}", g, w, tip="residual = actual y - predicted y")

    t.near("r_squared of a perfect fit", r2(model, [1, 2, 3, 4, 5], [3, 5, 7, 9, 11]), 1.0)
    t.near("r_squared on noisy data", r2(noisy, XS, YS), statistics.correlation(XS, YS) ** 2,
           tip="For a straight line, R squared equals the correlation squared.")

    ref_model = (ref.slope, ref.intercept)
    ref_res = [y - (ref.slope * x + ref.intercept) for x, y in zip(XS, YS)]
    want_rmse = (sum(r * r for r in ref_res) / len(ref_res)) ** 0.5
    t.near("rmse", rm(ref_model, XS, YS), want_rmse,
           tip="Square each residual, take the MEAN, then the square root.")
    t.near("rmse of a perfect fit", rm(model, [1, 2, 3, 4, 5], [3, 5, 7, 9, 11]), 0.0)
