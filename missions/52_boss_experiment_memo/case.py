META = {
    "title": "BOSS CASE: The Experiment Memo",
    "chapter": 11,
    "kind": "boss",
    "needs": ["numpy", "pandas", "scipy"],
    "concepts": ["experiment analysis", "sample ratio mismatch", "guardrail metric",
                 "multiple comparisons", "Bonferroni", "peeking", "decision memo"],
    "story": (
        "The checkout experiment finished: 8,100 users, two groups, two metrics. The "
        "product manager has already written 'B wins!' in the team channel, after checking "
        "the dashboard every morning for ten days. Your memo decides whether B ships. Check "
        "that the experiment itself is sound, test BOTH metrics fairly, correct for "
        "testing two things at once, and prove with a simulation why checking every "
        "morning was a problem."
    ),
    "predict": {
        "code": "# You test 20 metrics that B truly does NOT change, each at alpha = 0.05.\n# Roughly how many will come out 'significant' anyway? (a whole number)",
        "answer": "1",
        "explain": (
            "Each test has a 5% false-alarm rate, and 20 x 0.05 = 1. Test enough things and "
            "something always 'wins'. That is why, with several metrics, you divide alpha by "
            "the number of tests (Bonferroni), or name ONE primary metric in advance."
        ),
    },
    "hints": [
        "srm_check: counts = df['group'].value_counts().sort_index(); stats.chisquare(counts, "
        "[len(df) / 2] * 2).pvalue; ok when p >= alpha (alpha = 0.001 is standard for SRM). "
        "conversion_test: the pooled two-proportion test from Case 51 on each group's sum "
        "and count of 'converted'. revenue_test: Welch's t-test on the per-user revenue.",
        "bonferroni: {name: p < alpha / len(pvalues)}. simulate_peeking: both groups at a 10% "
        "rate; each day add users_per_day users per group; run the z-test on the running totals "
        "after EACH day. 'Peeking' counts a false positive if ANY day hits p < alpha; 'single' "
        "looks only at the last day. Return the two rates.",
    ],
    "variants": [
        {"id": "vectorised_peeking", "label": "Simulate every A/A test at once with cumsum, no loop over simulations",
         "require": ["cumsum("], "bonus": 20,
         "hint": "draws = rng.random((n_sims, days, users_per_day)) < 0.10; daily = draws.sum(axis=2); "
                 "running = daily.cumsum(axis=1). Now every z-test for every day of every simulation "
                 "is one array expression.",
         "example": '''
import numpy as np
import pandas as pd
from scipy import stats


def summary_by_group(df):
    g = df.groupby("group")
    return pd.DataFrame({"users": g.size(), "conversion_rate": g["converted"].mean(),
                         "revenue_per_user": g["revenue"].mean()})


def srm_check(df, alpha=0.001):
    counts = df["group"].value_counts().sort_index()
    p = float(stats.chisquare(counts.values, [len(df) / 2] * 2).pvalue)
    return {"p_value": p, "ok": p >= alpha}


def _z_test(conv_a, n_a, conv_b, n_b):
    pooled = (conv_a + conv_b) / (n_a + n_b)
    se = np.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    z = (conv_b / n_b - conv_a / n_a) / se
    return 2 * stats.norm.sf(np.abs(z))


def conversion_test(df):
    g = df.groupby("group")["converted"].agg(["sum", "count"])
    ra = g.loc["A", "sum"] / g.loc["A", "count"]
    rb = g.loc["B", "sum"] / g.loc["B", "count"]
    p = _z_test(g.loc["A", "sum"], g.loc["A", "count"], g.loc["B", "sum"], g.loc["B", "count"])
    return {"rate_a": float(ra), "rate_b": float(rb),
            "lift_pct": float((rb - ra) / ra * 100), "p_value": float(p)}


def revenue_test(df):
    a = df.loc[df["group"] == "A", "revenue"]
    b = df.loc[df["group"] == "B", "revenue"]
    p = stats.ttest_ind(a, b, equal_var=False).pvalue
    return {"a": float(a.mean()), "b": float(b.mean()), "p_value": float(p)}


def bonferroni(pvalues, alpha=0.05):
    return {name: p < alpha / len(pvalues) for name, p in pvalues.items()}


def simulate_peeking(n_sims, days, users_per_day, seed, alpha=0.05):
    rng = np.random.default_rng(seed)
    a = (rng.random((n_sims, days, users_per_day)) < 0.10).sum(axis=2).cumsum(axis=1)
    b = (rng.random((n_sims, days, users_per_day)) < 0.10).sum(axis=2).cumsum(axis=1)
    n = users_per_day * np.arange(1, days + 1)
    pooled = (a + b) / (2 * n)
    se = np.sqrt(pooled * (1 - pooled) * 2 / n)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(se > 0, (b / n - a / n) / se, 0.0)
    p = 2 * stats.norm.sf(np.abs(z))
    return float((p < alpha).any(axis=1).mean()), float((p[:, -1] < alpha).mean())


def memo(df, alpha=0.05):
    srm = srm_check(df)
    conv = conversion_test(df)
    rev = revenue_test(df)
    sig = bonferroni({"conversion": conv["p_value"], "revenue": rev["p_value"]}, alpha)
    revenue_hurt = sig["revenue"] and rev["b"] < rev["a"]
    if not srm["ok"]:
        decision = "investigate"
    elif sig["conversion"] and conv["lift_pct"] > 0 and not revenue_hurt:
        decision = "ship B"
    elif (sig["conversion"] and conv["lift_pct"] < 0) or revenue_hurt:
        decision = "do not ship"
    else:
        decision = "keep testing"
    return {"srm_ok": srm["ok"], "conversion": conv, "revenue": rev,
            "significant": sig, "decision": decision}
'''},
    ],
    "review": [
        {"q": "What is a sample ratio mismatch (SRM), and why check it first?",
         "a": "When the groups' sizes differ from the planned split by more than chance allows. It means the randomisation or logging is broken, so no result can be trusted until it is explained."},
        {"q": "What is a guardrail metric?",
         "a": "A metric you are not trying to improve but must not damage, like revenue or page speed. B can only ship if the guardrails are not significantly worse."},
        {"q": "Why does checking an A/B test every day inflate false positives?",
         "a": "Each look is another chance for noise to cross the threshold. With 10 looks at alpha 0.05, about 1 in 5 A/A tests 'wins' at some point."},
        {"q": "What does the Bonferroni correction do?",
         "a": "With k tests, it requires p < alpha / k for each, which keeps the chance of ANY false alarm at about alpha."},
    ],
}

