META = {
    "title": "The Time Detectives",
    "chapter": 9,
    "kind": "case",
    "needs": ["pandas"],
    "concepts": ["datetime", "to_datetime", "dt accessor", "resample", "rolling window",
                 "shift", "seasonality"],
    "story": (
        "Six weeks of daily incident counts, dates stored as plain text. The Superintendent "
        "asks the time questions: monthly totals, a smooth weekly trend instead of jumpy "
        "daily numbers, which weekday is worst, and how each day compares with the same "
        "weekday last week. Dates are where spreadsheets quietly fall apart, and where "
        "pandas shines."
    ),
    "predict": {
        "code": 'import pandas as pd\nd = pd.to_datetime(pd.Series(["2026-01-03", "2026-01-04"]))\nprint(d.dt.day_name().tolist())',
        "answer": "['Saturday', 'Sunday']",
        "explain": (
            "Once text has been converted to real datetimes, the .dt accessor knows the "
            "calendar: day names, months, weeks, quarters and leap years, for free. As plain "
            "text, '2026-01-03' is just ten characters. Convert dates FIRST, before anything else."
        ),
    },
    "hints": [
        'parse_dates: out = df.copy(); out["date"] = pd.to_datetime(out["date"]). add_parts: '
        'out["month"] = out["date"].dt.month, out["weekday"] = out["date"].dt.day_name(), '
        'out["is_weekend"] = out["date"].dt.dayofweek >= 5 (Monday is 0, so 5 and 6 are the weekend).',
        'monthly_totals: df.set_index("date")["incidents"].resample("MS").sum() ("MS" means '
        'month start). rolling_week: df["incidents"].rolling(7).mean(). busiest_weekday: '
        'groupby the day name, take the mean, then .idxmax(). vs_last_week: '
        'df["incidents"] - df["incidents"].shift(7).',
    ],
    "variants": [
        {"id": "to_period", "label": "Total each month with dt.to_period(\"M\") and groupby",
         "require": ["to_period("], "forbid": ["resample("], "bonus": 10,
         "hint": 'df.groupby(df["date"].dt.to_period("M"))["incidents"].sum(). A Period is a '
                 'whole month, rather than one instant on its first day.',
         "example": '''
import pandas as pd


def parse_dates(df):
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"])
    return out


def add_parts(df):
    out = df.copy()
    out["month"] = out["date"].dt.month
    out["weekday"] = out["date"].dt.day_name()
    out["is_weekend"] = out["date"].dt.dayofweek >= 5
    return out


def monthly_totals(df):
    return df.groupby(df["date"].dt.to_period("M"))["incidents"].sum()


def rolling_week(df):
    return df["incidents"].rolling(7).mean()


def busiest_weekday(df):
    return df.groupby(df["date"].dt.day_name())["incidents"].mean().idxmax()


def vs_last_week(df):
    return df["incidents"] - df["incidents"].shift(7)
'''},
        {"id": "grouper", "label": "Total each month with pd.Grouper(key=\"date\", freq=\"MS\")",
         "require": ["Grouper("], "bonus": 10,
         "hint": 'df.groupby(pd.Grouper(key="date", freq="MS"))["incidents"].sum() groups by '
                 "month without moving date into the index.",
         "example": '''
import pandas as pd


def parse_dates(df):
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"])
    return out


def add_parts(df):
    out = df.copy()
    out["month"] = out["date"].dt.month
    out["weekday"] = out["date"].dt.day_name()
    out["is_weekend"] = out["date"].dt.dayofweek >= 5
    return out


def monthly_totals(df):
    return df.groupby(pd.Grouper(key="date", freq="MS"))["incidents"].sum()


def rolling_week(df):
    return df["incidents"].rolling(7).mean()


def busiest_weekday(df):
    return df.groupby(df["date"].dt.day_name())["incidents"].mean().idxmax()


def vs_last_week(df):
    return df["incidents"] - df["incidents"].shift(7)
'''},
    ],
    "review": [
        {"q": "Why convert date text with pd.to_datetime before doing anything else?",
         "a": "As text, dates sort and compare as characters and know nothing about the calendar. As datetimes you get .dt.month, day names, resampling and correct ordering."},
        {"q": "What does a 7-day rolling mean do, and why is it useful?",
         "a": "Each point becomes the average of itself and the 6 days before it. It smooths out daily noise and weekly patterns so the underlying trend shows."},
        {"q": "Why compare a day with the same day LAST WEEK rather than yesterday?",
         "a": "Many series have a weekly pattern (weekends differ). shift(7) compares like with like, so the weekly pattern does not look like a change."},
        {"q": "What does resample('MS') do?",
         "a": "Groups a datetime-indexed series into calendar months (labelled by the month start) so you can sum or average each month."},
    ],
}

