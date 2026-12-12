META = {
    "title": "The Customer Segments",
    "chapter": 13,
    "kind": "case",
    "needs": ["numpy", "pandas", "sklearn"],
    "concepts": ["segmentation", "feature scaling", "silhouette score", "choosing k",
                 "cluster profiles"],
    "story": (
        "Marketing wants to stop sending every shopper the same leaflet. You have each "
        "customer's visits per month, average basket in pounds, and the share of fresh food "
        "they buy. Find the natural groups, decide HOW MANY there really are, and describe each "
        "in plain words. Then see what happens if you forget to scale the features."
    ),
    "predict": {
        "code": "# Two features: basket size in POUNDS (10 to 120) and fresh share (0.2 to 0.8).\n# k-means measures straight-line distance. With no scaling, which feature\n# will dominate the clusters? (basket / fresh)",
        "answer": "basket",
        "explain": (
            "A gap of 50 pounds dwarfs a gap of 0.5 in fresh share, so distance is almost "
            "entirely about basket size and the fresh-food lovers vanish into other groups. "
            "Distance-based methods (k-means, k-nearest-neighbours) only treat features fairly "
            "once they are all on the same scale."
        ),
    },
    "hints": [
        "scale: StandardScaler().fit_transform(df). fit_kmeans: KMeans(n_clusters=k, n_init=10, "
        "random_state=seed).fit(X). choose_k: for each k, labels = fit_kmeans(X, k, seed).labels_; "
        "score = silhouette_score(X, labels); return the k with the highest score.",
        "profile: df.assign(segment=labels).groupby(\"segment\").mean().round(2), plus a "
        "'customers' column of group sizes. scaling_matters: cluster the SCALED and the RAW "
        "values, and compare each with the truth using adjusted_rand_score.",
    ],
    "variants": [
        {"id": "pipeline", "label": "Cluster with make_pipeline(StandardScaler(), KMeans(...))",
         "require": ["make_pipeline("], "bonus": 10,
         "hint": "A pipeline keeps the scaler and the clustering together, so new customers get "
                 "scaled exactly the same way: pipe.fit_predict(df).",
         "example": '''
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def scale(df):
    return StandardScaler().fit_transform(df)


def fit_kmeans(X, k, seed=0):
    return KMeans(n_clusters=k, n_init=10, random_state=seed).fit(X)


def choose_k(X, ks, seed=0):
    scores = {k: silhouette_score(X, fit_kmeans(X, k, seed).labels_) for k in ks}
    return max(scores, key=scores.get)


def profile(df, labels):
    out = df.assign(segment=labels).groupby("segment").mean().round(2)
    out["customers"] = pd.Series(labels).value_counts().sort_index().values
    return out


def scaling_matters(df, truth, k, seed=0):
    scaled = make_pipeline(StandardScaler(), KMeans(n_clusters=k, n_init=10, random_state=seed))
    raw = KMeans(n_clusters=k, n_init=10, random_state=seed)
    return {"scaled_ari": float(adjusted_rand_score(truth, scaled.fit_predict(df))),
            "unscaled_ari": float(adjusted_rand_score(truth, raw.fit_predict(df.values)))}
'''},
    ],
    "review": [
        {"q": "Why must features be scaled before k-means?",
         "a": "k-means uses distance, so a feature with a big numeric range (pounds) drowns out one with a small range (a share between 0 and 1)."},
        {"q": "What does the silhouette score measure?",
         "a": "For each point, how much closer it is to its own cluster than to the next nearest one, averaged: near 1 means clear, separate clusters; near 0 means overlapping."},
        {"q": "How do you turn clusters into something marketing can use?",
         "a": "Profile them: the average of each feature per cluster, plus its size, then describe each in plain words ('frequent small top-ups', 'big weekly family shop')."},
        {"q": "What is the adjusted Rand index?",
         "a": "A score for how well two groupings agree (1 = identical, around 0 = chance), ignoring what the groups are called."},
    ],
}

LESSON = """
LESSON 61 - Customer segments
=============================

Step 1 - Scale, or the biggest numbers win
------------------------------------------
    visits per month   1 to 20
    basket (pounds)    10 to 120
    fresh share        0.2 to 0.8

k-means measures straight-line distance. A 50-pound gap swamps a 0.5 difference
in fresh share, so without scaling the "fresh food lovers" simply disappear into
other groups. StandardScaler puts every feature in standard-deviation units, so
each gets a fair vote.

    X = StandardScaler().fit_transform(df)

The same applies to every distance-based method: k-nearest-neighbours, support
vector machines, and PCA in the next lesson.

Step 2 - How many segments? The silhouette score
------------------------------------------------
For each customer:
    a = average distance to the others in its OWN cluster
    b = average distance to the members of the NEAREST other cluster
    silhouette = (b - a) / max(a, b)

Near 1: well inside its cluster, far from the others. Near 0: on a border.
Negative: probably in the wrong cluster. Average it over everyone, try several
k, and pick the highest:

    silhouette_score(X, labels)

Unlike inertia, the silhouette does not automatically improve as k grows, so it
can actually point to the right number.

Step 3 - Profile and name them
------------------------------
Clusters are just numbers (0, 1, 2, 3) until you describe them:

    df.assign(segment=labels).groupby("segment").mean()

    segment  visits  basket  fresh_share  customers
    0        4.5     85.2    0.35         120    "big weekly family shop"
    1        16.1    14.0    0.30         120    "daily top-up"
    2        5.0     40.1    0.75         120    "fresh food lovers"
    3        1.5     38.0    0.30         120    "occasional"

That table is the deliverable. Marketing cannot use "cluster 2"; they can use
"fresh food lovers".

Checking against the truth (when you have it)
---------------------------------------------
Here we generated the data, so we know the real groups. adjusted_rand_score
compares two groupings, ignoring what the groups are called: 1.0 is a perfect
match. Real life rarely gives you a truth to check against, which is exactly why
choosing features and scaling with care matters so much.

YOUR CASE
---------
    scale(df)                         -> the features standardised (mean 0, std 1)
    fit_kmeans(X, k, seed=0)          -> a fitted KMeans(n_clusters=k, n_init=10, random_state=seed)
    choose_k(X, ks, seed=0)           -> the k in ks with the highest silhouette score
    profile(df, labels)               -> per-segment feature means (2 dp) plus a 'customers' count
    scaling_matters(df, truth, k, seed=0) -> {"scaled_ari", "unscaled_ari"}
"""

