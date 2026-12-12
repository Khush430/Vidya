META = {
    "title": "BOSS CASE: The Case File Analyser",
    "chapter": 3,
    "kind": "boss",
    "concepts": ["data pipeline", "parsing", "type conversion", "group by",
                 "aggregation", "edge cases", "function composition"],
    "story": (
        "Headquarters sends the raw incident log as plain text lines: a header, some "
        "records, and the odd blank line where someone pressed Enter twice. They want "
        "a summary on the Commissioner's desk by morning: incident counts, losses by "
        "district, the solve rate, and which district is bleeding the most money. No "
        "libraries. Just you and the functions you have learned to write."
    ),
    "predict": {
        "code": 'line = "3,theft,north,80.5,yes"\nparts = line.split(",")\nprint(parts[3] + parts[3])',
        "answer": "80.580.5",
        "explain": (
            "split always gives you TEXT. parts[3] is the string \"80.5\", not the "
            "number, so + glues two strings together. Every value from a file starts "
            "life as text and must be converted: float(parts[3]) + float(parts[3]) "
            "would give 161.0. Type conversion is the first job of every data pipeline."
        ),
    },
    "hints": [
        "parse_record: parts = [p.strip() for p in line.split(\",\")], then build the dict "
        "with int(parts[0]), float(parts[3]), and parts[4].lower() == \"yes\" for the bool. "
        "load_all: skip the first line (the header) and any line that is blank after strip().",
        "total_by is the tally pattern, but adding a value instead of 1: "
        "totals[key] = totals.get(key, 0) + r[value_field]. report() should just CALL "
        "your other functions. Do not repeat their logic. Guard solve_rate against an "
        "empty list.",
    ],
    "variants": [
        {"id": "defaultdict", "label": "Do the grouping with collections.defaultdict",
         "require": ["defaultdict"], "forbid": ["Counter"], "bonus": 20,
         "hint": "totals = defaultdict(float) creates a missing key as 0.0 on first use, "
                 "so totals[key] += value just works. Return dict(totals).",
         "example": '''
from collections import defaultdict


def parse_record(line):
    parts = [p.strip() for p in line.split(",")]
    return {
        "id": int(parts[0]),
        "type": parts[1],
        "district": parts[2],
        "value": float(parts[3]),
        "solved": parts[4].lower() == "yes",
    }


def load_all(lines):
    return [parse_record(line) for line in lines[1:] if line.strip()]


def count_by(records, field):
    counts = defaultdict(int)
    for r in records:
        counts[r[field]] += 1
    return dict(counts)


def total_by(records, group_field, value_field):
    totals = defaultdict(float)
    for r in records:
        totals[r[group_field]] += r[value_field]
    return dict(totals)


def solve_rate(records):
    if not records:
        return 0.0
    solved = sum(1 for r in records if r["solved"])
    return round(100 * solved / len(records), 1)


def report(lines):
    records = load_all(lines)
    by_district = total_by(records, "district", "value")
    worst = max(by_district, key=by_district.get) if by_district else None
    return {
        "incidents": len(records),
        "by_type": count_by(records, "type"),
        "value_by_district": by_district,
        "solve_rate": solve_rate(records),
        "worst_district": worst,
    }
'''},
        {"id": "counter", "label": "Count with collections.Counter",
         "require": ["Counter"], "forbid": ["defaultdict"], "bonus": 15,
         "hint": "dict(Counter(r[field] for r in records)) counts in one expression.",
         "example": '''
from collections import Counter


def parse_record(line):
    parts = [p.strip() for p in line.split(",")]
    return {
        "id": int(parts[0]),
        "type": parts[1],
        "district": parts[2],
        "value": float(parts[3]),
        "solved": parts[4].lower() == "yes",
    }


def load_all(lines):
    return [parse_record(line) for line in lines[1:] if line.strip()]


def count_by(records, field):
    return dict(Counter(r[field] for r in records))


def total_by(records, group_field, value_field):
    totals = {}
    for r in records:
        key = r[group_field]
        totals[key] = totals.get(key, 0) + r[value_field]
    return totals


def solve_rate(records):
    if not records:
        return 0.0
    solved = sum(1 for r in records if r["solved"])
    return round(100 * solved / len(records), 1)


def report(lines):
    records = load_all(lines)
    by_district = total_by(records, "district", "value")
    worst = max(by_district, key=by_district.get) if by_district else None
    return {
        "incidents": len(records),
        "by_type": count_by(records, "type"),
        "value_by_district": by_district,
        "solve_rate": solve_rate(records),
        "worst_district": worst,
    }
'''},
    ],
    "review": [
        {"q": "Why must you convert values after splitting a line of text?",
         "a": "split always returns strings. \"80\" + \"80\" is \"8080\". Convert with int(), float() or a comparison for booleans."},
        {"q": "What are the four stages of almost every data pipeline?",
         "a": "Load the raw data, parse/clean it into proper types, aggregate it (count, sum, group), then report."},
        {"q": "Why should report() call your other functions instead of redoing their work?",
         "a": "One piece of logic, one place. Duplicated logic drifts apart, and then the numbers disagree."},
        {"q": "What is the 'group by sum' pattern in plain Python?",
         "a": "totals[key] = totals.get(key, 0) + value, inside a loop over the records."},
    ],
}

