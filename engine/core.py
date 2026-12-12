"""Vidya engine: missions, progress, checking and scoring.

Standard library only. No installs, no internet, no API keys, no cost.

A mission lives in missions/<id>/ and needs exactly two files:
    case.py     META dict, LESSON text, SOLUTION text, and check(m, t)
    mission.py  the starter file YOU edit
Extra files in the folder are allowed (used by the multi-file missions).

Everything that changes game state goes through submit(), predict(), hint()
and review_answer(), so the CLI and the web API can never disagree.
"""
from __future__ import annotations

import datetime
import difflib
import importlib.util
import json
import os
import re
import sys
import traceback
from pathlib import Path

from . import achievements, review

# Charts are drawn off-screen, so tests can inspect them and no window pops up.
os.environ.setdefault("MPLBACKEND", "Agg")

ROOT = Path(__file__).resolve().parent.parent
MISSIONS_DIR = ROOT / "missions"
NOTES_DIR = ROOT / "notes"
SYLLABUS_FILE = ROOT / "curriculum" / "syllabus.json"
GLOSSARY_FILE = ROOT / "curriculum" / "glossary.json"
PROGRESS_FILE = ROOT / "progress.json"

# import name -> pip package name, for friendly install messages
PIP_NAMES = {"sklearn": "scikit-learn"}
SETUP_HINT = ("One-time setup, from the Vidya folder:\n"
              "    python3 -m venv .venv\n"
              "    .venv/bin/python -m pip install -r requirements.txt\n"
              "After that, python3 play.py uses it automatically.")

# Spread across the full 69-case game. Solving every case once is worth about
# 1,750 XP; the top ranks need the alternative methods, predicts and reviews too.
RANKS = [
    (0, "Rookie"),
    (150, "Cadet"),
    (400, "Analyst"),
    (800, "Investigator"),
    (1300, "Detective"),
    (2000, "Senior Detective"),
    (2800, "Inspector"),
    (3600, "Chief Inspector"),
]
BASE_XP = 20          # for solving a case
PREDICT_XP = 5        # for a correct prediction
PREDICT_TRIES = 3
HINT_COST = 5         # XP lost per hint
MIN_XP = 5            # you always get something


# ======================================================================
# Mission loading
# ======================================================================

_import_counter = 0


def _import_file(path: Path, name: str | None = None):
    """Import a .py file as a throwaway module."""
    global _import_counter
    _import_counter += 1
    name = name or f"_vidya_{_import_counter}"
    spec = importlib.util.spec_from_file_location(name, str(path))
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.modules.pop(name, None)
    return mod


class Mission:
    """One case. Thin wrapper over the mission folder."""

    def __init__(self, path: Path, n: int):
        self.dir = path
        self.id = path.name
        self.n = n
        mod = _import_file(path / "case.py", f"_vidya_case_{path.name}")
        self.meta = dict(getattr(mod, "META", {}))
        self.lesson = getattr(mod, "LESSON", "").strip("\n")
        self.solution = getattr(mod, "SOLUTION", "").strip("\n")
        # Multi-file cases: solutions for the OTHER files you edit.
        self.solution_files = dict(getattr(mod, "SOLUTION_FILES", {}))
        self._check = getattr(mod, "check")

    # --- convenience accessors -------------------------------------
    @property
    def title(self): return self.meta.get("title", self.id)

    @property
    def chapter(self): return self.meta.get("chapter", 1)

    @property
    def story(self): return self.meta.get("story", "")

    @property
    def concepts(self): return self.meta.get("concepts", [])

    @property
    def predict(self): return self.meta.get("predict")

    @property
    def hints(self): return self.meta.get("hints", [])

    @property
    def variants(self): return self.meta.get("variants", [])

    @property
    def review_items(self): return self.meta.get("review", [])

    @property
    def kind(self): return self.meta.get("kind", "case")  # case | bughunt | boss

    @property
    def mission_file(self): return self.dir / "mission.py"

    @property
    def needs(self):
        """Libraries this case imports, by import name (e.g. 'pandas', 'sklearn')."""
        return list(self.meta.get("needs", []))

    def missing_needs(self):
        return [n for n in self.needs if importlib.util.find_spec(n) is None]

    @property
    def editable(self):
        """Files the student edits. mission.py always comes first."""
        names = ["mission.py"] + [n for n in self.meta.get("files", []) if n != "mission.py"]
        return names

    def full_solution(self):
        """The solution text, including every extra file for multi-file cases."""
        if not self.solution_files:
            return self.solution
        parts = [f"# ======== mission.py ========\n{self.solution}"]
        for name, src in self.solution_files.items():
            parts.append(f"# ======== {name} ========\n{src.strip(chr(10))}")
        return "\n\n".join(parts)

    def summary(self, p):
        """Small dict used by the map / API list views."""
        done = p["done"].get(self.id)
        return {
            "id": self.id, "n": self.n, "title": self.title,
            "chapter": self.chapter, "kind": self.kind,
            "concepts": self.concepts,
            "xp_earned": done["xp"] if done else 0,
            "methods_total": len(self.variants),
            "methods_mastered": len(p["mastery"].get(self.id, [])),
        }


