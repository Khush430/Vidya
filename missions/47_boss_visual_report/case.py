META = {
    "title": "BOSS CASE: Why Did Sales Drop?",
    "chapter": 10,
    "kind": "boss",
    "needs": ["matplotlib", "pandas"],
    "concepts": ["subplots", "dashboard", "storytelling", "findings", "decomposing a change",
                 "communication"],
    "story": (
        "Sales fell last quarter and the board meets on Monday. Everyone has a theory: "
        "prices, the weather, the new competitor. You have the data: twelve months of "
        "sales for three regions. Build ONE figure with four panels that tells the whole "
        "story, plus the headline sentence the CEO will repeat. The number has to be "
        "right, and the chart has to make it obvious."
    ),
    "predict": {
        "code": "# Q3 sales: north 306, others 402   (total 708)\n# Q4 sales: north 180, others 421   (total 601)\n# Total fell by 107. North fell by 126.\n# North's fall is what % of the total fall? (whole number)",
        "answer": "118",
        "explain": (
            "126 / 107 is about 1.18, so 118%. North fell by MORE than the whole company did, "
            "because the other regions GREW by 19 and hid part of the damage. 'One region "
            "explains more than 100% of the drop' sounds impossible until you split the "
            "change into its parts. That is why you always break a total down."
        ),
    },
    "hints": [
        "findings: q3 = df[df[\"month\"].between(7, 9)], q4 = df[df[\"month\"].between(10, 12)]; "
        "regional totals with groupby(\"region\")[\"sales\"].sum(); change_by_region = q4 - q3; the "
        "biggest drop is .idxmin(). 'Others' means every region except that one.",
        "build_report: fig, axes = plt.subplots(2, 2, figsize=(12, 8)); then draw on axes[0, 0], "
        "axes[0, 1], axes[1, 0] and axes[1, 1] in that order, each with its own set_title. "
        "fig.suptitle(headline) puts the finding on top of the whole figure.",
    ],
    "variants": [
        {"id": "mosaic", "label": "Lay out the four panels with plt.subplot_mosaic and named panels",
         "require": ["subplot_mosaic("], "bonus": 15,
         "hint": 'fig, ax = plt.subplot_mosaic([["trend", "regions"], ["change", "share"]]), then '
                 'ax["trend"].plot(...). Named panels make big dashboards readable.',
         "example": '''
import matplotlib.pyplot as plt


def _quarter(df, months):
    return df[df["month"].isin(months)].groupby("region")["sales"].sum()


def findings(df):
    q3 = _quarter(df, [7, 8, 9])
    q4 = _quarter(df, [10, 11, 12])
    change = (q4 - q3).sort_values()
    worst = change.idxmin()
    q3_total, q4_total = float(q3.sum()), float(q4.sum())
    change_pct = round((q4_total - q3_total) / q3_total * 100, 1)
    others_q3, others_q4 = q3.drop(worst).sum(), q4.drop(worst).sum()
    others_pct = round(float((others_q4 - others_q3) / others_q3 * 100), 1)
    headline = (f"Sales fell {abs(change_pct)}% from Q3 to Q4, driven by {worst.title()} "
                f"({change[worst]:+.0f}); the other regions grew {others_pct}%.")
    return {"q3_total": q3_total, "q4_total": q4_total, "change_pct": change_pct,
            "change_by_region": {k: float(v) for k, v in change.items()},
            "biggest_drop_region": worst, "others_change_pct": others_pct,
            "headline": headline}


def build_report(df):
    f = findings(df)
    fig, ax = plt.subplot_mosaic([["trend", "regions"], ["change", "share"]], figsize=(12, 8))
    total = df.groupby("month")["sales"].sum()
    ax["trend"].plot(total.index, total.values, marker="o")
    ax["trend"].set_title("Total sales per month")
    wide = df.pivot(index="month", columns="region", values="sales")
    for region in wide.columns:
        ax["regions"].plot(wide.index, wide[region], label=region)
    ax["regions"].legend()
    ax["regions"].set_title("Sales by region")
    change = f["change_by_region"]
    names = list(change)
    colours = ["tab:red" if n == f["biggest_drop_region"] else "lightgrey" for n in names]
    ax["change"].bar(names, [change[n] for n in names], color=colours)
    ax["change"].axhline(0, color="black", linewidth=0.8)
    ax["change"].set_title("Change from Q3 to Q4")
    q4 = df[df["month"] >= 10].groupby("region")["sales"].sum().sort_values(ascending=False)
    ax["share"].bar(q4.index, q4.values / q4.sum() * 100)
    ax["share"].set_ylim(bottom=0)
    ax["share"].set_title("Share of Q4 sales (%)")
    fig.suptitle(f["headline"])
    return fig
'''},
    ],
    "review": [
        {"q": "Why break a total change down by segment?",
         "a": "A total can hide opposite movements. One region can fall by more than the whole total while others grow, and you only see it once you split it."},
        {"q": "What makes a good chart title in a report?",
         "a": "It states the finding ('North drove the Q4 drop'), not just the topic ('Sales by region')."},
        {"q": "Why compute the headline numbers in code rather than typing them into the slide?",
         "a": "So they always match the data. Re-run with next quarter's data and the headline updates itself; nothing goes stale or gets mistyped."},
    ],
}

