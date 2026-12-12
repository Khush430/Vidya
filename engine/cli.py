"""The terminal game. Colours and box drawing only: no libraries needed."""
from __future__ import annotations

import re
import sys

from . import achievements, core, review

USE_COLOR = sys.stdout.isatty()
W = 64


def _c(t, code):
    return f"\033[{code}m{t}\033[0m" if USE_COLOR else str(t)


def bold(t): return _c(t, "1")
def dim(t): return _c(t, "2")
def red(t): return _c(t, "31")
def green(t): return _c(t, "32")
def yellow(t): return _c(t, "33")
def blue(t): return _c(t, "34")
def magenta(t): return _c(t, "35")
def cyan(t): return _c(t, "36")


BANNER = r"""
 __     __  _____   _____    __   __    _
 \ \   / / |_   _| |  __ \   \ \ / /   / \
  \ \ / /    | |   | |  | |   \ V /   / _ \
   \ V /     | |   | |  | |    | |   / ___ \
    \_/    |___|   |_____/     |_|  /_/   \_\
"""


def rule(ch="-"):
    print(dim(ch * W))


def bar(done, total, width=20, fill="#", empty="."):
    n = int(width * done / total) if total else 0
    return fill * n + empty * (width - n)


def banner():
    print(cyan(BANNER))
    print(bold(cyan("      T H E   D A T A   D E T E C T I V E   A G E N C Y")))
    print()


def header(s):
    rank_line = f"{s['rank']}"
    if s["next_rank"]:
        rank_line += dim(f"  ->  {s['next_rank']} in {s['xp_for_next'] - s['xp_into_rank']} XP")
    print(f"  {bold('Rank')}   {bold(magenta(s['rank']))}"
          + (dim(f"   next: {s['next_rank']} in {s['xp_for_next'] - s['xp_into_rank']} XP")
             if s["next_rank"] else dim("   (top rank)")))
    if s["next_rank"]:
        print(f"         [{green(bar(s['xp_into_rank'], s['xp_for_next']))}] "
              + dim(f"{s['xp_into_rank']}/{s['xp_for_next']}"))
    print(f"  {bold('XP')}     {yellow(s['xp'])}"
          f"   {bold('Streak')} {yellow(str(s['streak']) + 'd')}"
          f"   {bold('Badges')} {yellow(s['badges'])}"
          f"   {bold('Methods')} {yellow(s['methods_mastered'])}")
    print(f"  {bold('Cases')}  [{cyan(bar(s['solved'], s['total']))}] "
          f"{s['solved']}/{s['total']}")
    if s["reviews_due"]:
        print("  " + yellow(f"{s['reviews_due']} review question(s) due: python3 play.py review"))
    print()


# ---------------------------------------------------------------- play

def cmd_play(args):
    p = core.load_progress()
    s = core.state(p)
    banner()
    header(s)
    for folder, err in core.LOAD_ERRORS.items():
        print(red(f"  Skipped broken case '{folder}': {err}"))
        print(dim("  Run python3 play.py selftest for details."))
    m = core.get_mission("current", p)
    if m is None:
        print(green("  Every case in the game is solved. Outstanding work."))
        print(dim("  Try: python3 play.py remix   |   review   |   stats"))
        return
    if core.needs_briefing(m, p) and "--no-brief" not in args:
        show_briefing(m.chapter, p)
        core.mark_briefed(m.chapter, p)
        print()
        print(bold(f"  Ready? Run  {cyan('python3 play.py')}  again to open Case {m.n}."))
        print(dim(f"  (Read this briefing again any time: python3 play.py brief {m.chapter})"))
        return
    missing = m.missing_needs()
    if missing:
        print(yellow("  " + core.needs_message(missing).replace("\n", "\n  ")))
        print()
    rule("=")
    kind = {"bughunt": red(" [BUG HUNT]"), "boss": magenta(" [BOSS CASE]")}.get(m.kind, "")
    print(bold(f"  CASE {m.n}: {m.title}") + kind)
    print(dim(f"  Chapter {m.chapter}  |  {', '.join(m.concepts)}"))
    rule("=")
    print()
    for line in _wrap(m.story):
        print("  " + line)
    print()
    view = core.case_view(m.id, p)
    if m.predict and not view["predict"]["settled"]:
        _predict_round(m, p)
    rule()
    print(bold("  Your move"))
    print(f"    1. {cyan('python3 play.py learn')}   read the lesson")
    files = [f"missions/{m.id}/{name}" for name in m.editable]
    print(f"    2. open {bold(' + '.join(files))} and fill in the gaps")
    if view["readonly_files"]:
        given = ", ".join(view["readonly_files"])
        print(dim(f"       also read (given, do not edit): {given}"))
    print(f"    3. {cyan('python3 play.py check')}   run the hidden tests")
    print(f"    4. {cyan('python3 play.py stuck')}   stuck? a free, step-by-step way out")
    print(f"    5. {cyan('python3 play.py hint')}    still stuck? costs a little XP")
    print(dim(f"    Unknown word? python3 play.py explain <word>    e.g. explain {m.concepts[0] if m.concepts else 'variable'}"))
    print()


