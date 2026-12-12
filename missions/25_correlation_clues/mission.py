# CASE 25: Correlation Clues
# By hand: no statistics module (that is a remix).


def covariance(xs, ys, sample=False):
    # Average of (x - mean_x) * (y - mean_y) across the pairs.
    # Divide by n, or by n - 1 when sample=True.
    # ValueError if xs and ys have different lengths.
    pass   # YOUR CODE HERE


def correlation(xs, ys):
    # Pearson r = covariance / (std_x * std_y). Always between -1 and +1.
    # ValueError if the lengths differ, or if either list is constant.
    pass   # YOUR CODE HERE


def strength(r):
    # Describe r in words:
    #   size 0.7 or more -> "strong",  0.4 or more -> "moderate",
    #   0.1 or more      -> "weak",    below 0.1   -> just "none"
    # plus the direction, e.g. "strong positive", "weak negative".
    pass   # YOUR CODE HERE


def spearman(xs, ys):
    # Replace each value by its rank (1 = smallest), then return the
    # Pearson correlation of the two lists of ranks. Assume no ties.
    pass   # YOUR CODE HERE
