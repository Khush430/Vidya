META = {
    "title": "K-Means, By Hand",
    "chapter": 13,
    "kind": "case",
    "needs": ["numpy", "sklearn"],
    "concepts": ["unsupervised learning", "clustering", "k-means", "centroid", "inertia",
                 "elbow method"],
    "story": (
        "Until now every model had an answer key: was it fraud, what were the sales. Now "
        "there is no answer key. The agency has 300 incident locations on a map and wants to "
        "place 3 patrol bases where they cover the incidents best. Nobody can tell you the "
        "'right' groups. The algorithm has to discover them, and you are going to build it yourself."
    ),
    "predict": {
        "code": "import numpy as np\npoints = np.array([[0, 0], [0, 2], [10, 10], [10, 12]])\nlabels = np.array([0, 0, 1, 1])\nprint(points[labels == 1].mean(axis=0))",
        "answer": "[10. 11.]",
        "explain": (
            "A centroid is just the AVERAGE position of the points in a cluster. Cluster 1 holds "
            "(10, 10) and (10, 12), so its centroid is (10, 11). k-means is nothing more than "
            "'assign every point to its nearest centroid, move each centroid to the average of "
            "its points', repeated until nothing changes."
        ),
    },
    "hints": [
        "assign: distances = ((X[:, None, :] - centroids[None, :, :]) ** 2).sum(axis=2) gives "
        "a (points x clusters) grid, and .argmin(axis=1) picks each point's nearest centroid. "
        "update: for each cluster j, X[labels == j].mean(axis=0), but if the cluster is empty, "
        "keep old_centroids[j]. inertia: ((X - centroids[labels]) ** 2).sum().",
        "kmeans: rng = np.random.default_rng(seed); start with centroids = "
        "X[rng.choice(len(X), size=k, replace=False)]; labels = assign(...); then repeat update "
        "-> assign, stopping when the labels no longer change (or after max_iter). elbow: "
        "KMeans(n_clusters=k, n_init=10, random_state=seed).fit(X).inertia_ for each k.",
    ],
    "variants": [
        {"id": "add_at", "label": "Update every centroid at once with np.add.at and np.bincount",
         "require_re": [r"np\.add\.at\(|bincount\("], "bonus": 15,
         "hint": "sums = np.zeros((k, n_features)); np.add.at(sums, labels, X) adds each point into "
                 "its cluster's row; counts = np.bincount(labels, minlength=k); centroids = sums / counts. "
                 "Keep the old centroid wherever a count is 0.",
         "example": '''
import numpy as np
from sklearn.cluster import KMeans


def assign(X, centroids):
    distances = ((X[:, None, :] - centroids[None, :, :]) ** 2).sum(axis=2)
    return distances.argmin(axis=1)


def update(X, labels, k, old_centroids):
    sums = np.zeros((k, X.shape[1]))
    np.add.at(sums, labels, X)
    counts = np.bincount(labels, minlength=k)
    out = np.asarray(old_centroids, dtype=float).copy()
    filled = counts > 0
    out[filled] = sums[filled] / counts[filled, None]
    return out


def inertia(X, labels, centroids):
    return float(((X - centroids[labels]) ** 2).sum())


def kmeans(X, k, seed, max_iter=100):
    rng = np.random.default_rng(seed)
    centroids = X[rng.choice(len(X), size=k, replace=False)]
    labels = assign(X, centroids)
    for _ in range(max_iter):
        centroids = update(X, labels, k, centroids)
        new_labels = assign(X, centroids)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
    return centroids, labels


def elbow(X, ks, seed=0):
    return [float(KMeans(n_clusters=k, n_init=10, random_state=seed).fit(X).inertia_) for k in ks]
'''},
        {"id": "plus_plus", "label": "Start smarter: write k-means++ initialisation (a helper named kmeans_plus_plus)",
         "require": ["kmeans_plus_plus"], "bonus": 20,
         "hint": "Pick the first centroid at random. For each next one, compute every point's squared "
                 "distance d2 to its NEAREST chosen centroid and pick a point with probability d2 / d2.sum(). "
                 "Far-away points are likely to be picked, so the starting centroids spread out.",
         "example": '''
import numpy as np
from sklearn.cluster import KMeans


def assign(X, centroids):
    distances = ((X[:, None, :] - centroids[None, :, :]) ** 2).sum(axis=2)
    return distances.argmin(axis=1)


def update(X, labels, k, old_centroids):
    return np.array([X[labels == j].mean(axis=0) if np.any(labels == j) else old_centroids[j]
                     for j in range(k)])


def inertia(X, labels, centroids):
    return float(((X - centroids[labels]) ** 2).sum())


def kmeans_plus_plus(X, k, rng):
    centroids = [X[rng.integers(len(X))]]
    for _ in range(1, k):
        chosen = np.array(centroids)
        d2 = ((X[:, None, :] - chosen[None, :, :]) ** 2).sum(axis=2).min(axis=1)
        centroids.append(X[rng.choice(len(X), p=d2 / d2.sum())])
    return np.array(centroids)


def kmeans(X, k, seed, max_iter=100):
    rng = np.random.default_rng(seed)
    centroids = kmeans_plus_plus(X, k, rng)
    labels = assign(X, centroids)
    for _ in range(max_iter):
        centroids = update(X, labels, k, centroids)
        new_labels = assign(X, centroids)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
    return centroids, labels


def elbow(X, ks, seed=0):
    return [float(KMeans(n_clusters=k, n_init=10, random_state=seed).fit(X).inertia_) for k in ks]
'''},
    ],
    "review": [
        {"q": "What is the difference between supervised and unsupervised learning?",
         "a": "Supervised learning has a target to predict (labels). Unsupervised learning has no labels and looks for structure, such as groups, in the features alone."},
        {"q": "What are the two steps k-means repeats?",
         "a": "Assign each point to its nearest centroid, then move each centroid to the mean of its assigned points. Repeat until assignments stop changing."},
        {"q": "What is inertia, and why can't you just pick the k with the lowest inertia?",
         "a": "The total squared distance from points to their centroids. It ALWAYS falls as k grows (k = n gives 0), so you look for the 'elbow' where extra clusters stop helping much."},
        {"q": "Why run k-means several times (n_init) or use k-means++?",
         "a": "It can get stuck in a poor solution depending on where the centroids start. Several starts, or a smarter start, avoid bad local optima."},
    ],
}