def _wrap(text, width=W - 4):
    out = []
    for para in text.split("\n"):
        line = ""
        for word in para.split():
            if len(line) + len(word) + 1 > width:
                out.append(line)
                line = word
            else:
                line = f"{line} {word}".strip()
        out.append(line)
    return out


def _predict_round(m, p):
    rule()
    print(bold(yellow("  PREDICT ROUND") + "  what does this print? Think, don't run it."))
    rule()
    for line in m.predict["code"].split("\n"):
        print(dim("   | ") + line)
    rule()
    while True:
        view = core.case_view(m.id, p)["predict"]
        if view["settled"]:
            break
        try:
            ans = input("  your answer > ")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        res = core.predict(m.id, ans, p)
        p.update(core.load_progress())
        if res["correct"]:
            print(green(f"  Correct!  +{res['xp_gained']} XP"))
            break
        if res["settled"]:
            print(red("  Out of tries."))
            break
        print(red(f"  Not quite. {res['tries_left']} tries left. Trace it line by line."))
    final = core.case_view(m.id, p)["predict"]
    if final.get("answer") is not None:
        print(dim(f"  Answer: {final['answer']}"))
        for line in _wrap(final["explain"]):
            print(dim("  " + line))
    print()


# --------------------------------------------------------------- learn

def cmd_learn(args):
    p = core.load_progress()
    m = core.get_mission(args[0] if args else "current", p)
    if m is None:
        print("Nothing to learn: every case is solved.")
        return
    print()
    print(bold(cyan(f"  LESSON - {m.title}")))
    rule("=")
    print(m.lesson)
    rule("=")
    print(dim("  When you are ready: python3 play.py check"))


# --------------------------------------------------------------- check

def cmd_check(args):
    p = core.load_progress()
    m = core.get_mission(args[0] if args else "current", p)
    if m is None:
        print("All cases solved. Try: python3 play.py remix")
        return
    res = core.submit(m.id, None, p)
    print()
    if not res["passed"]:
        print(red(bold("  NOT YET")) + "  " + res["message"])
        print(dim(f"  Attempt {res['attempts']}. Stuck? python3 play.py stuck   (free)"))
        return
    if res["first_solve"]:
        used = p["hints"].get(m.id, 0)
        note = dim(f"  ({used} hint{'s' if used != 1 else ''} used)") if used else dim("  (no hints: full XP)")
        print(green(bold("  CASE SOLVED!")) + green(f"  +{res['xp_solve']} XP") + note)
    else:
        print(green("  Still passing.") + dim(" (already solved)"))
    for b in res["achievements"]:
        print(yellow(bold(f"  BADGE UNLOCKED: {b['title']}")) + dim(f"  {b['desc']}")
              + (yellow(f"  +{b['xp']} XP") if b.get("xp") else ""))
    for v in res["variants_earned"]:
        print(magenta(bold(f"  METHOD MASTERED: {v['label']}")) + yellow(f"  +{v.get('bonus', 10)} XP"))
    if res["rank_up"]:
        print(bold(magenta(f"  RANK UP: {res['rank_up']['from']} -> {res['rank_up']['to']}")))
    if res["xp_methods"] or res["xp_badges"]:
        print(dim(f"  Total this check: +{res['xp_gained']} XP   (now {res['xp']} XP)"))
    _show_remaining_variants(res["variants_remaining"])
    print()
    if res["next_case_id"]:
        print(dim("  Next case: python3 play.py"))
    else:
        print(green("  That was the last built case. Try: remix | review | stats"))


