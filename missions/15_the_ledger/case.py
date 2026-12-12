import os
import tempfile
from pathlib import Path

META = {
    "title": "The Ledger",
    "chapter": 4,
    "kind": "case",
    "concepts": ["files", "open", "with", "read", "write", "append", "file modes"],
    "story": (
        "Rao kept a handwritten ledger. Now it has to live in a file on disk, where "
        "it survives the program closing. You need to write it, read it back, count "
        "it, add new entries without wiping the old ones, and search it."
    ),
    "predict": {
        "code": 'with open("log.txt", "w") as f:\n    f.write("one")\nwith open("log.txt", "w") as f:\n    f.write("two")\nprint(open("log.txt").read())',
        "answer": "two",
        "explain": (
            'Mode "w" means WRITE FROM SCRATCH: it empties the file first. So the second '
            'write wipes "one" and only "two" survives. To add to the end of a file '
            'without wiping it, use mode "a" for append. Getting this wrong deletes data.'
        ),
    },
    "hints": [
        'with open(path, "w") as f: then f.write(line + "\\n") for each line. To read, '
        'with open(path) as f: f.read().splitlines() gives the lines with no "\\n" on the end.',
        'append_entry uses mode "a", which also creates the file if it does not exist. '
        "find_lines: enumerate(read_lines(path), start=1), and compare word.lower() in line.lower().",
    ],
    "variants": [
        {"id": "pathlib", "label": "Use pathlib.Path instead of open()",
         "require": ["Path"], "forbid": ["open("], "bonus": 15,
         "hint": "Path(path).read_text() and Path(path).write_text(text) do the open and "
                 "close for you. Appending means read, add, write back.",
         "example": '''
from pathlib import Path


def write_lines(path, lines):
    Path(path).write_text("".join(line + "\\n" for line in lines))


def read_lines(path):
    return Path(path).read_text().splitlines()


def count_words(path):
    return len(Path(path).read_text().split())


def append_entry(path, entry):
    p = Path(path)
    existing = p.read_text() if p.exists() else ""
    p.write_text(existing + entry + "\\n")


def find_lines(path, word):
    out = []
    for n, line in enumerate(read_lines(path), start=1):
        if word.lower() in line.lower():
            out.append((n, line))
    return out
'''},
        {"id": "no_with", "label": "Open and close files by hand with try/finally, no `with`",
         "require": ["finally", ".close()"], "forbid": ["with "], "bonus": 15,
         "hint": "f = open(...), then try: ...use f... finally: f.close(). Doing this once "
                 "shows you exactly what `with` does for you automatically.",
         "example": '''
def write_lines(path, lines):
    f = open(path, "w")
    try:
        for line in lines:
            f.write(line + "\\n")
    finally:
        f.close()


def read_lines(path):
    f = open(path)
    try:
        return f.read().splitlines()
    finally:
        f.close()


def count_words(path):
    return len(" ".join(read_lines(path)).split())


def append_entry(path, entry):
    f = open(path, "a")
    try:
        f.write(entry + "\\n")
    finally:
        f.close()


def find_lines(path, word):
    out = []
    for n, line in enumerate(read_lines(path), start=1):
        if word.lower() in line.lower():
            out.append((n, line))
    return out
'''},
    ],
    "review": [
        {"q": 'What is the difference between file modes "w", "a" and "r"?',
         "a": '"r" reads (the default). "w" writes from scratch and EMPTIES the file first. "a" adds to the end and keeps what was there.'},
        {"q": "Why use `with open(...) as f:` instead of f = open(...)?",
         "a": "with closes the file automatically when the block ends, even if an error happens inside it."},
        {"q": "What does f.read().splitlines() give you that f.readlines() does not?",
         "a": "The lines without the trailing newline characters."},
    ],
}

