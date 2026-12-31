"""Open pages learn about changes: the counter, the stream and who reports what."""

import asyncio
import json

from fastapi.testclient import TestClient

from fundament.changes import Changes, topics_for

from ordnung.app import ROUTE_TOPICS

from test_api import client, login  # noqa: F401  (fixture)
from test_mcp import API, call


def _collect(changes: Changes, last_id: str | None, rounds: int) -> list[str]:
    """Run the stream for a few rounds, as a page would see it."""
    async def run():
        out, left = [], [rounds]

        async def gone():
            left[0] -= 1
            return left[0] <= 0
        async for chunk in changes.stream(last_id, gone):
            out.append(chunk)
        return out
    return asyncio.run(run())


def _events(chunks: list[str]) -> list[tuple[str, dict]]:
    found = []
    for chunk in chunks:
        lines = dict(line.split(": ", 1) for line in chunk.strip().split("\n") if ": " in line and not line.startswith(":"))
        if "event" in lines:
            found.append((lines["event"], json.loads(lines["data"])))
    return found


def test_topics_for_paths():
    assert topics_for("/api/documents/abc/move", ROUTE_TOPICS) == ("docs",)
    assert topics_for("/api/inbox/k1/file", ROUTE_TOPICS) == ("inbox", "docs")
    assert topics_for("/api/areas", ROUTE_TOPICS) == ("docs",)
    assert topics_for("/api/rules/r1", ROUTE_TOPICS) == ("settings",)
    for quiet in ("/api/login", "/api/me/prefs", "/api/mcp", "/api/ai/test", "/api/rules/evaluate"):
        assert topics_for(quiet, ROUTE_TOPICS) == ()


def test_since_and_gaps():
    changes = Changes()
    assert changes.since(0) == []
    changes.notify("docs", origin="tab1")
    changes.notify("")                                   # nothing to say: no event
    assert changes.seq == 1
    assert [(s, set(t), o) for s, t, o in changes.since(0)] == [(1, {"docs"}, "tab1")]
    for _ in range(300):
        changes.notify("docs")
    assert changes.since(0) is None                      # too far behind: reload everything


def test_stream_hello_change_resync():
    changes = Changes()
    assert _events(_collect(changes, None, 1)) == [("hello", {})]
    changes.notify("docs", origin="a")
    changes.notify("inbox", origin="b")
    got = _events(_collect(changes, f"{changes.boot}-0", 1))
    assert ("change", {"topics": ["docs"], "origin": "a"}) in got
    assert ("change", {"topics": ["inbox"], "origin": "b"}) in got
    # an id from before a restart: the page reloads all
    assert _events(_collect(changes, "123-4", 1))[0][0] == "resync"


def test_stream_ends_on_shutdown():
    changes = Changes()
    changes.closing.set()
    assert _events(_collect(changes, None, 100)) == [("hello", {})]


def test_writes_are_reported(client: TestClient):
    changes = client.app.state.changes
    seq = changes.seq
    login(client, "oliver", "geheim123")
    assert changes.seq == seq                            # signing in is no change
    client.get("/api/documents", params={"recursive": True})
    assert changes.seq == seq                            # reading neither
    doc = client.get("/api/documents", params={"recursive": True, "q": "kontoauszug"}).json()["items"][0]
    res = client.post(f"/api/documents/{doc['id']}/move", json={"folder": "Banken/Sparkasse"},
                      headers={"X-Client-Id": "tab-7"})
    assert res.status_code == 200, res.text
    [(_, topics, origin)] = changes.since(seq)
    assert set(topics) == {"docs"} and origin == "tab-7"
    seq = changes.seq
    assert client.post(f"/api/documents/{doc['id']}/move", json={"folder": "../x"}).status_code == 400
    assert changes.seq == seq                            # a refused write changed nothing


def test_mcp_writes_are_reported(client: TestClient):
    app = client.app
    app.state.system.update({"mcp": True})
    changes = app.state.changes
    seq = changes.seq
    error, _ = call(client, "search_documents", API, query="kontoauszug")
    assert not error and changes.seq == seq              # reading tools stay quiet
    doc_id = client.get("/api/documents", params={"recursive": True, "q": "kontoauszug"},
                        headers=API).json()["items"][0]["id"]
    error, _ = call(client, "set_tags", API, id=doc_id, tags=["Steuer"])
    assert not error
    assert [set(t) for _, t, _ in changes.since(seq)] == [{"docs"}]


def test_events_need_a_login(client: TestClient):
    assert client.get("/api/events").status_code == 401
