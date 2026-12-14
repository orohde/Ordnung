"""Fristen & Verträge: deadlines from the fields, contracts per household, what another app may do."""

import datetime as dt
import json

import pytest
from fastapi.testclient import TestClient

from ordnung import fristen
from test_felder import client, doc_id  # noqa: F401  (fixture)

D = dt.date


@pytest.mark.parametrize("werte, today, want", [
    # rolling insurance: term ends 01.01., renews by 12 months, cancel 3 months before
    ({"ende": "2027-01-01", "verlaengerung_monate": "12", "kuendigungsfrist": "3 Monate"}, D(2026, 12, 13),
     {"termin": "2028-01-01", "kuendigen_bis": "2027-10-01", "fest": False}),
    ({"ende": "2027-01-01", "verlaengerung_monate": "12", "kuendigungsfrist": "3 Monate"}, D(2026, 9, 1),
     {"termin": "2027-01-01", "kuendigen_bis": "2026-10-01", "fest": False}),
    # from the start: 24 months minimum, then monthly, one month notice
    ({"beginn": "2025-03-15", "mindestlaufzeit_monate": "24", "verlaengerung_monate": "1",
      "kuendigungsfrist": "1 Monate"}, D(2027, 6, 20), {"termin": "2027-08-15", "kuendigen_bis": "2027-07-15", "fest": False}),
    # fixed end without renewal
    ({"ende": "2027-05-31", "kuendigungsfrist": "6 Wochen"}, D(2026, 1, 1),
     {"termin": "2027-05-31", "kuendigen_bis": "2027-04-19", "fest": True}),
    ({"anbieter": "Nur ein Name"}, D(2026, 1, 1), None),
])
def test_next_cancellation(werte, today, want):
    assert fristen.next_cancellation(werte, today) == want


def test_month_arithmetic_and_yearly():
    assert fristen.add_months(D(2026, 1, 31), 1) == D(2026, 2, 28)
    assert fristen.minus_period(D(2026, 3, 31), "1 Monate") == D(2026, 2, 28)
    assert fristen.yearly({"betrag": "12.50", "intervall": "monatlich"}) == "150.00"
    assert fristen.yearly({"betrag": "99.00", "intervall": "einmalig"}) is None


def test_households_only_show_what_one_may_read():
    hh = [{"id": "oh", "name": "Oliver & Hanna", "areas": ["oliver", "hanna", "gemeinsam"]},
          {"id": "mama", "name": "Mama", "areas": ["christiane"]}]
    assert fristen.groups(hh, ["christiane"]) == [{"id": "mama", "name": "Mama", "areas": ["christiane"]}]
    got = fristen.groups(hh, ["gemeinsam", "hanna", "tetiana"], {"tetiana": "Tetiana"})
    assert got == [{"id": "oh", "name": "Oliver & Hanna", "areas": ["hanna", "gemeinsam"]},
                   {"id": "bereich-tetiana", "name": "Tetiana", "areas": ["tetiana"]}]


def test_contracts_deadlines_and_gaps(client: TestClient):
    wg, arag, kto = doc_id(client, "Wohngebäude"), doc_id(client, "Rechtsschutz"), doc_id(client, "Kontoauszug")
    soon = (dt.date.today() + dt.timedelta(days=100)).isoformat()
    assert client.put(f"/api/documents/{wg}/felder", json={"vorlage": "vertrag", "werte": {
        "anbieter": "Continentale", "vertragsnummer": "4711", "betrag": "41,20", "intervall": "monatlich",
        "ende": soon, "verlaengerung_monate": "12", "kuendigungsfrist": "3 Monate"}}).status_code == 200
    due = (dt.date.today() + dt.timedelta(days=3)).isoformat()
    assert client.put(f"/api/documents/{kto}/felder", json={"vorlage": "rechnung", "werte": {
        "aussteller": "Stadtwerke", "betrag": "80", "zahlungsziel": due}}).status_code == 200
    assert client.put("/api/haushalte", json={"haushalte": [
        {"name": "Oliver & Hanna", "areas": ["oliver", "gemeinsam"]}]}).status_code == 200

    v = client.get("/api/vertraege", params={"nur": "versicherungen"}).json()["gruppen"]
    assert [g["name"] for g in v][:1] == ["Oliver & Hanna"]
    oh = v[0]
    assert [r["sparte"] for r in oh["vertraege"]] == ["Wohngebäude"]
    assert oh["summe_jahr"] == "494.40" and oh["vertraege"][0]["kuendigung"]["fest"] is False
    assert [x["folder"] for x in oh["luecken"]] == ["Versicherungen/ARAG"]          # ARAG has no data yet

    f = client.get("/api/fristen").json()["gruppen"][0]["fristen"]
    assert [x["art"] for x in f] == ["zahlung", "kuendigung"]
    client.post("/api/tags/change", json={"ids": [kto], "add": ["Bezahlt"]})
    f = client.get("/api/fristen").json()["gruppen"][0]["fristen"]
    assert [x["art"] for x in f] == ["kuendigung"]                                    # paid bills drop out

    # an AI proposal for a whole insurance folder asks for the contract template
    seen = {}

    def fake(task, prompt, **kw):
        seen["task"] = task
        from types import SimpleNamespace
        return SimpleNamespace(text='{"felder": {"vorlage": "vertrag", "werte": {"anbieter": "ARAG"}}}',
                               model="m", cost=0.0)
    from types import SimpleNamespace
    app = client.app
    app.state.index.store_text(app.state.index.document(arag, ["gemeinsam"])["sha256"],
                               SimpleNamespace(text="ARAG Rechtsschutz Police", pages=1, ocr_pages=0, method="text", error=""))
    app.state.ai.complete = fake
    r = client.post(f"/api/documents/{arag}/felder/ki", params={"vorlage": "vertrag"})
    assert r.status_code == 200, r.text
    assert "use the template vertrag" in seen["task"]
    v = client.get("/api/vertraege", params={"nur": "versicherungen"}).json()["gruppen"][0]
    assert v["luecken"] == [] and v["ohne_betrag"] == 1