LESSON = """
BOSS CASE - The Experiment Memo
===============================

One row per user:  group ("A" or "B"), converted (0 or 1), revenue (0 if they
did not buy). Analysing an experiment properly is a checklist, done in order.

1. Is the experiment itself healthy? The SRM check
--------------------------------------------------
The plan was a 50/50 split. You got 4,000 and 4,100 users. Is that luck, or is
something broken (a bug dropping some users from one group, say)?

    counts = df["group"].value_counts().sort_index()
    stats.chisquare(counts, [len(df) / 2, len(df) / 2]).pvalue

A tiny p-value (below 0.001 is the usual threshold) is a SAMPLE RATIO
MISMATCH. Stop there. A broken split means no other number can be trusted:
"investigate". Real companies catch serious bugs this way.

2. The primary metric: conversion
---------------------------------
The two-proportion z-test from Case 51, on each group's conversions and users.

3. The guardrail: revenue per user
----------------------------------
B is trying to improve conversion. Revenue is a GUARDRAIL: we do not need it to
go up, but B must not damage it. Per-user revenue is mostly zeros plus a few
large purchases, so compare the means with Welch's t-test (Case 50). It is robust
enough at these sample sizes.

4. You ran two tests: correct for it
------------------------------------
Every test is a 5% lottery ticket for a false alarm. Two tests give roughly a
10% chance that one "wins" by luck. Bonferroni keeps the overall risk at 5%:

    significant if p < alpha / number_of_tests        here: p < 0.025

5. The decision rule (written down BEFORE looking)
--------------------------------------------------
    SRM failed                                            -> "investigate"
    conversion significantly UP, revenue not significantly worse -> "ship B"
    conversion significantly DOWN, or revenue significantly worse -> "do not ship"
    otherwise                                             -> "keep testing"

6. Why the daily dashboard was a problem: prove it
--------------------------------------------------
Simulate A/A tests, where both groups are IDENTICAL, so any "win" is a false alarm:

    each day: add users to both groups, rerun the z-test on the running totals
    "peeking": did ANY day show p < 0.05?
    "single":  was the LAST day p < 0.05?

Single looks give about 5% false alarms, as promised. Ten daily peeks give
nearly 20%. Checking the dashboard every morning and stopping on the first good
day quadruples your false-positive rate. Fix the sample size in advance, then look once.

YOUR CASE
---------
    summary_by_group(df)   -> DataFrame indexed by group: users, conversion_rate,
                              revenue_per_user
    srm_check(df, alpha=0.001)   -> {"p_value", "ok"} (ok when p >= alpha)
    conversion_test(df)    -> {"rate_a", "rate_b", "lift_pct", "p_value"}
    revenue_test(df)       -> {"a", "b", "p_value"}: mean revenue per user, Welch's test
    bonferroni(pvalues, alpha=0.05) -> {name: True if p < alpha / number_of_tests}
    simulate_peeking(n_sims, days, users_per_day, seed, alpha=0.05)
                           -> (false_positive_rate_peeking, false_positive_rate_single)
    memo(df, alpha=0.05)   -> {"srm_ok", "conversion", "revenue", "significant", "decision"}
"""

