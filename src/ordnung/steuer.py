"""Steuer-Sammlung: tax-relevant documents gathered per year and tax case.

A *Steuerfall* is one tax return ("Max & Lena", "Mama"). It draws on one or
more areas and owns one Mappe per year ("Steuer 2026 · Mama"), which belongs to
the case's own area – so only those who may read that area see it.

Ordnung! proposes documents generously (by folder, by words in the text, and
optionally by asking the AI); a person says yes or no. "Yes" puts the document
into the year's Mappe, "no" is remembered so it is not proposed again. Every
document gets a *Bereich* (Handwerker, Versicherungen, …) so the download is
sorted like the tax return.

When the return is done, the year is closed: its Mappe disappears from the
sidebar, but which documents were in it is kept here, so it can be brought back
with one click (questions from the tax office, an objection). Documents are
never moved or changed.

Everything lives in ``steuer.json`` in the data folder – it is configuration
and decisions, it cannot be rebuilt from the archive.
"""

from __future__ import annotations

import json
import re
import threading
import time
from dataclasses import dataclass
from pathlib import Path

from fundament.files import DamagedFile, judging, read_json, write_json

from .altablage import ALT
from .index import fold

# (id, label, folder rules, words – any one of them is enough)
# A folder rule is a top folder, optionally with "/" and the name of one folder somewhere below it:
# "gesundheit/rechnungen" fits "Gesundheit/Rechnungen" and "Gesundheit/Arzt/Rechnungen/2026".
# Words match at the start of a word ("spende" finds "Spende", not "Blutspender" – see _WORD_END).
BEREICHE: list[tuple[str, str, list[str], list[str]]] = [
    ("handwerker", "Handwerker & haushaltsnahe Dienste",
     ["wohnen/handwerker", "wohnen/nebenkosten", "haus/handwerker", "haus/nebenkosten"],
     ["arbeitskosten", "lohnanteil", "lohnkosten", "lohn- und fahrtkosten", "lohn- und materialkosten", "35a", "haushaltsnahe", "handwerkerleistung",
      "handwerkerrechnung", "schornsteinfeger", "kaminkehrer", "gartenpflege", "winterdienst",
      "treppenhausreinigung", "wartung heizung", "heizungswartung", "nebenkostenabrechnung",
      "betriebskostenabrechnung", "hausgeldabrechnung"]),
    ("versicherung", "Versicherungen & Vorsorge",
     ["versicherungen", "versicherung", "gesundheit/krankenversicherung", "auto/versicherung"],
     ["beitragsbescheinigung", "beitragsrechnung", "beitragsmitteilung", "versicherungsbeitrag",
      "jahresbeitrag", "beitragsübersicht", "vorsorgeaufwendungen", "rentenversicherung",
      "riester", "rürup", "basisrente", "pflegeversicherung", "haftpflichtversicherung",
      "unfallversicherung", "berufsunfähigkeit", "krankenversicherung"]),
    ("bank", "Bank & Kapitalerträge",
     ["banken/steuer", "banken/kredite", "bank/steuer"],
     ["jahressteuerbescheinigung", "steuerbescheinigung", "erträgnisaufstellung", "ertragsaufstellung",
      "kapitalertragsteuer", "kapitalerträge", "zinsbescheinigung", "freistellungsauftrag",
      "verlustbescheinigung", "jahresdepotauszug", "zinsen und tilgung"]),
    ("arbeit", "Arbeit & Werbungskosten",
     [],
     ["lohnsteuerbescheinigung", "fortbildung", "weiterbildung", "fachliteratur", "arbeitsmittel",
      "gewerkschaft", "berufsverband", "häusliches arbeitszimmer", "arbeitszimmerpauschale",
      "homeoffice-pauschale", "bewerbungskosten", "reisekostenabrechnung", "fahrtkostenerstattung",
      "jobticket", "deutschlandticket"]),
    ("gesundheit", "Krankheitskosten",
     ["gesundheit/rechnungen", "gesundheit/rezepte", "gesundheit/zahnarzt", "gesundheit/optiker",
      "gesundheit/apotheke"],
     ["gebührenordnung für ärzte", "gebührenordnung für zahnärzte", "zuzahlung", "eigenanteil",
      "heil- und kostenplan", "brille", "hörgerät", "physiotherapie", "krankengymnastik"]),
    ("spenden", "Spenden & Mitgliedsbeiträge",
     [],
     ["zuwendungsbestätigung", "spendenbescheinigung", "spendenquittung", "zuwendungsnachweis",
      "spende"]),
    ("sonstiges", "Sonstiges",
     ["finanzamt/belege"],
     ["kinderbetreuung", "betreuungskosten", "kita-beitrag", "kindergartenbeitrag", "schulgeld",
      "unterhaltszahlung", "unterhaltsleistung", "steuerberatervergütung", "steuerberatungskosten",
      "lohnsteuerhilfe"]),
]
BEREICH_IDS = [b[0] for b in BEREICHE]
LABELS = {b[0]: b[1] for b in BEREICHE}

