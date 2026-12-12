META = {
    "title": "The Right Chart for the Question",
    "chapter": 10,
    "kind": "case",
    "needs": ["matplotlib", "numpy"],
    "concepts": ["chart choice", "bar chart", "histogram", "scatter plot", "distribution",
                 "relationship"],
    "story": (
        "Four questions land on your desk. How have incidents changed? Which category "
        "costs the most? What do typical response times look like? Do longer patrols go "
        "with fewer incidents? Each has exactly one RIGHT chart. Choose wrong and the "
        "answer hides in plain sight."
    ),
    "predict": {
        "code": "import matplotlib.pyplot as plt\nfig, ax = plt.subplots()\ncounts, edges, bars = ax.hist([1, 2, 2, 3, 3, 3, 9], bins=4)\nprint(len(bars), int(counts.sum()))",
        "answer": "4 7",
        "explain": (
            "A histogram chops the range of values into equal BINS (here 4) and draws one "
            "bar per bin, showing how many values fell in each. The counts always add up to "
            "the number of values, 7. A histogram answers 'what does the spread look like?', "
            "and it is how you spot the lonely 9 out on its own."
        ),
    },
    "hints": [
        'choose_chart is a lookup: {"change over time": "line", "compare categories": "bar", '
        '"distribution": "histogram", "relationship": "scatter", "part of a whole": "bar"}. '
        "Raise ValueError for anything else.",
        "bar_by_category: sort the pairs biggest first (sorted(zip(values, categories), "
        "reverse=True)), then ax.bar(cats, vals). histogram: ax.hist(values, bins=bins). "
        "scatter_chart: ax.scatter(xs, ys). Label every chart.",
    ],
    "variants": [
        {"id": "pandas_bar", "label": "Draw the bar chart with pandas: .sort_values().plot.bar(ax=ax)",
         "require": [".plot.bar("], "bonus": 10,
         "hint": "pd.Series(values, index=categories).sort_values(ascending=False).plot.bar(ax=ax). "
                 "pandas labels the bars from the index.",
         "example": '''
import matplotlib.pyplot as plt
import pandas as pd

CHOICES = {"change over time": "line", "compare categories": "bar",
           "distribution": "histogram", "relationship": "scatter",
           "part of a whole": "bar"}


def choose_chart(question):
    if question not in CHOICES:
        raise ValueError(f"unknown question type: {question}")
    return CHOICES[question]


def bar_by_category(categories, values):
    fig, ax = plt.subplots()
    pd.Series(values, index=categories).sort_values(ascending=False).plot.bar(ax=ax)
    ax.set_title("Cost by category")
    ax.set_ylabel("Cost")
    return fig


def histogram(values, bins):
    fig, ax = plt.subplots()
    ax.hist(values, bins=bins)
    ax.set_title("Response times")
    ax.set_xlabel("Minutes")
    ax.set_ylabel("Number of calls")
    return fig


def scatter_chart(xs, ys):
    fig, ax = plt.subplots()
    ax.scatter(xs, ys)
    ax.set_title("Patrol hours vs incidents")
    ax.set_xlabel("Patrol hours")
    ax.set_ylabel("Incidents")
    return fig
'''},
        {"id": "trend_line", "label": "Add the least-squares trend line (from Case 27) to the scatter plot",
         "require": ["polyfit("], "bonus": 15,
         "hint": "slope, intercept = np.polyfit(xs, ys, 1), then ax.plot(xs_sorted, "
                 "slope * xs_sorted + intercept). A scatter plus its trend line is the classic "
                 "'relationship' chart.",
         "example": '''
import matplotlib.pyplot as plt
import numpy as np

CHOICES = {"change over time": "line", "compare categories": "bar",
           "distribution": "histogram", "relationship": "scatter",
           "part of a whole": "bar"}


def choose_chart(question):
    if question not in CHOICES:
        raise ValueError(f"unknown question type: {question}")
    return CHOICES[question]


def bar_by_category(categories, values):
    pairs = sorted(zip(values, categories), reverse=True)
    fig, ax = plt.subplots()
    ax.bar([c for _v, c in pairs], [v for v, _c in pairs])
    ax.set_title("Cost by category")
    ax.set_ylabel("Cost")
    return fig


def histogram(values, bins):
    fig, ax = plt.subplots()
    ax.hist(values, bins=bins)
    ax.set_title("Response times")
    ax.set_xlabel("Minutes")
    ax.set_ylabel("Number of calls")
    return fig


def scatter_chart(xs, ys):
    fig, ax = plt.subplots()
    ax.scatter(xs, ys)
    slope, intercept = np.polyfit(xs, ys, 1)
    line_x = np.sort(np.asarray(xs, dtype=float))
    ax.plot(line_x, slope * line_x + intercept, color="black", label="trend")
    ax.set_title("Patrol hours vs incidents")
    ax.set_xlabel("Patrol hours")
    ax.set_ylabel("Incidents")
    return fig
'''},
    ],
    "review": [
        {"q": "Which chart answers 'how has this changed over time?'",
         "a": "A line chart, with time on the x axis."},
        {"q": "Which chart shows the shape of ONE numeric variable (typical values, spread, outliers)?",
         "a": "A histogram."},
        {"q": "Why sort the bars in a bar chart by size?",
         "a": "So the eye reads the ranking instantly. Alphabetical order makes people hunt for the biggest bar."},
        {"q": "Why do many data people avoid pie charts?",
         "a": "Humans compare lengths far better than angles. A sorted bar chart shows parts of a whole more accurately."},
    ],
}

