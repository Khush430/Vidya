META = {
    "title": "Squeezing the Dimensions (PCA)",
    "chapter": 13,
    "kind": "case",
    "needs": ["numpy", "sklearn"],
    "concepts": ["PCA", "dimensionality reduction", "explained variance", "projection",
                 "reconstruction", "SVD"],
    "story": (
        "The evidence lab scans handwritten digits from ransom notes: 8 by 8 pixels, so 64 "
        "numbers per image. Sixty-four dimensions are impossible to picture and slow to "
        "search. Most of those pixels move together, though. PCA finds the few directions "
        "that carry almost all the information, so 64 numbers become a handful, and you can "
        "measure exactly what you lose."
    ),
    "predict": {
        "code": "# PCA explained-variance ratios for a dataset:\n#   [0.50, 0.30, 0.10, 0.05, 0.05]\n# How many components do you need to keep at least 85% of the variance?",
        "answer": "3",
        "explain": (
            "Add them up in order: 0.50, then 0.80, then 0.90. Three components pass 85%. PCA "
            "sorts the directions from most to least informative, so you keep the first few and "
            "drop the long tail of small ones."
        ),
    },
    "hints": [
        "explained: PCA().fit(X).explained_variance_ratio_. components_for: the cumulative sum "
        "np.cumsum(ratios), then the FIRST position where it reaches target, plus 1: "
        "int(np.searchsorted(np.cumsum(ratios), target) + 1). project: "
        "PCA(n_components=k).fit_transform(X).",
        "reconstruction_error: pca = PCA(n_components=k).fit(X); back = "
        "pca.inverse_transform(pca.transform(X)); return np.mean((X - back) ** 2). pca_by_svd: "
        "Xc = X - X.mean(axis=0); U, S, Vt = np.linalg.svd(Xc, full_matrices=False); return Xc @ Vt[:k].T.",
    ],
    "variants": [
        {"id": "eigh", "label": "Get the explained-variance ratios from the covariance matrix's eigenvalues",
         "require": ["eigh("], "bonus": 20,
         "hint": "values = np.linalg.eigh(np.cov(X, rowvar=False))[0]; sort them biggest first and divide "
                 "by their sum. PCA's 'variance along each direction' IS an eigenvalue of the covariance matrix.",
         "example": '''
import numpy as np
from sklearn.decomposition import PCA


def explained(X):
    values = np.linalg.eigh(np.cov(X, rowvar=False))[0]
    values = np.clip(np.sort(values)[::-1], 0, None)
    return values / values.sum()


def components_for(X, target):
    return int(np.searchsorted(np.cumsum(explained(X)), target) + 1)


def project(X, k):
    return PCA(n_components=k).fit_transform(X)


def reconstruction_error(X, k):
    pca = PCA(n_components=k).fit(X)
    back = pca.inverse_transform(pca.transform(X))
    return float(np.mean((X - back) ** 2))


def pca_by_svd(X, k):
    Xc = X - X.mean(axis=0)
    _u, _s, vt = np.linalg.svd(Xc, full_matrices=False)
    return Xc @ vt[:k].T
'''},
    ],
    "review": [
        {"q": "What does PCA do, in one sentence?",
         "a": "It finds new axes (directions) ordered by how much of the data's variation they capture, so you can keep the first few and drop the rest."},
        {"q": "What does 'explained variance ratio' tell you?",
         "a": "The share of the data's total variation that each component captures. The cumulative sum tells you how much you keep with k components."},
        {"q": "Why should features usually be scaled before PCA?",
         "a": "PCA follows variance, so a feature measured in big units would dominate. (Pixels all share one scale, which is why this case skips it.)"},
        {"q": "What is the cost of reducing dimensions?",
         "a": "Some information is lost. The reconstruction error measures exactly how much, so you can choose k with your eyes open."},
    ],
}