def test_households_need_admin_and_known_areas(client: TestClient):
    assert client.put("/api/haushalte", json={"haushalte": [{"name": "X", "areas": ["gibtsnicht"]}]}).status_code == 400
    # until set, the tax cases stand in
    assert client.get("/api/haushalte").json()["haushalte"] == []
    client.post("/api/users", json={"name": "erika", "password": "erika-pass-2026", "areas": {"erika": "write"}})
    erika = TestClient(client.app)
    assert erika.post("/api/login", json={"username": "erika", "password": "erika-pass-2026"}).status_code == 200
    assert erika.put("/api/haushalte", json={"haushalte": []}).status_code == 403
    assert [g["areas"] for g in erika.get("/api/haushalte").json()["gruppen"]] == [["erika"]]
    assert "haushalte" not in erika.get("/api/haushalte").json()


def test_statutory_folders_are_no_gaps():
    pairs = [("oliver", "Versicherungen/Rentenversicherung/Rente"), ("oliver", "Firma/SAP/Versorgungskonto/Sozialversicherung"),
             ("oliver", "Versicherungen/Cosmos/KFZ"), ("oliver", "Versicherungen/Cosmos"), ("oliver", "Altablage/Versicherungen/Boot")]
    assert [g["folder"] for g in fristen.gaps(pairs, [])] == ["Versicherungen/Cosmos/KFZ"]


def test_kinds_communication_and_energy():
    assert [fristen.kind(f) for f in ("Wohnen/Telekom", "Wohnen/Vodafone", "Wohnen/Internet", "Handy/O2", "Wohnen/Haus Roxheim/Fernsehen")] == ["kommunikation"] * 5
    assert [fristen.kind(f) for f in ("Wohnen/E.ON", "Wohnen/Strom", "Wohnen/Wemag", "Wohnen/Stadtwerke/Wasser",
                                      "Wohnen/Enpal")] == ["energie"] * 5
    assert fristen.kind("Versicherungen/Continentale/Wohngebäude") == "versicherung"
    assert fristen.kind("Versicherungen/Wasserschaden") == "versicherung"          # insurance wins
    assert fristen.kind("Versicherungen/Apothekerversorgung") == "versicherung"
    assert [fristen.kind(f) for f in ("Wohnen/Westnetz", "Wohnen/GWS", "Gesundheit/Leon", "Rechnungen/Haushalt")] == [""] * 4
    pairs = [("oliver", "Wohnen/Telekom"), ("oliver", "Wohnen/E.ON"), ("oliver", "Versicherungen/Cosmos/KFZ"),
             ("oliver", "Altablage/Telekom")]
    assert [g["folder"] for g in fristen.gaps(pairs, [], "kommunikation")] == ["Wohnen/Telekom"]
    assert [g["folder"] for g in fristen.gaps(pairs, [], "energie")] == ["Wohnen/E.ON"]
    assert [g["folder"] for g in fristen.gaps(pairs, [])] == ["Versicherungen/Cosmos/KFZ"]