LESSON = """
LESSON 45 - The right chart for the question
============================================

The question decides the chart. Not the data, not what looks impressive.

    QUESTION                                    CHART
    How has it changed over time?               LINE         time along the x axis
    Which category is biggest?                  BAR          sorted biggest first
    What do typical values look like?           HISTOGRAM    the shape of ONE number
    Do two numbers move together?               SCATTER      one dot per row
    What share does each part have?             BAR          (not a pie: see below)

Bar charts: sort them
---------------------
    pairs = sorted(zip(values, categories), reverse=True)
    ax.bar([c for _v, c in pairs], [v for v, _c in pairs])

Unsorted, the reader has to hunt for the biggest bar. Sorted, the ranking is
the first thing they see. Alphabetical order is almost never what anyone wants.

Histograms: the shape of a variable
-----------------------------------
    ax.hist(response_times, bins=10)

The range is cut into equal-width BINS and each bar counts the values falling in
it. One glance tells you the typical value, the spread, any skew (a long tail
to one side, remember Lesson 23), and lonely outliers. Too few bins hides the
shape; too many makes noise. Try a few.

Scatter plots: relationships
----------------------------
    ax.scatter(patrol_hours, incidents)

One dot per row. An upward cloud is a positive correlation; downward is
negative; a shapeless blob means little relationship. Always look at the scatter
before you quote a correlation: Lesson 25's U-shape has r near 0 but an
obvious pattern you can SEE.

Why not pies?
-------------
People judge LENGTHS accurately and ANGLES badly. With slices of 23% and 27%,
readers cannot tell which is bigger. A sorted bar chart shows the same parts of
a whole without the guessing.

YOUR CASE
---------
    choose_chart(question)          -> "line", "bar", "histogram" or "scatter" for the
                                       question types "change over time",
                                       "compare categories", "distribution", "relationship"
                                       and "part of a whole". ValueError for anything else.
    bar_by_category(categories, values) -> a Figure: bars sorted BIGGEST FIRST, with a title
    histogram(values, bins)         -> a Figure: a histogram with exactly `bins` bars, a title
                                       and both axis labels
    scatter_chart(xs, ys)           -> a Figure: a scatter plot with a title and both
                                       axis labels
"""