SOLUTION = '''import numpy as np
import pandas as pd
from scipy import stats


def summary_by_group(df):
    g = df.groupby("group")
    return pd.DataFrame({"users": g.size(), "conversion_rate": g["converted"].mean(),
                         "revenue_per_user": g["revenue"].mean()})


def srm_check(df, alpha=0.001):
    counts = df["group"].value_counts().sort_index()
    p = float(stats.chisquare(counts.values, [len(df) / 2] * 2).pvalue)
    return {"p_value": p, "ok": p >= alpha}


def _z_test(conv_a, n_a, conv_b, n_b):
    pooled = (conv_a + conv_b) / (n_a + n_b)
    se = np.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    z = (conv_b / n_b - conv_a / n_a) / se
    return 2 * stats.norm.sf(np.abs(z))


def conversion_test(df):
    g = df.groupby("group")["converted"].agg(["sum", "count"])
    ra = g.loc["A", "sum"] / g.loc["A", "count"]
    rb = g.loc["B", "sum"] / g.loc["B", "count"]
    p = _z_test(g.loc["A", "sum"], g.loc["A", "count"], g.loc["B", "sum"], g.loc["B", "count"])
    return {"rate_a": float(ra), "rate_b": float(rb),
            "lift_pct": float((rb - ra) / ra * 100), "p_value": float(p)}


def revenue_test(df):
    a = df.loc[df["group"] == "A", "revenue"]
    b = df.loc[df["group"] == "B", "revenue"]
    p = stats.ttest_ind(a, b, equal_var=False).pvalue
    return {"a": float(a.mean()), "b": float(b.mean()), "p_value": float(p)}


def bonferroni(pvalues, alpha=0.05):
    return {name: p < alpha / len(pvalues) for name, p in pvalues.items()}


def simulate_peeking(n_sims, days, users_per_day, seed, alpha=0.05):
    rng = np.random.default_rng(seed)
    peek_hits = 0
    single_hits = 0
    for _ in range(n_sims):
        conv_a = conv_b = 0
        hit = False
        p = 1.0
        for day in range(1, days + 1):
            conv_a += int((rng.random(users_per_day) < 0.10).sum())
            conv_b += int((rng.random(users_per_day) < 0.10).sum())
            n = users_per_day * day
            p = _z_test(conv_a, n, conv_b, n) if 0 < conv_a + conv_b < 2 * n else 1.0
            if p < alpha:
                hit = True
        peek_hits += hit
        single_hits += p < alpha
    return peek_hits / n_sims, single_hits / n_sims


def memo(df, alpha=0.05):
    srm = srm_check(df)
    conv = conversion_test(df)
    rev = revenue_test(df)
    sig = bonferroni({"conversion": conv["p_value"], "revenue": rev["p_value"]}, alpha)
    revenue_hurt = sig["revenue"] and rev["b"] < rev["a"]
    if not srm["ok"]:
        decision = "investigate"
    elif sig["conversion"] and conv["lift_pct"] > 0 and not revenue_hurt:
        decision = "ship B"
    elif (sig["conversion"] and conv["lift_pct"] < 0) or revenue_hurt:
        decision = "do not ship"
    else:
        decision = "keep testing"
    return {"srm_ok": srm["ok"], "conversion": conv, "revenue": rev,
            "significant": sig, "decision": decision}
'''


def make_users(seed=7, n_a=4000, n_b=4100, pa=0.100, pb=0.118):
    import numpy as np
    import pandas as pd
    rng = np.random.default_rng(seed)
    a_conv = rng.random(n_a) < pa
    b_conv = rng.random(n_b) < pb
    a_rev = np.where(a_conv, rng.gamma(2.0, 15.0, n_a), 0.0).round(2)
    b_rev = np.where(b_conv, rng.gamma(2.0, 15.0, n_b), 0.0).round(2)
    return pd.DataFrame({"user_id": np.arange(1, n_a + n_b + 1),
                         "group": ["A"] * n_a + ["B"] * n_b,
                         "converted": np.concatenate([a_conv, b_conv]).astype(int),
                         "revenue": np.concatenate([a_rev, b_rev])})


