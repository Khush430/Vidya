# CASE 34: Rows, Columns and Axes
# `grid` is a 2D numpy array: one ROW per district, one COLUMN per week.
#   [[3, 5, 2, 8],     north
#    [7, 1, 4, 6],     south
#    [2, 2, 9, 3]]     east
# NO loops: use axis=, keepdims=, argmax, reshape.

import numpy as np


def shape_of(grid):
    # (number of rows, number of columns)
    pass   # YOUR CODE HERE


def per_district(grid):
    # The total of each ROW.  -> [18, 18, 16]
    pass   # YOUR CODE HERE


def per_week(grid):
    # The total of each COLUMN.  -> [12, 8, 15, 17]
    pass   # YOUR CODE HERE


def busiest_week(grid):
    # The week NUMBER (counting from 1) with the highest total.  -> 4
    pass   # YOUR CODE HERE


def centred(grid):
    # Every value minus the mean of ITS OWN ROW. Same shape as grid.
    pass   # YOUR CODE HERE


def to_grid(flat, weeks):
    # Rearrange a flat list into rows of `weeks` columns.
    # to_grid([0, 1, 2, 3, 4, 5, 6, 7], 4) -> [[0, 1, 2, 3], [4, 5, 6, 7]]
    pass   # YOUR CODE HERE
