"""Felder: templates, normalising German input, rights, search, edits and the AI's proposals."""

import base64
import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from conftest import make_pdf
from ordnung.app import create_app
from ordnung.config import Settings
from ordnung.felder import FelderError, FelderStore, build, dauer_teile, normalize, parse_ai
from test_inbox import add_inbox, env, process, settle  # noqa: F401  (fixture)

A, B = "a" * 64, "b" * 64


@pytest.fixture
def client(settings: Settings) -> TestClient:
    app = create_app(settings, background=False)
    app.state.index.scan()
    c = TestClient(app)
    assert c.post("/api/login", json={"username": "oliver", "password": "geheim123"}).status_code == 200
    return c


def doc_id(c: TestClient, needle: str) -> str:
    items = c.get("/api/documents", params={"recursive": True}).json()["items"]
    return next(d["id"] for d in items if needle in d["path"])


# ------------------------------------------------------------ normalising

@pytest.mark.parametrize("raw, want", [
    ("12,99 €", "12.99"), ("12.99", "12.99"), ("1.234,5", "1234.50"), ("1.234", "1234.00"),
    ("EUR 7", "7.00"), ("1,234.56", "1234.56"), ("-3,10", "-3.10"), ("39,-", "39.00"), (19.9, "19.90"),
])
def test_betrag(raw, want):
    assert normalize({"name": "b", "typ": "betrag"}, raw) == want


@pytest.mark.parametrize("raw, want", [
    ("31.12.2026", "2026-12-31"), ("1.2.27", "2027-02-01"), ("2026-03-05", "2026-03-05"), ("2026-3-5", "2026-03-05"),
])
def test_datum(raw, want):
    assert normalize({"name": "d", "typ": "datum"}, raw) == want


def test_other_types_and_errors():
    assert normalize({"name": "z", "typ": "zahl"}, "24") == "24"
    assert normalize({"name": "z", "typ": "zahl"}, "1,50") == "1.5"
    assert normalize({"name": "k", "typ": "dauer"}, "3 monate") == "3 Monate"
    assert normalize({"name": "k", "typ": "dauer"}, "1 Monat") == "1 Monat"
    assert normalize({"name": "k", "typ": "dauer"}, "6 weeks") == "6 Wochen"
    assert dauer_teile("3 Monate") == (3, "Monate") and dauer_teile("1 Monat") == (1, "Monate")
    spec = {"name": "intervall", "typ": "auswahl", "optionen": ["monatlich", "jährlich"]}
    assert normalize(spec, "Jährlich") == "jährlich"
    assert normalize({"name": "t", "typ": "text"}, "  Deutsche   Telekom ") == "Deutsche Telekom"
    assert normalize({"name": "t", "typ": "text"}, "  ") == ""
    for spec, bad in [({"name": "b", "typ": "betrag"}, "zwölf"), ({"name": "d", "typ": "datum"}, "31.02.2026"),
                      ({"name": "d", "typ": "datum"}, "morgen"), ({"name": "z", "typ": "zahl"}, "viele"),
                      ({"name": "k", "typ": "dauer"}, "bald"), (spec, "wöchentlich"),
                      ({"name": "t", "typ": "text"}, "x" * 301)]:
        with pytest.raises(FelderError):
            normalize(spec, bad)


def test_build_checks_template_names_and_types():
    rec = build("Vertrag", {"anbieter": "Telekom", "betrag": "39,95 €", "kuendigungsfrist": "3 Monate",
                            "Zählernummer": "1ISK0093707255", "leer": ""},
                {"anbieter": "ki"}, {"zaehlerstand": {"typ": "zahl"}})
    assert rec["vorlage"] == "vertrag"
    assert rec["werte"] == {"anbieter": "Telekom", "betrag": "39.95", "kuendigungsfrist": "3 Monate",
                            "zählernummer": "1ISK0093707255"}
    assert rec["quelle"] == {"anbieter": "ki", "betrag": "hand", "kuendigungsfrist": "hand", "zählernummer": "hand"}
    # a value outside the template becomes a free text field; a named free field stays even when empty
    assert rec["zusatz"] == {"zaehlerstand": {"typ": "zahl"}, "zählernummer": {"typ": "text"}}
    with pytest.raises(FelderError):
        build("auto", {})
    with pytest.raises(FelderError):
        build(None, {"x y/z": "1"})
    with pytest.raises(FelderError):
        build(None, {}, zusatz={"liste": {"typ": "auswahl"}})
    with pytest.raises(FelderError):
        build("kaufbeleg", {"preis": "teuer"})


