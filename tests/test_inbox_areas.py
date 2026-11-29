"""Everyone sees the post for the areas they may write to – and only that."""

import base64

import pytest
from fastapi.testclient import TestClient

from ordnung.app import create_app

from conftest import make_pdf
from test_inbox import EXTRACT, process, settle


@pytest.fixture
def env(settings, tmp_path):
    app = create_app(settings, background=False)
    app.state.index.scan()
    admin = TestClient(app)
    assert admin.post("/api/login", json={"username": "oliver", "password": "geheim123"}).status_code == 200
    fresh = tmp_path / "dokumente"
    for area in ("oliver", "erika", "gemeinsam"):
        (fresh / area).mkdir(parents=True)
    admin.post("/api/storage/switch", json={"archive_path": str(fresh)})
    scanner = tmp_path / "scanner"
    for area in ("oliver", "erika"):
        (scanner / area).mkdir(parents=True)
        pdf = scanner / area / f"Brief an {area}.pdf"
        pdf.write_bytes(make_pdf(f"Schreiben fuer {area}"))
        settle(pdf)
    loose = scanner / "Ohne Bereich.pdf"
    loose.write_bytes(make_pdf("Niemandes Brief"))
    settle(loose)
    assert admin.put("/api/storage", json={"inboxes": [{"name": "Scanner", "path": str(scanner),
                                                        "enabled": True}]}).status_code == 200
    process(app)
    assert admin.post("/api/users", json={"name": "erika", "password": "erika-pass-2026",
                                          "areas": {"erika": "write", "gemeinsam": "read"}}).status_code in (200, 201)
    assert admin.post("/api/users", json={"name": "gast", "password": "gast-pass-2026",
                                          "areas": {"gemeinsam": "read"}}).status_code in (200, 201)
    erika = TestClient(app)
    assert erika.post("/api/login", json={"username": "erika", "password": "erika-pass-2026"}).status_code == 200
    return app, admin, erika


def names(client, status="new"):
    return [i["name"] for i in client.get(f"/api/inbox?status={status}").json()["items"]]


def test_each_sees_their_own_post(env):
    app, admin, erika = env
    assert sorted(names(admin)) == ["Brief an erika.pdf", "Brief an oliver.pdf", "Ohne Bereich.pdf"]
    assert names(erika) == ["Brief an erika.pdf"]
    data = erika.get("/api/inbox").json()
    assert data["counts"]["new"] == 1 and data["inboxes"] == [] and data["areas"] == ["erika"]
    assert erika.get("/api/status").json()["inbox"]["new"] == 1
    assert admin.get("/api/status").json()["inbox"]["new"] == 3


def test_others_items_stay_shut(env):
    app, admin, erika = env
    items = {i["name"]: i["key"] for i in admin.get("/api/inbox").json()["items"]}
    other = items["Brief an oliver.pdf"]
    for res in (erika.get(f"/api/inbox/{other}"), erika.get(f"/api/inbox/{other}/file"),
                erika.get(f"/api/inbox/{other}/text"),
                erika.post(f"/api/inbox/{other}/dismiss", json={"dismissed": True}),
                erika.delete(f"/api/inbox/{other}"),
                erika.post(f"/api/inbox/{other}/file", json={"area": "erika", "folder": "", "title": "x",
                                                             "date": "2026-01-01"})):
        assert res.status_code == 404, res.request.url
    # the admin things stay admin things
    assert erika.post("/api/inbox/rescan").status_code == 403
    assert erika.post("/api/inbox/file-all", json={"mode": "all"}).status_code == 403


def test_files_only_into_own_area(env):
    app, admin, erika = env
    key = erika.get("/api/inbox").json()["items"][0]["key"]
    assert erika.get(f"/api/inbox/{key}/file").status_code == 200
    assert "Schreiben" in erika.get(f"/api/inbox/{key}/text").text
    body = {"folder": "Post", "title": "Brief", "date": "2026-11-27"}
    assert erika.post(f"/api/inbox/{key}/file", json={**body, "area": "oliver"}).status_code == 403
    assert erika.post(f"/api/inbox/{key}/file", json={**body, "area": "gemeinsam"}).status_code == 403
    res = erika.post(f"/api/inbox/{key}/file", json={**body, "area": "erika"})
    assert res.status_code == 200, res.text
    assert res.json()["path"].startswith("erika/Post/") and res.json()["proposal"] is None
    assert not names(erika)                     # moved out of the inbox


def test_upload_lands_in_own_area(env):
    app, admin, erika = env
    data = base64.b64encode(make_pdf("Vom Handy")).decode()
    res = erika.post("/api/inbox/upload", json={"files": [{"name": "Handy.pdf", "data": data}]})
    assert res.status_code == 201, res.text
    app.state.inbox.extract_pending(EXTRACT)
    assert "Handy.pdf" in names(erika)
    item = next(i for i in erika.get("/api/inbox").json()["items"] if i["name"] == "Handy.pdf")
    assert item["area"] == "erika" and item["rel"].startswith("erika/")


def test_no_inbox_without_write_access(env):
    app, admin, erika = env
    gast = TestClient(app)
    assert gast.post("/api/login", json={"username": "gast", "password": "gast-pass-2026"}).status_code == 200
    assert gast.get("/api/inbox").status_code == 403
    assert gast.get("/api/status").json()["inbox"] is None
