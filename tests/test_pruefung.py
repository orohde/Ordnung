"""The integrity check: finds what vanished or rotted, explains what was moved, and never writes to the archive."""

import os
import re
import sqlite3
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from conftest import FILES, make_pdf
from ordnung import pruefung as mod
from ordnung.app import create_app
from ordnung.config import Settings

KONTO = "oliver/Banken/DKB/2026-03-01_Kontoauszug.pdf"
REZEPT = "erika/Gesundheit/Rezepte/2026-10-01_Rezept_a3f9c1.pdf"


@pytest.fixture
def app(settings: Settings):
    app = create_app(settings, background=False)
    app.state.index.scan()
    return app


@pytest.fixture
def check(app):
    app.state.pruefung.run()
    return app.state.pruefung


def found(check) -> dict[tuple[str, str], dict]:
    return {(i["kind"], i["path"]): i for i in check.public()["items"]}


def rot(path: Path) -> None:
    """Another content, same size, same date – what a failing disk does."""
    stat = path.stat()
    data = bytearray(path.read_bytes())
    data[-20] ^= 0xFF
    path.write_bytes(data)
    os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))


def snapshot(root: Path) -> dict:
    return {str(p.relative_to(root)): (p.stat().st_mtime_ns, p.stat().st_ino, p.read_bytes() if p.is_file() else b"")
            for p in root.rglob("*")}


def fill(settings: Settings, n: int) -> list[Path]:
    out = []
    for i in range(n):
        p = settings.archive / f"oliver/Viele/2026-01-01_Blatt {i:03}.pdf"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(make_pdf(f"Blatt {i}"))
        out.append(p)
    return out


def test_first_run_takes_stock_and_second_is_quiet(check):
    state = check.public()
    assert (state["state"], state["known"], state["items"]) == ("ok", len(FILES), [])
    assert state["last"]["first"] and state["last"]["files"] == len(FILES)       # nothing hidden, nothing skipped
    again = check.run()
    assert not again["first"] and (again["new"], again["changed"], again["serious"]) == (0, 0, 0)


def test_archive_is_never_written(check, settings):
    rot(settings.archive / KONTO)
    (settings.archive / REZEPT).unlink()
    before = snapshot(settings.archive)
    check.run()
    for item in check.public()["items"]:
        check.accept(item["id"])
    check.run()
    assert snapshot(settings.archive) == before


def test_silent_damage_is_found_although_the_index_does_not_see_it(check, app, settings):
    path = settings.archive / KONTO
    original, stat = path.read_bytes(), path.stat()
    rot(path)
    assert app.state.index.scan()["updated"] == 0            # that is why the check exists
    assert check.run()["fresh"] == 1
    item = found(check)[("damaged", KONTO)]
    assert item["detail"]["why"] == "silent" and item["detail"]["good"]
    assert check.run()["fresh"] == 0                         # reported once, but still open
    assert check.public()["state"] == "bad"
    path.touch()                                             # a new date does not make it whole again
    check.run()
    assert ("damaged", KONTO) in found(check)
    path.write_bytes(original)                               # restored from a backup: settles itself
    os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
    check.run()
    assert check.public()["items"] == []


@pytest.mark.parametrize("content, why", [(b"", "empty"), (b"\0" * 900, "no_pdf")])
def test_emptied_or_overwritten_pdf_is_damage_even_with_a_new_date(check, settings, content, why):
    path = settings.archive / KONTO
    path.write_bytes(content)
    os.utime(path, (time.time() + 60,) * 2)
    check.run()
    assert found(check)[("damaged", KONTO)]["detail"]["why"] == why


def test_change_from_outside_is_only_a_note(check, settings):
    path = settings.archive / KONTO
    path.write_bytes(make_pdf("neue Fassung"))
    os.utime(path, (time.time() + 60,) * 2)
    assert check.run()["serious"] == 0
    assert found(check)[("changed", KONTO)]["note"] and check.public()["state"] == "ok"
    check.run()
    assert ("changed", KONTO) in found(check)                # still there the next morning
    rot(path)                                                # the new content is what counts from now on
    check.run()
    assert ("damaged", KONTO) in found(check)