# ------------------------------------------------------------------ store

def test_store_suggest_confirm_carry(tmp_path):
    store = FelderStore(tmp_path / "felder.json")
    assert store.of(A) == {"vorlage": None, "werte": {}, "quelle": {}, "zusatz": {}}
    store.set(A, "kaufbeleg", {"haendler": "Bauhaus", "preis": "129"})
    # the AI fills gaps, but never overwrites what was typed by hand
    assert store.suggest(A, parse_ai({"vorlage": "kaufbeleg", "werte": {"haendler": "OBI", "artikel": "Akkuschrauber"}}))
    rec = store.of(A)
    assert rec["werte"] == {"haendler": "Bauhaus", "preis": "129.00", "artikel": "Akkuschrauber", "garantie_monate": "24"}
    assert rec["quelle"] == {"haendler": "hand", "preis": "hand", "artikel": "ki", "garantie_monate": "ki"}
    # another template chosen by hand: the AI keeps out
    assert not store.suggest(A, parse_ai({"vorlage": "rechnung", "werte": {"betrag": "1"}}))
    assert store.confirm(A, ["artikel"])["quelle"]["artikel"] == "hand"
    assert store.confirm(A)["quelle"]["garantie_monate"] == "hand"
    # edited document: the new content takes the fields along, an existing record is not overwritten
    assert store.carry(A, B) and store.of(B)["werte"] == store.of(A)["werte"]
    assert not store.carry(A, B)
    # persisted, atomically, sorted by sha, empty records dropped
    store.set(B, None, {})
    raw = json.loads((tmp_path / "felder.json").read_text())
    assert list(raw["docs"]) == [A] and not (tmp_path / "felder.tmp").exists()
    assert FelderStore(tmp_path / "felder.json").of(A)["vorlage"] == "kaufbeleg"
    assert store.shas_where("haendler", "bau") == {A}
    assert store.shas_where("preis", "129,00 €") == {A} and store.shas_where("preis", "12") == set()
    assert "haendler" in store.names()


def test_parse_ai_is_forgiving():
    assert parse_ai(None) is None and parse_ai("kaputt") is None and parse_ai({"vorlage": "auto"}) is None
    rec = parse_ai('{"vorlage": "Vertrag", "werte": {"anbieter": "Telekom", "betrag": "39,95", "ende": "nie", '
                   '"intervall": "Monatlich", "unbekannt": "x", "kundennummer": {"a": 1}}}')
    assert rec["werte"] == {"anbieter": "Telekom", "betrag": "39.95", "intervall": "monatlich"}
    assert set(rec["quelle"].values()) == {"ki"}
    # values on the top level instead of under "werte"
    assert parse_ai({"vorlage": "rechnung", "rechnungsnummer": "R-1"})["werte"] == {"rechnungsnummer": "R-1"}


# -------------------------------------------------------------------- API