def _show_remaining_variants(remaining):
    if not remaining:
        return
    print()
    print(cyan(bold("  SAME CASE, DIFFERENT BRAIN")))
    print(dim("  Re-solving one problem several ways is where logic actually grows."))
    for v in remaining:
        print(f"    - {v['label']}  " + yellow(f"+{v.get('bonus', 10)} XP"))
        if v.get("hint"):
            print(dim(f"      {v['hint']}"))
    print(dim("  Rewrite your file that way, then run check again."))


# ---------------------------------------------------------------- hint

def cmd_hint(args):
    p = core.load_progress()
    m = core.get_mission(args[0] if args else "current", p)
    if m is None:
        print("No active case.")
        return
    h = core.hint(m.id, p)
    print()
    if h["is_solution"]:
        print(yellow(bold(f"  HINT {h['level']}/{h['total']} - FULL SOLUTION")))
        print(dim("  Read it, understand WHY, then close it and type it yourself."))
        rule()
        print(h["text"])
        rule()
    else:
        print(yellow(bold(f"  HINT {h['level']}/{h['total']}")))
        for line in _wrap(h["text"]):
            print("  " + line)


# ----------------------------------------------------------------- map

def cmd_map(args):
    p = core.load_progress()
    s = core.state(p)
    view = core.chapter_view(p)
    banner()
    header(s)
    phases = {ph["id"]: ph for ph in view["phases"]}
    seen_phase = None
    for ch in view["chapters"]:
        if ch["phase"] != seen_phase:
            seen_phase = ch["phase"]
            ph = phases.get(seen_phase, {})
            print()
            print(bold(blue(f"  {ph.get('title', seen_phase).upper()}")))
        built = ch["built_missions"]
        if built:
            pct = ch["percent"]
            tag = green("done") if pct == 100 else (yellow(f"{pct}%") if pct else dim("not started"))
            print(f"  {bold(str(ch['n']).rjust(2))}. {ch['title']:<26} "
                  f"[{cyan(bar(ch['solved_missions'], built, 12))}] "
                  f"{ch['solved_missions']}/{built}  {tag}")
            for m in ch["missions"]:
                mark = green("[x]") if m["xp_earned"] else dim("[ ]")
                extra = ""
                if m["methods_total"]:
                    extra = dim(f"  methods {m['methods_mastered']}/{m['methods_total']}")
                print(f"       {mark} {m['n']:>2}. {m['title']}{extra}")
        else:
            need = dim(f"  needs: {', '.join(ch['needs'])}") if ch["needs"] else ""
            print(f"  {bold(str(ch['n']).rjust(2))}. {ch['title']:<26} "
                  + dim("planned") + need)
    print()
    print(dim("  Full curriculum detail: python3 play.py syllabus"))


# ------------------------------------------------------------- syllabus

def cmd_syllabus(args):
    p = core.load_progress()
    view = core.chapter_view(p)
    syl = core.load_syllabus()
    print()
    print(bold(cyan(f"  {syl.get('title', 'Vidya')}")))
    print(dim(f"  {syl.get('subtitle', '')}"))
    phases = {ph["id"]: ph for ph in view["phases"]}
    wanted = args[0] if args else None
    seen = None
    for ch in view["chapters"]:
        if wanted and str(ch["n"]) != str(wanted):
            continue
        if ch["phase"] != seen:
            seen = ch["phase"]
            ph = phases.get(seen, {})
            print()
            rule("=")
            print(bold(blue(f"  {ph.get('title', '')}")))
            for line in _wrap(ph.get("blurb", "")):
                print(dim("  " + line))
            rule("=")
        status = green("BUILT") if ch["status"] == "built" else dim("PLANNED")
        print()
        print(bold(f"  Chapter {ch['n']}: {ch['title']}") + dim(f"  ({ch['codename']})  ") + status)
        for line in _wrap(ch["summary"]):
            print("  " + line)
        if ch["needs"]:
            pips = " ".join(dict.fromkeys(core.PIP_NAMES.get(n, n) for n in ch["needs"] if n != "joblib"))
            print(yellow(f"  Needs: {pips}") + dim("   (see requirements.txt)"))
        print(dim("  Topics:"))
        for t in ch["topics"]:
            print(dim(f"    - {t}"))
        if ch.get("project"):
            print(magenta(f"  Project: {ch['project']}"))
    print()