_missions_cache: list[Mission] | None = None
LOAD_ERRORS: dict[str, str] = {}   # folder name -> why its case.py failed to load


def load_missions(refresh: bool = False) -> list[Mission]:
    """All cases, in folder order. A broken case.py is skipped and reported in
    LOAD_ERRORS, so one typo in one case can never take down the whole game."""
    global _missions_cache
    if _missions_cache is not None and not refresh:
        return _missions_cache
    out: list[Mission] = []
    LOAD_ERRORS.clear()
    if MISSIONS_DIR.exists():
        for d in sorted(MISSIONS_DIR.iterdir()):
            if d.is_dir() and (d / "case.py").exists():
                try:
                    out.append(Mission(d, len(out) + 1))
                except Exception as e:
                    where = f" (line {e.lineno})" if isinstance(e, SyntaxError) else ""
                    LOAD_ERRORS[d.name] = f"{type(e).__name__}{where}: {e}"
    _missions_cache = out
    return out


def get_mission(ref, p=None) -> Mission | None:
    """Find a mission by id, number, or the word 'current'."""
    ms = load_missions()
    if ref in (None, "", "current"):
        return current_mission(ms, p or load_progress())
    ref = str(ref)
    for m in ms:
        if m.id == ref or str(m.n) == ref:
            return m
    for m in ms:  # last resort: partial name match
        if ref.lower() in m.id.lower():
            return m
    return None


def current_mission(ms, p) -> Mission | None:
    for m in ms:
        if m.id not in p["done"]:
            return m
    return None


# ======================================================================
# Progress
# ======================================================================

def default_progress():
    return {
        "version": 2,
        "xp": 0,
        "done": {},          # id -> {xp, hints, attempts, solved_at}
        "hints": {},         # id -> count used
        "attempts": {},      # id -> count of check runs
        "predicted": {},     # id -> {correct, tries}
        "mastery": {},       # id -> [variant ids]
        "achievements": {},  # id -> iso timestamp
        "review": {},        # key -> {due, step, right, wrong}
        "notes": [],         # mission ids with notes written
        "briefed": [],       # chapters whose briefing has been shown
        "last_fail": {},     # id -> the last failing test message (for `stuck`)
        "streak": 0,
        "best_streak": 0,
        "last_day": None,
        "days_active": [],
        "started": datetime.datetime.now().isoformat(timespec="seconds"),
    }


def load_progress():
    base = default_progress()
    if PROGRESS_FILE.exists():
        try:
            data = json.loads(PROGRESS_FILE.read_text())
            if isinstance(data.get("predicted"), list):   # migrate v1
                data["predicted"] = {i: {"correct": True, "tries": 1}
                                     for i in data["predicted"]}
            if data.get("done") and isinstance(next(iter(data["done"].values())), int):
                data["done"] = {k: {"xp": v, "hints": 0, "attempts": 1,
                                    "solved_at": None}
                                for k, v in data["done"].items()}
            base.update(data)
        except (ValueError, OSError, StopIteration):
            pass
    return base


def save_progress(p):
    PROGRESS_FILE.write_text(json.dumps(p, indent=2))


def reset_progress():
    save_progress(default_progress())


def rank_for(xp):
    name = RANKS[0][1]
    for need, label in RANKS:
        if xp >= need:
            name = label
    return name


def rank_progress(xp):
    """(rank, next_rank_or_None, xp_into_rank, xp_span_of_rank)."""
    cur, nxt = RANKS[0], None
    for i, row in enumerate(RANKS):
        if xp >= row[0]:
            cur = row
            nxt = RANKS[i + 1] if i + 1 < len(RANKS) else None
    if nxt is None:
        return cur[1], None, 0, 0
    return cur[1], nxt[1], xp - cur[0], nxt[0] - cur[0]


