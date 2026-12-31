"""Fristen and Verträge: what the fields say about dates to keep, per household.

A *Haushalt* is a group of areas that belong together ("Max & Lena": oliver, lena,
gemeinsam; "Mama": ingrid). Households are kept in ``haushalte.json``; an area that is in
none forms a group of its own. Everybody only ever sees the areas they may read.

From the fields (felder.json) come
- Verträge: documents with the template ``vertrag``. Several documents of one contract (policy,
  premium notices) count once: per area and contract number – or folder, if there is none – the
  newest document speaks for the contract.
- Fristen: the latest day to cancel a contract before it renews, the end of a contract, the
  due date of an unpaid bill (no tag "Bezahlt"), the end of a warranty.

Ordnung! only computes; showing them, filling in a contract and the reminders are Wissen!'s
(rubric "Fristen"), which asks through a key with the right "Andere App".
"""

from __future__ import annotations

import calendar
import datetime as _dt
import re
from decimal import Decimal
from pathlib import Path

from fundament.files import judging, lock_for, read_json, write_json

from .felder import dauer_teile

PAID_TAG = "Bezahlt"
INTERVAL_FACTOR = {"monatlich": 12, "vierteljährlich": 4, "halbjährlich": 2, "jährlich": 1}
INSURANCE = re.compile(r"versicher|krankenkasse|krankenversicherung|\bkasse\b", re.I)
# Telefon, Internet, Mobilfunk – folders are mostly named after the provider
COMMUNICATION = re.compile(r"telefon|internet|mobilfunk|handy|\bdsl\b|glasfaser|festnetz|fernsehen|kommunikation|telekom|"
                           r"vodafone|\bo2\b|telef[oó]nica|1\s?&\s?1|1und1|congstar|kabel ?deutschland|unitymedia|"
                           r"freenet|mobilcom|deutsche glasfaser|pyur|netcologne|m-net", re.I)
# Strom, Gas, Wasser, Wärme – likewise often a provider's name
ENERGY = re.compile(r"strom|\bgas\b|erdgas|wasser|energie|stadtwerke|gemeindewerke|fernw[äa]rme|\be\.?on\b|wemag|"
                    r"enbw|vattenfall|\brwe\b|eprimo|yello|naturstrom|lichtblick|tibber|octopus|solar|photovoltaik|"
                    r"enpal|heizöl|pfalzwerke|entega|mainova|n-ergie", re.I)
KINDS = ("versicherung", "kommunikation", "energie")
# statutory: nothing to cancel, no premium to compare – not a gap
NOT_A_CONTRACT = re.compile(r"rentenversicherung|sozialversicherung|versorgungskonto", re.I)
ALT = "Altablage"



# ------------------------------------------------------------------ dates

def add_months(day: _dt.date, months: int) -> _dt.date:
    month = day.month - 1 + months
    year = day.year + month // 12
    month = month % 12 + 1
    return _dt.date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def minus_period(day: _dt.date, period: str) -> _dt.date:
    """``day`` less "3 Monate" / "6 Wochen" / "14 Tage" / "1 Jahre"; no period: the day itself."""
    parts = dauer_teile(period) if period else None
    if not parts:
        return day
    n, unit = parts
    if unit == "Tage":
        return day - _dt.timedelta(days=n)
    if unit == "Wochen":
        return day - _dt.timedelta(weeks=n)
    if unit == "Monate":
        return add_months(day, -n)
    return add_months(day, -12 * n)


def _date(value: str | None) -> _dt.date | None:
    try:
        return _dt.date.fromisoformat(value) if value else None
    except ValueError:
        return None


def _int(value) -> int:
    try:
        return max(0, int(Decimal(str(value))))
    except Exception:  # noqa: BLE001
        return 0


