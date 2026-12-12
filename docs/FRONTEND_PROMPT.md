# Prompt for the AI app builder

**How to use this:** copy everything inside the box below into your AI app
builder. Then paste the contents of `API.md`, and attach (or paste)
`docs/api_samples.json`. When the frontend looks right, export the built static
files into this repo's `web/` folder and run `python3 server.py`.

---

```text
Build the web frontend for "Vidya: The Data Detective Agency", a game that
teaches Python and data science. The player solves "cases": each case is a
short coding mission with a story, a lesson, a "predict the output" puzzle, a
code file to complete, and hidden tests. The backend ALREADY EXISTS and is
finished. You are building only the frontend, and it must talk to that backend
exactly as specified. Do not invent endpoints or fields.

=====================================================================
1. HARD TECHNICAL CONSTRAINTS (non-negotiable)
=====================================================================
- Output must be STATIC FILES: an index.html plus JS/CSS/assets. If you use
  React/Vite, the deliverable is the production build folder (dist/).
- It must work 100% OFFLINE. No CDN links, no Google Fonts, no external
  images, no analytics, no external API calls of any kind. Use a system font
  stack. Bundle every dependency into the build.
- NO AI calls and NO API keys anywhere. The backend does all the work.
- All data comes from the backend on the SAME ORIGIN using RELATIVE URLs, e.g.
  fetch("/api/state"). Never hard-code a host or port.
- Use HASH routing (#/case/02_the_report) so any static server works.
- Put every network call in ONE module (api.js / api.ts) with one function per
  endpoint. Nothing else in the app calls fetch directly.

=====================================================================
2. MOCK MODE (so you can build it in your preview)
=====================================================================
Your preview cannot reach my backend. So in api.js: if a request fails with a
network error, fall back to MOCK DATA taken from the attached
api_samples.json (keys like "GET /api/state  (after a few cases)"). Show a
small, dismissible "Mock data" pill in the corner while in mock mode. Mock
POSTs should return the matching sample. When the real backend is present,
mock mode must switch off automatically, with no code change.

=====================================================================
3. THE API (see API.md for every field)
=====================================================================
GET  /api/state              dashboard: rank, xp bar, streak, cases[]
GET  /api/syllabus           14 chapters (built + planned) with progress
GET  /api/case/{id}          one case ({id} may be "current")
GET  /api/stats              the player's learning analytics
GET  /api/badges             all badges, earned or not
GET  /api/reviews            spaced-repetition questions due today
GET  /api/glossary           223 plain-English definitions
POST /api/explain            {word}                 look up one term
POST /api/briefed            {chapter}              mark a chapter briefing as seen
POST /api/predict            {id, answer}
POST /api/check              {id, code, files?}   run the hidden tests
POST /api/hint               {id}
POST /api/review/reveal      {key}
POST /api/review/answer      {key, correct}
POST /api/note               {id, text}
POST /api/reset              {}   (always confirm first)

=====================================================================
4. SCREENS
=====================================================================
A. DASHBOARD (home)
   - Rank badge and an XP progress bar: xp_into_rank / xp_for_next, with
     "next: <next_rank>". Handle next_rank = null (top rank).
   - Stat tiles: streak (and best), cases solved/total, methods mastered,
     badges, reviews due.
   - A big "Continue: Case N: <title>" card for current_id. If current_id is
     null, celebrate that everything built is solved.
   - If reviews_due > 0, a clear "Review now" call to action.

B. CASE MAP
   - From /api/syllabus: chapters grouped by phase. Each chapter shows title,
     codename, a progress bar (solved_missions/built_missions) and its cases.
   - Each case shows status (done / current / locked), kind (a "Bug Hunt" or
     "Boss Case" tag), and methods_mastered/methods_total as small stars.
   - Chapters with status "planned" appear greyed out, listing their topics and
     any "needs" (pip packages), so the player sees the whole journey ahead.
   - Locked cases can be opened to read, but present the current case as the
     next step.

C. CASE VIEW (the main screen; design this one most carefully)
   Layout: story and lesson on one side, code on the other (stacked on mobile).
   1. Header: "CASE N: title", chapter, concept chips, kind tag.
   2. Story: short narrative, styled like a case-file note.
   3. Predict round (when present): show predict.code in a code block and ask
      "What does this print? Think, don't run it." Input plus submit, and show
      tries_left. NEVER show the answer until predict.settled is true. Then
      show answer and explain. Once settled, collapse it to a summary.
   4. Lesson: render `lesson` as monospace with whitespace preserved (it
      uses ASCII layout). Collapsible.
   5. Code editor: one TAB PER FILE in `files` (mission.py first). Also show
      `readonly_files` as read-only tabs marked "given: read, don't edit".
      Use a bundled code editor (e.g. CodeMirror 6 with Python highlighting)
      or a textarea with line numbers, monospace, and Tab = 4 spaces.
      Remember unsaved edits per case in localStorage.
   6. "Run checks" button (also Ctrl/Cmd+Enter) -> POST /api/check with
      code = files["mission.py"] and files = the other editable files.
      Show a loading state.
   7. Result panel:
      - FAIL: the `message` in a calm, readable "not yet" style. Tests teach:
        make the message prominent. Show the attempt count.
      - PASS: a satisfying "CASE SOLVED" stamp. Show xp_solve, then each
        variants_earned (+bonus), then each achievements badge (+xp), each
        listed ONCE. Do not also add xp_gained on top. If rank_up, show a
        rank-up moment. Then "Next case" (next_case_id).
      - ALWAYS on pass, if variants_remaining is not empty, show a panel titled
        "SAME CASE, DIFFERENT BRAIN", listing each remaining method's label,
        hint and +bonus, with the encouragement: "Rewrite your solution this
        way and run the checks again." This loop is the heart of the game.
   8. Hints: a "Hint (n/total)" button -> POST /api/hint. Warn that hints cost
      XP before solving. If is_solution is true, show the solution with:
      "Read it, understand WHY, then close it and type it yourself."
   9. Notes: a small editor -> POST /api/note. Prompt: "Explain this in your
      own words. Copying the lesson does nothing."
  10. "Stuck?" panel (FREE, offer it BEFORE hints): show last_fail (the last
      test message), a short checklist (shrink the problem, print the value and
      its type, re-read the lesson's trap section), and the case's glossary[]
      terms with their plain-English meaning. Clicking a term opens the dictionary.
  11. If needs_missing is not empty, replace the editor with friendly setup
      instructions (the commands are in the README's Setup section).
  12. If chapter_briefing_needed is true, show the CHAPTER BRIEFING screen first
      (from /api/syllabus: briefing.plain, picture, why, after, words), then call
      POST /api/briefed and continue to the case.

H. DICTIONARY
   Search box -> POST /api/explain (forgiving: aliases, spelling, case). Show
   term, simple, picture, example (monospace), trap (highlighted as "Watch out")
   and related terms as links. With an empty search, list every term grouped
   by chapter from GET /api/glossary.

D. REVIEW (spaced repetition)
   Flashcards from /api/reviews: show the question, a "Show answer" button
   (POST /api/review/reveal), then "Got it" / "Not yet" (POST
   /api/review/answer). Show "next time in N days". End with a summary.

E. STATS
   From /api/stats: tiles and simple bar charts (no chart CDN: inline SVG or
   a bundled library). Include predict accuracy, average hints per case, and
   methods mastered/available. Show concepts_learned as chips.

F. BADGES
   A grid. Earned badges in full colour with the date earned. Unearned ones
   dimmed but readable, so the player sees what to aim for.

G. SETTINGS
   Light/dark/system theme, reduce motion, and "Reset progress" (type RESET to
   confirm) -> POST /api/reset.

=====================================================================
5. VISUAL DESIGN
=====================================================================
Mood: a modern detective agency's case files. Confident, calm and polished:
something you'd be proud to show someone. Not a cartoon, and not a
corporate dashboard.
- Dark theme by default, with a full light theme. Every colour is a CSS
  variable on :root, overridden per theme.
- Palette: deep ink/navy surfaces, warm "paper" off-white for case notes,
  an amber evidence-tag accent, a muted green for pass, and a stamp red used
  sparingly for "not yet" (never alarming).
- Typography: system UI font for interface text; a monospace stack for code,
  lessons and the predict box; one restrained display treatment for case
  titles (letter-spaced small caps works well).
- Motion: short and purposeful. A stamp animation on "CASE SOLVED", an XP
  counter that ticks up, a brief rank-up moment. Respect
  prefers-reduced-motion.
- Fully responsive down to 360px wide. On mobile the case view stacks: story,
  then predict, then lesson, then code, then result.
- Accessible: keyboard navigable, visible focus rings, WCAG AA contrast,
  aria-live for test results, and buttons that are real <button>s.

=====================================================================
6. BEHAVIOUR DETAILS
=====================================================================
- After any action that returns xp/rank/achievements, refresh the header
  stats so the numbers never go stale.
- Every error ({"error": "..."}) shows as a non-blocking toast. The app never
  white-screens.
- Show empty states for no reviews due, no badges yet, and all cases solved.
- Never cache API responses (the backend sends no-store).

=====================================================================
7. DELIVERABLE
=====================================================================
A static build that works when its files are placed in a folder named web/
and served at http://localhost:8000/ by my existing server. Include a short
README listing how to build it and which file is the entry point.
```

---

## Checklist before you export

Open it in the builder's preview (mock mode) and confirm:

- [ ] The "Mock data" pill shows in the preview
- [ ] The predict answer is hidden until you have used all tries or got it right
- [ ] Case 19 shows **two** editable tabs (`mission.py`, `cleaning.py`) and a read-only `stats_tools.py`
- [ ] After a pass, **"Same case, different brain"** appears with the remaining methods
- [ ] XP on a pass is listed once per part (solve, methods, badges), not doubled
- [ ] The lesson keeps its spacing (monospace)
- [ ] A new chapter opens with its briefing screen
- [ ] The free "Stuck?" panel appears before the hint button and shows the last test message
- [ ] The dictionary search finds "p value", "dataframe" and "overfit"
- [ ] Nothing loads from the internet (try it with Wi-Fi off)

## Wiring it up (my side)

1. Put the exported files in `web/` so that `web/index.html` exists.
2. Run `python3 server.py` and open http://localhost:8000.
3. The "Mock data" pill should disappear: you are on the real backend.
4. If anything does not line up, paste the frontend's `api.js` here and I will fix it.
