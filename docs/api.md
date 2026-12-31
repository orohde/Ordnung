# REST-API

[English](api.en.md)

Alles, was die Oberfläche kann, geht auch per REST-API unter `/api/`. Die Oberfläche selbst nutzt nichts anderes. Anfragen und Antworten sind JSON.

**Vollständige Beschreibung:** Ordnung! liefert unter **`/api/docs`** eine ausprobierbare Übersicht aller Endpunkte mit Parametern und Antworten, maschinenlesbar unter `/api/openapi.json`. Wer im Browser angemeldet ist, kann dort direkt Anfragen abschicken. Die Seite ist auch unter *Einstellungen → Verbindungen* verlinkt.

## Anmelden mit API-Schlüssel

Unter **Einstellungen → Verbindungen** (nur für Administratoren) legst du benannte Schlüssel an – am besten einen je Programm – und kopierst ihn. Programme schicken ihn bei jeder Anfrage als Bearer-Token mit:

```bash
curl -H "Authorization: Bearer DEIN_SCHLÜSSEL" https://ordnung.example.org/api/documents?q=versicherung
```

- Jeder Schlüssel hat ein **Recht**: *Lesen und schreiben* handelt **wie ein Administrator**, *Nur lesen* sieht alle Bereiche, ändert aber nichts (alles außer GET wird mit 403 abgewiesen, Admin-Bereiche wie Posteingang oder Benutzer bleiben zu).
- *Andere App* ist für eine Schwester-App wie Wissen!, die Aufstellungen von Mappen sowie Fristen und Verträge anzeigt. Der Schlüssel darf nur im Namen einer Person handeln, die die App im Kopf `X-Ordnung-User: <Benutzername>` mitschickt, und bekommt genau deren Rechte – auf wenigen Wegen: lesen `GET /api/mappen`, `/api/mappen/aufstellung`, `/api/fristen`, `/api/vertraege`, `/api/haushalte`, `/api/felder/vorlagen`, `/api/documents` (Liste) und `/api/documents/{id}/felder`; schreiben `PUT /api/documents/{id}/felder`, `POST /api/documents/{id}/felder/ki`, `POST /api/vertraege/ordner`, und `PUT /api/haushalte` nur für eine Person, die hier Administrator ist. Dateien, Verschieben, Löschen und alle Einstellungen bleiben zu; ohne bekannten Namen gibt es 403. Der Schlüssel gehört auf den Server der anderen App, nie in einen Browser.
- Gespeichert wird nur ein Hash; der Schlüssel wird genau einmal angezeigt. **Neu erzeugen** macht den alten sofort ungültig, **Löschen** sperrt das Programm aus. Die Liste zeigt, wann ein Schlüssel zuletzt benutzt wurde.
- Ohne Schlüssel bleibt die API nur mit einer Anmeldung im Browser (Sitzungs-Cookie) nutzbar.
- Der eine Schlüssel aus früheren Versionen wird beim Update zum benannten Schlüssel „API“ mit Schreibrecht; er gilt unverändert weiter. Auch `ORDNUNG_API_TOKEN` wird beim ersten Start einmal so übernommen, danach kann die Variable aus der Compose-Datei raus.

## Für KI-Assistenten (MCP)

Der MCP-Zugang ist bei einer frischen Installation aus; ein Administrator schaltet ihn unter *Einstellungen → Verbindungen* ein. Der Endpunkt `/api/mcp` spricht das Model Context Protocol (Streamable HTTP) und nimmt denselben Schlüssel als `Authorization: Bearer <Schlüssel>`.