def touch_day(p):
    """Update the streak. Returns True if this is the first activity today."""
    today = datetime.date.today()
    iso = today.isoformat()
    if p["last_day"] == iso:
        return False
    yesterday = (today - datetime.timedelta(days=1)).isoformat()
    p["streak"] = p["streak"] + 1 if p["last_day"] == yesterday else 1
    p["best_streak"] = max(p["best_streak"], p["streak"])
    p["last_day"] = iso
    if iso not in p["days_active"]:
        p["days_active"].append(iso)
    return True


# ======================================================================
# Running the hidden tests
# ======================================================================

class CheckFail(Exception):
    """Raised by a mission's check() when the student's code is wrong."""


def _plain(x):
    """numpy scalars become plain Python, so np.int64(3) counts as 3."""
    if type(x).__module__ == "numpy" and hasattr(x, "item") and getattr(x, "ndim", 1) == 0:
        return x.item()
    return x


def _flatten(x):
    if hasattr(x, "tolist") and not isinstance(x, (str, bytes)):
        x = x.tolist()
    if isinstance(x, (list, tuple)):
        out = []
        for v in x:
            out.extend(_flatten(v))
        return out
    return [x]


def _shape(x):
    if hasattr(x, "tolist") and not isinstance(x, (str, bytes)):
        x = x.tolist()
    if isinstance(x, (list, tuple)):
        return (len(x),) + (_shape(x[0]) if x else ())
    return ()


def _short(err, lines=4):
    text = str(err).strip().splitlines()
    return " ".join(line.strip() for line in text[:lines] if line.strip())


class T:
    """Tiny assertion helper passed to every check(). Messages teach."""

    def eq(self, label, actual, expected, tip=""):
        actual, expected = _plain(actual), _plain(expected)
        if actual is None and expected is not None:
            raise CheckFail(f"{label}: got None, so nothing is there yet. Fill in the value, or if this is a function, `return` the answer. {tip}".strip())
        same_type = type(actual) is type(expected)
        if isinstance(expected, float) and isinstance(actual, (int, float)):
            close = abs(actual - expected) < 1e-9
            if close and not isinstance(actual, bool):
                return
        if actual != expected or not same_type:
            raise CheckFail(f"{label}: got {actual!r}, expected {expected!r}. {tip}".strip())

    def near(self, label, actual, expected, tol=1e-6, tip=""):
        if actual is None:
            raise CheckFail(f"{label}: got None, so nothing is there yet. Fill in the value, or if this is a function, `return` the answer. {tip}".strip())
        try:
            diff = abs(float(actual) - float(expected))
        except (TypeError, ValueError):
            raise CheckFail(f"{label}: got {actual!r}, expected a number near {expected!r}. {tip}".strip())
        if diff > tol:
            raise CheckFail(f"{label}: got {actual!r}, expected about {expected!r}. {tip}".strip())

    def ok(self, label, cond, tip=""):
        if not cond:
            raise CheckFail(f"{label}. {tip}".strip())

    def has(self, mod, name, tip=""):
        if not hasattr(mod, name):
            raise CheckFail(f"'{name}' is missing. {tip or f'Keep the line that defines {name}.'}")
        return getattr(mod, name)

    def raises(self, label, fn, exc, tip=""):
        try:
            fn()
        except exc:
            return
        except Exception as e:
            raise CheckFail(f"{label}: raised {type(e).__name__}, expected {exc.__name__}. {tip}".strip())
        raise CheckFail(f"{label}: nothing was raised, expected {exc.__name__}. {tip}".strip())

    # ---- helpers for numpy / pandas / charts (Chapters 8-14) ----------

    def allclose(self, label, actual, expected, tol=1e-6, tip=""):
        """Element by element near(), for lists, tuples and arrays of any shape."""
        if actual is None:
            raise CheckFail(f"{label}: got None. Did you forget to return? {tip}".strip())
        if _shape(actual) != _shape(expected):
            raise CheckFail(f"{label}: shape {_shape(actual)}, expected {_shape(expected)}. {tip}".strip())
        for i, (a, e) in enumerate(zip(_flatten(actual), _flatten(expected))):
            try:
                a, e = float(a), float(e)
            except (TypeError, ValueError):
                raise CheckFail(f"{label}: item {i} is {a!r}, expected a number near {e!r}. {tip}".strip())
            if a != a and e != e:          # both NaN: fine
                continue
            if a != a or abs(a - e) > tol:
                raise CheckFail(f"{label}: item {i} is {a!r}, expected about {e!r}. {tip}".strip())

    def frame(self, label, actual, expected, tip="", **kw):
        """Compare two DataFrames (values and labels; dtypes are not checked)."""
        import pandas as pd
        if not isinstance(actual, pd.DataFrame):
            raise CheckFail(f"{label}: expected a DataFrame, got {type(actual).__name__}. {tip}".strip())
        kw.setdefault("check_dtype", False)
        kw.setdefault("check_exact", False)
        kw.setdefault("rtol", 1e-6)
        kw.setdefault("check_index_type", False)
        kw.setdefault("check_column_type", False)
        try:
            pd.testing.assert_frame_equal(actual, expected, **kw)
        except AssertionError as e:
            raise CheckFail(f"{label}: {_short(e)}. {tip}".strip())

    def series(self, label, actual, expected, tip="", **kw):
        """Compare two Series (values, index and name; dtypes are not checked)."""
        import pandas as pd
        if not isinstance(actual, pd.Series):
            raise CheckFail(f"{label}: expected a Series, got {type(actual).__name__}. {tip}".strip())
        kw.setdefault("check_dtype", False)
        kw.setdefault("check_exact", False)
        kw.setdefault("rtol", 1e-6)
        kw.setdefault("check_index_type", False)
        try:
            pd.testing.assert_series_equal(actual, expected, **kw)
        except AssertionError as e:
            raise CheckFail(f"{label}: {_short(e)}. {tip}".strip())

    def source(self, mod):
        """The student's code with comments removed (for 'how did you do it' checks)."""
        try:
            with open(mod.__file__) as f:
                return _strip_comments(f.read())
        except (OSError, AttributeError):
            return ""

    def no_loops(self, mod, label="this case is about vectorised code", tip=""):
        """Fail if the student's file contains any for/while loop or comprehension."""
        try:
            with open(mod.__file__) as f:
                raw = f.read()
        except (OSError, AttributeError):
            raw = ""
        if _uses_keyword(raw, ("for", "while")):
            raise CheckFail(f"{label}: your file still contains a for/while loop or a "
                            f"comprehension. {tip or 'Let the library work on whole arrays at once.'}")