LESSON = """
LESSON 42 - Working with time
=============================

Dates arrive as TEXT. Convert them first
----------------------------------------
    df["date"] = pd.to_datetime(df["date"])

As text, "2026-01-03" is just characters. As a datetime, pandas knows the
calendar. If your dates have an unusual layout, say so: pd.to_datetime(s,
format="%d/%m/%Y"). Never let it guess between 03/04 (3 April) and 03/04 (March 4).

The .dt toolbox
---------------
    df["date"].dt.month          1..12
    df["date"].dt.day_name()     "Saturday"
    df["date"].dt.dayofweek      Monday = 0 ... Sunday = 6
    df["date"].dt.year   .dt.day   .dt.quarter   .dt.to_period("M")

Grouping by calendar periods: resample
--------------------------------------
    df.set_index("date")["incidents"].resample("MS").sum()

"MS" means month start: one row per calendar month, labelled by its first day.
"W" is weeks, "D" days, "QS" quarters. (Old code used "M"; modern pandas
wants "ME" for month END or "MS" for month START.)

Smoothing: rolling windows
--------------------------
Daily numbers jump about. A rolling mean averages each day with the days before it:

    df["incidents"].rolling(7).mean()

The first 6 values are NaN, because there are not yet 7 days to average. That
is correct: do not fill them with zeros. A 7-day window has one more special
property: it contains exactly one of every weekday, so the weekly pattern
cancels out and the real trend shows.

Comparing with the past: shift
------------------------------
    df["incidents"].shift(1)      yesterday's value, on today's row
    df["incidents"].shift(7)      the same weekday, one week ago

    change = df["incidents"] - df["incidents"].shift(7)

Why last week rather than yesterday? Weekends are busier. Comparing Saturday
with Friday shows a "rise" every single week that is not news. Comparing
Saturday with last Saturday is the honest comparison. That habit, compare like
with like, is the core of forecasting in Chapter 13.

YOUR CASE
---------
df has two columns: date (as TEXT, "2026-01-01") and incidents. One row per
day, in date order.

    parse_dates(df)       -> a COPY with date as a real datetime
    add_parts(df)         -> a COPY with month (1..12), weekday ("Saturday") and
                             is_weekend (True for Saturday and Sunday)
    monthly_totals(df)    -> total incidents per calendar month, in order
    rolling_week(df)      -> the 7-day rolling mean (first 6 values NaN)
    busiest_weekday(df)   -> the day name with the highest AVERAGE incidents
    vs_last_week(df)      -> each day minus the same weekday one week earlier

(From monthly_totals on, df already has date as a datetime.)
"""

SOLUTION = '''import pandas as pd


def parse_dates(df):
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"])
    return out


def add_parts(df):
    out = df.copy()
    out["month"] = out["date"].dt.month
    out["weekday"] = out["date"].dt.day_name()
    out["is_weekend"] = out["date"].dt.dayofweek >= 5
    return out


def monthly_totals(df):
    return df.set_index("date")["incidents"].resample("MS").sum()


def rolling_week(df):
    return df["incidents"].rolling(7).mean()


def busiest_weekday(df):
    return df.groupby(df["date"].dt.day_name())["incidents"].mean().idxmax()


def vs_last_week(df):
    return df["incidents"] - df["incidents"].shift(7)
'''


