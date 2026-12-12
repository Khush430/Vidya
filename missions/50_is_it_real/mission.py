# CASE 50: Is It Real, or Just Luck?
# a = response times under the OLD procedure, b = under the NEW one.

import numpy as np
from scipy import stats


def welch_t(a, b):
    # (t statistic, two-sided p-value) from Welch's t-test.
    pass   # YOUR CODE HERE


def permutation_test(a, b, n_perm, seed):
    # Two-sided permutation p-value, with rng = np.random.default_rng(seed):
    #   observed = |mean(a) - mean(b)|
    #   n_perm times: shuffle a and b pooled together, split into the first
    #                 len(a) values and the rest, record |gap|
    #   p = (number of shuffled gaps >= observed + 1) / (n_perm + 1)
    pass   # YOUR CODE HERE


def effect_size(a, b):
    # Cohen's d = (mean_a - mean_b) / pooled_sd
    #   pooled_sd = sqrt(((na-1)*var_a + (nb-1)*var_b) / (na + nb - 2)), ddof=1 variances
    pass   # YOUR CODE HERE


def size_label(d):
    # Using the SIZE of d: < 0.2 "negligible", < 0.5 "small",
    # < 0.8 "medium", otherwise "large".
    pass   # YOUR CODE HERE


def compare(a, b, alpha=0.05):
    # {"mean_a", "mean_b", "difference" (mean_a - mean_b), "p_value" (Welch),
    #  "significant" (p_value < alpha), "effect_size" (d), "effect" (its label)}
    pass   # YOUR CODE HERE
