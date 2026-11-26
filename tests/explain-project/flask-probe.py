"""Run with the pinned Flask checkout first on PYTHONPATH."""
from flask import Flask, request

app = Flask(__name__)
events = []


@app.before_request
def before():
    events.append("before")
    if request.args.get("stop"):
        return "short", 202


@app.get("/")
def index():
    events.append("view")
    return "view"


@app.after_request
def after(response):
    events.append("after")
    response.headers["X-Probe"] = "after"
    return response


client = app.test_client()
for url, expected in [
    ("/", (200, "view", ["before", "view", "after"])),
    ("/?stop=1", (202, "short", ["before", "after"])),
    ("/missing?stop=1", (202, "short", ["before", "after"])),
]:
    events.clear()
    r = client.get(url)
    assert (r.status_code, r.get_data(as_text=True), events) == expected
    assert r.headers["X-Probe"] == "after"

events.clear()
with app.test_request_context("/?stop=1"):
    assert request.url_rule is not None
    assert not events
assert not events
print("PASS: normal dispatch, short-circuit, response hooks, routing-error precedence, context-only scope")