LESSON = """
LESSON 62 - Squeezing the dimensions (PCA)
==========================================

Each digit image is 8 x 8 = 64 pixels, so 64 numbers. But neighbouring pixels
move together: the strokes of a "7" light up whole groups at once. The data
really lives in far fewer dimensions than 64.

Real life: describing people by height, arm span, leg length and shoe size.
Those four numbers mostly say ONE thing, "how big is this person?". A single
"size" direction captures most of the information in all four.

What PCA does
-------------
PCA (principal component analysis) finds new axes:
    component 1   the direction along which the data varies MOST
    component 2   the next most, at right angles to the first
    ...and so on, each capturing less than the one before

    from sklearn.decomposition import PCA
    pca = PCA().fit(X)
    pca.explained_variance_ratio_       the share of variation along each component

How many to keep?
-----------------
    np.cumsum(ratios)     ->  [0.15, 0.29, 0.41, ... 0.90 ...]

Keep the smallest number of components whose cumulative share passes your
target (90% is common). For the digits that is about 21 of 64: two-thirds of the
dimensions dropped, 90% of the information kept.

    PCA(n_components=2).fit_transform(X)      every image as just 2 numbers

Two components let you PLOT 64-dimensional data on a page. Similar digits land
near each other. It is the standard first look at any wide dataset.

What do you lose? Reconstruction
--------------------------------
    small = pca.transform(X)                  squeeze down to k numbers
    back = pca.inverse_transform(small)       expand back up to 64
    np.mean((X - back) ** 2)                  what got lost

More components, smaller error. Now k is a measured trade-off, not a guess.

Under the hood: linear algebra
------------------------------
Centre the data (subtract each column's mean) and take its singular value
decomposition:

    Xc = X - X.mean(axis=0)
    U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
    Xc @ Vt[:k].T          ->  the same projection sklearn gives you

The rows of Vt are the component directions. (The sign of each direction is
arbitrary, so your columns may come out flipped compared with sklearn's. Both
are correct.)

YOUR CASE
---------
    explained(X)                 -> the explained-variance ratio of every component
    components_for(X, target)    -> the fewest components whose cumulative ratio >= target
    project(X, k)                -> the data in k PCA dimensions
    reconstruction_error(X, k)   -> mean squared error after squeezing to k and back
    pca_by_svd(X, k)             -> the k-dimensional projection, computed with np.linalg.svd
"""

SOLUTION = '''import numpy as np
from sklearn.decomposition import PCA


def explained(X):
    return PCA().fit(X).explained_variance_ratio_


def components_for(X, target):
    return int(np.searchsorted(np.cumsum(explained(X)), target) + 1)


def project(X, k):
    return PCA(n_components=k).fit_transform(X)


def reconstruction_error(X, k):
    pca = PCA(n_components=k).fit(X)
    back = pca.inverse_transform(pca.transform(X))
    return float(np.mean((X - back) ** 2))


def pca_by_svd(X, k):
    Xc = X - X.mean(axis=0)
    _u, _s, vt = np.linalg.svd(Xc, full_matrices=False)
    return Xc @ vt[:k].T
'''


def check(m, t):
    import numpy as np
    from sklearn.datasets import load_digits
    from sklearn.decomposition import PCA
    X = load_digits().data

    ratios = t.has(m, "explained")(X)
    ref = PCA().fit(X).explained_variance_ratio_
    t.eq("explained gives one ratio per component", len(ratios), 64, "PCA().fit(X).explained_variance_ratio_")
    t.allclose("explained", ratios, ref, tol=1e-8)
    t.near("the ratios add up to 1", float(np.sum(ratios)), 1.0, tol=1e-8)

    cf = t.has(m, "components_for")
    want90 = int(np.searchsorted(np.cumsum(ref), 0.9) + 1)
    t.eq("components_for 90%", cf(X, 0.9), want90,
         "The FIRST k whose cumulative ratio reaches the target: np.searchsorted(np.cumsum(r), target) + 1")
    t.eq("components_for 50%", cf(X, 0.5), int(np.searchsorted(np.cumsum(ref), 0.5) + 1))
    t.ok("keeping more information needs more components", cf(X, 0.99) > want90, "")

    p = t.has(m, "project")(X, 2)
    t.eq("project shape", tuple(np.shape(p)), (1797, 2), "PCA(n_components=k).fit_transform(X)")
    t.allclose("project values (up to sign)", np.abs(p), np.abs(PCA(n_components=2).fit_transform(X)), tol=1e-6)

    err = t.has(m, "reconstruction_error")
    e5, e20, e64 = err(X, 5), err(X, 20), err(X, 64)
    pca5 = PCA(n_components=5).fit(X)
    t.near("reconstruction_error with 5", e5,
           float(np.mean((X - pca5.inverse_transform(pca5.transform(X))) ** 2)), tol=1e-8,
           tip="inverse_transform(transform(X)), then the mean squared difference.")
    t.ok(f"more components lose less (5: {e5:.2f}, 20: {e20:.2f})", e20 < e5, "")
    t.near("keeping all 64 loses nothing", e64, 0.0, tol=1e-6)

    svd = t.has(m, "pca_by_svd")(X, 3)
    t.eq("pca_by_svd shape", tuple(np.shape(svd)), (1797, 3), "Xc @ Vt[:k].T")
    t.allclose("pca_by_svd matches sklearn (up to sign)", np.abs(svd),
               np.abs(PCA(n_components=3).fit_transform(X)), tol=1e-6,
               tip="Centre first: Xc = X - X.mean(axis=0). The rows of Vt are the directions.")