LESSON = """
BOSS CASE - Why did sales drop?
===============================

The data: one row per (month, region) with the sales that month.

    month  region  sales
    1      north   100
    1      south    80
    ...

Q3 is months 7 to 9; Q4 is months 10 to 12.

Step 1 - Compute the findings FIRST
-----------------------------------
A chart should SHOW a finding, so start by finding it:

    q3 = df[df["month"].between(7, 9)].groupby("region")["sales"].sum()
    q4 = df[df["month"].between(10, 12)].groupby("region")["sales"].sum()
    change = q4 - q3                  per region, lined up by region name

    total change %:      (q4.sum() - q3.sum()) / q3.sum() * 100
    biggest drop:        change.idxmin()
    everyone else:       q3.drop(worst), q4.drop(worst)

Decomposing a change by segment is one of the most useful things an analyst
does. Here it shows something surprising: one region fell by MORE than the
whole company did, because the others grew and partly hid it.

Step 2 - One figure, four panels
--------------------------------
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    axes[0, 0]   top-left      axes[0, 1]   top-right
    axes[1, 0]   bottom-left   axes[1, 1]   bottom-right

A good dashboard panel order runs from overview to explanation:
  1. top-left:     WHAT happened: total sales per month (a line)
  2. top-right:    WHERE: each region per month (lines, with a legend)
  3. bottom-left:  HOW MUCH each region changed, Q3 to Q4 (bars; the culprit
                   highlighted, a zero line drawn)
  4. bottom-right: CONTEXT: each region's share of Q4 sales (bars from zero)

Every panel gets its own title. Lesson 46's rules all apply.

Step 3 - The headline
---------------------
    fig.suptitle(headline)

The suptitle sits above all four panels. Build the sentence from the computed
numbers, never by hand:

    "Sales fell 15.1% from Q3 to Q4, driven by North (-126); the other regions grew 4.7%."

If next quarter's data arrives, rerun it and the headline updates itself.
Typed-in numbers go stale; computed ones cannot.

YOUR CASE
---------
    findings(df) -> {
        "q3_total": float, "q4_total": float,
        "change_pct": total % change, 1 dp,
        "change_by_region": {region: Q4 minus Q3},
        "biggest_drop_region": the region with the most negative change,
        "others_change_pct": % change of all OTHER regions combined, 1 dp,
        "headline": a sentence containing the region name in Title Case, the size of the
                    total fall (e.g. 15.1) and the others' growth (e.g. 4.7)
    }
    build_report(df) -> ONE Figure with 4 axes, in this order:
        0: a line of total sales for each of the 12 months
        1: one line per region (3 lines) with a legend
        2: one bar per region showing its Q3-to-Q4 change, most negative first
        3: any chart of each region's Q4 share
        every axes titled, and fig.suptitle set to the headline
"""

SOLUTION = '''import matplotlib.pyplot as plt


def _quarter(df, months):
    return df[df["month"].isin(months)].groupby("region")["sales"].sum()


def findings(df):
    q3 = _quarter(df, [7, 8, 9])
    q4 = _quarter(df, [10, 11, 12])
    change = (q4 - q3).sort_values()
    worst = change.idxmin()
    q3_total, q4_total = float(q3.sum()), float(q4.sum())
    change_pct = round((q4_total - q3_total) / q3_total * 100, 1)
    others_q3, others_q4 = q3.drop(worst).sum(), q4.drop(worst).sum()
    others_pct = round(float((others_q4 - others_q3) / others_q3 * 100), 1)
    headline = (f"Sales fell {abs(change_pct)}% from Q3 to Q4, driven by {worst.title()} "
                f"({change[worst]:+.0f}); the other regions grew {others_pct}%.")
    return {"q3_total": q3_total, "q4_total": q4_total, "change_pct": change_pct,
            "change_by_region": {k: float(v) for k, v in change.items()},
            "biggest_drop_region": worst, "others_change_pct": others_pct,
            "headline": headline}


def build_report(df):
    f = findings(df)
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))

    total = df.groupby("month")["sales"].sum()
    axes[0, 0].plot(total.index, total.values, marker="o")
    axes[0, 0].set_title("Total sales per month")

    for region, group in df.groupby("region"):
        axes[0, 1].plot(group["month"], group["sales"], label=region)
    axes[0, 1].legend()
    axes[0, 1].set_title("Sales by region")

    change = f["change_by_region"]
    names = list(change)
    colours = ["tab:red" if n == f["biggest_drop_region"] else "lightgrey" for n in names]
    axes[1, 0].bar(names, [change[n] for n in names], color=colours)
    axes[1, 0].axhline(0, color="black", linewidth=0.8)
    axes[1, 0].set_title("Change from Q3 to Q4")

    q4 = df[df["month"] >= 10].groupby("region")["sales"].sum().sort_values(ascending=False)
    axes[1, 1].bar(q4.index, q4.values / q4.sum() * 100)
    axes[1, 1].set_ylim(bottom=0)
    axes[1, 1].set_title("Share of Q4 sales (%)")

    fig.suptitle(f["headline"])
    return fig
'''

