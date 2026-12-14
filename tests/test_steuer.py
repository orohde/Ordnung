import io
import json
import zipfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from ordnung.app import create_app
from ordnung.config import Settings
from ordnung.steuer import classify, mappe_name, tax_year

from conftest import make_pdf

EXTRA = {
    "gemeinsam/Wohnen/Handwerker/2026-04-02_Heizungswartung Meier.pdf":
        "Rechnung Heizung Wartung Arbeitszeit 2 Std Anfahrt",
    "oliver/Banken/Depot/2027-02-10_Jahressteuerbescheinigung.pdf":
        "Jahressteuerbescheinigung fuer das Jahr 2026 Kapitalertraege",
    "oliver/Banken/Depot/2026-02-10_Jahressteuerbescheinigung.pdf":
        "Jahressteuerbescheinigung fuer das Jahr 2025 Kapitalertraege",
    "oliver/Sonstiges/2026-07-01_Brief Tante.pdf": "Liebe Gruesse aus dem Urlaub",
    "oliver/Sonstiges/2026-08-01_Spendenquittung.pdf": "Zuwendungsbestaetigung Spende Tierheim",
    "mama/Versicherungen/Haftpflicht/2026-03-03_Beitrag.pdf": "Beitragsrechnung Privathaftpflicht 2026",
    "oliver/Altablage/Wohnen/Handwerker/2026-05-05_Alt.pdf": "Rechnung Montage Arbeitszeit",
}


@pytest.fixture
def client(settings: Settings) -> TestClient:
    for rel, text in EXTRA.items():
        path = settings.archive / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(make_pdf(text))
    app = create_app(settings, background=False)
    app.state.index.scan()
    app.state.index.extract_pending(app.state.make_extractor())
    c = TestClient(app)
    assert c.post("/api/login", json={"username": "oliver", "password": "geheim123"}).status_code == 200
    return c


def setup_cases(c: TestClient):
    r = c.put("/api/steuer", json={"faelle": [
        {"name": "Oliver & Hanna", "areas": ["gemeinsam", "oliver"]},
        {"name": "Mama", "areas": ["mama"]},
    ], "ki": False})
    assert r.status_code == 200, r.text
    return r.json()


def test_classify_and_year():
    assert classify("Wohnen/Handwerker", "irgendwas") == "handwerker"
    assert classify("Sonstiges", "Zuwendungsbestätigung über Geldzuwendungen") == "spenden"
    assert classify("Sonstiges", "Rechnung Malerarbeiten Arbeitszeit") == "handwerker"
    assert classify("Sonstiges", "Liebe Grüße") is None
    # words in the text win over the folder
    assert classify("Wohnen/Handwerker", "Lohnsteuerbescheinigung 2026") == "arbeit"


def test_classify_no_false_hits():
    # parts of words are no hit
    assert classify("Gesundheit/Befunde", "Operationsbericht: Spender und Empfänger") is None
    assert classify("Sonstiges", "Spende an den Tierschutzverein, 50 €") == "spenden"
    assert classify("Rechnungen/Computer", "Rechnung Monitor. Stiftung EAR für Elektro- und Elektronikgeräte") is None
    assert classify("Gesundheit/Befunde", "Rechnung 1040 professionelle Zahnreinigung") is None
    assert classify("Sonstiges", "Rechnung Kindergarten Ausflug") is None
    # mentions in documents that are never receipts
    assert classify("Versicherungen/ARAG", "Krankenversicherung, Unterhalt", "Versicherungsbedingungen ARAG") is None
    assert classify("Behörden/Sozialamt", "Deutschlandticket mtl. Abbuchung", "Kontoauszug Sparkasse") is None
    assert classify("Firma/SAP/Gehaltsmitteilungen", "Rentenversicherung lfd.", "Entgeltnachweis") is None
    assert classify("Wohnen/GWS", "Reparaturen allgemein", "Wirtschaftsplan 2026") is None
    assert classify("Wohnen/Wohnung/Verkauf", "Arbeitszimmer, Einrichtungsvorschlag", "Exposé Dessauer Str.") is None
    assert classify("Wohnen/GWS", "Versicherung abzuschliessen und zu unterhalten") is None
    # a workshop or the doctor is no § 35a work, and an invoice must say so near the top
    assert classify("Auto/T-Roc", "Rechnung Reifenwechsel Montage der Räder") is None
    assert classify("Wohnen/E.ON", "Abschlag ... " + "x " * 400 + "Rechnung Wartung des Zählers") is None
    # handwerker invoices that only say "Lohn- und Fahrtkosten"
    assert classify("Wohnen/Haus/Rechnungen", "Rechnung Fenster. Im Betrag sind Lohn- und Fahrtkosten enthalten") == "handwerker"
    assert classify("Wohnen/Haus/Rechnungen", "Weber Elektroservice. Verdrahtungsaufwand, An-/Abfahrt") == "handwerker"
    assert classify("Versicherungen/Wohngebäude", "Lohn- und Gehaltsbuchhaltung") == "versicherung"
    # folder rules find the folder anywhere below the top folder
    assert classify("Banken/DKB/Depot", "Abrechnung Kauf WKN A0RPWH") is None   # the yearly certificate counts
    assert classify("Wohnen/GWS", "Hausgeldabrechnung, Anteil 35a", "Abrechnung 2024 und Wirtschaftsplan 2026") == "handwerker"
    assert classify("Banken/DKB/Steuer", "Übersicht") == "bank"
    assert classify("Gesundheit/Zahnarzt", "Zahnarzt") == "gesundheit"
    assert classify("Banken/DKB/Kontoauszüge", "Übersicht") is None
    assert tax_year("2027-02-10", "Jahressteuerbescheinigung für das Jahr 2026") == 2026
    assert tax_year("2027-08-10", "für das Jahr 2026") == 2027
    assert tax_year("2026-04-02", "Rechnung") == 2026
    assert tax_year(None, "x") is None
    assert mappe_name(2026, "Oliver & Hanna") == "Steuer 2026 · Oliver & Hanna"


