"""Settings that moved from the environment into the app: background work, home network, first setup."""

import dataclasses
import os
import subprocess
import sys
import time

import pytest
from fastapi.testclient import TestClient

from ordnung.app import create_app
from ordnung.config import Settings

HOME = ("10.10.30.5", 50000)
OUTSIDE = ("203.0.113.7", 50000)


def admin(settings: Settings, where=HOME) -> TestClient:
    c = TestClient(create_app(settings, background=False), client=where)
    assert c.post("/api/login", json={"username": "oliver", "password": "geheim123"}).status_code == 200
    return c


def test_system_settings_default_from_env_and_change(settings: Settings):
    c = admin(settings)
    got = c.get("/api/system/settings").json()
    assert (got["ocr"], got["ocr_lang"], got["rescan_minutes"]) == (False, "deu+eng", 0)   # from Settings
    res = c.put("/api/system/settings", json={"ocr": True, "ocr_lang": "deu+fra", "ocr_max_pages": 50,
                                              "rescan_minutes": 15, "text_workers": 2})
    assert res.status_code == 200, res.text
    assert res.json()["ocr_lang"] == "deu+fra" and res.json()["defaults"]["ocr_lang"] == "deu+eng"
    assert c.get("/api/status").json()["ocr"] in (True, False)       # depends on Tesseract being there
    # survives a restart, the environment no longer wins
    again = admin(settings).get("/api/system/settings").json()
    assert (again["ocr"], again["ocr_max_pages"], again["rescan_minutes"], again["text_workers"]) == (True, 50, 15, 2)
    for bad in ({"ocr_lang": "deu; rm -rf"}, {"rescan_minutes": 0}, {"text_workers": 99}, {"ocr_max_pages": 0}):
        assert c.put("/api/system/settings", json=bad).status_code == 400, bad


def test_home_networks_in_settings(settings: Settings):
    c = admin(settings)
    assert c.get("/api/security").json()["client_ip"] == "10.10.30.5"
    assert c.put("/api/security", json={"internal_networks": "kaputt"}).status_code == 400
    # would throw the admin who saves it out of the home network
    res = c.put("/api/security", json={"internal_networks": "192.168.1.0/24"})
    assert res.status_code == 400 and "10.10.30.5" in res.json()["detail"]
    res = c.put("/api/security", json={"internal_networks": "10.10.0.0/16\n203.0.113.0/24"})
    assert res.status_code == 200, res.text
    assert res.json()["internal_networks"] == "10.10.0.0/16, 203.0.113.0/24"
    # takes effect at once: that address counts as home now
    outside = TestClient(c.app, client=OUTSIDE)
    assert outside.post("/api/login", json={"username": "oliver", "password": "geheim123"}).status_code == 200
    assert outside.get("/api/me").json()["external"] is False
    # empty: back to the default ranges
    assert c.put("/api/security", json={"internal_networks": ""}).json()["internal_networks"] == ""
    assert TestClient(c.app, client=OUTSIDE).get("/api/setup").json()["home"] is False


def test_first_setup_page(settings: Settings):
    fresh = dataclasses.replace(settings, admin_password="")      # no account from the environment
    app = create_app(fresh, background=False)
    outside = TestClient(app, client=OUTSIDE)
    assert outside.get("/api/setup").json() == {"needed": True, "home": False, "provider": None}
    assert outside.post("/api/setup", json={"username": "anna", "password": "lang-genug-2026"}).status_code == 403
    home = TestClient(app, client=HOME)
    assert home.post("/api/setup", json={"username": "anna", "password": "kurz"}).status_code == 400
    res = home.post("/api/setup", json={"username": "Anna", "password": "lang-genug-2026", "display_name": "Anna R."})
    assert res.status_code == 201, res.text
    me = home.get("/api/me").json()                                  # signed in right away
    assert (me["name"], me["is_admin"]) == ("anna", True)
    assert home.get("/api/setup").json()["needed"] is False
    other = TestClient(app, client=HOME)
    assert other.post("/api/setup", json={"username": "mallory", "password": "lang-genug-2026"}).status_code == 409


def test_extractor_goes_to_worker_processes(settings: Settings, tmp_path):
    """Text extraction runs in a process pool: the extractor must survive pickling and follow the settings."""
    import pickle
    app = create_app(settings, background=False)
    app.state.system.update({"ocr_lang": "eng", "ocr_max_pages": 5})
    extractor = pickle.loads(pickle.dumps(app.state.make_extractor()))
    assert extractor.keywords == {"ocr": False, "lang": "eng", "max_ocr_pages": 5}
    app.state.index.scan()
    assert app.state.index.extract_pending(app.state.make_extractor(), workers=2) > 0


@pytest.mark.parametrize("name,address,change", [
    ("system", "/api/system/settings", {"ocr_max_pages": 5}),
    ("ai", "/api/ai", {"monthly_limit_usd": 3}),
    ("security", "/api/security", {"min_password": 9}),
    ("storage", "/api/storage", {"trash_days": 5}),
    ("mail", "/api/mail", {"port": 994}),
    ("haushalte", "/api/haushalte", {"haushalte": [{"name": "Wir", "areas": ["oliver"]}]}),
    ("steuer", "/api/steuer", {"faelle": [{"name": "Wir", "areas": ["oliver"]}]}),
])
def test_damaged_settings_are_said_and_kept(settings: Settings, name, address, change):
    """A damaged file is no fresh installation: what was set must not be replaced by the defaults."""
    c = admin(settings)
    res = c.put(address, json=change)
    assert res.status_code == 200, res.text
    path = settings.data / f"{name}.json"
    assert path.stat().st_mode & 0o777 == 0o600
    for broken in ('{"mcp": tr', "[]", ""):
        path.write_text(broken)
        for got in (c.get(address), c.put(address, json=change)):
            assert got.status_code == 503 and got.json()["detail"] == {"code": "damaged file", "file": f"{name}.json"}
        assert path.read_text() == broken


