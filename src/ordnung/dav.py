"""The way in from the phone: a small WebDAV door that leads into the inbox and nowhere else.

Built like the upload door of the sister app Augenblick!, with one difference: here the door only
takes things in. Photo apps want to see their folder, so Augenblick! shows it; in Ordnung! what lies
in the inbox is post that has not been looked at yet, and a key that lives on a phone should not show
it. So the door always looks empty, makes no folders, and lets nothing be read, changed or deleted.

What it does: an iPhone shortcut ("Share → Ordnung!"), a WebDAV app or the Finder puts a file
(PUT). Photos – HEIC from the iPhone included – become PDFs as in the upload in the browser, and the
result lands in the built-in inbox folder "hochgeladen", in the subfolder of the key's area if it has
one, so the inbox suggests that area. The keys for this door are their own: they open nothing else,
so they may live on a phone. Only their hashes are kept.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
import os
import secrets
import shutil
import threading
import time
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

import anyio
from fastapi import Request
from fastapi.responses import Response

from .upload import IMAGE_EXT, KEEP_EXT, MAX_FILE_BYTES, UploadError, prepare, store

log = logging.getLogger("ordnung.dav")

METHODS = ["OPTIONS", "PROPFIND", "MKCOL", "PUT", "HEAD", "GET", "DELETE", "MOVE", "COPY", "PROPPATCH", "LOCK", "UNLOCK"]
ALLOWED = "OPTIONS, PROPFIND, PUT, HEAD"
TRIES = 10              # wrong keys from one address …
PAUSE = 600             # … before it has to wait this many seconds
KEEP_FREE = 1024 ** 3   # an upload never leaves less than this free on the disk
REALM = 'Basic realm="Ordnung! Eingang", charset="UTF-8"'


class DavKeys:
    """The keys for the door. Kept apart from the other settings: it holds secrets."""

    def __init__(self, path: Path):
        self.path = path
        self._lock = threading.Lock()

    def load(self) -> list[dict]:
        try:
            stored = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            stored = {}
        return [{"id": str(k.get("id") or ""), "name": str(k.get("name") or ""), "area": str(k.get("area") or ""),
                 "hash": str(k.get("hash") or ""), "made": float(k.get("made") or 0), "last": float(k.get("last") or 0),
                 "count": int(k.get("count") or 0)}
                for k in stored.get("keys") or [] if isinstance(k, dict) and k.get("id") and k.get("hash")]

    def _write(self, keys: list[dict]) -> None:
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps({"keys": keys}, indent=1), encoding="utf-8")
        os.chmod(temp, 0o600)
        temp.replace(self.path)

    def new_key(self, name: str = "", area: str = "", key_id: str = "") -> tuple[str, str]:
        """A new key, or a new one in place of the one named by `key_id` – that one stops working at
        once. Shown this once and never again. Hands back (id, key)."""
        key = secrets.token_urlsafe(32)
        digest = hashlib.sha256(key.encode()).hexdigest()
        with self._lock:
            keys = self.load()
            found = next((k for k in keys if k["id"] == key_id), None) if key_id else None
            if key_id and not found:
                raise KeyError(key_id)
            if found:
                found.update(hash=digest, made=time.time())
            else:
                found = {"id": secrets.token_hex(4), "name": " ".join(name.split())[:40], "area": area,
                         "hash": digest, "made": time.time(), "last": 0.0, "count": 0}
                keys.append(found)
            self._write(keys)
            return found["id"], key

    def drop_key(self, key_id: str) -> None:
        with self._lock:
            self._write([k for k in self.load() if k["id"] != key_id])

    def change_key(self, key_id: str, name: str | None = None, area: str | None = None) -> None:
        with self._lock:
            keys = self.load()
            found = next((k for k in keys if k["id"] == key_id), None)
            if not found:
                raise KeyError(key_id)
            if name is not None:
                found["name"] = " ".join(name.split())[:40]
            if area is not None:
                found["area"] = area
            self._write(keys)

    def opens(self, key: str) -> dict | None:
        """The entry of the key that fits – None if none does."""
        if not key:
            return None
        digest = hashlib.sha256(key.encode()).hexdigest()
        hit = None
        for entry in self.load():               # look at every one, so the time taken tells nothing
            if hmac.compare_digest(digest, entry["hash"]):
                hit = entry
        return hit

    def arrived(self, key_id: str, files: int) -> None:
        with self._lock:
            keys = self.load()
            for entry in keys:
                if entry["id"] == key_id:
                    entry["last"] = time.time()
                    entry["count"] += files
            self._write(keys)

    def public(self) -> list[dict]:
        return [{k: entry[k] for k in ("id", "name", "area", "made", "last", "count")} for entry in self.load()]


def key_of(request: Request) -> str:
    """The key as the client sends it: as the password of a sign-in with any name, or as a bearer token."""
    header = request.headers.get("authorization", "")
    if header.startswith("Bearer "):
        return header[7:].strip()
    if header.startswith("Basic "):
        try:
            return base64.b64decode(header[6:]).decode("utf-8").partition(":")[2]
        except (ValueError, UnicodeDecodeError):
            return ""
    return ""


def file_name(path: str) -> str | None:
    """The name of the file a client puts. Folders in front are ignored (the door has none); None for
    what is hidden, has no name or tries to be clever."""
    parts = [part for part in path.split("/") if part]
    if not parts or len(parts) > 8:
        return None
    name = parts[-1]
    if name in (".", "..") or name.startswith(".") or len(name) > 200 or name != name.strip():
        return None
    if any(ord(sign) < 32 or sign in '\\:*?"<>|%' for sign in name):
        return None
    return name


def sniff(head: bytes) -> str:
    """The kind of file by its first bytes, for clients that send no name or none with a known ending
    (an iPhone shortcut that has no file name at hand). "" if it is nothing the door takes."""
    if head.startswith(b"%PDF-"):
        return "pdf"
    if head.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if head[4:8] == b"ftyp" and head[8:12] in (b"heic", b"heix", b"hevc", b"heim", b"heis", b"mif1", b"msf1"):
        return "heic"
    if head.startswith((b"II*\x00", b"MM\x00*")):
        return "tif"
    if head.startswith(b"RIFF") and head[8:12] == b"WEBP":
        return "webp"
    return ""


def _collection(href: str) -> str:
    return ('<?xml version="1.0" encoding="utf-8"?><D:multistatus xmlns:D="DAV:"><D:response>'
            f"<D:href>{escape(href)}</D:href><D:propstat><D:prop>"
            "<D:resourcetype><D:collection/></D:resourcetype><D:displayname>Eingang</D:displayname>"
            "</D:prop><D:status>HTTP/1.1 200 OK</D:status></D:propstat></D:response></D:multistatus>")


def mount(app, keys: DavKeys, target: Path, temp_dir: Path, settle: int, client_ip, areas, wake,
          base: str = "/dav", max_bytes: int = MAX_FILE_BYTES) -> None:
    """Hang the door into the app. `areas()` gives the names a key may lead into, `wake()` reads the
    inbox at once (it runs in a worker thread)."""
    misses: dict[str, list[float]] = {}
    guard = threading.Lock()

    def refuse(request: Request) -> Response | None:
        """None if the key fits; else the answer that sends the caller away."""
        who = client_ip(request)
        now = time.time()
        with guard:
            recent = [at for at in misses.get(who, []) if now - at < PAUSE]
            misses[who] = recent
            if len(recent) >= TRIES:
                return Response(status_code=429, headers={"Retry-After": str(PAUSE)})
            fits = keys.opens(key_of(request))
            if fits:
                request.state.dav_key = fits
                return None
            if request.headers.get("authorization"):
                recent.append(now)
        return Response(status_code=401, headers={"WWW-Authenticate": REALM})

    def folder_for(key: dict) -> Path:
        area = key["area"]
        if area and "/" not in area and not area.startswith((".", "@", "_")) and area in areas():
            return target / area
        return target

    def take_in(name: str, temp: Path, folder: Path) -> list[str]:
        data = temp.read_bytes()
        return store(folder, prepare([(name, data)], False), settle)

    async def door(request: Request) -> Response:
        method = request.method
        if method == "OPTIONS":
            return Response(status_code=200, headers={"DAV": "1", "Allow": ALLOWED, "MS-Author-Via": "DAV"})
        sent_away = refuse(request)
        if sent_away is not None:
            return sent_away
        path = request.path_params.get("path", "")
        at_root = not [part for part in path.split("/") if part]

        if method == "PROPFIND":
            # the inbox always looks empty: what waits there is nobody's business but the archive's
            if at_root:
                return Response(status_code=207, content=_collection(base + "/"),
                                media_type="application/xml; charset=utf-8")
            return Response(status_code=404)

        if method == "HEAD":
            return Response(status_code=200 if at_root else 404)

        if method == "PUT":
            name = "" if at_root else file_name(path)   # no name at all: the kind is read from the file
            if name is None:
                return Response(status_code=403)
            ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
            known = ext in IMAGE_EXT | KEEP_EXT
            if "content-range" in request.headers:
                return Response(status_code=400, content="uploads in pieces are not supported: send the file in one go")
            wanted = request.headers.get("content-length")
            size = int(wanted) if wanted and wanted.isdigit() else 0
            if size > max_bytes:
                return Response(status_code=413, content="file too large")
            temp_dir.mkdir(parents=True, exist_ok=True)
            if shutil.disk_usage(temp_dir).free - size < KEEP_FREE:
                return Response(status_code=507, content="not enough free space")
            temp = temp_dir / (secrets.token_hex(8) + ".part")
            key = request.state.dav_key
            try:
                written = 0
                async with await anyio.open_file(temp, "wb") as out:
                    async for chunk in request.stream():
                        written += len(chunk)
                        if written > max_bytes:
                            temp.unlink(missing_ok=True)
                            return Response(status_code=413, content="file too large")
                        await out.write(chunk)
                if wanted and wanted.isdigit() and int(wanted) != written:
                    raise OSError("the upload broke off")
                if not written:
                    return Response(status_code=400, content="empty file")
                if not known:
                    with open(temp, "rb") as head:
                        found = sniff(head.read(16))
                    if not found:
                        return Response(status_code=415, content="only PDFs, photos, docx and txt")
                    name = f"{name or time.strftime('Upload %Y-%m-%d %H-%M-%S')}.{found}"
                names = await anyio.to_thread.run_sync(take_in, name, temp, folder_for(key))
            except UploadError as exc:
                return Response(status_code=415, content=str(exc))
            finally:                            # also when the phone hangs up half way: leave no half file
                temp.unlink(missing_ok=True)
            keys.arrived(key["id"], len(names))
            log.info("dav: %s from key %s → %s", name, key["name"] or key["id"], ", ".join(names))
            await anyio.to_thread.run_sync(wake)
            return Response(status_code=201, headers={"Location": base + "/" + quote(name)})

        # making folders, reading, changing or deleting: not through this door
        return Response(status_code=403 if method in ("GET", "DELETE", "MOVE", "COPY", "MKCOL", "PROPPATCH") else 405,
                        headers={"Allow": ALLOWED})

    app.add_route(base, door, methods=METHODS, include_in_schema=False)
    app.add_route(base + "/{path:path}", door, methods=METHODS, include_in_schema=False)
