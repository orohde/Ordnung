"""Felder: what a document says, as values ("Vertragsnummer", "Kündigungsfrist", "Preis").

A document can follow a template (Vorlage): ``vertrag``, ``kaufbeleg`` or ``rechnung``,
each with its own fields, plus free fields of its own (name and type). The values are
kept per SHA-256 in ``felder.json`` in the data folder, like the tags: the archive files
stay untouched, and like the tags this file cannot be rebuilt from the archive.

Per document::

    {"vorlage": "vertrag" | "kaufbeleg" | "rechnung" | null,
     "werte":   {"anbieter": "Telekom", "betrag": "39.95", "beginn": "2026-01-01", …},
     "quelle":  {"anbieter": "ki", "betrag": "hand", …},
     "zusatz":  {"zaehlernummer": {"typ": "text"}, …}}          # free fields only

Values are stored normalised: amounts as a decimal string ("12.99"), dates as
YYYY-MM-DD, numbers as a decimal string, a choice in the spelling of its options,
a period as "<n> Tage|Wochen|Monate|Jahre". German input ("12,99 €", "31.12.2026",
"3 Monate") is understood. "ki" marks a value the AI proposed and nobody confirmed yet.

Later stages (deadlines, contract overview, warranty, retention) read from here.
"""

from __future__ import annotations

import datetime as _dt
import json
import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

from fundament.files import judging, lock_for, read_json, write_json

TYPES = ("text", "betrag", "datum", "zahl", "auswahl", "dauer")
CUSTOM_TYPES = ("text", "betrag", "datum", "zahl", "dauer")   # a choice needs options: templates only
SOURCES = ("hand", "ki")
NAME_MAX = 40
TEXT_MAX = 300
MAX_FIELDS = 40
_NAME = re.compile(r"^[a-zäöüß][a-z0-9äöüß_]*$")

INTERVALLE = ["monatlich", "vierteljährlich", "halbjährlich", "jährlich", "einmalig"]
_UNITS = {"tag": "Tage", "tage": "Tage", "tagen": "Tage", "t": "Tage",
          "woche": "Wochen", "wochen": "Wochen", "w": "Wochen",
          "monat": "Monate", "monate": "Monate", "monaten": "Monate", "m": "Monate", "mon": "Monate",
          "jahr": "Jahre", "jahre": "Jahre", "jahren": "Jahre", "j": "Jahre",
          # the AI may answer in English
          "day": "Tage", "days": "Tage", "week": "Wochen", "weeks": "Wochen",
          "month": "Monate", "months": "Monate", "year": "Jahre", "years": "Jahre",
          # French and Italian pages
          "jour": "Tage", "jours": "Tage", "semaine": "Wochen", "semaines": "Wochen", "mois": "Monate",
          "an": "Jahre", "ans": "Jahre", "année": "Jahre", "années": "Jahre",
          "giorno": "Tage", "giorni": "Tage", "settimana": "Wochen", "settimane": "Wochen",
          "mese": "Monate", "mesi": "Monate", "anno": "Jahre", "anni": "Jahre"}
_SINGULAR = {"Tage": "Tag", "Wochen": "Woche", "Monate": "Monat", "Jahre": "Jahr"}


def _f(name: str, typ: str, label: str, **extra) -> dict:
    return {"name": name, "typ": typ, "label": label, **extra}


