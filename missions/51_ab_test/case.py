META = {
    "title": "The A/B Test",
    "chapter": 11,
    "kind": "case",
    "needs": ["scipy"],
    "concepts": ["A/B testing", "conversion rate", "lift", "two-proportion z-test",
                 "statistical power", "sample size"],
    "story": (
        "The grocery app tested a new checkout button. Version A, the old one, converted "
        "480 of 5,000 visitors. Version B converted 560 of 5,000. Product wants to ship B "
        "today. Before anyone does: is the lift real? And next time, how many visitors "
        "should the test run for BEFORE anyone looks at the result?"
    ),
    "predict": {
        "code": "# A: 480 / 5000 convert (9.6%)\n# B: 560 / 5000 convert (11.2%)\n# What is B's RELATIVE lift over A, as a whole-number percentage?",
        "answer": "17",
        "explain": (
            "Relative lift = (11.2 - 9.6) / 9.6 = 0.1667, so about 17%. The ABSOLUTE difference "
            "is only 1.6 percentage points. Both are correct, and they sound very different: "
            "'17% better' versus 'up 1.6 points'. Always say which one you mean."
        ),
    },
    "hints": [
        "conversion_rate = conversions / visitors. lift = (rate_b - rate_a) / rate_a * 100. "
        "two_proportion_z: pooled = (conv_a + conv_b) / (n_a + n_b); se = sqrt(pooled * (1 - pooled) * "
        "(1 / n_a + 1 / n_b)); z = (rate_b - rate_a) / se; p = 2 * stats.norm.sf(abs(z)).",
        "sample_size_per_group: p1 = base_rate, p2 = p1 * (1 + min_lift_pct / 100), pbar = (p1 + p2) / 2, "
        "z_a = norm.ppf(1 - alpha / 2), z_b = norm.ppf(power); n = ((z_a * sqrt(2 * pbar * (1 - pbar)) + "
        "z_b * sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2) / (p2 - p1) ** 2, rounded UP.",
    ],
    "variants": [
        {"id": "chi2", "label": "Get the p-value from a chi-square test on the 2x2 table",
         "require": ["chi2_contingency("], "forbid": ["norm.sf("], "bonus": 15,
         "hint": "table = [[conv_a, n_a - conv_a], [conv_b, n_b - conv_b]]; "
                 "stats.chi2_contingency(table, correction=False). Its chi-square is exactly z squared, "
                 "so z = sign(rate_b - rate_a) * sqrt(chi2).",
         "example": '''
import math
from scipy import stats


def conversion_rate(conversions, visitors):
    return conversions / visitors


def lift(rate_a, rate_b):
    return (rate_b - rate_a) / rate_a * 100


def two_proportion_z(conv_a, n_a, conv_b, n_b):
    table = [[conv_a, n_a - conv_a], [conv_b, n_b - conv_b]]
    chi2, p, _dof, _expected = stats.chi2_contingency(table, correction=False)
    sign = 1 if conv_b / n_b >= conv_a / n_a else -1
    return sign * math.sqrt(chi2), float(p)


def sample_size_per_group(base_rate, min_lift_pct, alpha=0.05, power=0.8):
    p1 = base_rate
    p2 = p1 * (1 + min_lift_pct / 100)
    pbar = (p1 + p2) / 2
    z_a = stats.norm.ppf(1 - alpha / 2)
    z_b = stats.norm.ppf(power)
    top = (z_a * math.sqrt(2 * pbar * (1 - pbar)) + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return math.ceil(top / (p2 - p1) ** 2)


def ab_decision(conv_a, n_a, conv_b, n_b, alpha=0.05):
    ra, rb = conversion_rate(conv_a, n_a), conversion_rate(conv_b, n_b)
    z, p = two_proportion_z(conv_a, n_a, conv_b, n_b)
    significant = p < alpha
    if significant and rb > ra:
        decision = "ship B"
    elif significant and rb < ra:
        decision = "keep A"
    else:
        decision = "keep testing"
    return {"rate_a": ra, "rate_b": rb, "lift_pct": lift(ra, rb), "z": z, "p_value": p,
            "significant": significant, "decision": decision}
'''},
        {"id": "erfc", "label": "Turn z into a p-value with math.erfc, no scipy for that step",
         "require": ["erfc("], "forbid": ["norm.sf("], "bonus": 10,
         "hint": "For a standard normal, the two-sided p-value is math.erfc(abs(z) / math.sqrt(2)). "
                 "That is exactly what scipy computes underneath.",
         "example": '''
import math
from scipy import stats


def conversion_rate(conversions, visitors):
    return conversions / visitors


def lift(rate_a, rate_b):
    return (rate_b - rate_a) / rate_a * 100


def two_proportion_z(conv_a, n_a, conv_b, n_b):
    ra, rb = conv_a / n_a, conv_b / n_b
    pooled = (conv_a + conv_b) / (n_a + n_b)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    z = (rb - ra) / se
    return z, math.erfc(abs(z) / math.sqrt(2))


def sample_size_per_group(base_rate, min_lift_pct, alpha=0.05, power=0.8):
    p1 = base_rate
    p2 = p1 * (1 + min_lift_pct / 100)
    pbar = (p1 + p2) / 2
    z_a = stats.norm.ppf(1 - alpha / 2)
    z_b = stats.norm.ppf(power)
    top = (z_a * math.sqrt(2 * pbar * (1 - pbar)) + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return math.ceil(top / (p2 - p1) ** 2)


def ab_decision(conv_a, n_a, conv_b, n_b, alpha=0.05):
    ra, rb = conversion_rate(conv_a, n_a), conversion_rate(conv_b, n_b)
    z, p = two_proportion_z(conv_a, n_a, conv_b, n_b)
    significant = p < alpha
    if significant and rb > ra:
        decision = "ship B"
    elif significant and rb < ra:
        decision = "keep A"
    else:
        decision = "keep testing"
    return {"rate_a": ra, "rate_b": rb, "lift_pct": lift(ra, rb), "z": z, "p_value": p,
            "significant": significant, "decision": decision}
'''},
    ],
    "review": [
        {"q": "What is the difference between absolute and relative lift?",
         "a": "Absolute: rate_b - rate_a (e.g. +1.6 percentage points). Relative: that difference divided by rate_a (e.g. +17%). Always say which."},
        {"q": "What is statistical power?",
         "a": "The probability that a test detects a real effect of a given size. 80% power means a real lift that big is missed 20% of the time."},
        {"q": "Why decide the sample size BEFORE the test starts?",
         "a": "Stopping as soon as the result looks good inflates false positives. Fix n in advance from the smallest lift worth detecting, then look once."},
        {"q": "Why do small lifts need enormous samples?",
         "a": "Required n grows with 1 / (difference squared). Halving the lift you want to detect needs about four times the visitors."},
    ],
}

