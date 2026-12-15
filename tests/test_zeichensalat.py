"""Text layers that are there but only symbols (a font without a proper character map):
such pages are read as pictures, and texts stored that way go back into the queue once."""

from ordnung import textextract
from ordnung.textextract import extract, garbled, readable

from conftest import make_pdf as _one_line
from test_inbox import EXTRACT

# what pdfium reads from such a page (the GWS minutes); no brackets, they would end the PDF string
SALAT = ("!\" # $%& ;,+<7*=4 >,*66?+7@3*.+6A BC7.*@D EF/GE/HEH8 :@577A G9AGE J4, %73A GK4GE J4, "
         ">,*66?+7@C,.A %L*7@?5=4M6.4C35.5=4 ;5,=4D N@75O,@ H*D 88898 :*3 ;,+<7*=4 ") * 3
LESBAR = ("Beschluss-Niederschrift über die ordentliche Eigentümerversammlung der Gemeinschaft. "
          "Die Tagesordnung ergibt sich aus dem Einladungsschreiben, die Einladung erging fristgerecht. ") * 2


def make_pdf(text: str) -> bytes:
    words = text.split()
    return _one_line(") Tj 0 -14 Td (".join(" ".join(words[i:i + 6]) for i in range(0, len(words), 6)))


def test_symbols_are_not_readable_words_are():
    assert readable(SALAT) < 0.1 and garbled(SALAT)
    assert readable(LESBAR) > 0.8 and not garbled(LESBAR)
    ukrainisch = "Пацієнт Шекіна Марія Вікторівна дата народження клінічні дані атипової гіперплазії " * 3
    assert not garbled(ukrainisch)                                   # Cyrillic is a script, not salad
    assert readable("12,50 34,00 2026 4711 Summe") is None           # too few words to judge
    assert not garbled("12,50 34,00 2026 4711 Summe " * 40)          # a table of numbers is fine
    assert garbled('! " #! $ % #& ! % \' ! ! ( " % ) * + , - ! . / ) 0! "#$ % % ' * 12)   # hardly a letter


def test_a_page_of_symbols_is_read_as_a_picture(tmp_path, monkeypatch):
    pdf = tmp_path / "protokoll.pdf"
    pdf.write_bytes(make_pdf(SALAT))
    monkeypatch.setattr(textextract, "tesseract_available", lambda: True)
    monkeypatch.setattr(textextract, "_ocr_page", lambda page, lang: LESBAR)
    got = extract(pdf, "pdf")
    assert got.ocr_pages == 1 and got.method == "ocr"
    assert "Eigentümerversammlung" in got.text
    # a readable text layer is left alone
    pdf.write_bytes(make_pdf(LESBAR))
    assert extract(pdf, "pdf").ocr_pages == 0


def test_the_picture_wins_only_if_it_reads_better(tmp_path, monkeypatch):
    pdf = tmp_path / "plan.pdf"
    pdf.write_bytes(make_pdf(SALAT))
    monkeypatch.setattr(textextract, "tesseract_available", lambda: True)
    monkeypatch.setattr(textextract, "_ocr_page", lambda page, lang: "~ | ~ — | ~ " * 30)
    assert "88898" in extract(pdf, "pdf").text


def test_stored_salad_is_read_again_once(settings):
    from ordnung.app import create_app
    index = create_app(settings, background=False).state.index
    index.scan()
    index.extract_pending(EXTRACT)
    with index.connect() as con:
        sha = con.execute("SELECT sha256 FROM files LIMIT 1").fetchone()[0]
        con.execute("UPDATE texts SET body=?, method='text' WHERE sha256=?", (SALAT, sha))
        con.execute("DELETE FROM meta WHERE key='texts_garbled2'")
    assert index.reread_garbled_texts() == 1
    assert sha in {row["sha256"] for row in index.pending_texts()}
    index.extract_pending(EXTRACT)
    assert index.reread_garbled_texts() == 0                         # only once
