"""AI settings: the shared ones from ``fundament`` plus the instructions for the inbox."""

from __future__ import annotations

from dataclasses import dataclass, field

from fundament import ai
from pydantic import Field


@dataclass
class AIConfig(ai.AIConfig):
    inbox_auto: bool = False      # ask automatically when no rule and no inbox folder helps, or no title
    inbox_prompt: str = ""        # old single task text; read once into inbox_prompts
    inbox_prompts: list[dict] = field(default_factory=list)  # [{name, text}] for "KI fragen"
    inbox_default: str = ""       # name of the instruction preselected in the inbox

    def apply(self, changes: dict) -> None:
        super().apply(changes)
        self.take_prompts(changes, "inbox_prompts", "inbox_default")
        if changes.get("inbox_prompts") is not None:
            self.inbox_prompt = ""      # replaced by the list


class AIChange(ai.AIChange):
    monthly_limit_usd: float | None = Field(None, ge=0)
    excluded_areas: list[str] | None = None
    inbox_auto: bool | None = None
    inbox_prompt: str | None = Field(None, max_length=6000)
    inbox_prompts: list[dict] | None = None
    inbox_default: str | None = Field(None, max_length=60)
