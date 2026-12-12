"""Vidya local web API. Standard library only.

    python3 server.py      then open http://localhost:8000

Serves the JSON API (see API.md) and any frontend you drop into web/.
Binds to 127.0.0.1 only: nothing is exposed to the network or the internet.
"""
from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

if __name__ == "__main__":
    from engine.bootstrap import use_project_venv
    use_project_venv(__file__)   # switch to .venv/ if it exists (for chapters 8-14)

if sys.version_info < (3, 10):
    sys.exit(f"Vidya needs Python 3.10 or newer. You have {sys.version.split()[0]}.")

from engine import achievements, core, review  # noqa: E402

WEB = ROOT / "web"
HOST, PORT = "127.0.0.1", 8000

MIME = {".html": "text/html; charset=utf-8", ".css": "text/css",
        ".js": "text/javascript", ".mjs": "text/javascript",
        ".json": "application/json", ".svg": "image/svg+xml",
        ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".gif": "image/gif", ".ico": "image/x-icon", ".webp": "image/webp",
        ".woff": "font/woff", ".woff2": "font/woff2", ".ttf": "font/ttf",
        ".map": "application/json", ".txt": "text/plain; charset=utf-8"}


# ----------------------------------------------------------- endpoints

def api_state(_q, _b):
    return core.state()


def api_syllabus(_q, _b):
    return core.chapter_view()


def api_case(_q, _b, case_id="current"):
    return core.case_view(case_id)


def api_stats(_q, _b):
    return core.stats()


def api_badges(_q, _b):
    return {"badges": achievements.listing(core.load_progress())}


def api_reviews(_q, _b):
    p = core.load_progress()
    return {"due": review.due(p, core.load_missions())}


def api_check(_q, body):
    return core.submit(body.get("id", "current"), body.get("code"),
                       files=body.get("files"))


def api_predict(_q, body):
    return core.predict(body.get("id", "current"), body.get("answer", ""))


def api_hint(_q, body):
    return core.hint(body.get("id", "current"))


def api_reveal(_q, body):
    key = body.get("key", "")
    return {"key": key, "answer": review.reveal(key, core.load_missions())}


def api_review_answer(_q, body):
    return core.review_answer(body.get("key", ""), bool(body.get("correct")))


def api_note(_q, body):
    return core.write_note(body.get("id", ""), body.get("text", ""))


def api_reset(_q, _b):
    core.reset_progress()
    return {"ok": True, "state": core.state()}


def api_glossary(_q, _b):
    terms = core.load_glossary()
    return {"terms": [{"key": k, **v} for k, v in sorted(terms.items(), key=lambda kv: kv[0])]}


def api_explain(_q, body):
    entry, suggestions = core.lookup(body.get("word", ""))
    return {"found": entry is not None, "entry": entry, "suggestions": suggestions}


def api_briefed(_q, body):
    return core.mark_briefed(int(body.get("chapter", 0)))


GETS = {
    "/api/state": api_state,
    "/api/syllabus": api_syllabus,
    "/api/stats": api_stats,
    "/api/badges": api_badges,
    "/api/reviews": api_reviews,
    "/api/glossary": api_glossary,
}
POSTS = {
    "/api/check": api_check,
    "/api/predict": api_predict,
    "/api/hint": api_hint,
    "/api/review/reveal": api_reveal,
    "/api/review/answer": api_review_answer,
    "/api/note": api_note,
    "/api/reset": api_reset,
    "/api/explain": api_explain,
    "/api/briefed": api_briefed,
}


# -------------------------------------------------------------- server

