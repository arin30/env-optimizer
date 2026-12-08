"""`envopt ui`: a local page that draws the scan as a disk map and removes what the user ticks."""
import json
import os
import platform
import secrets
import sys
import threading
import time
import traceback
import webbrowser
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib import resources

from . import __version__, cli
from .core import HOME

MAX_BODY = 1 << 20


class App:
    def __init__(self, roots, stale_days, scan=cli.scan, execute=cli.execute):
        self.lock = threading.Lock()
        self.token = secrets.token_urlsafe(24)
        self.roots, self.stale_days = roots, stale_days
        self.items, self.cleared, self.failed = [], set(), set()
        self.phase, self.progress, self.log = "idle", [0, 0], []
        self.freed, self.error, self.scanned_at = 0, "", 0.0
        self._scan, self._execute = scan, execute
        self.host, self.demo = platform.node(), False
        self.job = None  # progress of the current or last clean

    def state(self):
        with self.lock:
            return {
                "version": __version__, "host": self.host, "demo": self.demo, "home": HOME, "platform": sys.platform,
                "phase": self.phase, "progress": self.progress, "log": self.log[-300:], "error": self.error,
                "roots": self.roots, "staleDays": self.stale_days, "scannedAt": self.scanned_at,
                "freed": self.freed, "job": dict(self.job) if self.job else None, "now": time.time(),
                "items": [dict(asdict(it), id=n, cleared=n in self.cleared, failed=n in self.failed)
                          for n, it in enumerate(self.items)],
            }

    def _say(self, line):
        with self.lock:
            self.log.append(line)

    def _tick(self, n, total, _path):
        with self.lock:
            self.progress = [n, total]

    def _start(self, phase, work):
        with self.lock:
            if self.phase != "idle":
                return False
            self.phase, self.error, self.progress = phase, "", [0, 0]

        def run():
            try:
                work()
            except Exception as e:  # surfaced in the page; the server keeps running
                self._say(traceback.format_exc().strip().splitlines()[-1])
                with self.lock:
                    self.error = f"{phase} failed: {e}"
            finally:
                with self.lock:
                    self.phase = "idle"

        threading.Thread(target=run, daemon=True).start()
        return True

    def start_scan(self, roots, stale_days):
        def work():
            items = self._scan(roots, stale_days, self._say, self._tick)
            with self.lock:
                self.items, self.cleared, self.failed, self.job = items, set(), set(), None
                self.roots, self.stale_days, self.scanned_at = roots, stale_days, time.time()
        return self._start("scan", work)

    def start_clean(self, ids):
        with self.lock:
            picked = [n for n in dict.fromkeys(ids)
                      if 0 <= n < len(self.items) and self.items[n].fix and n not in self.cleared]
            sel = [self.items[n] for n in picked]
        if not sel:
            return False
        ids_of = {id(it): n for n, it in zip(picked, sel)}
        job = {"ids": picked, "total": len(sel), "ok": 0, "failed": 0, "current": None, "action": "",
               "bytes": 0, "doneBytes": 0, "totalBytes": sum(i.size for i in sel),
               "startedAt": time.time(), "itemStartedAt": 0.0, "finishedAt": 0.0}

        def hook(event, item, value):
            n = ids_of[id(item)]
            with self.lock:
                if event == "start":
                    job.update(current=n, bytes=0, itemStartedAt=time.time(),
                               action="delete" if value == cli.RMTREE else " ".join(value))
                elif event == "bytes":
                    job["bytes"] = value
                else:  # done: the parcel turns cleared (or failed) right away, not at the end
                    (self.cleared if value else self.failed).add(n)
                    job["ok" if value else "failed"] += 1
                    job["doneBytes"] += item.size
                    if job["current"] == n:
                        job["current"] = None

        def work():
            try:
                freed, _ = self._execute(sel, self._say, hook)
                with self.lock:
                    self.freed += freed
            finally:
                with self.lock:
                    job.update(current=None, finishedAt=time.time())

        started = self._start("clean", work)
        if started:
            with self.lock:
                self.job = job
        return started


def make_handler(app, page):
    class Handler(BaseHTTPRequestHandler):
        server_version = "envopt"

        def log_message(self, *args):
            pass

        def _send(self, code, body, ctype="application/json; charset=utf-8"):
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; "
                             "style-src 'unsafe-inline'; img-src data:; connect-src 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(data)

        def _allowed(self, need_token):
            port = self.server.server_address[1]
            # Host check stops DNS rebinding; the token header stops other local pages (no CORS preflight answered)
            if self.headers.get("Host") not in (f"127.0.0.1:{port}", f"localhost:{port}"):
                return False
            return not need_token or secrets.compare_digest(self.headers.get("X-Envopt-Token", ""), app.token)

        def do_GET(self):
            path = self.path.split("?")[0]
            if path == "/" and self._allowed(False):
                return self._send(200, page() if callable(page) else page, "text/html; charset=utf-8")
            if path == "/api/state":
                return self._send(200, app.state()) if self._allowed(True) else self._send(403, {"error": "forbidden"})
            self._send(404 if self._allowed(False) else 403, {"error": "not found"})

        def do_POST(self):
            if not self._allowed(True):
                return self._send(403, {"error": "forbidden"})
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n) if 0 < n <= MAX_BODY else b"{}")
            except ValueError:
                return self._send(400, {"error": "bad json"})
            if self.path == "/api/scan":
                roots = body.get("roots", app.roots)
                days = body.get("staleDays", app.stale_days)
                if not (isinstance(roots, list) and all(isinstance(r, str) and os.path.isdir(r) for r in roots)):
                    return self._send(400, {"error": "every folder must exist"})
                if not isinstance(days, int) or not 1 <= days <= 3650:
                    return self._send(400, {"error": "idle days must be 1-3650"})
                ok = app.start_scan([os.path.abspath(r) for r in roots], days)
            elif self.path == "/api/clean":
                ids = body.get("ids")
                if not (isinstance(ids, list) and all(isinstance(i, int) for i in ids)):
                    return self._send(400, {"error": "ids must be a list of numbers"})
                ok = app.start_clean(ids)
            else:
                return self._send(404, {"error": "not found"})
            self._send(202 if ok else 409, {"ok": ok})

    return Handler


def serve(roots, stale_days, port=0, open_browser=True):
    page = resources.files("envopt").joinpath("ui.html").read_bytes()
    app = App(roots, stale_days)
    httpd = ThreadingHTTPServer(("127.0.0.1", port), make_handler(app, page))
    url = f"http://127.0.0.1:{httpd.server_address[1]}/#t={app.token}"
    app.start_scan(roots, stale_days)
    print(f"envopt panel: {url}\nPress Ctrl+C to stop.", flush=True)
    if open_browser:
        webbrowser.open(url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0