# --------------------------------------------------------------- remix

def cmd_remix(args):
    p = core.load_progress()
    ms = core.load_missions()
    withvar = [m for m in ms if m.variants]
    if not args:
        print()
        print(bold(cyan("  MASTERY BOARD")))
        print(dim("  Solve a case you already cracked, a different way, for bonus XP."))
        print()
        for m in withvar:
            got = len(p["mastery"].get(m.id, []))
            tot = len(m.variants)
            state = green("solved") if m.id in p["done"] else dim("locked")
            print(f"  {m.n:>2}. {m.title:<40} [{magenta(bar(got, tot, tot, '*', '-'))}] "
                  f"{got}/{tot}  {state}")
        print()
        print(dim("  Then: python3 play.py remix <case number>"))
        return
    m = core.get_mission(args[0], p)
    if m is None or not m.variants:
        print("No alternative methods for that case. Run: python3 play.py remix")
        return
    if m.id not in p["done"]:
        print(yellow("  Solve it the normal way first, then come back and remix it."))
        return
    res = core.submit(m.id, None, p)
    print()
    if not res["passed"]:
        print(red("  Your current code no longer passes: ") + res["message"])
        return
    if res["variants_earned"]:
        for v in res["variants_earned"]:
            print(magenta(bold(f"  METHOD MASTERED: {v['label']}")) + yellow(f"  +{v.get('bonus', 10)} XP"))
    else:
        print(yellow("  Correct, but that is the same method as before."))
    for b in res["achievements"]:
        print(yellow(bold(f"  BADGE UNLOCKED: {b['title']}")) + dim(f"  {b['desc']}"))
    _show_remaining_variants(res["variants_remaining"])
    if not res["variants_remaining"]:
        print(green("  Every method on this case is mastered. Genuinely well done."))


# -------------------------------------------------------------- review

