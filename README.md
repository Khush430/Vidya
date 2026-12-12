# Vidya: The Data Detective Agency

**Learn Python and data science by solving cases.** It's a game you play in the
terminal (or a browser), with a story, puzzles, hidden tests, XP, ranks, badges
and spaced repetition. It runs from your first `print()` all the way to machine
learning, A/B testing and shipping a model.

- **69 playable cases in 14 chapters**: Python, data structures, files, OOP,
  statistics, SQL, NumPy, pandas, charts, experiments, machine learning,
  clustering and forecasting, and deployment.
- **128 alternative methods.** Every solved case can be re-solved a different
  way for bonus XP. That is where real logic grows.
- **Explanations whenever you need them**: a plain-English briefing before each
  chapter, a lesson before each case, a 223-word dictionary (`explain`), and a
  free step-by-step `stuck` helper.
- **Offline and free.** Chapters 1-7 need nothing but Python. Chapters 8-14 need
  five free libraries, installed once.

```bash
python3 play.py
```

---

## Setup

**Chapters 1-7:** Python 3.10 or newer. Nothing else.

**Chapters 8-14:** install the libraries once into the project's own private
environment. It needs internet once, about 350 MB, and touches nothing else on
your computer:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

After that, `python3 play.py` uses it automatically. Run `python3 play.py doctor`
any time to check your setup.

## How a case works

```
CHAPTER 9 BRIEFING                           <- what this chapter is, why it matters, the words you will meet
CASE 39: The Messy Spreadsheet               <- a story with a reason to care
  PREDICT ROUND   what does this print?      <- read code before you write it
  python3 play.py learn                      <- a short lesson with a real-life analogy
  open missions/39_messy_spreadsheet/mission.py   <- fill in the gaps
  python3 play.py check                      <- hidden tests with messages that teach
  CASE SOLVED! +20 XP
  SAME CASE, DIFFERENT BRAIN                 <- now solve it another way
    - Strip £ and commas with ONE regex      +10 XP
    - Write clean() as one .pipe(...) chain  +15 XP
```

**Stuck?** Work down this ladder:

1. `python3 play.py stuck` (free): shows what the tests said, how to shrink the
   problem, and the case's ideas in plain English.
2. `python3 play.py explain <word>` (free): any term, in plain English.
3. `python3 play.py hint` (costs XP): a nudge, then a strong hint, then the full solution.

## Commands

| command | what it does |
|---|---|
| `python3 play.py` | today's case (and a chapter briefing when you start a new chapter) |
| `python3 play.py learn` | the lesson for the current case |
| `python3 play.py check` | run the hidden tests on your code |
| `python3 play.py stuck` | a free, step-by-step way to get unstuck |
| `python3 play.py explain [word]` | the dictionary: one word, or every word by chapter |
| `python3 play.py brief [n]` | the plain-English briefing for a chapter |
| `python3 play.py hint` | the next hint (the last one is the solution) |
| `python3 play.py remix [n]` | re-solve a solved case a different way |
| `python3 play.py review` | spaced-repetition questions that are due |
| `python3 play.py map` | every chapter and case, with progress |
| `python3 play.py syllabus [n]` | the curriculum |
| `python3 play.py stats` | your own learning data |
| `python3 play.py badges` | achievements |
| `python3 play.py note` | write the concept up in your own words |
| `python3 play.py doctor` | check Python, libraries and cases |
| `python3 play.py serve` | the local web version at http://localhost:8000 |

## The curriculum