def test_cases_years_and_proposals(client: TestClient, monkeypatch):
    import ordnung.steuer as st
    monkeypatch.setattr(st.time, "strftime", lambda fmt, *a: "2026-12-12" if fmt == "%Y-%m-%d" else "2026")
    data = setup_cases(client)
    names = [f["name"] for f in data["faelle"]]
    assert names == ["Oliver & Hanna", "Mama"]
    fall = data["faelle"][0]
    assert fall["id"] == "oliver-hanna" and fall["area"] == "gemeinsam"
    assert [y["jahr"] for y in fall["jahre"]] == [2026]
    mappen = {m["name"]: m["area"] for m in client.get("/api/mappen").json()}
    assert mappen == {"Steuer 2026 · Oliver & Hanna": "gemeinsam", "Steuer 2026 · Mama": "mama"}

    props = client.get("/api/steuer/vorschlaege", params={"fall": "oliver-hanna", "jahr": 2026}).json()["items"]
    titles = {p["title"]: p["bereich"] for p in props}
    # handwerker invoice, spenden, and the certificate dated 2027 for 2026; not the one about 2025,
    # not the letter, not mama's, not the Altablage
    assert titles == {"Heizungswartung Meier": "handwerker", "Spendenquittung": "spenden",
                      "Jahressteuerbescheinigung": "bank"}
    bank = next(p for p in props if p["bereich"] == "bank")
    assert bank["date"] == "2027-02-10"
    mama = client.get("/api/steuer/vorschlaege", params={"fall": "mama", "jahr": 2026}).json()["items"]
    assert [p["title"] for p in mama] == ["Beitrag"]

    ids = {p["title"]: p["id"] for p in props}
    r = client.post("/api/steuer/entscheiden", json={"fall": "oliver-hanna", "jahr": 2026, "status": "ja",
                                                     "ids": [ids["Heizungswartung Meier"], ids["Jahressteuerbescheinigung"]]})
    assert r.json() == {"changed": 2}
    client.post("/api/steuer/entscheiden", json={"fall": "oliver-hanna", "jahr": 2026, "status": "nein",
                                                 "ids": [ids["Spendenquittung"]]})
    left = client.get("/api/steuer/vorschlaege", params={"fall": "oliver-hanna", "jahr": 2026}).json()
    assert left["items"] == [] and [d["title"] for d in left["abgelehnt"]] == ["Spendenquittung"]

    over = client.get("/api/steuer").json()["faelle"][0]["jahre"][0]
    assert over["count"] == 2 and over["vorschlaege"] == 0 and over["bereiche"] == {"handwerker": 1, "bank": 1}
    docs = client.get("/api/documents", params={"tags": "Steuer 2026 · Oliver & Hanna"}).json()
    assert docs["total"] == 2

    # ZIP is sorted into one folder per Bereich
    z = client.get("/api/steuer/download", params={"fall": "oliver-hanna", "jahr": 2026})
    assert z.status_code == 200
    names = sorted(zipfile.ZipFile(io.BytesIO(z.content)).namelist())
    assert names[0].startswith("01 Handwerker und haushaltsnahe Dienste/") and names[1].startswith("03 Bank")

    # other Bereich, and undo a "no"
    client.post("/api/steuer/bereich", json={"id": ids["Jahressteuerbescheinigung"], "bereich": "sonstiges"})
    members = client.get("/api/steuer/dokumente", params={"fall": "oliver-hanna", "jahr": 2026}).json()["items"]
    assert [m["bereich"] for m in members] == ["handwerker", "sonstiges"]
    client.post("/api/steuer/entscheiden", json={"fall": "oliver-hanna", "jahr": 2026, "status": "offen",
                                                 "ids": [ids["Spendenquittung"]]})
    assert len(client.get("/api/steuer/vorschlaege", params={"fall": "oliver-hanna", "jahr": 2026}).json()["items"]) == 1

    # done: the Mappe disappears, the year stays known and can come back
    assert client.post("/api/steuer/abschliessen", json={"fall": "oliver-hanna", "jahr": 2026}).json() == {"docs": 2}
    assert "Steuer 2026 · Oliver & Hanna" not in {m["name"] for m in client.get("/api/mappen").json()}
    year = client.get("/api/steuer").json()["faelle"][0]["jahre"][0]
    assert year["status"] == "erledigt" and year["count"] == 2
    assert client.get("/api/documents", params={"tags": "Steuer 2026 · Oliver & Hanna"}).json()["total"] == 0
    assert client.post("/api/steuer/zurueckholen", json={"fall": "oliver-hanna", "jahr": 2026}).json() == {"docs": 2}
    assert client.get("/api/documents", params={"tags": "Steuer 2026 · Oliver & Hanna"}).json()["total"] == 2


