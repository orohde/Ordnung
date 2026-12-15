"""Extract searchable text from documents.

PDF pages with a text layer are read directly. Pages without one are
rendered and passed to Tesseract (if installed). The archive files are never
modified; the text only goes into the index.
"""

from __future__ import annotations

import io
import os
import re
import shutil
import subprocess
import threading
import zipfile
from dataclasses import dataclass
from pathlib import Path

MIN_PAGE_CHARS = 25        # fewer characters on a page → treat it as a scan
MAX_TEXT_CHARS = 300_000   # keep the index small for huge documents
MAX_RENDER_PIXELS = 40_000_000   # a page as a picture: never more (a PDF can claim a page of any size)


def _scale(page, wanted: float, max_side: float | None = None) -> float:
    """The render scale, made smaller where a page is so big the picture would not fit in memory."""
    width, height = max(page.get_width(), 1), max(page.get_height(), 1)
    scale = min(wanted, (MAX_RENDER_PIXELS / (width * height)) ** 0.5)
    if max_side:
        scale = min(scale, max_side / max(width, height))
    return scale


@dataclass
class Extracted:
    text: str
    pages: int = 0
    ocr_pages: int = 0
    method: str = "none"
    error: str = ""


def tesseract_available() -> bool:
    return shutil.which("tesseract") is not None


def _ocr_image_bytes(data: bytes, lang: str, timeout: int = 180) -> str:
    result = subprocess.run(
        ["tesseract", "stdin", "stdout", "-l", lang, "--psm", "3"],
        input=data, capture_output=True, timeout=timeout, check=False,
    )
    return result.stdout.decode("utf-8", "replace")


# Some PDFs (DKB statements, for one) mark where a word may be hyphenated with a control
# character (U+0002) instead of the soft hyphen U+00AD. Both vanish; other control characters
# become a space. They showed as boxes, broke words for the search and clash with the
# search's own highlight markers (U+0002/U+0003).
_HYPHEN_MARKS = re.compile("[\x02\u00ad]")
_CONTROLS = re.compile("[\x00-\x08\x0b\x0e-\x1f\x7f-\x9f]")


def strip_controls(text: str) -> str:
    return _CONTROLS.sub(" ", _HYPHEN_MARKS.sub("", text))


def _clean(text: str) -> str:
    text = strip_controls(text)
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip()[:MAX_TEXT_CHARS]


_WORD = re.compile(r"^[(\"'„»]?[^\W\d_][^\W\d_\-]+(?:-[^\W\d_]+)*[.,:;!?)\"“«]*$")
_VOWEL = re.compile(r"[aeiouyäöüéèàáíóúаеёиоуыэюяіїє]", re.I)   # Latin and Cyrillic
_HAS_LETTER = re.compile(r"[^\W\d_]")


def readable(text: str) -> float | None:
    """Share of the words in a text that look like words (letters with a vowel). None if there are
    too few words to say. Text layers with a broken font mapping come out as '>(,)*66?+7@)3*.+6A'."""
    words = [w for w in text.split() if _HAS_LETTER.search(w)]
    if len(words) < 20:
        return None
    return sum(1 for w in words if _WORD.match(w) and _VOWEL.search(w)) / len(words)


_SYMBOLS = set('!"#$&\'()*+;<=>?@[\\]^`{|}~')


def garbled(text: str) -> bool:
    """A text layer that is there but cannot be read: worth reading the page as a picture.
    Either the words are no words, or there are hardly any letters among a lot of symbols."""
    share = readable(text)
    if share is not None:
        return share < 0.1
    chars = [c for c in text if not c.isspace()]
    return len(chars) >= 200 and sum(c in _SYMBOLS for c in chars) / len(chars) >= 0.3


def garbled_somewhere(text: str, size: int = 150) -> bool:
    """For a stored text, where the pages are no longer apart: any stretch of it garbled."""
    words = text.split()
    return any(garbled(" ".join(words[i:i + size])) for i in range(0, len(words), size))


def _ocr_page(page, lang: str) -> str:
    bitmap = page.render(scale=_scale(page, 300 / 72), grayscale=True)
    image = bitmap.to_pil()
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return _ocr_image_bytes(buffer.getvalue(), lang)


def extract_pdf(path: Path, ocr: bool, lang: str, max_ocr_pages: int) -> Extracted:
    import pypdfium2 as pdfium

    pdf = pdfium.PdfDocument(str(path))
    try:
        parts: list[str] = []
        ocr_pages = 0
        for index in range(len(pdf)):
            page = pdf[index]
            try:
                textpage = page.get_textpage()
                text = textpage.get_text_bounded()
                textpage.close()
                if ocr and ocr_pages < max_ocr_pages:
                    if len(text.strip()) < MIN_PAGE_CHARS:
                        text = _ocr_page(page, lang)
                        ocr_pages += 1
                    elif garbled(strip_controls(text)):      # a text layer, but only symbols
                        read = _ocr_page(page, lang)
                        ocr_pages += 1
                        if (readable(read) or 0) > (readable(strip_controls(text)) or 0):
                            text = read
                parts.append(text)
            finally:
                page.close()
        method = "ocr" if ocr_pages and ocr_pages == len(pdf) else ("mixed" if ocr_pages else "text")
        return Extracted(_clean("\n\n".join(parts)), pages=len(pdf), ocr_pages=ocr_pages, method=method)
    finally:
        pdf.close()


def extract_docx(path: Path) -> Extracted:
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("word/document.xml").decode("utf-8", "replace")
    xml = re.sub(r"</w:p>", "\n", xml)
    text = re.sub(r"<[^>]+>", "", xml)
    return Extracted(_clean(text), method="docx")


def extract(path: Path, ext: str, ocr: bool = True, lang: str = "deu+eng", max_ocr_pages: int = 30) -> Extracted:
    ocr = ocr and tesseract_available()
    try:
        if ext == "pdf":
            return extract_pdf(path, ocr, lang, max_ocr_pages)
        if ext == "docx":
            return extract_docx(path)
        if ext in {"txt", "md"}:
            return Extracted(_clean(path.read_text(encoding="utf-8", errors="replace")), method="text")
        if ext in {"png", "jpg", "jpeg", "tif", "tiff"}:
            if not ocr:
                return Extracted("", method="none")
            return Extracted(_clean(_ocr_image_bytes(path.read_bytes(), lang)), pages=1, ocr_pages=1, method="ocr")
        return Extracted("", method="none")
    except Exception as exc:  # noqa: BLE001 - one broken file must not stop the queue
        return Extracted("", method="error", error=f"{type(exc).__name__}: {exc}"[:500])


_THUMB_LOCK = threading.Lock()   # pdfium is not thread-safe


def render_thumb(path: Path, ext: str, dest: Path, width: int = 240) -> None:
    """First page (or the picture itself) as a small PNG at ``dest``."""
    from PIL import Image

    with _THUMB_LOCK:
        if ext == "pdf":
            import pypdfium2 as pdfium

            pdf = pdfium.PdfDocument(str(path))
            try:
                page = pdf[0]
                try:
                    image = page.render(scale=_scale(page, width / max(page.get_width(), 1), max_side=width * 4)).to_pil()
                finally:
                    page.close()
            finally:
                pdf.close()
        elif ext in {"png", "jpg", "jpeg", "tif", "tiff"}:
            image = Image.open(path)
            image.thumbnail((width, width * 2))
        else:
            raise ValueError("no picture for this type")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".tmp")
    image.convert("RGB").save(tmp, format="PNG", optimize=True)
    os.replace(tmp, dest)
