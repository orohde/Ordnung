"""A mail as a PDF of its own: head (from, to, date, subject) and the mail, as real text that can be found.

The mail is laid out as it looks in a mail program (WeasyPrint): HTML with its formatting, images sent
along in the mail and pictures it links to on the web; plain text as it was written. Addresses inside
the own network are never fetched, nor anything but images and style sheets, and only for a short time.

If that fails (or WeasyPrint is missing), a plain PDF is written by hand instead: the text in Courier,
one of the fonts every PDF reader has, in WinAnsi encoding. That covers German (umlauts, ß, „“, €);
signs beyond it become "?".
"""

from __future__ import annotations

import html
import ipaddress
import logging
import re
import socket
import textwrap
import time
import unicodedata
import urllib.parse
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser

log = logging.getLogger("ordnung.mail")

PAGE_W, PAGE_H = 595, 842          # A4 in points
MARGIN = 56
SIZE = 10
LEADING = 13
COLS = int((PAGE_W - 2 * MARGIN) / (SIZE * 0.6))      # Courier: every sign is 0.6 em wide
ROWS = int((PAGE_H - 2 * MARGIN) / LEADING)
MAX_PAGES = 60


class _Text(HTMLParser):
    """Plain text from a mail's HTML: blocks become line breaks, style and script are dropped."""
    BLOCKS = {"p", "div", "br", "tr", "li", "h1", "h2", "h3", "h4", "h5", "h6", "table", "blockquote", "hr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script", "head", "title"):
            self.skip += 1
        elif tag in self.BLOCKS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("style", "script", "head", "title"):
            self.skip = max(0, self.skip - 1)
        elif tag in self.BLOCKS:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(re.sub(r"[ \t\r\n]+", " ", data))