def _purge_mission_modules(mdir: Path):
    """Drop cached sibling modules so edits to helper files are picked up."""
    for name, mod in list(sys.modules.items()):
        f = getattr(mod, "__file__", None)
        if f and str(mdir) in str(f):
            sys.modules.pop(name, None)


def run_check(mission: Mission, target: Path | None = None):
    """Run a mission's hidden tests. Returns (passed, message)."""
    target = target or mission.mission_file
    if not target.exists():
        return False, f"{target.name} is missing from the case folder."
    missing = mission.missing_needs()
    if missing:
        return False, needs_message(missing)
    added = str(mission.dir)
    sys.path.insert(0, added)
    _purge_mission_modules(mission.dir)
    try:
        try:
            user = _import_file(target, "mission_under_test")
        except SyntaxError as e:
            return False, (f"Syntax error on line {e.lineno}: {e.msg}. "
                           "Check brackets, colons, quotes and indentation.")
        except CheckFail as e:
            return False, str(e)
        except Exception as e:
            return False, _explain_crash(e, target)
        try:
            mission._check(user, T())
        except CheckFail as e:
            return False, str(e)
        except Exception as e:
            return False, _explain_crash(e, target)
        return True, "All checks passed."
    finally:
        try:
            sys.path.remove(added)
        except ValueError:
            pass
        _purge_mission_modules(mission.dir)
        plt = sys.modules.get("matplotlib.pyplot")
        if plt is not None:
            plt.close("all")


def needs_message(missing):
    pips = " ".join(PIP_NAMES.get(n, n) for n in missing)
    return (f"This case needs {', '.join(missing)}, which is not installed yet "
            f"(pip package: {pips}).\n{SETUP_HINT}")


