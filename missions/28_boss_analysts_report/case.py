import statistics

META = {
    "title": "BOSS CASE: The Analyst's Report",
    "chapter": 6,
    "kind": "boss",
    "concepts": ["group by", "summary statistics", "outlier detection",
                 "correlation", "Simpson's paradox", "analysis pipeline"],
    "story": (
        "The Commissioner is about to CUT patrol hours. The pooled numbers from three "
        "districts say more patrol hours go with MORE incidents, so why pay for them? "
        "You have one night to check that analysis. You suspect two traps are hiding in "
        "the data. Find both, and write the report that stops a bad decision."
    ),
    "predict": {
        "code": "# District A: hours go UP, incidents go DOWN  (r = -0.99)\n# District B: hours go UP, incidents go DOWN  (r = -0.98)\n# But B gets far more hours AND has far more incidents than A.\n#\n# Pool A and B together. Will the pooled correlation be\n# negative, or can it come out POSITIVE?",
        "answer": "positive",
        "explain": (
            "It can come out positive. Within each district the relationship is strongly "
            "negative, but the district itself is a hidden third factor: the busy district "
            "gets both more hours and more crime. Pool them and that between-district "
            "difference swamps the real within-district pattern. This is Simpson's paradox, "
            "and it is in this case's data."
        ),
    },
    "hints": [
        "group_values: groups.setdefault(r[key], []).append(r[field]) in a loop. "
        "group_summary builds on it: for each group, round(mean, 2), the median, and "
        "round(population std, 2). You may use the statistics module now: you earned it.",
        "outlier_rows: compute Q1 and Q3 as the medians of the lower and upper halves "
        "(leave the middle out for an odd count), then keep rows outside the 1.5 x IQR "
        "fences. report: remove the outlier rows, recompute within_group_r on what is "
        "left, and base the verdict on the mean of THOSE correlations.",
    ],
    "variants": [
        {"id": "by_hand", "label": "HARD: the whole report with NO statistics module",
         "forbid": ["statistics"], "bonus": 25,
         "hint": "Bring back your own mean, median, population std and correlation from "
                 "Chapter 6. Notice how much you are copying: that is what Chapter 4's "
                 "modules are for.",
         "example": '''
def _mean(v):
    return sum(v) / len(v)


def _median(v):
    o = sorted(v)
    n = len(o)
    mid = n // 2
    return o[mid] if n % 2 else (o[mid - 1] + o[mid]) / 2


def _pstd(v):
    m = _mean(v)
    return (sum((x - m) ** 2 for x in v) / len(v)) ** 0.5


def _corr(xs, ys):
    mx, my = _mean(xs), _mean(ys)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / len(xs)
    return cov / (_pstd(xs) * _pstd(ys))


def group_values(rows, key, field):
    groups = {}
    for r in rows:
        groups.setdefault(r[key], []).append(r[field])
    return groups


def group_summary(rows, key, field):
    return {g: {"mean": round(_mean(v), 2), "median": _median(v), "std": round(_pstd(v), 2)}
            for g, v in group_values(rows, key, field).items()}


def outlier_rows(rows, field):
    o = sorted(r[field] for r in rows)
    n = len(o)
    mid = n // 2
    lower = o[:mid]
    upper = o[mid:] if n % 2 == 0 else o[mid + 1:]
    q1, q3 = _median(lower), _median(upper)
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return [r for r in rows if r[field] < low or r[field] > high]


def within_group_r(rows, key, x, y):
    xs = group_values(rows, key, x)
    ys = group_values(rows, key, y)
    return {g: round(_corr(xs[g], ys[g]), 3) for g in xs}


def report(rows):
    outs = outlier_rows(rows, "incidents")
    clean = [r for r in rows if r not in outs]
    within_clean = within_group_r(clean, "district", "hours", "incidents")
    better = _mean(list(within_clean.values())) < 0
    return {
        "rows": len(rows),
        "incidents_by_district": group_summary(rows, "district", "incidents"),
        "outliers": [(r["district"], r["month"]) for r in outs],
        "pooled_r": round(_corr([r["hours"] for r in rows], [r["incidents"] for r in rows]), 3),
        "within_r": within_group_r(rows, "district", "hours", "incidents"),
        "within_r_clean": within_clean,
        "verdict": "more hours, fewer incidents" if better else "no clear benefit",
    }
'''},
        {"id": "defaultdict", "label": "Group the values with collections.defaultdict(list)",
         "require": ["defaultdict"], "bonus": 10,
         "hint": "groups = defaultdict(list); groups[r[key]].append(r[field]); return dict(groups).",
         "example": '''
import statistics
from collections import defaultdict


def group_values(rows, key, field):
    groups = defaultdict(list)
    for r in rows:
        groups[r[key]].append(r[field])
    return dict(groups)


def group_summary(rows, key, field):
    return {g: {"mean": round(statistics.mean(v), 2), "median": statistics.median(v),
                "std": round(statistics.pstdev(v), 2)}
            for g, v in group_values(rows, key, field).items()}


def _median(v):
    return statistics.median(v)


def outlier_rows(rows, field):
    o = sorted(r[field] for r in rows)
    n = len(o)
    mid = n // 2
    lower = o[:mid]
    upper = o[mid:] if n % 2 == 0 else o[mid + 1:]
    q1, q3 = _median(lower), _median(upper)
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return [r for r in rows if r[field] < low or r[field] > high]


def within_group_r(rows, key, x, y):
    xs = group_values(rows, key, x)
    ys = group_values(rows, key, y)
    return {g: round(statistics.correlation(xs[g], ys[g]), 3) for g in xs}


def report(rows):
    outs = outlier_rows(rows, "incidents")
    clean = [r for r in rows if r not in outs]
    within_clean = within_group_r(clean, "district", "hours", "incidents")
    better = statistics.mean(within_clean.values()) < 0
    hours = [r["hours"] for r in rows]
    incidents = [r["incidents"] for r in rows]
    return {
        "rows": len(rows),
        "incidents_by_district": group_summary(rows, "district", "incidents"),
        "outliers": [(r["district"], r["month"]) for r in outs],
        "pooled_r": round(statistics.correlation(hours, incidents), 3),
        "within_r": within_group_r(rows, "district", "hours", "incidents"),
        "within_r_clean": within_clean,
        "verdict": "more hours, fewer incidents" if better else "no clear benefit",
    }
'''},
    ],
    "review": [
        {"q": "What is Simpson's paradox?",
         "a": "A trend that appears inside every group reverses, or disappears, when the groups are pooled, because a hidden factor (here, the district) drives both variables."},
        {"q": "Why must you check for outliers before trusting a correlation?",
         "a": "A single extreme value can flip the sign of a correlation computed on a small group, as the riot month did for the south district."},
        {"q": "What is the safe order for an analysis like this one?",
         "a": "Look at each group separately, check for outliers, then compare pooled and within-group results before concluding anything."},
        {"q": "When you remove outliers, what must you also do?",
         "a": "Report that you did it, which rows, and why. Silently deleting inconvenient data is how analyses become dishonest."},
    ],
}