def html_to_text(markup: str) -> str:
    parser = _Text()
    parser.feed(markup)
    text = html.unescape("".join(parser.parts))
    lines = [line.strip() for line in text.split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def _forwarded(msg) -> list:
    """Mails attached to this one, not those attached inside them (body_text reaches those itself)."""
    found = []
    for part in msg.iter_parts() if msg.is_multipart() else []:
        if part.get_content_type() == "message/rfc822":
            found.append(part)
        elif part.is_multipart():
            found += _forwarded(part)
    return found


def body_text(msg) -> str:
    """The readable text of a mail: the plain part if there is one, else the HTML part as text.
    A mail forwarded as an attachment adds its own head and text below."""
    text = ""
    part = msg.get_body(preferencelist=("plain", "html"))
    if part is not None:
        content = part.get_content()
        text = html_to_text(content) if part.get_content_type() == "text/html" else content
    for inner in _forwarded(msg):
        for forwarded in inner.iter_parts():
            head = "\n".join(f"{label}: {forwarded.get(key)}" for key, label in
                             (("From", "Von"), ("Date", "Datum"), ("Subject", "Betreff")) if forwarded.get(key))
            text += "\n\n---------- Weitergeleitete Nachricht ----------\n" + head + "\n\n" + body_text(forwarded)
    return re.sub(r"\n{3,}", "\n\n", _clean(text.replace("\r\n", "\n"))).strip()


LONG_LINK = 80


def _short_link(match: re.Match) -> str:
    url = match.group(0)
    if len(url) <= LONG_LINK:
        return url
    host = urllib.parse.urlsplit(url).netloc
    return f"{host}/…" if host else url[:LONG_LINK] + "…"


def _clean(text: str) -> str:
    """Drop invisible format signs (zero width space, soft hyphen, …) and cut endless links to their host."""
    text = "".join(c for c in text if c in "\n\t" or unicodedata.category(c) not in ("Cf", "Cc", "Co"))
    return re.sub(r"https?://[^\s<>\"]+", _short_link, text)


SUBJECT_PREFIX = re.compile(r"^\s*((fwd?|wg|aw|re|sv|tr|antw|weitergeleitet)\s*(\[\d+\])?\s*:\s*)+", re.I)


def file_title(subject: str) -> str:
    """The subject as part of a file name: without Fwd:/WG:/AW: in front and without brackets."""
    title = SUBJECT_PREFIX.sub("", subject or "")
    title = re.sub(r"[\[\]{}]", "", title)
    return re.sub(r"\s*[:/\\|]\s*", " - ", title).strip()


def _when(msg) -> str:
    try:
        return parsedate_to_datetime(str(msg.get("Date"))).strftime("%d.%m.%Y %H:%M")
    except (TypeError, ValueError):
        return str(msg.get("Date", ""))


def _lines(msg, text: str) -> list[str]:
    head = [f"{label}: {value}" for label, value in
            (("Von", msg.get("From", "")), ("An", msg.get("To", "")), ("Datum", _when(msg)),
             ("Betreff", msg.get("Subject", ""))) if str(value).strip()]
    out: list[str] = []
    for line in head:
        out += textwrap.wrap(str(line), COLS, subsequent_indent="         ") or [""]
    out.append("-" * COLS)
    out.append("")
    for line in text.split("\n"):
        line = line.rstrip().expandtabs(4)
        out += textwrap.wrap(line, COLS, break_long_words=True, replace_whitespace=False,
                             drop_whitespace=True) if line else [""]
    return out


def _escape(line: str) -> bytes:
    data = line.encode("cp1252", errors="replace")
    return data.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")


def mail_pdf(msg, text: str | None = None) -> bytes:
    """The mail as a PDF, laid out like in a mail program; plain if that is not possible."""
    try:
        return html_pdf(msg)
    except Exception as exc:  # noqa: BLE001 - a plain PDF is better than none
        log.warning("mail as PDF: layout failed (%s), plain text instead", exc)
        return text_pdf(msg, text)


def text_pdf(msg, text: str | None = None) -> bytes:
    """The mail as a plain PDF written by hand; `text` if the caller has the body text already."""
    lines = _lines(msg, body_text(msg) if text is None else text)
    pages = [lines[i:i + ROWS] for i in range(0, len(lines), ROWS)][:MAX_PAGES] or [[]]
    objects: list[bytes] = [b"", b"",
                            b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>"]
    kids = []
    for rows in pages:
        stream = b"BT /F1 %d Tf %d TL %d %d Td\n" % (SIZE, LEADING, MARGIN, PAGE_H - MARGIN - SIZE)
        stream += b"".join(b"(" + _escape(row) + b") Tj T*\n" for row in rows) + b"ET"
        objects.append(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
        objects.append(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] /Contents %d 0 R "
                       b"/Resources << /Font << /F1 3 0 R >> >> >>" % (PAGE_W, PAGE_H, len(objects)))
        kids.append(len(objects))
    objects[0] = b"<< /Type /Catalog /Pages 2 0 R >>"
    objects[1] = b"<< /Type /Pages /Kids [%s] /Count %d >>" % (b" ".join(b"%d 0 R" % k for k in kids), len(kids))
    out = b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % number + body + b"\nendobj\n"
    start = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    out += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, start)
    return out


# ------------------------------------------------------------------ laid out like the mail

FETCH_SECONDS = 20               # all web pictures of one mail together
FETCH_TIMEOUT = 5
FETCH_BYTES = 5 * 1024 * 1024
FETCH_COUNT = 60
FETCH_TYPES = ("image/", "text/css")

CSS = """
@page { size: A4; margin: 14mm 12mm 16mm; @bottom-right { content: counter(page) " / " counter(pages);
        font: 8pt 'Liberation Sans', 'DejaVu Sans', sans-serif; color: #888; } }
html, body { font-family: 'Liberation Sans', 'Helvetica Neue', Arial, 'DejaVu Sans', sans-serif; font-size: 10.5pt; }
img { max-width: 100% !important; height: auto; }
table { max-width: 100% !important; }
pre.ordnung-plain { white-space: pre-wrap; overflow-wrap: anywhere; font-family: inherit; margin: 0; }
.ordnung-head { border-collapse: collapse; width: 100%; margin: 0 0 6mm; font-size: 9.5pt;
                border-bottom: 1px solid #999; }
.ordnung-head th { text-align: left; font-weight: bold; color: #555; padding: 1pt 8pt 1pt 0; width: 1%;
                   white-space: nowrap; vertical-align: top; }
.ordnung-head td { padding: 1pt 0; vertical-align: top; overflow-wrap: anywhere; }
.ordnung-head tr:last-child th, .ordnung-head tr:last-child td { padding-bottom: 3mm; }
.ordnung-forward { margin: 8mm 0 4mm; padding-top: 2mm; border-top: 1px dashed #999; color: #555; font-size: 9.5pt; }
a { overflow-wrap: anywhere; }
"""


def _head_html(msg, labels=(("From", "Von"), ("To", "An"), ("Cc", "Kopie"), ("Date", "Datum"), ("Subject", "Betreff"))) -> str:
    rows = []
    for key, label in labels:
        value = _when(msg) if key == "Date" and msg.get("Date") else str(msg.get(key, "") or "")
        if value.strip():
            rows.append(f"<tr><th>{label}:</th><td>{html.escape(value)}</td></tr>")
    return "".join(rows)


def _cid_parts(msg) -> dict[str, object]:
    found = {}
    for part in msg.walk():
        cid = str(part.get("Content-ID", "") or "").strip().strip("<>")
        if cid and not part.is_multipart():
            found[cid] = part
    return found


def _strip_document(markup: str) -> tuple[str, str]:
    """Style sheets and body of one HTML document, so several (forwarded) mails fit into one page."""
    styles = "".join(re.findall(r"<style\b[^>]*>.*?</style>", markup, re.S | re.I))
    markup = re.sub(r"<(script|head|title)\b.*?</\1\s*>", "", markup, flags=re.S | re.I)
    body = re.search(r"<body\b[^>]*>(.*)</body\s*>", markup, re.S | re.I)
    body_html = body.group(1) if body else re.sub(r"</?(html|body|!doctype)\b[^>]*>", "", markup, flags=re.I)
    return styles, body_html


def _body_html(msg) -> str:
    """The readable part of a mail as HTML: the HTML part if there is one, else the plain text."""
    out = ""
    part = msg.get_body(preferencelist=("html", "plain"))
    if part is not None:
        content = part.get_content()
        if part.get_content_type() == "text/html":
            styles, body = _strip_document(content)
            out = styles + body
        else:
            out = f'<pre class="ordnung-plain">{html.escape(_clean(content))}</pre>'
    for inner in _forwarded(msg):
        for forwarded in inner.iter_parts():
            out += ('<div class="ordnung-forward">Weitergeleitete Nachricht'
                    f'<table class="ordnung-head">{_head_html(forwarded)}</table></div>' + _body_html(forwarded))
    return out


def _public_host(host: str) -> bool:
    """True if every address of the host lies on the internet, not in the own network."""
    try:
        infos = socket.getaddrinfo(host, None)
    except OSError:
        return False
    for info in infos:
        address = ipaddress.ip_address(info[4][0].split("%")[0])
        if not address.is_global or address.is_multicast:
            return False
    return bool(infos)


def html_pdf(msg) -> bytes:
    from weasyprint import CSS as Style, HTML
    from weasyprint.urls import URLFetcher, URLFetcherResponse

    logging.getLogger("weasyprint").setLevel(logging.ERROR)
    logging.getLogger("fontTools").setLevel(logging.ERROR)
    parts = _cid_parts(msg)
    budget = {"until": time.monotonic() + FETCH_SECONDS, "count": 0}

    class MailFetcher(URLFetcher):
        def fetch(self, url, headers=None):
            scheme = url.split(":", 1)[0].lower()
            if scheme == "cid":
                part = parts.get(urllib.parse.unquote(url[4:]).strip("<>"))
                if part is None:
                    raise ValueError("no such part")
                return URLFetcherResponse(url, part.get_payload(decode=True) or b"",
                                          {"Content-Type": part.get_content_type()})
            if scheme == "data":
                return super().fetch(url, headers)
            if scheme not in ("http", "https"):
                raise ValueError("not fetched")
            budget["count"] += 1
            if budget["count"] > FETCH_COUNT or time.monotonic() > budget["until"]:
                raise ValueError("enough fetched")
            if not _public_host(urllib.parse.urlsplit(url).hostname or ""):
                raise ValueError("not on the internet")
            response = super().fetch(url, headers)
            try:
                kind = response.content_type or ""
                if not kind.startswith(FETCH_TYPES):
                    raise ValueError("not a picture")
                data = response.read(FETCH_BYTES + 1)
            finally:
                response.close()
            if len(data) > FETCH_BYTES:
                raise ValueError("too big")
            return URLFetcherResponse(url, data, {"Content-Type": kind})

    page = (f'<!doctype html><html><head><meta charset="utf-8"></head><body>'
            f'<table class="ordnung-head">{_head_html(msg)}</table>{_body_html(msg)}</body></html>')
    fetcher = MailFetcher(timeout=FETCH_TIMEOUT, allow_redirects=False)
    return HTML(string=page, url_fetcher=fetcher, base_url="about:blank").write_pdf(
        stylesheets=[Style(string=CSS)], presentational_hints=True)
