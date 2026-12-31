# REST API

[Deutsch](api.md)

Everything the interface does is also available through the REST API under `/api/`. The interface itself uses nothing else. Requests and responses are JSON.

**Full reference:** Ordnung! serves an interactive overview of every endpoint with parameters and responses at **`/api/docs`**, machine-readable at `/api/openapi.json`. When you are signed in in the browser, you can send requests right there. The page is also linked under *Settings → Connections*.

## Signing in with an API key

Under **Settings → Connections** (administrators only) you create named keys – best one per program – and copy it. Programs send it with every request as a bearer token:

```bash
curl -H "Authorization: Bearer YOUR_KEY" https://ordnung.example.org/api/documents?q=insurance
```

- Every key has a **right**: *Read and write* acts **like an administrator**, *Read only* sees every area but changes nothing (anything but GET is refused with 403, admin areas such as the inbox or users stay shut).
- *Other app* is for a sister app such as Wissen! that shows the Aufstellung of a Mappe as well as deadlines and contracts. The key acts only on behalf of a person the app names in the header `X-Ordnung-User: <user name>` and gets exactly that person's rights – on a few routes: reading `GET /api/mappen`, `/api/mappen/aufstellung`, `/api/fristen`, `/api/vertraege`, `/api/haushalte`, `/api/felder/vorlagen`, `/api/documents` (list) and `/api/documents/{id}/felder`; writing `PUT /api/documents/{id}/felder`, `POST /api/documents/{id}/felder/ki`, `POST /api/vertraege/ordner`, and `PUT /api/haushalte` only for a person who is an administrator here. Files, moving, deleting and all settings stay closed; without a known name the answer is 403. The key belongs on the other app's server, never in a browser.
- Only a hash is stored; the key is shown exactly once. **Renew** disables the old secret at once, **Delete** locks the program out. The list shows when a key was last used.
- Without a key the API can only be used with a browser sign-in (session cookie).
- The single key of earlier versions becomes the named key "API" with the write right on update and keeps working unchanged. `ORDNUNG_API_TOKEN`, too, is taken over like this once on first start; after that the variable can go from the compose file.

## For AI assistants (MCP)

MCP access is off in a fresh installation; an administrator switches it on under *Settings → Connections*. The endpoint `/api/mcp` speaks the Model Context Protocol (streamable HTTP) and takes the same key as `Authorization: Bearer <key>`.

Tools: list areas, folders, tags, Mappen and the trash, search (by area, folder, tags, date range), read a document with its recognised text, set or change tags, read and set fields (`get_fields`, `set_fields`), change title and date, move, create a Mappe, put into the trash and restore. With an administrator key also: view the inbox, file or set aside items, list senders. A read-only key is offered no writing tool. Nothing is deleted for good through MCP, and settings (users, security, storage, rules) are left to the interface.

## Upload from the phone (WebDAV)

Shortcuts, WebDAV apps and the Finder have a door of their own at `/dav/`. It only takes files in
(PDF, photos incl. HEIC, docx, txt; photos become PDFs) and puts them into the inbox. It shows nothing
of what waits there and can read, change or delete nothing.

Sign in with an **upload key** (Settings → Connections), not an API key: as the password with any user
name, or as `Authorization: Bearer <key>`. An upload key opens only this door. If it has an area, the
inbox suggests that area.

```bash
curl -T Letter.pdf -H "Authorization: Bearer $UPLOAD_KEY" https://ordnung.example/dav/Letter.pdf
```

The keys are managed at `GET /api/dav`, `POST /api/dav/keys`, `PATCH`/`DELETE /api/dav/keys/{id}` and
`POST /api/dav/keys/{id}/renew` (admins only).

## Main endpoints

