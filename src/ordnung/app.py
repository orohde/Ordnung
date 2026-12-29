"""FastAPI application: REST API and web UI."""

from __future__ import annotations

import base64
import binascii
import re
import shutil
import functools
import json
import logging
import os
import sqlite3
import threading
import time
from datetime import date as _date
from decimal import Decimal
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from . import __version__, outbound
from .ai import AIError, AIService
from .changes import Changes, topics_for
from .apikeys import ApiKeyStore, KeyError_
from .altablage import ALT, cutoff, from_alt, is_alt, prune_empty
from .auth import (User, client_ip, cookie_name, current_user, is_external, is_https,
                   require_admin, session_token)
from .config import Settings, load_settings
from .docops import DocOpError
from .docops import move as move_doc
from .docops import rename as rename_doc
from .docops import purge_trash, trash_file, trash_list
from .docops import restore as restore_doc
from .docops import trash as trash_doc
from .editor import EditorError, SignatureStore, save_beside
from .felder import FelderError, FelderStore
from . import fristen as fristen_mod
from .fristen import HaushaltStore
from .felder import parse_ai as parse_felder
from .felder import vorlagen as felder_vorlagen
from .felder import AI_FIELDS_FORMAT, AI_FIELDS_HINT
from .index import Index
from .textextract import extract, render_thumb, tesseract_available
from .folders import STARTER_HOUSEHOLD, FolderError, FolderTemplate
from .importplan import ImportPlanner
from .doppel import Doppel
from .inbox import AI_INSTRUCTIONS, SETTLE_SECONDS, InboxError, InboxService, inbox_prompts
from .mailin import MailError, MailInbox, MailStore
from .dav import DavKeys, mount as mount_dav
from .prefs import PrefsStore
from .rules import RuleError, RuleService, check_conditions
from .senders import SenderBook, SenderService, describe
from .system import SystemConfig, SystemStore
from .versionspruefung import UpdateCheck
from .successors import SuccessorStore
from .steuer import SteuerError, SteuerService, SteuerStore
from .tags import TagError, TagStore
from .tags import clean as clean_tag
from .storage import StorageError, StorageService, path_status
from .oidc import Oidc, OidcError, OidcSettings
from .security import (
    BodyLimit, DEFAULT_INTERNAL, LoginGuard, Networks, Notifier, SecurityStore, SessionStore, describe_agent,
                       normalise_networks, otpauth_uri, qr_data_uri)
from .users import UserError, UserStore

log = logging.getLogger("ordnung")
STATIC = Path(__file__).parent / "static"

MEDIA_TYPES = {
    "pdf": "application/pdf",
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "tif": "image/tiff",
    "tiff": "image/tiff",
    "txt": "text/plain; charset=utf-8",
}


class EditedIn(BaseModel):
    pdf: str = Field(max_length=120_000_000)        # base64
    title: str = Field(max_length=200)
    date: str | None = None
    text: str = Field(default="", max_length=50_000)
    keep_tags: bool = True
    replace: bool = False                           # original to the trash instead of keeping both
    add_tags: list[str] = Field(default_factory=list, max_length=10)   # e.g. "Bezahlt" from a stamp
    fresh_text: bool = False                        # pages were removed: read the text anew, not the old one


class UploadFile(BaseModel):
    name: str = Field(max_length=255)
    data: str = Field(max_length=90_000_000)      # base64


class UploadIn(BaseModel):
    files: list[UploadFile] = Field(min_length=1, max_length=30)
    combine: bool = False


class AreaIn(BaseModel):
    name: str = Field(max_length=40)
    label: str = Field(default="", max_length=40)


class MoveIn(BaseModel):
    folder: str = Field(max_length=1000)
    area: str | None = Field(None, max_length=40, description="target area; default: the document's own")


class AltIn(BaseModel):
    ids: list[str] = Field(default_factory=list, max_length=5000, description="single documents")
    folder: str | None = Field(None, max_length=1000, description="a whole folder with its subfolders")
    older_than_years: int | None = Field(None, ge=1, le=200, description="everything dated before today minus N years")
    areas: str | None = Field(None, max_length=1000, description="comma-separated areas (folder and years)")
    restore: bool = Field(False, description="take documents back out of the Altablage")
    dry_run: bool = Field(False, description="only count what would move")


class DocMetaIn(BaseModel):
    title: str = Field(max_length=200)
    date: str = Field(max_length=10)


class RestoreIn(BaseModel):
    trash_path: str = Field(max_length=2000)


class SetupIn(BaseModel):
    username: str = Field(max_length=100)
    password: str = Field(max_length=1000)
    display_name: str = Field("", max_length=100)


class Login(BaseModel):
    username: str = Field(max_length=100)
    password: str = Field(max_length=1000)
    code: str | None = Field(None, max_length=20, description="second factor: app code or recovery code")


class PasswordConfirm(BaseModel):
    password: str = Field(max_length=1000)


class CodeIn(BaseModel):
    code: str = Field(max_length=20)


class TotpOff(BaseModel):
    password: str = Field(max_length=1000)
    code: str = Field(max_length=20)


class SystemChange(BaseModel):
    ocr: bool | None = None
    ocr_lang: str | None = Field(None, max_length=200)
    ocr_max_pages: int | None = None
    rescan_minutes: int | None = None
    text_workers: int | None = None
    mcp: bool | None = None


class SecurityChange(BaseModel):
    internal_networks: str | None = Field(None, max_length=2000)
    require_2fa_external: bool | None = None
    require_2fa_internal: bool | None = None
    min_password: int | None = None
    ntfy_url: str | None = Field(None, max_length=500)
    ntfy_token: str | None = Field(None, max_length=200)
    clear_ntfy_token: bool = False
    notify_external_login: bool | None = None
    notify_lockout: bool | None = None
    notify_2fa_changes: bool | None = None
    oidc_enabled: bool | None = None
    oidc_issuer: str | None = Field(None, max_length=500)
    oidc_client_id: str | None = Field(None, max_length=200)
    oidc_client_secret: str | None = Field(None, max_length=500)
    clear_oidc_secret: bool = False
    oidc_name: str | None = Field(None, max_length=60)
    oidc_auto_create: bool | None = None


class MailChange(BaseModel):
    enabled: bool | None = None
    host: str | None = Field(None, max_length=200)
    port: int | None = None
    user: str | None = Field(None, max_length=200)
    password: str | None = Field(None, max_length=500)
    clear_password: bool = False
    folder: str | None = Field(None, max_length=200)
    check_auth: bool | None = None
    reject_days: int | None = None


class TreePrefs(BaseModel):
    tree_open: list[str] | None = Field(None, max_length=5000)
    language: str | None = Field(None, max_length=5)
    accent: str | None = Field(None, max_length=20)     # colour of the look: one of palette.css, '' = the app's own
    stamps: list[dict] | None = Field(None, max_length=30)     # own stamp templates for the editor


class NewUser(BaseModel):
    name: str
    password: str
    display_name: str = ""
    is_admin: bool = False
    areas: dict[str, str] = Field(default_factory=dict)
    emails: list[str] = Field(default_factory=list)
    mail_area: str = ""


class UserChange(BaseModel):
    display_name: str | None = None
    password: str | None = None
    is_admin: bool | None = None
    areas: dict[str, str] | None = None
    emails: list[str] | None = None
    mail_area: str | None = None
    reset_totp: bool = False
    sign_out: bool = False


class AIChange(BaseModel):
    enabled: bool | None = None
    provider: str | None = None
    model: str | None = None
    base_url: str | None = None
    api_key: str | None = None
    clear_key: bool = False
    monthly_limit_usd: float | None = Field(None, ge=0)
    excluded_areas: list[str] | None = None
    inbox_auto: bool | None = None
    inbox_prompt: str | None = Field(None, max_length=6000)
    inbox_prompts: list[dict] | None = None
    inbox_default: str | None = Field(None, max_length=60)


class KeinDoppelIn(BaseModel):
    a: str = Field(pattern="^[0-9a-f]{64}$")
    b: str = Field(pattern="^[0-9a-f]{64}$")


class InboxAIIn(BaseModel):
    instructions: str | None = Field(None, max_length=6000)   # one-off text (API)
    prompt: str | None = Field(None, max_length=60)           # name of a saved instruction


class InboxIn(BaseModel):
    id: str | None = None
    name: str = ""
    path: str
    area: str = ""
    enabled: bool = False
    after_import: str = "move"
    delete_days: int = 0


class StorageChange(BaseModel):
    archive_path: str | None = None
    reference_path: str | None = None
    inboxes: list[InboxIn] | None = None
    area_labels: dict[str, str] | None = None
    trash_days: int | None = None


class MappeIn(BaseModel):
    name: str = Field(max_length=60)
    area: str = Field(max_length=64)


class MappeChange(BaseModel):
    old: str = Field(max_length=60)
    new: str | None = Field(None, max_length=60)
    area: str | None = Field(None, max_length=64)


class SteuerFallIn(BaseModel):
    id: str | None = Field(None, max_length=60)
    name: str = Field(max_length=25)
    areas: list[str] = Field(max_length=50)
    area: str | None = Field(None, max_length=64)


class HaushaltIn(BaseModel):
    name: str = Field(max_length=60)
    areas: list[str] = Field(max_length=40)


class VertragOrdnerIn(BaseModel):
    area: str = Field(max_length=60)
    folder: str = Field(max_length=500)
    kein_vertrag: bool = True


class HaushalteIn(BaseModel):
    haushalte: list[HaushaltIn] = Field(max_length=20)


class SteuerSetupIn(BaseModel):
    faelle: list[SteuerFallIn] = Field(max_length=20)
    ki: bool | None = None


class SteuerYearIn(BaseModel):
    fall: str = Field(max_length=60)
    jahr: int = Field(ge=1900, le=2200)


class SteuerDecideIn(SteuerYearIn):
    ids: list[str] = Field(min_length=1, max_length=2000)
    status: str = Field(pattern="^(ja|nein|offen)$", description="ja: into the Mappe, nein: never again, offen: forget")
    bereich: str | None = Field(None, max_length=30)
    to_fall: str | None = Field(None, max_length=60, description="put it into another case's Mappe")


class SteuerBereichIn(BaseModel):
    id: str = Field(max_length=100)
    bereich: str = Field(max_length=30)


class ConditionIn(BaseModel):
    type: str
    value: str


class RuleIn(BaseModel):
    folder: str
    conditions: list[ConditionIn]
    source: str = "manual"
    note: str = ""
    label: str = ""


class SenderChange(BaseModel):
    name: str | None = None
    own: bool | None = None


class DeclineIn(BaseModel):
    folder: str


class RuleChange(BaseModel):
    conditions: list[ConditionIn] | None = None
    enabled: bool | None = None
    note: str | None = None
    folder: str | None = None


class FolderCardIn(BaseModel):
    folder: str
    description: str = ""


class EvaluateIn(BaseModel):
    folder: str
    conditions: list[ConditionIn]


class PlanRowIn(BaseModel):
    area: str
    folder: str
    target_area: str
    target_folder: str
    confirmed: bool = True


class FolderIn(BaseModel):
    path: str


class FolderRename(BaseModel):
    old: str
    new: str


class ArchiveSwitch(BaseModel):
    archive_path: str


class FileIn(BaseModel):
    area: str
    folder: str = ""
    title: str
    date: str
    force: bool = False
    tags: list[str] = Field(default_factory=list)
    pdf: str | None = Field(default=None, max_length=120_000_000)   # base64, stamped in the browser
    text: str = Field(default="", max_length=50_000)                # the stamp's words, for the search


class TagsIn(BaseModel):
    tags: list[str]


class FelderIn(BaseModel):
    vorlage: str | None = Field(None, max_length=40)
    werte: dict[str, str | int | float | None] = Field(default_factory=dict, max_length=40)
    quelle: dict[str, str] = Field(default_factory=dict, max_length=40)   # hand | ki; missing = hand
    zusatz: dict[str, dict] | list[dict] | None = Field(None, max_length=40)    # free fields: name -> {typ}


class FelderConfirmIn(BaseModel):
    felder: list[str] | None = Field(None, max_length=40)    # none given: all


class TagChangeIn(BaseModel):
    ids: list[str] = Field(max_length=5000)
    add: list[str] = Field(default_factory=list)
    remove: list[str] = Field(default_factory=list)


class DismissIn(BaseModel):
    dismissed: bool = True


class FileAllIn(BaseModel):
    mode: str = "agree"


class PasswordChange(BaseModel):
    old: str
    new: str


class ApiKeyIn(BaseModel):
    name: str = Field(max_length=60)
    right: str = Field("write", pattern="^(read|write|app)$")


class DavKeyIn(BaseModel):
    name: str | None = Field(None, max_length=40)
    area: str | None = Field(None, max_length=40, description="area the uploads are meant for; '' = none")


class ApiKeyChange(BaseModel):
    name: str | None = Field(None, max_length=60)
    right: str | None = Field(None, pattern="^(read|write|app)$")


INBOX_SECONDS = 60


def said(exc: Exception) -> str:
    """The message for the page: a file system error without the server's paths in it."""
    if isinstance(exc, OSError):
        return exc.strerror or "file system error"
    return str(exc)


def _date_end(value: str) -> str:
    """The last day a "2026" or "2026-03" stands for (ISO dates compare as text)."""
    if len(value) == 4:
        return value + "-12-31"
    if len(value) == 7:
        return value + "-31"
    return value


