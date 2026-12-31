"""Accounts: the shared ones from ``fundament`` plus the addresses a person sends mails to the archive from."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from fundament import routes, users as shared
from fundament.users import UserError
from pydantic import Field

EMAIL_RE = re.compile(r"^[^@\s<>,;]+@[^@\s<>,;]+\.[a-z]{2,}$", re.IGNORECASE)


@dataclass
class Account(shared.Account):
    emails: list[str] = field(default_factory=list)     # sender addresses the mail inbox accepts
    mail_area: str = ""           # area mails of this person are meant for, "" = own area

    def own_area(self) -> str:
        """Area a mail from this person goes to: the set one, else the area named like the
        account, else the only area with write access, else none (chosen when filing)."""
        if self.mail_area:
            return self.mail_area
        if self.name in self.areas or (self.is_admin and not self.areas):
            return self.name
        writable = [a for a, p in self.areas.items() if p == "write"]
        return writable[0] if len(writable) == 1 else ""

    def public(self) -> dict:
        return {**super().public(), "mail_target": self.own_area()}


class UserStore(shared.UserStore):
    def __init__(self, path: Path):
        super().__init__(path, Account)

    def by_email(self, address: str) -> Account | None:
        address = address.strip().casefold()
        if not address:
            return None
        return next((u for u in self.all() if address in u.emails), None)

    def _extra(self, account: Account, extra: dict, users: dict[str, Account]) -> None:
        emails, mail_area = extra.pop("emails", None), extra.pop("mail_area", None)
        super()._extra(account, extra, users)
        if emails is not None:
            account.emails = _clean_emails(emails, users, account.name)
        if mail_area is not None:
            account.mail_area = mail_area.strip()


def _clean_emails(emails: list[str], users: dict[str, Account], name: str) -> list[str]:
    """Lower-cased, checked, each address belongs to one account only."""
    clean: list[str] = []
    for raw in emails:
        address = raw.strip().strip("<>").casefold()
        if not address:
            continue
        if not EMAIL_RE.match(address):
            raise UserError(f"invalid e-mail address: {raw.strip()}")
        other = next((u.name for u in users.values() if u.name != name and address in u.emails), None)
        if other:
            raise UserError(f"e-mail address already belongs to {other}: {address}")
        if address not in clean:
            clean.append(address)
    return clean


# -------------------------------------------------- what the page may send


class NewUser(routes.NewUser):
    emails: list[str] = Field(default_factory=list)
    mail_area: str = ""


class UserChange(routes.UserChange):
    emails: list[str] | None = None
    mail_area: str | None = None