Werkzeuge: Bereiche, Ordner, Tags, Mappen und Papierkorb auflisten, suchen (mit Bereich, Ordner, Tags, Zeitraum), Dokument mit erkanntem Text lesen, Tags setzen oder ändern, Felder lesen und setzen (`get_fields`, `set_fields`), Titel und Datum ändern, verschieben, Mappe anlegen, in den Papierkorb legen und zurückholen. Mit einem Administrator-Schlüssel zusätzlich: Posteingang ansehen, einsortieren oder beiseitelegen, Absender auflisten. Ein Schlüssel mit Leserecht bekommt keine schreibenden Werkzeuge angeboten. Endgültig gelöscht wird über MCP nichts, und Einstellungen (Benutzer, Sicherheit, Ablage, Regeln) bleiben der Oberfläche vorbehalten.

## Upload vom Telefon (WebDAV)

Für Kurzbefehle, WebDAV-Apps und den Finder gibt es eine eigene Tür unter `/dav/`. Sie nimmt nur
Dateien an (PDF, Fotos inkl. HEIC, docx, txt; Fotos werden zu PDFs) und legt sie in den Posteingang.
Sie zeigt nichts von dem, was dort liegt, und kann nichts lesen, ändern oder löschen.

Angemeldet wird mit einem **Upload-Schlüssel** (Einstellungen → Verbindungen), nicht mit einem
API-Schlüssel: als Passwort mit beliebigem Benutzernamen oder als `Authorization: Bearer <Schlüssel>`.
Ein Upload-Schlüssel öffnet nur diese Tür; einer pro Person reicht für alle ihre Geräte. Kommt die Datei ohne Namen (`PUT /dav/`) oder ohne bekannte Endung, erkennt die Tür PDF und Fotos am Inhalt und vergibt den Namen selbst. Hat er einen Bereich, schlägt der Posteingang diesen vor.

```bash
curl -T Brief.pdf -H "Authorization: Bearer $UPLOAD_KEY" https://ordnung.example/dav/Brief.pdf
```

Verwaltet werden die Schlüssel unter `GET /api/dav`, `POST /api/dav/keys`, `PATCH`/`DELETE /api/dav/keys/{id}`
und `POST /api/dav/keys/{id}/renew` (nur Admin).

## Die wichtigsten Endpunkte

Dokumente haben eine `id` (die Kurz-ID aus dem Dateinamen). Bereiche heißen wie ihre Ordner (`oliver`, `gemeinsam` …), Ordner sind Pfade darunter (`Versicherungen/Cosmos/KFZ`).

