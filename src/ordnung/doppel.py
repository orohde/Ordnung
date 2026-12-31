"""Likely duplicates: the same paper scanned twice.

A second scan is another file (other checksum), and text recognition reads it a little
differently each time, so neither the checksum nor the text as a whole tells. The numbers
on a page do: amounts, dates, personnel and contract numbers come out the same, and two
letters of the same sender for different months share only a few of them. A document's
fingerprint is the set of its numbers with at least four digits; two documents are likely
the same when their fingerprints overlap almost entirely (Jaccard).

Only documents of the same area and of the same kind are compared: a PDF with a picture
(a scan and a photo of the same letter are a duplicate), a Word file only with a Word file
(a letter and the PDF made from it are draft and sent copy, not the same paper twice). Pairs someone marked "not a duplicate" are
remembered in ``doppel.json`` and left out.
"""

from __future__ import annotations

import re
import threading
from collections import Counter, defaultdict
from pathlib import Path

from fundament.files import DamagedFile, judging, lock_for, read_json, set_aside, write_json

MIN_NUMBERS = 8        # fewer numbers on a page say too little
THRESHOLD = 0.8        # share of numbers both have (one month apart: about 0.3)

_NUMBER = re.compile(r"\d[\d.,/:\-]*\d|\d")


def fingerprint(text: str) -> frozenset[str]:
    found = set()
    for m in _NUMBER.finditer(text or ""):
        digits = re.sub(r"\D", "", m.group())
        if len(digits) >= 4:
            found.add(digits)
    return frozenset(found)