# Words that must also end where they end (otherwise "spende" would find "Spender" in a surgery report).
_WORD_END = {"spende": "n?", "35a": "", "brille": "n?", "riester": "", "jobticket": "s?"}

# These are never receipts for the tax return, even when they mention an insurance or "Unterhalt":
# terms and conditions, offers, statements, payslips (the Lohnsteuerbescheinigung covers them) …
# Checked against the title, where Ordnung! puts what kind of document it is.
_NOT_A_RECEIPT = ["agb", "geschäftsbedingungen", "versicherungsbedingungen", "vertragsbedingungen",
                  "datenschutz", "widerrufsbelehrung", "angebot", "kostenvoranschlag", "exposé", "expose",
                  "kontoauszug", "kreditantrag", "kreditvertrag", "ratenkaufvertrag", "mustervertrag",
                  "lieferschein", "bestellung", "bestellformular", "entgeltnachweis", "gehaltsmitteilung",
                  "gehaltsabrechnung", "bezügeabrechnung", "wirtschaftsplan", "einladung", "protokoll",
                  "matter-code", "bedienungsanleitung", "zählerstand",
                  "einkommensteuererklärung"]

# Invoices from tradespeople often don't say "Handwerker": an invoice with one of these words is proposed
# too – but only when the document calls itself an invoice near the top, and not in folders whose invoices
# are something else (a car workshop or a dentist is no § 35a work).
_TRADE = ["handwerk", "montage", "reparatur", "wartung", "installation", "sanitär", "heizung", "elektroinstall",
          "elektroarbeit", "elektriker", "elektroservice", "elektrotechnik", "elektrobetrieb", "elektromeister",
          "elektrofach", "verdrahtung", "demontage", "an-/abfahrt", "maler", "dachdeck", "fliese", "gartenarbeit", "garten- und",
          "gebäudereinigung", "fensterreinigung", "anfahrt", "arbeitszeit", "monteur", "arbeitslohn", "schreiner",
          "tischler", "klempner", "glaser", "zimmerei", "pflaster"]
_TRADE_NOT_IN = ["auto", "kfz", "fahrzeug", "gesundheit", "versicherung", "versicherungen", "bank", "banken",
                 "firma", "arbeit", "behörden", "bedienungsanleitung", "finanzamt"]
_HEAD_CHARS = 600


def _pattern(words: list[str]) -> re.Pattern:
    parts = [re.escape(w) + (_WORD_END[w] + r"(?![a-zäöüß])" if w in _WORD_END else "") for w in words]
    return re.compile(r"(?<![a-zäöüß0-9])(?:" + "|".join(sorted(parts, key=len, reverse=True)) + ")")


_WORDS = [(bid, _pattern(words)) for bid, _l, _f, words in BEREICHE]
_TRADE_RE = _pattern(_TRADE)
_INVOICE_RE = re.compile(r"(?<![a-zäöüß])rechnung")
_NOT_RE = _pattern(_NOT_A_RECEIPT)
_STATEMENT_RE = _pattern(["abrechnung", "bescheinigung", "jahresabrechnung", "hausgeldabrechnung"])