def test_missing_moved_and_trashed(check, app, settings):
    a = settings.archive
    (a / REZEPT).unlink()                                                      # really gone
    (a / "oliver/Neu").mkdir()
    (a / KONTO).rename(a / "oliver/Neu/2026-03-01_Umbenannt.pdf")              # moved in the Finder
    client = TestClient(app, headers={"Authorization": "Bearer tok"})
    doc = client.get("/api/documents", params={"q": "Rechtsschutz"}).json()["items"][0]
    assert client.post(f"/api/documents/{doc['id']}/trash").status_code == 200
    result = check.run()
    assert set(found(check)) == {("missing", REZEPT)} and result["moved"] == 1
    # the trash is emptied later: that was explained already
    import shutil
    shutil.rmtree(a / ".papierkorb")
    check.run()
    assert set(found(check)) == {("missing", REZEPT)}


def test_missing_file_that_comes_back(check, settings):
    path = settings.archive / KONTO
    data = path.read_bytes()
    path.unlink()
    check.run()
    assert ("missing", KONTO) in found(check)
    path.write_bytes(data)
    check.run()
    assert found(check) == {}


def test_filed_and_edited_in_the_app_raises_nothing(check, app, settings):
    import base64
    client = TestClient(app, headers={"Authorization": "Bearer tok"})
    doc = client.get("/api/documents", params={"q": "Kontoauszug"}).json()["items"][0]
    res = client.post(f"/api/documents/{doc['id']}/edited", json={
        "pdf": base64.b64encode(make_pdf("bearbeitet")).decode(), "title": "Kontoauszug", "date": "2026-03-01",
        "text": "bearbeitet", "replace": True})
    assert res.status_code == 201, res.text
    check.run()
    assert check.public()["items"] == []


def test_moved_while_the_check_is_reading(check, settings, monkeypatch):
    """From a place not read yet to one already passed: must not count as missing."""
    source, target = settings.archive / KONTO, settings.archive / "aaa.pdf"
    real, done = mod.read_file, []

    def read(path):
        result = real(path)
        if not done and path != source:
            done.append(1)
            source.rename(target)
        return result
    monkeypatch.setattr(mod, "read_file", read)
    assert check.run()["serious"] == 0 and done
    assert check.public()["known"] == len(FILES)


def test_file_being_written_is_not_judged(check, settings, monkeypatch):
    real = mod.read_file
    monkeypatch.setattr(mod, "read_file", lambda p: None if p.name.endswith("Kontoauszug.pdf") else real(p))
    assert check.run()["serious"] == 0


def test_empty_or_missing_archive_raises_one_alarm_and_keeps_the_register(check, settings):
    away = settings.archive.with_name("weg")
    settings.archive.rename(away)
    check.run()
    assert set(found(check)) == {("unreachable", "")}
    settings.archive.mkdir()                                 # the mount point without the mount
    check.run()
    state = check.public()
    assert set(found(check)) == {("unreachable", "")} and state["known"] == len(FILES)
    assert not state["items"][0]["acceptable"]
    settings.archive.rmdir()
    away.rename(settings.archive)
    check.run()
    assert check.public()["items"] == []


def test_unreachable_archive_does_not_settle_open_findings(check, settings):
    rot(settings.archive / KONTO)
    check.run()
    away = settings.archive.with_name("weg")
    settings.archive.rename(away)
    check.run()
    assert {k for k, _ in found(check)} == {"unreachable", "damaged"}


def test_many_missing_at_once(app, settings):
    files = fill(settings, 40)
    check = app.state.pruefung
    check.run()
    for p in files[:30]:
        p.unlink()
    check.run()
    items = check.public()["items"]
    assert [i["kind"] for i in items] == ["mass_missing"] and items[0]["detail"]["count"] == 30
    assert check.public()["known"] == len(FILES) + 40        # the register was left alone
    files[0].write_bytes(make_pdf("Blatt 0"))                # one comes back before somebody says "right"
    check.accept(items[0]["id"])
    assert check.public()["known"] == len(FILES) + 11
    assert check.run()["serious"] == 0