SOLUTION = '''import matplotlib.pyplot as plt

CHOICES = {"change over time": "line", "compare categories": "bar",
           "distribution": "histogram", "relationship": "scatter",
           "part of a whole": "bar"}


def choose_chart(question):
    if question not in CHOICES:
        raise ValueError(f"unknown question type: {question}")
    return CHOICES[question]


def bar_by_category(categories, values):
    pairs = sorted(zip(values, categories), reverse=True)
    fig, ax = plt.subplots()
    ax.bar([c for _v, c in pairs], [v for v, _c in pairs])
    ax.set_title("Cost by category")
    ax.set_ylabel("Cost")
    return fig


def histogram(values, bins):
    fig, ax = plt.subplots()
    ax.hist(values, bins=bins)
    ax.set_title("Response times")
    ax.set_xlabel("Minutes")
    ax.set_ylabel("Number of calls")
    return fig


def scatter_chart(xs, ys):
    fig, ax = plt.subplots()
    ax.scatter(xs, ys)
    ax.set_title("Patrol hours vs incidents")
    ax.set_xlabel("Patrol hours")
    ax.set_ylabel("Incidents")
    return fig
'''


def check(m, t):
    from matplotlib.figure import Figure

    choose = t.has(m, "choose_chart")
    for q, want in [("change over time", "line"), ("compare categories", "bar"),
                    ("distribution", "histogram"), ("relationship", "scatter"),
                    ("part of a whole", "bar")]:
        t.eq(f"choose_chart({q!r})", choose(q), want, "See the table in the lesson.")
    t.raises("choose_chart with an unknown question", lambda: choose("vibes"), ValueError,
             "Refuse questions you do not know how to chart.")

    cats = ["fuel", "overtime", "repairs", "kit"]
    vals = [120.0, 340.0, 85.0, 210.0]
    fig = t.has(m, "bar_by_category")(cats, vals)
    t.ok("bar_by_category must return the Figure", isinstance(fig, Figure), "return fig")
    ax = fig.axes[0]
    t.ok("bar_by_category needs a title", bool(ax.get_title()), "ax.set_title(...)")
    heights = [p.get_height() for p in ax.patches]
    t.allclose("bar heights, biggest first", heights, [340.0, 210.0, 120.0, 85.0],
               tip="Sort the pairs biggest first before drawing.")
    fig.canvas.draw()
    labels = [x.get_text() for x in ax.get_xticklabels()]
    t.eq("bar labels follow the bars", labels, ["overtime", "kit", "fuel", "repairs"],
         "Sort categories TOGETHER with their values, so each label stays with its bar.")

    times = [4, 6, 5, 7, 8, 5, 6, 30, 7, 6, 5, 9, 6, 7, 8, 5]
    fig = t.has(m, "histogram")(times, 5)
    ax = fig.axes[0]
    t.eq("histogram bars", len(ax.patches), 5, "ax.hist(values, bins=bins)")
    t.near("histogram counts every value", sum(p.get_height() for p in ax.patches), len(times),
           tip="Every value lands in exactly one bin.")
    for what, value in (("title", ax.get_title()), ("x label", ax.get_xlabel()),
                        ("y label", ax.get_ylabel())):
        t.ok(f"histogram needs a {what}", bool(value), "Label it: what is measured, and 'how many'.")

    xs = [100, 110, 120, 130, 140, 150]
    ys = [40, 38, 35, 33, 30, 28]
    fig = t.has(m, "scatter_chart")(xs, ys)
    ax = fig.axes[0]
    t.ok("scatter_chart must draw points", len(ax.collections) >= 1, "ax.scatter(xs, ys)")
    t.allclose("scatter points", ax.collections[0].get_offsets(), [list(p) for p in zip(xs, ys)],
               tip="One dot per (x, y) pair.")
    for what, value in (("title", ax.get_title()), ("x label", ax.get_xlabel()),
                        ("y label", ax.get_ylabel())):
        t.ok(f"scatter_chart needs a {what}", bool(value), "Name both variables on the axes.")