def not_a_receipt(title: str) -> bool:
    """Terms, offers, statements, payslips …: never proposed, and not sent to the AI either."""
    folded = fold(title or "")
    # "Abrechnung 2024 und Wirtschaftsplan 2026" is still the statement for 2024
    return bool(_NOT_RE.search(folded)) and not _STATEMENT_RE.search(folded)


def _folder_fits(place: str, rule: str) -> bool:
    top, _, below = rule.partition("/")
    parts = place.split("/") if place else []
    if not parts or parts[0] != top:
        return False
    return not below or below in parts[1:]


YEARS_BACK = 10        # how far back a year can be added by hand
LATE_UNTIL = "-06-30"   # certificates for a year arrive until the middle of the next one
TEXT_CHARS = 20_000
NAME_MAX = 40
AI_BATCH = 15
AI_TEXT_CHARS = 900
# Raised when the AI instruction changes: older answers are asked again (decisions stay as they are).
KI_VERSION = 2


class SteuerError(ValueError):
    pass


def classify(folder: str, text: str, title: str = "") -> str | None:
    """Bereich for a document, or None. Words in the text win over the folder."""
    if not_a_receipt(title):
        return None
    body = fold(text[:TEXT_CHARS])
    # the longest word found decides ("lohnsteuerbescheinigung" over "steuerbescheinigung")
    hits = [(len(m.group(0)), -i, bid) for i, (bid, rx) in enumerate(_WORDS) for m in rx.finditer(body)]
    if hits:
        return max(hits)[2]
    place = fold(folder)
    top = place.split("/")[0] if place else ""
    head = fold(title) + " " + body[:_HEAD_CHARS]
    invoice = _INVOICE_RE.search(head) or "rechnungen" in place.split("/")[1:]
    if top not in _TRADE_NOT_IN and invoice and _TRADE_RE.search(body):
        return "handwerker"
    for bid, _label, folders, _words in BEREICHE:
        if any(_folder_fits(place, f) for f in folders):
            return bid
    return None


def _year_said(text: str, year: int) -> bool:
    """Does the text say it is about ``year`` ("für das Jahr 2026", "Kalenderjahr 2026", "31.12.2026")?"""
    body = fold(text[:TEXT_CHARS])
    y = str(year)
    return bool(re.search(
        r"(?:jahr|kalenderjahr|steuerjahr|beitragsjahr|veranlagungszeitraum|zeitraum|für|fuer|vom)\s*"
        r"(?:das\s+(?:jahr|kalenderjahr)\s+)?" + y + r"\b"
        r"|\b01\.01\.\s?" + y + r"|\b31\.12\.\s?" + y, body))


def tax_year(doc_date: str | None, text: str) -> int | None:
    """The year a document counts for: its date, unless it is an early-year paper about the year before."""
    if not doc_date or not re.match(r"\d{4}-\d{2}-\d{2}", doc_date):
        return None
    year = int(doc_date[:4])
    if doc_date[4:] <= LATE_UNTIL and _year_said(text, year - 1) and not _year_said(text, year):
        return year - 1
    return year


def mappe_name(year: int, fall_name: str) -> str:
    return f"Steuer {year} · {fall_name}"[:NAME_MAX].strip()


@dataclass
class Fall:
    id: str
    name: str
    areas: list[str]
    area: str          # the area the Mappen belong to

    def public(self) -> dict:
        return {"id": self.id, "name": self.name, "areas": list(self.areas), "area": self.area}


def _slug(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", fold(name).replace("ä", "ae").replace("ö", "oe").replace("ü", "ue")
               .replace("ß", "ss")).strip("-")
    return s or "fall"


