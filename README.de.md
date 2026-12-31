<p align="center"><img src="docs/logo.svg" width="120" alt="Ordnung!-Logo"></p>

<h1 align="center">Ordnung!</h1>

<p align="center"><b>Ein Dokumentenarchiv für Familien und kleine Haushalte: Ordner, die man versteht, und eine Suche, die wirklich findet.</b><br>
Selbst gehostet · Open Source (AGPL-3.0) · Deutsch, Englisch, Französisch, Italienisch</p>

<p align="center"><a href="https://worldgate.de/ordnung/"><b>Website</b></a> · <a href="https://worldgate.de/ordnung/handbuch/">Handbuch</a> · <a href="https://worldgate.de/ordnung/api/">REST-API</a> · <i>English: <a href="README.md">README.md</a></i></p>

![Archiv mit Ordnerbaum, Liste und Vorschau](docs/screenshots/de/01-archiv.jpg)

## Warum noch ein Dokumentenarchiv?

Die meisten Dokumentenverwaltungen bauen auf Tags und Filter. Das ist mächtig, aber die meisten Menschen werden damit nicht warm. **Ordnung!** dreht es um: **Ordner sind die Wahrheit.** Ein Dokument liegt dort, wo man es suchen würde (`Versicherungen › Nordlicht › Wohngebäude`), als ganz normale PDF auf der Platte. Ordnung! liest diese Ordner, macht alles durchsuchbar und hilft beim Einsortieren neuer Post. Ist die App aus, bleibt das Archiv trotzdem lesbar, im Finder, im Explorer oder per SMB, auch in zwanzig Jahren.

## Was es kann

