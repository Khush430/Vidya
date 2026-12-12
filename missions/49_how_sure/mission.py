# CASE 49: How Sure Are We?

import math
import numpy as np
from scipy import stats


def mean_ci(values, confidence=0.95):
    # (low, high) for the mean, using the t distribution:
    #   mean +/- t_crit * se,  se = std(ddof=1) / sqrt(n),
    #   t_crit = stats.t.ppf((1 + confidence) / 2, df=n - 1)
    pass   # YOUR CODE HERE


def proportion_ci(successes, n, confidence=0.95):
    # (low, high) for a proportion p = successes / n:
    #   p +/- z * sqrt(p * (1 - p) / n),  z = stats.norm.ppf((1 + confidence) / 2)
    pass   # YOUR CODE HERE


def bootstrap_ci(values, n_boot, seed, confidence=0.95):
    # (low, high): resample the values WITH replacement n_boot times (same
    # size each time) using np.random.default_rng(seed), take each resample's
    # mean, and return the matching percentiles of those means.
    pass   # YOUR CODE HERE


def required_sample_size(std, margin, confidence=0.95):
    # The smallest whole n with margin of error <= margin:
    #   ceil((z * std / margin) ** 2)
    pass   # YOUR CODE HERE


def interpret(ci, target):
    # "above" if the whole interval is above target, "below" if the whole
    # interval is below it, otherwise "inconclusive".
    pass   # YOUR CODE HERE
