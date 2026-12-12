# CASE 48: The Sampling Machine

import numpy as np


def sample_means(population, sample_size, n_samples, seed):
    # Using rng = np.random.default_rng(seed), draw n_samples samples of
    # sample_size values each (WITH replacement) and return an array of
    # their averages: one average per sample.
    pass   # YOUR CODE HERE


def standard_error(values):
    # From ONE sample: std (ddof=1) divided by sqrt(n).
    pass   # YOUR CODE HERE


def clt_check(population, sample_size, n_samples, seed):
    # Return (simulated_se, theoretical_se):
    #   simulated_se   = the std (ddof=1) of the sample averages
    #   theoretical_se = np.std(population) / sqrt(sample_size)
    pass   # YOUR CODE HERE


def se_ratio(n_small, n_big):
    # How much the standard error shrinks going from n_small to n_big:
    #   sqrt(n_small / n_big)
    pass   # YOUR CODE HERE
