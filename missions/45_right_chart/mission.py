# CASE 45: The Right Chart for the Question
# Chart functions must RETURN the Figure.

import matplotlib.pyplot as plt


def choose_chart(question):
    # Return "line", "bar", "histogram" or "scatter" for these question types:
    #   "change over time", "compare categories", "distribution",
    #   "relationship", "part of a whole"
    # Raise ValueError for anything else.
    pass   # YOUR CODE HERE


def bar_by_category(categories, values):
    # A bar chart with the bars sorted BIGGEST FIRST (each label must stay
    # with its own bar). Give it a title.
    pass   # YOUR CODE HERE


def histogram(values, bins):
    # A histogram with exactly `bins` bars. Title, x label and y label.
    pass   # YOUR CODE HERE


def scatter_chart(xs, ys):
    # A scatter plot: one dot per (x, y). Title, x label and y label.
    pass   # YOUR CODE HERE


# Run this file directly to SEE a chart: it writes preview.png next to this file.
if __name__ == "__main__":
    from pathlib import Path
    fig = bar_by_category(["fuel", "overtime", "repairs", "kit"], [120, 340, 85, 210])
    if fig is not None:
        fig.savefig(Path(__file__).parent / "preview.png", dpi=150, bbox_inches="tight")
        print("Saved preview.png")
