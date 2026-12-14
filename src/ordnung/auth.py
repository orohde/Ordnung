"""Sessions and the current user."""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import HTTPException, Request


COOKIE = "ordnung_session"              # plain http (local testing, own LAN without TLS)
COOKIE_SECURE = "__Host-ordnung_session"  # https: Secure, whole host only, no Domain
READING_METHODS = ("GET", "HEAD", "OPTIONS")
# What a key of another app (right "app", e.g. Wissen!) may ask, always for a named person and with
# exactly that person's rights: the Mappen and their Aufstellung, the deadlines and contracts with
# the documents of one folder to choose from, and a contract's fields – reading them, letting the
# AI propose them, storing them. The households may be changed only for an administrator of ours.
# Nothing else: no files, no search, no moving, no deleting.
import re as _re

APP_READ = ("/api/mappen", "/api/mappen/aufstellung", "/api/fristen", "/api/vertraege", "/api/haushalte",
            "/api/felder/vorlagen", "/api/documents")
APP_FIELDS = _re.compile(r"^/api/documents/[0-9a-f]{6,64}/felder(/ki)?$")
APP_WRITE = {("PUT", "/api/haushalte"), ("POST", "/api/vertraege/ordner")}
APP_USER_HEADER = "x-ordnung-user"


@dataclass(frozen=True)
class User:
    name: str
    display_name: str = ""
    is_admin: bool = False
    areas: dict[str, str] | None = None  # None = every area (administrators)

    def can_read(self, area: str) -> bool:
        return self.areas is None or area in self.areas

    def can_write(self, area: str) -> bool:
        return self.areas is None or self.areas.get(area) == "write"


def is_https(request: Request) -> bool:
    return request.url.scheme == "https" or request.headers.get("x-forwarded-proto", "") == "https"


def cookie_name(request: Request) -> str:
    return COOKIE_SECURE if is_https(request) else COOKIE


def session_token(request: Request) -> str:
    return request.cookies.get(cookie_name(request), "")


def client_ip(request: Request) -> str:
    return request.client.host if request.client else ""


def is_external(request: Request) -> bool:
    return not request.app.state.networks.is_internal(client_ip(request))


def needs_mfa_outside(request: Request, account) -> bool:
    """From outside, an account needs the second factor if it has one or policy demands it."""
    return account.has_totp or request.app.state.security.load().require_2fa_external


def current_user(request: Request) -> User:
    header = request.headers.get("authorization", "")
    if header.startswith("Bearer "):
        key = request.app.state.apikeys.check(header[7:].strip())
        if not key:
            raise HTTPException(status_code=401, detail="not authenticated")
        if key.right == "write":
            return User(name="api", display_name=key.name, is_admin=True)
        if key.right == "app":
            return _app_user(request, key)
        # a reading key changes nothing, whatever the route would allow; the MCP endpoint is
        # a POST for every call and keeps reading keys away from its writing tools itself
        if request.method not in READING_METHODS and request.url.path != "/api/mcp":
            raise HTTPException(status_code=403, detail="this API key may only read")
        # it sees every area, like an administrator, but is none: admin-only routes stay shut
        areas = {a["name"]: "read" for a in request.app.state.index.areas()}
        return User(name="api", display_name=key.name, is_admin=False, areas=areas)
    session = request.app.state.sessions.get(session_token(request), client_ip(request))
    account = request.app.state.users.get(session.user) if session else None
    if account:
        # a session from home without second factor does not open the door from outside
        if not session.mfa and is_external(request) and needs_mfa_outside(request, account):
            raise HTTPException(status_code=401, detail="not authenticated")
        return User(
            name=account.name,
            display_name=account.display_name or account.name,
            is_admin=account.is_admin,
            areas=None if account.is_admin else dict(account.areas),
        )
    raise HTTPException(status_code=401, detail="not authenticated")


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
        areas = {a["name"]: "write" for a in request.app.state.index.areas()}
    else:
        areas = dict(account.areas)
    # an administrator of ours may set the households from the other app; nothing else admin-only opens
    return User(name=account.name, display_name=account.display_name or account.name,
                is_admin=account.is_admin and path == "/api/haushalte", areas=areas)


def require_admin(request: Request) -> User:
    user = current_user(request)
    if not user.is_admin:
        raise HTTPException(status_code=403, detail="administrators only")
    return user
