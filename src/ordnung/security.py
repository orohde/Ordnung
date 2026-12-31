"""What Ordnung! adds to the shared security settings: the message of the integrity check and the third kind of key."""

from __future__ import annotations

from dataclasses import dataclass

from fundament import apikeys, routes, security
from pydantic import Field

RIGHT = "^(read|write|app)$"


@dataclass
class SecurityConfig(security.SecurityConfig):
    notify_check: bool = True            # the integrity check found something new


class SecurityChange(routes.SecurityChange):
    notify_check: bool | None = None


class ApiKeyIn(routes.ApiKeyIn):
    right: str = Field("write", pattern=RIGHT)


class ApiKeyChange(routes.ApiKeyChange):
    right: str | None = Field(None, pattern=RIGHT)


TEXTS = {
    "de": {
        "check.title": "{app}: Prüfung hat etwas gefunden",
        "check.body": "{fresh} neu, {serious} offen. Einzelheiten unter Einstellungen → System.",
    },
    "en": {
        "check.title": "{app}: the check found something",
        "check.body": "{fresh} new, {serious} open. Details under Settings → System.",
    },
    "fr": {
        "check.title": "{app} : la vérification a trouvé quelque chose",
        "check.body": "Nouveau : {fresh}, en suspens : {serious}. Détails sous Paramètres → Système.",
    },
    "it": {
        "check.title": "{app}: la verifica ha trovato qualcosa",
        "check.body": "Nuovi: {fresh}, aperti: {serious}. Dettagli in Impostazioni → Sistema.",
    },
}


def carry_over_key(settings: security.SecurityStore, keys: apikeys.ApiKeyStore, token: str) -> bool:
    """The single key from before (environment or settings) becomes a named one with the write right: same
    secret, so scripts keep working. The settings forget the plain text only once the hash is stored."""
    settings.import_api_token(token)
    old = settings.load().api_token
    if not old:
        return False
    taken = {key.name.casefold() for key in keys.all()}
    name = next(n for n in ("API", *(f"API {i}" for i in range(2, len(taken) + 3))) if n.casefold() not in taken)
    added = keys.take_over(old, name)          # with a free name only a key that is there already says no
    settings.set_api_token("")
    return added