LESSON = """
LESSON 51 - A/B testing
=======================

An A/B test is a controlled experiment. Visitors are RANDOMLY split: half see
version A (the current one), half see B (the change). Randomisation is what
makes it fair: any difference between the groups is either B's effect or luck,
because nothing else differs on average.

The numbers
-----------
    rate_a = conv_a / n_a              480 / 5000 = 9.6%
    rate_b = conv_b / n_b              560 / 5000 = 11.2%

    absolute difference   11.2 - 9.6         = +1.6 percentage points
    relative lift         (11.2 - 9.6) / 9.6  = +16.7%

Both are true, and "+17%" sounds much more exciting than "+1.6 points". Say
which one you mean.

Is it real? The two-proportion z-test
-------------------------------------
Under the null hypothesis (B does nothing), both groups share ONE rate, so pool them:

    pooled = (conv_a + conv_b) / (n_a + n_b)
    se     = sqrt(pooled * (1 - pooled) * (1/n_a + 1/n_b))
    z      = (rate_b - rate_a) / se          the gap, measured in standard errors
    p      = 2 * stats.norm.sf(abs(z))       two-sided: B could be better OR worse

norm.sf(z) is the area of the bell curve beyond z: how surprising it would be
under the null. It is the same test as a chi-square on the 2x2 table, just
written another way (the remix proves it).

Power and sample size: decide BEFORE you start
----------------------------------------------
POWER is the chance of detecting a real effect if it exists. The usual standard
is 80% power at alpha = 0.05. To detect a relative lift L on a base rate p1:

    p2   = p1 * (1 + L / 100)
    pbar = (p1 + p2) / 2
    n per group = ( z_a * sqrt(2 * pbar * (1 - pbar))
                  + z_b * sqrt(p1 * (1 - p1) + p2 * (1 - p2)) ) ** 2  /  (p2 - p1) ** 2

    with z_a = norm.ppf(1 - alpha / 2) and z_b = norm.ppf(power), rounded UP.

For a 10% base rate and a 10% relative lift, that is about 14,750 visitors PER
GROUP. Halve the lift you care about and you need roughly four times more
(1 / difference squared). This is why tiny "improvements" are so expensive to prove.

The decision rule
-----------------
    significant and B better   ->  "ship B"
    significant and B worse    ->  "keep A"
    not significant            ->  "keep testing" (or stop, if the planned n was reached)

YOUR CASE
---------
    conversion_rate(conversions, visitors)          -> the rate
    lift(rate_a, rate_b)                            -> relative lift in %
    two_proportion_z(conv_a, n_a, conv_b, n_b)      -> (z, two-sided p); z > 0 when B is better
    sample_size_per_group(base_rate, min_lift_pct, alpha=0.05, power=0.8)
                                                    -> visitors needed per group (an int)
    ab_decision(conv_a, n_a, conv_b, n_b, alpha=0.05)
                                                    -> {"rate_a", "rate_b", "lift_pct", "z",
                                                        "p_value", "significant", "decision"}
"""

