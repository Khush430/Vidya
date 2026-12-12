META = {
    "title": "The First Chart",
    "chapter": 10,
    "kind": "case",
    "needs": ["matplotlib"],
    "concepts": ["matplotlib", "figure", "axes", "line chart", "labels", "legend", "savefig"],
    "story": (
        "The Superintendent does not read tables. She reads pictures. Turn six months of "
        "incident counts into a clean line chart, put north and south side by side on one "
        "chart, and save it as an image she can drop straight into her slides."
    ),
    "predict": {
        "code": "import matplotlib.pyplot as plt\nfig, ax = plt.subplots()\nax.plot([1, 2, 3], [10, 20, 15])\nax.plot([1, 2, 3], [5, 5, 5])\nprint(len(ax.lines), len(fig.axes))",
        "answer": "2 1",
        "explain": (
            "plt.subplots() makes ONE figure (the canvas) holding ONE axes (the plot area). "
            "Each ax.plot call adds another line to that same axes, so there are 2 lines on "
            "1 axes. Figure = the whole picture. Axes = one chart inside it."
        ),
    },
    "hints": [
        "fig, ax = plt.subplots(); ax.plot(months, counts); then ax.set_title(...), "
        "ax.set_xlabel(...), ax.set_ylabel(...); and return fig, the whole picture, so the "
        "caller can save or test it.",
        'compare_chart: call ax.plot twice with label="north" and label="south", then '
        "ax.legend(). save_chart: fig.savefig(path, dpi=150, bbox_inches=\"tight\"), then "
        "return path.",
    ],
    "variants": [
        {"id": "pandas_plot", "label": "Draw the lines with pandas' .plot(ax=ax)",
         "require": [".plot(ax="], "bonus": 10,
         "hint": 'pd.DataFrame({"north": north, "south": south}, index=months).plot(ax=ax) draws '
                 "one line per column and makes the legend for you.",
         "example": '''
import matplotlib.pyplot as plt
import pandas as pd


def trend_chart(months, counts):
    fig, ax = plt.subplots()
    pd.Series(counts, index=months).plot(ax=ax)
    ax.set_title("Incidents per month")
    ax.set_xlabel("Month")
    ax.set_ylabel("Incidents")
    return fig


def compare_chart(months, north, south):
    fig, ax = plt.subplots()
    pd.DataFrame({"north": north, "south": south}, index=months).plot(ax=ax)
    ax.set_title("North vs south")
    ax.set_xlabel("Month")
    ax.set_ylabel("Incidents")
    ax.legend()
    return fig


def save_chart(fig, path):
    fig.savefig(path, dpi=150, bbox_inches="tight")
    return path
'''},
        {"id": "constrained", "label": "Lay the figure out with layout=\"constrained\" and markers on the points",
         "require": ["constrained", "marker="], "bonus": 10,
         "hint": 'plt.subplots(layout="constrained") stops labels being cut off, and marker="o" '
                 "shows exactly where each real data point is.",
         "example": '''
import matplotlib.pyplot as plt


def trend_chart(months, counts):
    fig, ax = plt.subplots(layout="constrained")
    ax.plot(months, counts, marker="o")
    ax.set_title("Incidents per month")
    ax.set_xlabel("Month")
    ax.set_ylabel("Incidents")
    return fig


def compare_chart(months, north, south):
    fig, ax = plt.subplots(layout="constrained")
    ax.plot(months, north, marker="o", label="north")
    ax.plot(months, south, marker="o", label="south")
    ax.set_title("North vs south")
    ax.set_xlabel("Month")
    ax.set_ylabel("Incidents")
    ax.legend()
    return fig


def save_chart(fig, path):
    fig.savefig(path, dpi=150, bbox_inches="tight")
    return path
'''},
    ],
    "review": [
        {"q": "What is the difference between a Figure and an Axes in matplotlib?",
         "a": "The Figure is the whole canvas or image. An Axes is one plot area inside it, with its own x and y axes. One figure can hold many axes."},
        {"q": "Why return the figure from a chart function instead of calling plt.show()?",
         "a": "The caller can then save it, test it, or put it in a report. plt.show() just pops up a window, and does nothing in scripts or on servers."},
        {"q": "What are the three things every chart needs before you show it to anyone?",
         "a": "A title that says what it shows, labelled axes (with units), and a legend whenever there is more than one series."},
    ],
}