LESSON = """
BOSS CASE - The Case File Analyser
==================================

This is a real data pipeline, the same shape as professional work, just
without libraries. Almost every data job is these four stages:

    LOAD  ->  PARSE / CLEAN  ->  AGGREGATE  ->  REPORT

The raw data
------------
    id,type,district,value,solved          <- header: not a record
    1,theft,north,120.0,yes
    2,fraud,south,900.5,no
                                           <- blank line: skip it
    3,theft,south,80.0,yes

Stage 1 - PARSE one line into a proper record
---------------------------------------------
Everything that comes out of a file is TEXT. "120.0" is not a number until you
make it one.

    parts = [p.strip() for p in line.split(",")]    # strip stray spaces
    int(parts[0])                    # "1"     -> 1
    float(parts[3])                  # "120.0" -> 120.0
    parts[4].lower() == "yes"        # "YES"   -> True   (be forgiving with case)

Real files are messy. " 6 , theft , east , 10.0 , YES " should still parse.
That is why you strip and lower.

Stage 2 - LOAD many lines
-------------------------
Skip the header (the first line) and skip blank lines. A comprehension with a
filter does both:

    [parse_record(line) for line in lines[1:] if line.strip()]

Stage 3 - AGGREGATE
-------------------
count_by is the tally pattern from Case 7. total_by is the same pattern,
except you add a VALUE instead of 1:

    totals[key] = totals.get(key, 0) + r[value_field]

That single line is a GROUP BY ... SUM. In pandas it becomes
df.groupby("district")["value"].sum(), and in SQL
SELECT district, SUM(value) ... GROUP BY district. Same idea, three languages.

Edge cases are not optional
---------------------------
What is the solve rate of zero records? Not a crash. Decide (0.0) and handle
it. A pipeline that dies on an empty day wakes someone up at 3am.

Stage 4 - REPORT by COMPOSING
-----------------------------
report() should be short. It calls your other functions and assembles their
answers. It must NOT copy-paste their logic. If the counting rule ever changes,
it changes in exactly one place. This is called composition, and it is the
whole point of writing small functions.

YOUR CASE
---------
    parse_record(line)                 -> one dict: id (int), type, district,
                                          value (float), solved (bool)
    load_all(lines)                    -> list of records, skipping the header
                                          and blank lines
    count_by(records, field)           -> {value_of_field: count}
    total_by(records, group, value)    -> {group: sum of value}
    solve_rate(records)                -> % solved, rounded to 1 dp (0.0 if empty)
    report(lines)                      -> {"incidents", "by_type",
                                           "value_by_district", "solve_rate",
                                           "worst_district"}

worst_district is the district with the highest total value.
"""