def test_new_year_and_rename(client: TestClient, monkeypatch):
    setup_cases(client)
    svc = client.app.state.steuer
    svc.ensure_years("2027-01-01")
    fall = client.get("/api/steuer").json()["faelle"][0]
    assert [y["jahr"] for y in fall["jahre"]][:2] == [2027, 2026] or [y["jahr"] for y in fall["jahre"]][0] == 2027
    # a closed year is not recreated
    client.post("/api/steuer/abschliessen", json={"fall": "mama", "jahr": 2027})
    svc.ensure_years("2027-05-01")
    mama = next(f for f in client.get("/api/steuer").json()["faelle"] if f["id"] == "mama")
    assert next(y for y in mama["jahre"] if y["jahr"] == 2027)["status"] == "erledigt"
    # renaming a case renames its open Mappen
    r = client.put("/api/steuer", json={"faelle": [
        {"id": "oliver-hanna", "name": "Wir", "areas": ["gemeinsam", "oliver"]},
        {"id": "mama", "name": "Mama", "areas": ["mama"]}]})
    assert r.status_code == 200
    names = {m["name"] for m in client.get("/api/mappen").json()}
    assert "Steuer 2027 · Wir" in names and "Steuer 2027 · Oliver & Hanna" not in names


def test_setup_is_checked(client: TestClient):
    assert client.put("/api/steuer", json={"faelle": [{"name": "X", "areas": ["gibtsnicht"]}]}).status_code == 400
    assert client.put("/api/steuer", json={"faelle": [{"name": "a,b", "areas": ["oliver"]}]}).status_code == 400


class FakeAI:
    def __init__(self):
        self.calls = []

    def load(self):
        from ordnung.ai import AIConfig
        return AIConfig(enabled=True)

    def complete(self, system, prompt, **kw):
        from ordnung.ai import Completion
        self.calls.append(prompt)
        n = prompt.count("\n[") + 1
        docs = [{"nr": i, "bereich": "sonstiges" if "Tante" in prompt.split(f"[{i}]")[1][:80] else None,
                 "grund": "Test"} for i in range(1, n + 1)]
        return Completion(text=json.dumps({"docs": docs}), model="fake", input_tokens=1, output_tokens=1,
                          cost=0.0, seconds=0.0)


def test_ai_adds_proposals_once(client: TestClient):
    setup_cases(client)
    svc = client.app.state.steuer
    svc.ensure_years("2026-12-12")
    ai = FakeAI()
    client.app.state.ai = ai
    r = client.post("/api/steuer/ki", json={"fall": "oliver-hanna", "jahr": 2026}).json()
    assert r["geprueft"] >= 1 and r["neu"] == 1 and r["offen"] == 0
    props = client.get("/api/steuer/vorschlaege", params={"fall": "oliver-hanna", "jahr": 2026}).json()["items"]
    tante = next(p for p in props if p["title"] == "Brief Tante")
    assert tante["quelle"] == "ki" and tante["grund"] == "Test"
    # nothing is asked twice
    assert client.post("/api/steuer/ki", json={"fall": "oliver-hanna", "jahr": 2026}).json()["geprueft"] == 0
    assert len(ai.calls) == 1