def next_cancellation(werte: dict, today: _dt.date) -> dict | None:
    """When the contract ends next and by when it must be cancelled for that.

    ``ende`` with ``verlaengerung_monate``: the end of the current term, which rolls on; ``ende``
    alone: a fixed end. Without ``ende``: from ``beginn`` plus the minimum term, then in steps of
    the renewal (12 months if not given). Returns {termin, kuendigen_bis, fest} or None.
    """
    frist = werte.get("kuendigungsfrist", "")
    renew = _int(werte.get("verlaengerung_monate"))
    end = _date(werte.get("ende"))
    if end and not renew:
        return {"termin": end.isoformat(), "kuendigen_bis": minus_period(end, frist).isoformat()
                if frist else None, "fest": True}
    if not end:
        start = _date(werte.get("beginn"))
        minimum = _int(werte.get("mindestlaufzeit_monate"))
        if not start or not (minimum or renew or frist):
            return None
        end = add_months(start, minimum or renew or 12)
    step = renew or 12
    for _ in range(600):                                   # 50 years of monthly renewals at most
        if minus_period(end, frist) >= today:
            break
        end = add_months(end, step)
    return {"termin": end.isoformat(), "kuendigen_bis": minus_period(end, frist).isoformat(), "fest": False}


def yearly(werte: dict) -> str | None:
    """The amount per year, for a contract that names amount and interval."""
    factor = INTERVAL_FACTOR.get(werte.get("intervall", ""))
    if not factor or not werte.get("betrag"):
        return None
    return str((Decimal(werte["betrag"]) * factor).quantize(Decimal("0.01")))


# -------------------------------------------------------------- households

class HaushaltStore:
    def __init__(self, path: Path, fallback=None):
        self.path = path
        self.fallback = fallback          # () -> list of {id, name, areas}: the tax cases, until set here
        self._lock = lock_for(path)

    def load(self) -> list[dict]:
        """As set here; without a file the fallback. A damaged file is said (DamagedFile), not replaced."""
        raw = read_json(self.path)
        if raw is None:
            return [dict(h) for h in (self.fallback() if self.fallback else [])]
        with judging(self.path):
            return [{"id": h["id"], "name": h["name"], "areas": list(h.get("areas", []))} for h in raw["haushalte"]]

    def save(self, haushalte: list[dict], known_areas: set[str]) -> list[dict]:
        clean, seen_ids, taken = [], set(), set()
        for raw in haushalte[:20]:
            name = re.sub(r"\s+", " ", str(raw.get("name") or "")).strip()[:60]
            if not name:
                raise ValueError("a household needs a name")
            areas = [a for a in dict.fromkeys(raw.get("areas") or []) if a in known_areas and a not in taken]
            if not areas:
                raise ValueError("a household needs at least one area")
            taken.update(areas)
            hid = re.sub(r"[^a-z0-9]+", "-", name.casefold()).strip("-")[:40] or "haushalt"
            base, n = hid, 2
            while hid in seen_ids:
                hid, n = f"{base}-{n}", n + 1
            seen_ids.add(hid)
            clean.append({"id": hid, "name": name, "areas": areas})
        with self._lock:
            read_json(self.path)            # a damaged file stays until somebody has looked at it
            write_json(self.path, {"haushalte": clean})
        return clean


def groups(haushalte: list[dict], readable: list[str], labels: dict[str, str] | None = None) -> list[dict]:
    """The households as this person sees them – only readable areas –, then every other readable
    area on its own."""
    labels = labels or {}
    out, used = [], set()
    for h in haushalte:
        areas = [a for a in h["areas"] if a in readable]
        if areas:
            out.append({"id": h["id"], "name": h["name"], "areas": areas})
            used.update(areas)
    for area in readable:
        if area not in used:
            out.append({"id": "bereich-" + area, "name": labels.get(area) or area, "areas": [area]})
    return out


# ------------------------------------------------------------------ views

def _doc(d: dict) -> dict:
    return {"id": d["id"], "title": d["title"], "date": d.get("date"), "area": d["area"],
            "folder": d["folder"], "tags": d.get("tags", [])}


def kind(folder: str) -> str:
    """What a folder holds: "versicherung", "kommunikation" (Telefon, Internet), "energie" (Strom,
    Gas, Wasser) – or "" for anything else. Insurance wins: "Wasserschaden" is an insurance matter."""
    if INSURANCE.search(folder):
        return "versicherung"
    if COMMUNICATION.search(folder):
        return "kommunikation"
    if ENERGY.search(folder):
        return "energie"
    return ""


