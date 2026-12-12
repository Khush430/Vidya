META = {
    "title": "Honest Charts",
    "chapter": 10,
    "kind": "case",
    "needs": ["matplotlib"],
    "concepts": ["misleading charts", "truncated axis", "data labels", "highlighting",
                 "annotation", "units"],
    "story": (
        "A rival agency's report shows a bar chart where their solve rate towers over "
        "ours. The real numbers are 97% against 96%. They started the y axis at 95. Every "
        "number on the chart is true, and the chart is a lie. Learn to build charts that "
        "are both honest and clear: start bars at zero, put the numbers on the bars, and "
        "point the reader's eye at the one thing that matters."
    ),
    "predict": {
        "code": "# Two bars: 96 and 97. The y axis runs from 95 to 98.\n# On screen, how many times TALLER does the 97 bar look\n# than the 96 bar?",
        "answer": "2",
        "explain": (
            "Measured from the axis floor at 95, the bars are 1 and 2 units tall, so 97 LOOKS "
            "twice as big as 96, though the real difference is about 1%. Bar length must "
            "encode the true value, so bar charts start at zero. Always."
        ),
    },
    "hints": [
        'honest_bar: ax.bar(...), then ax.set_ylim(bottom=0) and ax.set_ylabel(f"{measure} ({unit})"). '
        "labelled_bars: bars = ax.bar(...); ax.bar_label(bars) writes each bar's value on top of it.",
        'highlight_bar: colours = ["tab:red" if c == focus else "lightgrey" for c in categories]; '
        "ax.bar(categories, values, color=colours). annotate_peak: find the biggest value and its "
        'month, then ax.annotate(f"Peak: {peak:g}", xy=(peak_month, peak), xytext=(...), '
        'arrowprops={"arrowstyle": "->"}).',
    ],
    "variants": [
        {"id": "manual_labels", "label": "Write the bar labels yourself with ax.text, no bar_label",
         "require": ["ax.text("], "forbid": ["bar_label"], "bonus": 10,
         "hint": 'Loop over the bars: ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), '
                 'f"{value:g}", ha="center", va="bottom"). Now you know where bar_label puts them.',
         "example": '''
import matplotlib.pyplot as plt


def honest_bar(categories, values, measure, unit):
    fig, ax = plt.subplots()
    ax.bar(categories, values)
    ax.set_ylim(bottom=0)
    ax.set_ylabel(f"{measure} ({unit})")
    ax.set_title(f"{measure} by team")
    return fig


def labelled_bars(categories, values):
    fig, ax = plt.subplots()
    bars = ax.bar(categories, values)
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), f"{value:g}",
                ha="center", va="bottom")
    ax.set_title("Cases closed")
    return fig


def highlight_bar(categories, values, focus):
    colours = ["tab:red" if c == focus else "lightgrey" for c in categories]
    fig, ax = plt.subplots()
    ax.bar(categories, values, color=colours)
    ax.set_title(f"{focus} stands out")
    return fig


def annotate_peak(months, values):
    peak = max(values)
    peak_month = months[values.index(peak)]
    fig, ax = plt.subplots()
    ax.plot(months, values)
    ax.annotate(f"Peak: {peak:g}", xy=(peak_month, peak),
                xytext=(peak_month, peak * 0.8), arrowprops={"arrowstyle": "->"})
    ax.set_title("Incidents per month")
    return fig
'''},
        {"id": "set_color", "label": "Highlight by recolouring one bar with .set_color()",
         "require": [".set_color("], "bonus": 10,
         "hint": 'Draw every bar grey: bars = ax.bar(..., color="lightgrey"). Then '
                 'bars[categories.index(focus)].set_color("tab:red"). Bars are objects you can change.',
         "example": '''
import matplotlib.pyplot as plt


def honest_bar(categories, values, measure, unit):
    fig, ax = plt.subplots()
    ax.bar(categories, values)
    ax.set_ylim(bottom=0)
    ax.set_ylabel(f"{measure} ({unit})")
    ax.set_title(f"{measure} by team")
    return fig


def labelled_bars(categories, values):
    fig, ax = plt.subplots()
    bars = ax.bar(categories, values)
    ax.bar_label(bars)
    ax.set_title("Cases closed")
    return fig


def highlight_bar(categories, values, focus):
    fig, ax = plt.subplots()
    bars = ax.bar(categories, values, color="lightgrey")
    bars[categories.index(focus)].set_color("tab:red")
    ax.set_title(f"{focus} stands out")
    return fig


def annotate_peak(months, values):
    peak = max(values)
    peak_month = months[values.index(peak)]
    fig, ax = plt.subplots()
    ax.plot(months, values)
    ax.annotate(f"Peak: {peak:g}", xy=(peak_month, peak),
                xytext=(peak_month, peak * 0.8), arrowprops={"arrowstyle": "->"})
    ax.set_title("Incidents per month")
    return fig
'''},
    ],
    "review": [
        {"q": "Why must a bar chart's value axis start at zero?",
         "a": "Bar LENGTH is read as the value. Cutting the axis exaggerates differences: 97 vs 96 can look twice as big."},
        {"q": "When is it fine NOT to start an axis at zero?",
         "a": "For line charts showing change over time, where position (not length) carries the meaning, as long as the axis is clearly labelled."},
        {"q": "What is the 'grey out, highlight one' technique?",
         "a": "Draw everything in a muted colour and only the bar or line that matters in a strong colour, so the reader's eye goes straight to the point."},
        {"q": "Why should a value axis label include the unit?",
         "a": "'Cost' is ambiguous. 'Cost (£ thousands)' is not. Without units, the numbers mean nothing."},
    ],
}