- **Eine Startseite, die sagt, was wartet.** Wie viele Briefe im Posteingang liegen und für wie viele schon ein Platz vorgeschlagen ist, dazu die neuesten Dokumente und ein Suchfeld – das Erste nach dem Anmelden.
- **Eine Anmeldung für die Familie (wahlweise).** Neben Benutzer und Passwort meldet Ordnung! auch über [Pocket ID](https://pocket-id.org) oder einen anderen OpenID-Connect-Anbieter an – per Passkey, derselbe für alle eigenen Apps. Siehe [Anmelden von außen](#anmeldung-von-außen).
- **Ein Baum für die ganze Familie.** Jede Person, der Haushalt oder ein Haus ist ein *Bereich*, also ein Hauptordner. Jeder sieht alle Bereiche, die er lesen darf, in einem gemeinsamen Baum. Rechte gibt es je Bereich: *lesen* oder *lesen + schreiben*. Ein Bereich muss niemandem gehören, „Haus Lindenweg“ hat einfach Mitglieder.
- **Volltextsuche** über Titel, Ordner und den Text jeder Seite, auch bei Scans (Tesseract-OCR, Deutsch und Englisch). Halbe Wörter und kleine Tippfehler finden trotzdem. `#tag` filtert nach Tags.
- **Posteingang mit Vorschlägen.** Scanner-Ordner werden beobachtet. Neue Dokumente warten im Posteingang mit Vorschlag für Ordner, Titel und Datum. Die Vorschläge kommen aus Regeln, aus dem Unterordner im Eingang oder auf Wunsch von einer KI (Claude, Ollama oder ein OpenAI-kompatibler Server). Abgelegt wird nichts ohne dich. Jede Person mit Schreibrecht sieht den Posteingang für ihre Bereiche und kann dort die KI fragen.
- **Regeln für Menschen.** Ordnung! erkennt Absender an der Web- oder Mail-Adresse im Brief und fragt nach dem Ablegen: *„Post von Nordlicht Versicherung künftig nach Versicherungen › Nordlicht › Wohngebäude?“* Eine Ampel zeigt, wie zuverlässig eine Regel auf dem vorhandenen Archiv ist.
- **E-Mail-Eingang.** PDFs an eine eigene Adresse schicken oder weiterleiten, auch vom Handy. Ordnung! holt sie per IMAP ab, nimmt PDF-Anhänge und die Mail selbst (als eigene PDF, gesetzt wie im Mailprogramm; neben Anhängen nur, wenn ihr Text mehr als ein, zwei Zeilen hat), nur Mails von Adressen, die bei einem Benutzer hinterlegt sind, und belegt den Bereich dieser Person vor.
- **Hochladen vom Handy.** Mit der iPhone-Kamera fotografieren, mehrere Seiten werden eine PDF, HEIC wird automatisch umgewandelt. Läuft als Web-App auf dem Home-Bildschirm. Aus jeder App schickt *Teilen → In Ordnung!* Dateien in den Posteingang: fertiger Kurzbefehl für iPhone, iPad und Mac ([Download und Anleitung](https://worldgate.de/ordnung/handbuch/#upload)) oder eine beliebige WebDAV-App. Die Upload-Tür unter `/dav/` nimmt nur an, mit eigenem Schlüssel je Person. *Teilen* und *Drucken* in der Vorschau geben ein Dokument weiter.
- **PDF-Editor.** Formulare ausfüllen, Text, Haken, Datum und die gespeicherte Unterschrift einsetzen oder ein Dokument mit frei wählbarem Datum als „Bezahlt“ stempeln, einzelne Seiten drehen oder löschen – im Editor oder mit einem Klick aus der Vorschau. Gespeichert wird ins Dokument selbst (die alte Fassung kommt in den Papierkorb, *Rückgängig* direkt danach); *Duplizieren* legt stattdessen eine Kopie an, praktisch für wiederkehrende Formulare.
- **Mappen.** Dokumente aus vielen Ordnern sammeln, etwa *Steuererklärung 2026*, ohne sie zu verschieben. Eine Mappe lässt sich als ZIP oder als eine zusammengefügte PDF für den Steuerberater herunterladen.
- **Steuer-Sammlung.** Unter *Einstellungen → Steuer* Steuerfälle anlegen (z. B. „Max & Lena“ aus den Bereichen Gemeinsam, Max und Lena, „Mama“ aus ihrem Bereich). Jedes Jahr bekommt jeder Fall automatisch eine Mappe *Steuer 2026 · …*. Ordnung! schlägt großzügig vor, was steuerlich relevant sein könnte (nach Ordner, Stichworten wie Arbeitskosten oder Jahressteuerbescheinigung und auf Wunsch per KI), sortiert nach Bereichen wie Handwerker, Versicherungen, Bank. Du sagst Ja oder Nein, ein Nein kommt nicht wieder. Bescheinigungen aus dem Folgejahr („für das Jahr 2026“) zählen zum richtigen Jahr. Der ZIP-Download hat einen Ordner pro Bereich. *Steuer erledigt* lässt die Mappe verschwinden, zurückholen geht jederzeit.
- **Ordner im Baum.** Die Ordnerstruktur gilt für alle Bereiche. Administratoren legen Ordner und Unterordner über „+“ oder per Rechtsklick an (auf iPad und iPhone lange drücken), benennen sie um oder verschieben sie. Alles darin zieht in allen Bereichen mit, und die Regeln werden angepasst. Leere Ordner lassen sich löschen.
- **Duplikate.** Ein zweimal gescanntes Blatt ist jedes Mal eine andere Datei, darum vergleicht Ordnung! die Zahlen darauf: Beträge, Daten, Nummern. Der Posteingang sagt, wenn etwas schon abgelegt aussieht; *Duplikate* oben listet wahrscheinliche Paare im Archiv, mit Textvergleich und beiden Dokumenten nebeneinander, die gemeinsam scrollen. Eines löschen oder das Paar als *Kein Duplikat* markieren.
- **Prüfung des Archivs.** Einmal am Tag (einstellbar) liest Ordnung! jedes Dokument vollständig und vergleicht es mit einem eigenen Verzeichnis. So fällt auf, wenn eine Datei verschwindet oder still beschädigt wird. Verschobenes und der Papierkorb zählen nicht als Verlust, Änderungen von außen erscheinen als Hinweis. Die Prüfung liest nur, repariert wird nichts. Neue Befunde meldet sie auf Wunsch per ntfy.
- **Tags, Papierkorb, Ziehen und Ablegen.** Dokumente auf Ordner ziehen verschiebt sie, auf Mappen ziehen verknüpft sie. Gelöschtes bleibt 30 Tage im Papierkorb (einstellbar).
- **Altablage.** Alte Unterlagen, die man nicht mehr braucht, aber behalten will: einzeln, ordnerweise oder „alles älter als X Jahre“ nach `<bereich>/Altablage/`. Im Baum stehen sie abseits, die Suche findet sie nur auf Wunsch, Zurückholen stellt den alten Ordner wieder her.
- **REST-API** für alles, was die Oberfläche kann: benannte Schlüssel (lesen oder lesen und schreiben) unter *Einstellungen → Verbindungen*, Anleitung in [docs/api.md](docs/api.md), alle Endpunkte ausprobierbar unter `/api/docs`.
- **Für KI-Assistenten (MCP):** Unter `/api/mcp` kann ein Assistent wie Claude suchen, Dokumente lesen und – mit Schreibrecht – Tags setzen, umbenennen, verschieben und den Posteingang einsortieren. Einschalten unter *Einstellungen → Verbindungen*, bei frischer Installation aus.
- **Umzug aus Paperless-ngx** mit einem Import-Planer.
- **Deine Farbe.** Jedes Konto wählt seine Akzentfarbe unter *Einstellungen → Allgemein* – Mandarine als Vorgabe, neun weitere zur Wahl, gleich in allen Programmen der [Familien-Suite](https://worldgate.de/familie/).

<table>
<tr><td><img src="docs/screenshots/de/04-posteingang.jpg" alt="Posteingang mit Ordnervorschlag"></td><td><img src="docs/screenshots/de/06-editor.jpg" alt="PDF-Editor mit Stempel und Unterschrift"></td></tr>
<tr><td><img src="docs/screenshots/de/03-mappe.jpg" alt="Mappe Steuererklärung 2026"></td><td><img src="docs/screenshots/de/02-suche.jpg" alt="Volltextsuche"></td></tr>
<tr><td><img src="docs/screenshots/de/09-startseite.jpg" alt="Startseite mit wartender Post und den neuesten Dokumenten"></td><td><img src="docs/screenshots/de/11-pocketid-anmeldung.jpg" alt="Anmeldeseite mit dem Knopf für Pocket ID"></td></tr>
</table>

## Schnellstart mit Docker

```yaml
services:
  ordnung:
    image: ghcr.io/orohde/ordnung:latest
    container_name: ordnung
    restart: unless-stopped
    ports:
      - "8440:8000"
    volumes:
      - ./archiv:/archiv        # die Dokumentordner – hier legt Ordnung! neue Dokumente ab
      - ./data:/data            # Index, Einstellungen, Konten
      - ./eingang:/eingang      # optional: Scanner- bzw. Eingangsordner
```

```bash
docker compose up -d
```

Dann `http://localhost:8440` öffnen. Beim ersten Aufruf legst du dort den ersten Administrator an (nur aus dem Heimnetz möglich), danach richtest du unter **Einstellungen → Ablage** Archiv- und Eingangsordner ein. Alles Weitere – Benutzer, Texterkennung, Heimnetz, API-Schlüssel, E-Mail-Eingang, KI – stellst du in der App ein, nicht in der Compose-Datei.

Das Image gibt es für `linux/amd64` und `linux/arm64` (Raspberry Pi, Apple Silicon).

Unter **Unraid** installierst du es über den Reiter *Apps* (Vorlagen-Repo [orohde/unraid-templates](https://github.com/orohde/unraid-templates)).

### Einstellungen

Eingestellt wird in der App. In die Compose-Datei gehören nur Ordner, Port und, falls nötig, Benutzer:

| Variable | Standard | Bedeutung |
|---|---|---|
| `PUID` / `PGID` / `UMASK` | `99` / `100` / `0002` | Benutzer, Gruppe und umask, als die die App läuft, wenn der Container als root startet; frisch angelegte leere Ordner bekommt dieser Benutzer (bei `--user` ohne Wirkung) |
| `TZ` | `UTC` | Zeitzone, z. B. `Europe/Berlin` |
| `VERSIONSPRUEFUNG` | an | `0` schaltet die tägliche Frage nach neuen Versionen dauerhaft ab (siehe unten) |
| `ORDNUNG_TRUSTED_PROXIES` | private Netze | Von welchen Adressen `X-Forwarded-For` geglaubt wird, durch Komma getrennt (IP oder Netz, z. B. `10.10.20.50`). Am besten die Adresse des Reverse Proxys eintragen (siehe unten) |
| `ORDNUNG_MAX_UPLOAD_MB` | `300` | Größte Anfrage in MB (ein Upload mehrerer Dateien kommt als eine Anfrage); größere bekommen 413 |

Diese älteren Variablen gelten nur noch als Vorgabe für eine frische Installation; sobald in der App etwas gespeichert ist, zählt die App:

| Variable | jetzt in der App unter |
|---|---|
| `ORDNUNG_ADMIN_USER` / `ORDNUNG_ADMIN_PASSWORD` | Einrichtungsseite beim ersten Aufruf (die Variablen legen das Konto nur an, solange es keins gibt) |
| `ORDNUNG_API_TOKEN` | *Einstellungen → Verbindungen* (wird einmal übernommen) |
| `ORDNUNG_OCR`, `ORDNUNG_OCR_LANG`, `ORDNUNG_OCR_MAX_PAGES`, `ORDNUNG_RESCAN_MINUTES`, `ORDNUNG_TEXT_WORKERS` | *Einstellungen → System* |
| `ORDNUNG_INTERNAL_NETWORKS` | *Einstellungen → Sicherheit → Heimnetz* |
| `ORDNUNG_OIDC_ISSUER`, `ORDNUNG_OIDC_CLIENT_ID`, `ORDNUNG_OIDC_CLIENT_SECRET` | *Einstellungen → Sicherheit → Anmeldung über Pocket ID* |
| `ORDNUNG_STARTER` | – (`0` verhindert Ordnervorlage und Startregeln beim allerersten Start) |

### Neue Versionen

Einmal am Tag fragt Ordnung! bei `version.worldgate.de`, ob es eine neue Version gibt. Gibt es eine, sehen Admins oben einen Knopf mit Anleitung zum Aktualisieren. Übertragen werden dabei nur der Name der App, die installierte Version und die Installationsart (z. B. Docker), keine Kennung, keine Dokumente und keine Namen. Gespeichert werden dort nur Tagessummen, keine IP-Adressen. Daraus sehen wir, wie viele Installationen ungefähr laufen. Abschalten lässt sich das unter *Einstellungen → Über* oder dauerhaft mit `VERSIONSPRUEFUNG=0`.

### Anmeldung von außen

**Anmeldung über Pocket ID (oder einen anderen OpenID-Connect-Anbieter):** unter *Einstellungen → Sicherheit* Adresse, Client-ID und Secret eintragen und die dort angezeigte Rücksprungadresse (`https://<host>/api/oidc/callback`) beim Anbieter hinterlegen. Ein Konto mit gleichem Benutzernamen wird verknüpft, das eines Administrators oder eines schon anderswo verknüpften erst, nachdem hier dessen Passwort eingegeben wurde. Unbekannte bekommen ein einfaches Konto ohne Bereiche oder – abschaltbar – gar keins. Benutzer und Passwort gehen immer weiter, so kommt man auch hinein, wenn der Anbieter ausfällt.

Ordnung! erkennt, ob eine Anmeldung aus dem Heimnetz oder von außen kommt, auch hinter einem Reverse Proxy. `X-Forwarded-For` zählt dabei nur, wenn die Verbindung von einem vertrauenswürdigen Proxy kommt (`ORDNUNG_TRUSTED_PROXIES`, sonst jede Adresse aus einem privaten Netz), und dann der rechte Eintrag, den nicht der Besucher selbst geschrieben hat. Unter *Einstellungen → Sicherheit* lässt sich der Zugang von außen auf Konten mit zweitem Faktor beschränken (Authenticator-App, dazu zehn einmalige Wiederherstellungscodes). Jede Anmeldung von außen, gesperrte Konten und Änderungen am zweiten Faktor meldet Ordnung! auf Wunsch per [ntfy](https://ntfy.sh). Sitzungen liegen auf dem Server: Abmelden, Passwort ändern oder *Alle anderen abmelden* unter *Mein Konto* beenden sie wirklich. Nach fünf Fehlversuchen pausiert ein Konto eine Minute, danach doppelt so lange bis höchstens 15 Minuten, getrennt gezählt für innen und außen.

### E-Mail-Eingang

Ein eigenes Postfach anlegen (etwa `eingang@example.org`) und unter *Einstellungen → E-Mail-Eingang* IMAP-Server, Benutzer und Passwort eintragen. Bei den Benutzern unter *E-Mail-Adressen* hinterlegen, von welchen Adressen sie schicken (mehrere mit Komma). Ordnung! holt jede Minute ab und legt die PDF-Anhänge in den Posteingang, auch aus weitergeleiteten Mails. Die Mail selbst kommt als eigene PDF dazu, gesetzt wie im Mailprogramm (Formatierung und Bilder bleiben; Bilder aus dem Netz nur von öffentlichen Adressen) – immer, wenn es keinen Anhang gibt, sonst nur, wenn er mehr als ein, zwei Zeilen hat; was nicht gebraucht wird, verwirft man im Posteingang. Der Bereich ist der des Absenders, einstellbar unter *Mails gehören zu*. Mails von fremden Adressen, ohne Text und PDF oder mit gefälschtem Absender (laut `Authentication-Results` des Mailservers) wandern im Postfach nach `Abgelehnt` und werden nach 7 Tagen gelöscht (einstellbar, 0 = sofort). Angenommene liegen danach in `Abgelegt`.

## Demo ausprobieren

`tools/demo/make_demo.py` baut eine Installation mit einer erfundenen Familie, erfundenen Firmen und Briefen. Die Screenshots oben stammen daraus:

```bash
python tools/demo/make_demo.py /tmp/ordnung-demo --lang de
ORDNUNG_ARCHIVE=/tmp/ordnung-demo/archiv ORDNUNG_DATA=/tmp/ordnung-demo/data \
ORDNUNG_ADMIN_USER=demo ORDNUNG_ADMIN_PASSWORD=demo1234 python -m ordnung
python tools/demo/make_demo.py /tmp/ordnung-demo --lang de --setup http://localhost:8000
```

## Wie gespeichert wird

```
archiv/
  max/Gesundheit/Ärzte/2026-02-14_Privatrechnung_8f2c1a.pdf
  familie/Banken/Sparkasse Musterstadt/Kontoauszüge/2026-03-31_Kontoauszug März 2026_3ebe93.pdf
  haus/Versicherungen/Nordlicht/Wohngebäude/2026-01-12_Versicherungsschein Wohngebäude_a41b07.pdf
```

Dateinamen folgen dem Muster `Datum_Titel_ID`. Die ID ist der Anfang der SHA-256-Prüfsumme, so fallen identische Dateien auf; ein zweiter Scan desselben Blatts wird an den Zahlen darauf erkannt. SQLite ist nur ein Index und lässt sich jederzeit aus den Ordnern neu aufbauen. Tags, Mappen, Regeln und Konten liegen als kleine JSON-Dateien im Datenordner.

## Entwicklung

```bash
python -m venv .venv && .venv/bin/pip install pakete/*.whl -e '.[dev]'
.venv/bin/python -m pytest -q
ORDNUNG_ARCHIVE=./archiv ORDNUNG_DATA=./data ORDNUNG_ADMIN_PASSWORD=test1234 .venv/bin/python -m ordnung
```

Was die App mit ihren Schwestern gemeinsam hat (Konten, Anmeldung, API-Schlüssel, Einstellungen), kommt als Paket [Fundament](https://github.com/orohde/Fundament) und liegt in `pakete/`.

Python · FastAPI · SQLite FTS5 · pypdfium2 · Tesseract · PDF.js · pdf-lib · SAP Fundamental Styles. Die Oberfläche braucht keinen Build-Schritt.

## Lizenz

[GNU Affero General Public License v3.0](LICENSE). Freie Software, keine Kaufversion. Mehr unter [worldgate.de](https://worldgate.de).