def _explain_crash(e, target):
    line = None
    for fr in traceback.extract_tb(e.__traceback__):
        if fr.filename == str(target):
            line = fr.lineno
    where = f" at line {line} of your file" if line else ""
    name = type(e).__name__
    plain = {
        "NameError": "a name is used before it exists (typo, or defined later?)",
        "TypeError": "a value is the wrong type for that operation",
        "IndexError": "a list position does not exist (off by one?)",
        "KeyError": "that key is not in the dictionary",
        "ZeroDivisionError": "something divided by zero (empty list?)",
        "AttributeError": "that object has no such method or attribute",
        "ValueError": "the value had the right type but the wrong content",
    }.get(name)
    tail = f" ({plain})" if plain else ""
    return f"Your code crashed{where}: {name}: {e}{tail}"


# ======================================================================
# Variants: solving the same case a different way
# ======================================================================

def _strip_comments(src: str) -> str:
    """Remove comments (but not strings) so a hint in a comment never counts.

    Uses Python's own tokenizer, so a '#' inside a string is left alone.
    Falls back to a simple line-based strip if the code does not tokenize.
    """
    import io
    import tokenize
    try:
        toks = [t for t in tokenize.generate_tokens(io.StringIO(src).readline)
                if t.type != tokenize.COMMENT]
        return tokenize.untokenize(toks)
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return "\n".join(line.split("#", 1)[0] for line in src.splitlines())


def _uses_keyword(src: str, words) -> bool:
    """True if any of `words` appears as real code (not in a string or comment)."""
    import io
    import tokenize
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type == tokenize.NAME and tok.string in words:
                return True
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return bool(re.search(r"\b(" + "|".join(words) + r")\b", src))
    return False


# A bracket followed later on the same line by `for`: a comprehension or
# generator expression. A normal `for` loop starts its line instead.
COMPREHENSION_RE = r"[\[\{\(][^\n]*\bfor\b"


def check_constraints(src, require=(), forbid=(), require_re=(), forbid_re=()):
    """Does the code use the required ideas and avoid the forbidden ones?

    Plain strings are substring checks; *_re entries are regular expressions.
    Comments are ignored so a hint in a comment never counts.
    """
    import re
    code = _strip_comments(src)
    return (all(r in code for r in require)
            and not any(f in code for f in forbid)
            and all(re.search(p, code) for p in require_re)
            and not any(re.search(p, code) for p in forbid_re))


def variant_matches(v, src):
    return check_constraints(src, v.get("require", ()), v.get("forbid", ()),
                             v.get("require_re", ()), v.get("forbid_re", ()))


def evaluate_variants(mission: Mission, src: str, p):
    """Award any newly satisfied alternative methods. (earned, remaining)."""
    done_v = p["mastery"].setdefault(mission.id, [])
    earned, remaining = [], []
    for v in mission.variants:
        if v["id"] in done_v:
            continue
        if variant_matches(v, src):
            done_v.append(v["id"])
            p["xp"] += v.get("bonus", 10)
            earned.append(v)
        else:
            remaining.append(v)
    return earned, remaining


PUBLIC_VARIANT_KEYS = ("id", "label", "bonus", "hint", "core")


def public_variant(v, mastered=False):
    """What a player (or a frontend) may see about an alternative method.

    The worked example and the require/forbid rules stay private: the example is
    a full solution, and showing it would remove the whole point of a remix.
    """
    out = {k: v[k] for k in PUBLIC_VARIANT_KEYS if k in v}
    out.setdefault("bonus", 10)
    out["mastered"] = mastered
    return out


def variant_status(mission: Mission, p):
    done_v = p["mastery"].get(mission.id, [])
    return [public_variant(v, v["id"] in done_v) for v in mission.variants]


# ======================================================================
# The four state-changing actions
# ======================================================================

def _result_shell(mission, p):
    return {
        "id": mission.id, "title": mission.title,
        "xp": p["xp"], "rank": rank_for(p["xp"]),
        "achievements": [], "rank_up": None,
    }