def test_many_changed_at_once(app, settings):
    files = fill(settings, 40)
    check = app.state.pruefung
    check.run()
    for i, p in enumerate(files[:30]):
        p.write_bytes(make_pdf(f"verschluesselt {i}"))
        os.utime(p, (time.time() + 60,) * 2)
    assert check.run()["serious"] == 1
    assert check.run()["serious"] == 1                       # does not wear off
    items = check.public()["items"]
    assert [i["kind"] for i in items] == ["mass_changed"]
    check.accept(items[0]["id"])
    assert check.run()["serious"] == 0


@pytest.mark.skipif(os.geteuid() == 0, reason="root reads everything")
def test_locked_folder_is_not_missing_documents(check, settings):
    folder = settings.archive / "oliver/Banken"
    folder.chmod(0)
    try:
        check.run()
        assert set(found(check)) == {("unreadable", "oliver/Banken")}
    finally:
        folder.chmod(0o755)
    check.run()
    assert found(check) == {}


def test_odd_from_the_start_can_be_accepted(app, settings):
    (settings.archive / "oliver/leer.pdf").write_bytes(b"")
    (settings.archive / "oliver/leer.txt").write_bytes(b"x")
    check = app.state.pruefung
    check.run()
    items = check.public()["items"]
    assert [(i["kind"], i["path"], i["detail"]["why"]) for i in items] == [("invalid", "oliver/leer.pdf", "empty")]
    check.accept(items[0]["id"])
    check.run()
    assert found(check) == {}


def test_accepting_damage_takes_only_what_was_shown(check, settings):
    path = settings.archive / KONTO
    rot(path)
    check.run()
    item = found(check)[("damaged", KONTO)]
    path.write_bytes(b"schon wieder anders")
    with pytest.raises(mod.PruefungError):
        check.accept(item["id"])
    check.run()
    check.accept(found(check)[("damaged", KONTO)]["id"])
    check.run()
    assert found(check) == {}


def test_own_files(check, settings):
    (settings.data / "tags.json").write_text("{kaputt")
    old = time.time() - 3 * 86400
    for p in (settings.data / "alt.tmp", settings.archive / ".ordnung-tmp/x.pdf",
              settings.archive / "oliver/a.pdf.a1b2c3d4.partial"):
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(b"halb")
        os.utime(p, (old, old))
    (settings.data / "neu.tmp").write_bytes(b"gerade in Arbeit")
    broken = settings.data / "reference.db"
    broken.write_bytes(b"keine Datenbank, " * 100)
    with sqlite3.connect(settings.db_path) as con:
        con.execute("DELETE FROM fts WHERE rowid IN (SELECT id FROM files LIMIT 1)")
    con.close()
    check.run()
    got = found(check)
    assert set(got) == {("settings", "tags.json"), ("leftover", "alt.tmp"), ("leftover", ".ordnung-tmp/x.pdf"),
                        ("leftover", "oliver/a.pdf.a1b2c3d4.partial"), ("database", "reference.db"),
                        ("index", settings.db_path.name)}
    assert got[("index", settings.db_path.name)]["detail"] == {"unsearchable": 1, "orphans": 0}


def test_damaged_register_does_not_stop_the_app(check, settings):
    check.path.write_bytes(b"Muell" * 1000)
    app = create_app(settings, background=False)
    app.state.pruefung.run()
    state = app.state.pruefung.public()
    assert [i["kind"] for i in state["items"]] == ["register"] and state["known"] == len(FILES)
    aside = settings.data / state["items"][0]["detail"]["aside"]
    assert aside.read_bytes().startswith(b"Muell")           # kept, not thrown away