def _worker(app: FastAPI, stop: threading.Event) -> None:
    """Scan archive and learning set, work through the text queue, watch the inboxes."""
    try:
        os.nice(5)  # text recognition must not slow down the UI
    except OSError:
        pass
    last_full = 0.0
    while not stop.is_set():
        config = app.state.system.load()       # changeable under Settings → System while running
        extractor = app.state.make_extractor()
        full = app.state.full_scan.is_set() or time.time() - last_full >= max(1, config.rescan_minutes) * 60
        try:
            if full:
                app.state.full_scan.clear()
                last_full = time.time()
                index: Index = app.state.index
                scanned = index.scan()
                log.info("scan: %s", scanned)
                if scanned.get("added") or scanned.get("updated") or scanned.get("removed"):
                    app.state.changes.notify("docs")       # changed outside: Finder, WebDAV, scanner
                done = index.extract_pending(extractor, stop=stop, workers=config.text_workers)
                if done:
                    log.info("texts extracted: %s, status %s", done, index.text_status())
                reference: Index | None = app.state.reference
                # an empty or missing learning-set folder (mount removed) must not wipe its index
                if reference is not None and reference.archive.is_dir() and any(reference.archive.iterdir()):
                    log.info("learning set: %s", reference.scan())
                    reference.extract_pending(extractor, stop=stop, workers=config.text_workers)
            inbox: InboxService = app.state.inbox
            try:
                fetched = app.state.mail.fetch()
                if fetched.get("mails"):
                    log.info("mail inbox: %s", fetched)
            except MailError as exc:
                log.warning("mail inbox: %s", exc)
            result = inbox.scan()
            if result.get("added"):
                log.info("inbox: %s", result)
            read = inbox.extract_pending(extractor, stop=stop)
            inbox.refresh()
            asked = inbox.auto_ai(app.state.ai)
            if asked:
                log.info("inbox: asked the AI for %s documents", asked)
            if result.get("added") or result.get("removed") or read or asked:
                app.state.changes.notify("inbox")
            try:
                app.state.steuer.ensure_years()
                checked = app.state.steuer.auto_ai(app.state.ai, [a["name"] for a in app.state.index.areas()])
                if checked:
                    log.info("steuer: the AI looked at %s documents", checked)
                    app.state.changes.notify("docs", "settings")
            except Exception as exc:  # noqa: BLE001 - limit reached, provider down …
                log.warning("steuer: %s", exc)
        except Exception:  # noqa: BLE001 - keep the loop alive
            log.exception("background work failed")
        if config.rescan_minutes <= 0:
            return
        # once a day: empty what has been in the trash longer than the set number of days
        today = time.strftime("%Y-%m-%d")
        if app.state.last_purge != today:
            app.state.last_purge = today
            try:
                days = app.state.storage.load().trash_days
                removed = purge_trash(app.state.index.archive, days)
                if removed:
                    log.info("trash: %d file(s) older than %d days deleted", removed, days)
            except Exception:  # noqa: BLE001
                log.exception("emptying the trash failed")
            try:
                removed = app.state.inbox.purge_done()
                if removed:
                    log.info("inbox: %d verified original(s) deleted from _importiert", removed)
            except Exception:  # noqa: BLE001
                log.exception("cleaning up _importiert failed")
        app.state.wake.wait(INBOX_SECONDS)
        app.state.wake.clear()


class UpdateSwitch(BaseModel):
    on: bool