def submit(ref, code: str | None = None, p=None, files: dict | None = None):
    """Save code (if given), run the tests, score it. The heart of the game.

    `files` lets the web UI save several files of a multi-file case at once.
    Only the case's declared editable files can be written: nothing else.
    """
    p = p or load_progress()
    m = get_mission(ref, p)
    if m is None:
        return None
    if code is not None:
        m.mission_file.write_text(code)
    for name, content in (files or {}).items():
        if name in m.editable and isinstance(content, str):
            (m.dir / name).write_text(content)
    p["attempts"][m.id] = p["attempts"].get(m.id, 0) + 1
    ok, msg = run_check(m)
    res = _result_shell(m, p)
    res.update({"passed": ok, "message": msg, "xp_gained": 0,
                "xp_solve": 0, "xp_methods": 0, "xp_badges": 0,
                "first_solve": False, "variants_earned": [],
                "variants_remaining": variant_status(m, p),
                "next_case_id": None, "attempts": p["attempts"][m.id]})
    if not ok:
        p.setdefault("last_fail", {})[m.id] = msg
        save_progress(p)
        res["xp"] = p["xp"]
        return res

    p.setdefault("last_fail", {}).pop(m.id, None)
    before_rank = rank_for(p["xp"])
    src = m.mission_file.read_text()
    first = m.id not in p["done"]
    if first:
        used = p["hints"].get(m.id, 0)
        gained = max(MIN_XP, BASE_XP - HINT_COST * used)
        p["xp"] += gained
        p["done"][m.id] = {
            "xp": gained, "hints": used,
            "attempts": p["attempts"].get(m.id, 1),
            "solved_at": datetime.datetime.now().isoformat(timespec="seconds"),
        }
        touch_day(p)
        review.schedule_mission(m, p)
        res.update({"first_solve": True, "xp_solve": gained})

    earned, remaining = evaluate_variants(m, src, p)
    res["variants_earned"] = [public_variant(v, True) for v in earned]
    res["variants_remaining"] = [public_variant(v, False) for v in remaining]
    res["xp_methods"] = sum(v.get("bonus", 10) for v in earned)

    new_badges = achievements.evaluate(p, load_missions(), {"mission": m})
    res["achievements"] = new_badges
    res["xp_badges"] = sum(b.get("xp", 0) for b in new_badges)
    # Total for this check. The breakdown above lets a UI show each part once.
    res["xp_gained"] = res["xp_solve"] + res["xp_methods"] + res["xp_badges"]

    after_rank = rank_for(p["xp"])
    if after_rank != before_rank:
        res["rank_up"] = {"from": before_rank, "to": after_rank}
    save_progress(p)

    nxt = current_mission(load_missions(), p)
    res.update({"xp": p["xp"], "rank": after_rank,
                "next_case_id": nxt.id if nxt else None})
    return res


def predict(ref, answer: str, p=None):
    """Answer the 'what does this print?' round."""
    p = p or load_progress()
    m = get_mission(ref, p)
    if m is None or not m.predict:
        return None
    rec = p["predicted"].setdefault(m.id, {"correct": False, "tries": 0})
    if rec.get("correct"):
        return {"correct": True, "xp_gained": 0, "settled": True,
                "answer": m.predict["answer"], "explain": m.predict["explain"],
                "tries": rec["tries"], "xp": p["xp"]}
    rec["tries"] += 1
    correct = _normalise(answer) == _normalise(m.predict["answer"])
    gained = 0
    if correct:
        rec["correct"] = True
        gained = max(1, PREDICT_XP - (rec["tries"] - 1))
        p["xp"] += gained
        touch_day(p)
    settled = correct or rec["tries"] >= PREDICT_TRIES
    badges = achievements.evaluate(p, load_missions(), {"mission": m}) if correct else []
    save_progress(p)
    out = {"correct": correct, "xp_gained": gained, "settled": settled,
           "tries": rec["tries"], "tries_left": max(0, PREDICT_TRIES - rec["tries"]),
           "xp": p["xp"], "rank": rank_for(p["xp"]), "achievements": badges}
    if settled:
        out["answer"] = m.predict["answer"]
        out["explain"] = m.predict["explain"]
    return out


def _normalise(s):
    return " ".join(str(s).strip().strip("'\"").lower().split())


def hint(ref, p=None):
    """Reveal the next hint. The final level is the full solution."""
    p = p or load_progress()
    m = get_mission(ref, p)
    if m is None:
        return None
    used = p["hints"].get(m.id, 0)
    total = len(m.hints) + 1
    if used < len(m.hints):
        out = {"level": used + 1, "total": total, "text": m.hints[used],
               "is_solution": False}
    else:
        out = {"level": total, "total": total, "text": m.full_solution(),
               "is_solution": True}
    new_used = min(used + 1, total)
    p["hints"][m.id] = new_used
    save_progress(p)
    # Only the first viewing of each level costs anything, and only before solving.
    out["xp_cost"] = HINT_COST if (new_used > used and m.id not in p["done"]) else 0
    out["already_solved"] = m.id in p["done"]
    return out


