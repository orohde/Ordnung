"""Which document took the place of another.

Editing or stamping a PDF makes a new file with a new id (the id is the start
of the content hash); with "replace" the original goes to the trash. Programs
that remembered the old id ask here for the one that replaced it. Stored as
``replaced.json`` in the data folder: old sha256 -> new sha256.
"""

from __future__ import annotations

import json
import os
import threading
from pathlib import Path


class SuccessorStore:
    def __init__(self, path: Path):
        self.path = path
        self._lock = threading.Lock()

    def _load(self) -> dict[str, str]:
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            return {}
        return {str(k): str(v) for k, v in raw.items()} if isinstance(raw, dict) else {}

    def note(self, old: str, new: str) -> None:
        if not old or not new or old == new:
            return
        with self._lock:
            data = self._load()
            data[old] = new
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, indent=1), encoding="utf-8")
            os.replace(tmp, self.path)

    def of(self, doc_id: str) -> str | None:
        """The sha256 of the latest document that replaced the one with this id (or id prefix)."""
        doc_id = doc_id.lower()
        data = self._load()
        starts = {old for old in data if old.startswith(doc_id)}
        if len(doc_id) < 6 or len(starts) != 1:
            return None
        sha, seen = starts.pop(), set()
        while sha in data and sha not in seen:      # edited more than once: follow to the end
            seen.add(sha)
            sha = data[sha]
        return sha