SOLUTION = '''def parse_record(line):
    parts = [p.strip() for p in line.split(",")]
    return {
        "id": int(parts[0]),
        "type": parts[1],
        "district": parts[2],
        "value": float(parts[3]),
        "solved": parts[4].lower() == "yes",
    }


def load_all(lines):
    return [parse_record(line) for line in lines[1:] if line.strip()]


def count_by(records, field):
    counts = {}
    for r in records:
        counts[r[field]] = counts.get(r[field], 0) + 1
    return counts


def total_by(records, group_field, value_field):
    totals = {}
    for r in records:
        key = r[group_field]
        totals[key] = totals.get(key, 0) + r[value_field]
    return totals


def solve_rate(records):
    if not records:
        return 0.0
    solved = sum(1 for r in records if r["solved"])
    return round(100 * solved / len(records), 1)


def report(lines):
    records = load_all(lines)
    by_district = total_by(records, "district", "value")
    worst = max(by_district, key=by_district.get) if by_district else None
    return {
        "incidents": len(records),
        "by_type": count_by(records, "type"),
        "value_by_district": by_district,
        "solve_rate": solve_rate(records),
        "worst_district": worst,
    }
'''

LINES = [
    "id,type,district,value,solved",
    "1,theft,north,120.0,yes",
    "2,fraud,south,900.5,no",
    "",
    "3,theft,south,80.0,yes",
    "4,vandalism,north,45.0,no",
    "   ",
    "5,theft,north,60.0,yes",
]


def check(m, t):
    parse = t.has(m, "parse_record")
    load = t.has(m, "load_all")
    count_by = t.has(m, "count_by")
    total_by = t.has(m, "total_by")
    rate = t.has(m, "solve_rate")
    report = t.has(m, "report")

    rec = parse("1,theft,north,120.0,yes")
    t.eq("parse_record", rec,
         {"id": 1, "type": "theft", "district": "north", "value": 120.0, "solved": True},
         "id must be an int, value a float, solved a bool.")
    t.eq("parse_record id type", type(rec["id"]).__name__, "int", 'Convert with int(parts[0]).')
    t.eq("parse_record value type", type(rec["value"]).__name__, "float", "Convert with float(...).")
    t.eq("parse_record solved 'no'", parse("2,fraud,south,900.5,no")["solved"], False,
         '"no" must become False.')
    messy = parse(" 6 , theft , east , 10.0 , YES ")
    t.eq("parse_record on a messy line", messy,
         {"id": 6, "type": "theft", "district": "east", "value": 10.0, "solved": True},
         "Strip spaces from every part and compare solved case-insensitively.")

    records = load(LINES)
    t.eq("load_all count", len(records), 5,
         "Skip the header line and any line that is blank (even if it has spaces).")
    t.eq("load_all first id", records[0]["id"], 1, "The header must not be parsed.")
    t.eq("load_all on header only", load(["id,type,district,value,solved"]), [],
         "A file with only a header has no records.")

    t.eq("count_by type", count_by(records, "type"),
         {"theft": 3, "fraud": 1, "vandalism": 1}, "The tally pattern, by field.")
    t.eq("count_by on empty", count_by([], "type"), {}, "No records, no counts.")

    t.eq("total_by district", total_by(records, "district", "value"),
         {"north": 225.0, "south": 980.5},
         "Add r[value_field] per group: totals.get(key, 0) + value.")

    t.eq("solve_rate", rate(records), 60.0, "3 solved out of 5 is 60.0.")
    t.eq("solve_rate on empty", rate([]), 0.0,
         "Zero records must not crash: return 0.0.")

    r = report(LINES)
    t.eq("report incidents", r.get("incidents"), 5, "Count of records.")
    t.eq("report by_type", r.get("by_type"), {"theft": 3, "fraud": 1, "vandalism": 1},
         "Use count_by.")
    t.eq("report value_by_district", r.get("value_by_district"),
         {"north": 225.0, "south": 980.5}, "Use total_by.")
    t.eq("report solve_rate", r.get("solve_rate"), 60.0, "Use solve_rate.")
    t.eq("report worst_district", r.get("worst_district"), "south",
         "The district with the highest total value.")
    t.eq("report keys", sorted(r.keys()),
         ["by_type", "incidents", "solve_rate", "value_by_district", "worst_district"],
         "Exactly these five keys.")
