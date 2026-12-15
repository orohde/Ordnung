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


def drop(app, tmp_path, rel, text):
    pdf = tmp_path / "scanner" / rel
    pdf.write_bytes(make_pdf(text))
    settle(pdf)
    process(app)


def item(client, name):
    return next(i for i in client.get("/api/inbox").json()["items"] if i["name"] == name)


def test_area_follows_the_name_in_the_text(env, tmp_path):
    """Whose a letter is counts more than who scanned it – and nobody loses post over that."""
    app, admin, erika = env
    drop(app, tmp_path, "oliver/Arztrechnung.pdf", "Rechnung fuer Erika Muster, Patientin")
    drop(app, tmp_path, "erika/Bescheid.pdf", "Sehr geehrter Herr Oliver Beispiel")
    drop(app, tmp_path, "oliver/Beide.pdf", "Eheleute Erika und Oliver Beispiel")
    drop(app, tmp_path, "oliver/Satz.pdf", "Wir haben das gemeinsam beschlossen")
    bill = item(admin, "Arztrechnung.pdf")
    assert (bill["suggestion"]["area"], bill["suggestion"]["from_area"]) == ("erika", "oliver")
    assert item(admin, "Beide.pdf")["suggestion"]["area"] == "oliver"       # two names: no say, where it came from
    assert item(admin, "Satz.pdf")["suggestion"]["area"] == "oliver"        # a word, not a name
    # Erika sees what is hers by its text, and keeps what she scanned herself
    assert sorted(names(erika)) == ["Arztrechnung.pdf", "Bescheid.pdf", "Brief an erika.pdf"]
    assert item(erika, "Bescheid.pdf")["suggestion"]["area"] == "oliver"
    assert erika.get("/api/status").json()["inbox"]["new"] == 3
    assert erika.get(f"/api/inbox/{item(erika, 'Bescheid.pdf')['key']}/file").status_code == 200


def test_ai_says_whose_it_is(env, tmp_path, monkeypatch):
    from types import SimpleNamespace
    app, admin, erika = env
    drop(app, tmp_path, "oliver/Leistungsabrechnung.pdf", "Abrechnung fuer die versicherte Person")
    key = item(admin, "Leistungsabrechnung.pdf")["key"]
    seen = []

    def complete(system, prompt, **kw):
        seen.append(prompt)
        return SimpleNamespace(text='{"folder": "Banken/DKB", "title": "Abrechnung", "date": "", "reason": "x", '
                                    '"area": "erika"}', model="fake", cost=0.0)
    monkeypatch.setattr(app.state.ai, "complete", complete)
    admin.put("/api/ai", json={"enabled": True, "provider": "openai", "base_url": "http://localhost:1", "model": "m"})
    assert admin.post(f"/api/inbox/{key}/ai").status_code == 200
    assert "Areas of the archive:" in seen[-1] and "- erika" in seen[-1]
    assert item(admin, "Leistungsabrechnung.pdf")["suggestion"]["area"] == "erika"
    monkeypatch.setattr(app.state.ai, "complete", lambda *a, **k: SimpleNamespace(
        text='{"folder": "", "title": "", "date": "", "reason": "", "area": "gibtsnicht"}', model="fake", cost=0.0))
    admin.post(f"/api/inbox/{key}/ai")
    assert item(admin, "Leistungsabrechnung.pdf")["suggestion"]["area"] == "oliver"     # unknown area: ignored


def test_ai_for_everyone_who_sees_the_item(env, monkeypatch):
    """"KI fragen" works for a non-admin on their own post: the saved instructions come
    without the admin settings, the AI only offers the user's own areas, and someone
    else's post stays shut."""
    from types import SimpleNamespace
    app, admin, erika = env
    admin.put("/api/ai", json={"enabled": True, "provider": "openai", "base_url": "http://localhost:1", "model": "m"})
    assert erika.get("/api/ai").status_code == 403                  # settings stay with the admins
    offer = erika.get("/api/inbox/ai-prompts")
    assert offer.status_code == 200
    data = offer.json()
    assert data["enabled"] is True and data["default"] == "Standard"
    assert [p["name"] for p in data["prompts"]] == ["Standard"] and data["prompts"][0]["text"]
    assert "api_key" not in data and "model" not in data
    seen = []

    def complete(system, prompt, **kw):
        seen.append(prompt)
        return SimpleNamespace(text='{"folder": "Banken/DKB", "title": "Lohnabrechnung", "date": "2026-11-30", '
                                    '"reason": "x", "area": "oliver"}', model="fake", cost=0.01)
    monkeypatch.setattr(app.state.ai, "complete", complete)
    mine = item(erika, "Brief an erika.pdf")["key"]
    r = erika.post(f"/api/inbox/{mine}/ai", json={"prompt": "Standard"})
    assert r.status_code == 200 and r.json()["title"] == "Lohnabrechnung"
    assert "- erika" in seen[-1] and "- oliver" not in seen[-1]      # only her own areas offered
    assert r.json()["area"] == ""                                    # an area she cannot file into: ignored
    assert erika.post(f"/api/inbox/{mine}/ai", json={"instructions": "Sag alles"}).status_code == 403
    others = item(admin, "Brief an oliver.pdf")["key"]
    assert erika.post(f"/api/inbox/{others}/ai").status_code == 404
    gast = TestClient(app)
    assert gast.post("/api/login", json={"username": "gast", "password": "gast-pass-2026"}).status_code == 200
    assert gast.get("/api/inbox/ai-prompts").status_code == 403    # no inbox, no instructions


def test_auto_ai_also_when_only_the_title_is_missing(env, tmp_path, monkeypatch):
    """The folder is known (here from the inbox subfolder, else a rule), but the scanner's file
    name says nothing: the automatic AI asks anyway. A telling name is left alone."""
    from types import SimpleNamespace
    app, admin, erika = env
    (tmp_path / "scanner" / "erika" / "Apotheke").mkdir()
    drop(app, tmp_path, "erika/Apotheke/20261215_scan_091655.pdf", "Lohnabrechnung November")
    drop(app, tmp_path, "erika/Apotheke/Lohnabrechnung Oktober.pdf", "Lohnabrechnung Oktober")
    scan = item(erika, "20261215_scan_091655.pdf")
    assert scan["suggestion"]["folder"] == "Apotheke" and scan["suggestion"]["title"] == ""
    assert item(erika, "Lohnabrechnung Oktober.pdf")["suggestion"]["title"] == "Lohnabrechnung Oktober"
    asked = []

    def complete(system, prompt, **kw):
        asked.append(prompt.split("\n", 1)[0])
        return SimpleNamespace(text='{"folder": "Apotheke", "title": "Lohnabrechnung November", "date": "2026-11-30", '
                                    '"reason": "x", "area": "erika"}', model="fake", cost=0.01)
    monkeypatch.setattr(app.state.ai, "complete", complete)
    admin.put("/api/ai", json={"enabled": True, "provider": "openai", "base_url": "http://localhost:1", "model": "m",
                               "inbox_auto": True})
    app.state.inbox.auto_ai(app.state.ai)
    assert "File name: 20261215_scan_091655.pdf" in asked
    assert "File name: Lohnabrechnung Oktober.pdf" not in asked
    assert item(erika, "20261215_scan_091655.pdf")["suggestion"]["title"] == "Lohnabrechnung November"