def test_add_year_by_hand(client: TestClient, monkeypatch):
    import ordnung.steuer as st
    monkeypatch.setattr(st.time, "strftime", lambda fmt, *a: "2026-12-12" if fmt == "%Y-%m-%d" else "2026")
    setup_cases(client)
    r = client.post("/api/steuer/jahr", json={"fall": "oliver-hanna", "jahr": 2027})
    assert r.status_code == 200 and r.json() == {"mappe": "Steuer 2027 · Oliver & Hanna"}
    mappen = {m["name"]: m["area"] for m in client.get("/api/mappen").json()}
    assert mappen["Steuer 2027 · Oliver & Hanna"] == "gemeinsam"
    # twice is harmless, an earlier return can be collected too
    assert client.post("/api/steuer/jahr", json={"fall": "oliver-hanna", "jahr": 2027}).status_code == 200
    assert client.post("/api/steuer/jahr", json={"fall": "oliver-hanna", "jahr": 2025}).status_code == 200
    years = [y["jahr"] for y in client.get("/api/steuer").json()["faelle"][0]["jahre"]]
    assert years == [2027, 2026, 2025]
    # outside the window, unknown case, closed year
    assert client.post("/api/steuer/jahr", json={"fall": "oliver-hanna", "jahr": 2028}).status_code == 400
    assert client.post("/api/steuer/jahr", json={"fall": "oliver-hanna", "jahr": 2015}).status_code == 400
    assert client.post("/api/steuer/jahr", json={"fall": "nobody", "jahr": 2027}).status_code == 404
    client.post("/api/steuer/abschliessen", json={"fall": "mama", "jahr": 2026})
    assert client.post("/api/steuer/jahr", json={"fall": "mama", "jahr": 2026}).status_code == 400
    # the new year does not come twice on New Year's Day
    client.app.state.steuer.ensure_years("2027-01-01")
    years = [y["jahr"] for y in client.get("/api/steuer").json()["faelle"][0]["jahre"]]
    assert years == [2027, 2026, 2025]


def test_dragged_into_another_year_is_not_proposed(client: TestClient, monkeypatch):
    import ordnung.steuer as st
    monkeypatch.setattr(st.time, "strftime", lambda fmt, *a: "2026-12-12" if fmt == "%Y-%m-%d" else "2026")
    setup_cases(client)
    client.post("/api/steuer/jahr", json={"fall": "oliver-hanna", "jahr": 2027})
    props = client.get("/api/steuer/vorschlaege", params={"fall": "oliver-hanna", "jahr": 2026}).json()["items"]
    doc = next(p for p in props if p["title"] == "Heizungswartung Meier")
    r = client.post("/api/tags/change", json={"ids": [doc["id"]], "add": ["Steuer 2027 · Oliver & Hanna"]})
    assert r.status_code == 200, r.text
    props = client.get("/api/steuer/vorschlaege", params={"fall": "oliver-hanna", "jahr": 2026}).json()["items"]
    assert "Heizungswartung Meier" not in {p["title"] for p in props}
    over = client.get("/api/steuer").json()["faelle"][0]["jahre"]
    assert next(y for y in over if y["jahr"] == 2027)["count"] == 1
    # choosing the Bereich in the Mappe remembers case and year
    client.post("/api/steuer/bereich", json={"id": doc["id"], "bereich": "handwerker"})
    entry = client.app.state.steuer.store.load()["docs"][doc["sha256"]]
    assert entry["fall"] == "oliver-hanna" and entry["jahr"] == 2027 and entry["bereich"] == "handwerker"


def test_old_ai_answers_are_asked_again(tmp_path):
    from ordnung.steuer import KI_VERSION, SteuerStore
    store = SteuerStore(tmp_path / "steuer.json")
    data = store.load()
    data["ki_antworten"] = {"alt": {"bereich": "arbeit", "grund": "eventuell"},
                            "neu": {"bereich": "spenden", "grund": "Spende", "v": KI_VERSION}}
    data["docs"] = {"alt": {"fall": "f", "jahr": 2026, "bereich": "arbeit", "status": "ja", "quelle": "hand"}}
    store.save(data)
    again = store.load()
    assert set(again["ki_antworten"]) == {"neu"}        # the old answer is asked again …
    assert again["docs"]["alt"]["status"] == "ja"         # … but a decision stays
