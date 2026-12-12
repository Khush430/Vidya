META = {
    "title": "Is It Real, or Just Luck?",
    "chapter": 11,
    "kind": "case",
    "needs": ["numpy", "scipy"],
    "concepts": ["hypothesis test", "null hypothesis", "p-value", "t-test",
                 "permutation test", "effect size", "significance"],
    "story": (
        "A district tried a new dispatch procedure. Its 40 calls averaged 26 minutes, "
        "against 30 under the old one. The Superintendent wants to roll it out everywhere. "
        "Before she does: could a 4-minute gap like that appear by pure luck, with no real "
        "difference at all? You will answer it two ways: with a formula, and with brute "
        "force by shuffling."
    ),
    "predict": {
        "code": "# A test gives p = 0.03.\n# Is that the probability that the new procedure does NOT work? (yes / no)",
        "answer": "no",
        "explain": (
            "A p-value is the probability of seeing a difference AT LEAST this big IF there were "
            "really no difference. It is a statement about the data, assuming no effect, not "
            "the probability that the hypothesis is true. Small p means 'this would be "
            "surprising if nothing were going on'. That is the most misunderstood number in science."
        ),
    },
    "hints": [
        "welch_t: r = stats.ttest_ind(a, b, equal_var=False); return (float(r.statistic), "
        "float(r.pvalue)). permutation_test: observed = abs(mean(a) - mean(b)); pool everything; "
        "n_perm times: shuffle with rng.permutation, split into the first len(a) and the rest, "
        "and count when the shuffled gap is >= observed. p = (count + 1) / (n_perm + 1).",
        "effect_size (Cohen's d): (mean_a - mean_b) / pooled_sd, where pooled_sd = sqrt(((na - 1) * "
        "var_a + (nb - 1) * var_b) / (na + nb - 2)), with ddof=1 variances. size_label: "
        "under 0.2 'negligible', under 0.5 'small', under 0.8 'medium', otherwise 'large' "
        "(use the size of d, ignoring its sign).",
    ],
    "variants": [
        {"id": "manual_welch", "label": "Compute Welch's t, its degrees of freedom and the p-value by hand",
         "require": ["t.sf("], "forbid": ["ttest_ind"], "bonus": 20,
         "hint": "t = (ma - mb) / sqrt(va / na + vb / nb). Welch's df = (va/na + vb/nb)**2 / "
                 "((va/na)**2/(na-1) + (vb/nb)**2/(nb-1)). Two-sided p = 2 * stats.t.sf(abs(t), df).",
         "example": '''
import numpy as np
from scipy import stats


def welch_t(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    t_stat = (a.mean() - b.mean()) / np.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    return float(t_stat), float(2 * stats.t.sf(abs(t_stat), df))


def permutation_test(a, b, n_perm, seed):
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    observed = abs(a.mean() - b.mean())
    pooled = np.concatenate([a, b])
    count = 0
    for _ in range(n_perm):
        shuffled = rng.permutation(pooled)
        gap = abs(shuffled[:len(a)].mean() - shuffled[len(a):].mean())
        if gap >= observed:
            count += 1
    return (count + 1) / (n_perm + 1)


def effect_size(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    na, nb = len(a), len(b)
    pooled = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2))
    return float((a.mean() - b.mean()) / pooled)


def size_label(d):
    d = abs(d)
    if d < 0.2:
        return "negligible"
    if d < 0.5:
        return "small"
    if d < 0.8:
        return "medium"
    return "large"


def compare(a, b, alpha=0.05):
    t_stat, p = welch_t(a, b)
    d = effect_size(a, b)
    return {"mean_a": float(np.mean(a)), "mean_b": float(np.mean(b)),
            "difference": float(np.mean(a) - np.mean(b)), "p_value": p,
            "significant": p < alpha, "effect_size": d, "effect": size_label(d)}
'''},
        {"id": "vectorised_shuffles", "label": "Run every shuffle at once with rng.permuted on a 2D array",
         "require": ["permuted("], "bonus": 15,
         "hint": "grid = np.tile(pooled, (n_perm, 1)); shuffled = rng.permuted(grid, axis=1) "
                 "shuffles every row independently. Then the gaps for all rows come from two "
                 ".mean(axis=1) calls.",
         "example": '''
import numpy as np
from scipy import stats


def welch_t(a, b):
    r = stats.ttest_ind(a, b, equal_var=False)
    return float(r.statistic), float(r.pvalue)


def permutation_test(a, b, n_perm, seed):
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    observed = abs(a.mean() - b.mean())
    pooled = np.concatenate([a, b])
    shuffled = rng.permuted(np.tile(pooled, (n_perm, 1)), axis=1)
    gaps = np.abs(shuffled[:, :len(a)].mean(axis=1) - shuffled[:, len(a):].mean(axis=1))
    return (int((gaps >= observed).sum()) + 1) / (n_perm + 1)


def effect_size(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    na, nb = len(a), len(b)
    pooled = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2))
    return float((a.mean() - b.mean()) / pooled)


def size_label(d):
    d = abs(d)
    if d < 0.2:
        return "negligible"
    if d < 0.5:
        return "small"
    if d < 0.8:
        return "medium"
    return "large"


def compare(a, b, alpha=0.05):
    t_stat, p = welch_t(a, b)
    d = effect_size(a, b)
    return {"mean_a": float(np.mean(a)), "mean_b": float(np.mean(b)),
            "difference": float(np.mean(a) - np.mean(b)), "p_value": p,
            "significant": p < alpha, "effect_size": d, "effect": size_label(d)}
'''},
    ],
    "review": [
        {"q": "What is a p-value, precisely?",
         "a": "The probability of seeing a result at least as extreme as yours IF the null hypothesis (no real effect) were true."},
        {"q": "Why is 'statistically significant' not the same as 'important'?",
         "a": "With enough data, a tiny, useless difference can be significant. Always report the effect size too."},
        {"q": "What does a permutation test do?",
         "a": "It shuffles the group labels many times to see how big a difference random labelling produces, then asks how often chance beats the real difference."},
        {"q": "Why use Welch's t-test rather than the classic Student's t-test?",
         "a": "Welch's does not assume both groups have the same spread. It is safer and loses almost nothing when they do."},
    ],
}