VORLAGEN: dict[str, dict] = {
    "vertrag": {"label": "Vertrag", "felder": [
        _f("anbieter", "text", "Anbieter"),
        _f("vertragsnummer", "text", "Vertragsnummer"),
        _f("kundennummer", "text", "Kundennummer"),
        _f("betrag", "betrag", "Betrag"),
        _f("intervall", "auswahl", "Intervall", optionen=INTERVALLE),
        _f("beginn", "datum", "Beginn"),
        _f("mindestlaufzeit_monate", "zahl", "Mindestlaufzeit (Monate)"),
        _f("verlaengerung_monate", "zahl", "Verlängerung (Monate)"),
        _f("kuendigungsfrist", "dauer", "Kündigungsfrist"),
        _f("ende", "datum", "Ende"),
    ]},
    "kaufbeleg": {"label": "Kaufbeleg", "felder": [
        _f("haendler", "text", "Händler"),
        _f("artikel", "text", "Artikel"),
        _f("preis", "betrag", "Preis"),
        _f("kaufdatum", "datum", "Kaufdatum"),
        _f("garantie_monate", "zahl", "Garantie (Monate)", standard="24"),
        _f("seriennummer", "text", "Seriennummer"),
    ]},
    "rechnung": {"label": "Rechnung", "felder": [
        _f("aussteller", "text", "Aussteller"),
        _f("rechnungsnummer", "text", "Rechnungsnummer"),
        _f("leistung", "text", "Leistung"),
        _f("betrag", "betrag", "Betrag"),
        _f("zahlungsziel", "datum", "Zahlungsziel"),
    ]},
}


class FelderError(ValueError):
    pass


# ------------------------------------------------------------ normalising

def _betrag(value) -> str:
    if isinstance(value, bool):
        raise FelderError("invalid amount")
    if isinstance(value, (int, float, Decimal)):
        text = str(value)
    else:
        text = str(value).strip()
        text = re.sub(r"(?i)\s*(€|eur|euro)\s*", "", text).replace(" ", "").replace(" ", "").replace("'", "")
        text = re.sub(r",-+$", "", text)                              # 39,- / 39,--
        neg = text.startswith("-") or text.endswith("-")
        text = text.strip("-+")
        if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", text):          # 1.234,56 / 1.234
            text = text.replace(".", "").replace(",", ".")
        elif re.fullmatch(r"\d{1,3}(,\d{3})+\.\d+", text):            # 1,234.56
            text = text.replace(",", "")
        elif re.fullmatch(r"\d+,\d+", text):                          # 12,99
            text = text.replace(",", ".")
        if not re.fullmatch(r"\d+(\.\d+)?", text):
            raise FelderError("invalid amount")
        text = ("-" if neg else "") + text
    try:
        amount = Decimal(text).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except InvalidOperation as exc:
        raise FelderError("invalid amount") from exc
    if not amount.is_finite() or abs(amount) >= Decimal("1e12"):
        raise FelderError("invalid amount")
    return str(amount)


def _datum(value) -> str:
    text = str(value).strip()
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", text)
    if m:
        y, mo, d = int(m[1]), int(m[2]), int(m[3])
    else:
        m = re.fullmatch(r"(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{2}|\d{4})", text)
        if not m:
            raise FelderError("invalid date")
        d, mo, y = int(m[1]), int(m[2]), int(m[3])
        if y < 100:
            y += 2000 if y < 70 else 1900
    try:
        day = _dt.date(y, mo, d)
    except ValueError as exc:
        raise FelderError("invalid date") from exc
    if not 1900 <= day.year <= 2200:
        raise FelderError("invalid date")
    return day.isoformat()


def _zahl(value) -> str:
    if isinstance(value, bool):
        raise FelderError("invalid number")
    text = str(value).strip().replace(" ", "")
    if re.fullmatch(r"-?\d+,\d+", text):
        text = text.replace(",", ".")
    if not re.fullmatch(r"-?\d+(\.\d+)?", text):
        raise FelderError("invalid number")
    number = Decimal(text)
    if abs(number) >= Decimal("1e12"):
        raise FelderError("invalid number")
    out = format(number.normalize(), "f")
    return "0" if out in ("-0", "") else out


def _dauer(value) -> str:
    text = str(value).strip().casefold()
    m = re.fullmatch(r"(\d{1,4})\s*([a-zäöüé]+)\.?", text)
    if not m or m[2] not in _UNITS:
        raise FelderError("invalid period (e.g. „3 Monate“)")
    n, unit = int(m[1]), _UNITS[m[2]]
    return f"{n} {_SINGULAR[unit] if n == 1 else unit}"


