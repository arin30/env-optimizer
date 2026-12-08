import http.client
import json
import threading
import time
from http.server import ThreadingHTTPServer

import pytest

from envopt import server
from envopt.core import Item


@pytest.fixture
def running():
    removed = []

    def scan(roots, days, log, progress):
        progress(1, 1, "")
        return [Item("cache", "pip", "/x/pip", size=10, fix=["<rmtree>"], status="orphan"),
                Item("runtime", "python", "/x/py", size=5)]  # no fix: must never be removed

    def execute(sel, log, hook):
        for i in sel:
            hook("start", i, ["<rmtree>"])
            hook("bytes", i, i.size)
            removed.append(i.path)
            hook("done", i, True)
        return 10, []

    app = server.App([], 90, scan, execute)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.make_handler(app, b"<html>ok</html>"))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    port = httpd.server_address[1]

    def call(method, path, body=None, token=app.token, host=f"127.0.0.1:{port}"):
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        headers = {"Host": host, "Content-Type": "application/json"}
        if token is not None:
            headers["X-Envopt-Token"] = token
        c.request(method, path, json.dumps(body) if body is not None else None, headers)
        r = c.getresponse()
        return r.status, r.read()

    def wait_idle():
        for _ in range(100):
            if app.phase == "idle":
                return
            time.sleep(0.02)

    yield app, call, wait_idle, removed
    httpd.shutdown()


def test_page_needs_no_token_but_api_does(running):
    app, call, wait_idle, _ = running
    assert call("GET", "/", token=None)[0] == 200
    assert call("GET", "/api/state", token=None)[0] == 403
    assert call("GET", "/api/state", token="wrong")[0] == 403
    assert call("POST", "/api/clean", {"ids": [0]}, token=None)[0] == 403


def test_foreign_host_is_rejected(running):
    _, call, _, _ = running
    assert call("GET", "/", host="evil.example:80")[0] == 403
    assert call("GET", "/api/state", host="evil.example:80")[0] == 403


def test_clean_only_touches_removable_items_from_the_scan(running):
    app, call, wait_idle, removed = running
    assert call("POST", "/api/scan", {"roots": [], "staleDays": 30})[0] == 202
    wait_idle()
    state = json.loads(call("GET", "/api/state")[1])
    assert [i["path"] for i in state["items"]] == ["/x/pip", "/x/py"]
    assert call("POST", "/api/clean", {"ids": [0, 1, 99, -1]})[0] == 202
    wait_idle()
    assert removed == ["/x/pip"]
    state = json.loads(call("GET", "/api/state")[1])
    assert state["items"][0]["cleared"] and not state["items"][1]["cleared"]
    assert state["freed"] == 10
    job = state["job"]
    assert (job["total"], job["ok"], job["failed"], job["current"]) == (1, 1, 0, None)
    assert job["doneBytes"] == 10 and job["finishedAt"] > 0
    assert call("POST", "/api/clean", {"ids": [0]})[0] == 409  # already cleared, nothing to do


def test_bad_input_is_rejected(running):
    _, call, _, _ = running
    assert call("POST", "/api/scan", {"roots": ["/definitely/not/here"]})[0] == 400
    assert call("POST", "/api/scan", {"roots": [], "staleDays": 0})[0] == 400
    assert call("POST", "/api/clean", {"ids": "all"})[0] == 400