class Handler(BaseHTTPRequestHandler):
    server_version = "Vidya"

    def log_message(self, *_a):
        pass

    # -- helpers
    def _json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if not n:
            return {}
        try:
            return json.loads(self.rfile.read(n) or b"{}")
        except ValueError:
            return {}

    # -- routes
    def do_GET(self):
        path = urlparse(self.path).path
        try:
            if path in GETS:
                return self._json(GETS[path](None, None))
            if path.startswith("/api/case/"):
                data = api_case(None, None, path[len("/api/case/"):])
                return self._json(data) if data else self._json({"error": "no such case"}, 404)
            if path.startswith("/api/"):
                return self._json({"error": "unknown endpoint"}, 404)
        except Exception as e:
            return self._json({"error": f"{type(e).__name__}: {e}"}, 500)
        return self._static(path)

    def do_POST(self):
        path = urlparse(self.path).path
        body = self._read_body()
        fn = POSTS.get(path)
        if not fn:
            return self._json({"error": "unknown endpoint"}, 404)
        try:
            data = fn(None, body)
        except Exception as e:
            return self._json({"error": f"{type(e).__name__}: {e}"}, 500)
        if data is None:
            return self._json({"error": "no such case"}, 404)
        return self._json(data)

    # -- static frontend
    def _static(self, path):
        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        try:
            target = (WEB / rel).resolve()
            target.relative_to(WEB.resolve())
        except (ValueError, OSError):
            return self._json({"error": "forbidden"}, 403)
        if not target.is_file():
            index = WEB / "index.html"
            if index.is_file() and "." not in Path(rel).name:
                target = index          # single-page app fallback
            elif rel in ("index.html", ""):
                return self._placeholder()
            else:
                return self._json({"error": "not found"}, 404)
        data = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", MIME.get(target.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _placeholder(self):
        s = core.state()
        html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Vidya backend</title><style>
*{{box-sizing:border-box}}body{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;
background:#0b0e14;color:#cbd5e1;margin:0;padding:48px 20px;line-height:1.7}}
.wrap{{max-width:680px;margin:0 auto}}h1{{color:#f8fafc;font-size:24px;margin:0 0 4px}}
.tag{{color:#64748b;font-size:13px}}code{{background:#151a24;color:#7dd3fc;padding:2px 7px;
border-radius:5px;font-size:13px}}a{{color:#7dd3fc}}
.box{{background:#111621;border:1px solid #1f2733;border-radius:10px;padding:18px;margin:22px 0}}
.row{{display:flex;justify-content:space-between;border-bottom:1px solid #1a212c;padding:7px 0}}
.row:last-child{{border:0}}.k{{color:#64748b}}.v{{color:#f1f5f9}}
ul{{padding-left:18px}}li{{margin:5px 0}}</style></head><body><div class="wrap">
<h1>Vidya backend is running</h1>
<div class="tag">The API is live. Drop your frontend into the <code>web/</code> folder and refresh.</div>
<div class="box">
<div class="row"><span class="k">rank</span><span class="v">{s['rank']}</span></div>
<div class="row"><span class="k">xp</span><span class="v">{s['xp']}</span></div>
<div class="row"><span class="k">cases solved</span><span class="v">{s['solved']} / {s['total']}</span></div>
<div class="row"><span class="k">streak</span><span class="v">{s['streak']} days</span></div>
<div class="row"><span class="k">current case</span><span class="v">{s['current_id'] or '-'}</span></div>
</div>
<p>Try the API:</p><ul>
<li><a href="/api/state">/api/state</a> - dashboard</li>
<li><a href="/api/syllabus">/api/syllabus</a> - all 14 chapters</li>
<li><a href="/api/case/current">/api/case/current</a> - the active case</li>
<li><a href="/api/stats">/api/stats</a> - your learning data</li>
<li><a href="/api/badges">/api/badges</a> - achievements</li>
<li><a href="/api/reviews">/api/reviews</a> - spaced repetition due</li>
</ul>
<p class="tag">Full contract: see API.md in the repo.</p>
</div></body></html>"""
        body = html.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    port = PORT
    args = [a for a in sys.argv[1:] if a.isdigit()]
    if args:
        port = int(args[0])
    WEB.mkdir(exist_ok=True)
    try:
        httpd = ThreadingHTTPServer((HOST, port), Handler)
    except OSError:
        sys.exit(f"  Port {port} is already in use (is Vidya already running?).\n"
                 f"  Try another port:  python3 server.py {port + 1}")
    print(f"  Vidya API  ->  http://localhost:{port}")
    print(f"  frontend   ->  {WEB}")
    print("  Ctrl+C to stop")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n  Stopped.")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