def dauer_teile(value: str) -> tuple[int, str] | None:
    """"3 Monate" → (3, "Monate"); for later stages that compute deadlines."""
    m = re.fullmatch(r"(\d+) (\w+)", value or "")
    if not m:
        return None
    unit = {v: k for k, v in _SINGULAR.items()}.get(m[2], m[2])
    return int(m[1]), unit


def _text(value) -> str:
    text = re.sub(r"\s+", " ", str(value)).strip()
    if len(text) > TEXT_MAX:
        raise FelderError("text too long")
    return text


def normalize(spec: dict, value) -> str:
    """One value in its stored form; '' means "no value". Raises FelderError."""
    if value is None or (isinstance(value, str) and not value.strip()):
        return ""
    typ = spec["typ"]
    if typ == "text":
        return _text(value)
    if typ == "betrag":
        return _betrag(value)
    if typ == "datum":
        return _datum(value)
    if typ == "zahl":
        return _zahl(value)
    if typ == "dauer":
        return _dauer(value)
    if typ == "auswahl":
        key = str(value).strip().casefold()
        for option in spec.get("optionen", []):
            if option.casefold() == key:
                return option
        raise FelderError(f"invalid choice: {spec['name']}")
    raise FelderError("unknown type")


def check_name(name) -> str:
    name = str(name or "").strip().casefold().replace(" ", "_").replace("-", "_")
    if not name or len(name) > NAME_MAX or not _NAME.match(name):
        raise FelderError("invalid field name")
    return name


def label_of(name: str) -> str:
    return name.replace("_", " ").capitalize()


def vorlagen() -> list[dict]:
    """The templates for the interface and the API (German labels; pages translate them)."""
    return [{"id": vid, "label": v["label"], "felder": [dict(f) for f in v["felder"]]}
            for vid, v in VORLAGEN.items()]


def all_template_names() -> set[str]:
    return {f["name"] for v in VORLAGEN.values() for f in v["felder"]}


def _specs(vorlage: str | None, zusatz: dict) -> dict[str, dict]:
    """Every field a record may hold: the template's, then the free ones."""
    out: dict[str, dict] = {}
    if vorlage:
        for f in VORLAGEN[vorlage]["felder"]:
            out[f["name"]] = f
    for name, z in zusatz.items():
        out.setdefault(name, {"name": name, "typ": z["typ"], "label": label_of(name)})
    return out


def _clean_zusatz(zusatz) -> dict:
    out = {}
    if not zusatz:
        return out
    if isinstance(zusatz, list):              # [{"name", "typ"}] as well as {name: {"typ"}}
        zusatz = {z.get("name"): z for z in zusatz if isinstance(z, dict)}
    if not isinstance(zusatz, dict):
        raise FelderError("invalid free fields")
    for name, z in zusatz.items():
        name = check_name(name)
        typ = (z.get("typ") if isinstance(z, dict) else z) or "text"
        if typ not in CUSTOM_TYPES:
            raise FelderError(f"invalid type for {name}")
        out[name] = {"typ": typ}
    return out


def build(vorlage, werte, quelle=None, zusatz=None, default_source: str = "hand") -> dict:
    """A clean record from what a page, the API or the AI sent. Raises FelderError."""
    vorlage = (str(vorlage).strip().casefold() or None) if vorlage else None
    if vorlage is not None and vorlage not in VORLAGEN:
        raise FelderError("unknown template")
    zusatz = _clean_zusatz(zusatz)
    if not isinstance(werte or {}, dict) or not isinstance(quelle or {}, dict):
        raise FelderError("invalid values")
    specs = _specs(vorlage, zusatz)
    clean, sources = {}, {}
    for raw_name, raw in (werte or {}).items():
        name = check_name(raw_name)
        spec = specs.get(name)
        if spec is None:                       # a field outside the template: a free text field
            spec = {"name": name, "typ": "text", "label": label_of(name)}
        value = normalize(spec, raw)
        if value and name not in specs:
            zusatz[name] = {"typ": "text"}
        if value:
            clean[name] = value
            src = (quelle or {}).get(raw_name, (quelle or {}).get(name, default_source))
            sources[name] = src if src in SOURCES else default_source
    if len(clean) > MAX_FIELDS or len(zusatz) > MAX_FIELDS:
        raise FelderError("too many fields")
    # a free field without a value stays only if it was named on purpose (the page shows it empty)
    return {"vorlage": vorlage, "werte": clean, "quelle": sources, "zusatz": zusatz}


