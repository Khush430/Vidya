# CASE 46: Honest Charts
# Chart functions must RETURN the Figure.

import matplotlib.pyplot as plt


# ------------------------------------------------------------------
# GIVEN: the rival agency's chart. Every number is true. The chart lies.
# Run this file and compare its preview with yours.
def misleading_bar(categories, values):
    fig, ax = plt.subplots()
    ax.bar(categories, values)
    ax.set_ylim(95, 98)          # <- the trick: the axis does not start at zero
    ax.set_title("Look how much better we are!")
    return fig
# ------------------------------------------------------------------


def honest_bar(categories, values, measure, unit):
    # Bars whose y axis STARTS AT ZERO, with y label "<measure> (<unit>)",
    # for example "Solve rate (%)", and a title.
    pass   # YOUR CODE HERE


def labelled_bars(categories, values):
    # Bars with each bar's value written on it (120 -> "120", 45.5 -> "45.5").
    pass   # YOUR CODE HERE


def highlight_bar(categories, values, focus):
    # Every bar the same muted colour (e.g. "lightgrey") EXCEPT the bar for
    # `focus`, which gets a strong colour.
    pass   # YOUR CODE HERE


def annotate_peak(months, values):
    # A line chart with an annotation pointing at the highest value.
    # The annotation's text must include that value, e.g. "Peak: 45".
    pass   # YOUR CODE HERE


if __name__ == "__main__":
    from pathlib import Path
    here = Path(__file__).parent
    misleading_bar(["us", "them"], [96, 97]).savefig(here / "preview_misleading.png")
    fig = honest_bar(["us", "them"], [96, 97], "Solve rate", "%")
    if fig is not None:
        fig.savefig(here / "preview_honest.png")
    print("Saved preview_misleading.png and preview_honest.png: compare them.")
