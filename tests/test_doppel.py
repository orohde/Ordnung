"""Likely duplicates: the same paper scanned twice has (nearly) the same numbers."""

from fastapi.testclient import TestClient

from ordnung.doppel import fingerprint, similarity

from conftest import make_pdf as _one_line


def make_pdf(text: str) -> bytes:
    """A page with the words in short lines (one long line runs off the page and is cut)."""
    words = text.split()
    lines = [" ".join(words[i:i + 4]) for i in range(0, len(words), 4)]
    return _one_line(") Tj 0 -14 Td (".join(lines))
from test_inbox import EXTRACT, settle
from test_inbox_areas import env, item  # noqa: F401 - the fixture
from test_inbox import process

OKT = ("Abrechnung Oktober 2026 Personal 04203 Geburt 210775 Datum 23.10.2026 SV 23210775 KK 1729101 "
       "Steuer-ID 43018235371 Brutto 2.345,67 Netto 1.678,90 LSt 234,56 IBAN DE12500105170648489890 "
       "RV 218,15 KV 191,23")
# the same page scanned again: one amount misread, the lines in another order
OKT2 = ("Personal 04203 Geburt 210775 SV 23210775 KK 1729101 Abrechnung fuer Oktober 2026 Datum 23.10.2026 "
        "Steuer-ID 43018235371 Brutto 2.345,67 LSt 234,56 Netto 1.678,90 IBAN DE12500105170648489890 "
        "RV 218,15 KV 19l,23")
SEP = ("Abrechnung September 2026 Personal 04203 Geburt 210775 Datum 23.09.2026 SV 23210775 KK 1729101 "
       "Steuer-ID 43018235371 Brutto 2.310,11 Netto 1.655,02 LSt 229,87 IBAN DE12500105170648489890 "
       "RV 214,80 KV 188,30")


def test_fingerprint_tells_a_rescan_from_the_next_month():
    assert "23102026" in fingerprint(OKT) and "234567" in fingerprint(OKT) and "2026" in fingerprint(OKT)
    assert similarity(fingerprint(OKT), fingerprint(OKT2)) >= 0.8
    assert similarity(fingerprint(OKT), fingerprint(SEP)) < 0.5
    assert fingerprint("Kein Betrag, nur 12 und 345") == frozenset()


def drop(app, tmp_path, rel, text):
    pdf = tmp_path / "scanner" / rel
    pdf.write_bytes(make_pdf(text))
    settle(pdf)
    process(app)


def archive(app, tmp_path, files: dict[str, str]):
    root = tmp_path / "dokumente"
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_bytes(make_pdf(text))
    app.state.index.scan()
    app.state.index.extract_pending(EXTRACT)


def test_pairs_in_the_archive(env, tmp_path):
    app, admin, erika = env
    archive(app, tmp_path, {
        "erika/Apotheke/2026-10-01_Gehaltsabrechnung Oktober.pdf": OKT,
        "erika/Apotheke/2026-10-23_Gehaltsabrechnung Oktober 2026.pdf": OKT2,
        "erika/Apotheke/2026-09-01_Gehaltsabrechnung September.pdf": SEP,
        "oliver/Kopien/2026-10-01_Kopie fuer Oliver.pdf": OKT,          # another area: not compared
    })
    pairs = erika.get("/api/doppel").json()["pairs"]
    assert len(pairs) == 1
    a, b = pairs[0]["a"], pairs[0]["b"]
    assert (a["title"], b["title"]) == ("Gehaltsabrechnung Oktober", "Gehaltsabrechnung Oktober 2026")
    assert pairs[0]["score"] >= 0.8 and not pairs[0]["same_file"]
    assert len(admin.get("/api/doppel").json()["pairs"]) == 1
    gast = TestClient(app)
    assert gast.post("/api/login", json={"username": "gast", "password": "gast-pass-2026"}).status_code == 200
    assert gast.get("/api/doppel").json()["pairs"] == []                 # not his area
    assert gast.post("/api/doppel/kein-doppel", json={"a": a["sha256"], "b": b["sha256"]}).status_code == 404
    # "not a duplicate" is remembered
    assert erika.post("/api/doppel/kein-doppel", json={"a": b["sha256"], "b": a["sha256"]}).status_code == 200
    assert erika.get("/api/doppel").json()["pairs"] == []


