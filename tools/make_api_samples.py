"""Capture REAL responses from the Vidya API into docs/api_samples.json.

Frontend builders (and AI app builders) cannot reach your laptop's server from
their preview, so they need sample data to build against. This script makes that
data from the real server, so the samples can never drift from the real API.

It runs on a throwaway COPY of the repo: your progress and code are untouched.

    python3 tools/make_api_samples.py
"""
import datetime
import json
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "docs" / "api_samples.json"

SCRIPT = r'''
import datetime, json, sys, threading, time, urllib.request, urllib.error
sys.path.insert(0, ".")
import server
port = int(sys.argv[1])
srv = server.ThreadingHTTPServer(("127.0.0.1", port), server.Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
time.sleep(0.2)
B = f"http://127.0.0.1:{port}"
def get(p): return json.load(urllib.request.urlopen(B + p))
def post(p, d):
    r = urllib.request.Request(B + p, data=json.dumps(d).encode(), method="POST")
    return json.load(urllib.request.urlopen(r))

out = {}
out["GET /api/state  (brand new player)"] = get("/api/state")
out["GET /api/case/current  (case 1, before the predict round)"] = get("/api/case/current")
out["POST /api/predict  wrong answer"] = post("/api/predict", {"id": "01_crime_scene", "answer": "8"})
out["POST /api/predict  right answer (now settled: answer + explain included)"] = post(
    "/api/predict", {"id": "01_crime_scene", "answer": "71"})
out["POST /api/check  failing code"] = post("/api/check", {"id": "01_crime_scene", "code": "suspect_name = None\n"})
out["POST /api/hint  level 1"] = post("/api/hint", {"id": "01_crime_scene"})
good1 = 'suspect_name = "Rao"\nitems_missing = 3\nprice_each = 2.5\nshop_was_locked = True\n'
out["POST /api/check  first solve (earns a badge)"] = post("/api/check", {"id": "01_crime_scene", "code": good1})
good2 = ('suspect = "Rao"\nitems = 3\nprice = 2.5\ntotal = items * price\n'
         'report = f"Suspect {suspect}: {items} items missing, loss {total}"\n')
out["POST /api/check  solve, with alternative methods still to try"] = post(
    "/api/check", {"id": "02_the_report", "code": good2})
remix = ('suspect = "Rao"\nitems = 3\nprice = 2.5\ntotal = items * price\n'
         'report = "Suspect {}: {} items missing, loss {}".format(suspect, items, total)\n')
out["POST /api/check  REMIX of a solved case (method mastered)"] = post(
    "/api/check", {"id": "02_the_report", "code": remix})
for _ in range(2):
    post("/api/hint", {"id": "03_alibi"})
out["POST /api/hint  final level (the full solution)"] = post("/api/hint", {"id": "03_alibi"})
out["GET /api/case/19_the_department  (multi-file case)"] = get("/api/case/19_the_department")
out["POST /api/note"] = post("/api/note", {"id": "01_crime_scene", "text": "A variable is a labelled jar."})

p = json.load(open("progress.json"))
today = datetime.date.today().isoformat()
for k in p["review"]:
    p["review"][k]["due"] = today
json.dump(p, open("progress.json", "w"))
due = get("/api/reviews")
out["GET /api/reviews  (questions due)"] = due
key = due["due"][0]["key"]
out["POST /api/review/reveal"] = post("/api/review/reveal", {"key": key})
out["POST /api/review/answer"] = post("/api/review/answer", {"key": key, "correct": True})
gl = get("/api/glossary")
out["GET /api/glossary  (first 5 of %d terms shown)" % len(gl["terms"])] = {"terms": gl["terms"][:5]}
out["POST /api/explain  found"] = post("/api/explain", {"word": "p value"})
out["POST /api/explain  not found (suggestions)"] = post("/api/explain", {"word": "regresion"})
out["POST /api/briefed"] = post("/api/briefed", {"chapter": 1})
out["GET /api/state  (after a few cases)"] = get("/api/state")
out["GET /api/stats"] = get("/api/stats")
out["GET /api/badges"] = get("/api/badges")
out["GET /api/syllabus"] = get("/api/syllabus")
try:
    urllib.request.urlopen(B + "/api/case/does_not_exist")
except urllib.error.HTTPError as e:
    out["GET /api/case/does_not_exist  (HTTP 404)"] = json.load(e)
srv.shutdown()
json.dump(out, open("api_samples.json", "w"), indent=2)
'''


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    tmp = Path(tempfile.mkdtemp(prefix="vidya_samples_"))
    try:
        copy = tmp / "repo"
        shutil.copytree(REPO, copy, ignore=shutil.ignore_patterns(
            "progress.json", "notes", "__pycache__", ".git", "web", ".venv", "node_modules"))
        (copy / "_capture.py").write_text(SCRIPT)
        subprocess.run([sys.executable, "_capture.py", str(free_port())], cwd=copy, check=True)
        OUT.parent.mkdir(exist_ok=True)
        data = json.loads((copy / "api_samples.json").read_text())
        data = {"_about": ("Real responses captured from the Vidya API on "
                           f"{datetime.date.today().isoformat()} by tools/make_api_samples.py. "
                           "Use them as mock data while building a frontend."), **data}
        OUT.write_text(json.dumps(data, indent=2))
        print(f"Wrote {len(data) - 1} sample responses to {OUT.relative_to(REPO)} "
              f"({OUT.stat().st_size // 1024} KB)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
