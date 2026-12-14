from email.message import EmailMessage

import pytest
from fastapi.testclient import TestClient

from conftest import make_pdf
from ordnung.mailin import MailInbox, MailStore, _auth_failed
from ordnung.users import UserError, UserStore
from test_api import client, login  # noqa: F401  (fixture)


def _mail(sender="hanna@example.org", pdfs=(("Rechnung.pdf", "Rechnung Zahnarzt"),), auth=None, subject="Fwd: Rechnung",
          body="Bitte ablegen."):
    msg = EmailMessage()
    msg["From"] = f"Hanna <{sender}>"
    msg["To"] = "eingang@rohde.one"
    msg["Subject"] = subject
    if auth:
        msg["Authentication-Results"] = auth
    msg.set_content(body)
    for name, text in pdfs:
        msg.add_attachment(make_pdf(text), maintype="application", subtype="pdf", filename=name)
    return msg


@pytest.fixture
def mailbox(tmp_path):
    users = UserStore(tmp_path / "users.json")
    users.create("oliver", "geheim-geheim-1", is_admin=True, emails=["Oliver@Example.org"])
    users.create("hanna", "geheim-geheim-2", areas={"hanna": "write", "gemeinsam": "write"},
                 emails=["hanna@example.org"])
    store = MailStore(tmp_path / "mail.json")
    return MailInbox(store, users, tmp_path / "mail", 10), users


def test_emails_are_checked_and_unique(mailbox):
    _, users = mailbox
    assert users.get("oliver").emails == ["oliver@example.org"]
    assert users.by_email("OLIVER@example.org").name == "oliver"
    with pytest.raises(UserError, match="already belongs to hanna"):
        users.update("oliver", emails=["hanna@example.org"])
    with pytest.raises(UserError, match="invalid e-mail"):
        users.update("oliver", emails=["kein-at-zeichen"])
    assert users.get("hanna").own_area() == "hanna"
    users.update("hanna", mail_area="gemeinsam")
    assert users.get("hanna").own_area() == "gemeinsam"


def test_known_sender_pdfs_land_in_her_area(mailbox, tmp_path):
    inbox, _ = mailbox
    msg = _mail(pdfs=(("Rechnung.pdf", "Rechnung"), ("Rechnung.pdf", "Rechnung"), ("Beleg.pdf", "Beleg")))
    msg.add_attachment(b"GIF89a", maintype="image", subtype="gif", filename="logo.gif")
    event = inbox.process(msg.as_bytes())
    assert event["result"] == "accepted" and event["area"] == "hanna"
    assert sorted(event["files"]) == ["Beleg.pdf", "Rechnung.pdf"]          # same PDF only once, no GIF
    assert sorted(p.name for p in (tmp_path / "mail/hanna").iterdir()) == ["Beleg.pdf", "Rechnung.pdf"]


def test_forwarded_mail_inside_a_mail(mailbox):
    inbox, _ = mailbox
    outer = EmailMessage()
    outer["From"] = "oliver@example.org"
    outer["Subject"] = "Fwd"
    outer.set_content("siehe Anhang")
    outer.add_attachment(_mail(sender="buchhaltung@firma.de"))
    event = inbox.process(outer.as_bytes())
    assert event["result"] == "accepted" and event["user"] == "oliver" and event["area"] == "oliver"


@pytest.mark.parametrize("kwargs, reason", [
    ({"sender": "fremd@spam.example"}, "unknown_sender"),
    ({"pdfs": (), "body": "   "}, "no_pdf"),
    ({"auth": "mx.infomaniak.com; spf=fail smtp.mailfrom=example.org; dkim=none; dmarc=fail"}, "forged"),
])
def test_refused(mailbox, tmp_path, kwargs, reason):
    inbox, _ = mailbox
    event = inbox.process(_mail(**kwargs).as_bytes())
    assert (event["result"], event["reason"]) == ("rejected", reason)
    assert not (tmp_path / "mail").exists()


def test_auth_results():
    def check(value):
        msg = EmailMessage()
        if value:
            msg["Authentication-Results"] = value
        return _auth_failed(msg)
    assert not check(None)                                      # no header: nothing to go by
    assert not check("mx; spf=pass; dkim=pass; dmarc=pass")
    assert not check("mx; spf=softfail; dkim=pass")             # forwarded mails often break SPF only
    assert check("mx; spf=fail; dkim=fail")
    assert check("mx; spf=pass; dmarc=fail")


