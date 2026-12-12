# CASE 44: The First Chart
# Every chart function must RETURN the Figure (fig), not show it.

import matplotlib.pyplot as plt


def trend_chart(months, counts):
    # One line chart:
    #   title "Incidents per month", x label "Month", y label "Incidents"
    pass   # YOUR CODE HERE


def compare_chart(months, north, south):
    # Two lines on ONE chart, labelled "north" and "south", with a legend.
    # Any title; x label "Month", y label "Incidents".
    pass   # YOUR CODE HERE


def save_chart(fig, path):
    # Save the figure as an image at `path`, then return path.
    pass   # YOUR CODE HERE


# Run this file directly to SEE your charts:   .venv/bin/python missions/44_first_chart/mission.py
# It writes preview.png next to this file. Open it.
if __name__ == "__main__":
    from pathlib import Path
    here = Path(__file__).parent
    fig = compare_chart([1, 2, 3, 4, 5, 6], [18, 20, 17, 25, 22, 27], [12, 14, 12, 16, 16, 18])
    if fig is not None:
        fig.savefig(here / "preview.png", dpi=150, bbox_inches="tight")
        print("Saved", here / "preview.png")