def sparte(folder: str) -> str:
    """"Versicherungen/Continentale/Hausrat" → "Hausrat"; a bare insurer folder names the insurer."""
    parts = [p for p in folder.split("/") if p]
    return parts[-1] if parts else ""


def contracts(docs: list[dict], felder: dict, today: _dt.date) -> list[dict]:
    """One row per contract: the newest document with the template "vertrag" per area and
    contract number (or folder)."""
    best: dict[tuple, dict] = {}
    for d in docs:
        record = felder.get(d["sha256"]) or {}
        if record.get("vorlage") != "vertrag":
            continue
        werte = record.get("werte", {})
        # one contract filed in two areas of a household (Lena's and the shared one) counts once
        number = (werte.get("vertragsnummer") or "").replace(" ", "").casefold()
        key = ("nr", number) if number else ("ordner", d["area"], d["folder"])
        if key not in best or (d.get("date") or "") > (best[key]["doc"].get("date") or ""):
            best[key] = {"doc": d, "werte": werte, "quelle": record.get("quelle", {})}
    rows = []
    for item in best.values():
        d, werte = item["doc"], item["werte"]
        rows.append({**_doc(d), "werte": werte, "ki": sorted(k for k, v in item["quelle"].items() if v == "ki"),
                     "sparte": sparte(d["folder"]), "art": kind(d["folder"]),
                     "versicherung": kind(d["folder"]) == "versicherung",
                     "jahresbetrag": yearly(werte), "kuendigung": next_cancellation(werte, today)})
    rows.sort(key=lambda r: (r["area"], r["folder"].casefold(), r["title"].casefold()))
    return rows


def deadlines(docs: list[dict], felder: dict, today: _dt.date, days: int = 180, past: int = 60) -> list[dict]:
    """What is due between ``past`` days ago and ``days`` ahead, soonest first."""
    start, stop = today - _dt.timedelta(days=past), today + _dt.timedelta(days=days)
    out = []

    def add(kind: str, when: str | None, d: dict, **extra):
        day = _date(when)
        if day and start <= day <= stop:
            out.append({"art": kind, "datum": day.isoformat(), "tage": (day - today).days, "doc": _doc(d), **extra})

    for row in contracts(docs, felder, today):
        k = row["kuendigung"]
        doc = row
        if k and k["kuendigen_bis"] and not k["fest"]:
            add("kuendigung", k["kuendigen_bis"], doc, termin=k["termin"], anbieter=row["werte"].get("anbieter", ""),
                sparte=row["sparte"])
        elif k:
            add("ende", k["termin"], doc, kuendigen_bis=k["kuendigen_bis"], anbieter=row["werte"].get("anbieter", ""),
                sparte=row["sparte"])
    for d in docs:
        record = felder.get(d["sha256"]) or {}
        werte = record.get("werte", {})
        if record.get("vorlage") == "rechnung" and PAID_TAG not in d.get("tags", []):
            add("zahlung", werte.get("zahlungsziel"), d, betrag=werte.get("betrag"),
                anbieter=werte.get("aussteller", ""))
        elif record.get("vorlage") == "kaufbeleg":
            bought, months = _date(werte.get("kaufdatum")), _int(werte.get("garantie_monate"))
            if bought and months:
                add("garantie", add_months(bought, months).isoformat(), d, artikel=werte.get("artikel", ""),
                    anbieter=werte.get("haendler", ""))
    out.sort(key=lambda x: (x["datum"], x["art"]))
    return out


def gaps(folders: list[tuple[str, str]], contract_rows: list[dict], art: str = "versicherung") -> list[dict]:
    """Folders of this kind (deepest level, outside the Altablage) without any contract data yet."""
    covered = {(r["area"], r["folder"]) for r in contract_rows}
    leaves = [(a, f) for a, f in folders if kind(f) == art and not NOT_A_CONTRACT.search(f) and not f.startswith(ALT)]
    deepest = [(a, f) for a, f in leaves if not any(a == b and g.startswith(f + "/") for b, g in leaves)]
    return [{"area": a, "folder": f, "sparte": sparte(f)} for a, f in sorted(set(deepest)) if (a, f) not in covered]
