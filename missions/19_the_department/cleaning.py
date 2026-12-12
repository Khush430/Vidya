"""Cleaning helpers for the department.

Other files use this with:   from cleaning import clean
"""


def clean(values):
    # Turn messy raw values into a list of floats:
    #   - skip None
    #   - text: strip the spaces; skip it if it is then blank
    #   - convert to float; skip anything that will not convert ("n/a", "?")
    #   - keep 0: it is a real value, not missing
    #
    #   [" 4 ", "", "5.5", None, "n/a", 3]  ->  [4.0, 5.5, 3.0]
    pass   # YOUR CODE HERE
