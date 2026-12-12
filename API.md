# Vidya API

The local backend for the Vidya game. Standard-library Python only: there is
nothing to install, no internet connection, no API key and no cost.

```
python3 server.py          # or: python3 play.py serve
open http://localhost:8000
```

- The server listens on **127.0.0.1:8000 only**. Nothing on your network can reach it.
- It serves the JSON API under `/api/...` **and** whatever frontend you put in
  `web/`. Because both share one origin, the frontend calls relative URLs like
  `fetch("/api/state")` and CORS never comes into it.
- The CLI (`play.py`) and the API share the same engine and the same
  `progress.json`. Progress made in one shows up in the other.
- **Real example responses for every endpoint are in
  [`docs/api_samples.json`](docs/api_samples.json).** Regenerate them with
  `python3 tools/make_api_samples.py`.

All request and response bodies are JSON. Errors come back as `{"error": "message"}`
with HTTP 400, 403, 404 or 500. A UI should show the message and carry on.

---

## Reading

### `GET /api/state`
The dashboard.

| field | meaning |
|---|---|
| `rank`, `next_rank` | e.g. `"Analyst"`, `"Investigator"` (`next_rank` is `null` at the top) |
| `xp`, `xp_into_rank`, `xp_for_next` | for the XP bar: `xp_into_rank / xp_for_next` |
| `streak`, `best_streak` | days in a row |
| `solved`, `total` | cases solved / cases built |
| `current_id` | the next unsolved case, or `null` when everything is solved |
| `methods_mastered` | alternative methods earned across all cases |
| `badges` | number of badges earned |
| `reviews_due` | spaced-repetition questions due today |
| `cases[]` | `{id, n, title, chapter, kind, concepts, status, xp_earned, methods_total, methods_mastered}` |

`status` is `"done"`, `"current"` or `"locked"`. `kind` is `"case"`, `"bughunt"` or `"boss"`.

### `GET /api/syllabus`
The full 14-chapter curriculum, with your progress through each chapter.
`{phases: [...], chapters: [...]}`. Each chapter has `n, title, codename, phase,
status, needs (import names, e.g. "sklearn"), summary, topics[], skills[],
project, briefing, built_missions, solved_missions, percent, missions[]`.

`briefing` is the plain-English chapter introduction:
`{plain, picture, why, after, words[]}`. Show it the first time a player
reaches a chapter (see `chapter_briefing_needed` on a case), and resolve each
entry of `words` through `/api/explain`.

### `GET /api/glossary`
`{terms: [{key, term, chapter, simple, picture?, example?, trap?, related[], aliases[]}]}`:
223 plain-English definitions.

### `GET /api/case/{id}`
Everything needed to play one case. `{id}` can be a case id (`02_the_report`),
a number (`2`), or `current`.

| field | meaning |
|---|---|
| `title`, `story`, `chapter`, `kind`, `concepts` | |
| `lesson` | plain text with ASCII layout. Render it in a monospace `<pre>`-style block |
| `code` | the current contents of `mission.py` |
| `files` | `{filename: contents}` for **every editable file**. Usually just `mission.py`; multi-file cases have more |
| `readonly_files` | `{filename: contents}` for given files the player should read but not edit |
| `predict` | `{code, settled, correct, tries, tries_left}`. **`answer` and `explain` appear only once `settled` is true** |
| `hints_used`, `hints_total` | hint progress; the last level is the full solution |
| `attempts` | how many times the tests have been run |
| `status` | `done` / `current` / `locked` |
| `variants[]` | alternative methods: `{id, label, hint, bonus, mastered, core?}` |
| `note` | the player's own notes for this case (markdown), `""` if none |
| `needs`, `needs_missing` | libraries the case uses, and which are not installed. If `needs_missing` is not empty, show setup instructions instead of the editor |
| `last_fail` | the last failing test message for this case, or `null`: the heart of a "Stuck?" panel |
| `chapter_briefing_needed` | `true` the first time the player reaches this chapter: show its briefing first, then call `/api/briefed` |
| `glossary[]` | `{term, simple}` for the ideas in this case: show them in a "Stuck?" or "Words" panel |

### `GET /api/stats`
Your own learning data: solve counts, average hints and attempts, predict
accuracy, methods mastered, badges, notes written, concepts learned.