LESSON = """
LESSON 50 - Is it real, or just luck?
=====================================

The logic of every hypothesis test
----------------------------------
1. Assume the boring explanation, the NULL HYPOTHESIS: "there is no real
   difference; the new procedure does nothing".
2. Ask: if that were true, how often would luck alone produce a gap as big as
   the one I saw? That probability is the P-VALUE.
3. If it would be rare (p below a threshold, usually 0.05), the boring
   explanation looks implausible, and you call the result statistically significant.

Real life: a coin lands heads 9 times out of 10. If it were fair, that would
happen about 1% of the time. You do not KNOW it is biased, but "fair" now looks
like a stretch.

Method 1 - the formula: Welch's t-test
--------------------------------------
    r = stats.ttest_ind(a, b, equal_var=False)
    r.statistic, r.pvalue

The t statistic is "the gap, measured in standard errors". equal_var=False
gives Welch's version, which does not assume both groups are equally spread. Use
it by default.

Method 2 - brute force: the permutation test
--------------------------------------------
If the procedure truly does nothing, the labels "old" and "new" are
meaningless, so shuffling them should not matter. So:

    observed = |mean(a) - mean(b)|
    repeat 5000 times:
        shuffle all the times together, deal them back into two groups
        record the gap
    p = (how often a shuffled gap >= observed, plus 1) / (5000 + 1)

No formula and no assumptions about bell curves: just the logic, run by a
computer. When both methods agree, you can be confident. (The +1 counts the real
data itself as one possible arrangement, so p is never exactly 0.)

The traps everyone falls into
-----------------------------
  * p is NOT the probability that the null is true, and NOT the probability
    you are wrong.
  * p > 0.05 does NOT prove there is no effect. It means you could not tell.
  * SIGNIFICANT does not mean BIG. With a million rows, a 0.1-second difference
    is "significant" and completely useless. Always report the EFFECT SIZE:

        Cohen's d = (mean_a - mean_b) / pooled standard deviation

    roughly: under 0.2 negligible, 0.2 small, 0.5 medium, 0.8 or more large.

Report all three: the difference, the p-value, and the effect size. Then a
reader can judge both "is it real?" and "does it matter?".

YOUR CASE
---------
    welch_t(a, b)                      -> (t statistic, two-sided p-value), Welch's test
    permutation_test(a, b, n_perm, seed)-> the two-sided permutation p-value described above,
                                          with np.random.default_rng(seed)
    effect_size(a, b)                  -> Cohen's d, with ddof=1 variances
    size_label(d)                      -> "negligible", "small", "medium" or "large"
    compare(a, b, alpha=0.05)          -> {"mean_a", "mean_b", "difference", "p_value",
                                           "significant", "effect_size", "effect"}
"""

