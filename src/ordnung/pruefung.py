"""Integrity check: is everything still there, and still what it was?

The index follows the folders: a file that vanishes silently leaves the index too, and a file whose
content rots while size and date stay the same is never read again. So this check keeps its own
register of what *should* be there (``pruefung.db`` in the data folder) and reads every document in
full, usually once a night.

It only reads. Nothing in the archive is ever written, moved or deleted here; the only thing that
changes is the register. An administrator can say "that is right as it is" (:meth:`Pruefung.accept`),
which takes the present state into the register – also without touching a file.

What is no finding: a document that was moved or renamed (same content elsewhere in the archive) and
one that lies in the trash. When suddenly a large part of the archive is missing or different, the
register is left alone and one alarm is raised instead of hundreds: more likely the archive is not
mounted properly than that somebody deleted it all.
"""

from __future__ import annotations

import json
import logging
import os
import re
import sqlite3
import threading
import time
from contextlib import contextmanager
from datetime import date, datetime
from hashlib import sha256
from pathlib import Path
from typing import Callable, Iterator

from .docops import TRASH
from .index import nfc

log = logging.getLogger("ordnung")

SCHEMA = """
CREATE TABLE IF NOT EXISTS soll (
    archive  TEXT NOT NULL,
    path     TEXT NOT NULL,
    sha256   TEXT NOT NULL,
    size     INTEGER NOT NULL,
    mtime    REAL NOT NULL,
    form     TEXT NOT NULL DEFAULT '',      -- '', 'empty' or 'no_pdf' when it was taken in
    form_ok  INTEGER NOT NULL DEFAULT 0,    -- an administrator said that is fine
    good     TEXT NOT NULL,                 -- last time the content was read and matched
    PRIMARY KEY (archive, path)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS befunde (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    archive  TEXT NOT NULL,
    kind     TEXT NOT NULL,
    path     TEXT NOT NULL,
    detail   TEXT NOT NULL DEFAULT '{}',
    found    TEXT NOT NULL,
    last     TEXT NOT NULL,
    UNIQUE (archive, kind, path)
);
-- what a mass alarm was about, so that accepting it takes over exactly that and nothing newer
CREATE TABLE IF NOT EXISTS masse (
    archive  TEXT NOT NULL,
    kind     TEXT NOT NULL,
    path     TEXT NOT NULL,
    sha256   TEXT NOT NULL DEFAULT '',
    size     INTEGER NOT NULL DEFAULT 0,
    mtime    REAL NOT NULL DEFAULT 0,
    form     TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (archive, kind, path)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
"""

# most serious first; "changed" is only a note
KINDS = ("unreachable", "mass_missing", "mass_changed", "damaged", "missing", "invalid", "unreadable",
         "database", "settings", "index", "register", "leftover", "changed")
NOTES = {"changed", "leftover", "register"}
ACCEPTABLE = {"mass_missing", "mass_changed", "damaged", "missing", "invalid", "changed", "register"}
MASS_MIN = 20            # so many documents at once …
MASS_SHARE = 0.05        # … and this share of the archive: an alarm, not single findings
NOTE_DAYS = 30           # how long a note about a change made elsewhere stays
STALE_SECONDS = 86400    # a temporary file older than this was left behind
SAME_TIME = 1e-6
PARTIAL = re.compile(r"\.[0-9a-z]{8}\.partial$")      # rclone's unfinished copies


class PruefungError(ValueError):
    pass


class _Stopped(Exception):
    pass


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def read_file(path: Path) -> tuple[str, int, float, str] | None:
    """(sha256, size, mtime, form) of a file read in full; None when it changed while being read."""
    with path.open("rb") as handle:
        before = os.fstat(handle.fileno())
        _forget(handle.fileno())
        digest, size, head = sha256(), 0, b""
        while chunk := handle.read(1024 * 1024):
            head = head or chunk[:1024]
            size += len(chunk)
            digest.update(chunk)
        _forget(handle.fileno())
        after = os.fstat(handle.fileno())
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns) or size != after.st_size:
        return None
    form = "empty" if not size else "no_pdf" if path.suffix.lower() == ".pdf" and b"%PDF-" not in head else ""
    return digest.hexdigest(), size, after.st_mtime, form


def _forget(fd: int) -> None:
    """Read from the disk, not from memory – and do not push everything else out of the cache."""
    if hasattr(os, "posix_fadvise"):
        try:
            os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
        except OSError:
            pass


