META = {
    "title": "The Messy Spreadsheet",
    "chapter": 9,
    "kind": "case",
    "needs": ["pandas"],
    "concepts": ["data cleaning", "missing data", "str accessor", "to_numeric",
                 "drop_duplicates", "fillna", "Copy-on-Write"],
    "story": (
        "The witness-payments sheet was typed by four different people. Names have stray "
        "spaces and random capitals. Amounts are text: '£1,200', 'n/a', blanks. Someone "
        "pasted the same row twice. Every number you report from this sheet is wrong until "
        "it is cleaned, and real data science jobs spend most of their time right here."
    ),
    "predict": {
        "code": 'import pandas as pd\ns = pd.Series(["5", "", "n/a"])\nprint(s.isna().sum(), pd.to_numeric(s, errors="coerce").isna().sum())',
        "answer": "0 2",
        "explain": (
            "To pandas, an empty string and the text 'n/a' are perfectly good TEXT, so isna() "
            "finds 0 missing values. Only after converting to numbers, with errors='coerce' "
            "turning anything unparseable into NaN, do the 2 holes appear. Missing data "
            "often hides as text until you convert it."
        ),
    },
    "hints": [
        'clean_names: out = df.copy(); out["name"] = out["name"].str.strip().str.title(). '
        'parse_amount: series.str.replace("£", "", regex=False).str.replace(",", "", regex=False), '
        'then pd.to_numeric(..., errors="coerce"). missing_report: df.isna().sum().to_dict().',
        "drop_exact_duplicates: df.drop_duplicates().reset_index(drop=True). fill_amounts: "
        'out["amount"] = out["amount"].fillna(out["amount"].median()). set_value: '
        "out = df.copy(); out.loc[row, col] = value. clean: duplicates first, then names, "
        "then amounts parsed and filled, each step building on the last.",
    ],
    "variants": [
        {"id": "regex", "label": "Strip £ and commas in ONE replace with a regular expression",
         "require": ["regex=True"], "bonus": 10,
         "hint": '.str.replace(r"[£,]", "", regex=True). The square brackets mean "any one of '
                 'these characters". Regular expressions are a superpower for messy text.',
         "example": '''
import pandas as pd


def clean_names(df):
    out = df.copy()
    out["name"] = out["name"].str.strip().str.title()
    return out


def parse_amount(series):
    return pd.to_numeric(series.str.replace(r"[£,]", "", regex=True), errors="coerce")


def missing_report(df):
    return {k: int(v) for k, v in df.isna().sum().items()}


def drop_exact_duplicates(df):
    return df.drop_duplicates().reset_index(drop=True)


def fill_amounts(df):
    out = df.copy()
    out["amount"] = out["amount"].fillna(out["amount"].median())
    return out


def set_value(df, row, col, value):
    out = df.copy()
    out.loc[row, col] = value
    return out


def clean(df):
    out = drop_exact_duplicates(df)
    out = clean_names(out)
    out["amount"] = parse_amount(out["amount"])
    return fill_amounts(out)
'''},
        {"id": "pipe", "label": "Write clean() as ONE chain with .pipe(...)",
         "require": [".pipe("], "bonus": 15,
         "hint": "df.pipe(drop_exact_duplicates).pipe(clean_names)... reads top to bottom like "
                 "a recipe. Use .assign(amount=lambda d: parse_amount(d[\"amount\"])) for the middle step.",
         "example": '''
import pandas as pd


def clean_names(df):
    out = df.copy()
    out["name"] = out["name"].str.strip().str.title()
    return out


def parse_amount(series):
    cleaned = series.str.replace("£", "", regex=False).str.replace(",", "", regex=False)
    return pd.to_numeric(cleaned, errors="coerce")


def missing_report(df):
    return {k: int(v) for k, v in df.isna().sum().items()}


def drop_exact_duplicates(df):
    return df.drop_duplicates().reset_index(drop=True)


def fill_amounts(df):
    out = df.copy()
    out["amount"] = out["amount"].fillna(out["amount"].median())
    return out


def set_value(df, row, col, value):
    out = df.copy()
    out.loc[row, col] = value
    return out


def clean(df):
    return (df.pipe(drop_exact_duplicates)
              .pipe(clean_names)
              .assign(amount=lambda d: parse_amount(d["amount"]))
              .pipe(fill_amounts))
'''},
    ],
    "review": [
        {"q": "Why does isna() not count '' or 'n/a' as missing?",
         "a": "They are valid text. Missingness hides as text until you convert, e.g. pd.to_numeric(s, errors='coerce') turns them into NaN."},
        {"q": "Why can df['col'][0] = x silently do nothing in modern pandas?",
         "a": "Copy-on-Write: df['col'] behaves as a copy, so you change the copy and throw it away. Use df.loc[0, 'col'] = x in one step."},
        {"q": "When filling missing numbers, why is the median often safer than the mean?",
         "a": "One huge value (like £1,200 among £35s) drags the mean; the median stays typical."},
        {"q": "What does errors='coerce' do in pd.to_numeric?",
         "a": "Anything that cannot be turned into a number becomes NaN instead of raising an error."},
    ],
}