def check(m, t):
    import numpy as np
    import pandas as pd
    from scipy import stats
    df = make_users()
    a, b = df[df["group"] == "A"], df[df["group"] == "B"]

    s = t.has(m, "summary_by_group")(df)
    t.ok("summary_by_group must return a DataFrame", isinstance(s, pd.DataFrame), "")
    want = pd.DataFrame({"users": [len(a), len(b)],
                         "conversion_rate": [a["converted"].mean(), b["converted"].mean()],
                         "revenue_per_user": [a["revenue"].mean(), b["revenue"].mean()]},
                        index=pd.Index(["A", "B"], name="group"))
    t.frame("summary_by_group", s, want, tip="One row per group: users, conversion_rate, revenue_per_user.")

    srm = t.has(m, "srm_check")(df)
    p_srm = stats.chisquare([len(a), len(b)], [len(df) / 2] * 2).pvalue
    t.near("srm_check p_value", srm["p_value"], float(p_srm), tip="stats.chisquare(counts, expected equal split)")
    t.eq("srm_check ok on a healthy split", bool(srm["ok"]), True, "4,000 vs 4,100 is within chance.")
    broken = make_users(n_b=4500)
    t.eq("srm_check catches a broken split", bool(m.srm_check(broken)["ok"]), False,
         "4,000 vs 4,500 on a planned 50/50 split is far beyond chance.")

    conv = t.has(m, "conversion_test")(df)
    table = [[a["converted"].sum(), len(a) - a["converted"].sum()],
             [b["converted"].sum(), len(b) - b["converted"].sum()]]
    p_conv = stats.chi2_contingency(table, correction=False)[1]
    t.near("conversion rate_a", conv["rate_a"], a["converted"].mean())
    t.near("conversion rate_b", conv["rate_b"], b["converted"].mean())
    t.near("conversion lift_pct", conv["lift_pct"],
           (b["converted"].mean() - a["converted"].mean()) / a["converted"].mean() * 100)
    t.near("conversion p_value", conv["p_value"], float(p_conv), tip="The pooled two-proportion z-test.")

    rev = t.has(m, "revenue_test")(df)
    p_rev = stats.ttest_ind(a["revenue"], b["revenue"], equal_var=False).pvalue
    t.near("revenue a", rev["a"], a["revenue"].mean())
    t.near("revenue b", rev["b"], b["revenue"].mean())
    t.near("revenue p_value", rev["p_value"], float(p_rev), tip="Welch's t-test on revenue per user.")

    bon = t.has(m, "bonferroni")
    t.eq("bonferroni", bon({"x": 0.03, "y": 0.01}), {"x": False, "y": True},
         "Two tests: each needs p < 0.05 / 2 = 0.025. 0.03 is not enough any more.")
    t.eq("bonferroni with one test", bon({"x": 0.03}), {"x": True}, "One test: the threshold stays 0.05.")

    sim = t.has(m, "simulate_peeking")
    res = sim(2000, 10, 200, 3)
    t.ok("simulate_peeking must return (peeking_rate, single_rate)", isinstance(res, tuple) and len(res) == 2, "")
    peek, single = res
    t.ok(f"one look gives about 5% false alarms (got {single:.3f})", 0.03 <= single <= 0.075,
         "Both groups have the SAME 10% rate, so any significant result is a false alarm.")
    t.ok(f"peeking every day gives far more (got {peek:.3f})", peek > 0.13 and peek > single + 0.07,
         "Count a false alarm if ANY of the daily tests has p < alpha.")

    memo = t.has(m, "memo")(df)
    t.ok("memo must return a dict", isinstance(memo, dict), "")
    t.eq("memo keys", sorted(memo), ["conversion", "decision", "revenue", "significant", "srm_ok"], "")
    t.eq("memo significant", memo["significant"],
         {"conversion": bool(p_conv < 0.025), "revenue": bool(p_rev < 0.025)},
         "Bonferroni across BOTH metrics.")
    t.eq("memo decision", memo["decision"], "ship B",
         "Conversion is significantly up and revenue is not significantly worse.")
    t.eq("memo on a broken split", m.memo(broken)["decision"], "investigate",
         "A sample ratio mismatch overrides everything else.")
    t.eq("memo on a weak result", m.memo(make_users(seed=42))["decision"], "keep testing",
         "Nothing is significant after correction.")
