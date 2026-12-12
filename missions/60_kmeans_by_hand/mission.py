# CASE 60: K-Means, By Hand
# X is a 2D numpy array: one row per point, one column per coordinate.

import numpy as np
from sklearn.cluster import KMeans


def assign(X, centroids):
    # For every point, the INDEX of its nearest centroid.
    pass   # YOUR CODE HERE


def update(X, labels, k, old_centroids):
    # New centroids: the mean of the points assigned to each cluster.
    # If a cluster has NO points, keep its old centroid.
    pass   # YOUR CODE HERE


def inertia(X, labels, centroids):
    # Total squared distance from each point to its OWN centroid.
    pass   # YOUR CODE HERE


def kmeans(X, k, seed, max_iter=100):
    # rng = np.random.default_rng(seed)
    # Start: centroids = X[rng.choice(len(X), size=k, replace=False)]
    # Repeat update -> assign until the labels stop changing (or max_iter).
    # Return (centroids, labels).
    pass   # YOUR CODE HERE


def elbow(X, ks, seed=0):
    # For each k in ks: the inertia_ of
    # KMeans(n_clusters=k, n_init=10, random_state=seed).fit(X)
    pass   # YOUR CODE HERE
