# CASE 27: The Trend Line
# A "model" here is simply the tuple (slope, intercept).
# By hand: no statistics module (that is a remix).


def fit_line(xs, ys):
    # Least-squares line through the points. Return (slope, intercept).
    #   slope     = sum((x - mean_x) * (y - mean_y)) / sum((x - mean_x) ** 2)
    #   intercept = mean_y - slope * mean_x
    # ValueError if the lengths differ, or if every x is the same.
    pass   # YOUR CODE HERE


def predict(model, x):
    # slope * x + intercept
    pass   # YOUR CODE HERE


def residuals(model, xs, ys):
    # For every point: actual y - predicted y
    pass   # YOUR CODE HERE


def r_squared(model, xs, ys):
    # 1 - SS_res / SS_tot
    #   SS_res = sum of squared residuals
    #   SS_tot = sum((y - mean_y) ** 2)
    pass   # YOUR CODE HERE


def rmse(model, xs, ys):
    # The square root of the MEAN of the squared residuals.
    pass   # YOUR CODE HERE
