"""The WebDAV door: an upload key puts files into the inbox – and does nothing else."""

import base64
import io

import pytest
from fastapi.testclient import TestClient

from ordnung.app import create_app

from conftest import make_pdf

ADMIN = {"Authorization": "Bearer tok"}


@pytest.fixture
def app(settings):
    return create_app(settings, background=False)


def new_key(c: TestClient, **body) -> tuple[str, dict]:
    res = c.post("/api/dav/keys", json=body, headers=ADMIN)
    assert res.status_code == 201, res.text
    data = res.json()
    return data["key"], data


def basic(key: str) -> dict:
    return {"Authorization": "Basic " + base64.b64encode(f"iphone:{key}".encode()).decode()}


def test_pdf_lands_in_the_inbox(app, settings):
    c = TestClient(app)
    key, _ = new_key(c, name="Oliver")
    res = c.put("/dav/Brief%20vom%20Amt.pdf", content=make_pdf("Brief vom Amt"), headers=basic(key))
    assert res.status_code == 201
    assert (settings.data / "hochgeladen" / "Brief vom Amt.pdf").is_file()
    assert not list((settings.data / ".dav-temp").iterdir())          # nothing half left behind
    names = [i["name"] for i in c.get("/api/inbox", headers=ADMIN).json()["items"]]
    assert any("Brief vom Amt" in n for n in names)
    entry = c.get("/api/dav", headers=ADMIN).json()["keys"][0]
    assert entry["count"] == 1 and entry["last"] > 0 and "hash" not in entry


def test_bearer_key_works_too_and_photo_becomes_pdf(app, settings):
    from PIL import Image
    c = TestClient(app)
    key, _ = new_key(c)
    buf = io.BytesIO()
    Image.new("RGB", (60, 40), "white").save(buf, "JPEG")
    res = c.put("/dav/Foto.jpg", content=buf.getvalue(), headers={"Authorization": f"Bearer {key}"})
    assert res.status_code == 201
    assert (settings.data / "hochgeladen" / "Foto.pdf").read_bytes().startswith(b"%PDF-")


def test_key_with_area_goes_into_that_subfolder(app, settings):
    c = TestClient(app)
    key, _ = new_key(c, name="Erika", area="erika")
    assert c.put("/dav/x.pdf", content=make_pdf("x"), headers=basic(key)).status_code == 201
    assert (settings.data / "hochgeladen" / "erika" / "x.pdf").is_file()
    assert c.post("/api/dav/keys", json={"area": "gibtsnicht"}, headers=ADMIN).status_code == 404


def test_door_only_takes_in(app, settings):
    c = TestClient(app)
    key, _ = new_key(c)
    auth = basic(key)
    c.put("/dav/a.pdf", content=make_pdf("a"), headers=auth)
    listing = c.request("PROPFIND", "/dav/", headers={**auth, "Depth": "1"})
    assert listing.status_code == 207 and "a.pdf" not in listing.text        # the inbox looks empty
    for method in ("GET", "DELETE", "MOVE", "COPY", "MKCOL", "PROPPATCH"):
        assert c.request(method, "/dav/a.pdf", headers=auth).status_code == 403, method
    assert c.request("PROPFIND", "/dav/a.pdf", headers=auth).status_code == 404
    # the upload key opens no API
    assert c.get("/api/inbox", headers={"Authorization": f"Bearer {key}"}).status_code == 401
    assert c.get("/api/documents", headers={"Authorization": f"Bearer {key}"}).status_code == 401


def test_refuses_wrong_types_hidden_names_and_bad_pdfs(app):
    c = TestClient(app)
    key, _ = new_key(c)
    auth = basic(key)
    assert c.put("/dav/virus.exe", content=b"MZ", headers=auth).status_code == 415
    assert c.put("/dav/.versteckt.pdf", content=make_pdf("x"), headers=auth).status_code == 403
    assert c.put("/dav/falsch.pdf", content=b"kein pdf", headers=auth).status_code == 415
    assert c.put("/dav/leer.pdf", content=b"", headers=auth).status_code == 400


def test_wrong_key_is_refused_and_slowed_down(app):
    c = TestClient(app)
    new_key(c)
    assert c.put("/dav/a.pdf", content=b"x").status_code == 401
    for _ in range(10):
        assert c.put("/dav/a.pdf", content=b"x", headers=basic("falsch")).status_code == 401
    assert c.put("/dav/a.pdf", content=b"x", headers=basic("falsch")).status_code == 429


def test_renew_and_delete_key(app):
    c = TestClient(app)
    key, data = new_key(c, name="alt")
    renewed = c.post(f"/api/dav/keys/{data['key_id']}/renew", headers=ADMIN).json()
    assert c.put("/dav/a.pdf", content=make_pdf("a"), headers=basic(key)).status_code == 401
    assert c.put("/dav/a.pdf", content=make_pdf("a"), headers=basic(renewed["key"])).status_code == 201
    c.patch(f"/api/dav/keys/{data['key_id']}", json={"name": "neu"}, headers=ADMIN)
    assert c.get("/api/dav", headers=ADMIN).json()["keys"][0]["name"] == "neu"
    c.delete(f"/api/dav/keys/{data['key_id']}", headers=ADMIN)
    assert c.put("/dav/b.pdf", content=make_pdf("b"), headers=basic(renewed["key"])).status_code == 401


def test_key_management_is_for_admins(app):
    c = TestClient(app)
    assert c.get("/api/dav").status_code == 401
    assert c.post("/api/dav/keys", json={}).status_code == 401


def test_no_name_or_no_ending_the_kind_is_read_from_the_file(app, settings):
    """An iPhone shortcut may have no file name at hand: then the door looks at the first bytes."""
    from PIL import Image
    c = TestClient(app)
    key, _ = new_key(c, name="Oliver")
    auth = {"Authorization": f"Bearer {key}"}
    assert c.put("/dav/", content=make_pdf("ohne Namen"), headers=auth).status_code == 201
    res = c.put("/dav/Scan%20vom%2029.11", content=make_pdf("ohne Endung"), headers=auth)
    assert res.status_code == 201 and res.headers["location"].endswith(".pdf")
    buf = io.BytesIO()
    Image.new("RGB", (40, 30), "white").save(buf, "JPEG")
    assert c.put("/dav/", content=buf.getvalue(), headers=auth).status_code == 201
    assert c.put("/dav/", content=b"MZ nichts", headers=auth).status_code == 415
    assert c.put("/dav/ohne", content=b"irgendwas", headers=auth).status_code == 415
