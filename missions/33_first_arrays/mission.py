# CASE 33: The Sensor Log
# NumPy chapter rule: NO for loops, NO while loops, NO comprehensions.
# Do the maths on the whole array at once.

import numpy as np


def to_array(values):
    # Turn a plain list into a numpy array of floats.
    pass   # YOUR CODE HERE


def to_fahrenheit(readings):
    # Convert every Celsius reading:  c * 9 / 5 + 32   (readings is an array)
    pass   # YOUR CODE HERE


def above(readings, limit):
    # A boolean array: True where the reading is greater than limit.
    pass   # YOUR CODE HERE


def count_above(readings, limit):
    # HOW MANY readings are greater than limit.
    pass   # YOUR CODE HERE


def normalise(readings):
    # Scale to 0..1:  (x - min) / (max - min)
    # If every value is the same, return an array of zeros instead.
    # Do not change the array you were given.
    pass   # YOUR CODE HERE