LESSON = """
LESSON 44 - Your first chart
============================

matplotlib is Python's drawing library. pandas and most other plotting
libraries use it underneath, so learning it properly pays off everywhere.

Two objects, always
-------------------
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()

    fig    the FIGURE: the whole canvas, the image you save
    ax     an AXES: one chart inside it, with an x axis and a y axis

Real life: fig is the sheet of paper; ax is the box you draw a graph in. One
sheet can hold several boxes (Case 47 uses four).

Drawing and labelling
---------------------
    ax.plot(months, counts)              a line through the points
    ax.set_title("Incidents per month")
    ax.set_xlabel("Month")
    ax.set_ylabel("Incidents")

A chart without a title and axis labels is a riddle. Label it EVERY time.

Several lines and a legend
--------------------------
    ax.plot(months, north, label="north")
    ax.plot(months, south, label="south")
    ax.legend()                           uses the labels you gave

Saving
------
    fig.savefig("chart.png", dpi=150, bbox_inches="tight")

dpi sets the sharpness; bbox_inches="tight" trims the empty border. In this
game charts are drawn off-screen, so SAVING is how you see them. Each case
folder's mission.py writes a preview.png when you run it directly. Open it.

Write chart FUNCTIONS that return the figure
--------------------------------------------
    def trend_chart(months, counts):
        fig, ax = plt.subplots()
        ...
        return fig

Then the same chart can be saved, tested, or dropped into a report. You will
also see code like plt.plot(...) and plt.title(...) with no fig or ax. That
"pyplot style" works for quick looks, but it draws on a hidden "current"
chart, which gets confusing as soon as there is more than one. Use
fig, ax = plt.subplots() and ax.something(...) and you will never wonder which
chart you are drawing on.

YOUR CASE
---------
    trend_chart(months, counts)          -> a Figure with one line, title
                                            "Incidents per month", x label "Month",
                                            y label "Incidents"
    compare_chart(months, north, south)  -> a Figure with two lines labelled "north"
                                            and "south", a legend, any title,
                                            x label "Month", y label "Incidents"
    save_chart(fig, path)                -> save the figure as a PNG at path; return path
"""

SOLUTION = '''import matplotlib.pyplot as plt


def trend_chart(months, counts):
    fig, ax = plt.subplots()
    ax.plot(months, counts)
    ax.set_title("Incidents per month")
    ax.set_xlabel("Month")
    ax.set_ylabel("Incidents")
    return fig


def compare_chart(months, north, south):
    fig, ax = plt.subplots()
    ax.plot(months, north, label="north")
    ax.plot(months, south, label="south")
    ax.set_title("North vs south")
    ax.set_xlabel("Month")
    ax.set_ylabel("Incidents")
    ax.legend()
    return fig


def save_chart(fig, path):
    fig.savefig(path, dpi=150, bbox_inches="tight")
    return path
'''

MONTHS = [1, 2, 3, 4, 5, 6]
COUNTS = [30, 34, 29, 41, 38, 45]
NORTH = [18, 20, 17, 25, 22, 27]
SOUTH = [12, 14, 12, 16, 16, 18]


def check(m, t):
    import os
    import tempfile
    from matplotlib.figure import Figure

    fig = t.has(m, "trend_chart")(MONTHS, COUNTS)
    t.ok("trend_chart must return the Figure", isinstance(fig, Figure),
         "fig, ax = plt.subplots() ... return fig   (not ax, and not plt.show())")
    t.eq("trend_chart has one axes", len(fig.axes), 1, "One chart on the figure.")
    ax = fig.axes[0]
    t.eq("trend_chart title", ax.get_title(), "Incidents per month", "ax.set_title(...)")
    t.eq("trend_chart x label", ax.get_xlabel(), "Month", "ax.set_xlabel(...)")
    t.eq("trend_chart y label", ax.get_ylabel(), "Incidents", "ax.set_ylabel(...)")
    t.eq("trend_chart lines", len(ax.lines), 1, "Exactly one ax.plot(...) call.")
    t.allclose("trend_chart x values", ax.lines[0].get_xdata(), MONTHS)
    t.allclose("trend_chart y values", ax.lines[0].get_ydata(), COUNTS)

    fig2 = t.has(m, "compare_chart")(MONTHS, NORTH, SOUTH)
    t.ok("compare_chart must return the Figure", isinstance(fig2, Figure), "return fig")
    ax2 = fig2.axes[0]
    t.eq("compare_chart lines", len(ax2.lines), 2, "One line for north, one for south.")
    t.ok("compare_chart needs a title", bool(ax2.get_title()), "Every chart gets a title.")
    t.eq("compare_chart x label", ax2.get_xlabel(), "Month")
    t.eq("compare_chart y label", ax2.get_ylabel(), "Incidents")
    legend = ax2.get_legend()
    t.ok("compare_chart needs a legend", legend is not None,
         'Give each line label="north" / label="south", then call ax.legend().')
    t.eq("compare_chart legend labels", sorted(x.get_text() for x in legend.get_texts()),
         ["north", "south"], "The legend uses the label= of each line.")
    ys = sorted([list(line.get_ydata()) for line in ax2.lines])
    t.allclose("compare_chart data", ys, sorted([SOUTH, NORTH]), tip="Plot the north and south counts.")

    save = t.has(m, "save_chart")
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "chart.png")
        out = save(fig, path)
        t.ok("save_chart must create the file", os.path.exists(path), "fig.savefig(path, ...)")
        with open(path, "rb") as f:
            t.ok("save_chart must write a real PNG image", f.read(8) == b"\x89PNG\r\n\x1a\n",
                 "Use a path ending in .png and fig.savefig.")
        t.eq("save_chart returns the path", out, path, "return path")
