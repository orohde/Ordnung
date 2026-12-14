"""Aufstellung: a Mappe as a table of its documents' fields with sums, as JSON and CSV."""

from fastapi.testclient import TestClient

from test_felder import client, doc_id  # noqa: F401  (fixture)


def test_aufstellung_sums_and_csv(client: TestClient):
    assert client.post("/api/mappen", json={"name": "Führerschein", "area": "oliver"}).status_code == 201
    kto, wg = doc_id(client, "Kontoauszug"), doc_id(client, "Wohngebäude")
    assert client.post("/api/tags/change", json={"ids": [kto, wg], "add": ["Führerschein", "Bezahlt"]}).status_code == 200
    assert client.put(f"/api/documents/{kto}/felder", json={
        "vorlage": "rechnung", "werte": {"rechnungsnummer": "1852-1-5300", "leistung": "Grundbetrag",
                                         "betrag": "500,00 €"}}).status_code == 200
    assert client.put(f"/api/documents/{wg}/felder", json={
        "vorlage": "rechnung", "werte": {"leistung": "=2 × Übungsfahrt", "betrag": "173,34"}}).status_code == 200

    table = client.get("/api/mappen/aufstellung", params={"name": "führerschein"}).json()
    assert table["mappe"] == "Führerschein"
    assert [c["name"] for c in table["spalten"]] == ["rechnungsnummer", "leistung", "betrag"]
    assert table["summen"]["betrag"] == {"summe": "673.34", "anzahl": 2}
    assert [r["date"] for r in table["zeilen"]] == sorted(r["date"] for r in table["zeilen"])
    assert all(r["tags"] == ["Bezahlt"] for r in table["zeilen"])      # the Mappe itself is left out
    assert table["ohne_felder"] == 0

    res = client.get("/api/mappen/aufstellung", params={"name": "Führerschein", "format": "csv"})
    assert res.status_code == 200 and res.headers["content-type"].startswith("text/csv")
    text = res.content.decode("utf-8-sig")
    assert text.splitlines()[0] == "Datum;Titel;Rechnungsnummer;Leistung;Betrag;Tags;Ablage"
    assert "500,00" in text and "Summe;;;673,34" in text
    assert ";'=2 × Übungsfahrt;" in text                             # no formula in a spreadsheet


def test_aufstellung_lists_documents_without_fields(client: TestClient):
    assert client.post("/api/mappen", json={"name": "Leer", "area": "oliver"}).status_code == 201
    assert client.get("/api/mappen/aufstellung", params={"name": "Leer"}).json()["zeilen"] == []
    kto = doc_id(client, "Kontoauszug")
    client.post("/api/tags/change", json={"ids": [kto], "add": ["Leer"]})
    table = client.get("/api/mappen/aufstellung", params={"name": "Leer"}).json()
    assert table["ohne_felder"] == 1 and table["spalten"] == [] and table["summen"] == {}
    assert client.get("/api/mappen/aufstellung", params={"name": "Gibt es nicht"}).status_code == 404


def test_app_key_reads_aufstellung_for_a_person(client: TestClient):
    """Another app (Wissen!) shows a Mappe for the person looking at it – with that person's rights only."""
    assert client.post("/api/users", json={"name": "erika", "password": "erika-pass-2026",
                                           "areas": {"erika": "write"}}).status_code == 201
    assert client.post("/api/mappen", json={"name": "Oliver privat", "area": "oliver"}).status_code == 201
    assert client.post("/api/mappen", json={"name": "Erikas Rezepte", "area": "erika"}).status_code == 201
    made = client.post("/api/security/api-keys", json={"name": "Wissen!", "right": "app"}).json()
    assert made["right"] == "app"
    client.cookies.clear()
    key = {"Authorization": f"Bearer {made['token']}"}

    def as_(person):
        return {**key, "X-Ordnung-User": person} if person else key

    # without a person, or for one Ordnung! does not know: nothing
    assert client.get("/api/mappen/aufstellung", params={"name": "Erikas Rezepte"}, headers=as_("")).status_code == 403
    assert client.get("/api/mappen", headers=as_("niemand")).status_code == 403
    # Erika sees her Mappe, not Oliver's
    assert client.get("/api/mappen/aufstellung", params={"name": "Erikas Rezepte"}, headers=as_("erika")).status_code == 200
    assert client.get("/api/mappen/aufstellung", params={"name": "Oliver privat"}, headers=as_("erika")).status_code == 404
    assert [m["name"] for m in client.get("/api/mappen", headers=as_("erika")).json()] == ["Erikas Rezepte"]
    assert all(m["writable"] for m in client.get("/api/mappen", headers=as_("erika")).json())   # her own rights
    # Oliver (admin) reads both
    assert client.get("/api/mappen/aufstellung", params={"name": "Oliver privat"}, headers=as_("oliver")).status_code == 200
    # nothing else: no trash, no Mappen changes – not even for the administrator
    assert client.get("/api/trash", headers=as_("oliver")).status_code == 403
    assert client.get("/api/me", headers=as_("oliver")).status_code == 403
    assert client.post("/api/mappen", json={"name": "X", "area": "oliver"}, headers=as_("oliver")).status_code == 403
    assert client.delete("/api/mappen", params={"name": "Oliver privat"}, headers=as_("oliver")).status_code == 403