def is_empty(record: dict | None) -> bool:
    return not record or (not record.get("vorlage") and not record.get("werte") and not record.get("zusatz"))


def matches(record: dict, name: str, wanted: str) -> bool:
    """Search ``feld:wert``: text by part, other types by their normalised form or its start."""
    value = (record.get("werte") or {}).get(name)
    if not value:
        return False
    wanted = wanted.strip()
    if not wanted:
        return True
    spec = _specs(record.get("vorlage"), record.get("zusatz") or {}).get(name, {"typ": "text", "name": name})
    if spec["typ"] not in ("text", "auswahl"):
        try:
            if normalize(spec, wanted) == value:
                return True
        except FelderError:
            pass
        if spec["typ"] == "datum":             # "ende:2027" or "ende:2027-03"
            return value.startswith(wanted)
        if spec["typ"] == "dauer":             # "kuendigungsfrist:3" finds "3 Monate"
            return value.split(" ")[0] == wanted
        return False
    return wanted.casefold() in value.casefold()


# ------------------------------------------------------------------- AI

AI_FIELDS_HINT = (
    "\"felder\" describes the document as values, only if it clearly is one of these kinds, else null:\n"
    + "\n".join(f"- {vid}: " + ", ".join(f["name"] + (f" ({'/'.join(f['optionen'])})" if f.get("optionen") else
                                                         f" ({f['typ']})" if f["typ"] != "text" else "")
                                         for f in v["felder"])
                for vid, v in VORLAGEN.items())
    + "\nAmounts as 12.99, dates as YYYY-MM-DD, periods like \"3 Monate\". Leave out what the text does not say; "
    "never guess. A Kaufbeleg is a receipt for goods bought (warranty), a Rechnung a bill still to pay or paid, "
    "a Vertrag a contract with a term (insurance, mobile, energy, subscription). \"leistung\" is what was "
    "billed in a few German words, e.g. \"2 × Übungsfahrt, Autobahnfahrt\"; \"betrag\" the total to pay. "
    "For a Vertrag: \"ende\" is the end of the current term (Ablauf), \"verlaengerung_monate\" how long it "
    "renews when nobody cancels (often 12), \"kuendigungsfrist\" how long before the end it must be cancelled; "
    "\"anbieter\" the insurer or company, \"betrag\" the premium or fee with its \"intervall\"."
)

AI_FIELDS_FORMAT = '"felder": {"vorlage": "vertrag|kaufbeleg|rechnung", "werte": {"field": "value"}} or null'


def parse_ai(raw) -> dict | None:
    """The AI's "felder" answer as a clean record, or None. Never raises: what does not fit is left out."""
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except ValueError:
            return None
    if not isinstance(raw, dict):
        return None
    vorlage = str(raw.get("vorlage") or "").strip().casefold()
    if vorlage not in VORLAGEN:
        return None
    werte = raw.get("werte")
    if not isinstance(werte, dict):            # tolerate the values on the top level
        werte = {k: v for k, v in raw.items() if k != "vorlage"}
    specs = {f["name"]: f for f in VORLAGEN[vorlage]["felder"]}
    clean = {}
    for name, value in werte.items():
        try:
            name = check_name(name)
        except FelderError:
            continue
        if name not in specs or isinstance(value, (dict, list)):
            continue
        try:
            value = normalize(specs[name], value)
        except FelderError:
            continue
        if value:
            clean[name] = value
    for name, spec in specs.items():            # e.g. 24 months of warranty when the receipt says nothing
        if spec.get("standard") and name not in clean:
            clean[name] = spec["standard"]
    return {"vorlage": vorlage, "werte": clean, "quelle": {k: "ki" for k in clean}, "zusatz": {}}


# ---------------------------------------------------------------- store