SALES = {
    "north": [100, 102, 98, 101, 99, 103, 100, 102, 104, 62, 58, 60],
    "south": [80, 81, 79, 82, 80, 83, 81, 82, 84, 85, 86, 86],
    "east": [50, 49, 51, 50, 52, 51, 50, 52, 53, 54, 55, 55],
}


def frame():
    import pandas as pd
    rows = [(month, region, s) for region, series in SALES.items()
            for month, s in enumerate(series, start=1)]
    return pd.DataFrame(rows, columns=["month", "region", "sales"]).sort_values(
        ["month", "region"]).reset_index(drop=True)


def check(m, t):
    from matplotlib.figure import Figure
    df = frame()

    f = t.has(m, "findings")(df)
    t.ok("findings must return a dict", isinstance(f, dict), "")
    for key in ("q3_total", "q4_total", "change_pct", "change_by_region",
                "biggest_drop_region", "others_change_pct", "headline"):
        t.ok(f"findings needs '{key}'", key in f, "See the list in the lesson.")
    t.near("q3_total", f["q3_total"], 708, tip="Months 7, 8 and 9, all regions.")
    t.near("q4_total", f["q4_total"], 601, tip="Months 10, 11 and 12.")
    t.near("change_pct", f["change_pct"], -15.1, tol=0.051, tip="(601 - 708) / 708 * 100, rounded to 1 dp.")
    t.eq("change_by_region", {k: round(float(v), 6) for k, v in f["change_by_region"].items()},
         {"north": -126.0, "south": 10.0, "east": 9.0}, "Q4 minus Q3 for each region.")
    t.eq("biggest_drop_region", f["biggest_drop_region"], "north", "The most negative change: idxmin().")
    t.near("others_change_pct", f["others_change_pct"], 4.7, tol=0.051,
           tip="South and east together: from 402 to 421.")
    h = f["headline"]
    t.ok("the headline must be a sentence", isinstance(h, str) and len(h) > 20, "Build it with an f-string.")
    t.ok(f"the headline must name the region in Title Case (got: {h!r})", "North" in h, "region.title()")
    t.ok(f"the headline must state the fall, 15.1 (got: {h!r})", "15.1" in h,
         "Use the computed change_pct, never a typed-in number.")
    t.ok(f"the headline must state the others' growth, 4.7 (got: {h!r})", "4.7" in h, "")

    fig = t.has(m, "build_report")(df)
    t.ok("build_report must return ONE Figure", isinstance(fig, Figure), "return fig")
    axes = fig.axes
    t.eq("build_report panels", len(axes), 4, "plt.subplots(2, 2): four panels.")
    titles = [a.get_title() for a in axes]
    t.ok("every panel needs a title", all(titles), f"Titles found: {titles}")
    t.eq("panel titles must all be different", len(set(titles)), 4, "Each panel answers a different question.")
    sup = fig._suptitle.get_text() if fig._suptitle is not None else ""
    t.eq("the figure's suptitle is the headline", sup, h, "fig.suptitle(findings(df)['headline'])")

    trend = axes[0]
    t.ok("panel 1 is a line of total sales", len(trend.lines) >= 1, "axes[0, 0].plot(...)")
    totals = df.groupby("month")["sales"].sum().tolist()
    t.allclose("panel 1 data: total sales per month", trend.lines[0].get_ydata(), totals,
               tip="Sum all regions for each month.")

    regions = axes[1]
    t.eq("panel 2 has one line per region", len(regions.lines), 3, "Loop over df.groupby(\"region\").")
    legend = regions.get_legend()
    t.ok("panel 2 needs a legend", legend is not None, "label=region, then .legend()")
    t.eq("panel 2 legend", sorted(x.get_text() for x in legend.get_texts()), ["east", "north", "south"])

    change = axes[2]
    t.allclose("panel 3 bars: Q3-to-Q4 change, most negative first",
               [p.get_height() for p in change.patches], [-126.0, 9.0, 10.0],
               tip="Sort the changes ascending so the biggest drop comes first.")

    share = axes[3]
    t.ok("panel 4 needs a chart", len(share.patches) + len(share.lines) + len(share.collections) > 0,
         "Show each region's share of Q4 sales.")
