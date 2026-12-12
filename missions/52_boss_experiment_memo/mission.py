# BOSS CASE: The Experiment Memo
# df: one row per user, with columns user_id, group ("A" or "B"),
#     converted (0/1) and revenue (0 when they did not buy).

import numpy as np
import pandas as pd
from scipy import stats


def summary_by_group(df):
    # DataFrame indexed by group, with columns users, conversion_rate, revenue_per_user.
    pass   # YOUR CODE HERE


def srm_check(df, alpha=0.001):
    # Sample ratio mismatch: chi-square of the group sizes against a 50/50 split.
    # Return {"p_value": p, "ok": p >= alpha}
    pass   # YOUR CODE HERE


def conversion_test(df):
    # {"rate_a", "rate_b", "lift_pct" (relative, %), "p_value" (two-proportion z-test)}
    pass   # YOUR CODE HERE


def revenue_test(df):
    # {"a": mean revenue per user in A, "b": ... in B, "p_value": Welch's t-test}
    pass   # YOUR CODE HERE


def bonferroni(pvalues, alpha=0.05):
    # pvalues is a dict {name: p}. Return {name: p < alpha / number_of_tests}
    pass   # YOUR CODE HERE


def simulate_peeking(n_sims, days, users_per_day, seed, alpha=0.05):
    # n_sims A/A tests: BOTH groups convert at 10%. Each day add users_per_day
    # users to each group and run the z-test on the running totals.
    # Return (share of tests significant on ANY day, share significant on the LAST day).
    pass   # YOUR CODE HERE


def memo(df, alpha=0.05):
    # {"srm_ok": bool, "conversion": conversion_test(df), "revenue": revenue_test(df),
    #  "significant": bonferroni over {"conversion": p, "revenue": p},
    #  "decision": "investigate" | "ship B" | "do not ship" | "keep testing"}
    # (rules in the lesson)
    pass   # YOUR CODE HERE