LESSON = """
BOSS CASE - The Analyst's Report
================================

The data: three districts, six months each. Every row looks like

    {"district": "south", "month": 6, "hours": 105, "incidents": 90}

The claim on the Commissioner's desk: across all 18 rows, patrol hours and
incidents are POSITIVELY correlated, so patrols do not help, so cut them.

Your job is not to compute one number. It is to check whether that one number
can be trusted. Professional analysis is mostly this: interrogating a
conclusion before anyone acts on it.

Step 1 - Look INSIDE each group
-------------------------------
Never trust only the pooled number. Split by district and compute the
correlation inside each one. If the groups disagree with the pooled result,
something is going on.

Step 2 - Hunt for outliers
--------------------------
Run the IQR rule from Case 24 across all incidents. A single extreme month, a
riot or a festival or a data-entry typo, can dominate a correlation that is
built on only six points. Find it, NAME it, and recompute without it.

Never delete outliers silently. Your report must say which rows you set aside
and why. "We removed inconvenient data and our answer improved" is what
dishonest analysis looks like. "Month 6 in the south was a riot, a one-off
event, so we show results with and without it" is what honest analysis looks
like.

Step 3 - Simpson's paradox
--------------------------
Even after removing the outlier, the pooled correlation can stay positive
while EVERY district on its own is strongly negative. How?

    the busy district gets MORE patrol hours,   because it is busy
    the busy district has MORE incidents,       because it is busy

The district is a confounder sitting behind both numbers. Pooling mixes "which
district is this?" up with "do patrols help?". Inside any one district, where
the district is held fixed, more hours really do mean fewer incidents.

Simpson's paradox shows up everywhere: hospital survival rates, university
admissions, A/B tests split across devices. Whenever groups differ in size or
baseline, look inside them.

Step 4 - The verdict
--------------------
Base it on the cleaned, within-district evidence, not on the misleading pooled
figure. Then the report must show BOTH, so the Commissioner can see exactly why
the first analysis was wrong.

You may use the statistics module in this case. The HARD remix asks you to do
the whole thing by hand.

YOUR CASE
---------
    group_values(rows, key, field)   -> {group: [field values, in row order]}
    group_summary(rows, key, field)  -> {group: {"mean": 2 dp, "median": ...,
                                                 "std": population std, 2 dp}}
    outlier_rows(rows, field)        -> rows outside the 1.5 x IQR fences (median-of-
                                        halves quartiles), in original order
    within_group_r(rows, key, x, y)  -> {group: correlation of x and y, 3 dp}
    report(rows) -> {
        "rows":                  how many rows
        "incidents_by_district": group_summary on incidents
        "outliers":              [(district, month), ...] for the incident outliers
        "pooled_r":              correlation of hours and incidents, all rows, 3 dp
        "within_r":              within_group_r on ALL rows
        "within_r_clean":        within_group_r after removing the outlier rows
        "verdict":               "more hours, fewer incidents" if the mean of
                                 within_r_clean is negative, else "no clear benefit"
    }
"""