| Methode | Pfad | Wofür |
|---|---|---|
| GET | `/api/version` | Version, ohne Anmeldung |
| GET | `/api/status` | Anzahl Dokumente, Stand der Texterkennung, letzter Scan |
| GET | `/api/pruefung` | Archivprüfung: letzter Lauf und Befunde (`state` = `ok`, `bad` oder `never`), nur für Administratoren |
| POST | `/api/pruefung` | Jetzt prüfen, im Hintergrund; liest nur |
| POST | `/api/pruefung/{id}/stimmt` | Den jetzigen Stand eines Befunds als richtig übernehmen; keine Datei wird geändert |
| GET | `/api/areas` | Bereiche mit Anzeigenamen und Rechten |
| GET | `/api/tree?areas=oliver,gemeinsam` | Ordnerbaum mit Anzahl |
| GET | `/api/documents` | Liste und Suche, Parameter siehe unten |
| GET | `/api/documents/{id}` | Ein Dokument mit Titel, Datum, Ordner, Tags |
| GET | `/api/documents/{id}/file` | Die Datei selbst (PDF) |
| GET | `/api/documents/{id}/successor` | Das Dokument, das dieses beim Bearbeiten oder Stempeln ersetzt hat (für Programme, die sich die alte ID gemerkt haben) |
| GET | `/api/documents/{id}/text` | Erkannter Text |
| PATCH | `/api/documents/{id}` | Titel und Datum ändern, `{"title": "…", "date": "2026-11-09"}`; benennt die Datei um |
| POST | `/api/documents/{id}/move` | Verschieben, `{"folder": "Versicherungen/HUK", "area": "gemeinsam"}` (`area` freiwillig) |
| POST | `/api/documents/{id}/trash` | In den Papierkorb |
| PUT | `/api/documents/{id}/tags` | Tags setzen, `{"tags": ["Steuer 2026"]}` |
| POST | `/api/tags/change` | Tags für viele, `{"ids": […], "add": […], "remove": […]}` |
| GET | `/api/tags` | Alle Tags mit Anzahl |
| GET | `/api/felder/vorlagen` | Vorlagen (Vertrag, Kaufbeleg, Rechnung) mit Feldern und Typen |
| GET | `/api/documents/{id}/felder` | Felder eines Dokuments: `{"vorlage", "werte", "quelle", "zusatz"}`; `quelle` je Feld `hand` oder `ki` (ungeprüft) |
| PUT | `/api/documents/{id}/felder` | Felder setzen, `{"vorlage": "vertrag", "werte": {"betrag": "39,95 €", "ende": "31.12.2027"}}`; Werte werden vereinheitlicht (`39.95`, `2027-12-31`), ungültige mit 400 abgelehnt |
| POST | `/api/documents/{id}/felder/bestaetigen` | KI-Werte bestätigen, `{"felder": ["anbieter"]}` oder ohne Inhalt alle |
| POST | `/api/documents/{id}/felder/ki` | Felder von der KI vorschlagen lassen (nur wenn die KI eingeschaltet ist) |
| GET | `/api/mappen` | Mappen; `/api/mappen/download?name=…&format=pdf` holt eine als PDF oder ZIP |
| GET | `/api/mappen/aufstellung?name=…` | Mappe als Tabelle: je Dokument die Felder, darunter die Summen der Beträge; `&format=csv` als Tabellendatei (Semikolon, Dezimalkomma) |
| GET | `/api/fristen?tage=180` | Fristen je Haushalt aus den Feldern: letzter Tag zum Kündigen, Vertragsende, offene Rechnungen (ohne Tag „Bezahlt“), Garantieende |
| GET | `/api/vertraege[?nur=versicherungen]` | Verträge je Haushalt (je Vertrag das neueste Dokument mit Vorlage „Vertrag“) mit Summe pro Jahr; bei Versicherungen auch die Ordner ohne Vertragsdaten |
| POST | `/api/vertraege/ordner` | Versicherungsordner als „kein Vertrag“ ausblenden (`kein_vertrag: false` zeigt ihn wieder); `POST /api/documents/{id}/felder/ki?vorlage=vertrag&nur_vorschlag=true` liefert einen KI-Vorschlag, ohne etwas zu speichern |
| GET/PUT | `/api/haushalte` | Haushalte: welche Bereiche zusammengehören (Ändern nur Administratoren) |
| POST | `/api/altablage` | In die Altablage oder zurück, `{"ids": […]}` bzw. `{"folder": "…"}`, `{"restore": true}` |
| GET | `/api/inbox` | Posteingang mit Vorschlägen |
| POST | `/api/inbox/upload` | Dateien in den Posteingang, `{"files": [{"name": "scan.pdf", "data": "<base64>"}], "combine": false}` |
| GET | `/api/inbox/ai-prompts` | Die gespeicherten Anweisungen für „KI fragen“ (für alle mit Posteingang) |
| POST | `/api/inbox/{key}/ai` | KI nach Ordner, Titel, Datum und Bereich fragen, `{"prompt": "Standard"}`; freie `instructions` nur für Administratoren |
| POST | `/api/inbox/{key}/file` | Ablegen, `{"area": "oliver", "folder": "…", "title": "…", "date": "2026-11-09", "tags": []}` |
| POST | `/api/rescan` | Ordner jetzt neu einlesen |
| GET | `/api/doppel` | Wahrscheinliche Duplikate im Archiv (gleiche Zahlen, je Bereich), Paare `a`/`b` mit `score`; `/api/status` nennt die Anzahl unter `duplikate` |
| POST | `/api/doppel/kein-doppel` | Ein Paar ausblenden, `{"a": "<sha256>", "b": "<sha256>"}` |
| GET | `/api/events` | Änderungen als Server-Sent Events, siehe unten |