### `GET /api/badges`
`{badges: [{id, title, desc, icon, xp, earned, earned_at}]}`

### `GET /api/reviews`
`{due: [{key, question, mission_id, mission_title, chapter, concepts, step, due}]}`.
The answer is **not** included: fetch it with `/api/review/reveal`.

---

## Acting

### `POST /api/predict`
`{"id": "01_crime_scene", "answer": "71"}`. Answer the "what does this print?" round.
Matching ignores case and extra spaces. There are 3 tries.

Returns `{correct, settled, tries, tries_left, xp_gained, xp, rank, achievements[]}`,
plus `answer` and `explain` once `settled` is true.

### `POST /api/check`
Save the code, run the hidden tests, and score it. **This is the heart of the game.**

```json
{"id": "02_the_report", "code": "...contents of mission.py..."}
```
Multi-file cases also send the other editable files:
```json
{"id": "19_the_department", "code": "...", "files": {"cleaning.py": "..."}}
```
Only that case's declared editable files can be written. Anything else in
`files` is ignored, including path tricks.

Returns:

| field | meaning |
|---|---|
| `passed`, `message` | pass/fail and a specific, teaching error message |
| `first_solve` | `true` the first time this case passes |
| `xp_solve` | XP for solving (20, minus 5 per hint used, minimum 5) |
| `xp_methods` | XP from alternative methods unlocked by THIS code |
| `xp_badges` | XP from badges unlocked by this check |
| `xp_gained` | the total of the three above. **Show the parts once each, not the total plus the parts** |
| `xp`, `rank`, `rank_up` | new totals; `rank_up` is `{from, to}` or `null` |
| `achievements[]` | newly earned badges |
| `variants_earned[]` | methods mastered by this code |
| `variants_remaining[]` | methods still available: show these as **"Same case, different brain"** |
| `next_case_id` | where to go next (`null` when everything is solved) |
| `attempts` | run count for this case |

**Remixing:** posting new code to an already-solved case gives no solve XP
again, but awards any newly satisfied alternative method. That is how
"solve it a different way" works in the web UI.

### `POST /api/hint`
`{"id": "..."}` reveals the next hint. Returns `{level, total, text, is_solution,
xp_cost, already_solved}`. When `is_solution` is true, `text` is the full
solution: show it with a warning to read it, close it, then type it from memory.

### `POST /api/review/reveal`
`{"key": "01_crime_scene:0"}` returns `{key, answer}`.

### `POST /api/review/answer`
`{"key": "...", "correct": true}` is self-graded. A correct answer widens the gap
(1, 3, 7, 16, then 35 days); a wrong one brings it back tomorrow. Returns
`{correct, next_due, gap_days, step, xp_gained, xp, achievements[]}`.

### `POST /api/note`
`{"id": "...", "text": "in my own words..."}` saves to `notes/<id>.md`.
Returns `{ok, path, achievements[]}`.

### `POST /api/explain`
`{"word": "p value"}` looks up one term. It is forgiving: case, punctuation,
aliases and American spellings all match. Returns `{found, entry, suggestions[]}`.

### `POST /api/briefed`
`{"chapter": 9}` marks a chapter's briefing as seen. Returns `{ok, briefed[]}`.

### `POST /api/reset`
`{}` wipes all progress (XP, streaks, badges). Code files are kept.
Returns `{ok, state}`. **Confirm with the player before calling this.**

---

## Rules a frontend must respect

1. Never show the predict answer until `predict.settled` is true. The API
   enforces this; please do not work around it.
2. Show the solution only when `/api/hint` returns `is_solution: true`.
3. Show `variants_remaining` after every successful check. Re-solving one case
   several ways is the core learning loop, not a side feature.
4. Show each XP part once: the solve XP, then each method, then each badge.
5. Render `lesson` in monospace with whitespace preserved: it uses ASCII layout.
6. Offer help in the same order as the terminal: a free "Stuck?" panel built from
   `last_fail` and `glossary`, then the dictionary, and only then a hint (which costs XP).

Charts (Chapter 10) are drawn off-screen by the server and inspected by the tests;
they are not returned through the API. Players see them by running a case's
`mission.py` directly, which writes a `preview.png`.