def test_api_rights_and_search(client: TestClient):
    kto = doc_id(client, "Kontoauszug")
    erika = doc_id(client, "erika/Gesundheit/Rezepte/2026-10-01_Rezept_a3f9c1")
    vorlagen = client.get("/api/felder/vorlagen").json()["vorlagen"]
    assert [v["id"] for v in vorlagen] == ["vertrag", "kaufbeleg", "rechnung"]
    assert client.get(f"/api/documents/{kto}/felder").json()["vorlage"] is None

    res = client.put(f"/api/documents/{kto}/felder", json={
        "vorlage": "vertrag", "werte": {"anbieter": "Telekom", "vertragsnummer": "VN-123", "ende": "31.12.2027",
                                        "betrag": "39,95 €"}})
    assert res.status_code == 200, res.text
    assert res.json()["werte"]["ende"] == "2027-12-31"
    assert client.get(f"/api/documents/{kto}").json()["felder"]["werte"]["betrag"] == "39.95"
    bad = client.put(f"/api/documents/{kto}/felder", json={"vorlage": "vertrag", "werte": {"ende": "irgendwann"}})
    assert bad.status_code == 400

    # "feld:wert" in the search, alone, with a word and with a tag
    find = lambda q: [d["id"] for d in client.get("/api/documents", params={"q": q}).json()["items"]]  # noqa: E731
    assert find("vertragsnummer:vn-123") == [kto]
    assert find("anbieter:telekom") == [kto]
    assert find("ende:2027") == [kto] and find("ende:2026") == []
    assert find("anbieter:telekom kontoauszug") == [kto]
    assert find("anbieter:telekom versicherungsschein") == []
    assert find("anbieter:vodafone") == []
    assert find("betrag:39,95") == [kto]
    client.put(f"/api/documents/{kto}/tags", json={"tags": ["Haus"]})
    assert find("#haus anbieter:telekom") == [kto]
    # a colon in an ordinary word is still a word
    assert client.get("/api/documents", params={"q": "uhr:zeit"}).status_code == 200

    # rights as for tags: reading needs read access, changing write access
    client.post("/api/users", json={"name": "leser", "password": "leser-pass-2026",
                                    "areas": {"erika": "read", "oliver": "read"}})
    client.put(f"/api/documents/{erika}/felder", json={"vorlage": "rechnung", "werte": {"aussteller": "Apotheke"}})
    client.post("/api/logout")
    assert client.post("/api/login", json={"username": "leser", "password": "leser-pass-2026"}).status_code == 200
    got = client.get(f"/api/documents/{erika}/felder").json()
    assert got["werte"] == {"aussteller": "Apotheke"} and got["writable"] is False
    assert client.put(f"/api/documents/{erika}/felder", json={"werte": {}}).status_code == 403
    assert client.post(f"/api/documents/{erika}/felder/bestaetigen").status_code == 403
    assert client.post(f"/api/documents/{erika}/felder/ki").status_code == 403
    assert client.get("/api/documents/abcdef/felder").status_code == 404
    client.post("/api/logout")
    assert client.get(f"/api/documents/{kto}/felder").status_code == 401
    assert client.get("/api/felder/vorlagen").status_code == 401


def test_changes_are_reported(client: TestClient):
    kto = doc_id(client, "Kontoauszug")
    seq = client.app.state.changes.seq
    client.put(f"/api/documents/{kto}/felder", json={"vorlage": "rechnung", "werte": {"betrag": "5"}})
    events = client.app.state.changes.since(seq)
    assert events and "docs" in events[-1][1]


def test_fields_follow_an_edited_document(client: TestClient):
    doc = client.get("/api/documents", params={"q": "kontoauszug"}).json()["items"][0]
    client.put(f"/api/documents/{doc['id']}/felder", json={"vorlage": "rechnung", "werte": {"rechnungsnummer": "R-9"}})
    pdf = make_pdf("Deutsche Kreditbank Kontoauszug Maerz bezahlt")
    res = client.post(f"/api/documents/{doc['id']}/edited", json={
        "pdf": base64.b64encode(pdf).decode(), "title": "Kontoauszug bezahlt", "replace": True,
        "add_tags": ["Bezahlt"]})
    assert res.status_code == 201, res.text
    new = client.get(f"/api/documents/{res.json()['id']}").json()
    assert new["felder"]["werte"] == {"rechnungsnummer": "R-9"}


def test_ai_for_an_archived_document(client: TestClient, monkeypatch):
    kto = doc_id(client, "Kontoauszug")
    app = client.app
    app.state.index.store_text(app.state.index.document(kto, ["oliver"])["sha256"],
                               SimpleNamespace(text="Telekom Vertrag Nr 55 Kündigungsfrist 1 Monat", pages=1,
                                               ocr_pages=0, method="text", error=""))
    # switched off: refused
    assert client.post(f"/api/documents/{kto}/felder/ki").status_code == 409
    answer = '{"felder": {"vorlage": "vertrag", "werte": {"anbieter": "Telekom", "vertragsnummer": "55", ' \
             '"kuendigungsfrist": "1 month"}}}'
    monkeypatch.setattr(app.state.ai, "complete",
                        lambda system, prompt, **kw: SimpleNamespace(text="Hier: " + answer, model="fake", cost=0.0))
    res = client.post(f"/api/documents/{kto}/felder/ki")
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["found"] and body["werte"]["kuendigungsfrist"] == "1 Monat" and body["quelle"]["anbieter"] == "ki"
    # confirming one value with a click
    res = client.post(f"/api/documents/{kto}/felder/bestaetigen", json={"felder": ["anbieter"]}).json()
    assert res["quelle"] == {"anbieter": "hand", "vertragsnummer": "ki", "kuendigungsfrist": "ki"}