### Liste und Suche: `GET /api/documents`

| Parameter | Bedeutung |
|---|---|
| `q` | Suchbegriffe, alle müssen vorkommen; `#tag` filtert nach Tag, `feld:wert` nach einem Feld (`vertragsnummer:123`, `anbieter:telekom`, `ende:2027`; Leerzeichen als `_`) |
| `folder`, `recursive` | Ordner und ob Unterordner dazugehören; eine Suche ohne `folder` geht immer über das ganze Archiv |
| `areas` | Bereiche, mit Komma getrennt; ohne: alle erlaubten |
| `tags` | Tags, mit Komma getrennt, alle müssen passen |
| `date_from`, `date_to` | Zeitraum nach Dokumentdatum, beide Tage eingeschlossen; `2026`, `2026-03` oder `2026-03-15` |
| `alt` | `true` sucht auch in der Altablage |
| `sort`, `desc` | `date` (Standard), `title`, `area` oder `relevance` (beste Treffer zuerst, nur bei einer Suche); `desc=false` dreht die Richtung |
| `limit`, `offset` | Seitenweise holen, Standard 500 |

Antwort: `{"total": 42, "items": [{"id": "a3f9c1", "title": "…", "date": "2026-10-01", "area": "oliver", "folder": "…", "tags": […], "snippet": "…"}]}`

## Änderungen mitbekommen: `GET /api/events`

Ein Strom im Format [Server-Sent Events](https://developer.mozilla.org/de/docs/Web/API/Server-sent_events). Nach jeder Änderung – aus der Oberfläche, über die API, über MCP oder weil ein Scan neue Dateien gefunden hat – kommt ein Ereignis `change` mit den betroffenen Themen:

```
event: change
data: {"topics": ["docs"], "origin": "…"}
```

Themen: `docs` (Archiv, Ordner, Tags, Papierkorb), `inbox` (Posteingang), `settings` (Einstellungen). Das Ereignis nennt nie ein Dokument – wer es bekommt, lädt mit seinen eigenen Rechten nach. `origin` ist der Wert des Kopfes `X-Client-Id` der auslösenden Anfrage (die Oberfläche erkennt so ihre eigenen Änderungen). `resync` heißt: es sind Ereignisse verloren gegangen (Neustart, lange weg), alles neu laden. Alle 20 Sekunden kommt ein Kommentar `: ping`, damit Proxys die Verbindung nicht schließen.

```bash
curl -N -H "Authorization: Bearer $KEY" https://ordnung.example.org/api/events
```

## Beispiele

Neueste fünf Dokumente mit „Versicherung“:

```bash
curl -s -H "Authorization: Bearer $ORDNUNG_KEY" \
  "https://ordnung.example.org/api/documents?q=versicherung&limit=5" | jq '.items[] | {date, title, folder}'
```

PDF in den Posteingang legen:

```bash
curl -s -H "Authorization: Bearer $ORDNUNG_KEY" -H "Content-Type: application/json" \
  -d "{\"files\": [{\"name\": \"rechnung.pdf\", \"data\": \"$(base64 -i rechnung.pdf)\"}]}" \
  https://ordnung.example.org/api/inbox/upload
```

Dokument holen:

```bash
curl -s -H "Authorization: Bearer $ORDNUNG_KEY" -o dokument.pdf \
  https://ordnung.example.org/api/documents/a3f9c1/file
```

## Fehler

Fehler kommen als HTTP-Status mit `{"detail": "…"}`: `401` nicht angemeldet oder falscher Schlüssel, `403` keine Rechte im Bereich, `404` nicht gefunden, `409` Konflikt (z. B. Datei gibt es am Ziel schon), `422` ungültige Parameter.