LESSON = """
LESSON 39 - Cleaning a messy spreadsheet
========================================

Most of a data scientist's week is not modelling. It is this. Get good at it
and everything downstream gets easier.

Text columns: the .str toolbox
------------------------------
    df["name"].str.strip()          " Rao "  -> "Rao"
    df["name"].str.lower()          "MIA"    -> "mia"
    df["name"].str.title()          "mia"    -> "Mia"
    df["name"].str.replace("£", "", regex=False)
    df["name"].str.contains("ra")   True/False per row

Every method applies to the WHOLE column, and missing values simply stay missing.

Missing data hides as text
--------------------------
    s = pd.Series(["£1,200", "35", "n/a", ""])
    s.isna().sum()       ->  0     to pandas these are all valid TEXT

Turn it into numbers and the holes appear:

    cleaned = s.str.replace("£", "", regex=False).str.replace(",", "", regex=False)
    pd.to_numeric(cleaned, errors="coerce")      ->  1200.0, 35.0, NaN, NaN

errors="coerce" means: anything that will not convert becomes NaN instead of
crashing. NOW you can count the gaps honestly with .isna().sum().

Duplicates
----------
    df.duplicated()          True for every row that repeats an earlier one exactly
    df.drop_duplicates()     keeps the first copy of each

Removing rows leaves gaps in the index. .reset_index(drop=True) renumbers 0, 1, 2...

Filling the holes
-----------------
    df["amount"].fillna(df["amount"].median())

Why the median? Amounts like 1200, 35 and 0 have a mean of 411 but a median of
35. One big value should not invent the typical payment. And notice that 0 is a
REAL amount: a witness who was paid nothing. Only NaN is missing.

The pandas 3 trap: Copy-on-Write
--------------------------------
    df["district"][1] = "west"            # looks right. Does NOTHING. Only a warning.
    df.loc[1, "district"] = "west"        # correct: one step, row and column together

df["district"] behaves as a COPY, so the first line edits a copy and throws it
away. This exact bug wastes hours. Always set values with .loc[row, col] = value.

And as always: do not edit the caller's DataFrame. out = df.copy(), change out,
return out.

YOUR CASE
---------
The sheet has columns name, amount (as messy TEXT), and district.

    clean_names(df)            -> names stripped of spaces and in Title Case
    parse_amount(series)       -> the amounts as numbers: remove "£" and ",";
                                  anything unreadable becomes NaN
    missing_report(df)         -> {column: number of missing values}
    drop_exact_duplicates(df)  -> exact duplicate rows removed, index renumbered 0, 1, 2...
    fill_amounts(df)           -> missing numeric amounts filled with the MEDIAN (0 stays 0)
    set_value(df, row, col, v) -> a COPY with that one cell changed
    clean(df)                  -> all of it: drop duplicates, clean names, parse
                                  amounts, fill amounts
"""

