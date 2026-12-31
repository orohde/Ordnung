<p align="center"><img src="docs/logo.svg" width="120" alt="Ordnung! logo"></p>

<h1 align="center">Ordnung!</h1>

<p align="center"><b>A document archive for families and small households – folders you already understand, a search that actually finds things.</b><br>
Self-hosted · open source (AGPL-3.0) · German, English, French, Italian</p>

<p align="center"><a href="https://worldgate.de/en/ordnung-en/"><b>Website</b></a> · <a href="https://worldgate.de/en/ordnung-en/manual/">Manual</a> · <a href="https://worldgate.de/en/ordnung-en/api/">REST API</a> · <i>Deutsch: <a href="README.de.md">README.de.md</a></i></p>

![Archive with folder tree, list and preview](docs/screenshots/en/01-archiv.jpg)

## Why another document archive?

Most document managers are built around tags and filters. That is powerful – and most people never warm to it. **Ordnung!** turns it around: **the folders are the truth.** A document lives where you would look for it (`Insurance › Nordlicht › Buildings`), as a normal PDF on your disk. Ordnung! reads those folders, makes everything searchable and helps you file new post. Switch the app off and your archive is still perfectly readable via Finder, Explorer or SMB – in twenty years too.

## Features

- **One tree for the whole family.** Each person, the household or a house is an *area* (a top folder). Everyone sees all areas they may read in a single merged tree; rights are *read* or *read + write* per area. Areas do not need to belong to anyone – “House Linden Lane” simply has members.
- **A start page that says what is waiting.** How many letters are in the inbox and how many already have a suggested place, the newest documents and one search field – the first thing you see after signing in.
- **One sign-in for the family (optional).** Next to user name and password, Ordnung! can sign people in through [Pocket ID](https://pocket-id.org) or any other OpenID Connect provider – with a passkey, the same one for all your self-hosted apps. See [Signing in from outside](#signing-in-from-outside).
- **Full-text search** over title, folder and the text of every page, scans included (Tesseract OCR, German and English). Partial words and small typos still match. `#tag` filters by tag.
- **Inbox with suggestions.** Scanner folders are watched; new documents wait in the inbox with a suggested folder, title and date. Suggestions come from rules, from the inbox subfolder, or – if you like – from an AI (Claude, Ollama or any OpenAI-compatible server). Nothing is filed without you. Everyone who may write sees the inbox for their own areas and can ask the AI there.
- **Rules for humans.** Ordnung! recognises senders by the web or mail address in the letter and asks after filing: *“Post from Nordlicht Insurance → Insurance › Nordlicht › Buildings from now on?”* – with a traffic light that shows how reliable a rule is on your existing archive.
- **Mail inbox.** Send or forward PDFs to an address of their own, from the phone too. Ordnung! collects them via IMAP, takes PDF attachments and the mail itself (as a PDF of its own, laid out as in a mail program; beside attachments only if its text is more than a line or two), only from addresses stored with a user, and presets that person's area.
- **Upload from the phone.** Take photos with the iPhone camera; several pages become one PDF, HEIC is converted automatically. Works as a home-screen web app. From any app, *Share → In Ordnung!* sends files into the inbox: a ready-made shortcut for iPhone, iPad and Mac ([download and guide](https://worldgate.de/en/ordnung-en/manual/#upload)), or any WebDAV app. The upload door at `/dav/` only takes deliveries, with a key of its own per person. *Share* and *Print* in the preview hand a document on.
- **PDF editor.** Fill in forms, add text, ticks, the date and your stored signature, or stamp a document “Paid” with a date of your choice, rotate or delete single pages – in the editor or with one click from the preview. Changes are saved into the document itself (the old version goes to the trash, *Undo* right afterwards); *Duplicate* saves a copy instead, handy for recurring forms.
- **Collections.** Gather documents from many folders – *Tax return 2026* – without moving them. Download a collection as ZIP or as one merged PDF for your tax advisor.
- **Folders in the tree.** The folder structure is shared by all areas. Administrators create folders and subfolders via “+” or a right click (a long press on iPad and iPhone), rename or move them – everything inside moves along in every area, and the rules follow. Empty folders can be deleted.
- **Duplicates.** A page scanned twice is a different file every time, so Ordnung! compares the numbers on it – amounts, dates, reference numbers. The inbox says when something looks already filed; *Duplicates* at the top lists likely pairs in the archive with the texts compared and both documents side by side, scrolling together. Delete one, or mark the pair *Not a duplicate*.
- **Archive check.** Once a day (configurable) Ordnung! reads every document in full and compares it with a register of its own, so you notice when a file vanishes or is silently damaged. Moved documents and the trash do not count as a loss, changes made elsewhere appear as a note. The check only reads and repairs nothing. New findings can be sent via ntfy.
- **Tags, trash, drag and drop.** Drag documents onto folders to move them, onto collections to link them. Deleted documents stay in the trash for 30 days (configurable).
- **Fields.** A document can carry values beside its tags – as a contract (provider, contract number, amount, notice period, end), a purchase receipt (seller, item, price, warranty) or an invoice, plus fields of your own. German input such as “12,99 €” or “31.12.2026” is understood, the search finds `vertragsnummer:123` or `anbieter:telekom`, and the AI can propose the values (marked until you confirm them).
- **Old files.** Papers you no longer need but want to keep: one by one, a whole folder or “everything older than X years” go to `<area>/Altablage/`. The tree keeps them apart, the search finds them only on request, taking them back restores the old folder.
- **REST API** for everything the UI does: named keys (read or read and write) under *Settings → Connections*, guide in [docs/api.en.md](docs/api.en.md), every endpoint to try out at `/api/docs`.
- **For AI assistants (MCP):** at `/api/mcp` an assistant such as Claude can search, read documents and – with the write right – set tags, rename, move and file the inbox. Switch it on under *Settings → Connections*; off in a fresh installation.
- **Moving from Paperless-ngx** is supported with an import planner.
- **Your colour.** Every account picks its accent colour under *Settings → General* – tangerine by default, nine more to choose from, the same in all apps of the [family suite](https://worldgate.de/en/family/).

<table>
<tr><td><img src="docs/screenshots/en/04-posteingang.jpg" alt="Inbox with a suggested folder"></td><td><img src="docs/screenshots/en/06-editor.jpg" alt="PDF editor with stamp and signature"></td></tr>
<tr><td><img src="docs/screenshots/en/03-mappe.jpg" alt="Collection 'Tax return 2026'"></td><td><img src="docs/screenshots/en/02-suche.jpg" alt="Full-text search"></td></tr>
<tr><td><img src="docs/screenshots/en/09-startseite.jpg" alt="Start page with waiting post and the newest documents"></td><td><img src="docs/screenshots/en/11-pocketid-anmeldung.jpg" alt="Sign-in page with the button for Pocket ID"></td></tr>
</table>

## Quick start with Docker

```yaml
services:
  ordnung:
    image: ghcr.io/orohde/ordnung:latest
    container_name: ordnung
    restart: unless-stopped
    ports:
      - "8440:8000"
    volumes:
      - ./archiv:/archiv        # your document folders – Ordnung! files new documents here
      - ./data:/data            # index, settings, accounts
      - ./eingang:/eingang      # optional: scanner / inbox folders
```

```bash
docker compose up -d
```

Open `http://localhost:8440`. On the first visit you create the first administrator there (only from the home network), then set up your archive and inbox folders under **Settings → Storage**. Everything else – users, text recognition, home network, API key, mail inbox, AI – is set in the app, not in the compose file.

The image is built for `linux/amd64` and `linux/arm64` (Raspberry Pi, Apple silicon).

On **Unraid**, install it from the *Apps* tab (template repository [orohde/unraid-templates](https://github.com/orohde/unraid-templates)).

### Settings

Settings live in the app. The compose file only needs folders, port and, if necessary, the user:

| Variable | Default | Meaning |
|---|---|---|
| `PUID` / `PGID` / `UMASK` | `99` / `100` / `0002` | user, group and umask the app runs as when the container starts as root; fresh empty folders are handed over to that user (ignored with `--user`) |
| `TZ` | `UTC` | time zone, e.g. `Europe/Berlin` |
| `VERSIONSPRUEFUNG` | on | `0` switches the daily check for new versions off for good (see below) |
| `ORDNUNG_TRUSTED_PROXIES` | private ranges | Which addresses may report the client address via `X-Forwarded-For`, comma-separated (IP or network, e.g. `10.10.20.50`). Best set to your reverse proxy's address (see below) |
| `ORDNUNG_MAX_UPLOAD_MB` | `300` | Largest request in MB (an upload of several files arrives as one request); larger ones get 413 |

These older variables now only give the defaults for a fresh installation; once something is saved in the app, the app wins:

| Variable | now in the app under |
|---|---|
| `ORDNUNG_ADMIN_USER` / `ORDNUNG_ADMIN_PASSWORD` | setup page on the first visit (the variables only create the account while there is none) |
| `ORDNUNG_API_TOKEN` | *Settings → Connections* (taken over once) |
| `ORDNUNG_OCR`, `ORDNUNG_OCR_LANG`, `ORDNUNG_OCR_MAX_PAGES`, `ORDNUNG_RESCAN_MINUTES`, `ORDNUNG_TEXT_WORKERS` | *Settings → System* |
| `ORDNUNG_INTERNAL_NETWORKS` | *Settings → Security → Home network* |
| `ORDNUNG_OIDC_ISSUER`, `ORDNUNG_OIDC_CLIENT_ID`, `ORDNUNG_OIDC_CLIENT_SECRET` | *Settings → Security → Sign-in through Pocket ID* |
| `ORDNUNG_STARTER` | – (`0` skips the folder template and starter rules on the very first start) |

### New versions

Once a day Ordnung! asks `version.worldgate.de` whether a new version exists. If so, admins see a button at the top with update instructions. Only the app name, the installed version and the kind of installation (e.g. Docker) are sent: no identifier, no documents, no names. The service keeps daily totals only, no IP addresses. That tells us roughly how many installations are running. Switch it off under *Settings → About*, or for good with `VERSIONSPRUEFUNG=0`.

### Signing in from outside

**Sign-in through Pocket ID (or any OpenID Connect provider):** under *Settings → Security* enter the provider address, client ID and secret, and register the callback address shown there (`https://<host>/api/oidc/callback`) at the provider. An account with the same user name is linked; an administrator's, or one linked to another provider before, only after its password has been entered here. Unknown people get a plain account without areas, or none if you turn that off. User name and password always keep working, so you still get in when the provider is down.

Ordnung! knows whether a sign-in comes from the home network or from outside, also behind a reverse proxy. `X-Forwarded-For` only counts when the connection comes from a trusted proxy (`ORDNUNG_TRUSTED_PROXIES`, otherwise any address from a private range), and then the rightmost entry the visitor did not write themselves. Under *Settings → Security* you can allow access from outside only for accounts with a second factor (authenticator app, with ten one-time recovery codes), and have every sign-in from outside, locked accounts and changes to the second factor reported via [ntfy](https://ntfy.sh). Sessions are kept on the server: signing out, changing the password or *Sign out all others* under *My account* really ends them. After five failed attempts an account is paused for a minute, doubling up to 15 minutes, counted separately for inside and outside.

### Mail inbox

Create a mailbox of its own (say `inbox@example.org`) and enter IMAP server, user and password under *Settings → Mail inbox*. With each user, list the addresses they send from under *E-mail addresses* (several separated by commas). Ordnung! collects every minute and puts the PDF attachments into the inbox, forwarded mails included. The mail itself comes along as a PDF of its own, laid out as in a mail program (formatting and pictures kept; pictures on the web are fetched only from public addresses) – always when there is no attachment, otherwise only when it is more than a line or two; what is not needed is dismissed in the inbox. The area is the sender's, adjustable under *Mails belong to*. Mails from unknown addresses, with neither text nor PDF or a forged sender (according to the mail server's `Authentication-Results`) are moved to `Abgelehnt` in the mailbox and deleted after 7 days (configurable, 0 = at once). Taken mails end up in `Abgelegt`.

## Try the demo

`tools/demo/make_demo.py` builds an installation with an invented family, invented companies and letters (the screenshots above come from it):

```bash
python tools/demo/make_demo.py /tmp/ordnung-demo --lang en
ORDNUNG_ARCHIVE=/tmp/ordnung-demo/archiv ORDNUNG_DATA=/tmp/ordnung-demo/data \
ORDNUNG_ADMIN_USER=demo ORDNUNG_ADMIN_PASSWORD=demo1234 python -m ordnung
python tools/demo/make_demo.py /tmp/ordnung-demo --lang en --setup http://localhost:8000
```

## How it stores things

```
archiv/
  max/Health/Doctors/2026-02-14_Private invoice_8f2c1a.pdf
  familie/Banking/Sample Savings Bank/Statements/2026-03-31_Account statement March 2026_3ebe93.pdf
  haus/Insurance/Nordlicht/Buildings/2026-01-12_Buildings insurance policy_a41b07.pdf
```

File names follow `date_title_id`; the id is the start of the file's SHA-256, so identical files are recognised; second scans of the same page are found by the numbers on them. SQLite is only an index and can be rebuilt from the folders at any time. Tags, fields, collections, rules and accounts live as small JSON files in the data folder.

## Development

```bash
python -m venv .venv && .venv/bin/pip install pakete/*.whl -e '.[dev]'
.venv/bin/python -m pytest -q
ORDNUNG_ARCHIVE=./archiv ORDNUNG_DATA=./data ORDNUNG_ADMIN_PASSWORD=test1234 .venv/bin/python -m ordnung
```

What the app shares with its sister apps (accounts, sign-in, API keys, settings) comes as the package [Fundament](https://github.com/orohde/Fundament), which lies in `pakete/`.

Python · FastAPI · SQLite FTS5 · pypdfium2 · Tesseract · PDF.js · pdf-lib · SAP Fundamental Styles. No build step for the web UI.

## License

[GNU Affero General Public License v3.0](LICENSE). Free software, no paid edition. More at [worldgate.de](https://worldgate.de).