LESSON = """
LESSON 60 - k-means, by hand
============================

Unsupervised learning: no answer key
------------------------------------
Every model so far learned from examples WITH answers. Clustering has none. You
give it points and it finds groups of points that sit close together. Uses:
customer segments, store groupings, where to put depots or patrol bases.

The algorithm (it really is this simple)
----------------------------------------
    1. Drop k CENTROIDS (centres) onto the map, at k random points.
    2. ASSIGN every point to its nearest centroid.
    3. UPDATE: move each centroid to the AVERAGE position of its points.
    4. Repeat 2 and 3 until no point changes cluster.

Real life: three ice-cream vans on a beach. Each customer walks to the nearest
van. Each van then drives to the middle of its customers. Customers re-pick.
Soon nobody moves: the vans have found the crowds.

Distances to every centroid at once (broadcasting from Chapter 8)
-----------------------------------------------------------------
    X          shape (300, 2)      points
    centroids  shape (3, 2)

    X[:, None, :] - centroids[None, :, :]        shape (300, 3, 2): every point minus every centroid
    ((...) ** 2).sum(axis=2)                     shape (300, 3): squared distances
    .argmin(axis=1)                              each point's nearest centroid

The empty-cluster edge case: if no point chooses a centroid, there is nothing to
average. Keep it where it was.

Inertia: how tight are the clusters?
------------------------------------
    inertia = sum of squared distances from each point to its own centroid

Lower is tighter. But inertia ALWAYS falls as you add clusters: with one cluster
per point it is 0. So you cannot choose k by minimising it.

The elbow method
----------------
Plot inertia against k. It falls steeply while you are splitting real groups,
then flattens once you are just carving up groups that belong together. The bend,
the ELBOW, suggests k. Lesson 61 adds a sharper tool, the silhouette score.

Bad starts
----------
k-means can get stuck, for example with two centroids sharing one crowd and none
on another. scikit-learn's KMeans protects you two ways: n_init=10 runs it ten
times and keeps the best, and k-means++ spreads the starting centroids out. The
HARD remix has you write k-means++ yourself.

YOUR CASE
---------
    assign(X, centroids)                 -> each point's nearest centroid index
    update(X, labels, k, old_centroids)  -> the new centroids (an empty cluster keeps its old one)
    inertia(X, labels, centroids)        -> total squared distance to own centroids
    kmeans(X, k, seed, max_iter=100)     -> (centroids, labels): start from k distinct random
                                            rows, rng.choice(len(X), size=k, replace=False) with
                                            np.random.default_rng(seed); iterate to convergence
    elbow(X, ks, seed=0)                 -> sklearn KMeans(n_init=10) inertia for each k in ks
"""