class FakeIMAP:
    capabilities = ("IMAP4REV1", "MOVE")

    def __init__(self, mails, rejected=()):
        self.mails = dict(mails)
        self.rejected = list(rejected)       # uids already in "Abgelehnt"
        self.moved = {}
        self.deleted = []
        self.folder = "INBOX"
        self.searched = None

    def select(self, folder, readonly=False):
        self.folder = folder.strip('"')
        return "OK", [str(len(self.mails)).encode()]

    def expunge(self):
        return "OK", []

    def create(self, folder):
        return "NO", [b"exists"]

    def uid(self, cmd, *args):
        if cmd == "SEARCH" and self.folder == "Abgelehnt":
            self.searched = args
            return "OK", [b" ".join(self.rejected)]
        if cmd == "SEARCH":
            return "OK", [b" ".join(self.mails)]
        if cmd == "STORE":
            self.deleted.append((self.folder, args[0]))
            self.mails.pop(args[0], None) if self.folder == "INBOX" else None
            return "OK", []
        if cmd == "FETCH":
            return "OK", [(b"1 (BODY[] {n}", self.mails[args[0]]), b")"]
        if cmd == "MOVE":
            self.moved[args[0]] = args[1].strip('"')
            del self.mails[args[0]]
            return "OK", []
        raise AssertionError(cmd)

    def logout(self):
        pass


def test_fetch_moves_mails(mailbox, monkeypatch):
    inbox, _ = mailbox
    inbox.store.update({"enabled": True, "host": "imap.example.org", "user": "eingang", "password": "pw"})
    fake = FakeIMAP({b"1": _mail().as_bytes(), b"2": _mail(sender="x@spam.example").as_bytes()})
    monkeypatch.setattr(inbox, "_connect", lambda config: fake)
    assert inbox.fetch() == {"started": True, "mails": 2, "accepted": 1, "files": 1, "rejected": 1}
    assert fake.moved == {b"1": "Abgelegt", b"2": "Abgelehnt"}
    events = inbox.store.events()
    assert [e["result"] for e in events] == ["rejected", "accepted"]      # newest first


def test_api_and_inbox(client: TestClient, settings):  # noqa: F811
    login(client, "oliver", "geheim123")
    res = client.put("/api/mail", json={"enabled": True, "host": "imap.example.org", "user": "eingang", "password": "geheim"})
    assert res.status_code == 200 and res.json()["has_password"] and "password" not in res.json()
    assert "geheim" not in client.get("/api/mail").text
    assert client.put("/api/mail", json={"clear_password": True}).status_code == 400   # still switched on
    assert client.patch("/api/users/oliver", json={"emails": ["oliver@example.org"]}).json()["mail_target"] == "oliver"
    event = client.app.state.mail.process(_mail(sender="oliver@example.org").as_bytes())
    assert event["result"] == "accepted"
    files = client.app.state.mail.target / "oliver"
    import os, time
    past = time.time() - 60
    for p in files.iterdir():
        os.utime(p, (past, past))
    client.app.state.inbox.scan()
    items = [i for i in client.get("/api/inbox").json()["items"] if i["inbox"] == "mail"]
    assert [i["rel"] for i in items] == ["oliver/Rechnung.pdf"]
    client.app.state.inbox.extract_pending(client.app.state.make_extractor())
    item = next(i for i in client.get("/api/inbox").json()["items"] if i["inbox"] == "mail")
    assert item["suggestion"]["area"] == "oliver"


