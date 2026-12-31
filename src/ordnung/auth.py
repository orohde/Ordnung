"""Who the app is and who is asking. The work itself is done in the shared package ``fundament``;
what is Ordnung!'s own is the key of another app, which asks on behalf of one of our people."""

from __future__ import annotations

import re

from fastapi import HTTPException, Request
from fundament.auth import READING_METHODS, Auth, User, client_ip
from fundament.identity import App

APP = App(name="Ordnung!", slug="ordnung", key_prefix="ord_")

# What a key of another app (right "app", e.g. Wissen!) may ask, always for a named person and with
# exactly that person's rights: the Mappen and their Aufstellung, the deadlines and contracts with
# the documents of one folder to choose from, and a contract's fields – reading them, letting the
# AI propose them, storing them. The households may be changed only for an administrator of ours.
# Nothing else: no files, no search, no moving, no deleting.
APP_READ = ("/api/mappen", "/api/mappen/aufstellung", "/api/fristen", "/api/vertraege", "/api/haushalte",
            "/api/felder/vorlagen", "/api/documents")
APP_FIELDS = re.compile(r"^/api/documents/[0-9a-f]{6,64}/felder(/ki)?$")
APP_WRITE = {("PUT", "/api/haushalte"), ("POST", "/api/vertraege/ordner")}
APP_USER_HEADER = "x-ordnung-user"
RIGHTS = ("read", "write", "app")


def _areas(request: Request) -> list[str]:
    return [a["name"] for a in request.app.state.index.areas()]


def _app_allowed(method: str, path: str) -> bool:
    if APP_FIELDS.match(path):
        return method in READING_METHODS + ("PUT", "POST")
    if method in READING_METHODS:
        return path in APP_READ
    return (method, path) in APP_WRITE


def _app_user(request: Request, key) -> User:
    """Another app asks on behalf of one of our people: it gets that person's rights, on a few routes only."""
    path, method = request.url.path, request.method
    if not _app_allowed(method, path):
        raise HTTPException(status_code=403, detail="this key may not do that")
    name = request.headers.get(APP_USER_HEADER, "").strip()
    account = request.app.state.users.get(name) if name else None
    if not account:
        raise HTTPException(status_code=403, detail="unknown person")
    if account.is_admin:
        areas = {name: "write" for name in _areas(request)}
    else:
        areas = dict(account.areas)
    # an administrator of ours may set the households from the other app; nothing else admin-only opens
    return User(name=account.name, display_name=account.display_name or account.name,
                is_admin=account.is_admin and path == "/api/haushalte", areas=areas)


# The MCP endpoint is a POST for every call and keeps reading keys away from its writing tools itself.
auth = Auth(APP, read_areas=_areas, reading_posts=("/api/mcp",), rights={"app": _app_user})
current_user, require_admin = auth.current_user, auth.require_admin

__all__ = ["APP", "RIGHTS", "User", "auth", "client_ip", "current_user", "require_admin"]