def cmd_review(args):
    p = core.load_progress()
    ms = core.load_missions()
    items = review.due(p, ms)
    print()
    if not items:
        nxt = min((r["due"] for r in p["review"].values()), default=None)
        print(green("  Nothing due today.") + (dim(f"  Next review: {nxt}") if nxt else ""))
        return
    print(bold(cyan(f"  REVIEW - {len(items)} question(s) due")))
    print(dim("  Answer out loud or in your head, then press Enter to see the answer."))
    right = 0
    for i, item in enumerate(items, 1):
        print()
        rule()
        print(f"  {bold(f'Q{i}')}  {item['question']}")
        print(dim(f"  (from case {item['mission_title']})"))
        try:
            input(dim("  press Enter for the answer > "))
        except (EOFError, KeyboardInterrupt):
            print()
            return
        print(green("  " + review.reveal(item["key"], ms)))
        try:
            got = input("  did you get it right? [y/n] > ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        res = core.review_answer(item["key"], got.startswith("y"), p)
        p.update(core.load_progress())
        if got.startswith("y"):
            right += 1
            print(dim(f"  Good. Next time you see this: in {res['gap_days']} days."))
        else:
            print(dim("  No problem. It comes back tomorrow."))
    print()
    print(bold(f"  Reviewed {len(items)}, got {right} right."))


# --------------------------------------------------------------- stats

def cmd_stats(args):
    p = core.load_progress()
    st = core.stats(p)
    print()
    print(bold(cyan("  YOUR LEARNING DATA")))
    print(dim("  A data scientist should be able to analyse their own progress."))
    rule("=")
    rows = [
        ("Rank", f"{st['rank']}  ({st['xp']} XP)"),
        ("Cases solved", f"{st['solved']} of {st['built']} built"),
        ("Current streak", f"{st['streak']} days   (best {st['best_streak']})"),
        ("Days active", st["days_active"]),
        ("Solved with no hints", f"{st['solved_without_hints']} cases"),
        ("Average hints per case", st["avg_hints_per_case"]),
        ("Average attempts per case", st["avg_attempts_per_case"]),
        ("Predict accuracy (first try)", f"{st['predict_accuracy']}%  "
                                         f"({st['predict_first_try']}/{st['predict_rounds']})"),
        ("Alternative methods mastered", f"{st['methods_mastered']} of {st['methods_available']}"),
        ("Badges", f"{st['badges_earned']} of {st['badges_total']}"),
        ("Notes written", st["notes_written"]),
        ("Reviews due", st["reviews_due"]),
    ]
    for k, v in rows:
        print(f"  {k:<30} {bold(str(v))}")
    rule("=")
    if st["concepts_learned"]:
        print(bold("  Concepts you have worked with:"))
        for line in _wrap(", ".join(st["concepts_learned"])):
            print(dim("  " + line))
    print()
    if st["avg_hints_per_case"] > 1.5:
        print(yellow("  Honest note: you lean on hints a lot. Try sitting with a problem"))
        print(yellow("  for 10 more minutes before asking. That struggle IS the learning."))
    elif st["solved"] >= 3 and st["avg_hints_per_case"] < 0.4:
        print(green("  You are solving these mostly unaided. Consider going faster."))


# -------------------------------------------------------------- badges

def cmd_badges(args):
    p = core.load_progress()
    rows = achievements.listing(p)
    earned = [r for r in rows if r["earned"]]
    print()
    print(bold(cyan(f"  BADGES  {len(earned)}/{len(rows)}")))
    rule("=")
    for r in rows:
        if r["earned"]:
            print(green(f"  [x] {r['title']:<20}") + dim(r["desc"]))
        else:
            print(dim(f"  [ ] {r['title']:<20} {r['desc']}"))
    print()


# ---------------------------------------------------------------- note

def cmd_note(args):
    p = core.load_progress()
    ref = args[0] if args and not args[0].startswith("-") else "current"
    m = core.get_mission(ref, p)
    if m is None:
        print("No case to write notes for.")
        return
    existing = core.read_note(m.id)
    print()
    print(bold(cyan(f"  NOTES - {m.title}")))
    if existing:
        rule()
        print(existing)
        rule()
    print(dim("  Explain this concept in your OWN words. Typing it back from the"))
    print(dim("  lesson does nothing. Finish with an empty line."))
    lines = []
    try:
        while True:
            line = input("  > ")
            if not line.strip():
                break
            lines.append(line)
    except (EOFError, KeyboardInterrupt):
        print()
    if not lines:
        print(dim("  Nothing written."))
        return
    res = core.write_note(m.id, "\n".join(lines), p)
    print(green(f"  Saved to {res['path']}"))
    for b in res["achievements"]:
        print(yellow(bold(f"  BADGE UNLOCKED: {b['title']}")))


# ------------------------------------------------- briefing / explain / stuck

def show_briefing(n, p=None):
    ch = core.chapter_info(n)
    if not ch:
        print(f"  No chapter {n}.")
        return
    b = ch.get("briefing") or {}
    print()
    rule("=")
    print(bold(cyan(f"  CHAPTER {ch['n']} BRIEFING: {ch['title'].upper()}")) + dim(f"   {ch.get('codename', '')}"))
    rule("=")
    sections = [("In plain words", b.get("plain")),
                ("Real-life picture", b.get("picture")),
                ("Why it matters in a data job", b.get("why")),
                ("By the end of this chapter you can", b.get("after"))]
    for title, text in sections:
        if not text:
            continue
        print()
        print(bold(f"  {title}"))
        for line in _wrap(text):
            print("  " + line)
    words = b.get("words", [])
    if words:
        print()
        print(bold("  Words you will meet"))
        for w in words:
            entry, _ = core.lookup(w)
            if entry:
                print(f"    {yellow(entry.get('term', w))}: {entry.get('simple', '')}")
            else:
                print(f"    {yellow(w)}")
    if ch.get("needs"):
        missing = [x for x in ch["needs"] if importlib_find(x) is None]
        if missing:
            print()
            print(yellow("  " + core.needs_message(missing).replace("\n", "\n  ")))
    ms = [m for m in core.load_missions() if m.chapter == n]
    if ms:
        print()
        print(bold("  Cases in this chapter"))
        for m in ms:
            print(dim(f"    {m.n:>2}. {m.title}"))


def importlib_find(name):
    import importlib.util
    return importlib.util.find_spec(name)


def cmd_brief(args):
    p = core.load_progress()
    if args and args[0].isdigit():
        n = int(args[0])
    else:
        m = core.get_mission("current", p)
        n = m.chapter if m else 1
    show_briefing(n, p)
    core.mark_briefed(n, p)
    print()


def cmd_explain(args):
    terms = core.load_glossary()
    if not args:
        p = core.load_progress()
        cur = core.get_mission("current", p)
        print()
        print(bold(cyan(f"  THE DICTIONARY   {len(terms)} words, in plain English")))
        print(dim("  Look one up:  python3 play.py explain <word>    e.g. explain dataframe"))
        by_ch = {}
        for key, e in terms.items():
            by_ch.setdefault(e.get("chapter", 0), []).append(e.get("term", key))
        for ch in sorted(by_ch):
            mark = yellow("  <- you are here") if cur and cur.chapter == ch else ""
            title = (core.chapter_info(ch) or {}).get("title", "General")
            print()
            print(bold(f"  Chapter {ch}: {title}") + mark)
            for line in _wrap(", ".join(sorted(by_ch[ch], key=str.lower))):
                print(dim("    " + line))
        print()
        return
    word = " ".join(args)
    entry, suggestions = core.lookup(word)
    print()
    if not entry:
        print(yellow(f"  No entry for '{word}'."))
        if suggestions:
            print("  Did you mean: " + ", ".join(cyan(s) for s in suggestions))
        print(dim("  See every word: python3 play.py explain"))
        return
    print(bold(cyan(f"  {entry.get('term', entry['key']).upper()}")) +
          dim(f"   (Chapter {entry.get('chapter', '?')})"))
    rule()
    for line in _wrap(entry.get("simple", "")):
        print("  " + line)
    if entry.get("picture"):
        print()
        print(bold("  Picture it"))
        for line in _wrap(entry["picture"]):
            print("  " + line)
    if entry.get("example"):
        print()
        print(bold("  Example"))
        for line in entry["example"].split("\n"):
            print(dim("   | ") + line)
    if entry.get("trap"):
        print()
        print(yellow(bold("  Watch out")))
        for line in _wrap(entry["trap"]):
            print("  " + line)
    if entry.get("related"):
        print()
        print(dim("  Related: " + ", ".join(entry["related"])))
    print()


def cmd_stuck(args):
    p = core.load_progress()
    m = core.get_mission(args[0] if args else "current", p)
    if m is None:
        print("Nothing to be stuck on: every case is solved.")
        return
    view = core.case_view(m.id, p)
    print()
    print(bold(cyan(f"  STUCK ON CASE {m.n}? Let's get you moving.")) + dim("  (this is free)"))
    rule("=")

    print(bold("  1. What did the tests actually say?"))
    if view["last_fail"]:
        for line in _wrap(view["last_fail"]):
            print(yellow("     " + line))
        print(dim("     Read it slowly. It names the function, what you returned, and what"))
        print(dim("     was expected. The last sentence is usually the clue."))
    else:
        print(dim("     You have not run the tests on this case yet. Run python3 play.py check"))
        print(dim("     first: the message tells you exactly what is wrong."))

    print()
    print(bold("  2. Shrink the problem"))
    print(dim("     Take the tiny example from the message and run just that. Add this to the"))
    print(dim("     BOTTOM of your file, then run the file on its own:"))
    print()
    fn = _first_function(m)
    print("         if __name__ == \"__main__\":")
    if fn:
        print(f"             print({fn}(...))      # put the example's input inside")
    else:
        var = _first_variable(m) or "my_variable"
        print(f"             print({var}, type({var}))      # what is it, really?")
    print()
    rel = m.mission_file.relative_to(core.ROOT)
    runner = ".venv/bin/python" if m.needs else "python3"
    print(f"     then:  {cyan(f'{runner} {rel}')}")

    print()
    print(bold("  3. Look inside while it runs"))
    print(dim("     Put print(...) on the line BEFORE the one you doubt: print the variable,"))
    print(dim("     its type(...), and len(...) if it is a list. Most bugs are a value that is"))
    print(dim("     not what you think it is: a str instead of a number, an empty list, None."))

    words = view.get("glossary") or []
    if words:
        print()
        print(bold("  4. The ideas in this case, in plain English"))
        for w in words:
            print(f"     {yellow(w['term'])}: {w['simple']}")
        print(dim("     More on any of them: python3 play.py explain <word>"))

    print()
    print(bold("  5. Re-read the part of the lesson you skimmed"))
    print(dim("     python3 play.py learn   (the 'trap' sections are usually the answer)"))

    print()
    used, total = view["hints_used"], view["hints_total"]
    print(bold("  6. Still stuck after 20 honest minutes?"))
    if used < total:
        print(dim(f"     python3 play.py hint   gives hint {used + 1} of {total}. It costs 5 XP, and that is fine."))
    else:
        print(dim("     You have seen every hint. Read the solution, close it, and type it from memory."))
    print()


def _first_function(m):
    try:
        src = m.mission_file.read_text()
    except OSError:
        return None
    match = re.search(r"^def\s+(\w+)\s*\(", src, re.M)
    return match.group(1) if match else None


def _first_variable(m):
    try:
        src = m.mission_file.read_text()
    except OSError:
        return None
    match = re.search(r"^([A-Za-z_]\w*)\s*=", src, re.M)
    return match.group(1) if match else None


# --------------------------------------------------------------- admin

def cmd_reset(args):
    if "--yes" not in args:
        print(red("  This wipes all XP, streaks and badges (your code files stay)."))
        print("  Run: python3 play.py reset --yes")
        return
    core.reset_progress()
    print(green("  Progress reset. Fresh start."))


def _run_src(m, src, with_solution_files=True):
    """Run a mission's check against arbitrary source text.

    For multi-file cases the reference versions of the OTHER files are swapped
    in for the duration of the run, and the student's own files are always
    put back afterwards, even if something crashes.
    """
    tmp = m.dir / "_selftest_tmp.py"
    tmp.write_text(src.strip("\n") + "\n")
    backups = {}
    try:
        if with_solution_files:
            for name, sol in m.solution_files.items():
                f = m.dir / name
                backups[name] = f.read_text() if f.exists() else None
                f.write_text(sol.strip("\n") + "\n")
        return core.run_check(m, tmp)
    finally:
        tmp.unlink(missing_ok=True)
        for name, original in backups.items():
            f = m.dir / name
            if original is None:
                f.unlink(missing_ok=True)
            else:
                f.write_text(original)


def cmd_selftest(args):
    """Content QA. For every case:
      - the reference solution passes the hidden tests
      - the untouched starter FAILS (otherwise there is nothing to do)
      - it has review questions and a predict round
      - every alternative method is honest: the plain solution does not earn
        it for free, and its worked example both passes and earns it
    """
    bad = 0
    ms = core.load_missions(refresh=True)
    for folder, err in core.LOAD_ERRORS.items():
        print(f"{red('FAIL')}     {folder}  (case.py would not load)")
        print(f"       {red('-')} {err}")
        bad += 1
    skipped = 0
    for m in ms:
        missing = m.missing_needs()
        if missing:
            print(f"{yellow('SKIP')} {m.n:>2}. {m.id}" + dim(f"  (needs {', '.join(missing)})"))
            skipped += 1
            continue
        problems = []
        ok, msg = _run_src(m, m.solution)
        if not ok:
            problems.append(f"solution fails: {msg}")
        starter_ok, _ = core.run_check(m, m.mission_file)
        if starter_ok:
            problems.append("starter passes untouched")
        if not m.review_items:
            problems.append("no review questions")
        if not m.predict:
            problems.append("no predict round")
        for v in m.variants:
            if v.get("core"):
                # The case's intended method: the plain solution SHOULD earn it.
                if not core.variant_matches(v, m.solution):
                    problems.append(f"core method '{v['id']}' is not earned by the solution")
                continue
            if core.variant_matches(v, m.solution):
                problems.append(f"variant '{v['id']}' is earned by the plain solution")
            ex = v.get("example")
            if not ex:
                problems.append(f"variant '{v['id']}' has no worked example")
                continue
            ok_ex, msg_ex = _run_src(m, ex)
            if not ok_ex:
                problems.append(f"variant '{v['id']}' example fails tests: {msg_ex}")
            if not core.variant_matches(v, ex):
                problems.append(f"variant '{v['id']}' example does not earn the method")
            for other in m.variants:
                if other is not v and other.get("core") and core.variant_matches(other, ex):
                    problems.append(f"variant '{v['id']}' example also earns core '{other['id']}'")
        status = green("OK  ") if not problems else red("FAIL")
        meth = dim(f"  ({len(m.variants)} methods)") if m.variants else ""
        print(f"{status} {m.n:>2}. {m.id}{meth}")
        for pr in problems:
            print(f"       {red('-')} {pr}")
        bad += bool(problems)
    print()
    total_v = sum(len(m.variants) for m in ms)
    skip_note = f", {skipped} skipped (libraries not installed)" if skipped else ""
    print(f"{len(ms)} cases, {total_v} alternative methods checked, "
          f"{bad} case(s) with problems{skip_note}.")
    sys.exit(1 if bad else 0)


def cmd_doctor(args):
    """Is my setup OK? Which Python is running, and which libraries can it see?"""
    import importlib.util
    import platform
    print()
    print(bold(cyan("  VIDYA DOCTOR")))
    rule("=")
    venv = core.ROOT / ".venv"
    inside = sys.prefix != getattr(sys, "base_prefix", sys.prefix)
    print(f"  Python        {platform.python_version()}  ({sys.executable})")
    print(f"  Environment   {'project .venv' if inside else 'system Python'}"
          + ("" if venv.exists() else dim("   (no .venv folder yet)")))
    print()
    print(bold("  Libraries for Chapters 8-14"))
    for name in ("numpy", "pandas", "matplotlib", "scipy", "sklearn"):
        spec = importlib.util.find_spec(name)
        if spec is None:
            print(f"    {red('missing')}  {name}")
            continue
        try:
            mod = __import__(name)
            ver = getattr(mod, "__version__", "")
        except Exception as e:  # installed but broken
            ver = red(f"broken: {type(e).__name__}")
        print(f"    {green('ok     ')}  {name} {dim(ver)}")
    ms = core.load_missions(refresh=True)
    blocked = [m for m in ms if m.missing_needs()]
    print()
    print(f"  Cases         {len(ms)} loaded, {len(ms) - len(blocked)} playable now")
    for folder, err in core.LOAD_ERRORS.items():
        print(red(f"  Broken case   {folder}: {err}"))
    if blocked:
        print()
        print(yellow("  " + core.needs_message(sorted({n for m in blocked for n in m.missing_needs()}))
                     .replace("\n", "\n  ")))
    else:
        print(green("  Everything is ready."))
    print()


def cmd_serve(args):
    from server import main as serve_main
    serve_main()


COMMANDS = {
    "play": cmd_play, "learn": cmd_learn, "check": cmd_check, "hint": cmd_hint,
    "map": cmd_map, "syllabus": cmd_syllabus, "remix": cmd_remix,
    "review": cmd_review, "stats": cmd_stats, "badges": cmd_badges,
    "note": cmd_note, "reset": cmd_reset, "serve": cmd_serve,
    "brief": cmd_brief, "explain": cmd_explain, "stuck": cmd_stuck,
    "doctor": cmd_doctor, "selftest": cmd_selftest, "help": lambda args: print(HELP),
}

HELP = """
  python3 play.py            today's case
  python3 play.py learn      the lesson for the current case
  python3 play.py check      run the hidden tests on your code
  python3 play.py stuck      a free, step-by-step way to get unstuck
  python3 play.py explain X  any word, in plain English (no X: the whole dictionary)
  python3 play.py brief [n]  the plain-English briefing for a chapter
  python3 play.py hint       next hint (3 levels, last one is the solution)
  python3 play.py map        all chapters and cases
  python3 play.py syllabus   the full data science curriculum
  python3 play.py remix [n]  solve a solved case a different way
  python3 play.py review     spaced-repetition questions that are due
  python3 play.py stats      your own learning data
  python3 play.py badges     achievements
  python3 play.py note       write this case up in your own words
  python3 play.py serve      start the local web version
  python3 play.py doctor     check your setup (Python, libraries, cases)
  python3 play.py reset      wipe progress
"""


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "play"
    args = argv[2:]
    fn = COMMANDS.get(cmd)
    if not fn:
        print(HELP)
        return
    fn(args)