def test_refused_mails_are_deleted_after_the_set_days(mailbox, monkeypatch):
    inbox, _ = mailbox
    inbox.store.update({"enabled": True, "host": "imap.example.org", "user": "eingang", "password": "pw"})
    assert inbox.store.load().reject_days == 7
    fake = FakeIMAP({}, rejected=[b"7", b"8"])
    monkeypatch.setattr(inbox, "_connect", lambda config: fake)
    inbox.fetch()
    assert fake.deleted == [("Abgelehnt", b"7"), ("Abgelehnt", b"8")]
    assert fake.searched[1] == "BEFORE" and fake.searched[2][3:6] in (
        "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())
    fake.deleted.clear()
    inbox.fetch()                                   # at most once an hour
    assert fake.deleted == []


def test_zero_days_deletes_at_once(mailbox, monkeypatch):
    inbox, _ = mailbox
    inbox.store.update({"enabled": True, "host": "imap.example.org", "user": "eingang", "password": "pw",
                        "reject_days": 0})
    fake = FakeIMAP({b"1": _mail(sender="x@spam.example").as_bytes(), b"2": _mail().as_bytes()})
    monkeypatch.setattr(inbox, "_connect", lambda config: fake)
    inbox.fetch()
    assert ("INBOX", b"1") in fake.deleted and fake.moved == {b"2": "Abgelegt"}
    with pytest.raises(Exception, match="days"):
        inbox.store.update({"reject_days": -1})


LONG = ("Sehr geehrte Frau Rohde,\n\nanbei die Unterlagen zu Ihrem Vertrag. Bitte beachten Sie die geänderten "
        "Bedingungen ab dem 1. Januar: Der Beitrag steigt um 3,50 € im Monat, die Kündigungsfrist bleibt bei "
        "drei Monaten zum Jahresende. Bei Fragen erreichen Sie uns werktags von 8 bis 18 Uhr.\n\n"
        "Mit freundlichen Grüßen\nIhre Versicherung „Muster“")


def test_mail_without_attachment_becomes_a_pdf_of_its_own(mailbox, tmp_path):
    from ordnung.textextract import extract_pdf
    inbox, _ = mailbox
    event = inbox.process(_mail(pdfs=(), subject="Ihr Vertrag", body=LONG).as_bytes())
    assert event["result"] == "accepted" and event["files"] == ["E-Mail Ihr Vertrag.pdf"]
    path = tmp_path / "mail/hanna/E-Mail Ihr Vertrag.pdf"
    assert path.read_bytes().startswith(b"%PDF-")
    text = " ".join(extract_pdf(path, False, "deu", 1).text.split())
    for word in ("Von: Hanna", "Betreff: Ihr Vertrag", "Kündigungsfrist", "3,50 €", "„Muster“"):
        assert word in text, (word, text)


def test_mail_text_beside_attachments_only_when_it_says_something(mailbox):
    inbox, _ = mailbox
    short = inbox.process(_mail().as_bytes())                       # "Bitte ablegen." – not worth a document
    assert short["files"] == ["Rechnung.pdf"]
    long = inbox.process(_mail(pdfs=(("Police.pdf", "Police"),), subject="Vertrag", body=LONG).as_bytes())
    assert sorted(long["files"]) == ["E-Mail Vertrag.pdf", "Police.pdf"]


def test_html_mail_and_long_mail(mailbox, tmp_path):
    from ordnung.mailpdf import html_to_text, text_pdf
    assert html_to_text("<html><head><style>p{}</style></head><body><p>Hallo &amp; gr&uuml;&szlig;e</p>"
                        "<p>Zeile 2</p></body></html>") == "Hallo & grüße\n\nZeile 2"
    inbox, _ = mailbox
    msg = _mail(pdfs=(), subject="Newsletter", body="Text")
    msg.add_alternative("<p>Nur <b>HTML</b> zählt hier nicht</p>", subtype="html")
    assert inbox.process(msg.as_bytes())["result"] == "accepted"
    big = text_pdf(_mail(pdfs=(), body="Zeile\n" * 500))           # several pages, still one valid PDF
    assert big.count(b"/Type /Page ") > 5 and big.rstrip().endswith(b"%%EOF")


def test_file_name_and_text_are_tidied():
    from ordnung.mailpdf import _clean, file_title
    assert file_title("Fwd: [TEST]-Abonnement bestätigt") == "TEST-Abonnement bestätigt"
    assert file_title("AW: WG: Re[2]: Angebot: Küche") == "Angebot - Küche"
    assert file_title("Fwd:") == ""
    assert _clean("Paddle\u200b.com\u00ad ok") == "Paddle.com ok"
    assert _clean("siehe https://portal.example.com/x?token=" + "a" * 200 + " danke") == \
        "siehe portal.example.com/… danke"
    assert _clean("kurz https://example.com/a") == "kurz https://example.com/a"


def test_web_pictures_only_from_the_internet():
    from ordnung.mailpdf import _public_host
    for host in ("localhost", "127.0.0.1", "10.10.20.20", "192.168.1.1", "169.254.169.254", "::1", "",
                 "gibt-es-nicht.invalid"):
        assert not _public_host(host), host
    assert _public_host("8.8.8.8")


def test_html_mail_keeps_its_look(mailbox, tmp_path):
    pytest.importorskip("weasyprint")
    from ordnung.mailpdf import html_pdf
    from ordnung.textextract import extract_pdf
    msg = _mail(pdfs=(), subject="Fwd: [TEST]-Abonnement bestätigt", body="Text")
    msg.add_alternative('<html><head><style>h1{color:#123}</style><script>x()</script></head><body>'
                        '<h1>Abonnement bestätigt</h1><img src="cid:logo"><img src="http://127.0.0.1/p.png">'
                        '<table><tr><td>Betrag</td><td><b>117,81 €</b></td></tr></table></body></html>',
                        subtype="html")
    msg.get_payload()[1].add_related(b"GIF89a", "image", "gif", cid="<logo>")
    data = html_pdf(msg)
    assert data.startswith(b"%PDF-")
    inbox, _ = mailbox
    event = inbox.process(msg.as_bytes())
    assert event["files"] == ["E-Mail TEST-Abonnement bestätigt.pdf"]
    text = " ".join(extract_pdf(tmp_path / "mail/hanna" / event["files"][0], False, "deu", 1).text.split())
    for word in ("Von: Hanna", "Abonnement bestätigt", "Betrag 117,81 €"):
        assert word in text, (word, text)
    assert "x()" not in text


def test_layout_failure_falls_back_to_plain(monkeypatch):
    import ordnung.mailpdf as mailpdf
    monkeypatch.setattr(mailpdf, "html_pdf", lambda msg: 1 / 0)
    data = mailpdf.mail_pdf(_mail(pdfs=(), body="Hallo"))
    assert data.startswith(b"%PDF-") and b"/Courier" in data


def _photo(size=(1200, 1600), color=(240, 240, 230)):
    import io
    import random

    from PIL import Image
    img = Image.new("RGB", size, color)
    rnd = random.Random(size[0])
    px = img.load()
    for _ in range(40000):                      # some noise, so the JPEG is the size of a real photo
        px[rnd.randrange(size[0]), rnd.randrange(size[1])] = (rnd.randrange(256),) * 3
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=90)
    return buf.getvalue()