LESSON = """
LESSON 46 - Honest charts
=========================

A chart is an ARGUMENT. It can be true and still mislead. Here are the commonest
tricks, and the habits that make your charts trustworthy and clear.

1. Bars start at zero
---------------------
    real values: 96 and 97
    axis from 95 to 98: the bars are 1 and 2 units tall. "Twice as good!"

A bar's LENGTH is read as its value, so cutting the axis turns a 1% gap into a
100% one. Bar charts start at zero. No exceptions:

    ax.set_ylim(bottom=0)

Line charts are different: position carries the meaning there, not length, so
zooming in to show a trend is fine, if the axis is clearly labelled.

2. Units on the axis
--------------------
    ax.set_ylabel("Cost (£)")          not just "Cost"

3. Put the numbers on the bars
------------------------------
    bars = ax.bar(categories, values)
    ax.bar_label(bars)

Readers stop squinting at gridlines and read the exact figure.

4. Highlight ONE thing
----------------------
If every bar is a different bright colour, nothing stands out. Make everything
grey and the important bar strong:

    colours = ["tab:red" if c == focus else "lightgrey" for c in categories]
    ax.bar(categories, values, color=colours)

The eye goes exactly where you want it. Good charts are designed, not just plotted.

5. Annotate the point you are making
------------------------------------
    ax.annotate("Peak: 45", xy=(6, 45), xytext=(6, 36),
                arrowprops={"arrowstyle": "->"})

xy is the point to mark; xytext is where the words go. The reader no longer has
to work out which bump you meant.

6. Titles that say the finding
------------------------------
"Incidents by month" describes the chart. "Incidents peaked in June" tells the
reader the point. In reports, write the second kind.

Other classic tricks to spot in other people's charts: two y axes with
different scales (any two lines can be made to "track" each other), cherry-picked
date ranges, 3D effects that distort size, and areas or icons scaled by height,
which multiplies the apparent difference.

YOUR CASE
---------
    honest_bar(categories, values, measure, unit)
                               -> bars with the y axis starting at 0, y label
                                  "<measure> (<unit>)", e.g. "Solve rate (%)", and a title
    labelled_bars(categories, values)
                               -> bars with each value written on its bar (e.g. "120", "45.5")
    highlight_bar(categories, values, focus)
                               -> every bar the same muted colour except `focus`, which
                                  is a different colour
    annotate_peak(months, values)
                               -> a line chart with an annotation at the highest point,
                                  whose text includes the peak value
"""

