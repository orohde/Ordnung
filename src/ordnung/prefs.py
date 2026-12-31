"""Per-person view settings that follow the account, not the browser: the shared ones from ``fundament``
(which folders are expanded in the sidebar tree, the language, the colour of the look) plus the own
stamp templates of the PDF editor. Text size and page width of the shared ones have no setting here.
"""

from __future__ import annotations

from fundament import prefs
from pydantic import BaseModel, Field

MAX_STAMPS = 30
STAMP_COLORS = ("red", "blue", "green", "black")
STAMP_SIZE = (12, 60)


def clean_stamp(raw: dict) -> dict:
    """A stamp template: big text, whether a date goes below it, an extra line, a colour; optionally size and spot."""
    if not isinstance(raw, dict):
        raise ValueError("invalid stamp")
    text = " ".join(str(raw.get("text") or "").split())
    extra = " ".join(str(raw.get("extra") or "").split())
    color = str(raw.get("color") or "red")
    if not text or len(text) > 40 or len(extra) > 60:
        raise ValueError("invalid stamp text")
    if color not in STAMP_COLORS:
        raise ValueError("invalid stamp colour")
    out = {"text": text, "date": bool(raw.get("date", True)), "extra": extra, "color": color}
    # optional: size in pt and the spot on the page as a share of width/height (centre of the stamp)
    if raw.get("size") is not None:
        size = raw["size"]
        if isinstance(size, bool) or not isinstance(size, (int, float)) or not STAMP_SIZE[0] <= size <= STAMP_SIZE[1]:
            raise ValueError("invalid stamp size")
        out["size"] = int(round(size))
    if raw.get("fx") is not None or raw.get("fy") is not None:
        pos = [raw.get("fx"), raw.get("fy")]
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 1 for v in pos):
            raise ValueError("invalid stamp position")
        out["fx"], out["fy"] = (round(float(v), 4) for v in pos)
    return out


class PrefsStore(prefs.PrefsStore):
    def shown(self, p: dict) -> dict:
        data = super().shown(p)
        stamps = p.get("stamps")
        return {**{key: data[key] for key in ("tree_open", "language", "accent")},
                "stamps": [s for s in stamps if isinstance(s, dict)] if isinstance(stamps, list) else []}

    def checked(self, key: str, value):
        if key != "stamps":
            return super().checked(key, value)
        clean, seen = [], set()
        for raw in value[:MAX_STAMPS]:
            st = clean_stamp(raw)
            look = (st["text"].casefold(), st["date"], st["extra"].casefold(), st["color"])
            if look not in seen:
                seen.add(look)
                clean.append(st)
        return clean


class PrefsChange(BaseModel):
    tree_open: list[str] | None = Field(None, max_length=5000)
    language: str | None = Field(None, max_length=5)
    accent: str | None = Field(None, max_length=20)     # colour of the look: one of palette.css, '' = the app's own
    stamps: list[dict] | None = Field(None, max_length=30)     # own stamp templates for the editor