def create_app(settings: Settings | None = None, background: bool = True) -> FastAPI:
    settings = settings or load_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        stop = threading.Event()
        if background:
            threading.Thread(target=_worker, args=(app, stop), daemon=True).start()
            threading.Thread(target=app.state.update_check.run, args=(stop,), daemon=True).start()
        yield
        stop.set()
        app.state.changes.closing.set()          # open event streams end
        app.state.wake.set()

    app = FastAPI(
        title="Ordnung!",
        version=__version__,
        description=("Folder-based document archive. Sign in with the browser, or send the API key from "
                     "*Settings → Connections* as `Authorization: Bearer <key>`. Guide: docs/api.md in the repository."),
        lifespan=lifespan,
        docs_url="/api/docs",
        redoc_url=None,
        openapi_url="/api/openapi.json",
    )
    app.state.settings = settings
    extra_roots = [r for r in os.environ.get("ORDNUNG_BROWSE_ROOTS", "").split(",") if r]
    app.state.storage = StorageService(settings.data / "storage.json", settings.archive, extra_roots)
    app.state.index = Index(settings.db_path, app.state.storage.archive())
    app.state.users = UserStore(settings.users_path)
    app.state.sessions = SessionStore(settings.data / "sessions.json")
    app.state.security = SecurityStore(settings.data / "security.json")
    app.state.users.min_password = lambda: app.state.security.load().min_password
    app.state.notify = Notifier(app.state.security)
    # which addresses count as home: Settings → Security, else ORDNUNG_INTERNAL_NETWORKS, else private ranges
    app.state.networks = Networks(app.state.security.load().internal_networks or settings.internal_networks)
    app.state.apikeys = ApiKeyStore(settings.data / "apikeys.json")
    if app.state.security.import_api_token(settings.api_token):
        log.info("API key taken over from ORDNUNG_API_TOKEN; manage it under Settings → Connections from now on")
    # the single key from before becomes a named one with the write right (same secret, so
    # scripts keep working); the settings file forgets the plain text once the hash is stored
    old = app.state.security.load().api_token
    if old and app.state.apikeys.take_over(old, "API"):
        app.state.security.set_api_token("")
        log.info("API key from before is now the named key \"API\" (Settings → Connections)")
    app.state.guard = LoginGuard()
    if app.state.security.import_oidc(settings.oidc):
        log.info("sign-in provider taken over from ORDNUNG_OIDC_*; manage it under Settings → Security from now on")

    def _provider() -> OidcSettings:
        c = app.state.security.load()
        if not c.oidc_enabled:
            return OidcSettings()
        return OidcSettings(issuer=c.oidc_issuer, client_id=c.oidc_client_id, client_secret=c.oidc_client_secret,
                            name=c.oidc_name or "Pocket ID", auto_create=c.oidc_auto_create)

    app.state.oidc = Oidc(_provider)
    app.state.system = SystemStore(settings.data / "system.json", SystemConfig(
        ocr=settings.ocr, ocr_lang=settings.ocr_lang, ocr_max_pages=settings.ocr_max_pages,
        rescan_minutes=settings.rescan_minutes, text_workers=settings.text_workers))
    app.state.wake = threading.Event()
    app.state.changes = Changes()
    app.state.update_check = UpdateCheck("ordnung", __version__, settings.data)
    app.state.ai = AIService(settings.data / "ai.json")
    app.state.rules = RuleService(settings.data / "rules.json", app.state.index)
    app.state.tags = TagStore(settings.data / "tags.json")
    app.state.replaced = SuccessorStore(settings.data / "replaced.json")
    app.state.felder = FelderStore(settings.data / "felder.json")
    app.state.steuer = SteuerService(SteuerStore(settings.data / "steuer.json"), app.state.index, app.state.tags)
    app.state.prefs = PrefsStore(settings.data / "prefs.json")
    # households: until they are set, the tax cases stand in for them
    app.state.haushalte = HaushaltStore(settings.data / "haushalte.json", fallback=lambda: [
        {"id": f.id, "name": f.name, "areas": list(f.areas)} for f in app.state.steuer.store.faelle()])
    app.state.signatures = SignatureStore(settings.data / "signatures")
    app.state.senders = SenderService(SenderBook(settings.data / "senders.json"), app.state.rules)
    app.state.importplan = ImportPlanner(settings.data / "import-plan.json", app.state.index)
    app.state.folders = FolderTemplate(settings.data / "folders.json", app.state.index)
    app.state.inbox = InboxService(settings.data / "inbox.db", app.state.storage, app.state.index,
                                   app.state.rules, app.state.folders, app.state.importplan,
                                   upload_dir=settings.data / "hochgeladen", mail_dir=settings.data / "mail")
    app.state.inbox.felder = app.state.felder     # the AI's field values go along when filing
    app.state.doppel = Doppel(app.state.index, settings.data / "doppel.json")
    app.state.inbox.doppel = app.state.doppel     # "looks like one already filed"
    app.state.mail = MailInbox(MailStore(settings.data / "mail.json"), app.state.users,
                               settings.data / "mail", SETTLE_SECONDS)
    app.state.dav = DavKeys(settings.data / "dav.json")
    app.state.last_purge = ""
    app.state.full_scan = threading.Event()
    app.state.full_scan.set()
    app.state.reference = None
    def make_extractor():
        """The text extractor with the current settings – a partial of a module function, so the
        process pool can pickle it (a closure cannot be sent to the worker processes)."""
        config = app.state.system.load()
        return functools.partial(extract, ocr=config.ocr, lang=config.ocr_lang, max_ocr_pages=config.ocr_max_pages)
    app.state.make_extractor = make_extractor
    reference_db = settings.data / "reference.db"

    def set_reference(path: str | None) -> None:
        """Use (or stop using) a learning set: rules, import plan and inbox see it."""
        ref = None
        if path:
            ref = app.state.reference if app.state.reference is not None else Index(reference_db, Path(path))
            ref.archive = Path(path)
        app.state.reference = ref
        app.state.rules.reference = ref
        app.state.inbox.reference = ref
        app.state.importplan.index = ref if ref is not None else app.state.index
        app.state.rules.invalidate()

    app.state.rules.mapping = app.state.importplan.mapping
    set_reference(app.state.storage.load().reference_path or None)

    def kick(full: bool = True) -> None:
        if full:
            app.state.full_scan.set()
        app.state.wake.set()
    if settings.starter and not app.state.rules.path.exists():
        # first start: the shipped folder structure and rules
        if not app.state.folders.path.exists():
            app.state.folders.include(STARTER_HOUSEHOLD)
        log.info("first start: %s standard rules installed", app.state.rules.install_starter())
    if app.state.users.bootstrap(settings.admin_user, settings.admin_password):
        log.info("created first administrator %r from the environment", settings.admin_user)

    def area_label(name: str) -> str:
        """Display name of an area: own label, else the matching account, else capitalised."""
        if not name:
            return ""
        custom = app.state.storage.load().area_labels.get(name)
        if custom:
            return custom
        account = app.state.users.get(name)
        if account and account.display_name and account.display_name != account.name:
            return account.display_name
        return name[:1].upper() + name[1:]

    def allowed_areas(user: User) -> list[str]:
        return [a["name"] for a in app.state.index.areas() if user.can_read(a["name"])]

    def pick_areas(user: User, wanted: str | None) -> list[str]:
        allowed = allowed_areas(user)
        if not wanted:
            return allowed
        chosen = set(wanted.split(","))
        return [a for a in allowed if a in chosen]

    # ----------------------------------------------------------- public

    @app.get("/api/version", tags=["system"])
    def version():
        return {"name": "Ordnung!", "version": __version__}

    @app.post("/api/login", tags=["auth"])
    def login(body: Login, request: Request, response: Response):
        name = body.username.strip().lower()
        external = is_external(request)
        ip = client_ip(request)
        guard: LoginGuard = app.state.guard

        def refuse(status: int, detail: str, count: bool = True):
            if count:
                failures, seconds = guard.fail(name, external)
                if seconds and failures % 5 == 0:
                    app.state.notify.send(
                        "notify_lockout", "lock.title", "lock.body", priority=4, tags="warning",
                        user=name, count=failures, ip=ip, minutes=max(1, seconds // 60),
                        where=app.state.notify.text("where.ext" if external else "where.int"))
            raise HTTPException(status_code=status, detail=detail)

        wait = guard.begin(name, external)
        if wait:
            raise HTTPException(status_code=429, detail="locked", headers={"Retry-After": str(wait)})
        try:
            account = app.state.users.authenticate(name, body.password)
            if not account:
                refuse(401, "invalid credentials")
            policy = app.state.security.load()
            if external and policy.require_2fa_external and not account.has_totp:
                refuse(403, "second factor required outside", count=False)
            mfa = False
            if account.has_totp and (external or policy.require_2fa_internal or body.code):
                if not body.code:
                    raise HTTPException(status_code=401, detail="code required")
                kind = app.state.users.second_factor(name, body.code)
                if not kind:
                    refuse(401, "invalid code")
                mfa = True
                if kind == "recovery":
                    left = app.state.users.get(name).public()["recovery_left"]
                    app.state.notify.send("notify_2fa_changes", "recovery.title", "recovery.body",
                                          priority=4, tags="key", user=name, left=left, ip=ip)
            guard.success(name, external)
            agent = request.headers.get("user-agent", "")
            token = app.state.sessions.create(name, ip=ip, agent=agent, external=external, mfa=mfa)
            response.set_cookie(
                cookie_name(request), token, max_age=SessionStore.max_age(external),
                httponly=True, samesite="lax", secure=is_https(request), path="/",
            )
            if external:
                app.state.notify.send("notify_external_login", "external.title", "external.body",
                                      user=name, ip=ip, agent=describe_agent(agent))
            return account.public()
        finally:
            guard.end(name, external)

    @app.get("/api/setup", tags=["auth"])
    def setup_state(request: Request):
        """Is this a fresh installation without any account? Then the first administrator is created here.
        `provider` names the sign-in provider (Pocket ID …) if one is set up, else it is null."""
        oidc: Oidc = app.state.oidc
        return {"needed": not app.state.users.all(), "home": not is_external(request),
                "provider": oidc.settings.name if oidc.enabled else None}

    def _callback_url(request: Request) -> str:
        scheme = "https" if is_https(request) else request.url.scheme
        host = request.headers.get("host", request.url.netloc)
        return f"{scheme}://{host}/api/oidc/callback"

    def _back(reason: str = "") -> RedirectResponse:
        return RedirectResponse("/" + (f"?oidc={reason}" if reason else ""), status_code=303)

    @app.get("/api/oidc/login", tags=["auth"], include_in_schema=False)
    def oidc_login(request: Request):
        """Off to the sign-in provider. If it does not answer, back to the own sign-in with a reason."""
        oidc: Oidc = app.state.oidc
        if not oidc.enabled:
            raise HTTPException(status_code=404, detail="no sign-in provider")
        try:
            return RedirectResponse(oidc.begin(_callback_url(request)), status_code=303)
        except OidcError as exc:
            log.warning("sign-in provider: %s", exc)
            return _back("unreachable")

    @app.get("/api/oidc/callback", tags=["auth"], include_in_schema=False)
    def oidc_callback(request: Request, code: str = "", state: str = "", error: str = ""):
        oidc: Oidc = app.state.oidc
        if not oidc.enabled:
            raise HTTPException(status_code=404, detail="no sign-in provider")
        if error or not code or not state:
            return _back("denied" if error == "access_denied" else "failed")
        try:
            claims = oidc.finish(state[:200], code[:2000])
        except OidcError as exc:
            log.warning("sign-in provider: %s", exc)
            return _back({"provider unreachable": "unreachable", "expired": "expired"}.get(str(exc), "failed"))
        username = str(claims.get("preferred_username") or "")
        display = str(claims.get("name") or claims.get("given_name") or username)
        account, how = app.state.users.from_provider(str(claims["sub"]), username, display,
                                                     create=oidc.settings.auto_create)
        if not account:
            log.info("sign-in provider: no account for %r", username)
            return _back("noaccount")
        if how != "known":
            log.info("sign-in provider: account %r %s", account.name, how)
        external = is_external(request)
        ip = client_ip(request)
        agent = request.headers.get("user-agent", "")
        # the provider asked for the passkey: that counts as the second factor
        token = app.state.sessions.create(account.name, ip=ip, agent=agent, external=external, mfa=True)
        response = _back()
        response.set_cookie(
            cookie_name(request), token, max_age=SessionStore.max_age(external),
            httponly=True, samesite="lax", secure=is_https(request), path="/",
        )
        if external:
            app.state.notify.send("notify_external_login", "external.title", "external.body",
                                  user=account.name, ip=ip, agent=describe_agent(agent))
        return response

    @app.post("/api/setup", tags=["auth"], status_code=201)
    def setup(body: SetupIn, request: Request, response: Response):
        """Create the first administrator – only while there is no account, and only from the home network."""
        if app.state.users.all():
            raise HTTPException(status_code=409, detail="already set up")
        if is_external(request):
            raise HTTPException(status_code=403, detail="first setup only from the home network")
        try:
            account = app.state.users.create(body.username, body.password, body.display_name,
                                             is_admin=True, only_if_empty=True)
        except UserError as exc:
            status = 409 if "already" in str(exc) else 400
            raise HTTPException(status_code=status, detail=str(exc)) from exc
        log.info("first administrator %r created on the setup page", account.name)
        ip = client_ip(request)
        token = app.state.sessions.create(account.name, ip=ip, agent=request.headers.get("user-agent", ""),
                                          external=False, mfa=False)
        response.set_cookie(
            cookie_name(request), token, max_age=SessionStore.max_age(False),
            httponly=True, samesite="lax", secure=is_https(request), path="/",
        )
        return account.public()

    @app.post("/api/logout", tags=["auth"])
    def logout(request: Request, response: Response):
        token = session_token(request)
        if token:
            app.state.sessions.revoke_token(token)
        response.delete_cookie(cookie_name(request), path="/", secure=is_https(request), httponly=True)
        return {"ok": True}

    # ------------------------------------------------------ authenticated

    @app.get("/api/me", tags=["auth"])
    def me(request: Request, user: User = Depends(current_user)):
        account = app.state.users.get(user.name)
        return {"name": user.name, "display_name": user.display_name,
                "totp": bool(account and account.has_totp),
                "min_password": app.state.security.load().min_password,
                "recovery_left": account.public()["recovery_left"] if account else 0,
                "external": is_external(request),
                "is_admin": user.is_admin, "areas": allowed_areas(user),
                "write_areas": [a for a in allowed_areas(user) if user.can_write(a)],
                "signature": app.state.signatures.get(user.name) is not None,
                "language": app.state.prefs.get(user.name)["language"],
                "accent": app.state.prefs.get(user.name)["accent"]}

    @app.get("/api/me/signature", tags=["editor"])
    def my_signature(user: User = Depends(current_user)):
        path = app.state.signatures.get(user.name)
        if not path:
            raise HTTPException(status_code=404, detail="no signature")
        return FileResponse(path, media_type="image/png", headers={"Cache-Control": "no-store"})

    @app.put("/api/me/signature", tags=["editor"])
    async def put_my_signature(request: Request, user: User = Depends(current_user)):
        data = await request.body()
        try:
            app.state.signatures.put(user.name, data)
        except EditorError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"ok": True}

    @app.delete("/api/me/signature", tags=["editor"])
    def delete_my_signature(user: User = Depends(current_user)):
        app.state.signatures.delete(user.name)
        return {"ok": True}

    @app.get("/api/me/prefs", tags=["auth"])
    def my_prefs(user: User = Depends(current_user)):
        return app.state.prefs.get(user.name)

    @app.put("/api/me/prefs", tags=["auth"])
    def put_my_prefs(body: TreePrefs, user: User = Depends(current_user)):
        if body.language is not None:
            try:
                app.state.prefs.set_language(user.name, body.language)
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc
        if body.accent is not None:
            try:
                app.state.prefs.set_accent(user.name, body.accent)
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc
        if body.tree_open is not None:
            app.state.prefs.set_tree_open(user.name, body.tree_open)
        if body.stamps is not None:
            try:
                app.state.prefs.set_stamps(user.name, body.stamps)
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc
        return app.state.prefs.get(user.name)

    def confirm(name: str, request: Request, check) -> bool:
        """Password or code asked again while signed in: the same brake as at the sign-in, so a
        stolen session cannot be used to try passwords or codes without end."""
        guard: LoginGuard = app.state.guard
        external = is_external(request)
        wait = guard.begin(name, external)
        if wait:
            raise HTTPException(status_code=429, detail="locked", headers={"Retry-After": str(wait)})
        try:
            if check():
                return True
            guard.fail(name, external)
            return False
        finally:
            guard.end(name, external)

    @app.post("/api/me/password", tags=["auth"])
    def change_own_password(body: PasswordChange, request: Request, user: User = Depends(current_user)):
        if not confirm(user.name, request, lambda: app.state.users.authenticate(user.name, body.old)):
            raise HTTPException(status_code=403, detail="wrong password")
        try:
            app.state.users.update(user.name, password=body.new)
        except UserError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        # whoever knew the old password is signed out everywhere else
        return {"ok": True, "signed_out": app.state.sessions.revoke(user.name, keep_token=session_token(request))}

    def _account_user(user: User):
        account = app.state.users.get(user.name)
        if not account:
            raise HTTPException(status_code=400, detail="only for personal accounts")
        return account

    @app.get("/api/me/sessions", tags=["auth"])
    def my_sessions(request: Request, user: User = Depends(current_user)):
        mine = app.state.sessions.get(session_token(request))
        return [{"id": s.id, "device": describe_agent(s.agent), "agent": s.agent, "ip": s.ip,
                 "created": s.created, "last_seen": s.last_seen, "expires": s.expires,
                 "external": s.external, "mfa": s.mfa, "current": bool(mine and mine.id == s.id)}
                for s in app.state.sessions.for_user(user.name)]

    @app.delete("/api/me/sessions/{session_id}", tags=["auth"])
    def end_session(session_id: str, user: User = Depends(current_user)):
        if not app.state.sessions.revoke(user.name, session_id=session_id):
            raise HTTPException(status_code=404, detail="unknown session")
        return {"ok": True}

    @app.post("/api/me/sessions/others", tags=["auth"])
    def end_other_sessions(request: Request, user: User = Depends(current_user)):
        return {"signed_out": app.state.sessions.revoke(user.name, keep_token=session_token(request))}

    @app.post("/api/me/totp/setup", tags=["auth"])
    def totp_setup(body: PasswordConfirm, request: Request, user: User = Depends(current_user)):
        account = _account_user(user)
        if not confirm(user.name, request, lambda: app.state.users.authenticate(user.name, body.password)):
            raise HTTPException(status_code=403, detail="wrong password")
        if account.has_totp:
            raise HTTPException(status_code=400, detail="second factor already on")
        secret = app.state.users.totp_begin(user.name)
        uri = otpauth_uri(secret, user.name)
        return {"secret": " ".join(secret[i:i + 4] for i in range(0, len(secret), 4)),
                "uri": uri, "qr": qr_data_uri(uri)}

    @app.post("/api/me/totp/enable", tags=["auth"])
    def totp_enable(body: CodeIn, request: Request, user: User = Depends(current_user)):
        _account_user(user)
        try:
            codes = app.state.users.totp_confirm(user.name, body.code)
        except UserError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        token = session_token(request)
        app.state.sessions.mark_mfa(token)
        # sessions from before the second factor existed must not stay valid
        app.state.sessions.revoke(user.name, keep_token=token)
        app.state.notify.send("notify_2fa_changes", "2fa.on.title", "2fa.on.body", tags="key", user=user.name)
        return {"recovery_codes": codes}

    @app.post("/api/me/totp/disable", tags=["auth"])
    def totp_disable(body: TotpOff, request: Request, user: User = Depends(current_user)):
        _account_user(user)
        if not confirm(user.name, request, lambda: app.state.users.authenticate(user.name, body.password)):
            raise HTTPException(status_code=403, detail="wrong password")
        if not confirm(user.name, request, lambda: app.state.users.second_factor(user.name, body.code)):
            raise HTTPException(status_code=400, detail="invalid code")
        app.state.users.totp_off(user.name)
        app.state.notify.send("notify_2fa_changes", "2fa.off.title", "2fa.off.body", priority=4,
                              tags="warning", user=user.name, by=user.name)
        return {"ok": True}

    @app.post("/api/me/totp/recovery", tags=["auth"])
    def totp_recovery(body: CodeIn, request: Request, user: User = Depends(current_user)):
        _account_user(user)
        if not confirm(user.name, request, lambda: app.state.users.second_factor(user.name, body.code) == "totp"):
            raise HTTPException(status_code=400, detail="invalid code")
        return {"recovery_codes": app.state.users.new_recovery(user.name)}

    @app.get("/api/security", tags=["security"])
    def get_security(request: Request, user: User = Depends(require_admin)):
        accounts = app.state.users.all()
        return {**app.state.security.load().public(), "api_keys": len(app.state.apikeys.all()),
                "without_2fa": [a.name for a in accounts if not a.has_totp],
                "networks_default": settings.internal_networks or ", ".join(DEFAULT_INTERNAL),
                "client_ip": client_ip(request), "oidc_callback": _callback_url(request),
                "oidc_linked": [a.name for a in accounts if a.oidc_sub]}

    @app.put("/api/security", tags=["security"])
    def put_security(body: SecurityChange, request: Request, user: User = Depends(require_admin)):
        changes = body.model_dump(exclude_unset=True)
        prefs = app.state.prefs.get(user.name) if user.name != "api" else {}
        if prefs.get("language") in ("de", "en"):
            changes["language"] = prefs["language"]
        if changes.get("require_2fa_external"):
            account = app.state.users.get(user.name)
            if account and not account.has_totp:
                raise HTTPException(status_code=400, detail="set up your own second factor first")
        if "internal_networks" in changes and changes["internal_networks"] is not None:
            try:
                spec = normalise_networks(changes["internal_networks"])
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc
            here = client_ip(request)
            # whoever saves from home must stay at home, or the next sign-in suddenly asks for a code
            if app.state.networks.is_internal(here) and not Networks(spec or settings.internal_networks).is_internal(here):
                raise HTTPException(status_code=400, detail=f"your own address {here} would no longer count as home")
        try:
            config = app.state.security.update(changes)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        app.state.networks = Networks(config.internal_networks or settings.internal_networks)
        app.state.oidc.forget()
        return get_security(request, user)

    @app.post("/api/security/oidc/test", tags=["security"])
    def test_oidc(user: User = Depends(require_admin)):
        """Ask the provider for its description with the saved address – does it answer, is it the right one?"""
        c = app.state.security.load()
        if not c.oidc_issuer:
            raise HTTPException(status_code=400, detail="no provider address")
        probe = Oidc(OidcSettings(issuer=c.oidc_issuer, client_id="-", client_secret="-"))
        try:
            meta = probe.metadata()
        except OidcError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        return {"ok": True, "issuer": meta["issuer"]}

    def _key_error(exc: KeyError_):
        return HTTPException(status_code=404 if "unknown" in str(exc) else 409 if "exists" in str(exc) else 400,
                             detail=str(exc))

    @app.get("/api/security/api-keys", tags=["security"])
    def list_api_keys(user: User = Depends(require_admin)):
        """All API keys with name, right and when they were made and last used – never the key itself."""
        return [k.public() for k in app.state.apikeys.all()]

    @app.post("/api/security/api-keys", tags=["security"], status_code=201)
    def new_api_key(body: ApiKeyIn, user: User = Depends(require_admin)):
        """A new key. ``token`` is in this answer only – it is stored as a hash and cannot be shown again."""
        try:
            key, token = app.state.apikeys.create(body.name, body.right)
        except KeyError_ as exc:
            raise _key_error(exc) from exc
        return {**key.public(), "token": token}

    @app.patch("/api/security/api-keys/{key_id}", tags=["security"])
    def change_api_key(key_id: str, body: ApiKeyChange, user: User = Depends(require_admin)):
        try:
            return app.state.apikeys.change(key_id, body.name, body.right).public()
        except KeyError_ as exc:
            raise _key_error(exc) from exc

    @app.post("/api/security/api-keys/{key_id}/renew", tags=["security"])
    def renew_api_key(key_id: str, user: User = Depends(require_admin)):
        """Same name and right, new secret; the old secret stops working at once."""
        try:
            key, token = app.state.apikeys.renew(key_id)
        except KeyError_ as exc:
            raise _key_error(exc) from exc
        return {**key.public(), "token": token}

    @app.delete("/api/security/api-keys/{key_id}", tags=["security"])
    def delete_api_key(key_id: str, user: User = Depends(require_admin)):
        try:
            app.state.apikeys.delete(key_id)
        except KeyError_ as exc:
            raise _key_error(exc) from exc
        return {"ok": True}

    @app.post("/api/security/test", tags=["security"])
    def test_security(user: User = Depends(require_admin)):
        error = app.state.notify.send("", "test.title", "test.body", wait=True, tags="white_check_mark")
        if error:
            raise HTTPException(status_code=400, detail=error)
        return {"ok": True}

    # ------------------------------------------------------------ mail inbox

    @app.get("/api/mail", tags=["mail"])
    def get_mail(user: User = Depends(require_admin)):
        senders = [{"name": a.name, "display_name": a.display_name, "emails": a.emails, "area": a.own_area()}
                   for a in app.state.users.all()]
        return {**app.state.mail.store.load().public(), "events": app.state.mail.store.events(),
                "senders": senders}

    @app.put("/api/mail", tags=["mail"])
    def put_mail(body: MailChange, user: User = Depends(require_admin)):
        try:
            app.state.mail.store.update(body.model_dump(exclude_unset=True))
        except (MailError, ValueError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        app.state.wake.set()
        return get_mail(user)

    @app.post("/api/mail/test", tags=["mail"])
    def test_mail(user: User = Depends(require_admin)):
        try:
            return app.state.mail.test()
        except MailError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/mail/fetch", tags=["mail"])
    def fetch_mail(user: User = Depends(require_admin)):
        try:
            result = app.state.mail.fetch(force=True)
        except MailError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        if result.get("files"):
            app.state.inbox.scan()
            kick(full=False)
        return result

    def inbox_counts(user: User) -> dict | None:
        """The numbers behind the inbox badge – for whoever may use the inbox."""
        if user.is_admin:
            return app.state.inbox.counts()
        try:
            return app.state.inbox.counts(inbox_scope(user))
        except HTTPException:
            return None

    @app.get("/api/status", tags=["system"])
    def status(user: User = Depends(current_user)):
        writable = path_status(str(app.state.index.archive))["writable"]
        return {**app.state.index.meta(), "readonly": not writable, "version": __version__,
                "ocr": app.state.system.load().ocr and tesseract_available(),
                "inbox": inbox_counts(user),
                "duplikate": app.state.doppel.count(allowed_areas(user)),
                "ai": app.state.ai.load().enabled,
                "reference": app.state.reference.meta() if app.state.reference is not None and user.is_admin else None}

    @app.get("/api/text-errors", tags=["system"])
    def text_errors(user: User = Depends(current_user)):
        """Documents whose text could not be read (password, damaged file …)."""
        return {"items": app.state.index.text_errors(allowed_areas(user))}

    @app.post("/api/text-errors/retry", tags=["system"])
    def text_errors_retry(user: User = Depends(require_admin)):
        n = app.state.index.retry_text_errors()
        kick()
        return {"retried": n}

    @app.get("/api/system/settings", tags=["system"])
    def get_system_settings(user: User = Depends(require_admin)):
        """Text recognition, rescan interval and worker count (defaults from the environment)."""
        return app.state.system.public()

    @app.put("/api/system/settings", tags=["system"])
    def put_system_settings(body: SystemChange, user: User = Depends(require_admin)):
        try:
            app.state.system.update(body.model_dump(exclude_unset=True))
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        kick(full=False)
        return app.state.system.public()

    @app.get("/api/update", tags=["system"])
    def get_update(user: User = Depends(current_user)):
        """Update check (version.worldgate.de): installed and newest version. Only admins see the details."""
        info = app.state.update_check.public()
        return info if user.is_admin else {"installed": info["installed"]}

    @app.put("/api/update", tags=["system"])
    def put_update(body: UpdateSwitch, user: User = Depends(require_admin)):
        if app.state.update_check.public()["locked"]:
            raise HTTPException(status_code=409, detail="switched off by VERSIONSPRUEFUNG=0")
        return app.state.update_check.set_enabled(body.on)

    @app.post("/api/update/check", tags=["system"])
    def check_update(user: User = Depends(require_admin)):
        if not app.state.update_check.enabled():
            raise HTTPException(status_code=409, detail="update check is switched off")
        return app.state.update_check.check()

    @app.post("/api/rescan", tags=["system"])
    def rescan(user: User = Depends(require_admin)):
        kick()
        return {"started": True}

    @app.get("/api/areas", tags=["archive"])
    def areas(user: User = Depends(current_user)):
        return [{**a, "label": area_label(a["name"])}
                for a in app.state.index.areas() if user.can_read(a["name"])]

    @app.post("/api/areas", tags=["archive"], status_code=201)
    def area_create(body: AreaIn, user: User = Depends(require_admin)):
        """A new area: a top folder in the archive that belongs to no account; members get rights per area."""
        name = body.name.strip().lower()
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,39}", name):
            raise HTTPException(status_code=400, detail="invalid area name")
        archive = app.state.index.archive
        if not path_status(str(archive))["writable"]:
            raise HTTPException(status_code=400, detail="archive is read-only")
        if any(a["name"].lower() == name for a in app.state.index.areas()):
            raise HTTPException(status_code=409, detail="area exists")
        (archive / name).mkdir()
        os.chmod(archive / name, 0o775)
        if body.label.strip():
            labels = {**app.state.storage.load().area_labels, name: body.label.strip()}
            app.state.storage.update(None, None, labels)
        return {"name": name, "label": area_label(name)}

    @app.delete("/api/areas/{name}", tags=["archive"])
    def area_delete(name: str, user: User = Depends(require_admin)):
        """Remove an area – only while it holds no documents (empty subfolders are fine)."""
        archive = app.state.index.archive
        if not any(a["name"] == name for a in app.state.index.areas()) or name.startswith((".", "_")) or "/" in name:
            raise HTTPException(status_code=404, detail="unknown area")
        if next((a for a in app.state.index.areas() if a["name"] == name), {}).get("count"):
            raise HTTPException(status_code=409, detail="area contains documents")
        target = archive / name
        if any(p.is_file() for p in target.rglob("*")):
            raise HTTPException(status_code=409, detail="area contains documents")
        shutil.rmtree(target)
        return {"ok": True}

    @app.get("/api/tree", tags=["archive"])
    def tree(areas: str | None = Query(None, description="comma-separated areas"),
             template: bool = Query(False, description="include empty template folders (admins)"),
             user: User = Depends(current_user)):
        # the shared folder template is shown to everyone, empty folders included
        extra = app.state.folders.template_only()
        return app.state.index.tree(pick_areas(user, areas), extra)

    @app.get("/api/documents", tags=["archive"])
    def documents(
        folder: str = "",
        recursive: bool = False,
        q: str = "",
        areas: str | None = Query(None, description="comma-separated areas"),
        tags: str | None = Query(None, description="comma-separated tags, all must be present"),
        alt: bool = Query(False, description="also search the Altablage"),
        limit: int = Query(500, ge=1, le=5000),
        offset: int = Query(0, ge=0),
        sort: str = Query("", pattern="^(|date|title|area|relevance)$",
                          description="relevance: best hits first for a search; else (and by default) date"),
        desc: bool = Query(True),
        date_from: str | None = Query(None, pattern=r"^\d{4}(-\d{2}(-\d{2})?)?$",
                                      description="only documents dated on or after this day (YYYY, YYYY-MM or YYYY-MM-DD)"),
        date_to: str | None = Query(None, pattern=r"^\d{4}(-\d{2}(-\d{2})?)?$",
                                    description="only documents dated on or before this day (YYYY, YYYY-MM or YYYY-MM-DD)"),
        user: User = Depends(current_user),
    ):
        store = app.state.tags
        # "#steuer2026" in the search, or tags=… from the tag list: documents carrying all of them
        wanted = [t for t in (tags or "").split(",") if t.strip()]
        words = []
        field_shas: set[str] | None = None
        field_names = app.state.felder.names() if ":" in q else set()
        for word in q.split():
            name, colon, value = word.partition(":")
            if colon and name.casefold() in field_names:
                # "vertragsnummer:123", "anbieter:telekom", "ende:2027": documents whose field says so
                hits = app.state.felder.shas_where(name.casefold(), value.replace("_", " "))
                field_shas = hits if field_shas is None else field_shas & hits
            elif word.startswith("#") and len(word) > 1:
                key = word[1:].casefold()
                match = next((x["name"] for x in store.counts() if x["name"].casefold().replace(" ", "") == key), None)
                wanted.append(match or word[1:])
            else:
                words.append(word)
        shas = store.shas_with_all(wanted) if wanted else None
        if field_shas is not None:
            shas = field_shas if shas is None else shas & field_shas
        # a Mappe gathers on purpose, so it shows its documents from the Altablage, too
        mappen = {m["name"].casefold() for m in store.mappen()} if wanted else set()
        alt = alt or any(w.casefold() in mappen for w in wanted)
        result = app.state.index.documents(
            pick_areas(user, areas), folder="" if (wanted or field_shas is not None) and not folder else folder,
            recursive=recursive or bool(wanted) or field_shas is not None or bool(words and not folder), query=" ".join(words), limit=limit, offset=offset, shas=shas,
            alt=alt, sort=sort, desc=desc, date_from=date_from or None,
            date_to=_date_end(date_to) if date_to else None,
        )
        tagmap = store.mapping()
        hidden = store.hidden_for(user.can_read)
        felder = app.state.felder.mapping()
        for item in result["items"]:
            item["tags"] = [t for t in tagmap.get(item["sha256"], []) if t.casefold() not in hidden]
            item["vorlage"] = (felder.get(item["sha256"]) or {}).get("vorlage")
        return result

    def _doc_or_404(doc_id: str, user: User) -> dict:
        doc = app.state.index.document(doc_id, allowed_areas(user))
        if not doc:
            raise HTTPException(status_code=404, detail="document not found")
        hidden = app.state.tags.hidden_for(user.can_read)
        doc["tags"] = [t for t in app.state.tags.of(doc["sha256"]) if t.casefold() not in hidden]
        doc["felder"] = app.state.felder.of(doc["sha256"])
        return doc

    # ------------------------------------------------------------- tags

    @app.get("/api/tags", tags=["tags"])
    def tag_list(areas: str | None = Query(None),
                 alt: bool = Query(False, description="also count documents in the Altablage"),
                 user: User = Depends(current_user)):
        """Tags with the number of visible documents carrying them.

        Documents in the Altablage count only with ``alt``, so tags that exist only
        there stay out of the sidebar until the Altablage is shown.
        """
        # Mappen have their own list in the sidebar, so they are not repeated as tags
        mappen = {m["name"].casefold() for m in app.state.tags.mappen()}
        return [t for t in app.state.tags.counts(app.state.index.shas(pick_areas(user, areas), alt=alt))
                if t["name"].casefold() not in mappen]

    @app.put("/api/documents/{doc_id}/tags", tags=["tags"])
    def document_tags(doc_id: str, body: TagsIn, user: User = Depends(current_user)):
        doc = _doc_or_404(doc_id, user)
        if not user.can_write(doc["area"]):
            raise HTTPException(status_code=403, detail="no write access")
        try:
            # labels of Mappen this user cannot see stay untouched
            hidden = app.state.tags.hidden_for(user.can_read)
            keep = [t for t in app.state.tags.of(doc["sha256"]) if t.casefold() in hidden]
            tags = app.state.tags.set(doc["sha256"], [*body.tags, *keep])
            return {"tags": [t for t in tags if t.casefold() not in hidden]}
        except TagError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/tags/change", tags=["tags"])
    def tags_change(body: TagChangeIn, user: User = Depends(current_user)):
        """Add and/or remove tags on many documents at once."""
        writable = [a for a in allowed_areas(user) if user.can_write(a)]
        shas = []
        for doc_id in body.ids:
            doc = app.state.index.document(doc_id, writable)
            if not doc:
                raise HTTPException(status_code=404, detail="document not found")
            shas.append(doc["sha256"])
        try:
            return {"changed": app.state.tags.change(shas, body.add, body.remove)}
        except TagError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc


    # ----------------------------------------------------------- fields

    def _felder_error(exc: Exception) -> HTTPException:
        return HTTPException(status_code=400, detail=str(exc))

    @app.get("/api/felder/vorlagen", tags=["felder"])
    def felder_templates(user: User = Depends(current_user)):
        """The templates (Vertrag, Kaufbeleg, Rechnung) with their fields, types and choices."""
        return {"vorlagen": felder_vorlagen(), "typen": ["text", "betrag", "datum", "zahl", "dauer"]}

    @app.get("/api/documents/{doc_id}/felder", tags=["felder"])
    def document_felder(doc_id: str, user: User = Depends(current_user)):
        doc = _doc_or_404(doc_id, user)
        return {**doc["felder"], "writable": user.can_write(doc["area"])}

    @app.put("/api/documents/{doc_id}/felder", tags=["felder"])
    def document_felder_set(doc_id: str, body: FelderIn, user: User = Depends(current_user)):
        """Replace a document's fields. Values are normalised ("12,99 €" → "12.99", "31.12.2026" →
        "2026-12-31"); ``quelle`` keeps an AI value marked as such, missing means typed by hand."""
        doc = _writable_doc(doc_id, user)
        try:
            return app.state.felder.set(doc["sha256"], body.vorlage, body.werte, body.quelle, body.zusatz)
        except FelderError as exc:
            raise _felder_error(exc) from exc

    @app.post("/api/documents/{doc_id}/felder/bestaetigen", tags=["felder"])
    def document_felder_confirm(doc_id: str, body: FelderConfirmIn | None = None, user: User = Depends(current_user)):
        """The AI's values (all, or the named ones) count as checked."""
        doc = _writable_doc(doc_id, user)
        return app.state.felder.confirm(doc["sha256"], body.felder if body else None)

    @app.post("/api/documents/{doc_id}/felder/ki", tags=["felder"])
    def document_felder_ai(doc_id: str, vorlage: str | None = Query(None, pattern="^(vertrag|kaufbeleg|rechnung)$"),
                           nur_vorschlag: bool = Query(False, description="only show the proposal, store nothing"),
                           user: User = Depends(current_user)):
        """Ask the AI for template and values; they are stored marked "ki", values typed by hand stay."""
        doc = _writable_doc(doc_id, user)
        if not app.state.ai.allowed_for(doc["area"]):
            raise HTTPException(status_code=409, detail="area excluded from AI")
        text = app.state.index.document_text(doc["sha256"])
        if not text.strip():
            raise HTTPException(status_code=409, detail="no text yet")
        task = ("Du liest ein Dokument aus einem Familienarchiv und schreibst heraus, was für spätere Fristen, "
                "Garantien und Verträge wichtig ist.\n\n" + AI_FIELDS_HINT +
                ("\n\nThis document should describe the contract or membership the folder is about (see Folder): "
                 "use the template vertrag and take what the text says about it. For a premium notice the premium is "
                 "betrag with its intervall. anbieter is the institution of that folder – not an office that merely "
                 "writes about it: an exemption from the Deutsche Rentenversicherung lying in the folder of a "
                 "professional pension fund (Versorgungswerk, e.g. Ärzteversorgung) is not a contract with the "
                 "Rentenversicherung. A compulsory membership (Versorgungswerk, statutory health insurance) has no "
                 "kuendigungsfrist, ende or verlaengerung: leave them out. If the text is not about that contract at "
                 "all, answer null." if vorlage == "vertrag" else "") +
                "\n\nAnswer with JSON only, no prose: {" + AI_FIELDS_FORMAT + "}")
        prompt = f"Title: {doc['title']}\nDate: {doc.get('date') or ''}\nFolder: {doc['folder']}\n\n--- Text ---\n{text[:12000]}"
        try:
            completion = app.state.ai.complete(task, prompt, max_tokens=1200, effort="low")
        except AIError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        except Exception as exc:  # noqa: BLE001 - provider down, wrong key …
            raise HTTPException(status_code=502, detail=str(exc)[:300]) from exc
        raw = completion.text
        start, end = raw.find("{"), raw.rfind("}")
        answer = None
        if 0 <= start < end:
            try:
                answer = json.loads(raw[start:end + 1])
            except ValueError:
                answer = None
        proposal = parse_felder((answer or {}).get("felder", answer) if isinstance(answer, dict) else None)
        if nur_vorschlag:
            return {"vorschlag": proposal, "found": bool(proposal and proposal["werte"]),
                    "model": completion.model, "cost": round(completion.cost, 5)}
        changed = app.state.felder.suggest(doc["sha256"], proposal)
        return {**app.state.felder.of(doc["sha256"]), "found": bool(proposal and proposal["werte"]),
                "changed": changed, "model": completion.model, "cost": round(completion.cost, 5)}

    @app.get("/api/documents/{doc_id}", tags=["archive"])
    def document(doc_id: str, user: User = Depends(current_user)):
        return _doc_or_404(doc_id, user)

    @app.get("/api/documents/{doc_id}/text", tags=["archive"], response_class=PlainTextResponse)
    def document_text(doc_id: str, user: User = Depends(current_user)):
        doc = _doc_or_404(doc_id, user)
        return app.state.index.document_text(doc["sha256"])

    @app.get("/api/documents/{doc_id}/file", tags=["archive"])
    def document_file(doc_id: str, download: bool = False, user: User = Depends(current_user)):
        doc = _doc_or_404(doc_id, user)
        root = app.state.index.archive.resolve()
        path = (root / doc["path"]).resolve()
        if root not in path.parents or not path.is_file():
            raise HTTPException(status_code=404, detail="file not found")
        return FileResponse(
            path,
            media_type=MEDIA_TYPES.get(doc["ext"], "application/octet-stream"),
            filename=doc["name"],
            content_disposition_type="attachment" if download else "inline",
        )

    def _writable_doc(doc_id: str, user: User) -> dict:
        doc = _doc_or_404(doc_id, user)
        if not user.can_write(doc["area"]):
            raise HTTPException(status_code=403, detail="no write access to this area")
        return doc

    def _rescan() -> None:
        # worker: read the text of new or restored files right away. Only once the scan here is through:
        # woken earlier, the worker finds the scan busy, looks for missing texts before the new file
        # is in the index, and the text arrives only with the next round.
        if app.state.index.scan().get("started"):
            kick()
        else:
            def later():
                time.sleep(3)
                app.state.index.scan()
                kick()
                app.state.changes.notify("docs")   # the page asked before this scan was done
            threading.Thread(target=later, daemon=True).start()

    @app.post("/api/documents/{doc_id}/move", tags=["archive"])
    def document_move(doc_id: str, body: MoveIn, user: User = Depends(current_user)):
        """Move a document into another folder, also into another area (needs write access to both)."""
        doc = _writable_doc(doc_id, user)
        if body.area and body.area != doc["area"]:
            if not any(a["name"] == body.area for a in app.state.index.areas()):
                raise HTTPException(status_code=400, detail="unknown area")
            if not user.can_write(body.area):
                raise HTTPException(status_code=403, detail="no write access to the target area")
        try:
            path = move_doc(app.state.index.archive, doc, body.folder, body.area)
        except (DocOpError, OSError) as exc:
            raise HTTPException(status_code=409 if "exists" in str(exc) else 400, detail=said(exc)) from exc
        _rescan()
        return {"path": path, "id": doc["id"]}

    @app.post("/api/documents/{doc_id}/trash", tags=["archive"])
    def document_trash(doc_id: str, user: User = Depends(current_user)):
        """Move a document to the trash (``.papierkorb`` in the archive). Never deletes for good."""
        doc = _writable_doc(doc_id, user)
        try:
            path = trash_doc(app.state.index.archive, doc)
        except (DocOpError, OSError) as exc:
            raise HTTPException(status_code=400, detail=said(exc)) from exc
        _rescan()
        return {"trash_path": path}

    @app.patch("/api/documents/{doc_id}", tags=["archive"])
    def document_meta(doc_id: str, body: DocMetaIn, user: User = Depends(current_user)):
        """Change title and date – they live in the file name, so this renames the file."""
        doc = _writable_doc(doc_id, user)
        try:
            path = rename_doc(app.state.index.archive, doc, body.title, body.date)
        except (DocOpError, OSError) as exc:
            raise HTTPException(status_code=409 if "exists" in str(exc) else 400, detail=said(exc)) from exc
        _rescan()
        return {"path": path, "id": doc["id"]}

    @app.post("/api/altablage", tags=["archive"])
    def altablage(body: AltIn, user: User = Depends(current_user)):
        """Move documents into the Altablage (``<area>/Altablage/<folder>``) or back to their old folder.

        Pick them by ``ids``, by ``folder`` (with subfolders) or by age (``older_than_years``).
        ``dry_run`` only tells how many documents from which folders would move.
        """
        if sum(bool(x) for x in (body.ids, body.folder, body.older_than_years)) != 1:
            raise HTTPException(status_code=400, detail="give ids, folder or older_than_years")
        index = app.state.index
        writable = [a for a in pick_areas(user, body.areas) if user.can_write(a)]
        many = 1_000_000
        if body.ids:
            docs = []
            for doc_id in body.ids:
                doc = index.document(doc_id, writable)
                if not doc:
                    raise HTTPException(status_code=404, detail="document not found")
                docs.append(doc)
        elif body.folder:
            folder = body.folder.strip("/")
            if body.restore and not is_alt(folder):
                folder = f"{ALT}/{folder}"
            if not body.restore and is_alt(folder):
                raise HTTPException(status_code=400, detail="already in the Altablage")
            docs = index.documents(writable, folder=folder, recursive=True, alt=True, limit=many)["items"]
        else:
            if body.restore:
                raise HTTPException(status_code=400, detail="restore by age is not supported")
            docs = index.documents(writable, recursive=True, before=cutoff(body.older_than_years),
                                   limit=many)["items"]
        docs = [d for d in docs if is_alt(d["folder"]) == body.restore]

        if body.dry_run:
            counts: dict[str, int] = {}
            for d in docs:
                counts[d["folder"]] = counts.get(d["folder"], 0) + 1
            return {"count": len(docs),
                    "folders": [{"folder": f, "count": n} for f, n in
                                sorted(counts.items(), key=lambda x: (-x[1], x[0].casefold()))]}

        archive = index.archive
        moved, failed, emptied = [], [], set()
        for d in docs:
            target = from_alt(d["folder"]) if body.restore else f"{ALT}/{d['folder']}".rstrip("/")
            try:
                move_doc(archive, d, target)
            except (DocOpError, OSError) as exc:
                failed.append({"id": d["id"], "title": d["title"], "error": said(exc)})
                continue
            moved.append(d["id"])
            emptied.add((archive / d["path"]).parent)
        prune_empty(archive, emptied)
        removed_template = False
        if moved:
            _rescan()
            if body.folder and not body.restore and not failed and user.is_admin:
                # the folder is done with: keep it out of the plan, too (it comes back with a restore)
                try:
                    app.state.folders.delete(body.folder.strip("/"))
                    removed_template = True
                except FolderError:
                    pass
        return {"moved": len(moved), "ids": moved, "failed": failed, "folder_removed": removed_template}

    # ----------------------------------------------------------- Doppel

    @app.get("/api/doppel", tags=["archive"])
    def doppel_pairs(user: User = Depends(current_user)):
        """Archive documents that are likely the same paper (scanned twice), within one area."""
        return {"pairs": app.state.doppel.pairs(allowed_areas(user))}

    @app.post("/api/doppel/kein-doppel", tags=["archive"])
    def doppel_dismiss(body: KeinDoppelIn, user: User = Depends(current_user)):
        with app.state.index.connect() as con:
            def writable(sha: str) -> bool:       # the same file may lie in several areas: one of them will do
                return any(user.can_write(r[0]) for r in con.execute("SELECT area FROM files WHERE sha256=?", (sha,)))
            ok = writable(body.a) and writable(body.b)
        if not ok:
            raise HTTPException(status_code=404, detail="unknown document")
        app.state.doppel.dismiss(body.a, body.b)
        return {"ok": True}

    @app.get("/api/trash", tags=["archive"])
    def trash_items(user: User = Depends(current_user)):
        return {"items": trash_list(app.state.index.archive, user.can_read),
                "days": app.state.storage.load().trash_days}

    # ----------------------------------------------------------- Mappen

    def _tag_error(exc: TagError):
        return HTTPException(status_code=409 if "exists" in str(exc) else 400, detail=str(exc))

    def _visible_mappe(name: str, user: User, write: bool = False) -> dict:
        m = app.state.tags.mappe(name)
        if not m or not user.can_read(m["area"]):
            raise HTTPException(status_code=404, detail="unknown mappe")
        if write and not user.can_write(m["area"]):
            raise HTTPException(status_code=403, detail="no write access to this area")
        return m

    def _mappe_area(area: str, user: User) -> str:
        area = (area or "").strip()
        known = {a["name"] for a in app.state.index.areas() if a["name"]} | app.state.inbox.area_names()
        if area not in known:
            raise HTTPException(status_code=400, detail="unknown area")
        if not user.can_write(area):
            raise HTTPException(status_code=403, detail="no write access to this area")
        return area

    @app.get("/api/mappen", tags=["tags"])
    def mappen_list(areas: str | None = Query(None), user: User = Depends(current_user)):
        """Collections ("Steuererklärung 2026") the user may see, with visible document counts."""
        shown = pick_areas(user, areas)
        counts = {t["name"].casefold(): t["count"] for t in
                  app.state.tags.counts(app.state.index.shas(shown))}
        return [{**m, "count": counts.get(m["name"].casefold(), 0), "writable": user.can_write(m["area"])}
                for m in sorted(app.state.tags.mappen(), key=lambda m: m["name"].casefold())
                if user.can_read(m["area"]) and (not areas or m["area"] in shown)]

    @app.post("/api/mappen", tags=["tags"], status_code=201)
    def mappen_add(body: MappeIn, user: User = Depends(current_user)):
        area = _mappe_area(body.area, user)
        try:
            return {"name": app.state.tags.add_mappe(body.name, area), "area": area}
        except TagError as exc:
            raise _tag_error(exc) from exc

    @app.patch("/api/mappen", tags=["tags"])
    def mappen_change(body: MappeChange, user: User = Depends(current_user)):
        """Rename a Mappe and/or give it to another area."""
        m = _visible_mappe(body.old, user, write=True)
        changed = 0
        if body.area is not None and body.area != m["area"]:
            app.state.tags.set_mappe_area(m["name"], _mappe_area(body.area, user))
        if body.new and body.new.strip() != m["name"]:
            try:
                changed = app.state.tags.rename_tag(m["name"], body.new)
            except TagError as exc:
                raise _tag_error(exc) from exc
        return {"changed": changed}

    @app.delete("/api/mappen", tags=["tags"])
    def mappen_delete(name: str, user: User = Depends(current_user)):
        """Dissolve a Mappe. No document is touched, they only lose the label."""
        m = _visible_mappe(name, user, write=True)
        return {"changed": app.state.tags.remove_mappe(m["name"])}

    # ----------------------------------------------------------- Steuer

    def _steuer_error(exc: Exception):
        return HTTPException(status_code=400, detail=str(exc))

    def _steuer_fall(fid: str, user: User, write: bool = False):
        fall = next((f for f in app.state.steuer.store.faelle() if f.id == fid), None)
        if not fall or not user.can_read(fall.area):
            raise HTTPException(status_code=404, detail="unknown case")
        if write and not user.can_write(fall.area):
            raise HTTPException(status_code=403, detail="no write access to this area")
        return fall

    # ---------------------------------------------------------------- fristen & verträge

    def _household_docs(user: User) -> tuple[list[dict], list[dict]]:
        readable = allowed_areas(user)
        labels = {a: area_label(a) for a in readable}
        gruppen = fristen_mod.groups(app.state.haushalte.load(), readable, labels)
        docs = app.state.index.documents(readable, recursive=True, limit=100000,
                                         shas=set(app.state.felder.mapping()), alt=False)["items"]
        tagmap = app.state.tags.mapping()
        for d in docs:
            d["tags"] = tagmap.get(d["sha256"], [])
        return gruppen, docs

    @app.get("/api/haushalte", tags=["fristen"])
    def haushalte_get(user: User = Depends(current_user)):
        """The households as configured (administrators) and as this person sees them."""
        readable = allowed_areas(user)
        out = {"gruppen": fristen_mod.groups(app.state.haushalte.load(), readable,
                                             {a: area_label(a) for a in readable})}
        if user.is_admin:
            out["haushalte"] = app.state.haushalte.load()
            out["bereiche"] = [{"name": a, "label": area_label(a)} for a in readable]
        return out

    @app.put("/api/haushalte", tags=["fristen"])
    def haushalte_put(body: HaushalteIn, user: User = Depends(require_admin)):
        known = {a["name"] for a in app.state.index.areas() if a["name"]}
        try:
            saved = app.state.haushalte.save([h.model_dump() for h in body.haushalte], known)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        app.state.changes.notify("settings")
        return {"haushalte": saved}

    @app.get("/api/fristen", tags=["fristen"])
    def fristen_list(tage: int = Query(180, ge=7, le=1100), user: User = Depends(current_user)):
        """Deadlines from the fields – cancel by, contract end, unpaid bills, warranty – per household."""
        gruppen, docs = _household_docs(user)
        felder = app.state.felder.mapping()
        today = _date.today()
        for g in gruppen:
            mine = [d for d in docs if d["area"] in g["areas"]]
            g["fristen"] = fristen_mod.deadlines(mine, felder, today, days=tage)
        return {"heute": today.isoformat(), "tage": tage, "gruppen": gruppen, "bereiche": _labels(user)}

    @app.get("/api/vertraege", tags=["fristen"])
    def vertraege_list(nur: str = Query("", pattern="^(|versicherungen|kommunikation|energie)$"),
                       user: User = Depends(current_user)):
        """Contracts per household with the yearly sum. ``nur`` keeps one kind – insurances, Kommunikation
        (Telefon, Internet) or Energie & Wasser – and adds that kind's folders without data."""
        art = {"versicherungen": "versicherung"}.get(nur, nur)
        gruppen, docs = _household_docs(user)
        felder = app.state.felder.mapping()
        today = _date.today()
        pairs = app.state.index.folder_pairs(allowed_areas(user)) if nur else []
        skip = _no_contract()
        hidden = [{"area": a, "folder": f} for a, f in sorted(skip) if user.can_read(a)]
        pairs = [p for p in pairs if p not in skip]
        for g in gruppen:
            rows = fristen_mod.contracts([d for d in docs if d["area"] in g["areas"]], felder, today)
            if nur:
                rows = [r for r in rows if r["art"] == art]
            for r in rows:
                r["writable"] = user.can_write(r["area"])
            g["vertraege"] = rows
            total = sum((Decimal(r["jahresbetrag"]) for r in rows if r["jahresbetrag"]), Decimal("0"))
            g["summe_jahr"] = str(total.quantize(Decimal("0.01")))
            g["ohne_betrag"] = sum(1 for r in rows if not r["jahresbetrag"])
            g["luecken"] = ([dict(x, writable=user.can_write(x["area"]))
                             for x in fristen_mod.gaps([p for p in pairs if p[0] in g["areas"]], rows, art)] if nur else [])
        return {"heute": today.isoformat(), "gruppen": gruppen, "kein_vertrag": hidden if nur else [],
                "bereiche": _labels(user)}

    def _labels(user: User) -> dict[str, str]:
        return {a: area_label(a) for a in allowed_areas(user)}

    def _no_contract() -> set[tuple[str, str]]:
        try:
            raw = json.loads((settings.data / "vertraege.json").read_text(encoding="utf-8"))
            return {(x["area"], x["folder"]) for x in raw.get("kein_vertrag", [])}
        except (OSError, ValueError, KeyError, TypeError):
            return set()

    @app.post("/api/vertraege/ordner", tags=["fristen"])
    def vertraege_ordner(body: VertragOrdnerIn, user: User = Depends(current_user)):
        """An insurance folder that holds no contract to keep track of (statutory, statements only) – or again one."""
        if not user.can_write(body.area):
            raise HTTPException(status_code=403, detail="no write access to this area")
        folder = body.folder.strip("/")
        skip = _no_contract()
        if body.kein_vertrag:
            skip.add((body.area, folder))
        else:
            skip.discard((body.area, folder))
        path = settings.data / "vertraege.json"
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"kein_vertrag": [{"area": a, "folder": f} for a, f in sorted(skip)]},
                                  indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, path)
        app.state.changes.notify("settings")
        return {"ok": True}

    @app.get("/api/steuer", tags=["steuer"])
    def steuer_overview(user: User = Depends(current_user)):
        """Tax cases with their years: open ones with documents per Bereich and open proposals."""
        return app.state.steuer.overview(user.can_read, user.can_write, allowed_areas(user))

    @app.put("/api/steuer", tags=["steuer"])
    def steuer_setup(body: SteuerSetupIn, user: User = Depends(require_admin)):
        """Tax cases ("Max & Lena": areas gemeinsam + oliver) and whether the AI helps."""
        known = {a["name"] for a in app.state.index.areas() if a["name"]} | app.state.inbox.area_names()
        try:
            app.state.steuer.set_faelle([f.model_dump() for f in body.faelle], body.ki, known)
        except (SteuerError, TagError) as exc:
            raise _steuer_error(exc) from exc
        return steuer_overview(user)

    @app.get("/api/steuer/vorschlaege", tags=["steuer"])
    def steuer_candidates(fall: str, jahr: int, user: User = Depends(current_user)):
        """Documents proposed for this case and year, not decided yet – and the ones said no to."""
        _steuer_fall(fall, user)
        try:
            items = app.state.steuer.candidates(fall, jahr, allowed_areas(user))
            declined = app.state.steuer.declined(fall, jahr, allowed_areas(user))
        except SteuerError as exc:
            raise _steuer_error(exc) from exc
        return {"items": items, "abgelehnt": declined}

    @app.get("/api/steuer/dokumente", tags=["steuer"])
    def steuer_members(fall: str, jahr: int, user: User = Depends(current_user)):
        """Documents in the year's Mappe, sorted by Bereich."""
        _steuer_fall(fall, user)
        try:
            return {"items": app.state.steuer.members(fall, jahr, allowed_areas(user))}
        except SteuerError as exc:
            raise _steuer_error(exc) from exc

    @app.post("/api/steuer/entscheiden", tags=["steuer"])
    def steuer_decide(body: SteuerDecideIn, user: User = Depends(current_user)):
        """Yes or no for proposed documents (or forget the decision with ``offen``)."""
        _steuer_fall(body.fall, user, write=True)
        if body.to_fall:
            _steuer_fall(body.to_fall, user, write=True)
        shas = []
        for doc_id in body.ids:
            doc = app.state.index.document(doc_id, allowed_areas(user))
            if not doc:
                raise HTTPException(status_code=404, detail="document not found")
            shas.append(doc["sha256"])
        try:
            if body.status == "offen":
                return {"changed": app.state.steuer.undo(shas)}
            return {"changed": app.state.steuer.decide(body.fall, body.jahr, shas, body.status,
                                                         body.bereich, body.to_fall)}
        except (SteuerError, TagError) as exc:
            raise _steuer_error(exc) from exc

    @app.post("/api/steuer/bereich", tags=["steuer"])
    def steuer_bereich(body: SteuerBereichIn, user: User = Depends(current_user)):
        """Move a document to another Bereich of its tax Mappe."""
        doc = _doc_or_404(body.id, user)
        if not user.can_write(doc["area"]):
            raise HTTPException(status_code=403, detail="no write access")
        try:
            app.state.steuer.set_bereich(doc["sha256"], body.bereich)
        except SteuerError as exc:
            raise _steuer_error(exc) from exc
        return {"ok": True}

    @app.post("/api/steuer/ki", tags=["steuer"])
    def steuer_ai(body: SteuerYearIn, user: User = Depends(current_user)):
        """Ask the AI about one batch of documents the rules did not propose."""
        _steuer_fall(body.fall, user, write=True)
        try:
            return app.state.steuer.ask_ai(app.state.ai, body.fall, body.jahr, allowed_areas(user))
        except SteuerError as exc:
            raise _steuer_error(exc) from exc
        except AIError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        except Exception as exc:  # noqa: BLE001 - provider down, wrong key …
            raise HTTPException(status_code=502, detail=str(exc)[:300]) from exc

    @app.post("/api/steuer/abschliessen", tags=["steuer"])
    def steuer_close(body: SteuerYearIn, user: User = Depends(current_user)):
        """Tax return done: the Mappe disappears; it can be brought back."""
        _steuer_fall(body.fall, user, write=True)
        try:
            return {"docs": app.state.steuer.close(body.fall, body.jahr)}
        except (SteuerError, TagError) as exc:
            raise _steuer_error(exc) from exc

    @app.post("/api/steuer/jahr", tags=["steuer"])
    def steuer_add_year(body: SteuerYearIn, user: User = Depends(current_user)):
        """Open another year for a case (next year early, or an earlier return); harmless if it is open."""
        _steuer_fall(body.fall, user, write=True)
        try:
            return {"mappe": app.state.steuer.add_year(body.fall, body.jahr)}
        except (SteuerError, TagError) as exc:
            raise _steuer_error(exc) from exc

    @app.post("/api/steuer/zurueckholen", tags=["steuer"])
    def steuer_reopen(body: SteuerYearIn, user: User = Depends(current_user)):
        _steuer_fall(body.fall, user, write=True)
        try:
            return {"docs": app.state.steuer.reopen(body.fall, body.jahr)}
        except (SteuerError, TagError) as exc:
            raise _steuer_error(exc) from exc

    @app.get("/api/steuer/download", tags=["steuer"])
    def steuer_download(fall: str, jahr: int, format: str = Query("zip", pattern="^(zip|pdf)$"),
                        user: User = Depends(current_user)):
        """The year's documents sorted by Bereich: ZIP with one folder per Bereich, or one PDF."""
        from .mappen import bundle_pdf, bundle_zip
        from .steuer import BEREICH_IDS, LABELS

        f = _steuer_fall(fall, user)
        try:
            docs = app.state.steuer.members(fall, jahr, allowed_areas(user))
        except SteuerError as exc:
            raise _steuer_error(exc) from exc
        if not docs:
            raise HTTPException(status_code=404, detail="mappe is empty")
        prefix = {b: f"{i + 1:02d} {LABELS[b].replace('&', 'und')}" for i, b in enumerate(BEREICH_IDS)}
        try:
            data = (bundle_pdf(app.state.index.archive, docs) if format == "pdf" else
                    bundle_zip(app.state.index.archive, docs, folder_of=lambda d: prefix.get(d["bereich"], "")))
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        from urllib.parse import quote
        safe = "".join(c if c.isalnum() or c in " -_." else "_" for c in f"Steuer {jahr} {f.name}").strip()
        media = "application/pdf" if format == "pdf" else "application/zip"
        return Response(data, media_type=media, headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{quote(safe + '.' + format)}"})

    @app.get("/api/mappen/download", tags=["tags"])
    def mappen_download(name: str, format: str = Query("zip", pattern="^(zip|pdf)$"),
                        user: User = Depends(current_user)):
        """All documents of a Mappe as ZIP, or as one PDF (sorted by date)."""
        from .mappen import bundle_pdf, bundle_zip

        _visible_mappe(name, user)
        shas = app.state.tags.shas_with_all([name])
        docs = [d for d in app.state.index.documents(allowed_areas(user), recursive=True, limit=5000,
                                                     shas=shas, alt=True)["items"]]
        if not docs:
            raise HTTPException(status_code=404, detail="mappe is empty")
        seen, unique = set(), []
        for d in sorted(docs, key=lambda d: (d["date"] or "", d["title"].casefold())):
            if d["sha256"] not in seen:
                seen.add(d["sha256"])
                unique.append(d)
        root = app.state.index.archive
        safe = "".join(c if c.isalnum() or c in " -_." else "_" for c in name).strip() or "Mappe"
        try:
            data = bundle_pdf(root, unique) if format == "pdf" else bundle_zip(root, unique)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        media = "application/pdf" if format == "pdf" else "application/zip"
        from urllib.parse import quote
        return Response(data, media_type=media, headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{quote(safe + '.' + format)}"})

    @app.get("/api/mappen/aufstellung", tags=["tags"])
    def mappen_aufstellung(name: str, format: str = Query("json", pattern="^(json|csv)$"),
                           user: User = Depends(current_user)):
        """A Mappe as a table: one row per document with its fields, sums of the amounts; or as CSV."""
        from urllib.parse import quote

        from .aufstellung import build, to_csv

        m = _visible_mappe(name, user)
        shas = app.state.tags.shas_with_all([m["name"]])
        docs = app.state.index.documents(allowed_areas(user), recursive=True, limit=5000, shas=shas,
                                         alt=True)["items"] if shas else []
        table = build(m, docs, app.state.felder.mapping(), app.state.tags.mapping())
        if format == "json":
            return {**table, "writable": user.can_write(m["area"])}
        safe = "".join(c if c.isalnum() or c in " -_." else "_" for c in m["name"]).strip() or "Mappe"
        return Response(to_csv(table), media_type="text/csv; charset=utf-8", headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{quote(safe + '.csv')}"})

    @app.get("/api/trash/file", tags=["archive"])
    def trash_get_file(path: str, user: User = Depends(current_user)):
        try:
            full = trash_file(app.state.index.archive, path, user.can_read)
        except DocOpError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        ext = full.suffix.lstrip(".").lower()
        return FileResponse(full, media_type=MEDIA_TYPES.get(ext, "application/octet-stream"),
                            filename=full.name, content_disposition_type="inline")

    @app.post("/api/trash/restore", tags=["archive"])
    def trash_restore(body: RestoreIn, user: User = Depends(current_user)):
        try:
            path = restore_doc(app.state.index.archive, body.trash_path,
                               user.can_write)  # the area may have vanished with its last document
        except (DocOpError, OSError) as exc:
            raise HTTPException(status_code=409 if "exists" in str(exc) else 400, detail=said(exc)) from exc
        _rescan()
        return {"path": path}

    @app.post("/api/documents/{doc_id}/edited", tags=["editor"], status_code=201)
    def document_edited(doc_id: str, body: EditedIn, user: User = Depends(current_user)):
        """Store a PDF edited in the browser in the folder of the original.

        ``replace``: the original goes to the trash (undo via ``/api/trash/restore`` with the
        returned ``trash_path``). Otherwise both stay, i.e. the edit is saved as a copy."""
        doc = _writable_doc(doc_id, user)
        if doc["ext"] != "pdf":
            raise HTTPException(status_code=400, detail="only PDFs can be edited")
        try:
            data = base64.b64decode(body.pdf, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise HTTPException(status_code=400, detail="invalid data") from exc
        try:
            add = [clean_tag(t) for t in body.add_tags]
        except TagError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        try:
            result = save_beside(app.state.index, app.state.inbox, doc, data, body.title, body.date, body.text,
                                 replace=body.replace, fresh_text=body.fresh_text)
        except (EditorError, OSError) as exc:
            raise HTTPException(status_code=409 if "already" in str(exc) or "exists" in str(exc) else 400,
                                detail=said(exc)) from exc
        tags = [*((doc.get("tags") or []) if body.keep_tags else []), *[t for t in add if t]]
        if tags:
            app.state.tags.change([result["sha256"]], tags, [])
        if body.replace or body.keep_tags:
            app.state.felder.carry(doc["sha256"], result["sha256"])   # the fields belong to the content
        if body.replace:
            app.state.replaced.note(doc["sha256"], result["sha256"])
        _rescan()
        result["id"] = result["sha256"][:12]
        return result

    @app.get("/api/documents/{doc_id}/successor", tags=["editor"])
    def document_successor(doc_id: str, user: User = Depends(current_user)):
        """The document that replaced this one when it was edited or stamped with "replace".

        For programs that kept the old id: it answers with the current document, also after
        several edits in a row. 404 if the id never was replaced or its successor is gone."""
        sha = app.state.replaced.of(doc_id) if re.fullmatch(r"[0-9a-fA-F]{6,64}", doc_id) else None
        if not sha:
            raise HTTPException(status_code=404, detail="document not found")
        return _doc_or_404(sha, user)

    # ------------------------------------------------------------ admin

    @app.get("/api/users", tags=["users"])
    def list_users(user: User = Depends(require_admin)):
        return [u.public() for u in app.state.users.all()]

    @app.post("/api/users", tags=["users"], status_code=201)
    def create_user(body: NewUser, user: User = Depends(require_admin)):
        try:
            return app.state.users.create(**body.model_dump()).public()
        except UserError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.patch("/api/users/{name}", tags=["users"])
    def update_user(name: str, body: UserChange, user: User = Depends(require_admin)):
        if name == user.name and body.is_admin is False:
            raise HTTPException(status_code=400, detail="cannot remove your own admin role")
        changes = body.model_dump(exclude_unset=True)
        reset_totp = changes.pop("reset_totp", False)
        sign_out = changes.pop("sign_out", False)
        try:
            account = app.state.users.update(name, **changes)
            if reset_totp and account.has_totp:
                app.state.users.totp_off(name)
                app.state.notify.send("notify_2fa_changes", "2fa.off.title", "2fa.off.body", priority=4,
                                      tags="warning", user=name, by=user.name)
        except UserError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        if (sign_out or changes.get("password") or reset_totp) and name != user.name:
            app.state.sessions.revoke(name)
        return app.state.users.get(name).public()

    @app.delete("/api/users/{name}", tags=["users"])
    def delete_user(name: str, user: User = Depends(require_admin)):
        if name == user.name:
            raise HTTPException(status_code=400, detail="cannot delete yourself")
        try:
            app.state.users.delete(name)
        except UserError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        app.state.prefs.forget(name)
        app.state.sessions.revoke(name)
        return {"ok": True}

    @app.get("/api/storage", tags=["storage"])
    def get_storage(user: User = Depends(require_admin)):
        return app.state.storage.public()

    @app.put("/api/storage", tags=["storage"])
    def put_storage(body: StorageChange, user: User = Depends(require_admin)):
        try:
            config = app.state.storage.update(
                body.archive_path,
                [i.model_dump() for i in body.inboxes] if body.inboxes is not None else None,
                body.area_labels,
                body.reference_path,
                body.trash_days,
            )
        except StorageError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        new_archive = Path(config.archive_path)
        if new_archive != app.state.index.archive:
            log.info("archive folder changed to %s, rescanning", new_archive)
            app.state.index.archive = new_archive
        current_ref = str(app.state.reference.archive) if app.state.reference is not None else ""
        if (config.reference_path or "") != current_ref:
            set_reference(config.reference_path or None)
        kick()
        return app.state.storage.public()

    @app.post("/api/storage/switch", tags=["storage"])
    def switch_archive(body: ArchiveSwitch, user: User = Depends(require_admin)):
        """Start a fresh archive; the current one becomes the learning set.

        The index of the current archive is kept as the learning set's index (no
        second text recognition), rules and folder cards move to the folder names
        of the import plan, and the plan's target folders become template folders.
        Nothing is copied or moved on disk.
        """
        index: Index = app.state.index
        old = index.archive
        new = Path(os.path.normpath(body.archive_path.strip() or "/"))
        if not body.archive_path.strip().startswith("/") or new == old:
            raise HTTPException(status_code=400, detail="choose a different absolute folder")
        if not path_status(str(new))["writable"]:
            raise HTTPException(status_code=400, detail="new archive folder must be writable")
        if str(new).startswith(str(old) + "/") or str(old).startswith(str(new) + "/"):
            raise HTTPException(status_code=400, detail="old and new archive must not overlap")
        if not index._scan_lock.acquire(timeout=600):
            raise HTTPException(status_code=409, detail="scan running, please try again")
        try:
            folder_map = app.state.importplan.folder_mapping()
            targets = {f for _a, f in app.state.importplan.mapping().values() if f}
            for suffix in ("", "-wal", "-shm"):
                Path(str(reference_db) + suffix).unlink(missing_ok=True)
            src, dst = sqlite3.connect(index.db_path), sqlite3.connect(reference_db)
            try:
                src.backup(dst)
            finally:
                src.close()
                dst.close()
            try:
                app.state.storage.update(str(new), None, None, reference_path=str(old))
            except StorageError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc
            app.state.reference = None
            set_reference(str(old))
            remapped = app.state.rules.remap(folder_map)
            added = app.state.folders.include(sorted(targets))
            index.archive = new
        finally:
            index._scan_lock.release()
        index.scan()
        app.state.rules.invalidate()
        kick()
        log.info("archive switched to %s, learning set %s", new, old)
        return {"archive_path": str(new), "reference_path": str(old), "rules_remapped": remapped,
                "folders_added": added}

    @app.get("/api/fs/roots", tags=["storage"])
    def fs_roots(user: User = Depends(require_admin)):
        return [{"path": r, "status": path_status(r)} for r in app.state.storage.roots()]

    @app.get("/api/fs/list", tags=["storage"])
    def fs_list(path: str, user: User = Depends(require_admin)):
        try:
            return app.state.storage.list_dir(path)
        except StorageError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    # ------------------------------------------------------------ rules

    def _rule_error(exc: RuleError):
        return HTTPException(status_code=400, detail=said(exc))

    @app.get("/api/rules", tags=["rules"])
    def rules_overview(user: User = Depends(require_admin)):
        return app.state.rules.overview()

    @app.get("/api/rules/folder", tags=["rules"])
    def rules_folder(path: str = "", user: User = Depends(require_admin)):
        view = app.state.rules.folder_view(path)
        names = app.state.senders.book.name
        for r in view["rules"]:
            r["plain"] = r.get("label") or describe(r["conditions"], names)
        return view

    @app.put("/api/rules/folder", tags=["rules"])
    def rules_folder_card(body: FolderCardIn, user: User = Depends(require_admin)):
        app.state.rules.set_description(body.folder, body.description)
        return {"ok": True}

    @app.post("/api/rules/evaluate", tags=["rules"])
    def rules_evaluate(body: EvaluateIn, user: User = Depends(require_admin)):
        try:
            conds = check_conditions([c.model_dump() for c in body.conditions])
        except RuleError as exc:
            raise _rule_error(exc) from exc
        return app.state.rules.evaluate(body.folder, conds)

    @app.get("/api/rules/suggest", tags=["rules"])
    def rules_suggest(path: str = "", user: User = Depends(require_admin)):
        return app.state.rules.suggest(path)

    @app.post("/api/rules/ai-suggest", tags=["rules"])
    def rules_ai_suggest(path: str = "", user: User = Depends(require_admin)):
        config = app.state.ai.load()
        try:
            return app.state.rules.ai_suggest(path, app.state.ai, config.excluded_areas)
        except (RuleError, AIError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/rules/generate", tags=["rules"])
    def rules_generate(user: User = Depends(require_admin)):
        if app.state.rules.generation.get("running"):
            return app.state.rules.generation

        def run():
            try:
                app.state.rules.generate_all()
            except Exception:  # noqa: BLE001
                log.exception("rule generation failed")
        threading.Thread(target=run, daemon=True).start()
        return {"running": True}

    @app.post("/api/rules/starter", tags=["rules"])
    def rules_starter(adapt: bool = True, dry_run: bool = False, user: User = Depends(require_admin)):
        """Shipped rules: adapted to this archive's folders, or as they are (adapt=false)."""
        if adapt:
            return app.state.rules.adapt_starter(dry_run=dry_run)
        return {"added": app.state.rules.install_starter(), "skipped": 0, "rules": []}

    @app.get("/api/rules/generate", tags=["rules"])
    def rules_generate_status(user: User = Depends(require_admin)):
        return app.state.rules.generation

    @app.post("/api/rules", tags=["rules"], status_code=201)
    def rules_create(body: RuleIn, user: User = Depends(require_admin)):
        try:
            rule = app.state.rules.create(body.folder, [c.model_dump() for c in body.conditions],
                                          source=body.source, note=body.note, label=body.label)
        except RuleError as exc:
            raise _rule_error(exc) from exc
        return {"id": rule.id}

    @app.patch("/api/rules/{rule_id}", tags=["rules"])
    def rules_update(rule_id: str, body: RuleChange, user: User = Depends(require_admin)):
        try:
            app.state.rules.update(
                rule_id,
                conditions=[c.model_dump() for c in body.conditions] if body.conditions is not None else None,
                enabled=body.enabled, note=body.note, folder=body.folder,
            )
        except RuleError as exc:
            raise _rule_error(exc) from exc
        return {"ok": True}

    @app.delete("/api/rules/{rule_id}", tags=["rules"])
    def rules_delete(rule_id: str, user: User = Depends(require_admin)):
        try:
            app.state.rules.delete(rule_id)
        except RuleError as exc:
            raise _rule_error(exc) from exc
        return {"ok": True}

    # ---------------------------------------------------------- folders

    @app.get("/api/folders", tags=["folders"])
    def folders_list(user: User = Depends(require_admin)):
        own = app.state.folders.on_disk()
        empty = app.state.folders.template_only()
        return {
            "folders": [{"path": f, "docs": own.get(f, 0), "template_only": f in empty}
                        for f in sorted(app.state.folders.effective(), key=lambda s: s.casefold())],
            "writable": path_status(str(app.state.index.archive))["writable"],
        }

    def _folder_error(exc: FolderError):
        return HTTPException(status_code=400, detail=said(exc))

    @app.post("/api/folders", tags=["folders"], status_code=201)
    def folders_add(body: FolderIn, user: User = Depends(require_admin)):
        try:
            return {"path": app.state.folders.add(body.path)}
        except FolderError as exc:
            raise _folder_error(exc) from exc

    @app.post("/api/folders/starter", tags=["folders"])
    def folders_starter(user: User = Depends(require_admin)):
        return {"added": app.state.folders.add_many(STARTER_HOUSEHOLD)}

    @app.patch("/api/folders", tags=["folders"])
    def folders_rename(body: FolderRename, user: User = Depends(require_admin)):
        try:
            areas = [a["name"] for a in app.state.index.areas() if a["name"]]
            result = app.state.folders.rename(body.old, body.new, app.state.index.archive, areas)
        except (FolderError, OSError) as exc:
            raise HTTPException(status_code=400, detail=said(exc)) from exc
        old, new = body.old.strip("/"), body.new.strip("/")
        result["rules"] = app.state.rules.rename_folder(old, new)
        app.state.importplan.rename_target(old, new)
        if result["moved_areas"]:
            app.state.index.scan()
        return result

    @app.delete("/api/folders", tags=["folders"])
    def folders_delete(path: str, user: User = Depends(require_admin)):
        try:
            app.state.folders.delete(path)
        except FolderError as exc:
            raise _folder_error(exc) from exc
        return {"ok": True}

    # ----------------------------------------------------------- import

    @app.get("/api/import/plan", tags=["import"])
    def import_plan(user: User = Depends(require_admin)):
        return app.state.importplan.view()

    @app.put("/api/import/plan/row", tags=["import"])
    def import_plan_row(body: PlanRowIn, user: User = Depends(require_admin)):
        try:
            app.state.importplan.decide(body.area, body.folder, body.target_area, body.target_folder, body.confirmed)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"ok": True}

    @app.delete("/api/import/plan/row", tags=["import"])
    def import_plan_reset(area: str, folder: str, user: User = Depends(require_admin)):
        app.state.importplan.reset(area, folder)
        return {"ok": True}

    @app.post("/api/import/plan/confirm-all", tags=["import"])
    def import_plan_confirm_all(user: User = Depends(require_admin)):
        return {"confirmed": app.state.importplan.confirm_all()}

    @app.get("/api/import/tree", tags=["import"])
    def import_tree(user: User = Depends(require_admin)):
        return app.state.importplan.target_tree()

    # ---------------------------------------------------------- senders

    @app.get("/api/senders", tags=["senders"])
    def senders_list(areas: str | None = Query(None), user: User = Depends(require_admin)):
        return {"senders": app.state.senders.overview(pick_areas(user, areas)),
                "own": sorted(app.state.senders.book.own())}

    @app.get("/api/senders/{domain}/documents", tags=["senders"])
    def sender_docs(domain: str, folder: str | None = None, areas: str | None = Query(None),
                    user: User = Depends(require_admin)):
        return app.state.senders.documents(domain, folder, pick_areas(user, areas))

    @app.get("/api/senders/{domain}/propose", tags=["senders"])
    def sender_propose(domain: str, folder: str, user: User = Depends(require_admin)):
        """A rule for this sender's post into ``folder``, built from its latest document there."""
        svc = app.state.senders
        docs = [d for d, _ in svc._by_sender()["senders"].get(domain, []) if d.folder == folder.strip("/")]
        docs.sort(key=lambda d: d.date or "", reverse=True)
        for d in docs[:5]:
            proposal = svc.propose(d.raw, folder, allowed_areas(user), sender=domain)
            if proposal:
                return proposal
        return None

    @app.patch("/api/senders/{domain}", tags=["senders"])
    def sender_change(domain: str, body: SenderChange, user: User = Depends(require_admin)):
        book = app.state.senders.book
        if body.name is not None:
            book.rename(domain, body.name)
        if body.own is not None:
            book.set_own(domain, body.own)
        return {"ok": True, "name": book.name(domain)}

    @app.post("/api/senders/{domain}/decline", tags=["senders"])
    def sender_decline(domain: str, body: DeclineIn, user: User = Depends(require_admin)):
        app.state.senders.book.decline(domain, body.folder.strip("/"))
        return {"ok": True}

    @app.get("/api/documents/{doc_id}/thumb", tags=["archive"])
    def document_thumb(doc_id: str, user: User = Depends(current_user)):
        """First page as a small picture (cached in the data folder)."""
        doc = _doc_or_404(doc_id, user)
        cache = settings.data / "thumbs" / f"{doc['sha256']}.png"
        if not cache.exists():
            root = app.state.index.archive.resolve()
            path = (root / doc["path"]).resolve()
            if root not in path.parents or not path.is_file():
                raise HTTPException(status_code=404, detail="file not found")
            try:
                render_thumb(path, doc["ext"], cache)
            except Exception as exc:  # noqa: BLE001
                raise HTTPException(status_code=404, detail="no preview") from exc
        return FileResponse(cache, media_type="image/png", headers={"Cache-Control": "max-age=86400"})

    # ------------------------------------------------------------ inbox

    def _inbox_error(exc: Exception):
        return HTTPException(status_code=400, detail=said(exc))

    # Everyone who may write to an area sees the post for it: a letter Lena mailed in and that
    # was recognised as hers is hers to file. Administrators see all, and keep what no area is
    # known for, the inbox folders, the rules and "file all".
    def inbox_scope(user: User) -> set[str] | None:
        if user.is_admin:
            return None
        mine = {a for a in app.state.inbox.area_names() if user.can_write(a)}
        if not mine:
            raise HTTPException(status_code=403, detail="no area to file into")
        return mine

    def inbox_user(user: User = Depends(current_user)) -> User:
        inbox_scope(user)
        return user

    def _seen_by(item: dict, user: User) -> dict:
        """Hints to archive documents (same file, likely the same paper) only where the user may read."""
        s = item.get("suggestion")
        if s and not user.is_admin:
            for hint in ("duplicate", "similar"):
                if s.get(hint) and not user.can_read(s[hint].get("area", "")):
                    s[hint] = None
        return item

    def _own_item(key: str, user: User, check: bool = True) -> dict | None:
        """The item, if it is one of the user's. With ``check`` (only guarding another call) an
        administrator passes straight on, so the call answers as it always did."""
        if check and user.is_admin:
            return None
        try:
            item = app.state.inbox.get(key)
        except InboxError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        scope = inbox_scope(user)
        if scope is not None and not scope & set(item["areas"]):
            raise HTTPException(status_code=404, detail="unknown item")
        return _seen_by(item, user)

    def upload_folder(user: User) -> Path:
        """Where a browser upload lands: for a non-admin in the subfolder of their own area, so
        it shows up in their inbox (and the inbox suggests that area)."""
        scope = inbox_scope(user)
        base = settings.data / "hochgeladen"
        if scope is None:
            return base
        account = app.state.users.get(user.name)
        own = account.own_area() if account else ""
        return base / (own if own in scope else sorted(scope, key=str.casefold)[0])

    @app.get("/api/inbox", tags=["inbox"])
    def inbox_list(status: str = Query("new", pattern="^(new|filed|dismissed)$"),
                   user: User = Depends(inbox_user)):
        scope = inbox_scope(user)
        return {"items": [_seen_by(i, user) for i in app.state.inbox.items(status, scope)], "counts": app.state.inbox.counts(scope),
                "archive_writable": path_status(str(app.state.index.archive))["writable"],
                "inboxes": [{"id": i.id, "name": i.name, "area": i.area, "enabled": i.enabled,
                             "after_import": i.after_import, "delete_days": i.delete_days,
                             "status": path_status(i.path)}
                            for i in app.state.storage.load().inboxes] if scope is None else [],
                "folders": sorted(app.state.folders.effective(), key=str.casefold),
                "areas": sorted(app.state.inbox.area_names() if scope is None else scope)}

    @app.get("/api/inbox/ai-prompts", tags=["inbox"])
    def inbox_ai_prompts(user: User = Depends(inbox_user)):
        """What "KI fragen" offers: the saved instructions, for everyone with an inbox.
        Provider, model and limit stay with the administrators (GET /api/ai)."""
        config = app.state.ai.load()
        prompts, default = inbox_prompts(config)
        return {"enabled": bool(config.enabled), "prompts": prompts, "default": default}

    @app.post("/api/inbox/rescan", tags=["inbox"])
    def inbox_rescan(user: User = Depends(require_admin)):
        kick(full=False)
        return {"started": True}

    @app.post("/api/inbox/file-all", tags=["inbox"])
    def inbox_file_all(body: FileAllIn, user: User = Depends(require_admin)):
        if body.mode not in ("agree", "all"):
            raise HTTPException(status_code=400, detail="invalid mode")
        result = app.state.inbox.file_all(body.mode)
        if result["filed"]:
            threading.Thread(target=app.state.index.scan, daemon=True).start()
        return result

    @app.get("/api/inbox/{key}", tags=["inbox"])
    def inbox_item(key: str, user: User = Depends(inbox_user)):
        return _own_item(key, user, check=False)

    @app.get("/api/inbox/{key}/file", tags=["inbox"])
    def inbox_file(key: str, user: User = Depends(inbox_user)):
        _own_item(key, user)
        try:
            path, ext = app.state.inbox.path_of(key)
        except InboxError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return FileResponse(path, media_type=MEDIA_TYPES.get(ext, "application/octet-stream"),
                            filename=path.name, content_disposition_type="inline")

    @app.get("/api/inbox/{key}/text", tags=["inbox"], response_class=PlainTextResponse)
    def inbox_text(key: str, user: User = Depends(inbox_user)):
        _own_item(key, user)
        return app.state.inbox.text(key)

    @app.post("/api/inbox/{key}/file", tags=["inbox"])
    def inbox_do_file(key: str, body: FileIn, user: User = Depends(inbox_user)):
        _own_item(key, user)
        if not user.can_write((body.area or "").strip()):
            raise HTTPException(status_code=403, detail="no write access to this area")
        try:
            [clean_tag(t) for t in body.tags]          # refuse bad tags before anything is copied
        except TagError as exc:
            raise _inbox_error(exc) from exc
        data = None
        if body.pdf is not None:
            try:
                data = base64.b64decode(body.pdf, validate=True)
            except (binascii.Error, ValueError) as exc:
                raise HTTPException(status_code=400, detail="invalid data") from exc
        try:
            result = app.state.inbox.file(key, body.area, body.folder, body.title, body.date, body.force,
                                          data=data, extra_text=body.text)
        except (InboxError, OSError) as exc:
            raise _inbox_error(exc) from exc
        if body.tags:
            try:
                app.state.tags.change([result["sha256"]], body.tags, [])
            except TagError as exc:
                raise _inbox_error(exc) from exc
        # "Sollen Briefe wie dieser künftig automatisch hierhin?" – never let this break filing
        try:
            folder = "/".join(result["path"].split("/")[1:-1])
            text = app.state.index.document_text(result["sha256"])
            # making the rule is for administrators: nobody else is asked
            result["proposal"] = (app.state.senders.propose(text, folder, allowed_areas(user))
                                  if folder and user.is_admin else None)
        except Exception:  # noqa: BLE001
            log.exception("rule proposal failed")
            result["proposal"] = None
        threading.Thread(target=app.state.index.scan, daemon=True).start()
        return result

    @app.post("/api/inbox/upload", tags=["inbox"], status_code=201)
    def inbox_upload(body: UploadIn, user: User = Depends(inbox_user)):
        """Files from the browser (iPhone camera too). Photos become PDFs; ``combine`` makes one document."""
        from .inbox import SETTLE_SECONDS
        from .upload import UploadError, prepare, store
        try:
            files = [(f.name, base64.b64decode(f.data, validate=True)) for f in body.files]
            names = store(upload_folder(user), prepare(files, body.combine), SETTLE_SECONDS)
        except (UploadError, binascii.Error, ValueError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        app.state.inbox.scan()
        kick(full=False)                 # read the text right away
        return {"names": names}

    # ---------------------------------------------- the WebDAV door for the phone (Settings → Connections)

    def dav_state() -> dict:
        return {"path": "/dav/", "keys": app.state.dav.public(),
                "areas": sorted(app.state.inbox.area_names(), key=str.casefold)}

    def dav_area(area: str | None) -> str | None:
        if area and area not in app.state.inbox.area_names():
            raise HTTPException(status_code=404, detail="unknown area")
        return area

    @app.get("/api/dav", tags=["inbox"])
    def get_dav(user: User = Depends(require_admin)):
        """The upload door: an iPhone shortcut, a WebDAV app or the Finder puts files into the inbox
        with an upload key. The key opens only this door, never the API."""
        return dav_state()

    @app.post("/api/dav/keys", tags=["inbox"], status_code=201)
    def add_dav_key(body: DavKeyIn, user: User = Depends(require_admin)):
        """A new upload key – shown this once, only its hash is kept."""
        key_id, key = app.state.dav.new_key(body.name or "", dav_area(body.area) or "")
        return {**dav_state(), "key": key, "key_id": key_id}

    @app.patch("/api/dav/keys/{key_id}", tags=["inbox"])
    def change_dav_key(key_id: str, body: DavKeyIn, user: User = Depends(require_admin)):
        try:
            app.state.dav.change_key(key_id, body.name, dav_area(body.area) if body.area else body.area)
        except KeyError:
            raise HTTPException(status_code=404, detail="unknown key") from None
        return dav_state()

    @app.post("/api/dav/keys/{key_id}/renew", tags=["inbox"])
    def renew_dav_key(key_id: str, user: User = Depends(require_admin)):
        """A new key in place of this one, which stops working at once."""
        try:
            key_id, key = app.state.dav.new_key(key_id=key_id)
        except KeyError:
            raise HTTPException(status_code=404, detail="unknown key") from None
        return {**dav_state(), "key": key, "key_id": key_id}

    @app.delete("/api/dav/keys/{key_id}", tags=["inbox"])
    def delete_dav_key(key_id: str, user: User = Depends(require_admin)):
        app.state.dav.drop_key(key_id)
        return dav_state()

    def dav_arrived() -> None:
        app.state.inbox.scan()           # as with the upload button: in the inbox at once
        kick(full=False)                 # and the text read right away

    mount_dav(app, app.state.dav, settings.data / "hochgeladen", settings.data / ".dav-temp", SETTLE_SECONDS,
              client_ip, app.state.inbox.area_names, dav_arrived)

    @app.post("/api/inbox/{key}/ai", tags=["inbox"])
    def inbox_ai(key: str, body: InboxAIIn | None = None, user: User = Depends(inbox_user)):
        _own_item(key, user)
        if body and body.instructions and not user.is_admin:   # others choose a saved instruction
            raise HTTPException(status_code=403, detail="instructions only for administrators")
        try:
            return app.state.inbox.ask_ai(key, app.state.ai, body.instructions if body else None,
                                          body.prompt if body else None, areas=inbox_scope(user))
        except (InboxError, AIError) as exc:
            raise _inbox_error(exc) from exc

    @app.post("/api/inbox/{key}/dismiss", tags=["inbox"])
    def inbox_dismiss(key: str, body: DismissIn, user: User = Depends(inbox_user)):
        _own_item(key, user)
        try:
            app.state.inbox.dismiss(key, body.dismissed)
        except InboxError as exc:
            raise _inbox_error(exc) from exc
        return {"ok": True}

    @app.delete("/api/inbox/{key}", tags=["inbox"])
    def inbox_delete(key: str, user: User = Depends(inbox_user)):
        _own_item(key, user)
        try:
            app.state.inbox.delete(key)
        except InboxError as exc:
            raise _inbox_error(exc) from exc
        return {"ok": True}

    @app.get("/api/reference/{doc_id}/file", tags=["rules"])
    def reference_file(doc_id: str, user: User = Depends(require_admin)):
        ref: Index | None = app.state.reference
        doc = ref.document(doc_id, [a["name"] for a in ref.areas()]) if ref is not None else None
        if not doc:
            raise HTTPException(status_code=404, detail="document not found")
        root = ref.archive.resolve()
        path = (root / doc["path"]).resolve()
        if root not in path.parents or not path.is_file():
            raise HTTPException(status_code=404, detail="file not found")
        return FileResponse(path, media_type=MEDIA_TYPES.get(doc["ext"], "application/octet-stream"),
                            filename=doc["name"], content_disposition_type="inline")

    def ai_view(config) -> dict:
        prompts, default = inbox_prompts(config)
        data = config.public()
        data.pop("inbox_prompt", None)
        return {**data, "inbox_prompts": prompts, "inbox_default": default,
                "inbox_prompt_default": AI_INSTRUCTIONS}

    @app.get("/api/ai", tags=["ai"])
    def get_ai(user: User = Depends(require_admin)):
        return ai_view(app.state.ai.load())

    @app.put("/api/ai", tags=["ai"])
    def put_ai(body: AIChange, user: User = Depends(require_admin)):
        try:
            return ai_view(app.state.ai.update(body.model_dump(exclude_unset=True)))
        except AIError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/ai/models", tags=["ai"])
    def ai_models(user: User = Depends(require_admin)):
        return app.state.ai.list_models()

    @app.post("/api/ai/test", tags=["ai"])
    def test_ai(user: User = Depends(require_admin)):
        try:
            result = app.state.ai.complete(
                "You are a connection test. Reply with exactly one word.",
                "Antworte nur mit: OK", max_tokens=1000, force=True,
            )
        except AIError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"text": result.text[:200], "model": result.model, "seconds": result.seconds,
                "input_tokens": result.input_tokens, "output_tokens": result.output_tokens,
                "cost": round(result.cost, 6)}

    # the same functions again as tools for an AI assistant (Model Context Protocol)
    from types import SimpleNamespace

    from .mcp import mount_mcp
    mount_mcp(app, SimpleNamespace(
        areas=areas, tree=tree, documents=documents, document=document, document_text=document_text,
        tag_list=tag_list, document_tags=document_tags, tags_change=tags_change, document_meta=document_meta,
        document_move=document_move, document_trash=document_trash, trash_items=trash_items,
        trash_restore=trash_restore, mappen_list=mappen_list, mappen_add=mappen_add,
        inbox_list=inbox_list, inbox_item=inbox_item, inbox_text=inbox_text, inbox_do_file=inbox_do_file,
        inbox_dismiss=inbox_dismiss, senders_list=senders_list,
        document_felder=document_felder, document_felder_set=document_felder_set,
        document_felder_confirm=document_felder_confirm))

    @app.middleware("http")
    async def same_origin_only(request: Request, call_next):
        """Changes only from pages of this very host (protection against cross-site requests).

        Browsers say where a request comes from in Sec-Fetch-Site; older ones only send
        Origin. Requests without either (scripts, the API token) carry no cookies of a
        victim and pass.
        """
        if request.method not in ("GET", "HEAD", "OPTIONS") and request.url.path.startswith("/api/"):
            site = request.headers.get("sec-fetch-site")
            origin = request.headers.get("origin")
            refused = False
            if site:
                refused = site not in ("same-origin", "none")
            elif origin and origin != "null":
                host = request.headers.get("x-forwarded-host") or request.headers.get("host", "")
                refused = origin.split("://", 1)[-1].rstrip("/") != host.split(",")[0].strip()
            elif origin == "null":
                refused = True
            if refused:
                return JSONResponse({"detail": "cross-site request refused"}, status_code=403)
        return await call_next(request)

    @app.middleware("http")
    async def report_changes(request: Request, call_next):
        """Every successful write tells the open pages what to reload (see changes.py)."""
        response = await call_next(request)
        if request.method in ("POST", "PUT", "PATCH", "DELETE") and response.status_code < 400:
            topics = topics_for(request.url.path)
            if topics:
                app.state.changes.notify(*topics, origin=request.headers.get("x-client-id", ""))
        return response

    @app.get("/api/events", tags=["system"])
    async def events(request: Request, user: User = Depends(current_user)):
        """Server-Sent Events: `change` with the topics (docs, inbox, settings) after every write,
        also from other pages, the API, MCP and scans; `resync` when the page should reload all.
        Only topics, never documents: each page reloads with its own rights."""
        return StreamingResponse(
            app.state.changes.stream(request.headers.get("last-event-id"), request.is_disconnected),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no"},
        )

    @app.middleware("http")
    async def no_stale_ui(request: Request, call_next):
        """The UI must always be revalidated, otherwise a deploy shows the old version."""
        response = await call_next(request)
        if not request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-cache"
        return response

    outbound.install()          # keys and tokens never follow a redirect to another address

    @app.middleware("http")
    async def docs_for_members(request: Request, call_next):
        """The API description is for those who may use the API: signed in, or with a key."""
        if request.url.path.startswith(("/api/docs", "/api/openapi.json", "/api/redoc")):
            try:
                current_user(request)
            except HTTPException as exc:
                return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)
        return await call_next(request)

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        """Every answer says: do not guess the content type, do not show me in a frame of another
        site (clickjacking), and do not tell other sites which page the link was on."""
        response = await call_next(request)
        headers = response.headers
        headers.setdefault("X-Content-Type-Options", "nosniff")
        headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        headers.setdefault("Referrer-Policy", "same-origin")
        if "content-security-policy" not in headers:
            headers["Content-Security-Policy"] = "frame-ancestors 'self'"
        return response

    # Outermost layer: the client address and scheme come from X-Forwarded-For/-Proto only when the
    # connection itself comes from a trusted proxy, and then from the rightmost entry that is not one
    # of them. Trusting everybody would let anyone on the internet claim a home address.
    app.add_middleware(BodyLimit, limit=max(1, settings.max_upload_mb) * 1024 * 1024, skip=("/dav",))
    app.add_middleware(ProxyHeadersMiddleware,
                       trusted_hosts=settings.trusted_proxies or ", ".join(DEFAULT_INTERNAL))
    app.mount("/", StaticFiles(directory=STATIC, html=True), name="ui")
    return app
