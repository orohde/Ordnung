"""Control characters in a PDF's text layer (DKB marks hyphenation points with U+0002)."""

from fastapi.testclient import TestClient

from ordnung.app import create_app
from ordnung.textextract import _clean, strip_controls

from test_inbox import EXTRACT


def test_hyphenation_marks_vanish_other_controls_become_spaces():
    assert strip_controls("Abrech\x02nungs-/\nBuchungs\x02datum") == "Abrechnungs-/\nBuchungsdatum"
    assert strip_controls("Ab­rechnung") == "Abrechnung"
    assert strip_controls("A\x01B\x1fC\x7fD") == "A B C D"
    assert strip_controls("Zeile\n\tEinzug") == "Zeile\n\tEinzug"            # line breaks and tabs stay
    assert _clean("Buchungs\x02datum \x03 Ende") == "Buchungsdatum Ende"


def test_stored_texts_are_cleaned_once_and_found_again(settings):
    app = create_app(settings, background=False)
    index = app.state.index
    index.scan()
    index.extract_pending(EXTRACT)
    client = TestClient(app)
    assert client.post("/api/login", json={"username": "oliver", "password": "geheim123"}).status_code == 200
    # as an older version stored it: with the DKB's marks in the text and in the full-text index
    with index.connect() as con:
        sha = con.execute("SELECT sha256 FROM files WHERE path LIKE '%Kontoauszug%'").fetchone()[0]
        dirty = "Erlaeuterungen Abrech\x02nungsdatum Buchungs\x02datum"
        con.execute("UPDATE texts SET body=? WHERE sha256=?", (dirty, sha))
        con.execute("UPDATE fts SET body=? WHERE rowid IN (SELECT id FROM files WHERE sha256=?)", (dirty, sha))
        con.execute("DELETE FROM meta WHERE key='texts_clean'")
    assert client.get("/api/documents?q=Abrechnungsdatum").json()["total"] == 0
    assert index.clean_stored_texts() == 1
    assert index.document_text(sha) == "Erlaeuterungen Abrechnungsdatum Buchungsdatum"
    assert client.get("/api/documents?q=Abrechnungsdatum").json()["total"] == 1
    assert index.clean_stored_texts() == 0                                  # only once