SOLUTION = '''import matplotlib.pyplot as plt


def honest_bar(categories, values, measure, unit):
    fig, ax = plt.subplots()
    ax.bar(categories, values)
    ax.set_ylim(bottom=0)
    ax.set_ylabel(f"{measure} ({unit})")
    ax.set_title(f"{measure} by team")
    return fig


def labelled_bars(categories, values):
    fig, ax = plt.subplots()
    bars = ax.bar(categories, values)
    ax.bar_label(bars)
    ax.set_title("Cases closed")
    return fig


def highlight_bar(categories, values, focus):
    colours = ["tab:red" if c == focus else "lightgrey" for c in categories]
    fig, ax = plt.subplots()
    ax.bar(categories, values, color=colours)
    ax.set_title(f"{focus} stands out")
    return fig


def annotate_peak(months, values):
    peak = max(values)
    peak_month = months[values.index(peak)]
    fig, ax = plt.subplots()
    ax.plot(months, values)
    ax.annotate(f"Peak: {peak:g}", xy=(peak_month, peak),
                xytext=(peak_month, peak * 0.8), arrowprops={"arrowstyle": "->"})
    ax.set_title("Incidents per month")
    return fig
'''


def check(m, t):
    from matplotlib.colors import to_rgba
    from matplotlib.figure import Figure

    fig = t.has(m, "honest_bar")(["us", "them"], [96.0, 97.0], "Solve rate", "%")
    t.ok("honest_bar must return the Figure", isinstance(fig, Figure), "return fig")
    ax = fig.axes[0]
    t.near("honest_bar y axis starts at zero", ax.get_ylim()[0], 0.0,
           tip="ax.set_ylim(bottom=0). A cut axis makes 97 look twice as big as 96.")
    t.eq("honest_bar y label", ax.get_ylabel(), "Solve rate (%)", 'f"{measure} ({unit})"')
    t.ok("honest_bar needs a title", bool(ax.get_title()), "")
    t.allclose("honest_bar heights", [p.get_height() for p in ax.patches], [96.0, 97.0])

    cats = ["north", "south", "east"]
    vals = [120, 45.5, 80]
    fig = t.has(m, "labelled_bars")(cats, vals)
    ax = fig.axes[0]
    texts = sorted(x.get_text() for x in ax.texts)
    t.eq("labelled_bars writes each value on its bar", texts, sorted(["120", "45.5", "80"]),
         "bars = ax.bar(...); ax.bar_label(bars). One label per bar, showing its value.")

    fig = t.has(m, "highlight_bar")(cats, vals, "south")
    ax = fig.axes[0]
    colours = [to_rgba(p.get_facecolor()) for p in ax.patches]
    t.eq("highlight_bar draws one bar per category", len(colours), 3, "")
    focus, others = colours[1], [colours[0], colours[2]]
    t.ok("the other bars must all share ONE muted colour", others[0] == others[1],
         'Give every non-focus bar the same colour, e.g. "lightgrey".')
    t.ok("the focus bar must stand out", focus != others[0],
         "The focus category gets a different, strong colour.")

    months = [1, 2, 3, 4, 5, 6]
    values = [30, 34, 29, 41, 38, 45]
    fig = t.has(m, "annotate_peak")(months, values)
    ax = fig.axes[0]
    t.eq("annotate_peak draws the line", len(ax.lines), 1, "ax.plot(months, values)")
    notes = [x for x in ax.texts if hasattr(x, "xy")]
    t.ok("annotate_peak needs an annotation", len(notes) >= 1,
         'ax.annotate("Peak: 45", xy=(peak_month, peak), ...)')
    note = notes[0]
    t.allclose("the annotation points at the peak", list(note.xy), [6, 45],
               tip="xy=(month of the highest value, the highest value)")
    t.ok("the annotation text includes the peak value", "45" in note.get_text(),
         'Say the number: f"Peak: {peak:g}"')