LESSON = """
LESSON 15 - Files: memory that survives
=======================================

Everything so far vanished the moment your program ended. A file is how data
outlives the program. Real life: a notebook versus a thought.

Opening a file
--------------
    with open("ledger.txt") as f:
        text = f.read()

`with` is the safe way. When the indented block ends, the file is closed
automatically, even if your code crashes halfway. Leaving files open is how you
get corrupted or locked files.

The modes (get this right or you will delete data)
--------------------------------------------------
    open(path)         "r"  read. The default. File must exist.
    open(path, "w")    "w"  write FROM SCRATCH. Empties the file first!
    open(path, "a")    "a"  append. Adds to the end. Creates it if missing.

The single most destructive beginner mistake is opening with "w" when you meant
"a". It silently wipes everything that was there.

Writing
-------
    with open(path, "w") as f:
        f.write("first line\\n")      # YOU must add the newline
        f.write("second line\\n")

write() does not add a line break for you. "\\n" is the newline character.

Reading
-------
    f.read()                  the whole file as one string
    f.read().splitlines()     a list of lines, newlines removed   (usually what you want)
    for line in f:            one line at a time, each still ending in "\\n"

The last one matters for huge files: a 10 GB log does not fit in memory, but
you can walk it one line at a time.

Paths
-----
A path is just text naming where a file lives: "ledger.txt" (here), or
"/Users/you/data/ledger.txt" (absolute). The pathlib module treats paths as
objects:

    from pathlib import Path
    Path("ledger.txt").read_text()
    Path("ledger.txt").exists()

YOUR CASE
---------
    write_lines(path, lines)  -> write each line followed by "\\n" (overwrite the file)
    read_lines(path)          -> the lines, with no "\\n" on the end
    count_words(path)         -> total number of words in the file
    append_entry(path, entry) -> add one line to the END. The file may not exist yet.
    find_lines(path, word)    -> [(line_number, line), ...] for lines containing
                                 word, ignoring case, numbered from 1
"""

SOLUTION = '''def write_lines(path, lines):
    with open(path, "w") as f:
        for line in lines:
            f.write(line + "\\n")


def read_lines(path):
    with open(path) as f:
        return f.read().splitlines()


def count_words(path):
    with open(path) as f:
        return len(f.read().split())


def append_entry(path, entry):
    with open(path, "a") as f:
        f.write(entry + "\\n")


def find_lines(path, word):
    out = []
    for n, line in enumerate(read_lines(path), start=1):
        if word.lower() in line.lower():
            out.append((n, line))
    return out
'''


def check(m, t):
    write = t.has(m, "write_lines")
    read = t.has(m, "read_lines")
    count = t.has(m, "count_words")
    append = t.has(m, "append_entry")
    find = t.has(m, "find_lines")

    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "ledger.txt")
        write(p, ["Rao paid 20", "Mia owes 5", "Kim paid 12"])
        t.ok("write_lines should create the file", os.path.exists(p), 'Use open(path, "w").')
        t.eq("write_lines file contents", Path(p).read_text(),
             "Rao paid 20\nMia owes 5\nKim paid 12\n",
             'Write each line followed by "\\n".')

        t.eq("read_lines", read(p), ["Rao paid 20", "Mia owes 5", "Kim paid 12"],
             "Return the lines with no newline characters: .splitlines()")
        t.eq("count_words", count(p), 9, "Split the whole text on whitespace and count.")

        append(p, "Lee paid 7")
        t.eq("append_entry keeps the old lines", read(p),
             ["Rao paid 20", "Mia owes 5", "Kim paid 12", "Lee paid 7"],
             'Use mode "a". Mode "w" would wipe the ledger.')

        fresh = os.path.join(d, "new.txt")
        append(fresh, "first entry")
        t.eq("append_entry creates a missing file", read(fresh), ["first entry"],
             'Mode "a" creates the file if it does not exist yet.')

        t.eq("find_lines", find(p, "PAID"),
             [(1, "Rao paid 20"), (3, "Kim paid 12"), (4, "Lee paid 7")],
             "Ignore case, number lines from 1, return (number, line) tuples.")
        t.eq("find_lines no match", find(p, "zzz"), [], "No matches, empty list.")

        raw = os.path.join(d, "raw.txt")
        Path(raw).write_text("x\ny")
        t.eq("read_lines when the last line has no newline", read(raw), ["x", "y"],
             "splitlines() handles a missing final newline.")

        write(p, ["only"])
        t.eq("write_lines must overwrite, not append", read(p), ["only"],
             'write_lines uses mode "w", which starts the file fresh.')