def similarity(a: frozenset[str], b: frozenset[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


_PAPER = {"pdf", "png", "jpg", "jpeg", "tif", "tiff", "heic", "webp", "gif"}


def kind(path: str) -> str:
    """What a file is, for comparing: paper (PDF or picture), or its own format otherwise."""
    ext = path.rpartition(".")[2].lower() if "." in path else ""
    return "paper" if ext in _PAPER else ext


def _pair_key(a: str, b: str) -> str:
    return "|".join(sorted((a, b)))


class Doppel:
    def __init__(self, index, path: Path):
        self.index = index
        self.path = path
        self._lock = lock_for(path)
        self._prints: dict[str, frozenset[str]] = {}     # sha256 -> fingerprint
        self._state = ("", None)                          # (archive key, documents by area)
        self._dismiss_version = 0
        self._pairs: dict[frozenset, tuple[str, list[dict]]] = {}   # areas -> (key, pairs)
        self._busy: set[frozenset] = set()

    # ------------------------------------------------------- not duplicates

    def _dismissed(self) -> set[str]:
        """Marked pairs. A damaged file is kept under another name: the hints come back, nothing else is lost."""
        try:
            raw = read_json(self.path) or {}
            with judging(self.path):
                return set(raw.get("kein_doppel", []))
        except DamagedFile:
            set_aside(self.path)
            return set()

    def dismiss(self, sha_a: str, sha_b: str) -> None:
        with self._lock:
            keys = self._dismissed() | {_pair_key(sha_a, sha_b)}
            write_json(self.path, {"kein_doppel": sorted(keys)})
            self._dismiss_version += 1

    # ------------------------------------------------------------- archive

    def _archive_key(self) -> str:
        meta = self.index.meta()
        return f"{meta['total']}|{meta['last_scan']}|{meta['texts']['done']}"   # texts come in later

    def _documents(self) -> dict[str, list[dict]]:
        """Archive documents with enough numbers, by area; rebuilt when the archive changes."""
        key = self._archive_key()
        with self._lock:
            if self._state[0] == key and self._state[1] is not None:
                return self._state[1]
            with self.index.connect() as con:
                rows = con.execute("SELECT path, area, folder, title, doc_date, sha256, short_id FROM files").fetchall()
                missing = {r["sha256"] for r in rows} - self._prints.keys()
                for sha in missing:
                    body = con.execute("SELECT body FROM texts WHERE sha256=?", (sha,)).fetchone()
                    if body:                       # not read yet: ask again next time
                        self._prints[sha] = fingerprint(body[0])
            by_area: dict[str, list[dict]] = defaultdict(list)
            for r in rows:
                if len(self._prints.get(r["sha256"], ())) >= MIN_NUMBERS:
                    by_area[r["area"]].append(dict(r))
            self._state = (key, dict(by_area))
            return self._state[1]

    @staticmethod
    def _view(doc: dict, score: float) -> dict:
        return {"id": doc["short_id"] or doc["sha256"], "sha256": doc["sha256"], "path": doc["path"],
                "area": doc["area"], "folder": doc["folder"], "title": doc["title"], "date": doc["doc_date"],
                "score": round(score, 2)}

    def similar(self, text: str, areas: set[str] | None = None, sha256: str = "", name: str = "") -> dict | None:
        """The archive document most likely the same as ``text`` (an inbox item called ``name``), or None."""
        mine = fingerprint(text)
        if len(mine) < MIN_NUMBERS:
            return None
        best, best_score = None, 0.0
        for area, docs in self._documents().items():
            if areas is not None and area not in areas:
                continue
            for doc in docs:
                if doc["sha256"] == sha256 or (name and kind(doc["path"]) != kind(name)):
                    continue
                score = similarity(mine, self._prints[doc["sha256"]])
                if score >= THRESHOLD and score > best_score:
                    best, best_score = doc, score
        return self._view(best, best_score) if best else None

    def _key(self) -> str:
        return f"{self._archive_key()}|{self._dismiss_version}"

    def count(self, areas: list[str]) -> int | None:
        """How many pairs, for the badge: from the last search; a stale one starts a new search
        in the background, so the caller never waits (None until the first one is done)."""
        wanted = frozenset(areas)
        cached = self._pairs.get(wanted)
        if cached and cached[0] == self._key():
            return len(cached[1])
        with self._lock:
            start = wanted not in self._busy
            self._busy.add(wanted)
        if start:
            def run():
                try:
                    self.pairs(list(wanted))
                finally:
                    with self._lock:
                        self._busy.discard(wanted)
            threading.Thread(target=run, daemon=True).start()
        return len(cached[1]) if cached else None

    def pairs(self, areas: list[str]) -> list[dict]:
        """Pairs of archive documents that are likely the same paper, best first."""
        key, wanted = self._key(), frozenset(areas)
        cached = self._pairs.get(wanted)
        if cached and cached[0] == key:
            return cached[1]
        found = self._search(areas)
        self._pairs[wanted] = (key, found)
        return found

    def _search(self, areas: list[str]) -> list[dict]:
        dismissed = self._dismissed()
        found = []
        for area, docs in self._documents().items():
            if area not in areas:
                continue
            # only documents sharing numbers can match: count shared numbers per pair
            holders: dict[str, list[int]] = defaultdict(list)
            for i, doc in enumerate(docs):
                for n in self._prints[doc["sha256"]]:
                    holders[n].append(i)
            shared: Counter = Counter()
            for idx in holders.values():
                if len(idx) > 50:          # a number on everything (an address, a tax id) tells nothing
                    continue
                for x in range(len(idx)):
                    for y in range(x + 1, len(idx)):
                        shared[(idx[x], idx[y])] += 1
            for (x, y), n in shared.items():
                a, b = docs[x], docs[y]
                if kind(a["path"]) != kind(b["path"]):
                    continue
                pa, pb = self._prints[a["sha256"]], self._prints[b["sha256"]]
                if n < 0.5 * max(len(pa), len(pb)):          # rough filter, the score decides
                    continue
                score = similarity(pa, pb)
                if score < THRESHOLD or _pair_key(a["sha256"], b["sha256"]) in dismissed:
                    continue
                first, second = sorted((a, b), key=lambda d: (d["doc_date"] or "", d["path"]))
                found.append({"score": round(score, 2), "same_file": a["sha256"] == b["sha256"],
                              "a": self._view(first, score), "b": self._view(second, score)})
        found.sort(key=lambda p: (-p["score"], p["a"]["path"]))
        return found