SOLUTION = '''import numpy as np
from scipy import stats


def welch_t(a, b):
    r = stats.ttest_ind(a, b, equal_var=False)
    return float(r.statistic), float(r.pvalue)


def permutation_test(a, b, n_perm, seed):
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    observed = abs(a.mean() - b.mean())
    pooled = np.concatenate([a, b])
    count = 0
    for _ in range(n_perm):
        shuffled = rng.permutation(pooled)
        gap = abs(shuffled[:len(a)].mean() - shuffled[len(a):].mean())
        if gap >= observed:
            count += 1
    return (count + 1) / (n_perm + 1)


def effect_size(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    na, nb = len(a), len(b)
    pooled = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2))
    return float((a.mean() - b.mean()) / pooled)


def size_label(d):
    d = abs(d)
    if d < 0.2:
        return "negligible"
    if d < 0.5:
        return "small"
    if d < 0.8:
        return "medium"
    return "large"


def compare(a, b, alpha=0.05):
    t_stat, p = welch_t(a, b)
    d = effect_size(a, b)
    return {"mean_a": float(np.mean(a)), "mean_b": float(np.mean(b)),
            "difference": float(np.mean(a) - np.mean(b)), "p_value": p,
            "significant": p < alpha, "effect_size": d, "effect": size_label(d)}
'''


def data():
    import numpy as np
    rng = np.random.default_rng(11)
    old = rng.normal(30, 6, 40).round(1)
    new = rng.normal(26, 6, 40).round(1)
    same_a = rng.normal(30, 6, 40).round(1)
    same_b = rng.normal(30, 6, 40).round(1)
    return old, new, same_a, same_b


def _ref_perm(a, b, n_perm, seed):
    import numpy as np
    rng = np.random.default_rng(seed + 1000)
    observed = abs(a.mean() - b.mean())
    pooled = np.concatenate([a, b])
    sh = rng.permuted(np.tile(pooled, (n_perm, 1)), axis=1)
    gaps = np.abs(sh[:, :len(a)].mean(axis=1) - sh[:, len(a):].mean(axis=1))
    return (int((gaps >= observed).sum()) + 1) / (n_perm + 1)


def check(m, t):
    import numpy as np
    from scipy import stats
    old, new, same_a, same_b = data()

    res = t.has(m, "welch_t")(old, new)
    t.ok("welch_t must return (t, p)", isinstance(res, tuple) and len(res) == 2, "return t_stat, p_value")
    ref = stats.ttest_ind(old, new, equal_var=False)
    t.near("welch_t statistic", res[0], float(ref.statistic), tip="stats.ttest_ind(a, b, equal_var=False)")
    t.near("welch_t p-value", res[1], float(ref.pvalue), tip="equal_var=False gives WELCH's version.")

    perm = t.has(m, "permutation_test")
    p_real = perm(old, new, 4000, 7)
    p_same = perm(same_a, same_b, 4000, 7)
    t.ok("permutation p-values must be between 0 and 1", 0 < p_real <= 1 and 0 < p_same <= 1,
         "p = (count + 1) / (n_perm + 1)")
    t.near("permutation_test on a real difference", p_real, _ref_perm(old, new, 4000, 7), tol=0.02,
           tip="Two-sided: compare ABSOLUTE gaps. Shuffle the pooled values, split at len(a).")
    t.near("permutation_test on no real difference", p_same, _ref_perm(same_a, same_b, 4000, 7),
           tol=0.04, tip="When nothing is going on, shuffled gaps are often as big as the real one.")
    t.near("permutation_test is reproducible", perm(old, new, 4000, 7), p_real, tol=1e-12,
           tip="Create np.random.default_rng(seed) inside the function.")

    d = t.has(m, "effect_size")(old, new)
    na, nb = len(old), len(new)
    pooled = np.sqrt(((na - 1) * old.var(ddof=1) + (nb - 1) * new.var(ddof=1)) / (na + nb - 2))
    t.near("effect_size", d, (old.mean() - new.mean()) / pooled,
           tip="Cohen's d: the difference divided by the pooled std (ddof=1 variances).")

    label = t.has(m, "size_label")
    for val, want in [(0.1, "negligible"), (-0.3, "small"), (0.5, "medium"), (0.79, "medium"),
                      (-1.2, "large"), (0.2, "small")]:
        t.eq(f"size_label({val})", label(val), want, "Use the SIZE of d (abs); 0.2 / 0.5 / 0.8 are the cut-offs.")

    c = t.has(m, "compare")(old, new)
    t.ok("compare must return a dict", isinstance(c, dict), "")
    want_keys = ["difference", "effect", "effect_size", "mean_a", "mean_b", "p_value", "significant"]
    t.eq("compare keys", sorted(c), want_keys, "")
    t.near("compare difference", c["difference"], float(old.mean() - new.mean()))
    t.near("compare p_value", c["p_value"], float(ref.pvalue))
    t.eq("compare significant", bool(c["significant"]), bool(ref.pvalue < 0.05), "p_value < alpha")
    t.eq("compare on no real difference", bool(m.compare(same_a, same_b)["significant"]),
         bool(stats.ttest_ind(same_a, same_b, equal_var=False).pvalue < 0.05))
