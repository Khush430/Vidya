# CASE 24: The Spread of Crime
# By hand: no statistics module (that is a remix).


def variance(values, sample=False):
    # Average squared distance from the mean.
    #   sample=False: divide by n        (you have the whole population)
    #   sample=True:  divide by n - 1    (raise ValueError if fewer than 2 values)
    pass   # YOUR CODE HERE


def std_dev(values, sample=False):
    # The square root of the variance.
    pass   # YOUR CODE HERE


def quartiles(values):
    # Return (Q1, Q2, Q3).
    #   Q2 = median of everything
    #   Q1 = median of the LOWER half, Q3 = median of the UPPER half
    #   For an odd count, leave the middle value out of both halves.
    pass   # YOUR CODE HERE


def iqr_outliers(values):
    # Values below Q1 - 1.5*IQR or above Q3 + 1.5*IQR, in their original order.
    # IQR = Q3 - Q1
    pass   # YOUR CODE HERE


def z_scores(values):
    # (x - mean) / population std  for every x, each rounded to 2 dp.
    pass   # YOUR CODE HERE