def test_inbox_says_it_looks_filed(env, tmp_path):
    app, admin, erika = env
    archive(app, tmp_path, {"erika/Apotheke/2026-10-01_Gehaltsabrechnung Oktober.pdf": OKT,
                            "oliver/Kopien/2026-10-01_Kopie.pdf": "Kopie " + SEP})
    (tmp_path / "scanner" / "erika" / "Apotheke").mkdir()
    drop(app, tmp_path, "erika/Apotheke/20261215_scan_091655.pdf", OKT2)
    drop(app, tmp_path, "erika/Apotheke/20261215_scan_091719.pdf", SEP)     # like Oliver's, not hers
    s = item(erika, "20261215_scan_091655.pdf")["suggestion"]
    assert s["duplicate"] is None
    assert s["similar"]["path"] == "erika/Apotheke/2026-10-01_Gehaltsabrechnung Oktober.pdf"
    assert s["similar"]["score"] >= 0.8
    assert item(erika, "20261215_scan_091719.pdf")["suggestion"]["similar"] is None
    # filing all that agree leaves a likely duplicate alone
    assert app.state.inbox.file_all("all")["filed"] == 1
    assert item(erika, "20261215_scan_091655.pdf")["status"] == "new"


def test_hint_only_where_the_user_may_read(env, tmp_path):
    """A letter for Oliver that Erika scanned shows her no path from Oliver's area."""
    app, admin, erika = env
    archive(app, tmp_path, {"oliver/Steuer/2026-10-01_Bescheid.pdf": "Bescheid fuer Oliver " + OKT})
    drop(app, tmp_path, "erika/Bescheid Scan.pdf", "Bescheid fuer Oliver " + OKT2)
    assert item(admin, "Bescheid Scan.pdf")["suggestion"]["similar"]["area"] == "oliver"
    assert item(erika, "Bescheid Scan.pdf")["suggestion"]["similar"] is None


def test_badge_counts_in_the_background(env, tmp_path):
    """/api/status never waits for the search: it starts it and tells the number once known."""
    import time
    app, admin, erika = env
    archive(app, tmp_path, {"erika/Apotheke/2026-10-01_A.pdf": OKT, "erika/Apotheke/2026-10-23_B.pdf": OKT2})
    first = erika.get("/api/status").json()["duplikate"]
    for _ in range(50):
        if erika.get("/api/status").json()["duplikate"] == 1:
            break
        time.sleep(0.05)
    assert first in (None, 1) and erika.get("/api/status").json()["duplikate"] == 1
    pair = erika.get("/api/doppel").json()["pairs"][0]
    erika.post("/api/doppel/kein-doppel", json={"a": pair["a"]["sha256"], "b": pair["b"]["sha256"]})
    assert erika.get("/api/doppel").json()["pairs"] == []
    assert erika.get("/api/status").json()["duplikate"] == 0


def test_a_word_file_and_its_pdf_are_no_pair(env, tmp_path):
    """Draft and sent copy, not the same paper scanned twice; a scan and a photo still are."""
    import io
    import zipfile
    from ordnung.doppel import kind
    assert kind("a/Brief.PDF") == kind("a/Foto.jpg") == "paper" and kind("a/Brief.docx") == "docx"
    app, admin, erika = env
    archive(app, tmp_path, {"erika/Bewerbung/2017-04-07_Lebenslauf.pdf": OKT})
    word = io.BytesIO()
    with zipfile.ZipFile(word, "w") as z:
        z.writestr("word/document.xml", "<w:document><w:body>" + "".join(
            f"<w:p>{line}</w:p>" for line in OKT.split("  ")) + "</w:body></w:document>")
    (tmp_path / "dokumente/erika/Bewerbung/2017-04-07_Lebenslauf.docx").write_bytes(word.getvalue())
    app.state.index.scan()
    app.state.index.extract_pending(EXTRACT)
    assert erika.get("/api/doppel").json()["pairs"] == []
    assert app.state.doppel.similar(OKT2, {"erika"}, name="Scan.pdf")["path"].endswith(".pdf")
    assert app.state.doppel.similar(OKT2, {"erika"}, name="Entwurf.docx")["path"].endswith(".docx")