def _days():
    import datetime
    start = datetime.date(2026, 1, 1)
    out = []
    for i in range(42):
        d = start + datetime.timedelta(days=i)
        weekend = d.weekday() >= 5
        incidents = 10 + (6 if d.weekday() == 5 else 4 if d.weekday() == 6 else 0) + (i % 3)
        out.append((d, weekend, incidents))
    return out


def check(m, t):
    import pandas as pd
    nan = float("nan")
    days = _days()
    raw = pd.DataFrame({"date": [d.isoformat() for d, _w, _n in days],
                        "incidents": [n for _d, _w, n in days]})

    parsed = t.has(m, "parse_dates")(raw)
    t.ok("parse_dates must return a DataFrame", isinstance(parsed, pd.DataFrame), "")
    t.ok("parse_dates must turn date into a real datetime",
         pd.api.types.is_datetime64_any_dtype(parsed["date"]), 'pd.to_datetime(out["date"])')
    t.ok("parse_dates must not change the original", raw["date"].iloc[0] == "2026-01-01",
         "Work on df.copy().")

    df = pd.DataFrame({"date": pd.to_datetime([d.isoformat() for d, _w, _n in days]),
                       "incidents": [n for _d, _w, n in days]})

    parts = t.has(m, "add_parts")(df)
    for col in ("month", "weekday", "is_weekend"):
        t.ok(f"add_parts needs a '{col}' column", col in parts.columns, "Use the .dt accessor.")
    t.eq("add_parts month", [int(v) for v in parts["month"].tolist()[29:33]], [1, 1, 2, 2],
         ".dt.month")
    t.eq("add_parts weekday", parts["weekday"].tolist()[:4], ["Thursday", "Friday", "Saturday", "Sunday"],
         ".dt.day_name(). 1 January 2026 is a Thursday.")
    t.eq("add_parts is_weekend", [bool(v) for v in parts["is_weekend"].tolist()],
         [w for _d, w, _n in days], ".dt.dayofweek >= 5 (Monday is 0).")

    monthly = t.has(m, "monthly_totals")(df)
    t.ok("monthly_totals must return a Series", isinstance(monthly, pd.Series), "")
    jan = sum(n for d, _w, n in days if d.month == 1)
    feb = sum(n for d, _w, n in days if d.month == 2)
    t.allclose("monthly_totals", monthly.tolist(), [jan, feb],
               tip='set_index("date")["incidents"].resample("MS").sum()')
    t.eq("monthly_totals labels", [(lab.year, lab.month) for lab in monthly.index], [(2026, 1), (2026, 2)],
         "One entry per calendar month, in order.")

    roll = t.has(m, "rolling_week")(df)
    counts = [n for _d, _w, n in days]
    want = [nan] * 6 + [sum(counts[i - 6:i + 1]) / 7 for i in range(6, 42)]
    t.allclose("rolling_week", roll.tolist(), want,
               tip=".rolling(7).mean(). The first 6 are NaN: there are not 7 days yet. Do not fill them.")

    by_day = {}
    for d, _w, n in days:
        by_day.setdefault(d.strftime("%A"), []).append(n)
    best = max(by_day, key=lambda k: sum(by_day[k]) / len(by_day[k]))
    t.eq("busiest_weekday", t.has(m, "busiest_weekday")(df), best,
         "groupby the day name, take the MEAN (not the sum), then idxmax().")

    diff = t.has(m, "vs_last_week")(df)
    want_diff = [nan] * 7 + [counts[i] - counts[i - 7] for i in range(7, 42)]
    t.allclose("vs_last_week", diff.tolist(), want_diff,
               tip='df["incidents"] - df["incidents"].shift(7). The first week has nothing to compare with.')