class SteuerStore:
    """steuer.json: cases, years (open/closed) and the decision per document."""

    def __init__(self, path: Path):
        self.path = path
        self.lock = threading.RLock()

    def load(self) -> dict:
        raw = read_json(self.path) or {}
        raw.setdefault("version", 1)
        raw.setdefault("ki", True)
        raw.setdefault("faelle", [])
        raw.setdefault("jahre", {})       # fall id -> year -> {status, mappe, closed, docs}
        raw.setdefault("docs", {})        # sha -> {fall, jahr, bereich, status: ja|nein, quelle}
        raw.setdefault("ki_antworten", {})  # sha -> {bereich|None, fall|None, grund, v}
        for key, kind in (("faelle", list), ("jahre", dict), ("docs", dict), ("ki_antworten", dict)):
            if not isinstance(raw[key], kind):
                raise DamagedFile(self.path, f"wrong value for {key}")
        with judging(self.path):
            raw["ki_antworten"] = {sha: a for sha, a in raw["ki_antworten"].items() if a.get("v") == KI_VERSION}
        return raw

    def save(self, data: dict) -> None:
        write_json(self.path, data)

    def faelle(self, data: dict | None = None) -> list[Fall]:
        data = data or self.load()
        return [Fall(f["id"], f["name"], list(f.get("areas", [])), f.get("area") or (f.get("areas") or [""])[0])
                for f in data["faelle"]]


