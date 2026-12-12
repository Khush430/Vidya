"""Badges. Small rewards that mark real milestones, not just activity."""
from __future__ import annotations

import datetime


def _no_hint_solves(p):
    return [i for i, d in p["done"].items() if d.get("hints", 0) == 0]


def _solved_hour(p, lo, hi):
    for d in p["done"].values():
        ts = d.get("solved_at")
        if ts:
            try:
                h = datetime.datetime.fromisoformat(ts).hour
            except ValueError:
                continue
            if lo <= h <= hi:
                return True
    return False


def _mastered_all_of_a_case(p, ms):
    for m in ms:
        if m.variants and len(p["mastery"].get(m.id, [])) == len(m.variants):
            return True
    return False


def _chapter_cleared(p, ms):
    by_ch = {}
    for m in ms:
        by_ch.setdefault(m.chapter, []).append(m)
    return any(all(m.id in p["done"] for m in group) and group
               for group in by_ch.values())


def _all_bughunts(p, ms):
    hunts = [m for m in ms if m.kind == "bughunt"]
    return bool(hunts) and all(m.id in p["done"] for m in hunts)


def _boss_beaten(p, ms):
    return any(m.kind == "boss" and m.id in p["done"] for m in ms)


# Each badge: id, title, desc, xp bonus, and a test(progress, missions) -> bool
DEFS = [
    {"id": "first_case", "title": "First Case Closed", "icon": "badge", "xp": 10,
     "desc": "Solve your first case.",
     "test": lambda p, ms: len(p["done"]) >= 1},

    {"id": "clean_hands", "title": "Clean Hands", "icon": "glove", "xp": 10,
     "desc": "Solve a case without using a single hint.",
     "test": lambda p, ms: len(_no_hint_solves(p)) >= 1},

    {"id": "sharp_eye", "title": "Sharp Eye", "icon": "eye", "xp": 25,
     "desc": "Solve 5 cases with no hints at all.",
     "test": lambda p, ms: len(_no_hint_solves(p)) >= 5},

    {"id": "oracle", "title": "The Oracle", "icon": "crystal", "xp": 25,
     "desc": "Get 10 Predict rounds right on the first try.",
     "test": lambda p, ms: sum(1 for v in p["predicted"].values()
                               if v.get("correct") and v.get("tries") == 1) >= 10},

    {"id": "method_actor", "title": "Method Actor", "icon": "masks", "xp": 15,
     "desc": "Solve one case two different ways.",
     "test": lambda p, ms: any(len(v) >= 2 for v in p["mastery"].values())},

    {"id": "polymath", "title": "Polymath", "icon": "owl", "xp": 30,
     "desc": "Master every alternative method on a single case.",
     "test": _mastered_all_of_a_case},

    {"id": "many_minds", "title": "Many Minds", "icon": "brain", "xp": 40,
     "desc": "Master 10 alternative methods across the game.",
     "test": lambda p, ms: sum(len(v) for v in p["mastery"].values()) >= 10},

    {"id": "bug_hunter", "title": "Bug Hunter", "icon": "bug", "xp": 30,
     "desc": "Solve every debugging case in the game.",
     "test": _all_bughunts},

    {"id": "boss_slayer", "title": "Boss Slayer", "icon": "crown", "xp": 40,
     "desc": "Beat your first Boss Case.",
     "test": _boss_beaten},

    {"id": "chapter_clear", "title": "Chapter Closed", "icon": "book", "xp": 35,
     "desc": "Finish every case in a chapter.",
     "test": _chapter_cleared},

    {"id": "streak_3", "title": "On the Case", "icon": "flame", "xp": 15,
     "desc": "Three days in a row.",
     "test": lambda p, ms: p["best_streak"] >= 3},

    {"id": "streak_7", "title": "Relentless", "icon": "flame", "xp": 30,
     "desc": "Seven days in a row.",
     "test": lambda p, ms: p["best_streak"] >= 7},

    {"id": "streak_30", "title": "Obsessed", "icon": "flame", "xp": 100,
     "desc": "Thirty days in a row. This is where it becomes real.",
     "test": lambda p, ms: p["best_streak"] >= 30},

    {"id": "scholar", "title": "Scholar", "icon": "pen", "xp": 25,
     "desc": "Write your own notes for 10 cases.",
     "test": lambda p, ms: len(p["notes"]) >= 10},

    {"id": "night_owl", "title": "Night Owl", "icon": "moon", "xp": 10,
     "desc": "Close a case after 11pm.",
     "test": lambda p, ms: _solved_hour(p, 23, 23)},

    {"id": "early_bird", "title": "Early Bird", "icon": "sun", "xp": 10,
     "desc": "Close a case before 7am.",
     "test": lambda p, ms: _solved_hour(p, 0, 6)},

    {"id": "persistent", "title": "Persistence", "icon": "anvil", "xp": 15,
     "desc": "Solve a case that took you 5 or more attempts.",
     "test": lambda p, ms: any(d.get("attempts", 0) >= 5 for d in p["done"].values())},

    {"id": "century", "title": "Century", "icon": "coin", "xp": 0,
     "desc": "Earn 100 XP.",
     "test": lambda p, ms: p["xp"] >= 100},

    {"id": "half_way", "title": "Halfway There", "icon": "flag", "xp": 50,
     "desc": "Solve half of every case built so far.",
     "test": lambda p, ms: bool(ms) and len(p["done"]) >= len(ms) / 2},

    {"id": "all_built", "title": "Agency Legend", "icon": "star", "xp": 150,
     "desc": "Solve every case currently in the game.",
     "test": lambda p, ms: bool(ms) and len(p["done"]) >= len(ms)},
]

BY_ID = {d["id"]: d for d in DEFS}


def evaluate(p, ms, ctx=None):
    """Award any newly earned badges. Returns the new ones."""
    new = []
    for d in DEFS:
        if d["id"] in p["achievements"]:
            continue
        try:
            won = d["test"](p, ms)
        except Exception:
            won = False
        if won:
            p["achievements"][d["id"]] = datetime.datetime.now().isoformat(timespec="seconds")
            p["xp"] += d.get("xp", 0)
            new.append({k: v for k, v in d.items() if k != "test"})
    return new


def listing(p):
    """All badges with earned state, for the UI."""
    out = []
    for d in DEFS:
        row = {k: v for k, v in d.items() if k != "test"}
        row["earned"] = d["id"] in p["achievements"]
        row["earned_at"] = p["achievements"].get(d["id"])
        out.append(row)
    return out
