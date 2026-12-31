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
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from fundament.ai import AIError, AIService, add_ai
from fundament.apikeys import ApiKeyStore
from fundament.changes import QUIET, add_changes
from fundament.files import DamagedFile, judging, only_one_process, read_json, write_json
from fundament.look import add_look
from fundament.prefs import add_prefs
from fundament.routes import add_routes, prepare
from fundament.security import SecurityStore
from fundament.shield import add_limits, add_shield
from fundament.system import add_system
from fundament.updates import UpdateCheck, add_updates

from . import __version__
from .ai import AIChange, AIConfig
from .altablage import ALT, cutoff, from_alt, is_alt, prune_empty
from .auth import APP, RIGHTS, User, auth, client_ip, current_user, require_admin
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
from .prefs import PrefsChange, PrefsStore
from .pruefung import Pruefung, PruefungError
from .rules import RuleError, RuleService, check_conditions
from .senders import SenderBook, SenderService, describe
from .security import TEXTS, ApiKeyChange, ApiKeyIn, SecurityChange, SecurityConfig, carry_over_key
from .system import SystemChange, SystemConfig, open_store
from .successors import SuccessorStore
from .steuer import SteuerError, SteuerService, SteuerStore
from .tags import TagError, TagStore
from .tags import clean as clean_tag
from .storage import StorageError, StorageService, path_status
from .users import NewUser, UserChange, UserStore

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


class DavKeyIn(BaseModel):
    name: str | None = Field(None, max_length=40)
    area: str | None = Field(None, max_length=40, description="area the uploads are meant for; '' = none")


INBOX_SECONDS = 60
UPDATE_SERVICE = "https://version.worldgate.de"

# what a write changes for the open pages, first match wins (see fundament.changes)
ROUTE_TOPICS = (
    ("/api/mcp", None),                 # the tools report themselves (reading ones not at all)
    *QUIET,
    ("/api/mail/test", None),
    ("/api/pruefung", None),            # reports itself when it starts and ends
    ("/api/update/check", None), ("/api/rules/evaluate", None), ("/api/rules/ai-suggest", None),
    ("/api/rules/generate", None),
    ("/api/inbox/", ("inbox", "docs")),  # filing puts a document into the archive
    ("/api/mail/fetch", ("inbox",)),
    ("/api/import/", ("docs", "inbox")),
    ("/api/documents/", ("docs",)), ("/api/trash/", ("docs",)), ("/api/folders", ("docs",)),
    ("/api/areas", ("docs",)), ("/api/tags/", ("docs",)), ("/api/mappen", ("docs",)),
    ("/api/altablage", ("docs",)), ("/api/rescan", ("docs",)), ("/api/storage", ("docs",)),
    ("/api/text-errors/", ("docs",)),
    ("/api/steuer", ("docs", "settings")),  # deciding and closing set Mappen on documents
    ("/api/", ("settings",)),
)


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
        try:
            config = app.state.system.load()   # changeable under Settings → System while running
            extractor = app.state.make_extractor()
        except DamagedFile as exc:             # nothing is guessed; it goes on once the file is repaired
            log.error("background work is waiting: %s (%s)", exc, exc.why)
            app.state.wake.wait(INBOX_SECONDS)
            app.state.wake.clear()
            continue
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
            except (MailError, DamagedFile) as exc:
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


def _checker(app: FastAPI, stop: threading.Event, interval: float = 300) -> None:
    """The integrity check has its own thread: the worker may be busy with text recognition for hours."""
    try:
        os.nice(10)
    except OSError:
        pass
    while not stop.is_set():
        pause = interval
        try:
            config = app.state.system.load()
            if app.state.check_now.is_set() or app.state.pruefung.due(config.check_days, config.check_hour):
                try:
                    app.state.pruefung.run(stop)
                finally:
                    app.state.check_now.clear()      # only now: until then the page shows "running"
        except Exception:  # noqa: BLE001 - keep the loop alive, try again later
            log.exception("integrity check failed")
            pause = 3600
        app.state.check_wake.wait(pause)
        app.state.check_wake.clear()