class SteuerService:
    def __init__(self, store: SteuerStore, index, tags):
        self.store = store
        self.index = index
        self.tags = tags

    # ------------------------------------------------------------- setup

    def set_faelle(self, faelle: list[dict], ki: bool | None, known_areas: set[str]) -> list[Fall]:
        with self.store.lock:
            data = self.store.load()
            old = {f.id: f for f in self.store.faelle(data)}
            result, used = [], set()
            for raw in faelle:
                name = re.sub(r"\s+", " ", str(raw.get("name") or "")).strip()
                if not name or len(name) > 25 or re.search(r"[,#\x00-\x1f]", name):
                    raise SteuerError("invalid name")
                areas = [a for a in dict.fromkeys(raw.get("areas") or []) if a in known_areas]
                if not areas:
                    raise SteuerError("a case needs at least one area")
                area = raw.get("area") if raw.get("area") in areas else areas[0]
                fid = raw.get("id") if raw.get("id") in old else _slug(name)
                base, n = fid, 1
                while fid in used:
                    n += 1
                    fid = f"{base}-{n}"
                used.add(fid)
                fall = Fall(fid, name, areas, area)
                prev = old.get(fid)
                if prev and (prev.name != name or prev.area != area):
                    self._follow(data, prev, fall)
                result.append(fall)
            data["faelle"] = [f.public() for f in result]
            if ki is not None:
                data["ki"] = bool(ki)
            self.store.save(data)
        self.ensure_years()
        return result

    def _follow(self, data: dict, prev: Fall, fall: Fall) -> None:
        """A renamed case renames its open Mappen; a new owning area is handed on."""
        for year, rec in data["jahre"].get(prev.id, {}).items():
            if rec.get("status") != "offen":
                continue
            name = mappe_name(int(year), fall.name)
            if self.tags.is_mappe(rec["mappe"]):
                if name.casefold() != rec["mappe"].casefold():
                    self.tags.rename_tag(rec["mappe"], name)
                if prev.area != fall.area:
                    self.tags.set_mappe_area(name, fall.area)
            rec["mappe"] = name

    def ensure_years(self, today: str | None = None) -> list[str]:
        """Every case has an open Mappe for the running year (unless that year was closed already)."""
        year = int((today or time.strftime("%Y-%m-%d"))[:4])
        created = []
        with self.store.lock:
            data = self.store.load()
            changed = False
            for fall in self.store.faelle(data):
                years = data["jahre"].setdefault(fall.id, {})
                if str(year) not in years:
                    years[str(year)] = {"status": "offen", "mappe": mappe_name(year, fall.name)}
                    changed = True
                for y, rec in years.items():
                    if rec.get("status") == "offen" and not self.tags.is_mappe(rec["mappe"]):
                        try:
                            self.tags.add_mappe(rec["mappe"], fall.area)
                            created.append(rec["mappe"])
                        except Exception:  # noqa: BLE001 - name taken by a plain Mappe: leave it
                            pass
            if changed:
                self.store.save(data)
        return created

    # ------------------------------------------------------------ lookups

    def _fall(self, data: dict, fid: str) -> Fall:
        fall = next((f for f in self.store.faelle(data) if f.id == fid), None)
        if not fall:
            raise SteuerError("unknown case")
        return fall

    def _year(self, data: dict, fid: str, year: int) -> dict:
        rec = data["jahre"].get(fid, {}).get(str(year))
        if not rec:
            raise SteuerError("unknown year")
        return rec

    def _open_mappen(self, data: dict) -> dict[tuple[str, int], set[str]]:
        """(case, year) -> documents in that open year's Mappe."""
        return {(fid, int(y)): self.tags.shas_with_all([rec["mappe"]])
                for fid, years in data["jahre"].items() for y, rec in years.items()
                if rec.get("status") == "offen"}

    def _taken(self, data: dict) -> set[str]:
        """Documents that belong somewhere already: in any open tax Mappe (also by dragging),
        decided (yes or no, any year) or remembered with a closed year – none is proposed again."""
        taken = set(data["docs"])
        for shas in self._open_mappen(data).values():
            taken |= shas
        for years in data["jahre"].values():
            for rec in years.values():
                if rec.get("status") != "offen":
                    taken.update(rec.get("docs", []))
        return taken

    def overview(self, can_read, can_write, readable_areas: list[str]) -> dict:
        self.ensure_years()
        data = self.store.load()
        out = []
        for fall in self.store.faelle(data):
            if not can_read(fall.area):
                continue
            years = []
            for y, rec in sorted(data["jahre"].get(fall.id, {}).items(), reverse=True):
                entry = {"jahr": int(y), "status": rec.get("status", "offen"), "mappe": rec["mappe"],
                         "closed": rec.get("closed", "")}
                if entry["status"] == "offen":
                    members = self.tags.shas_with_all([rec["mappe"]])
                    entry["count"] = len(members)
                    entry["bereiche"] = self._bereich_counts(data, members)
                    entry["vorschlaege"] = len(self.candidates(fall.id, int(y), readable_areas, data=data))
                else:
                    entry["count"] = len(rec.get("docs", []))
                years.append(entry)
            out.append({**fall.public(), "writable": can_write(fall.area), "jahre": years})
        return {"faelle": out, "bereiche": [{"id": b, "label": LABELS[b]} for b in BEREICH_IDS],
                "ki": data["ki"]}

    @staticmethod
    def _bereich_counts(data: dict, members: set[str]) -> dict:
        counts: dict[str, int] = {}
        for sha in members:
            b = (data["docs"].get(sha) or {}).get("bereich") or "sonstiges"
            counts[b] = counts.get(b, 0) + 1
        return counts

    def _rows(self, areas: list[str], year: int) -> list:
        """Documents of these areas that may count for ``year`` (outside the Altablage), with their text."""
        if not areas:
            return []
        marks = ",".join("?" * len(areas))
        with self.index.connect() as con:
            return con.execute(
                f"""SELECT f.*, COALESCE(t.body, '') AS body FROM files f
                    LEFT JOIN texts t ON t.sha256 = f.sha256
                    WHERE f.area IN ({marks}) AND f.doc_date >= ? AND f.doc_date <= ?
                    AND NOT (f.folder = ? OR f.folder LIKE ?)
                    ORDER BY f.doc_date, f.title""",
                [*areas, f"{year}-01-01", f"{year + 1}{LATE_UNTIL}", ALT, ALT + "/%"]).fetchall()

    def candidates(self, fid: str, year: int, readable_areas: list[str], data: dict | None = None) -> list[dict]:
        """Documents proposed for this case and year that nobody has decided on yet."""
        data = data or self.store.load()
        fall = self._fall(data, fid)
        rec = self._year(data, fid, year)
        if rec.get("status") != "offen":
            return []
        taken = self._taken(data)
        own = set(fall.areas)
        # documents the AI placed with this case from another case's area
        foreign = {sha for sha, a in data["ki_antworten"].items() if a.get("fall") == fid}
        areas = list(readable_areas) if foreign else [a for a in readable_areas if a in own]
        seen, out = set(), []
        for row in self._rows(areas, year):
            sha = row["sha256"]
            if sha in seen or sha in taken:
                continue
            seen.add(sha)
            ki = data["ki_antworten"].get(sha) or {}
            if row["area"] not in own and ki.get("fall") != fid:
                continue
            if ki.get("fall") and ki["fall"] != fid:
                continue
            if tax_year(row["doc_date"], row["body"]) != year or not_a_receipt(row["title"]):
                continue
            bereich, quelle = classify(row["folder"], row["body"], row["title"]), "regel"
            if ki.get("bereich"):
                bereich, quelle = (bereich or ki["bereich"]), ("ki" if not bereich else "regel")
            if not bereich:
                continue
            out.append({"id": row["short_id"] or sha[:8], "sha256": sha, "path": row["path"], "area": row["area"],
                        "folder": row["folder"], "title": row["title"], "date": row["doc_date"], "ext": row["ext"],
                        "bereich": bereich, "quelle": quelle, "grund": ki.get("grund", "") if quelle == "ki" else ""})
        return out

    def members(self, fid: str, year: int, readable_areas: list[str]) -> list[dict]:
        data = self.store.load()
        rec = self._year(data, fid, year)
        shas = self.tags.shas_with_all([rec["mappe"]]) if rec.get("status") == "offen" else set(rec.get("docs", []))
        docs = self.index.documents(readable_areas, recursive=True, limit=5000, shas=shas, alt=True)["items"]
        seen, out = set(), []
        for d in docs:
            if d["sha256"] in seen:
                continue
            seen.add(d["sha256"])
            d["bereich"] = (data["docs"].get(d["sha256"]) or {}).get("bereich") or "sonstiges"
            out.append(d)
        order = {b: i for i, b in enumerate(BEREICH_IDS)}
        return sorted(out, key=lambda d: (order.get(d["bereich"], 99), d["date"] or "", d["title"].casefold()))

    # ------------------------------------------------------------ decide

    def decide(self, fid: str, year: int, shas: list[str], status: str, bereich: str | None = None,
               to_fall: str | None = None) -> int:
        """Yes (into the year's Mappe of ``to_fall`` or this case) or no (never proposed again)."""
        if status not in ("ja", "nein"):
            raise SteuerError("status must be ja or nein")
        if bereich is not None and bereich not in BEREICH_IDS:
            raise SteuerError("unknown bereich")
        with self.store.lock:
            data = self.store.load()
            self._fall(data, fid)
            target = to_fall or fid
            self._fall(data, target)
            rec = self._year(data, target, year)
            if status == "ja" and rec.get("status") != "offen":
                raise SteuerError("year is closed")
            ki = data["ki_antworten"]
            for sha in shas:
                prev = data["docs"].get(sha) or {}
                b = bereich or prev.get("bereich") or (ki.get(sha) or {}).get("bereich") or self._guess(sha) or "sonstiges"
                data["docs"][sha] = {"fall": target, "jahr": year, "bereich": b, "status": status,
                                     "quelle": "hand"}
            self.store.save(data)
        if status == "ja":
            self.tags.change(shas, [rec["mappe"]], [])
        else:
            self.tags.change(shas, [], [rec["mappe"]])
        return len(shas)

    def _guess(self, sha: str) -> str | None:
        with self.index.connect() as con:
            row = con.execute("SELECT folder, title FROM files WHERE sha256=? LIMIT 1", (sha,)).fetchone()
        return classify(row["folder"] if row else "", self.index.document_text(sha), row["title"] if row else "")

    def set_bereich(self, sha: str, bereich: str) -> None:
        if bereich not in BEREICH_IDS:
            raise SteuerError("unknown bereich")
        with self.store.lock:
            data = self.store.load()
            entry = data["docs"].get(sha)
            if entry:
                entry["bereich"] = bereich
            else:
                entry = data["docs"][sha] = {"bereich": bereich, "status": "ja", "quelle": "hand"}
            if not entry.get("fall"):
                # dragged into a tax Mappe by hand: remember which case and year that is
                where = next((k for k, shas in self._open_mappen(data).items() if sha in shas), None)
                if where:
                    entry["fall"], entry["jahr"] = where
            self.store.save(data)

    def undo(self, shas: list[str]) -> int:
        """Forget a decision: the document may be proposed again."""
        with self.store.lock:
            data = self.store.load()
            n = sum(1 for sha in shas if data["docs"].pop(sha, None) is not None)
            self.store.save(data)
        return n

    def declined(self, fid: str, year: int, readable_areas: list[str]) -> list[dict]:
        data = self.store.load()
        shas = {sha for sha, d in data["docs"].items()
                if d.get("status") == "nein" and d.get("fall") == fid and d.get("jahr") == year}
        docs = self.index.documents(readable_areas, recursive=True, limit=5000, shas=shas, alt=True)["items"]
        return list({d["sha256"]: d for d in docs}.values())

    # -------------------------------------------------------- close / reopen

    def close(self, fid: str, year: int) -> int:
        """Tax return done: the Mappe goes away, its contents are remembered."""
        with self.store.lock:
            data = self.store.load()
            self._fall(data, fid)
            rec = self._year(data, fid, year)
            if rec.get("status") != "offen":
                raise SteuerError("year is closed")
            members = sorted(self.tags.shas_with_all([rec["mappe"]]))
            rec.update(status="erledigt", closed=time.strftime("%Y-%m-%d"), docs=members)
            self.store.save(data)
        if self.tags.is_mappe(rec["mappe"]):
            self.tags.remove_mappe(rec["mappe"])
        return len(members)

    def reopen(self, fid: str, year: int) -> int:
        with self.store.lock:
            data = self.store.load()
            fall = self._fall(data, fid)
            rec = self._year(data, fid, year)
            if rec.get("status") == "offen":
                return 0
            name = mappe_name(year, fall.name)
            if not self.tags.is_mappe(name):
                self.tags.add_mappe(name, fall.area)
            docs = rec.get("docs", [])
            data["jahre"][fid][str(year)] = {"status": "offen", "mappe": name}
            self.store.save(data)
        if docs:
            self.tags.change(docs, [name], [])
        return len(docs)

    def add_year(self, fid: str, year: int, today: str | None = None) -> str:
        """An open year besides the running one: next year's first receipt, or last year's return."""
        now = int((today or time.strftime("%Y-%m-%d"))[:4])
        if not now - YEARS_BACK <= year <= now + 1:
            raise SteuerError(f"year must be between {now - YEARS_BACK} and {now + 1}")
        with self.store.lock:
            data = self.store.load()
            fall = self._fall(data, fid)
            years = data["jahre"].setdefault(fall.id, {})
            rec = years.get(str(year))
            if rec and rec.get("status") != "offen":
                raise SteuerError("year is closed")
            if not rec:
                rec = years[str(year)] = {"status": "offen", "mappe": mappe_name(year, fall.name)}
                self.store.save(data)
            if not self.tags.is_mappe(rec["mappe"]):
                self.tags.add_mappe(rec["mappe"], fall.area)
        return rec["mappe"]

    # ------------------------------------------------------------------ AI

    def ai_pending(self, fid: str, year: int, readable_areas: list[str], excluded: list[str]) -> list:
        """Documents of the year the rules did not propose and the AI has not seen yet."""
        data = self.store.load()
        fall = self._fall(data, fid)
        rec = self._year(data, fid, year)
        if rec.get("status") != "offen":
            return []
        taken = self._taken(data)
        areas = [a for a in readable_areas if a in fall.areas and a not in excluded]
        out, seen = [], set()
        for row in self._rows(areas, year):
            sha = row["sha256"]
            if (sha in seen or sha in taken or sha in data["ki_antworten"]
                    or not row["body"].strip()):
                continue
            seen.add(sha)
            if (tax_year(row["doc_date"], row["body"]) != year or not_a_receipt(row["title"])
                    or classify(row["folder"], row["body"], row["title"])):
                continue
            out.append(row)
        return out

    def ask_ai(self, ai, fid: str, year: int, readable_areas: list[str], limit: int = AI_BATCH) -> dict:
        """One batch to the AI: is any of these documents relevant for the tax return, and where?"""
        config = ai.load()
        rows = self.ai_pending(fid, year, readable_areas, config.excluded_areas)[:limit]
        if not rows:
            return {"geprueft": 0, "neu": 0, "offen": 0}
        data = self.store.load()
        faelle = self.store.faelle(data)
        lines = []
        for i, row in enumerate(rows, 1):
            text = re.sub(r"\s+", " ", row["body"])[:AI_TEXT_CHARS]
            lines.append(f"[{i}] {row['doc_date']} · {row['area']}/{row['folder']} · {row['title']}\n{text}")
        system = (
            "Du hilfst bei der deutschen Einkommensteuererklärung eines Privathaushalts. Prüfe für jedes "
            "Dokument, ob es selbst ein Beleg für die Steuererklärung " + str(year) + " ist: eine Bescheinigung "
            "(Lohnsteuer-, Beitrags-, Jahressteuer-, Spendenbescheinigung), ein Bescheid oder eine Rechnung über "
            "Kosten, die in die Erklärung eingetragen werden (Werbungskosten, Vorsorge, Krankheitskosten, "
            "Handwerker und haushaltsnahe Dienste mit Arbeitskosten, Spenden, Kinderbetreuung, Steuerberatung). "
            "Antworte mit bereich null, wenn du nur vermutest (\"eventuell\", \"prüfen\", \"nur wenn …\"), "
            "bei Schriftverkehr, Verträgen und Angeboten ohne Zahlbetrag, Zertifikaten ohne Rechnung, "
            "Melde- und Umzugsbestätigungen ohne Kosten, Kreditkarten- und Kontoauszügen, privaten Käufen und dem "
            "Pkw-Führerschein (private Lebensführung). Einnahmen aus PV-Anlagen bis 30 kWp sind steuerfrei "
            "(§ 3 Nr. 72 EStG). Lieber ein Beleg zu wenig als zehn unnütze: der Mensch soll nicht sortieren müssen. "
            "Bereiche: " + ", ".join(f"{b} ({LABELS[b]})" for b in BEREICH_IDS) + ". "
            "Steuerfälle: " + ", ".join(f"{f.id} ({f.name})" for f in faelle) + ". "
            "Gib nur JSON zurück: {\"docs\": [{\"nr\": 1, \"bereich\": \"handwerker\" oder null, "
            "\"fall\": \"<id>\" oder null (nur angeben, wenn das Dokument erkennbar zu einem anderen Fall gehört), "
            "\"grund\": \"kurz, deutsch\"}]}")
        completion = ai.complete(system, "\n\n".join(lines), max_tokens=2000, effort="low")
        answer = _parse(completion.text)
        known_falls = {f.id for f in faelle}
        by_nr = {}
        for item in answer.get("docs", []) if isinstance(answer.get("docs"), list) else []:
            try:
                by_nr[int(item.get("nr"))] = item
            except (TypeError, ValueError, AttributeError):
                continue
        new = 0
        with self.store.lock:
            data = self.store.load()
            for i, row in enumerate(rows, 1):
                item = by_nr.get(i) or {}
                bereich = item.get("bereich") if item.get("bereich") in BEREICH_IDS else None
                fall = item.get("fall") if item.get("fall") in known_falls and item.get("fall") != fid else None
                data["ki_antworten"][row["sha256"]] = {"bereich": bereich, "fall": fall,
                                                      "grund": str(item.get("grund") or "")[:200],
                                                      "v": KI_VERSION}
                new += bool(bereich)
            self.store.save(data)
        left = len(self.ai_pending(fid, year, readable_areas, config.excluded_areas))
        return {"geprueft": len(rows), "neu": new, "offen": left, "cost": round(completion.cost, 4)}

    def auto_ai(self, ai, all_areas: list[str], limit: int = AI_BATCH) -> int:
        """Background: one batch per call for the first open year that still has unseen documents."""
        data = self.store.load()
        if not data["ki"]:
            return 0
        config = ai.load()
        if not config.enabled:
            return 0
        for fall in self.store.faelle(data):
            for y, rec in sorted(data["jahre"].get(fall.id, {}).items()):
                if rec.get("status") == "offen" and self.ai_pending(fall.id, int(y), all_areas, config.excluded_areas):
                    return self.ask_ai(ai, fall.id, int(y), all_areas, limit)["geprueft"]
        return 0


def _parse(text: str) -> dict:
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        return {}
    try:
        value = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return {}
    return value if isinstance(value, dict) else {}
