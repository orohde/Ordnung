"""System settings: text recognition, rescan interval, worker count, the integrity check, and whether the
MCP endpoint is on.

They used to come only from the environment; now they live in ``system.json`` and can be changed
under Settings → System. The environment still gives the defaults for a fresh installation.
"""

from __future__ import annotations

import functools
import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from fundament.system import SystemStore
from pydantic import BaseModel, Field

LANG_RE = re.compile(r"^[A-Za-z_]+(\+[A-Za-z_]+)*$")
LIMITS = {
    "ocr_max_pages": (1, 1000),
    "rescan_minutes": (1, 1440),
    "text_workers": (1, 16),
    "check_days": (0, 90),
    "check_hour": (0, 23),
}


@dataclass
class SystemConfig:
    ocr: bool = True                 # text recognition for scans
    ocr_lang: str = "deu+eng"        # Tesseract languages
    ocr_max_pages: int = 30          # recognise at most this many pages per document
    rescan_minutes: int = 10         # full re-read of the archive folders
    text_workers: int = 1            # documents read at the same time
    check_days: int = 1              # integrity check every so many days, 0 = off
    check_hour: int = 4              # not before this hour
    mcp: bool = False                # the MCP endpoint for AI assistants; off until an administrator turns it on


class SystemChange(BaseModel):
    ocr: bool | None = None
    ocr_lang: str | None = Field(None, max_length=200)
    ocr_max_pages: int | None = None
    rescan_minutes: int | None = None
    text_workers: int | None = None
    check_days: int | None = None
    check_hour: int | None = None
    mcp: bool | None = None


def _languages(value: str) -> str:
    value = value.strip()
    if not LANG_RE.match(value):
        raise ValueError("languages like deu+eng")
    return value


def open_store(path: Path, defaults: SystemConfig) -> SystemStore:
    return SystemStore(path, defaults, limits=LIMITS, clean={"ocr_lang": _languages},
                       extra=lambda: {"languages": tesseract_languages(), "cpus": os.cpu_count() or 1})


@functools.lru_cache(maxsize=1)
def tesseract_languages() -> list[str]:
    """Installed Tesseract language packs (empty without Tesseract)."""
    exe = shutil.which("tesseract")
    if not exe:
        return []
    try:
        out = subprocess.run([exe, "--list-langs"], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    return sorted(x.strip() for x in out.splitlines()[1:] if x.strip() and x.strip() != "osd")
