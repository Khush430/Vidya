# CASE 26: The Dice Den

import random


def roll_two(rng):
    # Return a tuple of two dice rolls, each 1 to 6.
    # Use the rng you are given (rng.randint), NOT random.randint.
    pass   # YOUR CODE HERE


def simulate(n, seed):
    # Make rng = random.Random(seed), roll two dice n times, and return a dict
    # {sum_of_the_two_dice: how_many_times_it_came_up}
    pass   # YOUR CODE HERE


def estimate(counts, target):
    # The fraction of all rolls in `counts` whose sum was `target`.
    # If there were no rolls at all, return 0.0.
    pass   # YOUR CODE HERE


def exact_two_dice(target):
    # The EXACT probability that two fair dice sum to target.
    # Count the outcomes out of all 36 (a, b) pairs.
    pass   # YOUR CODE HERE


def chi_square(observed, expected):
    # Sum of (o - e) ** 2 / e over matching pairs of observed and expected.
    pass   # YOUR CODE HERE