class Pruefung:
    def __init__(self, path: Path, index, data: Path, databases: tuple[str, ...] = ()):
        self.path = path
        self.index = index                   # gives the archive folder, also after a switch
        self.data = data
        self.databases = databases
        self.on_done: Callable[[dict], None] | None = None
        self._run_lock = threading.Lock()    # one run at a time
        self._write_lock = threading.Lock()  # accepting and evaluating do not mix
        self._progress = {"done": 0, "total": 0}
        self._setup()

    # ------------------------------------------------------------ register

    def _setup(self) -> None:
        try:
            with self._connect() as con:
                con.executescript(SCHEMA)
                if con.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                    raise sqlite3.DatabaseError("quick_check failed")
        except sqlite3.DatabaseError as exc:
            if isinstance(exc, sqlite3.OperationalError):
                raise                        # locked, no permission, disk full: not a damaged file
            aside = self.path.with_name(f"{self.path.name}.defekt-{time.strftime('%Y%m%d-%H%M%S')}")
            log.error("integrity check: the register is damaged (%s), kept as %s, starting a new one", exc, aside.name)
            for suffix in ("-wal", "-shm", "-journal"):
                self.path.with_name(self.path.name + suffix).unlink(missing_ok=True)
            os.replace(self.path, aside)
            with self._connect() as con:
                con.executescript(SCHEMA)
                self._put(con, "register", self.path.name, {"aside": aside.name}, _now())

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        """A connection that commits at the end, or rolls back, and is closed in any case."""
        con = sqlite3.connect(self.path, timeout=30)
        try:
            con.row_factory = sqlite3.Row
            with con:
                yield con
        finally:
            con.close()

    @property
    def key(self) -> str:
        return str(self.index.archive)

    def _put(self, con, kind: str, path: str, detail: dict, now: str) -> None:
        con.execute(
            "INSERT INTO befunde(archive, kind, path, detail, found, last) VALUES(?,?,?,?,?,?) "
            "ON CONFLICT(archive, kind, path) DO UPDATE SET detail=excluded.detail, last=excluded.last",
            (self.key, kind, path, json.dumps(detail, ensure_ascii=False), now, now))

    # ------------------------------------------------------------- reading

    @property
    def running(self) -> bool:
        return self._run_lock.locked()

    def _last(self, con) -> dict:
        row = con.execute("SELECT value FROM meta WHERE key=?", ("run:" + self.key,)).fetchone()
        return json.loads(row[0]) if row else {}

    def public(self, limit: int = 200) -> dict:
        """State, last run and findings, the most serious first."""
        with self._connect() as con:
            last = self._last(con)
            rows = con.execute("SELECT * FROM befunde WHERE archive=?", (self.key,)).fetchall()
            known = con.execute("SELECT COUNT(*) FROM soll WHERE archive=?", (self.key,)).fetchone()[0]
        rows.sort(key=lambda r: (KINDS.index(r["kind"]), r["path"]))
        serious = sum(r["kind"] not in NOTES for r in rows)
        return {
            "running": self.running, "progress": dict(self._progress), "known": known, "last": last,
            "serious": serious, "notes": len(rows) - serious,
            "state": "never" if not last else "bad" if serious else "ok",
            "items": [{"id": r["id"], "kind": r["kind"], "path": r["path"], "detail": json.loads(r["detail"]),
                       "found": r["found"], "note": r["kind"] in NOTES, "acceptable": r["kind"] in ACCEPTABLE}
                      for r in rows[:limit]],
            "more": max(0, len(rows) - limit),
        }

    def due(self, days: int, hour: int, now: datetime | None = None) -> bool:
        """Every ``days`` days from ``hour`` o'clock on; 0 days = switched off."""
        now = now or datetime.now()
        if days <= 0 or now.hour < hour or self.running:
            return False
        with self._connect() as con:
            tried = self._last(con).get("started", "")
        return not tried or (now.date() - date.fromisoformat(tried[:10])).days >= days

    # ----------------------------------------------------------------- run

    def run(self, stop: threading.Event | None = None) -> dict:
        """One full check. Returns the summary, or {"started": False} while another one runs."""
        if not self._run_lock.acquire(blocking=False):
            return {"started": False}
        try:
            self._progress = {"done": 0, "total": 0}
            summary = self._run(stop or threading.Event())
        except _Stopped:
            return {"started": True, "stopped": True}      # shutting down: the next start checks again
        finally:
            self._run_lock.release()
        log.info("integrity check: %s", summary)
        if self.on_done:
            self.on_done(summary)
        return {"started": True, **summary}

    def _list(self, root: Path) -> tuple[dict[str, Path], list[str], list[str]]:
        """Documents by path, folders that cannot be read, and unfinished copies."""
        locked: list[str] = []

        def failed(exc: OSError) -> None:
            try:
                rel = nfc(Path(exc.filename).relative_to(root).as_posix())
            except (TypeError, ValueError):
                rel = ""
            locked.append("" if rel == "." else rel)

        files, partial = {}, []
        for full, rel in self.index._iter_files(onerror=failed):
            if PARTIAL.search(rel):
                partial.append(rel)
            else:
                files[rel] = full
        return files, locked, partial

    def _run(self, stop: threading.Event) -> dict:
        root, key, now, clock = Path(self.index.archive), self.key, _now(), time.time()
        with self._connect() as con:
            soll = {r["path"]: dict(r) for r in con.execute("SELECT * FROM soll WHERE archive=?", (key,))}
            before = {(r["kind"], r["path"]): json.loads(r["detail"])
                      for r in con.execute("SELECT * FROM befunde WHERE archive=?", (key,))}

        findings: dict[tuple[str, str], dict] = {}
        ist: dict[str, tuple[str, int, float, str]] = {}
        read_bytes = 0
        files, locked, partial = self._list(root)
        # all gone at once: only believed when the trash folder shows that this is the archive
        unreachable = not root.is_dir() or "" in locked or bool(soll and not files and not (root / TRASH).is_dir())
        if unreachable:
            findings[("unreachable", "")] = {"known": len(soll)}
        else:
            # again until nothing is new: documents are filed, moved and synchronised while this reads
            tried: set[str] = set()
            for _ in range(5):
                todo = [rel for rel in files if rel not in tried]
                if not todo:
                    break
                self._progress["total"] = len(tried) + len(todo)
                tried.update(todo)
                for rel in todo:
                    if stop.is_set():
                        raise _Stopped
                    try:
                        found = read_file(files[rel])
                        old = soll.get(rel)
                        if found and old and found[0] != old["sha256"] and read_file(files[rel]) != found:
                            found = None          # two reads, two answers: not to be judged now
                    except FileNotFoundError:
                        found = None              # moved meanwhile, the second listing knows better
                    except OSError as exc:
                        findings[("unreadable", rel)] = {"error": exc.strerror or "read error"}
                        found = None
                    if found:
                        ist[rel] = found
                        read_bytes += found[1]
                    self._progress["done"] += 1
                files, locked, partial = self._list(root)
            for rel in locked:
                findings[("unreadable", rel)] = {"error": "folder"}
            for rel in partial:
                if self._stale(root / rel, clock):
                    findings[("leftover", rel)] = {}
            tmp = root / ".ordnung-tmp"
            for path in sorted(tmp.iterdir()) if tmp.is_dir() else ():
                if self._stale(path, clock):
                    findings[("leftover", f".ordnung-tmp/{path.name}")] = {}
        for kind, path, detail in self._own_files(clock):
            findings[(kind, path)] = detail
        if self.key != key:                       # the archive was switched during the run
            raise _Stopped

        with self._write_lock, self._connect() as con:
            counts = {"new": 0, "changed": 0, "moved": 0}
            if not unreachable:
                counts = self._compare(con, key, root, soll, ist, files, locked, before, findings, now)
            # a finding that no longer holds goes by itself; notes stay for a while
            limit = datetime.fromtimestamp(clock - NOTE_DAYS * 86400).isoformat(timespec="seconds")
            for row in con.execute("SELECT id, kind, path, found FROM befunde WHERE archive=?", (key,)).fetchall():
                if (row["kind"], row["path"]) in findings:
                    continue
                if unreachable and row["path"] and row["kind"] in ("damaged", "missing", "invalid", "changed"):
                    continue                      # nothing was looked at, so nothing is settled
                if row["kind"] in ("changed", "register") and row["found"] >= limit:
                    continue
                con.execute("DELETE FROM befunde WHERE id=?", (row["id"],))
            for (kind, path), detail in findings.items():
                self._put(con, kind, path, detail, now)
            serious = {k for k in findings if k[0] not in NOTES}
            summary = {"started": now, "finished": _now(), "seconds": round(time.time() - clock, 1),
                       "files": len(ist), "bytes": read_bytes, "first": not soll and not unreachable, **counts,
                       "serious": len(serious), "fresh": len(serious - set(before))}
            con.execute("INSERT INTO meta(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                        ("run:" + key, json.dumps(summary)))
        return summary

    def _compare(self, con, key, root, soll, ist, files, locked, before, findings, now) -> dict:
        """Hold what was read (``ist``) against the register (``soll``) and bring the register up to date."""
        good, new, changed = [], [], []
        for rel, (sha, size, mtime, form) in ist.items():
            old = soll.get(rel)
            if not old:
                if rel in files:
                    new.append((rel, sha, size, mtime, form))
            elif sha == old["sha256"]:
                good.append((size, mtime, now, key, rel))
                if form and not old["form_ok"]:
                    findings[("invalid", rel)] = {"why": form}
            else:
                was = before.get(("damaged", rel))
                detail = {"was": old["sha256"], "is": sha, "size_was": old["size"], "size": size,
                          "good": old["good"], "date": datetime.fromtimestamp(mtime).isoformat(timespec="seconds")}
                if (abs(mtime - old["mtime"]) < SAME_TIME or (form and not old["form"])
                        or (was and was.get("is") == sha)):
                    findings[("damaged", rel)] = {**detail, "why": form or "silent"}
                else:
                    changed.append((rel, sha, size, mtime, form, detail))
        con.executemany("UPDATE soll SET size=?, mtime=?, good=? WHERE archive=? AND path=?", good)

        # gone from its place: moved (the content is elsewhere), in the trash, or really missing
        unread = set()                            # it may be one of these: say nothing yet
        for rel in files.keys() - ist.keys() - soll.keys():
            try:
                unread.add(files[rel].stat().st_size)
            except OSError:
                continue

        def unsure(rel: str) -> bool:
            return soll[rel]["size"] in unread or any(rel.startswith(d + "/") for d in locked)
        gone = [rel for rel in soll if rel not in files and not unsure(rel)]
        present = {i[0] for rel, i in ist.items() if rel in files}
        trashed = self._trashed(root, {soll[r]["sha256"]: soll[r]["size"] for r in gone
                                       if soll[r]["sha256"] not in present})
        explained = [r for r in gone if soll[r]["sha256"] in present or soll[r]["sha256"] in trashed]
        missing = sorted(set(gone) - set(explained))
        moved = sum(soll[r]["sha256"] in present for r in explained)

        con.execute("DELETE FROM masse WHERE archive=?", (key,))
        threshold = max(MASS_MIN, len(soll) * MASS_SHARE)
        if len(missing) > threshold:
            findings[("mass_missing", "")] = {"count": len(missing), "known": len(soll), "examples": missing[:5]}
            con.executemany("INSERT INTO masse(archive, kind, path) VALUES(?, 'mass_missing', ?)",
                            [(key, r) for r in missing])
        else:
            for rel in missing:
                findings[("missing", rel)] = {"good": soll[rel]["good"], "size": soll[rel]["size"],
                                              "was": soll[rel]["sha256"]}
        if len(changed) > threshold:
            findings[("mass_changed", "")] = {"count": len(changed), "known": len(soll),
                                              "examples": sorted(c[0] for c in changed)[:5]}
            con.executemany("INSERT INTO masse(archive, kind, path, sha256, size, mtime, form) "
                            "VALUES(?, 'mass_changed', ?,?,?,?,?)", [(key, *c[:5]) for c in changed])
        else:
            for rel, sha, size, mtime, form, detail in changed:
                findings[("changed", rel)] = detail
                self._take(con, key, rel, sha, size, mtime, form, now)
        con.executemany("DELETE FROM soll WHERE archive=? AND path=?", [(key, r) for r in explained])
        for rel, sha, size, mtime, form in new:
            self._take(con, key, rel, sha, size, mtime, form, now)
            if form:
                findings[("invalid", rel)] = {"why": form}
        return {"new": len(new), "changed": len(changed), "moved": moved}

    @staticmethod
    def _take(con, key, rel, sha, size, mtime, form, now, form_ok: int = 0) -> None:
        con.execute("INSERT OR REPLACE INTO soll(archive, path, sha256, size, mtime, form, form_ok, good) "
                    "VALUES(?,?,?,?,?,?,?,?)", (key, rel, sha, size, mtime, form, form_ok, now))

    @staticmethod
    def _stale(path: Path, clock: float) -> bool:
        try:
            return path.is_file() and clock - path.stat().st_mtime > STALE_SECONDS
        except OSError:
            return False

    @staticmethod
    def _trashed(root: Path, wanted: dict[str, int]) -> set[str]:
        """Which of the wanted contents lie in the trash; only files of a fitting size are read."""
        sizes, found = set(wanted.values()), set()
        if not wanted:
            return found
        for folder, _, names in os.walk(root / TRASH):
            for name in names:
                path = Path(folder) / name
                try:
                    if path.stat().st_size in sizes and (read := read_file(path)) and read[0] in wanted:
                        found.add(read[0])
                except OSError:
                    continue
        return found

    def _own_files(self, clock: float) -> Iterator[tuple[str, str, dict]]:
        """The app's own data: databases intact, settings readable, no unfinished writes."""
        for name in (*self.databases, self.path.name):
            path = self.data / name
            if not path.exists():
                continue
            con = None
            try:
                con = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True, timeout=30)
                answer = con.execute("PRAGMA integrity_check(5)").fetchall()
                if answer != [("ok",)]:
                    yield "database", name, {"error": "; ".join(str(a[0]) for a in answer)[:300]}
                elif path == self.index.db_path:
                    row = con.execute(
                        "SELECT (SELECT COUNT(*) FROM files WHERE id NOT IN (SELECT rowid FROM fts)), "
                        "(SELECT COUNT(*) FROM fts WHERE rowid NOT IN (SELECT id FROM files))").fetchone()
                    if any(row):
                        yield "index", name, {"unsearchable": row[0], "orphans": row[1]}
            except sqlite3.OperationalError as exc:
                log.warning("integrity check: %s not checked: %s", name, exc)   # busy, not broken
            except sqlite3.DatabaseError as exc:
                yield "database", name, {"error": str(exc)[:300]}
            finally:
                if con:
                    con.close()
        for path in sorted(self.data.glob("*.json")):
            try:
                json.loads(path.read_text(encoding="utf-8"))
            except FileNotFoundError:
                continue
            except OSError as exc:
                yield "settings", path.name, {"error": exc.strerror or "read error"}
            except ValueError:
                yield "settings", path.name, {"error": "json"}
        for path in sorted(self.data.glob("*.tmp")):
            if self._stale(path, clock):
                yield "leftover", path.name, {"data": True}

    # ---------------------------------------------------- "right as it is"

    def accept(self, finding: int) -> None:
        """Take the present state of a finding into the register. No file is touched."""
        if self.running:
            raise PruefungError("check is running")
        with self._write_lock, self._connect() as con:
            row = con.execute("SELECT * FROM befunde WHERE id=? AND archive=?", (finding, self.key)).fetchone()
            if not row:
                raise KeyError(finding)
            kind, rel, key, now = row["kind"], row["path"], self.key, _now()
            if kind not in ACCEPTABLE:
                raise PruefungError("cannot be accepted")
            root = Path(self.index.archive)
            if kind == "missing":
                con.execute("DELETE FROM soll WHERE archive=? AND path=?", (key, rel))
            elif kind == "invalid":
                con.execute("UPDATE soll SET form_ok=1 WHERE archive=? AND path=?", (key, rel))
            elif kind == "damaged":
                # exactly the content that was shown, not whatever lies there by now
                files, _, _ = self._list(root)
                try:
                    found = read_file(files[rel]) if rel in files else None
                except OSError:
                    found = None
                if not found or found[0] != json.loads(row["detail"]).get("is"):
                    raise PruefungError("changed since the check")
                self._take(con, key, rel, *found, now, form_ok=1)
            elif kind in ("mass_missing", "mass_changed"):
                files, locked, _ = self._list(root)
                if not files or locked:
                    raise PruefungError("archive not reachable")
                for m in con.execute("SELECT * FROM masse WHERE archive=? AND kind=?", (key, kind)).fetchall():
                    if kind == "mass_changed":
                        self._take(con, key, m["path"], m["sha256"], m["size"], m["mtime"], m["form"], now)
                    elif m["path"] not in files:
                        con.execute("DELETE FROM soll WHERE archive=? AND path=?", (key, m["path"]))
                con.execute("DELETE FROM masse WHERE archive=? AND kind=?", (key, kind))
            con.execute("DELETE FROM befunde WHERE id=?", (finding,))
            last = self._last(con)
            if last:
                last["serious"] = con.execute(
                    f"SELECT COUNT(*) FROM befunde WHERE archive=? AND kind NOT IN ({','.join('?' * len(NOTES))})",
                    (key, *NOTES)).fetchone()[0]
                con.execute("UPDATE meta SET value=? WHERE key=?", (json.dumps(last), "run:" + key))