def test_damaged_decisions_are_kept_before_anything_is_done(settings: Settings):
    """Tags, fields, upload keys, rules and more cannot be rebuilt from the archive."""
    c = admin(settings)
    c.app.state.index.scan()
    doc = c.get("/api/documents", params={"q": "kontoauszug", "recursive": True}).json()["items"][0]["id"]
    calls = {
        "tags": lambda: c.put(f"/api/documents/{doc}/tags", json={"tags": ["Neu"]}),
        "felder": lambda: c.put(f"/api/documents/{doc}/felder", json={"vorlage": "vertrag", "werte": {"anbieter": "X"}}),
        "dav": lambda: c.post("/api/dav/keys", json={"name": "Telefon"}),
        "rules": lambda: c.post("/api/rules", json={"folder": "Banken", "conditions": [{"type": "contains", "value": "abc"}]}),
        "folders": lambda: c.post("/api/folders", json={"path": "Neu"}),
        "vertraege": lambda: c.post("/api/vertraege/ordner", json={"area": "oliver", "folder": "Banken"}),
        "replaced": lambda: c.get(f"/api/documents/{doc}/successor"),
        "users": lambda: c.get("/api/users"),
        "apikeys": lambda: c.get("/api/security/api-keys"),
    }
    for name, call in calls.items():
        path = settings.data / f"{name}.json"
        before = path.read_text() if path.exists() else None
        path.write_text('{"halb')
        got = call()
        assert got.status_code == 503 and got.json()["detail"] == {"code": "damaged file", "file": path.name}, name
        assert path.read_text() == '{"halb', name
        if before is None:
            path.unlink()
        else:
            path.write_text(before)
    for name, use in (("doppel.json", c.app.state.doppel._dismissed), ("mail-log.json", c.app.state.mail.store.events)):
        (settings.data / name).write_text("{halb")            # nothing to lose: kept aside, starting anew
        assert not use() and not (settings.data / name).exists()
        assert len(list(settings.data.glob(name.replace(".json", ".damaged-*.json")))) == 1


def test_settings_are_saved_all_or_nothing(settings: Settings):
    c = admin(settings)
    assert c.put("/api/system/settings", json={"ocr": True, "check_hour": 24}).status_code == 400
    assert c.get("/api/system/settings").json()["ocr"] is False
    for good in ({"check_days": 0, "check_hour": 23}, {"ocr_max_pages": 1000, "text_workers": 16, "rescan_minutes": 1440}):
        saved = c.put("/api/system/settings", json=good).json()
        assert {k: saved[k] for k in good} == good
    assert c.put("/api/me/prefs", json={"language": "fr", "accent": "pink"}).status_code == 400
    assert c.get("/api/me/prefs").json()["language"] == ""


def test_the_single_key_from_before_becomes_a_named_one(settings: Settings):
    c = admin(settings)
    keys = c.get("/api/security/api-keys").json()
    assert [(k["name"], k["right"]) for k in keys] == [("API", "write")]
    assert c.app.state.security.load().api_token == ""
    c.app.state.security.set_api_token("noch-einer")          # the name is taken: the key must not get lost
    again = create_app(settings, background=False)
    assert [k.name for k in again.state.apikeys.all()] == ["API", "API 2"]
    assert TestClient(again, client=HOME).get("/api/users", headers={"Authorization": "Bearer noch-einer"}).status_code == 200
    assert again.state.security.load().api_token == ""


def test_a_second_process_does_not_touch_the_index(tmp_path):
    """Turned away before anything is opened: not one file appears."""
    data = tmp_path / "data"
    data.mkdir()
    code = ("import fundament.files as f, sys; f.only_one_process(__import__('pathlib').Path(sys.argv[1]), wait=0); "
            "print('da', flush=True); sys.stdin.read()")
    first = subprocess.Popen([sys.executable, "-c", code, data], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    try:
        assert first.stdout.readline() == "da\n"
        second = subprocess.Popen([sys.executable, "-m", "ordnung"], stderr=subprocess.DEVNULL,
                                  env={**os.environ, "ORDNUNG_DATA": str(data), "ORDNUNG_ARCHIVE": str(tmp_path / "archiv"),
                                       "ORDNUNG_PORT": "0", "VERSIONSPRUEFUNG": "0"})
        time.sleep(4)                    # it waits up to 20 seconds for a predecessor to leave
        assert second.poll() is None and [p.name for p in data.iterdir()] == [".lock"]
        second.kill()
        second.wait()
    finally:
        first.kill()
        first.wait()


def test_the_shared_menu_is_served(settings: Settings):
    c = admin(settings)
    page = c.get("/").text
    assert "data-settings-menu" in page and page.index("fundament/menu.js") < page.index('src="app.js"')
    for name in ("menu.js", "menu.css"):
        assert c.get(f"/fundament/{name}").status_code == 200