def review_answer(key, correct, p=None):
    p = p or load_progress()
    out = review.answer(key, correct, p)
    if correct:
        p["xp"] += review.REVIEW_XP
        touch_day(p)
    badges = achievements.evaluate(p, load_missions(), {})
    save_progress(p)
    out.update({"xp": p["xp"], "achievements": badges})
    return out


# ======================================================================
# Notes (write the concept in your own words: this is how it sticks)
# ======================================================================

def note_path(mission_id):
    return NOTES_DIR / f"{mission_id}.md"


def read_note(mission_id):
    f = note_path(mission_id)
    return f.read_text() if f.exists() else ""


def write_note(mission_id, text, p=None):
    p = p or load_progress()
    NOTES_DIR.mkdir(exist_ok=True)
    m = get_mission(mission_id, p)
    title = m.title if m else mission_id
    body = text if text.strip().startswith("#") else f"# {title}\n\n{text.strip()}\n"
    note_path(mission_id).write_text(body)
    if mission_id not in p["notes"]:
        p["notes"].append(mission_id)
    badges = achievements.evaluate(p, load_missions(), {})
    save_progress(p)
    return {"ok": True, "path": str(note_path(mission_id)), "achievements": badges}


# ======================================================================
# Views: state, chapters, stats
# ======================================================================

def load_syllabus():
    if SYLLABUS_FILE.exists():
        return json.loads(SYLLABUS_FILE.read_text())
    return {"phases": [], "chapters": []}


def chapter_info(n):
    for ch in load_syllabus().get("chapters", []):
        if ch["n"] == n:
            return ch
    return None


def needs_briefing(mission, p):
    """True the first time a player reaches a chapter that has a briefing."""
    ch = chapter_info(mission.chapter)
    return bool(ch and ch.get("briefing")) and mission.chapter not in p.get("briefed", [])


def mark_briefed(chapter, p=None):
    p = p or load_progress()
    if chapter not in p.setdefault("briefed", []):
        p["briefed"].append(chapter)
        save_progress(p)
    return {"ok": True, "briefed": p["briefed"]}


# ---------------------------------------------------------- glossary

def load_glossary():
    """{key: {term, simple, example, chapter, related}}: plain-English definitions."""
    if GLOSSARY_FILE.exists():
        return json.loads(GLOSSARY_FILE.read_text()).get("terms", {})
    return {}


def _norm_term(s):
    return re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()


def lookup(word):
    """Find a glossary entry: exact, then by its display name, then fuzzy.

    Returns (entry_or_None, suggestions).
    """
    terms = load_glossary()
    want = _norm_term(word)
    if not want:
        return None, []
    index = {}
    for key, entry in terms.items():
        index[_norm_term(key)] = key
        index[_norm_term(entry.get("term", key))] = key
        for alias in entry.get("aliases", []):
            index[_norm_term(alias)] = key
    if want in index:
        key = index[want]
        return {"key": key, **terms[key]}, []
    contains = sorted({k for name, k in index.items() if want in name})
    if len(contains) == 1:
        return {"key": contains[0], **terms[contains[0]]}, []
    close = difflib.get_close_matches(want, list(index), n=5, cutoff=0.6)
    suggestions = sorted({index[c] for c in close} | set(contains))
    return None, [terms[k].get("term", k) for k in suggestions][:8]


def terms_for(concepts):
    """Glossary entries matching a case's concept tags (for `stuck` and the UI)."""
    out, seen = [], set()
    for c in concepts:
        entry, _ = lookup(c)
        if entry and entry["key"] not in seen:
            seen.add(entry["key"])
            out.append(entry)
    return out


def chapter_view(p=None):
    """Syllabus chapters enriched with how far you are through each."""
    p = p or load_progress()
    ms = load_missions()
    syl = load_syllabus()
    by_chapter = {}
    for m in ms:
        by_chapter.setdefault(m.chapter, []).append(m)
    out = []
    for ch in syl.get("chapters", []):
        mine = by_chapter.get(ch["n"], [])
        done = [m for m in mine if m.id in p["done"]]
        out.append({
            **ch,
            "built_missions": len(mine),
            "solved_missions": len(done),
            "percent": round(100 * len(done) / len(mine)) if mine else 0,
            "missions": [m.summary(p) for m in mine],
        })
    return {"phases": syl.get("phases", []), "chapters": out}