def create_app(settings: Settings | None = None, background: bool = True) -> FastAPI:
    settings = settings or load_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        stop = threading.Event()
        if background:
            threading.Thread(target=_worker, args=(app, stop), daemon=True).start()
            threading.Thread(target=_checker, args=(app, stop), daemon=True).start()
            threading.Thread(target=app.state.update_check.run, args=(stop,), daemon=True).start()
        yield
        stop.set()
        app.state.changes.closing.set()          # open event streams end
        app.state.wake.set()
        app.state.check_wake.set()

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
    only_one_process(settings.data)          # before the index: a second process must not touch it
    extra_roots = [r for r in os.environ.get("ORDNUNG_BROWSE_ROOTS", "").split(",") if r]
    app.state.storage = StorageService(settings.data / "storage.json", settings.archive, extra_roots)
    app.state.index = Index(settings.db_path, app.state.storage.archive())
    try:
        if carry_over_key(SecurityStore(settings.data / "security.json", SecurityConfig),
                          ApiKeyStore(settings.data / "apikeys.json", APP.key_prefix, RIGHTS), settings.api_token):
            log.info("the single API key from before is a named one now (Settings → Connections)")
    except DamagedFile:
        pass                            # said by prepare(), and nothing was changed
    # which addresses count as home: Settings → Security, else ORDNUNG_INTERNAL_NETWORKS, else private ranges
    prepare(app, auth, settings.data, users=UserStore(settings.users_path), security=SecurityConfig, texts=TEXTS,
            rights=RIGHTS, internal_networks=settings.internal_networks, oidc=settings.oidc,
            admin_user=settings.admin_user, admin_password=settings.admin_password)
    app.state.system = open_store(settings.data / "system.json", SystemConfig(
        ocr=settings.ocr, ocr_lang=settings.ocr_lang, ocr_max_pages=settings.ocr_max_pages,
        rescan_minutes=settings.rescan_minutes, text_workers=settings.text_workers))
    app.state.wake = threading.Event()
    app.state.ai = AIService(settings.data / "ai.json", AIConfig)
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
    app.state.pruefung = Pruefung(settings.data / "pruefung.db", app.state.index, settings.data,
                                  databases=(settings.db_path.name, "inbox.db", "reference.db"))
    app.state.check_now = threading.Event()
    app.state.check_wake = threading.Event()

    def checked(summary: dict) -> None:
        app.state.changes.notify("pruefung")
        if summary["fresh"]:
            app.state.notify.send("notify_check", "check.title", "check.body", priority=4, tags="mag",
                                  fresh=summary["fresh"], serious=summary["serious"])
    app.state.pruefung.on_done = checked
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

    def more_me(request: Request, user: User) -> dict:
        prefs = app.state.prefs.get(user.name)
        return {"areas": allowed_areas(user),
                "write_areas": [a for a in allowed_areas(user) if user.can_write(a)],
                "signature": app.state.signatures.get(user.name) is not None,
                "language": prefs["language"], "accent": prefs["accent"]}

    def ai_view(config: AIConfig, request: Request) -> dict:
        prompts, default = inbox_prompts(config)
        data = config.public()
        data.pop("inbox_prompt", None)
        return {**data, "inbox_prompts": prompts, "inbox_default": default,
                "inbox_prompt_default": AI_INSTRUCTIONS}

    # sign-in, own account, accounts, security and API keys: the same in all apps
    add_routes(app, auth, more_me=more_me, language=lambda user: app.state.prefs.get(user.name)["language"],
               on_delete=app.state.prefs.forget, new_user=NewUser, user_change=UserChange,
               security_change=SecurityChange, api_key_in=ApiKeyIn, api_key_change=ApiKeyChange)
    add_prefs(app, auth, change=PrefsChange)
    add_system(app, auth, SystemChange, after=lambda: kick(full=False))
    add_ai(app, auth, change=AIChange, view=ai_view)
    add_updates(app, auth, UpdateCheck(APP.slug, __version__, settings.data, UPDATE_SERVICE))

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

    @app.get("/api/pruefung", tags=["system"])
    def get_pruefung(user: User = Depends(require_admin)):
        """Integrity check: last run and findings (missing, damaged, changed outside …). It never repairs."""
        state = app.state.pruefung.public()
        return {**state, "running": state["running"] or app.state.check_now.is_set()}

    @app.post("/api/pruefung", tags=["system"], status_code=202)
    def start_pruefung(user: User = Depends(require_admin)):
        """Check now, in the background. It only reads the archive."""
        if not app.state.pruefung.running:
            app.state.check_now.set()
            app.state.check_wake.set()
        return {"started": True}

    @app.post("/api/pruefung/{finding}/stimmt", tags=["system"])
    def accept_finding(finding: int, user: User = Depends(require_admin)):
        """"That is right as it is": the present state becomes the expected one. No file is touched."""
        try:
            app.state.pruefung.accept(finding)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="unknown finding") from exc
        except PruefungError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        app.state.changes.notify("pruefung")
        return app.state.pruefung.public()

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

    no_contract_path = settings.data / "vertraege.json"

    def _no_contract() -> set[tuple[str, str]]:
        raw = read_json(no_contract_path) or {}
        with judging(no_contract_path):
            return {(x["area"], x["folder"]) for x in raw.get("kein_vertrag", [])}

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
        write_json(no_contract_path, {"kein_vertrag": [{"area": a, "folder": f} for a, f in sorted(skip)]})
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
        for store in (app.state.tags, app.state.felder, app.state.replaced):
            store.check()                  # a damaged file is said now, not when half of it is done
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
        for store in (app.state.tags, app.state.felder):
            store.check()                              # a damaged file is said before anything is copied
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

    add_changes(app, auth, ROUTE_TOPICS, topics="docs, inbox, settings")
    add_shield(app, auth, fresh_api=False)
    add_limits(app, max_mb=settings.max_upload_mb, trusted_proxies=settings.trusted_proxies, skip=("/dav",))
    add_look(app)
    app.mount("/", StaticFiles(directory=STATIC, html=True), name="ui")
    return app
