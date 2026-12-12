# CASE 61: The Customer Segments
# df columns: visits (per month), basket (pounds), fresh_share (0 to 1)

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler


def scale(df):
    # Every feature standardised to mean 0 and std 1.
    pass   # YOUR CODE HERE


def fit_kmeans(X, k, seed=0):
    # A FITTED KMeans(n_clusters=k, n_init=10, random_state=seed).
    pass   # YOUR CODE HERE


def choose_k(X, ks, seed=0):
    # The k in ks whose clustering has the highest silhouette score.
    pass   # YOUR CODE HERE


def profile(df, labels):
    # A DataFrame with one row per segment: the mean of each feature
    # (rounded to 2 dp) and a final column "customers" with the segment size.
    pass   # YOUR CODE HERE


def scaling_matters(df, truth, k, seed=0):
    # Cluster the SCALED features and the RAW values (df.values), and compare
    # each with the true groups using adjusted_rand_score.
    # Return {"scaled_ari": ..., "unscaled_ari": ...}
    pass   # YOUR CODE HERE