Documents have an `id` (the short ID from the file name). Areas are named like their folders (`oliver`, `gemeinsam` …), folders are paths below them (`Insurance/Car`).

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/version` | Version, no sign-in needed |
| GET | `/api/status` | Number of documents, text recognition progress, last scan |
| GET | `/api/pruefung` | Archive check: last run and findings (`state` = `ok`, `bad` or `never`), administrators only |
| POST | `/api/pruefung` | Check now, in the background; it only reads |
| POST | `/api/pruefung/{id}/stimmt` | Take the present state of a finding as correct; no file is changed |
| GET | `/api/areas` | Areas with display names and rights |
| GET | `/api/tree?areas=oliver,gemeinsam` | Folder tree with counts |
| GET | `/api/documents` | List and search, parameters below |
| GET | `/api/documents/{id}` | One document with title, date, folder, tags |
| GET | `/api/documents/{id}/file` | The file itself (PDF) |
| GET | `/api/documents/{id}/successor` | The document that replaced this one when it was edited or stamped (for programs that kept the old id) |
| GET | `/api/documents/{id}/text` | Recognised text |
| PATCH | `/api/documents/{id}` | Change title and date, `{"title": "…", "date": "2026-11-09"}`; renames the file |
| POST | `/api/documents/{id}/move` | Move, `{"folder": "Insurance/Home", "area": "gemeinsam"}` (`area` optional) |
| POST | `/api/documents/{id}/trash` | Into the trash |
| PUT | `/api/documents/{id}/tags` | Set tags, `{"tags": ["Tax 2026"]}` |
| POST | `/api/tags/change` | Tags for many, `{"ids": […], "add": […], "remove": […]}` |
| GET | `/api/tags` | All tags with counts |
| GET | `/api/felder/vorlagen` | Templates (contract, purchase receipt, invoice) with their fields and types |
| GET | `/api/documents/{id}/felder` | A document's fields: `{"vorlage", "werte", "quelle", "zusatz"}`; `quelle` per field `hand` or `ki` (unchecked) |
| PUT | `/api/documents/{id}/felder` | Set fields, `{"vorlage": "vertrag", "werte": {"betrag": "39,95 €", "ende": "31.12.2027"}}`; values are normalised (`39.95`, `2027-12-31`), invalid ones refused with 400 |
| POST | `/api/documents/{id}/felder/bestaetigen` | Confirm AI values, `{"felder": ["anbieter"]}` or empty for all |
| POST | `/api/documents/{id}/felder/ki` | Let the AI propose fields (only with the AI switched on) |
| GET | `/api/mappen` | Binders; `/api/mappen/download?name=…&format=pdf` fetches one as PDF or ZIP |
| GET | `/api/mappen/aufstellung?name=…` | A Mappe as a table: each document's fields, the amounts summed up; `&format=csv` as a spreadsheet file (semicolons, decimal comma) |
| GET | `/api/fristen?tage=180` | Deadlines per household from the fields: last day to cancel, contract end, open bills (without the tag "Bezahlt"), warranty end |
| GET | `/api/vertraege[?nur=versicherungen]` | Contracts per household (the newest document with the template "Vertrag" per contract) with the yearly total; for insurance also the folders without contract data |
| POST | `/api/vertraege/ordner` | Hide an insurance folder as "no contract" (`kein_vertrag: false` shows it again); `POST /api/documents/{id}/felder/ki?vorlage=vertrag&nur_vorschlag=true` returns an AI proposal without storing anything |
| GET/PUT | `/api/haushalte` | Households: which areas belong together (changing: administrators only) |
| POST | `/api/altablage` | Into the old files or back, `{"ids": […]}` or `{"folder": "…"}`, `{"restore": true}` |
| GET | `/api/inbox` | Inbox with suggestions |
| POST | `/api/inbox/upload` | Files into the inbox, `{"files": [{"name": "scan.pdf", "data": "<base64>"}], "combine": false}` |
| GET | `/api/inbox/ai-prompts` | The saved instructions for *Ask AI* (for everyone with an inbox) |
| POST | `/api/inbox/{key}/ai` | Ask the AI for folder, title, date and area, `{"prompt": "Standard"}`; free `instructions` for administrators only |
| POST | `/api/inbox/{key}/file` | File it, `{"area": "oliver", "folder": "…", "title": "…", "date": "2026-11-09", "tags": []}` |
| POST | `/api/rescan` | Read the folders again now |
| GET | `/api/doppel` | Likely duplicates in the archive (same numbers, per area), pairs `a`/`b` with `score`; `/api/status` gives the count as `duplikate` |
| POST | `/api/doppel/kein-doppel` | Hide a pair, `{"a": "<sha256>", "b": "<sha256>"}` |
| GET | `/api/events` | Changes as Server-Sent Events, see below |

### List and search: `GET /api/documents`

| Parameter | Meaning |
|---|---|
| `q` | Search words, all must occur; `#tag` filters by tag, `field:value` by a field (`vertragsnummer:123`, `anbieter:telekom`, `ende:2027`; spaces as `_`) |
| `folder`, `recursive` | Folder and whether subfolders count; a search without `folder` always covers the whole archive |
| `areas` | Areas, comma-separated; without: all allowed ones |
| `tags` | Tags, comma-separated, all must match |
| `date_from`, `date_to` | Date range by document date, both days included; `2026`, `2026-03` or `2026-03-15` |
| `alt` | `true` searches the old files, too |
| `sort`, `desc` | `date` (default), `title`, `area` or `relevance` (best hits first, searches only); `desc=false` reverses |
| `limit`, `offset` | Paging, default 500 |

Response: `{"total": 42, "items": [{"id": "a3f9c1", "title": "…", "date": "2026-10-01", "area": "oliver", "folder": "…", "tags": […], "snippet": "…"}]}`

## Following changes: `GET /api/events`

A stream in the [Server-Sent Events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events) format. After every change – from the web interface, the API, MCP, or a scan that found new files – an event `change` names the topics affected:

```
event: change
data: {"topics": ["docs"], "origin": "…"}
```

Topics: `docs` (archive, folders, tags, trash), `inbox`, `settings`. An event never names a document – whoever receives it reloads with their own rights. `origin` is the `X-Client-Id` header of the request that caused it (so the web interface recognises its own changes). `resync` means events were lost (restart, long absence): reload everything. Every 20 seconds a comment `: ping` keeps proxies from closing the connection.

```bash
curl -N -H "Authorization: Bearer $KEY" https://ordnung.example.org/api/events
```

## Examples

Newest five documents mentioning "insurance":

```bash
curl -s -H "Authorization: Bearer $ORDNUNG_KEY" \
  "https://ordnung.example.org/api/documents?q=insurance&limit=5" | jq '.items[] | {date, title, folder}'
```

Put a PDF into the inbox:

```bash
curl -s -H "Authorization: Bearer $ORDNUNG_KEY" -H "Content-Type: application/json" \
  -d "{\"files\": [{\"name\": \"invoice.pdf\", \"data\": \"$(base64 -i invoice.pdf)\"}]}" \
  https://ordnung.example.org/api/inbox/upload
```

Fetch a document:

```bash
curl -s -H "Authorization: Bearer $ORDNUNG_KEY" -o document.pdf \
  https://ordnung.example.org/api/documents/a3f9c1/file
```

## Errors

Errors come as an HTTP status with `{"detail": "…"}`: `401` not signed in or wrong key, `403` no rights in the area, `404` not found, `409` conflict (e.g. the file already exists at the target), `422` invalid parameters.
