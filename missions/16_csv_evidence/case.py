import csv
import os
import tempfile
from pathlib import Path

META = {
    "title": "The CSV Evidence",
    "chapter": 4,
    "kind": "case",
    "concepts": ["csv", "DictReader", "csv.writer", "quoted fields", "columns", "first real dataset"],
    "story": (
        "The witness statements arrive as a spreadsheet export: a CSV file. It looks "
        "simple, just values separated by commas. Then you notice one witness wrote "
        "'seen at 9pm, near the door'. That comma inside the note will break any "
        "detective who thinks a CSV is just text.split(',')."
    ),
    "predict": {
        "code": 'line = \'rao,"near the door, at 9pm",5\'\nprint(len(line.split(",")))',
        "answer": "4",
        "explain": (
            "split(',') does not understand quotes. It cuts at EVERY comma, including the "
            "one inside the quoted note, so you get 4 pieces instead of the 3 real fields. "
            "That is exactly why the csv module exists: it knows that a comma inside "
            "quotes is part of the value."
        ),
    },
    "hints": [
        'with open(path, newline="") as f: return list(csv.DictReader(f)) gives a list of '
        "dicts keyed by the header row. Every value comes back as TEXT, including numbers.",
        "numeric_column: float(r[name]) for each row, but skip rows where the value is blank "
        "after .strip(). write_summary: csv.writer(f), writerow([\"key\", \"value\"]), then "
        "one writerow per key in sorted order.",
    ],
    "variants": [
        {"id": "plain_reader", "label": "Read with csv.reader and build the dicts yourself with zip",
         "require": ["csv.reader("], "forbid": ["DictReader"], "bonus": 15,
         "hint": "reader = csv.reader(f); header = next(reader); then "
                 "dict(zip(header, row)) for each remaining row. Now you know what "
                 "DictReader does inside.",
         "example": '''
import csv


def read_rows(path):
    with open(path, newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        return [dict(zip(header, row)) for row in reader]


def column(rows, name):
    return [r[name] for r in rows]


def numeric_column(rows, name):
    return [float(r[name]) for r in rows if r[name].strip() != ""]


def filter_rows(rows, name, value):
    return [r for r in rows if r[name] == value]


def write_summary(path, summary):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "value"])
        for k in sorted(summary):
            w.writerow([k, summary[k]])
'''},
        {"id": "dictwriter", "label": "Write the summary with csv.DictWriter",
         "require": ["DictWriter"], "bonus": 10,
         "hint": 'csv.DictWriter(f, fieldnames=["key", "value"]), then .writeheader() and '
                 '.writerow({"key": k, "value": v}).',
         "example": '''
import csv


def read_rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def column(rows, name):
    return [r[name] for r in rows]


def numeric_column(rows, name):
    return [float(r[name]) for r in rows if r[name].strip() != ""]


def filter_rows(rows, name, value):
    return [r for r in rows if r[name] == value]


def write_summary(path, summary):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["key", "value"])
        w.writeheader()
        for k in sorted(summary):
            w.writerow({"key": k, "value": summary[k]})
'''},
    ],
    "review": [
        {"q": "Why not just use line.split(',') to read a CSV?",
         "a": "A field can contain a comma inside quotes, like \"near the door, 9pm\". split breaks it; the csv module handles quoting correctly."},
        {"q": "What type is every value that csv.DictReader gives you?",
         "a": "Text (str), even the numbers. You must convert with int() or float()."},
        {"q": "Why pass newline='' when opening a file for the csv module?",
         "a": "The csv module handles line endings itself. Without it you can get blank lines or broken rows, especially on Windows."},
    ],
}