class FelderStore:
    def __init__(self, path: Path):
        self.path = path
        self._lock = lock_for(path)
        self._cache: tuple[int, dict[str, dict]] | None = None

    def _load(self) -> dict[str, dict]:
        try:
            mtime = self.path.stat().st_mtime_ns
        except FileNotFoundError:
            return {}
        if self._cache and self._cache[0] == mtime:
            return self._cache[1]
        raw = read_json(self.path) or {}
        with judging(self.path):
            docs = {sha: rec for sha, rec in (raw.get("docs") or {}).items() if isinstance(rec, dict)}
        self._cache = (mtime, docs)
        return docs

    def _save(self, docs: dict[str, dict]) -> None:
        data = {"version": 1, "docs": {sha: rec for sha, rec in sorted(docs.items()) if not is_empty(rec)}}
        write_json(self.path, data)
        self._cache = None

    # ---------------------------------------------------------------- read

    def check(self) -> None:
        """Raises DamagedFile when nothing could be stored."""
        self._load()

    def of(self, sha: str) -> dict:
        rec = self._load().get(sha)
        if not rec:
            return {"vorlage": None, "werte": {}, "quelle": {}, "zusatz": {}}
        return json.loads(json.dumps(rec))     # a copy the caller may change

    def mapping(self) -> dict[str, dict]:
        return self._load()

    def names(self) -> set[str]:
        """Every field name a search may use: the templates' and the free ones in use."""
        names = set(all_template_names())
        for rec in self._load().values():
            names.update((rec.get("werte") or {}).keys())
            names.update((rec.get("zusatz") or {}).keys())
        return names

    def shas_where(self, name: str, wanted: str) -> set[str]:
        return {sha for sha, rec in self._load().items() if matches(rec, name, wanted)}

    # --------------------------------------------------------------- write

    def set(self, sha: str, vorlage, werte, quelle=None, zusatz=None) -> dict:
        record = build(vorlage, werte, quelle, zusatz)
        with self._lock:
            docs = dict(self._load())
            if is_empty(record):
                docs.pop(sha, None)
            else:
                docs[sha] = record
            self._save(docs)
        return self.of(sha)

    def suggest(self, sha: str, proposal: dict | None) -> bool:
        """Take the AI's values where nobody set one by hand. True if anything changed."""
        if not proposal or not proposal.get("vorlage"):
            return False
        with self._lock:
            docs = dict(self._load())
            rec = json.loads(json.dumps(docs.get(sha) or {"vorlage": None, "werte": {}, "quelle": {}, "zusatz": {}}))
            if rec.get("vorlage") and rec["vorlage"] != proposal["vorlage"]:
                return False                   # somebody chose another template: leave it
            changed = not rec.get("vorlage")
            rec["vorlage"] = proposal["vorlage"]
            for name, value in proposal.get("werte", {}).items():
                if rec["quelle"].get(name) == "hand" and rec["werte"].get(name):
                    continue
                if rec["werte"].get(name) != value or rec["quelle"].get(name) != "ki":
                    rec["werte"][name] = value
                    rec["quelle"][name] = "ki"
                    changed = True
            if changed:
                docs[sha] = rec
                self._save(docs)
            return changed

    def confirm(self, sha: str, names: list[str] | None = None) -> dict:
        """The AI's values (all, or these) count as checked by hand."""
        with self._lock:
            docs = dict(self._load())
            rec = docs.get(sha)
            if rec:
                rec = json.loads(json.dumps(rec))
                for name in list(rec.get("quelle", {})):
                    if names is None or name in names:
                        rec["quelle"][name] = "hand"
                docs[sha] = rec
                self._save(docs)
        return self.of(sha)

    def carry(self, old: str, new: str) -> bool:
        """An edited or stamped document keeps its fields (new content, new SHA)."""
        if not old or not new or old == new:
            return False
        with self._lock:
            docs = dict(self._load())
            if old not in docs or not is_empty(docs.get(new)):
                return False
            docs[new] = json.loads(json.dumps(docs[old]))
            self._save(docs)
            return True