def test_inbox_ai_proposes_fields_that_are_stored_on_filing(env, monkeypatch):
    app, c, inbox, fresh = env
    c.post("/api/storage/switch", json={"archive_path": str(fresh)})
    add_inbox(c, inbox, area="oliver")
    f = inbox / "quittung.pdf"
    f.write_bytes(make_pdf("Bauhaus Kassenbon Akkuschrauber 129,00 EUR 04.11.2026"))
    settle(f)
    process(app)
    key = c.get("/api/inbox").json()["items"][0]["key"]
    seen = []

    def complete(system, prompt, **kw):
        seen.append(system)
        return SimpleNamespace(text=json.dumps({
            "folder": "Haus/Belege", "title": "Kassenbon Akkuschrauber", "date": "2026-11-04", "reason": "x",
            "felder": {"vorlage": "kaufbeleg", "werte": {"haendler": "Bauhaus", "artikel": "Akkuschrauber",
                                                          "preis": "129,00", "kaufdatum": "04.11.2026",
                                                          "seriennummer": None}}}), model="fake", cost=0.0)
    monkeypatch.setattr(app.state.ai, "complete", complete)
    res = c.post(f"/api/inbox/{key}/ai")
    assert res.status_code == 200, res.text
    assert '"felder"' in seen[-1] and "kaufbeleg" in seen[-1]
    assert res.json()["felder"]["werte"]["preis"] == "129.00"
    item = c.get("/api/inbox").json()["items"][0]
    assert item["suggestion"]["felder"]["vorlage"] == "kaufbeleg"
    res = c.post(f"/api/inbox/{key}/file", json={"area": "oliver", "folder": "Haus/Belege",
                                                 "title": "Kassenbon Akkuschrauber", "date": "2026-11-04"})
    assert res.status_code == 200, res.text
    rec = app.state.felder.of(res.json()["sha256"])
    assert rec["vorlage"] == "kaufbeleg"
    assert rec["werte"] == {"haendler": "Bauhaus", "artikel": "Akkuschrauber", "preis": "129.00",
                            "kaufdatum": "2026-11-04", "garantie_monate": "24"}
    assert set(rec["quelle"].values()) == {"ki"}


def test_inbox_ai_without_fields_still_works(env, monkeypatch):
    app, c, inbox, fresh = env
    add_inbox(c, inbox, area="oliver")
    f = inbox / "brief.pdf"
    f.write_bytes(make_pdf("Irgendein Brief"))
    settle(f)
    process(app)
    key = c.get("/api/inbox").json()["items"][0]["key"]
    for text in ('{"folder": "Banken", "title": "Brief", "felder": null}',
                 '{"folder": "Banken", "title": "Brief", "felder": "kaputt"}',
                 '{"folder": "Banken", "title": "Brief"}'):
        monkeypatch.setattr(app.state.ai, "complete",
                            lambda system, prompt, t=text, **kw: SimpleNamespace(text=t, model="fake", cost=0.0))
        res = c.post(f"/api/inbox/{key}/ai")
        assert res.status_code == 200 and res.json()["felder"] is None


def test_mcp_get_and_set_fields(client: TestClient):
    app = client.app
    app.state.system.update({"mcp": True})
    kto = doc_id(client, "Kontoauszug")
    headers = {"Authorization": "Bearer tok"}

    def call(name, **args):
        res = client.post("/api/mcp", headers=headers, json={
            "jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": args}})
        out = res.json()["result"]
        return out["isError"], out["content"][0]["text"]

    error, text = call("set_fields", id=kto, template="vertrag", values={"anbieter": "Telekom", "betrag": "9,99 €"})
    assert not error, text
    error, text = call("set_fields", id=kto, values={"vertragsnummer": "77"})      # keeps the rest
    assert not error, text
    error, text = call("get_fields", id=kto)
    assert json.loads(text)["werte"] == {"anbieter": "Telekom", "betrag": "9.99", "vertragsnummer": "77"}
    error, text = call("set_fields", id=kto, values={"ende": "nie"})
    assert error and "invalid date" in text
    error, text = call("read_document", id=kto)
    assert json.loads(text)["fields"]["template"] == "vertrag"
    tools = client.post("/api/mcp", headers=headers, json={"jsonrpc": "2.0", "id": 2, "method": "tools/list"}).json()
    assert {"get_fields", "set_fields"} <= {t["name"] for t in tools["result"]["tools"]}