LESSON = """
LESSON 16 - CSV: your first real dataset
========================================

CSV means comma-separated values. It is the most common data format on earth:
every spreadsheet and database can export it.

    name,district,amount
    rao,north,120.5
    mia,south,

Row 1 is the HEADER: the column names. Every other row is a record.

The trap: commas inside values
------------------------------
    rao,"seen at 9pm, near the door",5

That note contains a comma. The quotes say "this is all one value". But
text.split(",") does not understand quotes and cuts it into the wrong pieces.
A double quote INSIDE a quoted value is written twice, so  ""hi""  means "hi".

Never parse CSV by hand. Use the csv module. It ships with Python.

Reading: csv.DictReader
-----------------------
    import csv
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))

    rows[0]  ->  {"name": "rao", "district": "north", "amount": "120.5"}

Each row becomes a dict keyed by the header. Pass newline="": the csv module
manages line endings itself.

EVERYTHING COMES BACK AS TEXT. "120.5" is a string. A blank cell is "".
Converting and cleaning is your job:

    [float(r["amount"]) for r in rows if r["amount"].strip() != ""]

Writing: csv.writer
-------------------
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "value"])        # the header
        w.writerow(["total", 200.5])        # a record

The writer adds quotes automatically when a value needs them.

Thinking in columns
-------------------
A list of row-dicts is a TABLE. Pulling one field out of every row is a COLUMN:

    [r["name"] for r in rows]

Rows and columns, filtering rows, extracting columns, converting types: that
is the mental model of pandas, which in Chapter 9 does all of this in one line
each. You are building the intuition for what it is doing underneath.

YOUR CASE
---------
    read_rows(path)               -> list of dicts, one per record
    column(rows, name)            -> every value in that column, as text
    numeric_column(rows, name)    -> that column as floats, skipping blank cells
    filter_rows(rows, name, value)-> only the rows where row[name] == value
    write_summary(path, summary)  -> write a CSV with header key,value and one
                                     row per item in the dict, sorted by key
"""

SOLUTION = '''import csv


def read_rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def column(rows, name):
    return [r[name] for r in rows]


def numeric_column(rows, name):
    return [float(r[name]) for r in rows if r[name].strip() != ""]


def filter_rows(rows, name, value):
    return [r for r in rows if r[name] == value]


def write_summary(path, summary):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "value"])
        for k in sorted(summary):
            w.writerow([k, summary[k]])
'''

CSV_TEXT = (
    "name,district,amount,note\n"
    'rao,north,120.5,"seen at 9pm, near the door"\n'
    "mia,south,,no amount recorded\n"
    'kim,north,80,"said ""hello"" twice"\n'
)


def check(m, t):
    read = t.has(m, "read_rows")
    column = t.has(m, "column")
    numeric = t.has(m, "numeric_column")
    filt = t.has(m, "filter_rows")
    write = t.has(m, "write_summary")

    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "witnesses.csv")
        Path(src).write_text(CSV_TEXT)

        rows = read(src)
        t.ok("read_rows should return a list", isinstance(rows, list),
             "Wrap the reader in list(...).")
        t.eq("read_rows count", len(rows), 3, "Three records: the header is not a record.")
        t.eq("read_rows first row", dict(rows[0]),
             {"name": "rao", "district": "north", "amount": "120.5",
              "note": "seen at 9pm, near the door"},
             "Each row is a dict keyed by the header.")
        t.eq("the quoted comma must survive", rows[0]["note"], "seen at 9pm, near the door",
             "Use the csv module. Splitting on commas breaks quoted fields.")
        t.eq("escaped quotes must survive", rows[2]["note"], 'said "hello" twice',
             "The csv module turns doubled quotes back into one.")

        t.eq("column", column(rows, "name"), ["rao", "mia", "kim"], "One value per row.")
        t.eq("numeric_column", numeric(rows, "amount"), [120.5, 80.0],
             "Convert with float(), and skip the blank cell.")
        north = filt(rows, "district", "north")
        t.eq("filter_rows", [r["name"] for r in north], ["rao", "kim"],
             "Keep rows where row[name] == value.")
        t.eq("filter_rows no match", filt(rows, "district", "east"), [], "Nobody from the east.")

        out = os.path.join(d, "summary.csv")
        write(out, {"total": 200.5, "count": 2})
        with open(out, newline="") as f:
            got = list(csv.reader(f))
        t.eq("write_summary", got, [["key", "value"], ["count", "2"], ["total", "200.5"]],
             "Header row key,value first, then one row per key, sorted by key.")