def test_choose_before_storing_and_hide_folders(client: TestClient):
    from types import SimpleNamespace
    arag = doc_id(client, "Rechtsschutz")
    app = client.app
    app.state.index.store_text(app.state.index.document(arag, ["gemeinsam"])["sha256"],
                               SimpleNamespace(text="ARAG Police", pages=1, ocr_pages=0, method="text", error=""))
    app.state.ai.complete = lambda task, prompt, **kw: SimpleNamespace(
        text='{"felder": {"vorlage": "vertrag", "werte": {"anbieter": "ARAG", "betrag": "752,65", "intervall": "jährlich"}}}',
        model="m", cost=0.0)
    r = client.post(f"/api/documents/{arag}/felder/ki", params={"vorlage": "vertrag", "nur_vorschlag": True}).json()
    assert r["found"] and r["vorschlag"]["werte"]["betrag"] == "752.65"
    assert client.get(f"/api/documents/{arag}/felder").json()["vorlage"] is None        # nothing stored yet
    # a folder that holds no contract can be hidden – and shown again
    gaps = lambda: [x["folder"] for g in client.get("/api/vertraege", params={"nur": "versicherungen"}).json()["gruppen"]
                    for x in g["luecken"]]
    assert "Versicherungen/ARAG" in gaps()
    assert client.post("/api/vertraege/ordner", json={"area": "gemeinsam", "folder": "Versicherungen/ARAG"}).status_code == 200
    assert "Versicherungen/ARAG" not in gaps()
    v = client.get("/api/vertraege", params={"nur": "versicherungen"}).json()
    assert v["kein_vertrag"] == [{"area": "gemeinsam", "folder": "Versicherungen/ARAG"}]
    client.post("/api/vertraege/ordner", json={"area": "gemeinsam", "folder": "Versicherungen/ARAG", "kein_vertrag": False})
    assert "Versicherungen/ARAG" in gaps()


def test_one_contract_in_two_areas_counts_once():
    docs = [{"id": "a", "title": "Mitgliedschaft", "date": "2025-12-23", "area": "gemeinsam", "folder": "Versicherungen/Apothekerversorgung", "sha256": "1"},
            {"id": "b", "title": "Beitragsbescheinigung", "date": "2026-02-10", "area": "hanna", "folder": "Versicherungen/Apothekerversorgung", "sha256": "2"}]
    felder = {"1": {"vorlage": "vertrag", "werte": {"anbieter": "Bayerische Apothekerversorgung", "vertragsnummer": "12 345"}},
              "2": {"vorlage": "vertrag", "werte": {"anbieter": "Bayerische Apothekerversorgung", "vertragsnummer": "12345", "betrag": "800.00", "intervall": "monatlich"}}}
    rows = fristen.contracts(docs, felder, D(2026, 12, 13))
    assert [r["id"] for r in rows] == ["b"] and rows[0]["kuendigung"] is None


def test_app_key_for_deadlines_and_contracts(client: TestClient):
    """Wissen! shows deadlines and contracts and lets a person fill in a contract – with that person's rights."""
    arag = doc_id(client, "Rechtsschutz")
    assert client.post("/api/users", json={"name": "erika", "password": "erika-pass-2026",
                                           "areas": {"gemeinsam": "read"}}).status_code == 201
    made = client.post("/api/security/api-keys", json={"name": "Wissen!", "right": "app"}).json()
    client.cookies.clear()
    as_ = lambda person: {"Authorization": f"Bearer {made['token']}", "X-Ordnung-User": person}
    oliver, erika = as_("oliver"), as_("erika")
    assert client.get("/api/fristen", headers=oliver).status_code == 200
    v = client.get("/api/vertraege", params={"nur": "versicherungen"}, headers=oliver).json()
    assert v["bereiche"]["gemeinsam"] and any(x["writable"] for g in v["gruppen"] for x in g["luecken"])
    assert client.get("/api/felder/vorlagen", headers=oliver).status_code == 200
    assert client.get("/api/documents", params={"areas": "gemeinsam", "folder": "Versicherungen/ARAG"}, headers=oliver).json()["items"]
    # Oliver may store a contract, Erika (read only) may look but not store
    werte = {"vorlage": "vertrag", "werte": {"anbieter": "ARAG", "betrag": "752,65", "intervall": "jährlich"}}
    assert client.put(f"/api/documents/{arag}/felder", json=werte, headers=erika).status_code == 403
    assert client.put(f"/api/documents/{arag}/felder", json=werte, headers=oliver).status_code == 200
    assert client.get(f"/api/documents/{arag}/felder", headers=erika).json()["werte"]["betrag"] == "752.65"
    assert client.post("/api/vertraege/ordner", json={"area": "gemeinsam", "folder": "Versicherungen/ARAG"},
                       headers=erika).status_code == 403
    # the households only for an administrator of ours
    assert client.put("/api/haushalte", json={"haushalte": []}, headers=erika).status_code == 403
    assert client.put("/api/haushalte", json={"haushalte": []}, headers=oliver).status_code == 200
    # still no file, no moving, no other admin route
    assert client.get(f"/api/documents/{arag}/file", headers=oliver).status_code == 403
    assert client.patch(f"/api/documents/{arag}", json={"title": "x"}, headers=oliver).status_code == 403
    assert client.get("/api/users", headers=oliver).status_code == 403