SOLUTION = '''import statistics


def group_values(rows, key, field):
    groups = {}
    for r in rows:
        groups.setdefault(r[key], []).append(r[field])
    return groups


def group_summary(rows, key, field):
    out = {}
    for g, values in group_values(rows, key, field).items():
        out[g] = {
            "mean": round(statistics.mean(values), 2),
            "median": statistics.median(values),
            "std": round(statistics.pstdev(values), 2),
        }
    return out


def _quartiles(values):
    o = sorted(values)
    n = len(o)
    mid = n // 2
    lower = o[:mid]
    upper = o[mid:] if n % 2 == 0 else o[mid + 1:]
    return statistics.median(lower), statistics.median(upper)


def outlier_rows(rows, field):
    q1, q3 = _quartiles([r[field] for r in rows])
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return [r for r in rows if r[field] < low or r[field] > high]


def within_group_r(rows, key, x, y):
    xs = group_values(rows, key, x)
    ys = group_values(rows, key, y)
    return {g: round(statistics.correlation(xs[g], ys[g]), 3) for g in xs}


def report(rows):
    outs = outlier_rows(rows, "incidents")
    clean = [r for r in rows if r not in outs]
    within_clean = within_group_r(clean, "district", "hours", "incidents")
    better = statistics.mean(within_clean.values()) < 0
    hours = [r["hours"] for r in rows]
    incidents = [r["incidents"] for r in rows]
    return {
        "rows": len(rows),
        "incidents_by_district": group_summary(rows, "district", "incidents"),
        "outliers": [(r["district"], r["month"]) for r in outs],
        "pooled_r": round(statistics.correlation(hours, incidents), 3),
        "within_r": within_group_r(rows, "district", "hours", "incidents"),
        "within_r_clean": within_clean,
        "verdict": "more hours, fewer incidents" if better else "no clear benefit",
    }
'''

_RAW = {
    "north": ([100, 110, 120, 130, 140, 150], [40, 38, 35, 33, 30, 28]),
    "south": ([80, 85, 90, 95, 100, 105], [50, 49, 47, 46, 44, 90]),
    "east": ([60, 65, 70, 75, 80, 85], [20, 19, 19, 18, 17, 16]),
}


def make_rows():
    rows = []
    for district, (hours, incidents) in _RAW.items():
        for month, (h, i) in enumerate(zip(hours, incidents), start=1):
            rows.append({"district": district, "month": month, "hours": h, "incidents": i})
    return rows


