"""Spaced repetition.

You forget most of what you learn unless you meet it again at widening gaps.
Each solved case schedules its review questions at 1, 3, 7, 16 and 35 days.
Answer right and the gap widens; answer wrong and it starts again.
"""
from __future__ import annotations

import datetime

INTERVALS = [1, 3, 7, 16, 35]
REVIEW_XP = 3


def _today():
    return datetime.date.today()


def _due_date(step):
    days = INTERVALS[min(step, len(INTERVALS) - 1)]
    return (_today() + datetime.timedelta(days=days)).isoformat()


def schedule_mission(mission, p):
    """Called when a case is first solved. Queues its review questions."""
    for i, _item in enumerate(mission.review_items):
        key = f"{mission.id}:{i}"
        if key not in p["review"]:
            p["review"][key] = {"due": _due_date(0), "step": 0,
                                "right": 0, "wrong": 0}


def _lookup(key, ms):
    mid, _, idx = key.rpartition(":")
    for m in ms:
        if m.id == mid:
            try:
                return m, m.review_items[int(idx)]
            except (ValueError, IndexError):
                return None, None
    return None, None


def due(p, ms, limit=None):
    """Review questions that are due today or overdue."""
    today = _today().isoformat()
    out = []
    for key, rec in sorted(p["review"].items(), key=lambda kv: kv[1]["due"]):
        if rec["due"] > today:
            continue
        m, item = _lookup(key, ms)
        if not item:
            continue
        out.append({
            "key": key, "question": item["q"], "mission_id": m.id,
            "mission_title": m.title, "chapter": m.chapter,
            "concepts": item.get("concepts", m.concepts),
            "step": rec["step"], "due": rec["due"],
        })
        if limit and len(out) >= limit:
            break
    return out


def reveal(key, ms):
    """The model answer for a review question."""
    _m, item = _lookup(key, ms)
    return item["a"] if item else ""


def answer(key, correct, p):
    """Record a review result and reschedule."""
    rec = p["review"].setdefault(key, {"due": _due_date(0), "step": 0,
                                       "right": 0, "wrong": 0})
    if correct:
        rec["right"] += 1
        rec["step"] = min(rec["step"] + 1, len(INTERVALS) - 1)
    else:
        rec["wrong"] += 1
        rec["step"] = 0
    rec["due"] = _due_date(rec["step"])
    return {"key": key, "correct": correct, "next_due": rec["due"],
            "step": rec["step"],
            "gap_days": INTERVALS[min(rec["step"], len(INTERVALS) - 1)],
            "xp_gained": REVIEW_XP if correct else 0}