def test_each_archive_has_its_own_register(check, app, tmp_path):
    other = tmp_path / "anderes"
    other.mkdir()
    (other / "a.pdf").write_bytes(make_pdf("anders"))
    first, app.state.index.archive = app.state.index.archive, other
    assert check.public()["state"] == "never"
    assert check.run()["first"] and check.public()["known"] == 1 and found(check) == {}
    app.state.index.archive = first
    assert check.public()["known"] == len(FILES) and check.run()["serious"] == 0


def test_when_it_is_due(check):
    started = datetime.fromisoformat(check.public()["last"]["started"])

    def at(days: int, hour: int) -> datetime:
        return started.replace(hour=hour, minute=0, second=0) + timedelta(days=days)
    assert not check.due(1, 4, at(0, 23))
    assert not check.due(1, 4, at(1, 3)) and check.due(1, 4, at(1, 4))
    assert not check.due(7, 4, at(6, 12)) and check.due(7, 4, at(7, 4))
    assert not check.due(0, 4, at(99, 12))                   # switched off


def test_stop_leaves_everything_as_it_was(check, settings):
    (settings.archive / KONTO).unlink()
    stop = threading.Event()
    stop.set()
    before = {**check.public(), "progress": None}
    assert check.run(stop)["stopped"] and not check.running
    assert {**check.public(), "progress": None} == before


def test_routes_background_and_message(settings: Settings, monkeypatch):
    app = create_app(settings, background=True)
    sent = []
    monkeypatch.setattr(app.state.notify, "send", lambda *a, **k: sent.append((a, k)))
    app.state.system.update({"check_days": 0})
    with TestClient(app, client=("10.10.30.5", 50000)) as c:
        assert c.get("/api/pruefung").status_code == 401 and c.post("/api/pruefung").status_code == 401
        c.headers["Authorization"] = "Bearer tok"

        def once() -> dict:
            assert c.post("/api/pruefung").status_code == 202
            for _ in range(200):
                state = c.get("/api/pruefung").json()
                if not state["running"]:
                    return state
                time.sleep(0.05)
            raise AssertionError("check did not finish")
        assert once()["state"] == "ok" and not sent
        (settings.archive / KONTO).unlink()
        state = once()
        assert [i["kind"] for i in state["items"]] == ["missing"]
        assert len(sent) == 1 and sent[0][1]["fresh"] == 1 and KONTO not in str(sent)      # no names in the push
        assert app.state.notify.text("check.body", fresh=1, serious=1).startswith("1 ")
        number = state["items"][0]["id"]
        assert c.post(f"/api/pruefung/{number}/stimmt").json()["state"] == "ok"
        assert c.post(f"/api/pruefung/{number}/stimmt").status_code == 404
        assert c.put("/api/system/settings", json={"check_hour": 24}).status_code == 400


def test_only_for_administrators(app):
    app.state.users.create("gast", "geheim-genug-1", areas={"oliver": "read"})
    c = TestClient(app, client=("10.10.30.5", 50000))
    assert c.post("/api/login", json={"username": "gast", "password": "geheim-genug-1"}).status_code == 200
    assert c.get("/api/pruefung").status_code == 403 and c.post("/api/pruefung").status_code == 403


def test_every_finding_has_a_text_in_every_language():
    static = Path(mod.__file__).parent / "static"
    main = (static / "app.js").read_text(encoding="utf-8")
    wanted = {f"chk.k.{k}" for k in mod.KINDS} | {f"chk.w.{k}" for k in mod.KINDS if k not in ("damaged", "invalid")} \
        | {"chk.w.silent", "chk.w.empty", "chk.w.no_pdf", "chk.w.folder", "chk.i.empty", "chk.i.no_pdf"}
    for key in wanted:
        assert len(re.findall(rf'"{re.escape(key)}":', main)) == 2, key          # de and en
        for lang in ("fr", "it"):
            assert f'"{key}":' in (static / f"i18n-{lang}.js").read_text(encoding="utf-8"), (lang, key)