def test_photos_become_one_pdf_logos_stay_out(mailbox, tmp_path):
    import pypdfium2 as pdfium
    inbox, _ = mailbox
    msg = _mail(pdfs=(), body="", subject="Rezept Mama")
    msg.add_attachment(_photo(), maintype="image", subtype="jpeg", filename="IMG_0001.jpeg")
    msg.add_attachment(_photo((1500, 1000)), maintype="image", subtype="jpeg", filename="IMG_0002.jpeg")
    msg.add_attachment(_photo((200, 80)), maintype="image", subtype="jpeg", filename="logo.jpg")
    event = inbox.process(msg.as_bytes())
    assert event["result"] == "accepted" and event["files"] == ["Rezept Mama.pdf"]
    pdf = pdfium.PdfDocument((tmp_path / "mail/hanna/Rezept Mama.pdf").read_bytes())
    assert len(pdf) == 2                                          # both photos, not the logo
    pdf.close()


def test_photo_beside_pdf_and_without_subject(mailbox, tmp_path):
    inbox, _ = mailbox
    msg = _mail(subject="")
    msg.add_attachment(_photo(), maintype="image", subtype="jpeg", filename="IMG_0003.jpeg")
    event = inbox.process(msg.as_bytes())
    assert sorted(event["files"]) == ["Foto.pdf", "Rechnung.pdf"]


def test_only_a_small_picture_is_still_refused(mailbox):
    inbox, _ = mailbox
    msg = _mail(pdfs=(), body="")
    msg.add_attachment(_photo((300, 100)), maintype="image", subtype="png", filename="signatur.png")
    assert inbox.process(msg.as_bytes())["reason"] == "no_pdf"


def _docx(media=(), textbox=True, text="Rp. Arexvy"):
    import io
    import zipfile
    body = f"<w:txbxContent><w:p><w:r><w:t>{text}</w:t></w:r></w:p></w:txbxContent>" if textbox else \
        f"<w:p><w:r><w:t>{text}</w:t></w:r></w:p>"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("word/document.xml", f'<w:document xmlns:w="w"><w:body>{body}</w:body></w:document>')
        for name, data in media:
            z.writestr(f"word/media/{name}", data)
    return buf.getvalue()


def test_scan_to_word_becomes_pdf(mailbox, tmp_path):
    import pypdfium2 as pdfium
    inbox, _ = mailbox
    msg = _mail(pdfs=(), body="Die Bilddaten wurden angehängt.", subject="From_BrotherDevice")
    msg.add_attachment(_docx(media=(("image10.jpg", _photo((1000, 1400))), ("image2.jpg", _photo((1600, 1200))))),
                       maintype="application", subtype="octet-stream", filename="20261130111508_001.docx")
    event = inbox.process(msg.as_bytes())
    assert event["result"] == "accepted" and event["files"] == ["20261130111508_001.pdf"]   # no PDF of the mail text
    pdf = pdfium.PdfDocument((tmp_path / "mail/hanna/20261130111508_001.pdf").read_bytes())
    assert len(pdf) == 2
    assert pdf[0].get_size()[0] > pdf[0].get_size()[1]      # image2 before image10
    pdf.close()


def test_ordinary_word_file_comes_along(mailbox, tmp_path):
    inbox, _ = mailbox
    msg = _mail(pdfs=(), body="Anbei der Vertrag.")
    msg.add_attachment(_docx(textbox=False, text="Mietvertrag"), maintype="application",
                       subtype="vnd.openxmlformats-officedocument.wordprocessingml.document", filename="Vertrag.docx")
    msg.add_attachment(b"PK-kaputt", maintype="application", subtype="octet-stream", filename="kaputt.docx")
    event = inbox.process(msg.as_bytes())
    assert sorted(event["files"]) == ["Vertrag.docx", "kaputt.docx"]
    assert (tmp_path / "mail/hanna/Vertrag.docx").read_bytes().startswith(b"PK")
