# Vidya Roadmap: Zero to Job-Ready Data Scientist

**12 months, about an hour a day, five days a week.** All 14 chapters (69 cases)
are built. See any chapter with `python3 play.py syllabus <n>`, or its
plain-English briefing with `python3 play.py brief <n>`.

---

## The daily hour

| min | step | why |
|---|---|---|
| 0-5 | **Review** with `play.py review`, if anything is due | so you don't forget last week |
| 5-10 | **Predict**: the case opens with a code-reading puzzle | builds code intuition |
| 10-20 | **Learn**: the lesson, with its real-life analogy | understanding |
| 20-50 | **Build and check**: fill in `mission.py`, run `check` | skill |
| 50-55 | **Remix**, if you solved it: try one alternative method | logic |
| 55-60 | **Note**: write the idea in your own words with `play.py note` | memory |

Short on time? Do only the review and one remix. Never zero twice in a row.

Stuck? Use `stuck` (free), then `explain <word>` (free), then `hint` (costs XP).

---

## The plan

| months | phase | chapters | cases |
|---|---|---|---|
| 1-2 | **Foundations** | 1. First Clues, 2. The Evidence Locker, 3. The Detective's Toolkit | 1-14 |
| 3 | | 4. The Archive, 5. Blueprints | 15-22 |
| 4 | | 6. Patterns in Data (statistics by hand) | 23-28 |
| 5 | | 7. The Database Vault (SQL) | 29-32 |
| 6 | **The stack** | 8. The Array Engine (NumPy) | 33-36 |
| 6-7 | | 9. The Spreadsheet Killer (pandas) | 37-43 |
| 7 | | 10. The Storyteller (charts) | 44-47 |
| 8 | **Science** | 11. The Scientist (inference and A/B tests) | 48-52 |
| 9-10 | **Machine learning** | 12. The Predictor | 53-59 |
| 10-11 | | 13. The Explorer (clustering, PCA, forecasting) | 60-64 |
| 11-12 | **Career** | 14. The Final Case (shipping, testing, interviews, Capstone) | 65-69 |

Chapters 8-14 need the libraries in `requirements.txt` (see the README's Setup section).

## Checkpoints

- **After Chapter 7 (month 5):** you can read most Python, structure a multi-file
  project, explain the core statistics from first principles, and pass a typical
  SQL screen. That is a junior data analyst's skill set.
- **After Chapter 10 (month 7):** you can take a messy export to a clean table and
  an honest four-chart report on your own.
- **After Chapter 13 (month 11):** you can build, cross-validate and explain
  models, avoid leakage, segment customers and forecast demand.
- **After the Capstone:** you have an end-to-end project to put on GitHub. That,
  plus the interview drills, is what gets you hired.

## After the game

1. **Publish the Capstone** as its own public repository, with a README covering
   the question, what you found, how good the model is against its baseline, and
   what you would do next.
2. **Repeat it on a real dataset** from Kaggle or the UCI repository (see
   [RESOURCES.md](RESOURCES.md)).
3. **Write your own cases.** Copy a mission folder and run `python3 play.py selftest`.
   Writing the tests for a concept is one of the best ways to master it.

## Rules that keep you going

- **Missed a day?** Do 15 minutes the next day. Never miss twice in a row.
- **Stuck for more than 20 minutes?** Use `stuck`, then one hint. Never jump straight to the solution.
- **Bored?** Remix a case you have already solved, or skip ahead to the next Boss Case.
- **Monthly check:** can you rebuild last month's Boss Case from a blank file? If
  not, redo it before moving on.
- **`play.py stats` is honest.** If your average hints per case is above 1.5, slow down.