SOLUTION = '''import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler


def scale(df):
    return StandardScaler().fit_transform(df)


def fit_kmeans(X, k, seed=0):
    return KMeans(n_clusters=k, n_init=10, random_state=seed).fit(X)


def choose_k(X, ks, seed=0):
    scores = {k: silhouette_score(X, fit_kmeans(X, k, seed).labels_) for k in ks}
    return max(scores, key=scores.get)


def profile(df, labels):
    out = df.assign(segment=labels).groupby("segment").mean().round(2)
    out["customers"] = pd.Series(labels).value_counts().sort_index().values
    return out


def scaling_matters(df, truth, k, seed=0):
    scaled = fit_kmeans(scale(df), k, seed).labels_
    raw = fit_kmeans(df.values, k, seed).labels_
    return {"scaled_ari": float(adjusted_rand_score(truth, scaled)),
            "unscaled_ari": float(adjusted_rand_score(truth, raw))}
'''


def shoppers(seed=0):
    import numpy as np
    import pandas as pd
    rng = np.random.default_rng(seed)
    specs = [(4.5, 85, 0.35), (16, 14, 0.30), (5, 40, 0.75), (1.5, 38, 0.30)]
    rows, truth = [], []
    for i, (v, b, f) in enumerate(specs):
        n = 120
        rows.append(np.column_stack([rng.normal(v, v * 0.15, n), rng.normal(b, b * 0.15, n),
                                     np.clip(rng.normal(f, 0.05, n), 0, 1)]))
        truth += [i] * n
    df = pd.DataFrame(np.vstack(rows), columns=["visits", "basket", "fresh_share"]).round(3)
    return df, np.array(truth)


def check(m, t):
    import numpy as np
    import pandas as pd
    from sklearn.cluster import KMeans
    from sklearn.metrics import silhouette_score
    from sklearn.preprocessing import StandardScaler
    df, truth = shoppers()

    X = t.has(m, "scale")(df)
    t.allclose("scale gives every feature mean 0", np.asarray(X).mean(axis=0), [0, 0, 0], tol=1e-9,
               tip="StandardScaler().fit_transform(df)")
    t.allclose("scale gives every feature std 1", np.asarray(X).std(axis=0), [1, 1, 1], tol=1e-9)

    Xs = StandardScaler().fit_transform(df)
    km = t.has(m, "fit_kmeans")(Xs, 4)
    ref = KMeans(n_clusters=4, n_init=10, random_state=0).fit(Xs)
    t.ok("fit_kmeans must return a FITTED KMeans", hasattr(km, "labels_"), "Return KMeans(...).fit(X)")
    t.near("fit_kmeans inertia", km.inertia_, ref.inertia_, tip="KMeans(n_clusters=k, n_init=10, random_state=seed)")

    best = t.has(m, "choose_k")(Xs, [2, 3, 4, 5, 6])
    scores = {k: silhouette_score(Xs, KMeans(n_clusters=k, n_init=10, random_state=0).fit(Xs).labels_)
              for k in [2, 3, 4, 5, 6]}
    t.eq("choose_k", best, max(scores, key=scores.get),
         "Pick the k with the HIGHEST silhouette score. (There really are 4 kinds of shopper.)")

    prof = t.has(m, "profile")(df, ref.labels_)
    t.ok("profile must return a DataFrame", isinstance(prof, pd.DataFrame), "")
    t.eq("profile columns", list(prof.columns), ["visits", "basket", "fresh_share", "customers"],
         "Feature means first, then a 'customers' count column.")
    t.eq("profile rows", len(prof), 4, "One row per segment.")
    t.eq("profile customers add up", int(prof["customers"].sum()), len(df), "")
    want = df.assign(segment=ref.labels_).groupby("segment").mean().round(2)
    t.allclose("profile means", prof[["visits", "basket", "fresh_share"]].values, want.values, tol=1e-9,
               tip='df.assign(segment=labels).groupby("segment").mean().round(2)')
    fresh = prof["fresh_share"].max()
    t.ok("one segment really is the fresh-food lovers", fresh > 0.6,
         "With scaling, k-means finds the group with a high fresh share.")

    sm = t.has(m, "scaling_matters")(df, truth, 4)
    t.ok("scaling_matters keys", isinstance(sm, dict) and sorted(sm) == ["scaled_ari", "unscaled_ari"], "")
    t.ok(f"scaled clustering recovers the real segments (ARI {sm['scaled_ari']:.2f})", sm["scaled_ari"] > 0.9,
         "Scale, then cluster.")
    t.ok(f"unscaled clustering does much worse (ARI {sm['unscaled_ari']:.2f})",
         sm["unscaled_ari"] < sm["scaled_ari"] - 0.2, "Cluster the RAW values (df.values) for the comparison.")
