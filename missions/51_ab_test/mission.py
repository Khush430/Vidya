# CASE 51: The A/B Test

import math
from scipy import stats


def conversion_rate(conversions, visitors):
    # conversions / visitors
    pass   # YOUR CODE HERE


def lift(rate_a, rate_b):
    # The RELATIVE lift of B over A, in percent: (rate_b - rate_a) / rate_a * 100
    pass   # YOUR CODE HERE


def two_proportion_z(conv_a, n_a, conv_b, n_b):
    # Return (z, p) for the two-proportion z-test:
    #   pooled = (conv_a + conv_b) / (n_a + n_b)
    #   se = sqrt(pooled * (1 - pooled) * (1/n_a + 1/n_b))
    #   z = (rate_b - rate_a) / se          (positive when B is better)
    #   p = two-sided p-value
    pass   # YOUR CODE HERE


def sample_size_per_group(base_rate, min_lift_pct, alpha=0.05, power=0.8):
    # Visitors needed PER GROUP to detect a relative lift of min_lift_pct.
    # Use the formula in the lesson and round UP.
    pass   # YOUR CODE HERE


def ab_decision(conv_a, n_a, conv_b, n_b, alpha=0.05):
    # {"rate_a", "rate_b", "lift_pct", "z", "p_value", "significant", "decision"}
    # decision: "ship B" (significant and B better), "keep A" (significant and
    # B worse), otherwise "keep testing".
    pass   # YOUR CODE HERE