SOLUTION = '''import pandas as pd


def clean_names(df):
    out = df.copy()
    out["name"] = out["name"].str.strip().str.title()
    return out


def parse_amount(series):
    cleaned = series.str.replace("£", "", regex=False).str.replace(",", "", regex=False)
    return pd.to_numeric(cleaned, errors="coerce")


def missing_report(df):
    return {k: int(v) for k, v in df.isna().sum().items()}


def drop_exact_duplicates(df):
    return df.drop_duplicates().reset_index(drop=True)


def fill_amounts(df):
    out = df.copy()
    out["amount"] = out["amount"].fillna(out["amount"].median())
    return out


def set_value(df, row, col, value):
    out = df.copy()
    out.loc[row, col] = value
    return out


def clean(df):
    out = drop_exact_duplicates(df)
    out = clean_names(out)
    out["amount"] = parse_amount(out["amount"])
    return fill_amounts(out)
'''


def raw():
    import pandas as pd
    return pd.DataFrame({
        "name": [" Rao ", "MIA", "kim", "kim", "lee ", None],
        "amount": ["£1,200", "35", "n/a", "n/a", "0", ""],
        "district": ["north", "south", "east", "east", "north", "south"],
    })


def check(m, t):
    import warnings
    import numpy as np
    import pandas as pd
    nan = float("nan")
    warnings.simplefilter("ignore")      # a chained-assignment attempt warns; the test explains it

    df = raw()
    names = t.has(m, "clean_names")(df)
    t.ok("clean_names must return a DataFrame", isinstance(names, pd.DataFrame), "Return the cleaned copy.")
    got = [None if (isinstance(v, float) and v != v) else v for v in names["name"].tolist()]
    t.eq("clean_names", got, ["Rao", "Mia", "Kim", "Kim", "Lee", None],
         ".str.strip() then .str.title(). A missing name stays missing.")
    t.frame("clean_names must not change the original", df, raw())

    parsed = t.has(m, "parse_amount")(raw()["amount"])
    t.ok("parse_amount must return a Series", isinstance(parsed, pd.Series), "Return the converted column.")
    t.allclose("parse_amount", parsed.tolist(), [1200.0, 35.0, nan, nan, 0.0, nan],
               tip='Remove "£" and ",", then pd.to_numeric(..., errors="coerce").')
    t.allclose("parse_amount with a real None", m.parse_amount(pd.Series(["£5", None])).tolist(),
               [5.0, nan], tip="A missing value stays NaN.")

    t.eq("missing_report on the raw sheet", t.has(m, "missing_report")(raw()),
         {"name": 1, "amount": 0, "district": 0},
         "df.isna().sum(). Note amount shows 0: '' and 'n/a' are TEXT until you convert them.")

    dd = t.has(m, "drop_exact_duplicates")(raw())
    t.eq("drop_exact_duplicates count", len(dd), 5, "Rows 2 and 3 are identical: keep one.")
    t.eq("drop_exact_duplicates index", dd.index.tolist(), [0, 1, 2, 3, 4],
         "Renumber with .reset_index(drop=True).")

    numeric = raw().assign(amount=[1200.0, 35.0, nan, nan, 0.0, nan])
    filled = t.has(m, "fill_amounts")(numeric)
    t.allclose("fill_amounts", filled["amount"].tolist(), [1200.0, 35.0, 35.0, 35.0, 0.0, 35.0],
               tip="Fill with the MEDIAN of 1200, 35 and 0, which is 35. The 0 is real: keep it.")
    t.ok("fill_amounts must not change the original", int(numeric["amount"].isna().sum()) == 3,
         "Work on a copy.")

    original = raw()
    changed = t.has(m, "set_value")(original, 1, "district", "west")
    t.eq("set_value", changed.loc[1, "district"], "west",
         'Use out.loc[row, col] = value. out[col][row] = value silently does NOTHING in '
         "pandas 3 (Copy-on-Write).")
    t.eq("set_value must not change the original", original.loc[1, "district"], "south",
         "Change a copy, not the caller's DataFrame.")

    result = t.has(m, "clean")(raw())
    expected = pd.DataFrame({
        "name": ["Rao", "Mia", "Kim", "Lee", np.nan],
        "amount": [1200.0, 35.0, 35.0, 0.0, 35.0],
        "district": ["north", "south", "east", "north", "south"],
    })
    t.frame("clean", result.reset_index(drop=True) if isinstance(result, pd.DataFrame) else result,
            expected, tip="Order: drop duplicates, clean names, parse amounts, fill with the median.")