def state(p=None):
    """The dashboard payload."""
    p = p or load_progress()
    ms = load_missions()
    cur = current_mission(ms, p)
    rank, nxt, into, span = rank_progress(p["xp"])
    cases = []
    for m in ms:
        s = m.summary(p)
        s["status"] = ("done" if m.id in p["done"]
                       else "current" if cur and m.id == cur.id else "locked")
        cases.append(s)
    return {
        "rank": rank, "next_rank": nxt, "xp": p["xp"],
        "xp_into_rank": into, "xp_for_next": span,
        "streak": p["streak"], "best_streak": p["best_streak"],
        "solved": len(p["done"]), "total": len(ms),
        "current_id": cur.id if cur else None,
        "methods_mastered": sum(len(v) for v in p["mastery"].values()),
        "badges": len(p["achievements"]),
        "reviews_due": len(review.due(p, ms)),
        "cases": cases,
    }


def case_view(ref, p=None):
    p = p or load_progress()
    m = get_mission(ref, p)
    if m is None:
        return None
    cur = current_mission(load_missions(), p)
    pred = p["predicted"].get(m.id, {})
    data = {
        "id": m.id, "n": m.n, "title": m.title, "chapter": m.chapter,
        "kind": m.kind, "concepts": m.concepts, "story": m.story,
        "lesson": m.lesson,
        "code": m.mission_file.read_text() if m.mission_file.exists() else "",
        "starter_file": str(m.mission_file.relative_to(ROOT)),
        "files": {name: (m.dir / name).read_text() if (m.dir / name).exists() else ""
                  for name in m.editable},
        "readonly_files": {f.name: f.read_text() for f in sorted(m.dir.glob("*.py"))
                           if f.name not in m.editable and f.name != "case.py"
                           and not f.name.startswith("_")},
        "hints_used": p["hints"].get(m.id, 0),
        "hints_total": len(m.hints) + 1,
        "attempts": p["attempts"].get(m.id, 0),
        "status": ("done" if m.id in p["done"]
                   else "current" if cur and m.id == cur.id else "locked"),
        "variants": variant_status(m, p),
        "note": read_note(m.id),
        "needs": m.needs,
        "needs_missing": m.missing_needs(),
        "last_fail": p.get("last_fail", {}).get(m.id),
        "chapter_briefing_needed": needs_briefing(m, p),
        "glossary": [{"term": e.get("term", e["key"]), "simple": e.get("simple", "")}
                     for e in terms_for(m.concepts)],
    }
    if m.predict:
        data["predict"] = {
            "code": m.predict["code"],
            "settled": bool(pred.get("correct")) or pred.get("tries", 0) >= PREDICT_TRIES,
            "correct": bool(pred.get("correct")),
            "tries": pred.get("tries", 0),
            "tries_left": max(0, PREDICT_TRIES - pred.get("tries", 0)),
        }
        if data["predict"]["settled"]:
            data["predict"]["answer"] = m.predict["answer"]
            data["predict"]["explain"] = m.predict["explain"]
    return data


def stats(p=None):
    """Your own learning data. A data scientist should analyse their own."""
    p = p or load_progress()
    ms = load_missions()
    done = p["done"]
    hints_used = sum(d.get("hints", 0) for d in done.values())
    attempts = sum(d.get("attempts", 0) for d in done.values())
    preds = p["predicted"].values()
    first_try = sum(1 for v in preds if v.get("correct") and v.get("tries") == 1)
    concepts = sorted({c for m in ms if m.id in done for c in m.concepts})
    no_hint = [i for i, d in done.items() if d.get("hints", 0) == 0]
    return {
        "xp": p["xp"], "rank": rank_for(p["xp"]),
        "solved": len(done), "built": len(ms),
        "streak": p["streak"], "best_streak": p["best_streak"],
        "days_active": len(p["days_active"]),
        "avg_hints_per_case": round(hints_used / len(done), 2) if done else 0,
        "avg_attempts_per_case": round(attempts / len(done), 2) if done else 0,
        "solved_without_hints": len(no_hint),
        "predict_rounds": len(p["predicted"]),
        "predict_first_try": first_try,
        "predict_accuracy": round(100 * first_try / len(p["predicted"])) if p["predicted"] else 0,
        "methods_mastered": sum(len(v) for v in p["mastery"].values()),
        "methods_available": sum(len(m.variants) for m in ms),
        "badges_earned": len(p["achievements"]),
        "badges_total": len(achievements.DEFS),
        "notes_written": len(p["notes"]),
        "reviews_due": len(review.due(p, ms)),
        "concepts_learned": concepts,
    }
