# CASE 62: Squeezing the Dimensions (PCA)
# X: 1797 images of handwritten digits, each as 64 pixel values (8 x 8).

import numpy as np
from sklearn.decomposition import PCA


def explained(X):
    # The explained-variance ratio of every PCA component (64 numbers).
    pass   # YOUR CODE HERE


def components_for(X, target):
    # The FEWEST components whose cumulative explained-variance ratio
    # reaches `target` (e.g. 0.9).
    pass   # YOUR CODE HERE


def project(X, k):
    # The data squeezed into k PCA dimensions: shape (n_rows, k).
    pass   # YOUR CODE HERE


def reconstruction_error(X, k):
    # Squeeze to k components and expand back, then return the mean
    # squared difference from the original X.
    pass   # YOUR CODE HERE


def pca_by_svd(X, k):
    # The same k-dimensional projection, by hand:
    # centre X, take np.linalg.svd(..., full_matrices=False), use the first k rows of Vt.
    pass   # YOUR CODE HERE