| | Chapter | Cases | You learn |
|---|---|---|---|
| **Phase 1** | 1. First Clues | 1-5 | variables, types, if/else, loops, functions, debugging |
| *pure Python* | 2. The Evidence Locker | 6-10 | lists, dicts, sets, tuples, zip, comprehensions |
| | 3. The Detective's Toolkit | 11-14 | functions, sorting with keys, boolean logic. **Boss: a data pipeline** |
| | 4. The Archive | 15-19 | files, CSV, JSON, exceptions, **how Python files connect** |
| | 5. Blueprints | 20-22 | classes, inheritance, magic methods. **Boss: system design** |
| | 6. Patterns in Data | 23-28 | statistics and regression by hand. **Boss: Simpson's paradox** |
| | 7. The Database Vault | 29-32 | SQL, JOINs, window functions. **Boss: business questions** |
| **Phase 2** | 8. The Array Engine | 33-36 | NumPy, vectorisation, broadcasting, missing data. **Boss: no-loop rebuild** |
| *the stack* | 9. The Spreadsheet Killer | 37-43 | pandas: filter, clean, groupby, merge, reshape, dates. **Boss: messy grocery export** |
| | 10. The Storyteller | 44-47 | matplotlib, choosing charts, honest charts. **Boss: why did sales drop?** |
| **Phase 3** | 11. The Scientist | 48-52 | sampling, intervals, tests, permutation, A/B tests. **Boss: the experiment memo** |
| *science & ML* | 12. The Predictor | 53-59 | scikit-learn, classification, trees, CV, leakage, pipelines, imbalance. **Boss: demand forecast** |
| | 13. The Explorer | 60-64 | k-means by hand, segmentation, PCA, forecasting. **Boss: segment then forecast** |
| **Phase 4** | 14. The Final Case | 65-69 | saving models, APIs, mutation testing, interview drills. **Capstone: end to end** |

## How the game teaches

- **Predict before you code.** Every case opens by asking what some code will print.
- **Messages that teach.** A failing test says *why*. For example: "0 and False
  are real values, not missing. `if v` deletes them."
- **Build it, then earn the shortcut.** Statistics, k-means, cross-validation and
  regression are built by hand and checked against the real libraries. Using the
  library becomes a remix you unlock.
- **Same case, different brain.** Re-solving one problem several ways builds
  more understanding than three new problems would.
- **Traps on purpose.** Mutable defaults, `NOT IN` with a NULL, Copy-on-Write in
  pandas, a truncated chart axis, peeking at A/B tests, feature selection that
  leaks, a "perfect" model built on a leaky feature. Each one is a real bug that
  real people ship.
- **Honest numbers.** Every model is compared with a baseline, and every
  cleaning step reports what it removed.
- **Spaced repetition.** Solved cases come back as review questions after 1, 3,
  7, 16 and 35 days.

## The web version

`python3 server.py` (or `python3 play.py serve`) starts a local API on
http://localhost:8000. It uses the same engine and the same progress as the
terminal game, and listens on `127.0.0.1` only.

- [API.md](API.md) describes every endpoint.
- [docs/api_samples.json](docs/api_samples.json) holds real responses to build a
  frontend against (regenerate with `python3 tools/make_api_samples.py`).
- [docs/FRONTEND_PROMPT.md](docs/FRONTEND_PROMPT.md) is a ready-made prompt for
  an AI app builder.

The finished web app is already built into `web/`, so just run
`python3 server.py` and open http://localhost:8000. Its source code is in
[frontend/](frontend/README.md); you only need Node.js if you want to change it.

## Project layout

```
play.py                  the terminal game (switches to .venv automatically)
server.py                the local web API, and the host for a frontend in web/
requirements.txt         libraries for Chapters 8-14
engine/
    core.py              missions, progress, checking, scoring: the single source of truth
    cli.py               the terminal interface
    achievements.py      badges
    review.py            spaced repetition
    bootstrap.py         uses .venv when it exists
curriculum/
    syllabus.json        14 chapters, with their briefings
    glossary.json        223 plain-English definitions (play.py explain)
missions/
    01_crime_scene/
        case.py          story, lesson, hidden tests, hints, alternative methods
        mission.py       YOUR file
    ...69 cases
notes/                   your own write-ups (play.py note)
docs/                    API samples and the frontend builder prompt
tools/                   developer tools
progress.json            your XP, streaks and badges (created when you play)
```

## Writing your own cases

A case is a folder in `missions/` with two files: `mission.py` (the starter, with
gaps) and `case.py` (`META`, `LESSON`, `SOLUTION` and `check(m, t)`). Copy any
folder and edit it. A case that needs a library lists it in `META["needs"]`.

```bash
python3 play.py selftest
```

The content checker verifies every case: the solution passes, the starter fails,
and every alternative method has a worked example that both passes the tests and
earns the method, while the plain solution does not earn it for free. A broken
`case.py` never crashes the game: it is skipped and reported.

## Honesty notes

- The hidden tests live in `case.py`, which you can open. Nothing stops you
  reading the answers except you. Don't: the struggle *is* the learning.
- Your solutions are saved in each `mission.py`. If you publish this repo, they
  go with it.
- `progress.json` and `.venv/` are git-ignored.
