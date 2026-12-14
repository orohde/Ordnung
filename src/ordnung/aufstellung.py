"""Aufstellung: a Mappe as a table – one row per document, its fields as columns, sums below.

The fields come from felder.json (templates Vertrag, Kaufbeleg, Rechnung and free fields), so a
Mappe like "Führerschein Hanna" with 25 invoices becomes a list of invoice number, service and
amount with the total underneath. Rows stay in date order; documents without fields are listed
too, so nothing silently drops out of the total.
"""

from __future__ import annotations

import csv
import io
from decimal import Decimal, InvalidOperation

from .felder import VORLAGEN, _specs

LEADING = ("aussteller", "anbieter", "haendler", "rechnungsnummer", "vertragsnummer", "leistung", "artikel")


def _columns(records: list[dict]) -> list[dict]:
    """Every field that has a value somewhere, in the templates' order, then the free ones."""
    order: list[str] = []
    specs: dict[str, dict] = {}
    for rec in records:
        for name, spec in _specs(rec.get("vorlage"), rec.get("zusatz") or {}).items():
            specs.setdefault(name, spec)
    used = {name for rec in records for name, value in (rec.get("werte") or {}).items() if value}
    for v in VORLAGEN.values():
        for f in v["felder"]:
            if f["name"] in used and f["name"] not in order:
                order.append(f["name"])
    order += sorted(n for n in used if n not in order)
    # names and numbers first, amounts last: that is how a list of bills reads
    order.sort(key=lambda n: (0 if n in LEADING else 2 if specs.get(n, {}).get("typ") == "betrag" else 1,
                              LEADING.index(n) if n in LEADING else 0))
    return [{"name": n, "label": specs.get(n, {}).get("label") or n.replace("_", " ").capitalize(),
             "typ": specs.get(n, {}).get("typ", "text")} for n in order]


def build(mappe: dict, docs: list[dict], felder: dict[str, dict], tags: dict[str, list[str]]) -> dict:
    """docs: index entries the user may read (duplicates allowed); felder/tags: by sha256."""
    seen, rows = set(), []
    for d in sorted(docs, key=lambda d: (d.get("date") or "9999", (d.get("title") or "").casefold())):
        if d["sha256"] in seen:
            continue
        seen.add(d["sha256"])
        rec = felder.get(d["sha256"]) or {}
        rows.append({
            "id": d["id"], "sha256": d["sha256"], "title": d["title"], "date": d.get("date"),
            "area": d["area"], "folder": d["folder"], "path": d["path"],
            "tags": [t for t in tags.get(d["sha256"], []) if t.casefold() != mappe["name"].casefold()],
            "vorlage": rec.get("vorlage"),
            "werte": dict(rec.get("werte") or {}),
            "ki": sorted(n for n, src in (rec.get("quelle") or {}).items() if src == "ki"),
        })
    columns = _columns([felder.get(r["sha256"]) or {} for r in rows])
    sums = {}
    for col in columns:
        if col["typ"] != "betrag":
            continue
        total, n = Decimal("0"), 0
        for r in rows:
            try:
                total += Decimal(r["werte"].get(col["name"], ""))
                n += 1
            except InvalidOperation:
                continue
        sums[col["name"]] = {"summe": str(total.quantize(Decimal("0.01"))), "anzahl": n}
    return {"mappe": mappe["name"], "area": mappe["area"], "spalten": columns, "zeilen": rows,
            "summen": sums, "ohne_felder": sum(1 for r in rows if not r["werte"])}


def _de(value: str, typ: str) -> str:
    """German spelling for a spreadsheet: 1234.50 → 1234,50, 2026-03-02 → 02.03.2026."""
    if not value:
        return ""
    if typ == "betrag":
        return value.replace(".", ",")
    if typ == "datum" and len(value) == 10 and value[4] == "-":
        return f"{value[8:10]}.{value[5:7]}.{value[0:4]}"
    return value


def _cell(text: str) -> str:
    """A title like "=HYPERLINK(…)" must stay text in a spreadsheet."""
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def to_csv(table: dict) -> bytes:
    """Semicolons and decimal commas, with a BOM: opens as columns in Excel and Numbers."""
    out = io.StringIO()
    w = csv.writer(out, delimiter=";", lineterminator="\r\n")
    cols = table["spalten"]
    w.writerow(["Datum", "Titel", *[c["label"] for c in cols], "Tags", "Ablage"])
    for r in table["zeilen"]:
        w.writerow([_de(r["date"] or "", "datum"), _cell(r["title"]),
                    *[_de(r["werte"].get(c["name"], ""), c["typ"]) if c["typ"] == "betrag"
                      else _cell(_de(r["werte"].get(c["name"], ""), c["typ"])) for c in cols],
                    _cell(", ".join(r["tags"])), _cell(r["path"])])
    if table["summen"]:
        w.writerow(["", "Summe", *[_de(table["summen"][c["name"]]["summe"], "betrag") if c["name"] in table["summen"]
                                   else "" for c in cols], "", ""])
    return ("﻿" + out.getvalue()).encode("utf-8")