SOLUTION = '''import numpy as np
from sklearn.cluster import KMeans


def assign(X, centroids):
    distances = ((X[:, None, :] - centroids[None, :, :]) ** 2).sum(axis=2)
    return distances.argmin(axis=1)


def update(X, labels, k, old_centroids):
    return np.array([X[labels == j].mean(axis=0) if np.any(labels == j) else old_centroids[j]
                     for j in range(k)])


def inertia(X, labels, centroids):
    return float(((X - centroids[labels]) ** 2).sum())


def kmeans(X, k, seed, max_iter=100):
    rng = np.random.default_rng(seed)
    centroids = X[rng.choice(len(X), size=k, replace=False)]
    labels = assign(X, centroids)
    for _ in range(max_iter):
        centroids = update(X, labels, k, centroids)
        new_labels = assign(X, centroids)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
    return centroids, labels


def elbow(X, ks, seed=0):
    return [float(KMeans(n_clusters=k, n_init=10, random_state=seed).fit(X).inertia_) for k in ks]
'''


def check(m, t):
    import numpy as np
    from sklearn.cluster import KMeans
    from sklearn.datasets import make_blobs
    from sklearn.metrics import adjusted_rand_score

    pts = np.array([[0.0, 0.0], [0.0, 2.0], [10.0, 10.0], [10.0, 12.0], [9.0, 0.0]])
    cents = np.array([[0.0, 1.0], [10.0, 11.0], [9.0, 1.0]])
    labels = t.has(m, "assign")(pts, cents)
    t.eq("assign", [int(v) for v in labels], [0, 0, 1, 1, 2], "Each point goes to its NEAREST centroid.")

    new = t.has(m, "update")(pts, np.array([0, 0, 1, 1, 1]), 3, cents)
    t.allclose("update", new, [[0.0, 1.0], [29 / 3, 22 / 3], [9.0, 1.0]],
               tip="Each centroid moves to the mean of its points. Cluster 2 is EMPTY here: keep its old centroid.")

    inn = t.has(m, "inertia")(pts, np.array([0, 0, 1, 1, 2]), cents)
    t.near("inertia", inn, 1 + 1 + 1 + 1 + 1, tip="Sum of squared distances from each point to its OWN centroid.")

    X, truth = make_blobs(n_samples=300, centers=3, cluster_std=0.6, random_state=4)
    res = t.has(m, "kmeans")(X, 3, 0)
    t.ok("kmeans must return (centroids, labels)", isinstance(res, tuple) and len(res) == 2, "")
    c, lab = res
    t.eq("kmeans returns k centroids", tuple(np.shape(c)), (3, 2), "")
    t.eq("kmeans labels every point", len(lab), 300, "")
    c2, lab2 = m.kmeans(X, 3, 0)
    t.eq("kmeans is reproducible", [int(v) for v in lab2], [int(v) for v in lab],
         "Create np.random.default_rng(seed) inside kmeans.")
    for cc, ll in [res]:
        means = np.array([X[np.asarray(ll) == j].mean(axis=0) for j in range(3) if np.any(np.asarray(ll) == j)])
        t.ok("kmeans stops at a stable answer: each centroid is the mean of its points",
             np.allclose(np.sort(means, axis=0), np.sort(np.asarray(cc)[np.unique(ll)], axis=0), atol=1e-6),
             "Keep alternating update -> assign until the labels stop changing.")

    # Any single start can land in a poor local optimum, which is why real libraries
    # restart several times (n_init). Judge the BEST of five restarts.
    runs = [m.kmeans(X, 3, s) for s in range(5)]
    best_c, best_lab = min(runs, key=lambda r: ((X - np.asarray(r[0])[r[1]]) ** 2).sum())
    ari = adjusted_rand_score(truth, best_lab)
    t.ok(f"the best of 5 restarts finds the three groups (agreement {ari:.3f})", ari > 0.99,
         "Start from rng.choice(len(X), size=k, replace=False), then repeat update -> assign "
         "until the labels stop changing.")
    sk = KMeans(n_clusters=3, n_init=10, random_state=0).fit(X).inertia_
    mine = ((X - np.asarray(best_c)[best_lab]) ** 2).sum()
    t.ok(f"your best inertia matches scikit-learn's (yours {mine:.1f}, sklearn {sk:.1f})",
         abs(mine - sk) / sk < 0.01, "Make sure the centroids end at the mean of their points.")

    curve = t.has(m, "elbow")(X, [1, 2, 3, 4, 5])
    t.allclose("elbow", curve, [KMeans(n_clusters=k, n_init=10, random_state=0).fit(X).inertia_
                                for k in [1, 2, 3, 4, 5]], tol=1e-6,
               tip="KMeans(n_clusters=k, n_init=10, random_state=seed).fit(X).inertia_")
    drops = [curve[i] - curve[i + 1] for i in range(4)]
    t.ok("the elbow is at k = 3: big drops before it, small ones after",
         drops[1] > 5 * drops[2], "Three real groups: splitting beyond 3 barely helps.")