SOLUTION = '''import math
from scipy import stats


def conversion_rate(conversions, visitors):
    return conversions / visitors


def lift(rate_a, rate_b):
    return (rate_b - rate_a) / rate_a * 100


def two_proportion_z(conv_a, n_a, conv_b, n_b):
    ra, rb = conv_a / n_a, conv_b / n_b
    pooled = (conv_a + conv_b) / (n_a + n_b)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    z = (rb - ra) / se
    return z, float(2 * stats.norm.sf(abs(z)))


def sample_size_per_group(base_rate, min_lift_pct, alpha=0.05, power=0.8):
    p1 = base_rate
    p2 = p1 * (1 + min_lift_pct / 100)
    pbar = (p1 + p2) / 2
    z_a = stats.norm.ppf(1 - alpha / 2)
    z_b = stats.norm.ppf(power)
    top = (z_a * math.sqrt(2 * pbar * (1 - pbar)) + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return math.ceil(top / (p2 - p1) ** 2)


def ab_decision(conv_a, n_a, conv_b, n_b, alpha=0.05):
    ra, rb = conversion_rate(conv_a, n_a), conversion_rate(conv_b, n_b)
    z, p = two_proportion_z(conv_a, n_a, conv_b, n_b)
    significant = p < alpha
    if significant and rb > ra:
        decision = "ship B"
    elif significant and rb < ra:
        decision = "keep A"
    else:
        decision = "keep testing"
    return {"rate_a": ra, "rate_b": rb, "lift_pct": lift(ra, rb), "z": z, "p_value": p,
            "significant": significant, "decision": decision}
'''


def check(m, t):
    import math
    from scipy import stats

    t.near("conversion_rate", t.has(m, "conversion_rate")(480, 5000), 0.096)
    t.near("lift", t.has(m, "lift")(0.096, 0.112), 16.6666667, tol=1e-4,
           tip="RELATIVE lift: (rate_b - rate_a) / rate_a * 100")
    t.near("a negative lift", m.lift(0.10, 0.09), -10.0, tol=1e-9)

    zt = t.has(m, "two_proportion_z")
    res = zt(480, 5000, 560, 5000)
    t.ok("two_proportion_z must return (z, p)", isinstance(res, tuple) and len(res) == 2, "")
    z, p = res
    chi2, p_ref, _d, _e = stats.chi2_contingency([[480, 4520], [560, 4440]], correction=False)
    t.near("z statistic", z, math.sqrt(chi2), tol=1e-6, tip="(rate_b - rate_a) / pooled standard error")
    t.near("p-value", p, float(p_ref), tol=1e-9, tip="Two-sided: 2 * stats.norm.sf(abs(z))")
    z2, _ = zt(560, 5000, 480, 5000)
    t.ok("z is NEGATIVE when B is worse", z2 < 0, "z = (rate_b - rate_a) / se keeps the sign.")

    n = t.has(m, "sample_size_per_group")(0.10, 10)
    t.eq("sample_size_per_group(0.10, 10%)", n, 14751,
         "Use the formula from the lesson exactly, and round UP with math.ceil.")
    small = m.sample_size_per_group(0.10, 5)
    t.ok(f"half the lift needs about 4x the visitors (got {small} vs {n})", 3.5 < small / n < 4.3,
         "n grows with 1 / (difference squared).")
    t.ok("more power needs more visitors", m.sample_size_per_group(0.10, 10, power=0.9) > n, "")

    d = t.has(m, "ab_decision")(480, 5000, 560, 5000)
    t.ok("ab_decision must return a dict", isinstance(d, dict), "")
    t.eq("ab_decision keys", sorted(d),
         ["decision", "lift_pct", "p_value", "rate_a", "rate_b", "significant", "z"], "")
    t.eq("ab_decision: a real improvement", d["decision"], "ship B", "Significant, and B is better.")
    t.eq("ab_decision: a real decline", m.ab_decision(560, 5000, 480, 5000)["decision"], "keep A",
         "Significant, but B is WORSE.")
    t.eq("ab_decision: too close to call", m.ab_decision(480, 5000, 500, 5000)["decision"], "keep testing",
         "9.6% against 10.0% is not significant at this size.")