def _near_dict(t, label, got, want, tol):
    t.ok(f"{label} should be a dict with keys {sorted(want)}",
         isinstance(got, dict) and sorted(got) == sorted(want),
         f"Expected exactly these keys: {sorted(want)}")
    for k in want:
        t.near(f"{label}[{k!r}]", got[k], want[k], tol=tol)


def check(m, t):
    gv = t.has(m, "group_values")
    gs = t.has(m, "group_summary")
    outl = t.has(m, "outlier_rows")
    wr = t.has(m, "within_group_r")
    rep = t.has(m, "report")

    rows = make_rows()
    t.eq("group_values", gv(rows, "district", "incidents"),
         {d: list(inc) for d, (_h, inc) in _RAW.items()},
         "Collect each district's values, keeping the row order.")
    t.eq("group_values must not change the rows", rows, make_rows(),
         "Read the rows; never modify them.")

    summary = gs(rows, "district", "incidents")
    t.ok("group_summary should have one entry per district",
         isinstance(summary, dict) and sorted(summary) == ["east", "north", "south"],
         "One summary dict per district.")
    for d, (_h, inc) in _RAW.items():
        s = summary[d]
        t.ok(f"group_summary[{d!r}] needs mean, median and std",
             isinstance(s, dict) and sorted(s) == ["mean", "median", "std"],
             'Each summary is {"mean": ..., "median": ..., "std": ...}')
        t.near(f"{d} mean", s["mean"], round(statistics.mean(inc), 2), tol=0.011,
               tip="Rounded to 2 dp.")
        t.near(f"{d} median", s["median"], statistics.median(inc), tol=1e-9)
        t.near(f"{d} std", s["std"], round(statistics.pstdev(inc), 2), tol=0.011,
               tip="POPULATION std, rounded to 2 dp.")

    found = outl(rows, "incidents")
    t.eq("outlier_rows", [(r["district"], r["month"]) for r in found], [("south", 6)],
         "Across all 18 rows: Q1 19, Q3 46, IQR 27, upper fence 86.5. Only the riot month.")

    within = wr(rows, "district", "hours", "incidents")
    want_within = {d: round(statistics.correlation(h, i), 3) for d, (h, i) in _RAW.items()}
    _near_dict(t, "within_group_r", within, want_within, tol=0.0011)

    r = rep(rows)
    want_keys = ["incidents_by_district", "outliers", "pooled_r", "rows",
                 "verdict", "within_r", "within_r_clean"]
    t.eq("report keys", sorted(r) if isinstance(r, dict) else r, want_keys,
         "The report needs exactly these seven keys.")
    t.eq("report rows", r["rows"], 18, "Three districts, six months each.")
    t.eq("report outliers", r["outliers"], [("south", 6)], "A list of (district, month) tuples.")
    hours = [x["hours"] for x in rows]
    incidents = [x["incidents"] for x in rows]
    t.near("report pooled_r", r["pooled_r"], round(statistics.correlation(hours, incidents), 3),
           tol=0.0011, tip="Correlation across ALL 18 rows. It comes out POSITIVE. That is the trap.")
    t.ok("the pooled correlation really is positive (the misleading headline)", r["pooled_r"] > 0,
         "Pooled across districts, hours and incidents rise together.")
    _near_dict(t, "report within_r", r["within_r"], want_within, tol=0.0011)
    t.ok("the south looks POSITIVE before cleaning", r["within_r"]["south"] > 0,
         "One riot month flips the south district's correlation.")

    clean = [x for x in rows if not (x["district"] == "south" and x["month"] == 6)]
    want_clean = {}
    for d in _RAW:
        hs = [x["hours"] for x in clean if x["district"] == d]
        ins = [x["incidents"] for x in clean if x["district"] == d]
        want_clean[d] = round(statistics.correlation(hs, ins), 3)
    _near_dict(t, "report within_r_clean", r["within_r_clean"], want_clean, tol=0.0011)
    t.ok("after cleaning, every district is negative",
         all(v < 0 for v in r["within_r_clean"].values()),
         "Remove the outlier rows FIRST, then recompute within each district.")
    t.eq("report verdict", r["verdict"], "more hours, fewer incidents",
         "Judge on the cleaned within-district evidence, not the pooled headline.")
