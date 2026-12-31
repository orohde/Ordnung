/* Ordnung! – web UI (vanilla JS, Fundamental Styles) */
'use strict';

// ------------------------------------------------------------------ i18n

const I18N = {
  de: {
    'login.user': 'Benutzer', 'login.pass': 'Passwort', 'login.submit': 'Anmelden',
    'login.error': 'Anmeldung fehlgeschlagen.', 'app.logout': 'Abmelden',
    'search.placeholder': 'Suchen …', 'list.recursive': 'mit Unterordnern',
    'list.empty': 'Keine Dokumente.', 'list.more': 'Mehr laden',
    'col.date': 'Datum', 'col.title': 'Titel', 'col.area': 'Bereich', 'sort.by': 'Nach {col} sortieren', 'home.tip': 'Zur Startansicht: alle Ordner, ohne Suche und Filter',
    'sh.ph': 'Suchen – Titel, Text, #Tag oder Feld:Wert …', 'sh.go': 'Los', 'sh.wait': '{n} Briefe warten.', 'sh.wait1': 'Ein Brief wartet.', 'sh.placed.all': 'Für alle steht schon ein Platz bereit.', 'sh.placed': 'Für {n} steht schon ein Platz bereit.', 'sh.claim.look': 'Magst du einmal draufschauen?', 'sh.done': 'Alles abgelegt.', 'sh.claim': 'Was suchst du?', 'sh.morning': 'Guten Morgen, {name}.', 'sh.day': 'Hallo, {name}.', 'sh.evening': 'Guten Abend, {name}.', 'sh.hello': 'Hallo.', 'sh.docs': 'Dokumente', 'sh.inbox': 'im Posteingang', 'sh.dupes': 'mögliche Duplikate', 'sh.newest': 'Neueste Dokumente', 'sh.all': 'Alle Dokumente →', 'sh.none': 'Noch keine Dokumente.', 'sh.areas': 'Ablage', 'sh.area.n': '{n} Dokumente', 'sh.inbox.all': 'alle {n} →', 'sh.sugg': 'Vorschlag: {place}', 'sh.look': 'Ansehen',
    'sort.best': 'Beste Treffer zuerst', 'sort.best.tip': 'Suchergebnisse nach Übereinstimmung statt nach Datum ordnen – Treffer im Titel stehen oben',
    'pv.open': 'Öffnen', 'pv.download': 'Herunterladen',
    'dav.title': 'Upload vom Telefon (WebDAV)', 'dav.hint': 'Ein Kurzbefehl auf dem iPhone, eine WebDAV-App oder der Finder legt Dateien in den Posteingang. Die Tür nimmt nur an: Sie zeigt nichts, was im Eingang liegt, und kann nichts lesen, ändern oder löschen. Ein Upload-Schlüssel öffnet nur diese Tür, nicht die API; einer pro Person reicht für alle ihre Geräte. Fotos werden wie beim Hochladen zu PDFs.',
    'dav.url': 'Adresse', 'dav.login': 'Anmeldung', 'dav.login.how': 'Benutzer beliebig, Passwort = Upload-Schlüssel. Oder Kopfzeile „Authorization: Bearer <Schlüssel>“.',
    'dav.name.ph': 'Name der Person, z. B. Oliver', 'dav.add': 'Schlüssel anlegen', 'dav.area': 'Bereich', 'dav.area.none': 'Bereich: offen lassen',
    'dav.fresh': 'Das ist der neue Upload-Schlüssel. Jetzt kopieren und im Kurzbefehl oder in der App als Passwort eintragen – er wird nur einmal gezeigt.',
    'dav.none': 'Noch kein Upload-Schlüssel: Die Tür ist zu.', 'dav.used': '{n} Datei(en), zuletzt {when}', 'dav.unused': 'noch nichts hochgeladen',
    'dav.renew.q': 'Neuen Schlüssel für „{name}“ erzeugen? Der bisherige geht dann sofort nicht mehr.', 'dav.del.q': 'Schlüssel „{name}“ löschen? Wer ihn nutzt, kann dann nichts mehr in den Eingang legen.',
    'pv.share': 'Teilen', 'pv.share.tip': 'Weiterleiten, drucken oder sichern – über das Teilen-Menü des Geräts',
    'pv.share.again': 'Jetzt teilen', 'pv.share.fail': 'Teilen ging nicht: {err}', 'pv.print': 'Drucken',
    'pv.none': 'Für diesen Dateityp gibt es keine Vorschau.',
    'pv.loading': 'Lade Seiten …', 'pv.page': 'Seite {n} von {total}', 'pv.pages': '{n} Seiten',
    'pv.bottom': 'Lesebereich unten anzeigen', 'pv.right': 'Lesebereich rechts anzeigen',
    'pv.lay.bottom': 'Unten', 'pv.lay.right': 'Rechts', 'pv.trash': 'Löschen', 'pv.meta': 'Titel und Datum ändern', 'pv.gofolder': 'Im Ordnerbaum zeigen',
    'mp.title': 'Mappen', 'mp.new': 'Neue Mappe', 'mp.new.q': 'Name der neuen Mappe (z. B. Steuererklärung 2026):',
    'auf.btn': 'Aufstellung', 'auf.title': 'Aufstellung: {name}', 'auf.csv': 'Als CSV', 'auf.all': 'Alle Dokumente',
    'auf.with': 'mit „{tag}“', 'auf.without': 'ohne „{tag}“', 'auf.date': 'Datum', 'auf.doc': 'Dokument',
    'auf.sum': 'Summe', 'auf.sum.n': 'Summe ({n} von {m} mit Betrag)', 'auf.empty': 'In dieser Mappe liegt noch nichts.',
    'auf.nofields': 'keine Felder', 'auf.nocols': 'Noch hat kein Dokument dieser Mappe Felder. „Per KI ausfüllen“ liest Rechnungsnummer, Leistung und Betrag heraus.',
    'auf.ki': '{n} ohne Felder: per KI ausfüllen', 'auf.ki.ask': 'Die KI liest {n} Dokument(e) und füllt ihre Felder aus. Das kostet ein paar Cent. Weiter?',
    'auf.ki.busy': 'KI liest {i} von {n} …', 'auf.ki.done': '{n} ausgefüllt – bitte prüfen, KI-Werte sind farbig markiert.',
    'auf.ki.fail': '{n} ging nicht: {err}', 'auf.ki.tip': 'Von der KI gelesen, noch nicht bestätigt',
    'mp.zip': 'ZIP herunterladen', 'mp.pdf': 'Als eine PDF', 'mp.linked': 'verknüpft', 'mp.in': 'liegt in',
    'mp.out': 'Aus der Mappe nehmen', 'mp.added': '{n} Dokument(e) in „{name}“ aufgenommen.', 'mp.removed': 'Aus „{name}“ genommen.',
    'mp.rename': 'Bearbeiten …', 'mp.edit': 'Mappe bearbeiten', 'mp.delete': 'Mappe auflösen',
    'mp.name': 'Name', 'mp.name.ph': 'z. B. Steuererklärung 2026', 'mp.area': 'Gehört zu',
    'mp.area.hint': 'Sehen kann die Mappe nur, wer diesen Bereich lesen darf. Hineinlegen darf, wer dort schreiben darf.',
    'mp.delete.q': 'Mappe „{name}“ auflösen? Die Dokumente bleiben, wo sie sind, sie verlieren nur das Etikett.',
    'mp.empty': 'Noch keine Mappe. Mit + anlegen, dann Dokumente darauf ziehen.',
    'set.steuer': 'Steuer', 'stx.done': 'Steuer erledigt', 'stx.props': 'Vorschläge ({n})', 'stx.props0': 'Vorschläge',
    'stx.intro': 'Ein Steuerfall ist eine Steuererklärung. Er sammelt aus den gewählten Bereichen, und jedes Jahr bekommt er eine eigene Mappe. Ordnung! schlägt großzügig vor, du sagst Ja oder Nein.',
    'stx.add': '+ Steuerfall', 'stx.ki': 'KI sucht zusätzlich nach Belegen',
    'stx.ki.hint': 'Nur wenn die KI unter „KI“ eingeschaltet ist. Sie sieht nur Dokumente, die keine Regel vorgeschlagen hat, jedes einmal.',
    'stx.closed': 'Erledigte Jahre', 'stx.closed.none': 'Noch kein Jahr abgeschlossen.', 'stx.reopen': 'Zurückholen',
    'stx.name': 'Name', 'stx.name.ph': 'z. B. Max & Lena', 'stx.areas': 'Sammelt aus', 'stx.owner': 'Mappe gehört zu',
    'stx.remove': 'Entfernen', 'stx.addyear': 'Jahr hinzufügen', 'stx.addyear.btn': 'Anlegen',
    'stx.addyear.open': 'Offen: {years}', 'stx.addyear.ok': 'Mappe „{name}“ angelegt.',
    'stx.saved': 'Gespeichert.', 'stx.closed.line': '{year} · {name}: {n} Dokument(e), erledigt am {date}',
    'stx.dlg.title': 'Vorschläge für {name}', 'stx.dlg.hint': 'Ja legt das Dokument in die Mappe, Nein schlägt es nicht wieder vor. Die Dokumente bleiben, wo sie sind.',
    'stx.all': 'Alle übernehmen', 'stx.ai': 'KI suchen lassen', 'stx.ai.busy': 'KI sucht …',
    'stx.ai.done': '{n} Dokument(e) geprüft, {neu} neue Vorschläge.', 'stx.ai.more': ' Noch {offen} offen, nochmal klicken.',
    'stx.declined': 'Abgelehnt', 'stx.close': 'Fertig', 'stx.yes': 'Ja', 'stx.no': 'Nein', 'stx.undo': 'Doch wieder vorschlagen',
    'stx.none': 'Keine offenen Vorschläge.', 'stx.src.ki': 'KI', 'stx.src.regel': 'Regel', 'stx.to': 'gehört zu',
    'stx.done.q': 'Steuer {year} für „{name}“ erledigt? Die Mappe verschwindet aus der Liste, die Dokumente bleiben, wo sie sind. Unter Einstellungen → Steuer lässt sie sich zurückholen.',
    'stx.done.ok': 'Steuer {year} abgeschlossen.', 'stx.reopened': 'Mappe ist wieder da.',
    'st.trash': 'Papierkorb', 'st.trash.days': 'Endgültig löschen nach', 'st.trash.unit': 'Tagen',
    'st.trash.hint': 'Gelöschte Dokumente liegen im Papierkorb (.papierkorb im Archiv). Nach dieser Frist löscht Ordnung! sie einmal am Tag endgültig. 0 heißt: nie.',
    'tr.rule': 'Dokumente werden {n} Tage nach dem Löschen endgültig entfernt (einstellbar unter Einstellungen → Ablage).',
    'tr.rule0': 'Der Papierkorb wird nie automatisch geleert (einstellbar unter Einstellungen → Ablage).',
    'tr.left': 'noch {n} Tag(e)', 'tr.today': 'wird heute entfernt',
    'dp.short': 'Duplikate', 'dp.title': 'Mögliche Duplikate',
    'dp.intro': 'Dokumente, die wahrscheinlich dasselbe Blatt sind (zweimal eingescannt): Fast alle Zahlen darauf – Beträge, Daten, Nummern – stimmen überein. Verglichen wird nur innerhalb eines Bereichs, PDFs und Bilder untereinander, Word-Dateien nur mit Word-Dateien. Gelöschtes landet im Papierkorb.',
    'dp.empty': 'Keine möglichen Duplikate gefunden.', 'dp.same': '{n} % gleiche Zahlen', 'dp.samefile': 'identische Datei',
    'dp.keep': 'Kein Duplikat', 'dp.back': '← Liste', 'dp.sync': 'gemeinsam scrollen',
    'dp.summary': '{both} von {all} Zahlen gleich · nur links: {a} · nur rechts: {b}', 'dp.trash': 'Löschen', 'dp.trashed': '„{title}“ liegt im Papierkorb.', 'dp.loading': 'Suche läuft …', 'dp.nopreview': 'Für diese Dateiart gibt es hier keine Vorschau. Der Text steht oben, „Ansehen“ öffnet die Datei.', 'dp.gone': 'Dieses Dokument ist nicht mehr im Archiv, etwa schon gelöscht. Die Liste wird neu geladen.',
    'ib.similar': 'vielleicht Duplikat', 'ib.similar.long': 'Sieht aus wie ein schon abgelegtes Dokument ({n} % gleiche Zahlen):',
    'tr.link': '🗑 Papierkorb', 'tr.title': 'Papierkorb', 'tr.deleted': 'Gelöscht', 'tr.from': 'Lag in',
    'tr.intro': 'Gelöschte Dokumente. „Wiederherstellen“ legt ein Dokument an seinen alten Platz zurück.',
    'acc.lang': 'Sprache', 'acc.lang.hint': 'Gilt für dieses Konto auf allen Geräten.',
    "st.template": "Ordnervorlage",
    "st.template.add": "Ordner anlegen …",
    "st.template.hint": "Legt rund 40 übliche Haushaltsordner an (Banken, Versicherungen, Gesundheit …). Vorhandene bleiben, wie sie sind. Einzelne Ordner legst du im Ordnerbaum des Archivs über ⋯ an, benennst sie um oder löschst sie.",
    "set.general": "Allgemein",
    "set.connections": "Verbindungen",
    "set.about": "Über",
    "gen.theme": "Farbschema",
    "gen.theme.system": "Auto (wie das System)",
    "gen.theme.light": "Hell",
    "gen.theme.dark": "Dunkel",
    "gen.theme.hint": "Gilt für diesen Browser. Der Knopf oben in der Leiste schaltet ebenfalls um.",
    "gen.accent": "Farbe",
    "gen.accent.hint": "Die Farbe der Leiste, der Startseite und der Auswahl. Gilt für dieses Konto auf allen Geräten.",
    "gen.accent.std": "Standard der App",
    "gen.accent.sonne": "Sonnengelb",
    "gen.accent.mandarine": "Mandarine",
    "gen.accent.koralle": "Koralle",
    "gen.accent.lagune": "Lagune",
    "gen.accent.himmel": "Himmelblau",
    "gen.accent.lavendel": "Lavendel",
    "gen.accent.limette": "Limette",
    "gen.accent.salbei": "Salbei",
    "gen.accent.sand": "Sand",
    "gen.accent.schiefer": "Schiefer",
    "acc.pw": "Passwort",
    "acc.new.hint": "Mindestlänge: {min} Zeichen. Andere Geräte werden danach abgemeldet.",
    "st.archive.q": "Archivordner auf {path} umstellen? Ordnung! liest danach diesen Ordner ein.",
    "st.ref.q": "Lernbestand auf {path} umstellen?",
    "ml.auth.label": "Gefälschte Absender ablehnen",
    "ml.auth.hint": "Verlässt sich auf die Prüfung des Mailservers (SPF, DKIM, DMARC).",
    "usr.resettotp.label": "Zweiten Faktor zurücksetzen",
    "usr.resettotp.hint": "Wenn das Telefon verloren ist. Das Konto richtet ihn danach neu ein.",
    "ai.mcp.moved": "Den Zugang für KI-Assistenten (MCP) findest du unter",
    "ai.inboxauto.label": "Posteingang automatisch fragen",
    "ai.inboxauto.hint": "Fragt die KI von selbst, wenn weder eine Regel noch ein Eingangsordner weiterhilft.",
    "sec.nets.label": "Adressbereiche",
    "about.license": "Lizenz",
    "about.license.hint": "Freie Software: Du darfst Ordnung! nutzen, ändern und weitergeben. Wer eine geänderte Fassung für andere betreibt, muss deren Quelltext offenlegen.",
    "about.links": "Mehr dazu",
    "about.manual": "Anleitung",
    "about.source": "Quelltext",
    'tr.empty': 'Der Papierkorb ist leer.', 'tr.view': 'Ansehen', 'tr.restore': 'Wiederherstellen',
    'tr.restored': '„{title}“ liegt wieder in {folder}.',
    'fo.menu': 'Ordner bearbeiten', 'fo.new': 'Neuer Unterordner …', 'fo.newtop': 'Neuer Ordner …', 'fo.rename': 'Umbenennen oder verschieben …',
    'fo.delete': 'Ordner löschen', 'fo.new.q': 'Name des neuen Ordners in „{folder}“:', 'fo.newtop.q': 'Name des neuen Ordners:',
    'fo.rename.q': 'Neuer Name. Mit „/“ lässt sich der Ordner auch verschieben (z. B. Versicherungen/Cosmos/KFZ):',
    'fo.delete.q': 'Ordner „{folder}“ und seine leeren Unterordner löschen?', 'fo.notempty': 'Nur leere Ordner lassen sich löschen.',
    'fo.renamed': 'Umbenannt. {rules} Regel(n) angepasst.',
    'fm.rename': 'Umbenennen …', 'fm.move': 'Verschieben …', 'fm.rename.q': 'Neuer Name des Ordners:',
    'fm.move.q': 'Neuer Ort des Ordners als ganzer Pfad (z. B. Versicherungen/Cosmos/KFZ). Alles darin zieht mit, in allen Bereichen:',
    'fm.made': 'Ordner „{folder}“ angelegt.', 'tree.newfolder': 'Neuer Ordner',
    'op.trashed': '„{title}“ liegt im Papierkorb.', 'op.undo': 'Rückgängig', 'op.restored': 'Wiederhergestellt.',
    'op.moved': '{n} Dokument(e) nach „{folder}“ verschoben.', 'op.moved.fail': '{n} nicht verschoben: {err}',
    'op.drag': '{n} Dokument(e)',
    'tree.all': 'Alle Ordner', 'tree.root': 'Hauptordner', 'tree.expand': 'Alle aufklappen', 'tree.collapse': 'Alle zuklappen', 'list.search': 'Suche',
    'snd.tab': 'Absender', 'snd.tab.expert': 'Ordner (Experten)', 'snd.title': 'Absender',
    'snd.side': 'Wer dir schreibt und wohin die Post kommt. Ordnung! lernt beim Ablegen mit und fragt dich, ob es sich etwas merken soll.',
    'snd.intro': 'Wer dir schreibt und in welchem Ordner seine Post liegt.',
    'snd.search': 'Absender suchen …', 'snd.docs': '{n} Dok.', 'snd.rename': 'Umbenennen', 'snd.own': 'Das ist meine eigene Adresse',
    'snd.own.q': '„{name}“ ({domain}) ist eine eigene Adresse und soll nie als Absender gelten?',
    'snd.propose': 'Regel vorschlagen', 'snd.propose.none': 'Dafür findet Ordnung! kein eindeutiges Merkmal – Post von {name} sieht hier aus wie anderswo.',
    'snd.more': '+ {n} weitere Ordner', 'snd.none': 'Keine Absender gefunden.',
    'grade.green': 'sicher', 'grade.yellow': 'meistens', 'grade.red': 'rät oder weiß es nicht',
    'learn.q': 'Soll Ordnung! sich das merken? Künftig automatisch:<br><b>{label}</b> → <b>{folder}</b>',
    'learn.meta': 'Passt auf {n} abgelegte Dokumente in diesem Ordner und auf keine anderen.',
    'learn.meta0': 'Neuer Absender – bisher keine anderen Dokumente von ihm.',
    'learn.name': 'Absender heißt', 'learn.yes': 'Ja, künftig so', 'learn.no': 'Nein',
    'learn.done': 'Gemerkt: {label} → {folder}.', 'learn.examples': 'Zum Beispiel:',
    'src.learned': 'gelernt',
    'tags.title': 'Tags', 'tags.ph': 'Tag …', 'tags.new': '+ Tag', 'tags.add': 'Tag hinzufügen', 'tags.remove': 'Tag entfernen',
    'tags.clearsel': 'Auswahl aufheben', 'tags.selall': 'Alle auswählen', 'tags.sel': '{n} ausgewählt',
    'tags.filter': 'Tag', 'tags.done': '{n} Dokument(e) geändert.', 'tags.del': 'Tag entfernen',
    'status.docs': '{n} Dokumente', 'status.scan': 'eingelesen {t}', 'status.scanning': 'liest ein …',
    'count.of': '{n} von {total}', 'area.none': '(ohne)',
    'status.texts': 'Texte {done}/{total}',
    'upd.btn': 'Neue Version {v}', 'upd.title': 'Neue Version {v}',
    'upd.intro': 'Installiert ist Version {cur}. Deine Dokumente und Einstellungen bleiben beim Update erhalten – sie liegen in deinen Ordnern und im Datenordner, nicht im Container.',
    'upd.how': 'So aktualisierst du', 'upd.notes': 'Was ist neu', 'upd.release': 'Alle Änderungen ↗', 'upd.close': 'Schließen',
    'upd.unraid': 'Reiter Docker, beim Container auf „update ready“ klicken und „Apply update“ wählen.',
    'upd.syno': 'Container Manager → Image → beim Image von Ordnung! „Update verfügbar“ → Aktualisieren.',
    'upd.compose': 'im Ordner mit der compose.yml',
    'upd.card': 'Neue Versionen', 'upd.f.on': 'Einmal am Tag nach neuen Versionen sehen',
    'upd.f.hint': 'Ordnung! fragt dafür bei version.worldgate.de nach. Übertragen werden nur App-Name, installierte Version und Installationsart (z. B. Docker) – keine Kennung, keine Dokumente, keine Namen. Dort werden nur Tagessummen gezählt. Dauerhaft abschalten lässt es sich auch mit VERSIONSPRUEFUNG=0.',
    'upd.f.locked': 'Abgeschaltet über VERSIONSPRUEFUNG=0.', 'upd.check': 'Jetzt prüfen', 'upd.checked': 'Geprüft.',
    'upd.state.new': 'Version {v} ist verfügbar (installiert: {cur}).', 'upd.state.ok': 'Aktuell: Version {cur} (zuletzt geprüft am {d}).',
    'upd.state.never': 'Installiert: Version {cur}. Noch nicht geprüft.', 'upd.state.err': 'Die letzte Prüfung am {d} hat nicht geklappt (kein Internet?). Ordnung! versucht es morgen wieder.',
    'upd.state.off': 'Installiert: Version {cur}. Die Prüfung ist aus.',
    'set.title': 'Einstellungen', 'set.account': 'Mein Konto', 'set.users': 'Benutzer', 'set.system': 'System',
    'set.ai': 'KI', 'set.back': '← Zurück zum Archiv', 'set.storage': 'Ablage',
    'st.intro': 'Wo das Archiv liegt und aus welchen Ordnern neue Dokumente kommen. Zur Auswahl stehen die Ordner, die dem Container zur Verfügung stehen.',
    'st.inbox.note': 'Aktive Eingangsordner werden jede Minute gelesen (auch Unterordner). Neue Dokumente erscheinen im Posteingang und werden erst nach deiner Bestätigung abgelegt.',
    'ib.up': "⬆ Hochladen",
    'ib.up.title': "PDFs, Fotos (auch direkt mit der iPhone-Kamera) oder Word-Dateien in den Posteingang laden",
    'ib.up.combine.q': "{n} Dateien zu einem Dokument zusammenfassen, z. B. die Seiten eines Briefs?\n\nOK = ein Dokument, Abbrechen = jede Datei einzeln.",
    'ib.up.busy': "Lade {n} Datei(en) hoch …",
    'ib.up.done': "{n} Dokument(e) im Posteingang.",
    'st.area.new': "Neuer Bereich",
    'st.area.name.ph': "Kurzname, z. B. haus",
    'st.area.label.ph': "Anzeigename, z. B. Haus Musterweg",
    'st.area.add': "Bereich anlegen",
    'st.area.hint2': "Ein Bereich ist ein Hauptordner im Archiv und muss keinem Konto gehören. Wer ihn sehen oder befüllen darf, legst du danach unter Benutzer fest.",
    'st.area.added': "Bereich „{name}“ angelegt. Rechte vergibst du unter Einstellungen → Benutzer.",
    'st.area.del': "Leeren Bereich entfernen",
    'st.area.del.q': "Leeren Bereich „{name}“ entfernen?",
    'err.invalid area name': "Kurzname: Kleinbuchstaben, Ziffern, Punkt, Binde- oder Unterstrich.",
    'err.area exists': "Diesen Bereich gibt es schon.",
    'err.area contains documents': "In diesem Bereich liegen Dokumente, er lässt sich nicht entfernen.",
    "dm.menu": "Dokument-Menü",
    "dm.edit": "Eigenschaften bearbeiten …",
    "dm.open": "Öffnen",
    "dm.download": "Herunterladen",
    "dm.folder": "Im Ordnerbaum zeigen",
    "dm.trash": "In den Papierkorb",
    'alt.name': 'Altablage', 'alt.tip': 'Alte Unterlagen: ausgeblendet, aber jederzeit erreichbar',
    'alt.search': 'Altablage mitsuchen', 'alt.badge': 'Altablage',
    'alt.doc.to': 'In die Altablage', 'alt.doc.back': 'Aus der Altablage zurückholen',
    'alt.fo.to': 'Ordner in die Altablage …', 'alt.fo.back': 'Ordner zurückholen',
    'alt.fo.q': 'Alle {n} Dokumente aus „{folder}“ in die Altablage verschieben?\n\nSie bleiben erhalten, sind nur nicht mehr im Baum und in der Suche zu sehen und lassen sich jederzeit zurückholen.',
    'alt.moved': '{n} in die Altablage verschoben.', 'alt.restored': '{n} aus der Altablage zurückgeholt.',
    'alt.failed': '{n} ließen sich nicht verschieben (am Ziel liegt schon eine gleichnamige Datei).',
    'alt.years': 'Alte Dokumente einsortieren …', 'alt.dlg': 'Alte Dokumente in die Altablage',
    'alt.dlg.years': 'Älter als (Jahre)',
    'alt.dlg.hint': 'Maßgeblich ist das Dokumentdatum. Dokumente ohne Datum bleiben, wo sie sind. Es zählen die oben gewählten Bereiche.',
    'alt.dlg.count': '{n} Dokumente vor dem {date} würden verschoben:', 'alt.dlg.none': 'Keine Dokumente vor dem {date}.',
    'alt.dlg.more': '… und {n} weitere Ordner', 'alt.dlg.go': 'Verschieben',
    'alt.bulk': 'In die Altablage', 'alt.bulk.back': 'Zurückholen',
    'err.already in the Altablage': 'Das liegt schon in der Altablage.',
    "dm.dlg": "Dokument bearbeiten",
    "dm.title": "Titel",
    "dm.date": "Datum",
    "dm.area": "Bereich",
    "dm.dir": "Ordner",
    "dm.root": "(oberste Ebene)",
    "dm.tags": "Tags",
    "dm.area.hint": "Nach dem Speichern sehen es alle, die „{area}“ lesen dürfen. Tags und Mappen bleiben erhalten.",
    "dm.saved": "„{title}“ gespeichert.",
    "err.unknown area": "Diesen Bereich gibt es nicht.",
    "err.no write access to the target area": "Im Zielbereich darfst du nichts ablegen.",
    "err.target exists": "Am Ziel liegt schon eine Datei mit diesem Namen.",
    'ib.title': 'Posteingang', 'ib.short': 'Eingang', 'ib.s.new': 'Zu erledigen', 'ib.s.filed': 'Abgelegt (Original im Eingang)',
    'ib.s.dismissed': 'Verworfen', 'ib.rescan': 'Eingang neu lesen', 'ib.agree': 'Übereinstimmende ablegen',
    'ib.agree.hint': 'Legt alles ab, bei dem Regel und Eingangsordner dasselbe sagen.',
    'ib.agree.q': '{n} Dokumente ablegen, bei denen Regel und Eingangsordner übereinstimmen?',
    'ib.agree.done': '{n} abgelegt.', 'ib.agree.none': 'Nichts, bei dem Regel und Eingangsordner übereinstimmen.',
    'ib.summary': '{new} zu erledigen · {reading} in Texterkennung · {filed} abgelegt', 'ib.folder': 'Ordner', 'ib.name': 'Dateiname',
    'ib.ai': 'KI fragen', 'ib.ai.dlg.cancel': 'Abbrechen', 'ib.ai.pick': 'Welche Anweisung?', 'ib.ai.pick.hint': 'Pfeiltasten wählen, Enter fragt die KI.', 'ib.ai.pick.edit': 'Anweisungen bearbeiten',
    'ai.prompts': 'Anweisungen für „KI fragen“', 'ai.prompts.hint': 'Im Posteingang wählst du eine davon aus, die Standard-Anweisung ist vorausgewählt. Dateiname, Ordnerliste, Dokumenttext und Antwortformat hängt Ordnung! selbst an.',
    'ai.prompts.add': 'Neue Anweisung', 'ai.prompts.name': 'Name, z. B. „Erikas Arztpost“', 'ai.prompts.std': 'Standard', 'ai.prompts.tpl': 'Vorlage einsetzen',
    'ai.prompts.tpl.ask': 'Den Text durch die mitgelieferte Vorlage ersetzen?', 'ai.prompts.del': 'Löschen', 'ai.prompts.last': 'Eine Anweisung muss bleiben.', 'ib.ai.run': 'KI denkt nach …', 'ib.ai.done': 'KI-Vorschlag übernommen ({cost} $).',
    'ib.delete': 'Löschen', 'ib.delete.q': '„{name}“ endgültig löschen? Die Datei verschwindet aus dem Eingangsordner und lässt sich nicht zurückholen.',
    'err.cannot delete': 'Die Datei ließ sich nicht löschen (Eingangsordner schreibgeschützt?).',
    'ib.dismiss': 'Verwerfen', 'ib.undismiss': 'Zurückholen', 'ib.file': 'Ablegen', 'ib.filed': 'Abgelegt unter {path}.',
    'ib.learn': 'Kein passende Regel gefunden – für diesen Ordner Regeln vorschlagen lassen?',
    'ib.learn.link': 'Zu den Regeln',
    'ib.reading': 'Text wird gelesen …', 'ib.nosugg': 'kein Vorschlag', 'ib.dup': 'schon im Archiv',
    'ib.dup.long': 'Genau diese Datei (identischer Inhalt) liegt schon im Archiv:', 'ib.dup.force': 'Trotzdem ablegen',
    'ib.dup.open': 'Abgelegte Fassung öffnen',
    'ib.src.rule': 'Regel', 'ib.src.folder': 'Eingangsordner', 'ib.src.ai': 'KI',
    'ib.why.rule': 'Regel: {conds}', 'ib.why.folder': 'Liegt im Eingang unter „{folder}“.', 'ib.why.ai': 'KI: {reason}',
    'ib.why.none': 'Weder eine Regel noch der Eingangsordner geben einen Hinweis. Ordner selbst wählen oder die KI fragen.',
    'ib.conflict': 'Die Hinweise sind sich nicht einig – bitte prüfen.',
    'ib.ro': 'Das Archiv ist nur lesend eingehängt (die Paperless-Originale). Ablegen geht erst, wenn unter Einstellungen → Ablage auf ein frisches Archiv umgestellt ist.',
    'ib.noinbox': 'Es ist noch kein Eingangsordner aktiv. Unter Einstellungen → Ablage einen anlegen und auf „aktiv“ setzen.',
    'ib.empty': 'Nichts im Eingang. Neue Dateien erscheinen hier spätestens nach einer Minute.',
    'ib.pick': 'Wähle links ein Dokument.', 'ib.text': '{pages} Seiten · {method}', 'ib.text.none': 'kein Text erkannt',
    'ib.area.pick': '– Bereich wählen –',
    'err.archive is read-only for filing': 'Das Archiv ist nur lesend eingehängt – Ablegen geht erst nach der Umstellung auf ein frisches Archiv.',
    'err.unknown area': 'Bitte einen Bereich wählen.', 'err.title missing': 'Bitte einen Titel eingeben.',
    'err.invalid date': 'Bitte ein gültiges Datum eingeben.', 'err.no text yet': 'Der Text ist noch nicht gelesen.',
    'err.area excluded from AI': 'Dieser Bereich darf nicht an die KI gehen.', 'err.file changed – please reload': 'Die Datei hat sich geändert – bitte neu laden.',
    'err.already in the archive': 'Diese Datei liegt schon im Archiv: {path}',
    'st.ref': 'Lernbestand', 'st.ref.none': 'kein Lernbestand',
    'st.ref.hint': 'Bereits sortierte Dokumente, an denen die Regeln gemessen und gelernt werden – zum Beispiel die alten Paperless-Originale. Wird nur gelesen und erscheint nicht im Archiv.',
    'st.switch': 'Mit frischem Archiv neu anfangen', 'st.switch.path': 'Neues Archiv', 'st.switch.go': 'Archiv umstellen …',
    'st.switch.hint': 'Das jetzige Archiv wird zum Lernbestand, der gewählte Ordner zum neuen, beschreibbaren Archiv. Regeln und Ordnerbeschreibungen ziehen auf die Ordnernamen aus dem Import-Plan um, die Zielordner des Plans werden als Ordnervorlage angelegt. Auf der Platte wird nichts kopiert, verschoben oder gelöscht.',
    'st.switch.q': 'Archiv auf {new} umstellen?\n\n{old} wird zum Lernbestand (nur lesend). Das Archiv ist danach leer, bis Dokumente über den Posteingang hineinkommen.',
    'st.switch.ok': 'Umgestellt: {rules} Regeln auf neue Ordnernamen umgezogen, {folders} Vorlagenordner angelegt.',
    'err.new archive folder must be writable': 'Der neue Archivordner muss beschreibbar sein.',
    'err.choose a different absolute folder': 'Bitte einen anderen, vollständigen Pfad wählen.',
    'err.old and new archive must not overlap': 'Altes und neues Archiv dürfen nicht ineinander liegen.',
    'err.learning set folder not readable': 'Der Lernbestand ist nicht vorhanden oder nicht lesbar.',
    'err.learning set and archive must not overlap': 'Lernbestand und Archiv dürfen nicht ineinander liegen.',
    'ai.inboxauto': 'Posteingang: KI automatisch fragen, wenn weder Regel noch Eingangsordner weiterhelfen',
    'rules.ref': 'Lernbestand',
    'imp.title': 'Import', 'imp.intro': 'Hier wird nur geplant, wohin jeder Ordner beim Import kommt. Es wird nichts kopiert oder verschoben.',
    'imp.f.todo': 'Hinweise und Änderungen', 'imp.f.open': 'Noch offen', 'imp.f.all': 'Alle Ordner', 'imp.search': 'Ordner suchen …',
    'imp.confirmall': 'Alle bestätigen', 'imp.preview': 'Zielstruktur', 'imp.confirm': 'Bestätigen', 'imp.reset': 'Vorschlag',
    'imp.toparent': 'In übergeordneten Ordner', 'imp.docs': '{n} Dok.', 'imp.ok': 'bestätigt', 'imp.empty': 'Nichts zu tun in dieser Ansicht.',
    'imp.k.docs': 'Dokumente', 'imp.k.before': 'Ordner bisher', 'imp.k.after': 'Ordner danach', 'imp.k.moves': 'Ordner ändern sich',
    'imp.k.noarea': 'Dok. ohne Bereich', 'imp.k.open': 'noch offen',
    'imp.r.double': 'doppelte Ebene zusammengefasst', 'imp.r.spelling': 'Schreibweise vereinheitlicht',
    'imp.h.no_area': 'ohne Bereich – bitte zuordnen', 'imp.h.single': 'nur 1 Dokument', 'imp.h.scattered': 'gleicher Name auch unter: {list}',
    'imp.confirmall.q': 'Alle Zuordnungen so bestätigen, wie sie gerade stehen – auch die nicht angezeigten? (Ordner ohne Bereich bleiben offen.)',
    'rules.title': 'Regeln', 'rules.intro': 'Wähle links einen Ordner. Regeln ordnen neue Dokumente später automatisch ein; jede Regel wird gegen den vorhandenen Bestand geprüft.',
    'rules.summary': '{n} Regeln in {f} Ordnern', 'rules.card': 'Beschreibung des Ordners', 'rules.card.hint': 'Freiwillig: ein, zwei Sätze, was in diesen Ordner gehört. Hilft der KI beim Einsortieren und dir später beim Wiederfinden.',
    'rules.desc.ph': 'z. B. Wohngebäudeversicherung: Versicherungsschein, Beitragsrechnungen, Schadensmeldungen',
    'rules.rules': 'Regeln', 'rules.new': 'Neue Regel', 'rules.addcond': '+ Bedingung (und)', 'rules.test': 'Gegen Bestand prüfen',
    'rules.none': 'Noch keine Regeln für diesen Ordner.', 'rules.suggest': 'Vorschläge', 'rules.suggest.run': 'Vorschläge ermitteln',
    'rules.suggest.hint': 'Gesucht wird ohne KI: Kennungen und Wörter, die in diesem Ordner häufig und anderswo (fast) nie vorkommen.',
    'rules.suggest.none': 'Keine eindeutigen Merkmale gefunden.', 'rules.suggest.busy': 'Suche …',
    'rules.nodocs': 'Dieser Ordner enthält selbst keine Dokumente, nur Unterordner. Regeln und Vorschläge gehören in die Unterordner.',
    'err.folder has no documents of its own': 'Dieser Ordner enthält selbst keine Dokumente, nur Unterordner.',
    'rules.gen': 'Regeln aus dem Bestand erzeugen',
    'rules.gen.q': 'Für jeden Ordner mit mindestens 2 Dokumenten bis zu 3 Regeln erzeugen, die keinen einzigen Ausreißer haben (ohne KI, kostenlos). Ordner mit vorhandenen Regeln werden übersprungen. Das dauert einige Minuten. Starten?',
    'rules.gen.run': 'Läuft: {done} von {total} Ordnern, {rules} Regeln …',
    'rules.gen.done': 'Fertig: {rules} Regeln für {fwr} Ordner, sie erfassen {covered} Dokumente.',
    'src.starter': 'Standard', 'rules.starter': 'Standardregeln übernehmen',
    'rules.starter.q': 'Die mitgelieferten Standardregeln an deinem Bestand messen und jede in den Ordner legen, in dem sie ihre Dokumente findet? Regeln, die nirgends gut passen, werden weggelassen. Bitte prüfen – gemessen heißt nicht immer sinnvoll:',
    'rules.starter.done': '{added} Standardregeln übernommen, {skipped} passten nirgends gut genug.',
    'src.auto': 'automatisch', 'src.ai': 'KI', 'src.suggestion': 'Vorschlag', 'src.manual': 'eigene',
    'rules.ai.run': 'KI-Vorschläge', 'rules.ai.busy': 'Die KI liest Beispieldokumente und schlägt Regeln vor …',
    'rules.ai.meta': '{model} · {samples} Beispieldokumente · {seconds} s · {cost} $',
    'rules.ai.none': 'Die KI hat keine brauchbaren Regeln gefunden.',
    'err.no documents that may be sent to the AI': 'In diesem Ordner liegen nur Dokumente aus Bereichen, die nicht an die KI gehen dürfen.',
    'err.AI is disabled': 'KI ist in den Einstellungen nicht eingeschaltet.',
    'rules.take': 'Übernehmen', 'rules.adapt': 'Anpassen', 'rules.docs': '{n} Dokumente', 'rules.and': 'und',
    'rules.stats': '{inside} von {total} im Ordner', 'rules.out': '{n} außerhalb', 'rules.out0': '0 außerhalb ✓',
    'rules.outliers': 'Würde auch erfassen:', 'rules.missed': 'Nicht erfasst:', 'rules.active': 'aktiv',
    'rules.delete.q': 'Regel wirklich löschen?', 'rules.saved': 'Gespeichert.',
    'cond.contains': 'Text enthält', 'cond.id': 'Kennung (Leerzeichen egal)', 'cond.regex': 'Regulärer Ausdruck',
    'err.condition too short (min. 3 characters)': 'Eine Bedingung braucht mindestens 3 Zeichen.',
    'err.a rule needs at least one condition': 'Eine Regel braucht mindestens eine Bedingung.',
    'fo.intro': 'Die Ordnerstruktur gilt für alle Bereiche. Ein Ordner entsteht in einem Bereich erst, wenn dort das erste Dokument hineinkommt – leere Ordner siehst du nur hier, bei den Regeln und beim Import.',
    'fo.readonly': 'Das Archiv ist nur lesend eingehängt: Ordner mit Dokumenten lassen sich erst nach dem Import umbenennen oder verschieben. Leere Ordner gehen immer.',
    'set.folders': 'Ordner', 'fo.new.ph': 'Neuer Ordner, z. B. Auto/T-Roc/Versicherung', 'fo.add': 'Anlegen',
    'fo.starter': 'Startvorlage „Haushalt“', 'fo.starter.q': 'Rund 40 übliche Haushaltsordner (Banken, Versicherungen, Gesundheit …) anlegen? Vorhandene bleiben unverändert.',
    'fo.starter.ok': '{n} Ordner angelegt.', 'fo.added': 'Ordner angelegt.', 'fo.sub': '+ Unterordner', 'fo.rename': 'Umbenennen / verschieben',
    'fo.delete': 'Löschen', 'fo.delete.q': 'Leeren Ordner „{name}“ samt leerer Unterordner löschen?', 'fo.docs': '{n} Dok.', 'fo.empty': 'leer',
    'fo.renamed': 'Umbenannt. {rules} Regeln mitgenommen.', 'fo.sub.ph': 'Name des Unterordners',
    'err.folder exists': 'Diesen Ordner gibt es schon.', 'err.folder contains documents': 'In diesem Ordner liegen Dokumente, er kann nicht gelöscht werden.',
    'err.archive is read-only': 'Das Archiv ist nur lesend eingehängt – Ordner mit Dokumenten lassen sich erst nach dem Import umbenennen.',
    'err.cannot move a folder into itself': 'Ein Ordner kann nicht in sich selbst verschoben werden.', 'err.empty folder name': 'Bitte einen Namen eingeben.',
    'st.areas': 'Bereiche', 'st.areas.hint': 'Anzeigename je Bereich. Leer lassen = Anzeigename des gleichnamigen Kontos bzw. der Ordnername.',
    'st.archive': 'Archivordner', 'st.path': 'Pfad', 'st.browse': 'Durchsuchen', 'st.inboxes': 'Eingangsordner',
    'st.add': 'Eingangsordner hinzufügen', 'st.name': 'Name', 'st.area': 'Bereich', 'st.area.none': 'beim Einsortieren wählen',
    'st.enabled': 'aktiv', 'st.after': 'Nach dem Einsortieren', 'st.after.move': 'Original nach „_importiert“ verschieben',
    'st.after.keep': 'Original im Eingang lassen', 'st.remove': 'Entfernen',
    "st.after.delete": "Original nach geprüfter Kopie löschen",
    "st.after.days": "Löschen nach",
    "st.after.days.hint": "Ordnung! vergleicht vorher die Kopie im Archiv mit dem Original (Prüfsumme) und löscht nur, wenn beide gleich sind. 0 = sofort nach dem Ablegen, sonst wartet das Original so lange in „_importiert“. Was dort schon liegt, räumt Ordnung! einmal am Tag mit auf, ebenfalls nur geprüft.",
    "err.invalid delete_days": "Die Tage zum Löschen müssen zwischen 0 und 3650 liegen.",
    'st.ok.rw': 'vorhanden · lesbar · beschreibbar', 'st.ok.ro': 'vorhanden · nur lesbar', 'st.missing': 'nicht vorhanden oder nicht lesbar',
    'st.files': '{n} Dateien darin', 'st.saved': 'Gespeichert.', 'st.choose': 'Diesen Ordner wählen', 'st.up': 'eine Ebene höher',
    'st.roots': 'Verfügbare Ordner', 'st.nodirs': 'keine Unterordner',
    'err.archive folder not readable': 'Der Archivordner ist nicht vorhanden oder nicht lesbar.',
    'err.inbox and archive must not overlap': 'Eingang und Archiv dürfen nicht ineinander liegen.',
    'err.absolute path required': 'Bitte einen vollständigen Pfad angeben (beginnt mit /).',
    'ai.intro': 'Die KI macht nur Vorschläge. Einsortiert wird nach geprüften Regeln oder nach deiner Bestätigung.',
    'ai.enabled': 'KI-Vorschläge verwenden', 'ai.provider': 'Anbieter', 'ai.openai': 'Anderer OpenAI-kompatibler Server', 'ai.ollama': 'Ollama (eigener Server)',
    'ai.baseurl': 'Server-Adresse', 'ai.model': 'Modell', 'ai.key': 'API-Schlüssel', 'ai.clearkey': 'Entfernen',
    'ai.limit': 'Monatslimit (USD)', 'ai.exclude': 'Nie an die KI senden', 'ai.test': 'Verbindung testen',
    'ai.key.set': 'gespeichert ({hint}) – leer lassen = unverändert', 'ai.key.none': 'noch kein Schlüssel hinterlegt',
    'ai.key.local': 'bei lokalen Servern meist nicht nötig',
    'ai.price': '{input} $ / {output} $ je 1 Mio. Token (Eingabe / Ausgabe)', 'ai.price.none': 'Preis unbekannt – Verbrauch wird nur in Token gezählt',
    'ai.usage': '{month}: {cost} $ verbraucht, {calls} Anfragen', 'ai.saved': 'Gespeichert.',
    'ai.testing': 'Teste …', 'ai.test.ok': 'Antwort von {model} in {seconds} s: „{text}“ ({cost} $)',
    'err.no API key': 'Es ist kein API-Schlüssel hinterlegt.', 'err.API key rejected': 'Der API-Schlüssel wurde abgelehnt.',
    'err.monthly limit reached': 'Das Monatslimit ist erreicht.', 'err.no server address': 'Es fehlt die Server-Adresse.',
    'err.cannot reach the Anthropic API': 'Die Anthropic-API ist nicht erreichbar.',
    'err.unknown model': 'Das Modell „{model}“ kennt der Anbieter nicht.',
    'err.not an Anthropic key': 'Das ist kein Anthropic-Schlüssel (er beginnt mit sk-ant-). Hat ein Passwortmanager das Feld gefüllt?',
    'ai.other': 'Anderes Modell eingeben …', 'ai.reload': 'Liste neu laden',
    'ai.models.loading': 'Frage verfügbare Modelle ab …', 'ai.models.live': '{n} Modelle vom Anbieter abgefragt',
    'ai.models.builtin': 'Eingebaute Liste – Abfrage beim Anbieter nicht möglich: {reason}',
    'acc.who': 'Angemeldet als {name}', 'acc.old': 'Aktuelles Passwort', 'acc.new': 'Neues Passwort',
    'acc.change': 'Passwort ändern', 'acc.ok': 'Passwort geändert.',
    "login.code": "Code aus der App",
    "login.code.hint": "Oder einer deiner Wiederherstellungscodes.",
    "login.need.code": "Bitte den Code aus deiner Authenticator-App eingeben.",
    "login.bad.code": "Der Code stimmt nicht oder wurde schon benutzt.",
    "login.locked": "Zu viele Fehlversuche. Bitte in {s} Sekunden noch einmal versuchen.",
    "login.need.2fa": "Von außen geht die Anmeldung nur mit zweitem Faktor. Richte ihn im Heimnetz unter Einstellungen → Mein Konto ein.",
    "acc.ok.out": "Passwort geändert. {n} andere Geräte wurden abgemeldet.",
    "mfa.title": "Zweiter Faktor",
    "mfa.state.on": "Eingeschaltet. Von außen fragt Ordnung! nach dem Code aus der App. Noch {n} Wiederherstellungscodes übrig.",
    "mfa.state.off": "Nicht eingerichtet. Mit einem zweiten Faktor reicht ein gestohlenes Passwort nicht mehr, um von außen hineinzukommen.",
    "mfa.setup": "Einrichten",
    "mfa.scan": "Scanne den Code mit einer Authenticator-App (zum Beispiel Bitwarden, 2FAS, Aegis oder Google Authenticator) und gib dann die sechs Ziffern ein, die sie anzeigt.",
    "mfa.manual": "Oder von Hand eingeben:",
    "mfa.confirm": "Einschalten",
    "mfa.codes.hint": "Deine Wiederherstellungscodes. Mit jedem kommst du einmal hinein, falls das Telefon weg ist. Lege sie jetzt sicher ab, zum Beispiel im Passwortmanager. Ordnung! zeigt sie nicht noch einmal.",
    "mfa.copy": "Kopieren",
    "mfa.copied": "Kopiert.",
    "mfa.done": "Ich habe sie gesichert",
    "mfa.renew": "Neue Wiederherstellungscodes",
    "mfa.off": "Zweiten Faktor ausschalten",
    "mfa.code.or": "Code oder Wiederherstellungscode",
    "mfa.off.btn": "Ausschalten",
    "mfa.off.q": "Zweiten Faktor wirklich ausschalten? Von außen reicht dann wieder das Passwort.",
    "mfa.off.ok": "Der zweite Faktor ist aus.",
    "ses.title": "Angemeldete Geräte",
    "ses.others": "Alle anderen abmelden",
    "ses.this": "dieses Gerät",
    "ses.out": "von außen",
    "ses.in": "Heimnetz",
    "ses.mfa": "mit Code",
    "ses.seen": "zuletzt {time}",
    "ses.since": "angemeldet {time}",
    "ses.end": "Abmelden",
    "ses.ended": "{n} Geräte abgemeldet.",
    "usr.mfa": "Zweiter Faktor",
    "usr.mfa.on": "an",
    "usr.mfa.off": "aus",
    "usr.signout": "Auf allen Geräten abmelden",
    "usr.resettotp": "Zweiten Faktor zurücksetzen (wenn das Telefon verloren ist)",
    "set.security": "Sicherheit",
    "setup.intro": "Willkommen! Noch gibt es kein Konto. Lege jetzt den ersten Administrator an – weitere Konten folgen später unter Einstellungen → Benutzer.",
    "setup.name": "Anzeigename",
    "setup.pass2": "Passwort wiederholen",
    "setup.hint": "Mindestens 8 Zeichen. Ist die App aus dem Internet erreichbar, nimm lieber ein längeres und richte danach unter Mein Konto den zweiten Faktor ein.",
    "setup.submit": "Konto anlegen",
    "setup.mismatch": "Die beiden Passwörter sind nicht gleich.",
    "setup.short": "Das Passwort ist zu kurz (mindestens {min} Zeichen).",
    "setup.badname": "Benutzername: nur Kleinbuchstaben, Ziffern, Punkt, Binde- und Unterstrich.",
    "setup.outside": "Die Ersteinrichtung geht nur aus dem Heimnetz. Öffne Ordnung! zu Hause oder über das VPN.",
    "setup.done": "Es gibt schon ein Konto – bitte anmelden.",
    "chk.title": "Prüfung des Archivs",
    "chk.intro": "Liest jedes Dokument vollständig und vergleicht es mit einem eigenen Verzeichnis: Ist noch alles da, und ist es noch dasselbe? Die Prüfung liest nur, an den Dateien ändert sie nichts.",
    "chk.now": "Jetzt prüfen",
    "chk.running": "Prüfung läuft: {done} von {total} Dokumenten",
    "chk.starting": "Prüfung läuft an …",
    "chk.never": "Noch nicht geprüft. Der erste Lauf nimmt den Bestand auf, ab dem zweiten wird verglichen.",
    "chk.first": "Bestand aufgenommen am {time}: {files} Dokumente ({size}). Verglichen wird ab dem nächsten Lauf.",
    "chk.ok": "Alles in Ordnung. {files} Dokumente ({size}) gelesen am {time}.",
    "chk.bad": "Handlungsbedarf: {n} offen. Zuletzt geprüft am {time}, {files} Dokumente ({size}).",
    "chk.notes": "Hinweise: {n}",
    "chk.more": "… und {n} weitere",
    "chk.since": "Gemeldet am {time}.",
    "chk.accept": "Stimmt so",
    "chk.accept.title": "Den jetzigen Stand als richtig übernehmen. An den Dateien ändert sich nichts.",
    "chk.accept.q": "Den jetzigen Stand als richtig übernehmen? An den Dateien ändert sich nichts, die Meldung kommt dann aber nicht wieder.",
    "chk.k.unreachable": "Ist das Archiv überhaupt erreichbar?",
    "chk.w.unreachable": "Der Ordner fehlt, ist leer oder nicht lesbar, bekannt sind aber {known} Dokumente. Es wurde nichts verglichen.",
    "chk.k.mass_missing": "{count} von {known} Dokumenten fehlen auf einmal",
    "chk.w.mass_missing": "Das spricht eher für ein unvollständig eingebundenes Archiv als für gelöschte Dokumente. Zum Beispiel: {examples}",
    "chk.k.mass_changed": "{count} von {known} Dokumenten haben auf einmal einen anderen Inhalt",
    "chk.w.mass_changed": "Wenn du das nicht selbst veranlasst hast, sieh dir ein paar davon an, bevor alte Sicherungen überschrieben werden. Zum Beispiel: {examples}",
    "chk.k.damaged": "Beschädigt",
    "chk.w.silent": "Der Inhalt ist anders, das Änderungsdatum aber gleich geblieben. Zuletzt in Ordnung am {good}.",
    "chk.w.empty": "Die Datei ist leer. Zuletzt in Ordnung am {good}.",
    "chk.w.no_pdf": "Die Datei ist kein lesbares PDF mehr. Zuletzt in Ordnung am {good}.",
    "chk.k.missing": "Fehlt",
    "chk.w.missing": "Weder verschoben noch im Papierkorb. Zuletzt da am {good}.",
    "chk.k.invalid": "Auffällig",
    "chk.i.empty": "Die Datei ist leer, seit sie zum ersten Mal geprüft wurde.",
    "chk.i.no_pdf": "Die Datei heißt PDF, ist aber keines.",
    "chk.k.unreadable": "Nicht lesbar",
    "chk.w.unreadable": "{error}",
    "chk.w.folder": "Dieser Ordner lässt sich nicht öffnen, sein Inhalt wurde nicht geprüft.",
    "chk.k.database": "Datenbank beschädigt",
    "chk.w.database": "{error}",
    "chk.k.settings": "Einstellungen nicht lesbar",
    "chk.w.settings": "Die Datei im Datenordner ist beschädigt, Ordnung! arbeitet an dieser Stelle womöglich mit Vorgaben.",
    "chk.k.index": "Suche unvollständig",
    "chk.w.index": "{unsearchable} Dokumente fehlen in der Volltextsuche, {orphans} Einträge gehören zu keinem Dokument.",
    "chk.k.register": "Verzeichnis neu begonnen",
    "chk.w.register": "Das Verzeichnis der Prüfung war beschädigt. Die alte Datei liegt als {aside} im Datenordner.",
    "chk.k.leftover": "Liegen geblieben",
    "chk.w.leftover": "Eine unfertige Datei, älter als ein Tag. Sie stört nicht.",
    "chk.k.changed": "Außerhalb geändert",
    "chk.w.changed": "Neuer Inhalt, geändert am {date}, nicht über Ordnung!. Der Hinweis verschwindet nach 30 Tagen von selbst.",
    "sys.f.check": "Archiv prüfen",
    "sys.f.check.hint": "Liest jedes Mal das ganze Archiv. Bei einem sehr großen Archiv genügt wöchentlich.",
    "sys.f.check.0": "aus",
    "sys.f.check.1": "täglich",
    "sys.f.check.7": "wöchentlich",
    "sys.f.check.30": "alle 30 Tage",
    "sys.f.check.n": "alle {n} Tage",
    "sys.f.checkhour": "Prüfen ab (Uhr)",
    "sec.n.check": "neuen Befunden der Archivprüfung",
    "err.changed since the check": "Die Datei hat sich seit der Prüfung geändert. Bitte noch einmal prüfen.",
    "err.check is running": "Die Prüfung läuft gerade. Bitte kurz warten.",
    "err.archive not reachable": "Das Archiv ist gerade nicht vollständig lesbar.",
    "sys.work": "Hintergrundarbeit",
    "sys.f.ocr": "Texterkennung für Scans",
    "sys.f.ocr.hint": "Liest Text aus gescannten Seiten, damit die Suche sie findet. Aus: nur Dokumente mit eingebettetem Text werden durchsuchbar.",
    "sys.f.lang": "Sprachen",
    "sys.f.pages": "Höchstens Seiten je Dokument",
    "sys.f.rescan": "Neu einlesen alle (Min.)",
    "sys.f.workers": "Dokumente gleichzeitig lesen",
    "sys.f.hint": "Änderungen gelten sofort, ohne Neustart. Schon gelesene Dokumente werden nicht noch einmal gelesen.",
    "sys.f.defaults": "Standardwerte",
    "sys.f.langs": "Installiert: {list}. Mehrere mit + verbinden, z. B. deu+eng.",
    "sys.f.nolangs": "Tesseract ist nicht installiert, Texterkennung ist nicht möglich.",
    "sys.f.cpus": "Der Rechner hat {n} Kerne. Mehr gleichzeitig ist schneller, belastet den Server aber stärker.",
    "sec.nets": "Heimnetz",
    "sec.nets.hint": "Adressbereiche, die als „zu Hause“ gelten (LAN, VPN). Alles andere ist „von außen“. Leer lassen für die Vorgabe.",
    "sec.nets.here": "Deine Adresse gerade: {ip} ({where}).",
    "sec.nets.in": "zählt als Heimnetz",
    "sec.nets.out": "zählt als außen",
    "err.own address": "Deine eigene Adresse {ip} zählte dann nicht mehr als Heimnetz. Nimm ihren Bereich mit auf.",
    "err.not a network": "„{net}“ ist kein Adressbereich (Beispiel: 192.168.1.0/24).",
    "err.range": "Bitte eine Zahl von {low} bis {high}.",
    "err.languages like deu+eng": "Sprachen bitte wie deu+eng angeben.",
    "set.api": "API",
    "api.intro": "Alles, was die Oberfläche kann, geht auch per REST-API unter /api/, für Skripte, Kurzbefehle oder Home Assistant.",
    "api.keys": "API-Schlüssel",
    "api.keys.hint": "Jedes Programm bekommt seinen eigenen Schlüssel, dann lässt sich einer allein widerrufen. „Lesen und schreiben“ öffnet alles wie ein Administrator, „Nur lesen“ zeigt alle Bereiche, ändert aber nichts.",
    "api.col.name": "Name",
    "api.col.right": "Recht",
    "api.col.made": "Angelegt",
    "api.col.last": "Zuletzt benutzt",
    "api.none2": "Noch kein Schlüssel. Die API geht dann nur mit angemeldetem Browser.",
    "api.name.ph": "Name, z. B. Claude oder Mail-Sortierer",
    "api.right.write": "Lesen und schreiben",
    "api.right.read": "Nur lesen",
    "api.right.app": "Andere App (Wissen!): Aufstellungen, Fristen und Verträge, im Namen einer Person",
    "api.add": "Schlüssel anlegen",
    "api.fresh": "Das ist der neue Schlüssel. Jetzt kopieren – er wird nur einmal gezeigt.",
    "api.never": "noch nie",
    "api.renew": "Neu erzeugen",
    "api.renew.q": "Neuen Schlüssel für „{name}“ erzeugen? Der bisherige gilt sofort nicht mehr.",
    "api.del.q2": "Schlüssel „{name}“ löschen? Programme, die ihn benutzen, kommen dann nicht mehr hinein.",
    "api.saved": "„{name}“ gespeichert.",
    "err.a key with this name exists": "Einen Schlüssel mit diesem Namen gibt es schon.",
    "err.name must have 1 to 60 characters": "Der Name braucht 1 bis 60 Zeichen.",
    "mcp.title": "Zugang für KI-Assistenten (MCP)",
    "mcp.hint": "Über diesen Zugang kann ein KI-Assistent wie Claude in Ordnung! suchen und Dokumente lesen und – mit einem Schlüssel, der schreiben darf – Tags setzen, umbenennen, verschieben, in den Papierkorb legen und den Posteingang einsortieren. Rechte und Papierkorb gelten dabei wie in der Oberfläche; endgültig gelöscht wird nichts.",
    "mcp.on": "MCP-Zugang einschalten",
    "mcp.url": "Adresse",
    "mcp.keys": "Der Assistent meldet sich mit einem API-Schlüssel an. Schlüssel legst du oben unter „API-Schlüssel“ an, nur lesend oder lesend und schreibend.",
    "mcp.keys.link": "Zu den API-Schlüsseln",
    "mcp.saved.on": "Der MCP-Zugang ist eingeschaltet.",
    "mcp.saved.off": "Der MCP-Zugang ist ausgeschaltet.",
    "api.copy": "Kopieren",
    "api.del": "Löschen",
    "api.copied": "Schlüssel kopiert",
    "api.ref": "Beschreibung aller Endpunkte",
    "api.ref.hint": "Ordnung! beschreibt seine API selbst: jeder Endpunkt mit Parametern und Antwort, direkt im Browser ausprobierbar (mit deiner Anmeldung).",
    "api.open": "API-Beschreibung öffnen",
    "api.guide": "Anleitung mit Beispielen",
    "sec.policy": "Anmeldung",
    "sec.ext": "Von außen nur mit zweitem Faktor",
    "sec.ext.hint": "Konten ohne zweiten Faktor können sich dann nur noch im Heimnetz anmelden. Einschalten lässt sich das erst, wenn dein eigenes Konto einen hat.",
    "sec.int": "Zweiten Faktor auch im Heimnetz verlangen",
    "sec.int.hint": "Sonst reicht zu Hause das Passwort. Von außen fragt Ordnung! immer nach dem Code, wenn ein Konto einen zweiten Faktor hat.",
    "sec.min": "Mindestlänge für Passwörter",
    "sec.min.hint": "Gilt für neue Passwörter, bestehende bleiben gültig. Ist Ordnung! aus dem Internet erreichbar, sind lange Passwörter und ein zweiter Faktor ratsam.",
    "sec.without": "Noch ohne zweiten Faktor: {names}. Diese Konten kommen dann nur noch im Heimnetz hinein.",
    "sec.ntfy": "Benachrichtigungen per ntfy",
    "sec.url": "Topic-Adresse",
    "sec.token": "Zugangs-Token",
    "sec.token.set": "gespeichert – leer lassen = unverändert",
    "login.or": "oder",
    "login.oidc": "Mit {name} anmelden",
    "login.oidc.unreachable": "{name} antwortet gerade nicht. Melde dich bitte hier mit Benutzer und Passwort an.",
    "login.oidc.noaccount": "Für dich gibt es hier noch kein Konto. Bitte wende dich an den Admin.",
    "login.oidc.denied": "Die Anmeldung bei {name} wurde abgebrochen.",
    "login.oidc.expired": "Die Anmeldung hat zu lange gedauert. Bitte noch einmal versuchen.",
    "login.oidc.failed": "Die Anmeldung über {name} hat nicht geklappt. Bitte noch einmal versuchen.",
    "login.oidc.confirm": "Damit {name} mit deinem Konto verknüpft wird, melde dich bitte einmal mit Benutzer und Passwort an. Der Rest geht von allein.",
    "login.oidc.nopassword": "Bei {name} hat es geklappt, aber dein Konto hier gehört noch nicht dazu und hat kein Passwort. Bitte lass dir vom Admin eines geben und versuche es dann noch einmal.",
    "err.damaged file": "Eine Datei der App ist beschädigt. Sie wurde nicht verändert, Einzelheiten stehen im Protokoll.",
    "err.an administrator needs a password before the provider changes": "Bitte gib zuerst einem Administrator ein Passwort. Sonst käme nach dem Wechsel des Anbieters niemand mehr hinein.",
    "err.monthly limit must be 0 or more": "Das Monatslimit darf nicht negativ sein. 0 heißt: ohne Limit.",
    "err.server address must start with http:// or https://": "Die Server-Adresse muss mit http:// oder https:// beginnen.",
    "err.API key belongs to another provider or address": "Der API-Schlüssel gehört zu einem anderen Anbieter oder einer anderen Adresse. Bitte trag ihn für diesen Anbieter noch einmal ein.",
    "err.field": "Das Feld „{field}“ wird so nicht angenommen: {why}",
    "oidc.title": "Anmeldung über Pocket ID",
    "oidc.intro": "Statt Benutzer und Passwort meldet man sich mit dem Passkey bei Pocket ID (oder einem anderen OpenID-Connect-Anbieter) an. Benutzer und Passwort bleiben immer möglich – so kommt man auch hinein, wenn der Anbieter einmal ausfällt.",
    "oidc.on": "Einschalten",
    "oidc.on.hint": "Die Anmeldeseite zeigt dann einen zweiten Knopf.",
    "oidc.issuer": "Adresse des Anbieters",
    "oidc.client": "Client-ID",
    "oidc.secret": "Client-Secret",
    "oidc.callback": "Rücksprungadresse",
    "oidc.copy": "Kopieren",
    "oidc.copied": "Kopiert.",
    "oidc.callback.hint": "So beim Anbieter eintragen (in Pocket ID: Callback-URL des Clients).",
    "oidc.name": "Text auf dem Knopf",
    "oidc.name.hint": "„Mit … anmelden“.",
    "oidc.create": "Neue Konten anlegen",
    "oidc.create.hint": "Wer sich zum ersten Mal über den Anbieter anmeldet, bekommt ein einfaches Konto ohne Administratorrechte. Ein Konto mit gleichem Benutzernamen wird verknüpft. Aus: nur vorhandene Konten.",
    "oidc.linked": "Verknüpft: {names}",
    "oidc.linked.none": "Noch kein Konto verknüpft – das passiert bei der ersten Anmeldung über den Anbieter.",
    "oidc.test": "Verbindung prüfen",
    "oidc.test.ok": "Der Anbieter antwortet ({issuer}).",
    "err.provider address must start with https://": "Die Adresse des Anbieters muss mit https:// beginnen.",
    "err.provider address, client ID and secret are needed first": "Zum Einschalten braucht es Adresse, Client-ID und Secret.",
    "err.provider unreachable": "Der Anbieter antwortet nicht.",
    "err.provider refused": "Der Anbieter hat die Anfrage abgelehnt.",
    "err.issuer mismatch": "Unter dieser Adresse antwortet kein passender Anbieter.",
    "err.no provider address": "Bitte zuerst die Adresse des Anbieters eintragen.",
    "usr.oidc": "Pocket ID",
    "sec.when": "Melden bei",
    "sec.n.ext": "jeder Anmeldung von außen",
    "sec.n.lock": "gesperrtem Konto nach Fehlversuchen",
    "sec.n.2fa": "Änderungen am zweiten Faktor und benutzten Wiederherstellungscodes",
    "sec.test": "Testnachricht",
    "sec.test.ok": "Testnachricht verschickt.",
    "sec.saved": "Gespeichert.",
    "sec.where.in": "Du bist gerade im Heimnetz angemeldet.",
    "sec.where.out": "Du bist gerade von außen angemeldet.",
    "err.invalid code": "Der Code stimmt nicht.",
    "err.second factor already on": "Der zweite Faktor ist schon eingeschaltet.",
    "err.no second factor being set up": "Bitte die Einrichtung neu beginnen.",
    "err.set up your own second factor first": "Richte zuerst für dein eigenes Konto den zweiten Faktor ein, sonst sperrst du dich von außen aus.",
    "err.ntfy address must start with http:// or https://": "Die ntfy-Adresse muss mit http:// oder https:// beginnen.",
    "err.cross-site request refused": "Anfrage von einer fremden Seite abgelehnt.",
    "err.only for personal accounts": "Das geht nur mit einem persönlichen Konto.",
    "err.not configured": "Erst eine Topic-Adresse eintragen und speichern.",
    'usr.new': 'Neuer Benutzer', 'usr.edit': 'Benutzer {name} bearbeiten', 'usr.name': 'Benutzer',
    'usr.display': 'Anzeigename', 'usr.pass': 'Passwort', 'usr.pass.keep': 'leer lassen = unverändert',
    'usr.role': 'Rolle', 'usr.areas': 'Bereiche', 'usr.admin': 'Administrator (sieht alle Bereiche, darf Einstellungen ändern)',
    'usr.adminrole': 'Admin', 'usr.userrole': 'Benutzer', 'usr.all': 'alle', 'usr.none': 'keine',
    'usr.delete.q': 'Benutzer {name} wirklich löschen?', 'usr.saved': 'Gespeichert.',
    'perm.none': 'kein Zugriff', 'perm.read': 'lesen', 'perm.write': 'lesen + schreiben',
    'fld.title': "Felder",
    'fld.none': "keine",
    'fld.count': "{n} Wert(e)",
    'fld.ki.open': "{n} von der KI, ungeprüft",
    'fld.vorlage': "Vorlage",
    'fld.v.none': "Keine Vorlage",
    'fld.v.vertrag': "Vertrag",
    'fld.v.kaufbeleg': "Kaufbeleg",
    'fld.v.rechnung': "Rechnung",
    'fld.ki': "KI",
    'fld.ki.tip': "Von der KI gelesen, noch nicht bestätigt",
    'fld.ok.one': "Stimmt – bestätigen",
    'fld.ok.all': "Alle KI-Werte bestätigen",
    'fld.del': "Feld entfernen",
    'fld.new': "+ Eigenes Feld",
    'fld.new.ph': "Name, z. B. Zählernummer",
    'fld.new.bad': "Name: Buchstaben, Ziffern und _ (höchstens 40).",
    'fld.t.text': "Text",
    'fld.t.betrag': "Betrag",
    'fld.t.datum': "Datum",
    'fld.t.zahl': "Zahl",
    'fld.t.dauer': "Dauer",
    'fld.dauer.ph': "z. B. 3 Monate",
    'fld.saved': "Gespeichert.",
    'fld.ai': "Felder per KI vorschlagen",
    'fld.ai.busy': "KI liest …",
    'fld.ai.done': "Die KI hat Werte vorgeschlagen – bitte prüfen.",
    'fld.ai.none': "Die KI hat nichts Passendes gefunden.",
    'fld.ib.hint': "Wird beim Ablegen als KI-Vorschlag übernommen und kann in der Vorschau bestätigt werden.",
    'btn.cancel': 'Abbrechen', 'btn.save': 'Speichern', 'btn.edit': 'Bearbeiten', 'btn.delete': 'Löschen',
    'sys.version': 'Version', 'sys.docs': 'Dokumente', 'sys.scan': 'Zuletzt eingelesen', 'sys.texts': 'Texte erkannt',
    'sys.ocr': 'Seiten per Texterkennung', 'sys.ocrstate': 'Texterkennung (OCR)', 'sys.on': 'aktiv', 'sys.off': 'nicht verfügbar',
    'sys.err.title': "Dokumente ohne lesbaren Text",
    'sys.err.hint': "Diese Dokumente lassen sich öffnen, nur ihr Text fehlt in der Volltextsuche. Über Titel und Ordner findest du sie trotzdem.",
    'sys.err.password': "mit Passwort geschützt – den Text kann Ordnung! nicht lesen",
    'sys.err.missing': "Datei fehlte beim Lesen – wird neu versucht",
    'sys.err.damaged': "Datei beschädigt oder kein gültiges PDF",
    'sys.err.other': "Unbekannter Fehler",
    'sys.err.retry': "Erneut lesen",
    'sys.err.retried': "{n} Dokument(e) werden neu gelesen.",
    'sys.errors': 'Fehler beim Lesen', 'sys.mode': 'Archiv', 'sys.readonly': 'nur lesend', 'sys.writable': 'beschreibbar',
    'sys.rescan': 'Ordner jetzt neu einlesen', 'sys.rescan.ok': 'Einlesen gestartet.',
    'err.user exists': 'Diesen Benutzer gibt es schon.', 'err.invalid user name': 'Nur Kleinbuchstaben, Ziffern, . _ - erlaubt.',
    'err.last administrator': 'Der letzte Administrator kann nicht entfernt werden.',
    'err.wrong password': 'Aktuelles Passwort stimmt nicht.', 'err.cannot delete yourself': 'Du kannst dich nicht selbst löschen.',
    'err.cannot remove your own admin role': 'Die eigene Admin-Rolle kann man nicht abgeben.',
    'usr.emails': 'E-Mail-Adressen', 'usr.emails.hint': 'Von diesen Adressen nimmt der E-Mail-Eingang PDFs an. Mehrere mit Komma trennen.',
    'usr.mailarea': 'Mails gehören zu', 'usr.mailarea.auto': 'automatisch (eigener Bereich)',
    'set.mail': 'E-Mail-Eingang',
    'ml.intro': 'PDFs per Mail an eine eigene Adresse schicken oder weiterleiten, etwa vom iPhone. Ordnung! holt die Mails jede Minute ab und legt die PDF-Anhänge in den Posteingang, den Mailtext als eigene PDF dazu (neben Anhängen nur, wenn er mehr als ein, zwei Zeilen hat). Angenommen werden nur Mails von Adressen, die bei einem Benutzer hinterlegt sind; der Benutzer bestimmt den Bereich. Alles andere bleibt im Postfach, verschoben nach „Abgelehnt“ und nach der eingestellten Frist gelöscht.',
    'ml.enabled': 'Mails abholen', 'ml.host': 'IMAP-Server', 'ml.user': 'Benutzer', 'ml.pass': 'Passwort',
    'ml.pass.set': 'gespeichert – leer lassen = unverändert', 'ml.folder': 'Ordner im Postfach',
    'ml.auth': 'Gefälschte Absender ablehnen (SPF/DKIM/DMARC des Mailservers)',
    'ml.days': 'Abgelehnte Mails löschen nach', 'ml.days.unit': 'Tagen (0 = sofort)', 'err.invalid number of days': 'Ungültige Anzahl Tage.',
    'ml.senders': 'Bekannte Absender', 'ml.senders.edit': 'Adressen bei den Benutzern eintragen',
    'ml.senders.none': 'Noch bei keinem Benutzer eine E-Mail-Adresse hinterlegt – bis dahin wird jede Mail abgelehnt.',
    'ml.area.pick': 'Bereich beim Einsortieren wählen',
    'ml.test': 'Verbindung testen', 'ml.test.ok': 'Verbindung klappt, {n} Mail(s) warten.',
    'ml.fetch': 'Jetzt abholen', 'ml.fetch.ok': '{n} Mail(s) abgeholt, {files} PDF(s) im Posteingang.', 'ml.fetch.busy': 'Läuft gerade schon.',
    'ml.log': 'Zuletzt eingegangen', 'ml.log.none': 'Noch keine Mails abgeholt.',
    'ml.ev.ok': '{n} PDF(s) → Posteingang ({area})', 'ml.ev.unknown_sender': 'abgelehnt: unbekannter Absender',
    'ml.ev.forged': 'abgelehnt: Absender nicht echt (SPF/DKIM)', 'ml.ev.no_pdf': 'abgelehnt: weder Text noch PDF-Anhang',
    'ml.ev.error': 'Fehler, wird erneut versucht: {detail}',
    'err.invalid e-mail address': 'Keine gültige E-Mail-Adresse: {address}',
    'err.e-mail address taken': 'Die Adresse {address} gehört schon zu {name}.',
    'err.mail connection failed': 'Keine Verbindung zum Postfach: {detail}',
    'err.server, user and password are needed': 'Server, Benutzer und Passwort eintragen.',
    'err.invalid port': 'Ungültiger Port.',
  },
  en: {
    'login.user': 'User', 'login.pass': 'Password', 'login.submit': 'Sign in',
    'login.error': 'Sign-in failed.', 'app.logout': 'Sign out',
    'search.placeholder': 'Search …', 'list.recursive': 'include subfolders',
    'list.empty': 'No documents.', 'list.more': 'Load more',
    'col.date': 'Date', 'col.title': 'Title', 'col.area': 'Area', 'sort.by': 'Sort by {col}', 'home.tip': 'Back to the start: all folders, no search or filter',
    'sh.ph': 'Search – title, text, #tag or field:value …', 'sh.go': 'Go', 'sh.wait': '{n} letters waiting.', 'sh.wait1': 'One letter waiting.', 'sh.placed.all': 'Each one already has a place.', 'sh.placed': '{n} already have a place.', 'sh.claim.look': 'Care to take a look?', 'sh.done': 'All filed.', 'sh.claim': 'What are you looking for?', 'sh.morning': 'Good morning, {name}.', 'sh.day': 'Hello, {name}.', 'sh.evening': 'Good evening, {name}.', 'sh.hello': 'Hello.', 'sh.docs': 'documents', 'sh.inbox': 'in the inbox', 'sh.dupes': 'possible duplicates', 'sh.newest': 'Newest documents', 'sh.all': 'All documents →', 'sh.none': 'No documents yet.', 'sh.areas': 'Archive', 'sh.area.n': '{n} documents', 'sh.inbox.all': 'all {n} →', 'sh.sugg': 'Suggested: {place}', 'sh.look': 'Open',
    'sort.best': 'Best matches first', 'sort.best.tip': 'Order search results by match instead of date – hits in the title come first',
    'pv.open': 'Open', 'pv.download': 'Download',
    'dav.title': 'Upload from the phone (WebDAV)', 'dav.hint': 'An iPhone shortcut, a WebDAV app or the Finder puts files into the inbox. The door only takes things in: it shows nothing of what waits in the inbox and can read, change or delete nothing. An upload key opens only this door, not the API; one per person covers all their devices. Photos become PDFs as with the upload button.',
    'dav.url': 'Address', 'dav.login': 'Sign-in', 'dav.login.how': 'Any user name, password = upload key. Or the header “Authorization: Bearer <key>”.',
    'dav.name.ph': 'Person’s name, e.g. Oliver', 'dav.add': 'Create key', 'dav.area': 'Area', 'dav.area.none': 'Area: leave open',
    'dav.fresh': 'This is the new upload key. Copy it now and enter it as the password in the shortcut or app – it is shown only once.',
    'dav.none': 'No upload key yet: the door is shut.', 'dav.used': '{n} file(s), last {when}', 'dav.unused': 'nothing uploaded yet',
    'dav.renew.q': 'Create a new key for “{name}”? The old one stops working at once.', 'dav.del.q': 'Delete the key “{name}”? Whoever uses it can then put nothing into the inbox.',
    'pv.share': 'Share', 'pv.share.tip': 'Forward, print or save – through the device’s share menu',
    'pv.share.again': 'Share now', 'pv.share.fail': 'Sharing failed: {err}', 'pv.print': 'Print',
    'pv.none': 'No preview for this file type.',
    'pv.loading': 'Loading pages …', 'pv.page': 'Page {n} of {total}', 'pv.pages': '{n} pages',
    'pv.bottom': 'Show reading pane below', 'pv.right': 'Show reading pane on the right',
    'pv.lay.bottom': 'Below', 'pv.lay.right': 'Right', 'pv.trash': 'Delete', 'pv.meta': 'Change title and date', 'pv.gofolder': 'Show in the folder tree',
    'mp.title': 'Collections', 'mp.new': 'New collection', 'mp.new.q': 'Name of the new collection (e.g. Tax return 2026):',
    'auf.btn': 'Table', 'auf.title': 'Table: {name}', 'auf.csv': 'As CSV', 'auf.all': 'All documents',
    'auf.with': 'with “{tag}”', 'auf.without': 'without “{tag}”', 'auf.date': 'Date', 'auf.doc': 'Document',
    'auf.sum': 'Total', 'auf.sum.n': 'Total ({n} of {m} with an amount)', 'auf.empty': 'This Mappe is still empty.',
    'auf.nofields': 'no fields', 'auf.nocols': 'No document in this Mappe has fields yet. “Fill in with AI” reads invoice number, service and amount.',
    'auf.ki': '{n} without fields: fill in with AI', 'auf.ki.ask': 'The AI reads {n} document(s) and fills in their fields. That costs a few cents. Continue?',
    'auf.ki.busy': 'AI reading {i} of {n} …', 'auf.ki.done': '{n} filled in – please check, AI values are coloured.',
    'auf.ki.fail': '{n} failed: {err}', 'auf.ki.tip': 'Read by the AI, not confirmed yet',
    'mp.zip': 'Download ZIP', 'mp.pdf': 'As one PDF', 'mp.linked': 'linked', 'mp.in': 'stored in',
    'mp.out': 'Remove from collection', 'mp.added': 'Added {n} document(s) to “{name}”.', 'mp.removed': 'Removed from “{name}”.',
    'mp.rename': 'Edit …', 'mp.edit': 'Edit collection', 'mp.delete': 'Dissolve collection',
    'mp.name': 'Name', 'mp.name.ph': 'e.g. Tax return 2026', 'mp.area': 'Belongs to',
    'mp.area.hint': 'Only people who may read this area see the collection. Adding needs write access there.',
    'mp.delete.q': 'Dissolve collection “{name}”? The documents stay where they are, they only lose the label.',
    'mp.empty': 'No collection yet. Create one with +, then drag documents onto it.',
    'set.steuer': 'Taxes', 'stx.done': 'Tax return done', 'stx.props': 'Proposals ({n})', 'stx.props0': 'Proposals',
    'stx.intro': 'A tax case is one tax return. It collects from the chosen areas and gets its own collection every year. Ordnung! proposes generously, you say yes or no.',
    'stx.add': '+ Tax case', 'stx.ki': 'AI looks for further receipts',
    'stx.ki.hint': 'Only when the AI is switched on under “AI”. It only sees documents no rule proposed, each once.',
    'stx.closed': 'Finished years', 'stx.closed.none': 'No year finished yet.', 'stx.reopen': 'Bring back',
    'stx.name': 'Name', 'stx.name.ph': 'e.g. Max & Lena', 'stx.areas': 'Collects from', 'stx.owner': 'Collection belongs to',
    'stx.remove': 'Remove', 'stx.addyear': 'Add year', 'stx.addyear.btn': 'Add',
    'stx.addyear.open': 'Open: {years}', 'stx.addyear.ok': 'Collection “{name}” created.',
    'stx.saved': 'Saved.', 'stx.closed.line': '{year} · {name}: {n} document(s), finished on {date}',
    'stx.dlg.title': 'Proposals for {name}', 'stx.dlg.hint': 'Yes puts the document into the collection, No never proposes it again. Documents stay where they are.',
    'stx.all': 'Accept all', 'stx.ai': 'Let the AI search', 'stx.ai.busy': 'AI is searching …',
    'stx.ai.done': '{n} document(s) checked, {neu} new proposals.', 'stx.ai.more': ' {offen} left, click again.',
    'stx.declined': 'Declined', 'stx.close': 'Done', 'stx.yes': 'Yes', 'stx.no': 'No', 'stx.undo': 'Propose again',
    'stx.none': 'No open proposals.', 'stx.src.ki': 'AI', 'stx.src.regel': 'Rule', 'stx.to': 'belongs to',
    'stx.done.q': 'Tax return {year} for “{name}” done? The collection disappears from the list, documents stay where they are. It can be brought back under Settings → Taxes.',
    'stx.done.ok': 'Tax year {year} finished.', 'stx.reopened': 'The collection is back.',
    'st.trash': 'Trash', 'st.trash.days': 'Delete for good after', 'st.trash.unit': 'days',
    'st.trash.hint': 'Deleted documents go to the trash (.papierkorb in the archive). After this period Ordnung! deletes them for good, once a day. 0 means never.',
    'tr.rule': 'Documents are removed for good {n} days after deletion (Settings → Storage).',
    'tr.rule0': 'The trash is never emptied automatically (Settings → Storage).',
    'tr.left': '{n} day(s) left', 'tr.today': 'removed today',
    'dp.short': 'Duplicates', 'dp.title': 'Possible duplicates',
    'dp.intro': 'Documents that are probably the same page scanned twice: nearly all numbers on them – amounts, dates, reference numbers – match. Only documents of the same area are compared, PDFs and pictures with each other, Word files only with Word files. Deleted ones go to the trash.',
    'dp.empty': 'No possible duplicates found.', 'dp.same': '{n} % matching numbers', 'dp.samefile': 'identical file',
    'dp.keep': 'Not a duplicate', 'dp.back': '← List', 'dp.sync': 'scroll together',
    'dp.summary': '{both} of {all} numbers match · only left: {a} · only right: {b}', 'dp.trash': 'Delete', 'dp.trashed': '“{title}” is in the trash.', 'dp.loading': 'Searching …', 'dp.nopreview': 'There is no preview for this kind of file here. The text is above; “View” opens the file.', 'dp.gone': 'This document is no longer in the archive, perhaps deleted already. The list is reloaded.',
    'ib.similar': 'maybe a duplicate', 'ib.similar.long': 'Looks like a document already filed ({n} % matching numbers):',
    'tr.link': '🗑 Trash', 'tr.title': 'Trash', 'tr.deleted': 'Deleted', 'tr.from': 'Was in',
    'tr.intro': 'Deleted documents. “Restore” puts a document back where it was.',
    'acc.lang': 'Language', 'acc.lang.hint': 'For this account, on all devices.',
    "st.template": "Folder template",
    "st.template.add": "Create folders …",
    "st.template.hint": "Creates about 40 common household folders (banks, insurance, health …). Existing ones stay as they are. Single folders are created, renamed or deleted in the archive’s folder tree via ⋯.",
    "set.general": "General",
    "set.connections": "Connections",
    "set.about": "About",
    "gen.theme": "Colour scheme",
    "gen.theme.system": "Auto (like the system)",
    "gen.theme.light": "Light",
    "gen.theme.dark": "Dark",
    "gen.theme.hint": "For this browser. The button in the top bar switches it too.",
    "gen.accent": "Colour",
    "gen.accent.hint": "The colour of the bar, the start page and the selection. Applies to this account on all devices.",
    "gen.accent.std": "The app's own",
    "gen.accent.sonne": "Sunflower",
    "gen.accent.mandarine": "Tangerine",
    "gen.accent.koralle": "Coral",
    "gen.accent.lagune": "Lagoon",
    "gen.accent.himmel": "Sky blue",
    "gen.accent.lavendel": "Lavender",
    "gen.accent.limette": "Lime",
    "gen.accent.salbei": "Sage",
    "gen.accent.sand": "Sand",
    "gen.accent.schiefer": "Slate",
    "acc.pw": "Password",
    "acc.new.hint": "Minimum length: {min} characters. Other devices are signed out afterwards.",
    "st.archive.q": "Switch the archive folder to {path}? Ordnung! then reads that folder.",
    "st.ref.q": "Switch the learning set to {path}?",
    "ml.auth.label": "Refuse forged senders",
    "ml.auth.hint": "Relies on the mail server’s checks (SPF, DKIM, DMARC).",
    "usr.resettotp.label": "Reset second factor",
    "usr.resettotp.hint": "When the phone is lost. The account sets it up again afterwards.",
    "ai.mcp.moved": "Access for AI assistants (MCP) is under",
    "ai.inboxauto.label": "Ask automatically in the inbox",
    "ai.inboxauto.hint": "Asks the AI by itself when neither a rule nor an inbox folder helps.",
    "sec.nets.label": "Address ranges",
    "about.license": "Licence",
    "about.license.hint": "Free software: you may use, change and pass on Ordnung!. Whoever runs a changed version for others must publish its source code.",
    "about.links": "More",
    "about.manual": "Manual",
    "about.source": "Source code",
    'tr.empty': 'The trash is empty.', 'tr.view': 'View', 'tr.restore': 'Restore',
    'tr.restored': '“{title}” is back in {folder}.',
    'fo.menu': 'Edit folder', 'fo.new': 'New subfolder …', 'fo.newtop': 'New folder …', 'fo.rename': 'Rename or move …',
    'fo.delete': 'Delete folder', 'fo.new.q': 'Name of the new folder in “{folder}”:', 'fo.newtop.q': 'Name of the new folder:',
    'fo.rename.q': 'New name. Use “/” to move the folder as well (e.g. Insurance/Cosmos/Car):',
    'fo.delete.q': 'Delete folder “{folder}” and its empty subfolders?', 'fo.notempty': 'Only empty folders can be deleted.',
    'fo.renamed': 'Renamed. {rules} rule(s) updated.',
    'fm.rename': 'Rename …', 'fm.move': 'Move …', 'fm.rename.q': 'New name of the folder:',
    'fm.move.q': 'New place of the folder as a full path (e.g. Insurance/Cosmos/Car). Everything in it moves along, in all areas:',
    'fm.made': 'Folder “{folder}” created.', 'tree.newfolder': 'New folder',
    'op.trashed': '“{title}” moved to the trash.', 'op.undo': 'Undo', 'op.restored': 'Restored.',
    'op.moved': 'Moved {n} document(s) to “{folder}”.', 'op.moved.fail': '{n} not moved: {err}',
    'op.drag': '{n} document(s)',
    'tree.all': 'All folders', 'tree.root': 'Main folder', 'tree.expand': 'Expand all', 'tree.collapse': 'Collapse all', 'list.search': 'Search',
    'snd.tab': 'Senders', 'snd.tab.expert': 'Folders (experts)', 'snd.title': 'Senders',
    'snd.side': 'Who writes to you and where their post goes. Ordnung! learns while you file and asks whether to remember it.',
    'snd.intro': 'Who writes to you and which folder their post is in.',
    'snd.search': 'Search senders …', 'snd.docs': '{n} docs', 'snd.rename': 'Rename', 'snd.own': 'This is my own address',
    'snd.own.q': 'Is “{name}” ({domain}) your own address that should never count as a sender?',
    'snd.propose': 'Suggest a rule', 'snd.propose.none': 'No distinctive feature found – post from {name} looks here like elsewhere.',
    'snd.more': '+ {n} more folders', 'snd.none': 'No senders found.',
    'grade.green': 'sure', 'grade.yellow': 'mostly', 'grade.red': 'guessing or unknown',
    'learn.q': 'Shall Ordnung! remember this? From now on automatically:<br><b>{label}</b> → <b>{folder}</b>',
    'learn.meta': 'Fits {n} filed documents in this folder and none elsewhere.',
    'learn.meta0': 'New sender – no other documents from them yet.',
    'learn.name': 'Sender is called', 'learn.yes': 'Yes, from now on', 'learn.no': 'No',
    'learn.done': 'Remembered: {label} → {folder}.', 'learn.examples': 'For example:',
    'src.learned': 'learned',
    'tags.title': 'Tags', 'tags.ph': 'Tag …', 'tags.new': '+ tag', 'tags.add': 'Add tag', 'tags.remove': 'Remove tag',
    'tags.clearsel': 'Clear selection', 'tags.selall': 'Select all', 'tags.sel': '{n} selected',
    'tags.filter': 'Tag', 'tags.done': '{n} document(s) changed.', 'tags.del': 'Remove tag',
    'status.docs': '{n} documents', 'status.scan': 'scanned {t}', 'status.scanning': 'scanning …',
    'count.of': '{n} of {total}', 'area.none': '(none)',
    'status.texts': 'Texts {done}/{total}',
    'upd.btn': 'New version {v}', 'upd.title': 'New version {v}',
    'upd.intro': 'Installed: version {cur}. Your documents and settings are kept during the update – they live in your folders and the data folder, not in the container.',
    'upd.how': 'How to update', 'upd.notes': 'What’s new', 'upd.release': 'All changes ↗', 'upd.close': 'Close',
    'upd.unraid': 'Docker tab, click “update ready” on the container and choose “Apply update”.',
    'upd.syno': 'Container Manager → Image → “Update available” on the Ordnung! image → Update.',
    'upd.compose': 'in the folder with the compose.yml',
    'upd.card': 'New versions', 'upd.f.on': 'Look for new versions once a day',
    'upd.f.hint': 'Ordnung! asks version.worldgate.de. Only the app name, the installed version and the kind of installation (e.g. Docker) are sent – no identifier, no documents, no names. Only daily totals are counted there. Switch it off for good with VERSIONSPRUEFUNG=0.',
    'upd.f.locked': 'Switched off by VERSIONSPRUEFUNG=0.', 'upd.check': 'Check now', 'upd.checked': 'Checked.',
    'upd.state.new': 'Version {v} is available (installed: {cur}).', 'upd.state.ok': 'Up to date: version {cur} (last checked {d}).',
    'upd.state.never': 'Installed: version {cur}. Not checked yet.', 'upd.state.err': 'The last check on {d} failed (no internet?). Ordnung! tries again tomorrow.',
    'upd.state.off': 'Installed: version {cur}. The check is off.',
    'set.title': 'Settings', 'set.account': 'My account', 'set.users': 'Users', 'set.system': 'System',
    'set.ai': 'AI', 'set.back': '← Back to the archive', 'set.storage': 'Storage',
    'st.intro': 'Where the archive lives and which folders new documents come from. You can pick from the folders available to the container.',
    'st.inbox.note': 'Active inbox folders are read every minute (including subfolders). New documents show up in the inbox and are only filed after you confirm.',
    'ib.up': "⬆ Upload",
    'ib.up.title': "Upload PDFs, photos (straight from the iPhone camera, too) or Word files into the inbox",
    'ib.up.combine.q': "Combine {n} files into one document, e.g. the pages of a letter?\n\nOK = one document, Cancel = each file on its own.",
    'ib.up.busy': "Uploading {n} file(s) …",
    'ib.up.done': "{n} document(s) in the inbox.",
    'st.area.new': "New area",
    'st.area.name.ph': "Short name, e.g. house",
    'st.area.label.ph': "Display name, e.g. House Sample Road",
    'st.area.add': "Create area",
    'st.area.hint2': "An area is a top folder in the archive and does not have to belong to an account. Who may see or fill it is set afterwards under Users.",
    'st.area.added': "Area “{name}” created. Grant rights under Settings → Users.",
    'st.area.del': "Remove empty area",
    'st.area.del.q': "Remove the empty area “{name}”?",
    'err.invalid area name': "Short name: lowercase letters, digits, dot, hyphen or underscore.",
    'err.area exists': "This area already exists.",
    'err.area contains documents': "This area holds documents and cannot be removed.",
    "dm.menu": "Document menu",
    "dm.edit": "Edit properties …",
    "dm.open": "Open",
    "dm.download": "Download",
    "dm.folder": "Show in the folder tree",
    "dm.trash": "Move to trash",
    'alt.name': 'Old files', 'alt.tip': 'Old papers: hidden, but always at hand',
    'alt.search': 'Search old files too', 'alt.badge': 'Old files',
    'alt.doc.to': 'Move to old files', 'alt.doc.back': 'Take back from old files',
    'alt.fo.to': 'Move folder to old files …', 'alt.fo.back': 'Take folder back',
    'alt.fo.q': 'Move all {n} documents of “{folder}” to the old files?\n\nThey are kept, just no longer shown in the tree and the search, and can be taken back at any time.',
    'alt.moved': '{n} moved to the old files.', 'alt.restored': '{n} taken back from the old files.',
    'alt.failed': '{n} could not be moved (a file of the same name is already there).',
    'alt.years': 'Put away old documents …', 'alt.dlg': 'Old documents to the old files',
    'alt.dlg.years': 'Older than (years)',
    'alt.dlg.hint': 'The document date decides. Documents without a date stay where they are. The areas chosen above count.',
    'alt.dlg.count': '{n} documents before {date} would move:', 'alt.dlg.none': 'No documents before {date}.',
    'alt.dlg.more': '… and {n} more folders', 'alt.dlg.go': 'Move',
    'alt.bulk': 'To old files', 'alt.bulk.back': 'Take back',
    'err.already in the Altablage': 'This is already in the old files.',
    "dm.dlg": "Edit document",
    "dm.title": "Title",
    "dm.date": "Date",
    "dm.area": "Area",
    "dm.dir": "Folder",
    "dm.root": "(top level)",
    "dm.tags": "Tags",
    "dm.area.hint": "After saving, everyone who may read “{area}” sees it. Tags and folders (Mappen) are kept.",
    "dm.saved": "“{title}” saved.",
    "err.unknown area": "This area does not exist.",
    "err.no write access to the target area": "You may not file documents in the target area.",
    "err.target exists": "A file with this name already exists there.",
    'ib.title': 'Inbox', 'ib.short': 'Inbox', 'ib.s.new': 'To do', 'ib.s.filed': 'Filed (original left in the inbox)',
    'ib.s.dismissed': 'Dismissed', 'ib.rescan': 'Read inbox again', 'ib.agree': 'File matching ones',
    'ib.agree.hint': 'Files everything where rule and inbox folder agree.',
    'ib.agree.q': 'File {n} documents where rule and inbox folder agree?',
    'ib.agree.done': '{n} filed.', 'ib.agree.none': 'Nothing where rule and inbox folder agree.',
    'ib.summary': '{new} to do · {reading} being read · {filed} filed', 'ib.folder': 'Folder', 'ib.name': 'File name',
    'ib.ai': 'Ask AI', 'ib.ai.dlg.cancel': 'Cancel', 'ib.ai.pick': 'Which instruction?', 'ib.ai.pick.hint': 'Arrow keys choose, Enter asks the AI.', 'ib.ai.pick.edit': 'Edit instructions',
    'ai.prompts': 'Instructions for "Ask AI"', 'ai.prompts.hint': 'In the inbox you pick one of them, the default is preselected. Ordnung! adds the file name, the folder list, the document text and the answer format itself.',
    'ai.prompts.add': 'New instruction', 'ai.prompts.name': 'Name, e.g. "Erika\'s doctor letters"', 'ai.prompts.std': 'Default', 'ai.prompts.tpl': 'Insert template',
    'ai.prompts.tpl.ask': 'Replace the text with the built-in template?', 'ai.prompts.del': 'Delete', 'ai.prompts.last': 'One instruction has to stay.', 'ib.ai.run': 'AI is thinking …', 'ib.ai.done': 'AI suggestion applied ({cost} $).',
    'ib.delete': 'Delete', 'ib.delete.q': 'Delete “{name}” for good? The file is removed from the inbox folder and cannot be brought back.',
    'err.cannot delete': 'The file could not be deleted (inbox folder read-only?).',
    'ib.dismiss': 'Dismiss', 'ib.undismiss': 'Bring back', 'ib.file': 'File', 'ib.filed': 'Filed as {path}.',
    'ib.learn': 'No matching rule – let Ordnung! suggest rules for this folder?', 'ib.learn.link': 'To the rules',
    'ib.reading': 'Reading text …', 'ib.nosugg': 'no suggestion', 'ib.dup': 'already filed',
    'ib.dup.long': 'Exactly this file (identical content) is already in the archive:', 'ib.dup.force': 'File anyway',
    'ib.dup.open': 'Open the filed copy',
    'ib.src.rule': 'Rule', 'ib.src.folder': 'Inbox folder', 'ib.src.ai': 'AI',
    'ib.why.rule': 'Rule: {conds}', 'ib.why.folder': 'Sits in the inbox under “{folder}”.', 'ib.why.ai': 'AI: {reason}',
    'ib.why.none': 'Neither a rule nor the inbox folder give a hint. Choose a folder or ask the AI.',
    'ib.conflict': 'The hints disagree – please check.',
    'ib.ro': 'The archive is mounted read-only (the Paperless originals). Filing works once you switch to a fresh archive under Settings → Storage.',
    'ib.noinbox': 'No inbox folder is active yet. Add one under Settings → Storage and set it to “active”.',
    'ib.empty': 'The inbox is empty. New files show up here within a minute.',
    'ib.pick': 'Pick a document on the left.', 'ib.text': '{pages} pages · {method}', 'ib.text.none': 'no text recognised',
    'ib.area.pick': '– choose area –',
    'err.archive is read-only for filing': 'The archive is mounted read-only – filing works after switching to a fresh archive.',
    'err.unknown area': 'Please choose an area.', 'err.title missing': 'Please enter a title.',
    'err.invalid date': 'Please enter a valid date.', 'err.no text yet': 'The text has not been read yet.',
    'err.area excluded from AI': 'This area must not be sent to the AI.', 'err.file changed – please reload': 'The file changed – please reload.',
    'err.already in the archive': 'This file is already in the archive: {path}',
    'st.ref': 'Learning set', 'st.ref.none': 'no learning set',
    'st.ref.hint': 'Documents sorted already, used to measure and learn rules – e.g. the old Paperless originals. Only read, never shown in the archive.',
    'st.switch': 'Start over with a fresh archive', 'st.switch.path': 'New archive', 'st.switch.go': 'Switch archive …',
    'st.switch.hint': 'The current archive becomes the learning set, the chosen folder the new, writable archive. Rules and folder descriptions move to the folder names of the import plan, the plan\'s target folders become template folders. Nothing is copied, moved or deleted on disk.',
    'st.switch.q': 'Switch the archive to {new}?\n\n{old} becomes the learning set (read-only). The archive is empty afterwards until documents come in through the inbox.',
    'st.switch.ok': 'Switched: {rules} rules moved to new folder names, {folders} template folders added.',
    'err.new archive folder must be writable': 'The new archive folder must be writable.',
    'err.choose a different absolute folder': 'Please choose a different, full path.',
    'err.old and new archive must not overlap': 'Old and new archive must not be inside each other.',
    'err.learning set folder not readable': 'The learning set folder is missing or not readable.',
    'err.learning set and archive must not overlap': 'Learning set and archive must not be inside each other.',
    'ai.inboxauto': 'Inbox: ask the AI automatically when neither a rule nor the inbox folder helps',
    'rules.ref': 'learning set',
    'imp.title': 'Import', 'imp.intro': 'This only plans where each folder goes on import. Nothing is copied or moved.',
    'imp.f.todo': 'Hints and changes', 'imp.f.open': 'Still open', 'imp.f.all': 'All folders', 'imp.search': 'Search folders …',
    'imp.confirmall': 'Confirm all', 'imp.preview': 'Target structure', 'imp.confirm': 'Confirm', 'imp.reset': 'Suggestion',
    'imp.toparent': 'Into parent folder', 'imp.docs': '{n} docs', 'imp.ok': 'confirmed', 'imp.empty': 'Nothing to do in this view.',
    'imp.k.docs': 'Documents', 'imp.k.before': 'Folders now', 'imp.k.after': 'Folders after', 'imp.k.moves': 'Folders change',
    'imp.k.noarea': 'Docs without area', 'imp.k.open': 'still open',
    'imp.r.double': 'doubled level merged', 'imp.r.spelling': 'spelling unified',
    'imp.h.no_area': 'no area – please assign', 'imp.h.single': 'only 1 document', 'imp.h.scattered': 'same name also under: {list}',
    'imp.confirmall.q': 'Confirm all mappings as they stand – including those not shown? (Folders without an area stay open.)',
    'rules.title': 'Rules', 'rules.intro': 'Pick a folder on the left. Rules will file new documents automatically later; every rule is checked against the existing archive.',
    'rules.summary': '{n} rules in {f} folders', 'rules.card': 'Folder description', 'rules.card.hint': 'Optional: one or two sentences on what belongs here. Helps the AI when filing and you when searching later.',
    'rules.desc.ph': 'e.g. Home insurance: policy, premium invoices, claims',
    'rules.rules': 'Rules', 'rules.new': 'New rule', 'rules.addcond': '+ condition (and)', 'rules.test': 'Check against archive',
    'rules.none': 'No rules for this folder yet.', 'rules.suggest': 'Suggestions', 'rules.suggest.run': 'Find suggestions',
    'rules.suggest.hint': 'No AI involved: identifiers and words that are frequent in this folder and (almost) never elsewhere.',
    'rules.suggest.none': 'No distinctive features found.', 'rules.suggest.busy': 'Searching …',
    'rules.nodocs': 'This folder holds no documents of its own, only subfolders. Rules and suggestions belong to the subfolders.',
    'err.folder has no documents of its own': 'This folder holds no documents of its own, only subfolders.',
    'rules.gen': 'Create rules from the archive',
    'rules.gen.q': 'Create up to 3 rules for every folder with at least 2 documents, without a single outsider (no AI, free). Folders that already have rules are skipped. This takes a few minutes. Start?',
    'rules.gen.run': 'Running: {done} of {total} folders, {rules} rules …',
    'rules.gen.done': 'Done: {rules} rules for {fwr} folders, covering {covered} documents.',
    'src.starter': 'standard', 'rules.starter': 'Adopt standard rules',
    'rules.starter.q': 'Measure the shipped standard rules against your archive and put each one into the folder where it finds its documents? Rules that fit nowhere well are left out. Please check – measured does not always mean sensible:',
    'rules.starter.done': '{added} standard rules adopted, {skipped} did not fit anywhere well enough.',
    'src.auto': 'automatic', 'src.ai': 'AI', 'src.suggestion': 'suggestion', 'src.manual': 'own',
    'rules.ai.run': 'AI suggestions', 'rules.ai.busy': 'The AI reads sample documents and proposes rules …',
    'rules.ai.meta': '{model} · {samples} sample documents · {seconds} s · {cost} $',
    'rules.ai.none': 'The AI found no usable rules.',
    'err.no documents that may be sent to the AI': 'This folder only holds documents from areas that must not be sent to the AI.',
    'err.AI is disabled': 'AI is not switched on in the settings.',
    'rules.take': 'Accept', 'rules.adapt': 'Adjust', 'rules.docs': '{n} documents', 'rules.and': 'and',
    'rules.stats': '{inside} of {total} in the folder', 'rules.out': '{n} outside', 'rules.out0': '0 outside ✓',
    'rules.outliers': 'Would also catch:', 'rules.missed': 'Not caught:', 'rules.active': 'active',
    'rules.delete.q': 'Really delete this rule?', 'rules.saved': 'Saved.',
    'cond.contains': 'Text contains', 'cond.id': 'Identifier (spaces ignored)', 'cond.regex': 'Regular expression',
    'err.condition too short (min. 3 characters)': 'A condition needs at least 3 characters.',
    'err.a rule needs at least one condition': 'A rule needs at least one condition.',
    'fo.intro': 'The folder structure is shared by all areas. A folder appears in an area only with its first document – empty folders show up here, in the rules and in the import only.',
    'fo.readonly': 'The archive is mounted read-only: folders with documents can be renamed or moved after the import. Empty folders always work.',
    'set.folders': 'Folders', 'fo.new.ph': 'New folder, e.g. Car/Insurance', 'fo.add': 'Create',
    'fo.starter': 'Starter template “Household”', 'fo.starter.q': 'Create about 40 common household folders (banks, insurance, health …)? Existing ones stay unchanged.',
    'fo.starter.ok': '{n} folders created.', 'fo.added': 'Folder created.', 'fo.sub': '+ Subfolder', 'fo.rename': 'Rename / move',
    'fo.delete': 'Delete', 'fo.delete.q': 'Delete the empty folder “{name}” and its empty subfolders?', 'fo.docs': '{n} docs', 'fo.empty': 'empty',
    'fo.renamed': 'Renamed. {rules} rules moved along.', 'fo.sub.ph': 'Name of the subfolder',
    'err.folder exists': 'This folder already exists.', 'err.folder contains documents': 'This folder holds documents and cannot be deleted.',
    'err.archive is read-only': 'The archive is mounted read-only – folders with documents can be renamed after the import.',
    'err.cannot move a folder into itself': 'A folder cannot be moved into itself.', 'err.empty folder name': 'Please enter a name.',
    'st.areas': 'Areas', 'st.areas.hint': 'Display name per area. Leave empty to use the matching account’s display name or the folder name.',
    'st.archive': 'Archive folder', 'st.path': 'Path', 'st.browse': 'Browse', 'st.inboxes': 'Inbox folders',
    'st.add': 'Add inbox folder', 'st.name': 'Name', 'st.area': 'Area', 'st.area.none': 'choose when filing',
    'st.enabled': 'active', 'st.after': 'After filing', 'st.after.move': 'move original to “_importiert”',
    'st.after.keep': 'leave original in the inbox', 'st.remove': 'Remove',
    "st.after.delete": "delete original once the copy is verified",
    "st.after.days": "Delete after",
    "st.after.days.hint": "Ordnung! first compares the archive copy with the original (checksum) and deletes only if both are identical. 0 = right after filing, otherwise the original waits that long in “_importiert”. Files already there are cleaned up once a day as well, again only when verified.",
    "err.invalid delete_days": "Days until deletion must be between 0 and 3650.",
    'st.ok.rw': 'exists · readable · writable', 'st.ok.ro': 'exists · read-only', 'st.missing': 'missing or not readable',
    'st.files': '{n} files inside', 'st.saved': 'Saved.', 'st.choose': 'Choose this folder', 'st.up': 'one level up',
    'st.roots': 'Available folders', 'st.nodirs': 'no subfolders',
    'err.archive folder not readable': 'The archive folder is missing or not readable.',
    'err.inbox and archive must not overlap': 'Inbox and archive must not be inside each other.',
    'err.absolute path required': 'Please enter a full path (starting with /).',
    'ai.intro': 'The AI only makes suggestions. Documents are filed by verified rules or after your confirmation.',
    'ai.enabled': 'Use AI suggestions', 'ai.provider': 'Provider', 'ai.openai': 'Other OpenAI-compatible server', 'ai.ollama': 'Ollama (own server)',
    'ai.baseurl': 'Server address', 'ai.model': 'Model', 'ai.key': 'API key', 'ai.clearkey': 'Remove',
    'ai.limit': 'Monthly limit (USD)', 'ai.exclude': 'Never send to the AI', 'ai.test': 'Test connection',
    'ai.key.set': 'stored ({hint}) – leave empty to keep', 'ai.key.none': 'no key stored yet',
    'ai.key.local': 'usually not needed for local servers',
    'ai.price': '{input} $ / {output} $ per million tokens (input / output)', 'ai.price.none': 'unknown price – usage is counted in tokens only',
    'ai.usage': '{month}: {cost} $ spent, {calls} requests', 'ai.saved': 'Saved.',
    'ai.testing': 'Testing …', 'ai.test.ok': 'Answer from {model} in {seconds} s: “{text}” ({cost} $)',
    'err.no API key': 'No API key stored.', 'err.API key rejected': 'The API key was rejected.',
    'err.monthly limit reached': 'The monthly limit has been reached.', 'err.no server address': 'The server address is missing.',
    'err.cannot reach the Anthropic API': 'The Anthropic API cannot be reached.',
    'err.unknown model': 'The provider does not know the model “{model}”.',
    'err.not an Anthropic key': 'This is not an Anthropic key (those start with sk-ant-). Did a password manager fill the field?',
    'ai.other': 'Enter another model …', 'ai.reload': 'Reload list',
    'ai.models.loading': 'Asking for available models …', 'ai.models.live': '{n} models from the provider',
    'ai.models.builtin': 'Built-in list – could not ask the provider: {reason}',
    'acc.who': 'Signed in as {name}', 'acc.old': 'Current password', 'acc.new': 'New password',
    'acc.change': 'Change password', 'acc.ok': 'Password changed.',
    "login.code": "Code from the app",
    "login.code.hint": "Or one of your recovery codes.",
    "login.need.code": "Please enter the code from your authenticator app.",
    "login.bad.code": "The code is wrong or was already used.",
    "login.locked": "Too many failed attempts. Please try again in {s} seconds.",
    "login.need.2fa": "From outside, signing in needs a second factor. Set it up at home under Settings → My account.",
    "acc.ok.out": "Password changed. {n} other devices were signed out.",
    "mfa.title": "Second factor",
    "mfa.state.on": "On. From outside, Ordnung! asks for the code from the app. {n} recovery codes left.",
    "mfa.state.off": "Not set up. With a second factor, a stolen password is no longer enough to get in from outside.",
    "mfa.setup": "Set up",
    "mfa.scan": "Scan the code with an authenticator app (for example Bitwarden, 2FAS, Aegis or Google Authenticator), then enter the six digits it shows.",
    "mfa.manual": "Or enter it by hand:",
    "mfa.confirm": "Turn on",
    "mfa.codes.hint": "Your recovery codes. Each gets you in once if your phone is gone. Store them safely now, for example in your password manager. Ordnung! will not show them again.",
    "mfa.copy": "Copy",
    "mfa.copied": "Copied.",
    "mfa.done": "I have saved them",
    "mfa.renew": "New recovery codes",
    "mfa.off": "Turn off second factor",
    "mfa.code.or": "Code or recovery code",
    "mfa.off.btn": "Turn off",
    "mfa.off.q": "Really turn off the second factor? From outside, the password alone will be enough again.",
    "mfa.off.ok": "The second factor is off.",
    "ses.title": "Signed-in devices",
    "ses.others": "Sign out all others",
    "ses.this": "this device",
    "ses.out": "from outside",
    "ses.in": "home network",
    "ses.mfa": "with code",
    "ses.seen": "last seen {time}",
    "ses.since": "signed in {time}",
    "ses.end": "Sign out",
    "ses.ended": "{n} devices signed out.",
    "usr.mfa": "Second factor",
    "usr.mfa.on": "on",
    "usr.mfa.off": "off",
    "usr.signout": "Sign out on all devices",
    "usr.resettotp": "Reset second factor (if the phone is lost)",
    "set.security": "Security",
    "setup.intro": "Welcome! There is no account yet. Create the first administrator now – more accounts follow later under Settings → Users.",
    "setup.name": "Display name",
    "setup.pass2": "Repeat password",
    "setup.hint": "At least 8 characters. If the app can be reached from the internet, choose a longer one and set up the second factor afterwards under My account.",
    "setup.submit": "Create account",
    "setup.mismatch": "The two passwords differ.",
    "setup.short": "The password is too short (minimum length: {min}).",
    "setup.badname": "User name: lowercase letters, digits, dot, hyphen and underscore only.",
    "setup.outside": "The first setup only works from the home network. Open Ordnung! at home or through the VPN.",
    "setup.done": "There is an account already – please sign in.",
    "chk.title": "Archive check",
    "chk.intro": "Reads every document in full and compares it with a register of its own: is everything still there, and still the same? The check only reads, it never changes your files.",
    "chk.now": "Check now",
    "chk.running": "Checking: {done} of {total} documents",
    "chk.starting": "Starting the check …",
    "chk.never": "Not checked yet. The first run takes stock, from the second one on it compares.",
    "chk.first": "Stock taken on {time}: {files} documents ({size}). Comparing starts with the next run.",
    "chk.ok": "Everything is fine. {files} documents ({size}) read on {time}.",
    "chk.bad": "Needs attention: {n} open. Last checked on {time}, {files} documents ({size}).",
    "chk.notes": "Notes: {n}",
    "chk.more": "… and {n} more",
    "chk.since": "Reported on {time}.",
    "chk.accept": "Accept",
    "chk.accept.title": "Take the present state as correct. Your files are not touched.",
    "chk.accept.q": "Take the present state as correct? Your files are not touched, but this will not be reported again.",
    "chk.k.unreachable": "Can the archive be reached at all?",
    "chk.w.unreachable": "The folder is missing, empty or unreadable, although {known} documents are known. Nothing was compared.",
    "chk.k.mass_missing": "{count} of {known} documents are missing at once",
    "chk.w.mass_missing": "That looks more like an archive that is not fully mounted than like deleted documents. For example: {examples}",
    "chk.k.mass_changed": "{count} of {known} documents have different content at once",
    "chk.w.mass_changed": "If this was not your doing, look at a few of them before old backups are overwritten. For example: {examples}",
    "chk.k.damaged": "Damaged",
    "chk.w.silent": "The content is different although the modification date stayed the same. Last fine on {good}.",
    "chk.w.empty": "The file is empty. Last fine on {good}.",
    "chk.w.no_pdf": "The file is no longer a readable PDF. Last fine on {good}.",
    "chk.k.missing": "Missing",
    "chk.w.missing": "Neither moved nor in the trash. Last seen on {good}.",
    "chk.k.invalid": "Odd",
    "chk.i.empty": "The file has been empty since it was first checked.",
    "chk.i.no_pdf": "The file is called PDF but is not one.",
    "chk.k.unreadable": "Unreadable",
    "chk.w.unreadable": "{error}",
    "chk.w.folder": "This folder cannot be opened, its content was not checked.",
    "chk.k.database": "Database damaged",
    "chk.w.database": "{error}",
    "chk.k.settings": "Settings unreadable",
    "chk.w.settings": "The file in the data folder is damaged, so Ordnung! may be using defaults here.",
    "chk.k.index": "Search incomplete",
    "chk.w.index": "{unsearchable} documents are missing from the full-text search, {orphans} entries belong to no document.",
    "chk.k.register": "Register started anew",
    "chk.w.register": "The register of this check was damaged. The old file is kept as {aside} in the data folder.",
    "chk.k.leftover": "Left behind",
    "chk.w.leftover": "An unfinished file, older than a day. It does no harm.",
    "chk.k.changed": "Changed elsewhere",
    "chk.w.changed": "New content, changed on {date}, not through Ordnung!. This note goes away by itself after 30 days.",
    "sys.f.check": "Check the archive",
    "sys.f.check.hint": "Reads the whole archive every time. For a very large archive, weekly is enough.",
    "sys.f.check.0": "off",
    "sys.f.check.1": "daily",
    "sys.f.check.7": "weekly",
    "sys.f.check.30": "every 30 days",
    "sys.f.check.n": "every {n} days",
    "sys.f.checkhour": "Check from (hour)",
    "sec.n.check": "new findings of the archive check",
    "err.changed since the check": "The file has changed since the check. Please check again.",
    "err.check is running": "The check is running. Please wait a moment.",
    "err.archive not reachable": "The archive cannot be read completely right now.",
    "sys.work": "Background work",
    "sys.f.ocr": "Text recognition for scans",
    "sys.f.ocr.hint": "Reads text from scanned pages so the search finds them. Off: only documents with embedded text become searchable.",
    "sys.f.lang": "Languages",
    "sys.f.pages": "At most pages per document",
    "sys.f.rescan": "Rescan every (min.)",
    "sys.f.workers": "Documents read at the same time",
    "sys.f.hint": "Changes apply at once, no restart. Documents already read are not read again.",
    "sys.f.defaults": "Defaults",
    "sys.f.langs": "Installed: {list}. Join several with +, e.g. deu+eng.",
    "sys.f.nolangs": "Tesseract is not installed, text recognition is not possible.",
    "sys.f.cpus": "The machine has {n} cores. More at once is faster but loads the server more.",
    "sec.nets": "Home network",
    "sec.nets.hint": "Address ranges that count as “at home” (LAN, VPN). Everything else is “outside”. Leave empty for the default.",
    "sec.nets.here": "Your address right now: {ip} ({where}).",
    "sec.nets.in": "counts as home",
    "sec.nets.out": "counts as outside",
    "err.own address": "Your own address {ip} would then no longer count as home. Include its range.",
    "err.not a network": "“{net}” is not an address range (example: 192.168.1.0/24).",
    "err.range": "Please a number from {low} to {high}.",
    "err.languages like deu+eng": "Please give languages like deu+eng.",
    "set.api": "API",
    "api.intro": "Everything the interface does is also available through the REST API under /api/, for scripts, shortcuts or Home Assistant.",
    "api.keys": "API keys",
    "api.keys.hint": "Give every program its own key, so one can be revoked on its own. “Read and write” opens everything like an administrator, “Read only” shows all areas but changes nothing.",
    "api.col.name": "Name",
    "api.col.right": "Right",
    "api.col.made": "Created",
    "api.col.last": "Last used",
    "api.none2": "No key yet. The API then only works with a signed-in browser.",
    "api.name.ph": "Name, e.g. Claude or mail sorter",
    "api.right.write": "Read and write",
    "api.right.read": "Read only",
    "api.right.app": "Other app (Wissen!): Aufstellungen, deadlines and contracts, on behalf of a person",
    "api.add": "Create key",
    "api.fresh": "This is the new key. Copy it now – it is shown only once.",
    "api.never": "never",
    "api.renew": "Renew",
    "api.renew.q": "Create a new key for “{name}”? The current one stops working at once.",
    "api.del.q2": "Delete the key “{name}”? Programs using it can no longer get in.",
    "api.saved": "“{name}” saved.",
    "err.a key with this name exists": "There is already a key with this name.",
    "err.name must have 1 to 60 characters": "The name needs 1 to 60 characters.",
    "mcp.title": "Access for AI assistants (MCP)",
    "mcp.hint": "Through this access an AI assistant such as Claude can search Ordnung! and read documents and – with a key that may write – set tags, rename, move, put into the trash and file the inbox. Rights and the trash apply as in the interface; nothing is deleted for good.",
    "mcp.on": "Switch MCP access on",
    "mcp.url": "Address",
    "mcp.keys": "The assistant signs in with an API key. Create keys above under “API keys”, read-only or read and write.",
    "mcp.keys.link": "To the API keys",
    "mcp.saved.on": "MCP access is on.",
    "mcp.saved.off": "MCP access is off.",
    "api.copy": "Copy",
    "api.del": "Delete",
    "api.copied": "Key copied",
    "api.ref": "All endpoints",
    "api.ref.hint": "Ordnung! describes its own API: every endpoint with parameters and response, to try out right in the browser (with your sign-in).",
    "api.open": "Open API reference",
    "api.guide": "Guide with examples",
    "sec.policy": "Sign-in",
    "sec.ext": "From outside only with a second factor",
    "sec.ext.hint": "Accounts without a second factor can then sign in only from the home network. This can only be turned on once your own account has one.",
    "sec.int": "Ask for the second factor at home too",
    "sec.int.hint": "Otherwise the password is enough at home. From outside, Ordnung! always asks for the code if an account has a second factor.",
    "sec.min": "Minimum password length",
    "sec.min.hint": "Applies to new passwords, existing ones stay valid. If Ordnung! can be reached from the internet, long passwords and a second factor are a good idea.",
    "sec.without": "Still without a second factor: {names}. These accounts will then only get in from the home network.",
    "sec.ntfy": "Notifications via ntfy",
    "sec.url": "Topic address",
    "sec.token": "Access token",
    "sec.token.set": "saved – leave empty = unchanged",
    "login.or": "or",
    "login.oidc": "Sign in with {name}",
    "login.oidc.unreachable": "{name} is not answering right now. Please sign in here with user and password.",
    "login.oidc.noaccount": "There is no account for you here yet. Please ask the administrator.",
    "login.oidc.denied": "Signing in with {name} was cancelled.",
    "login.oidc.expired": "Signing in took too long. Please try again.",
    "login.oidc.failed": "Signing in with {name} did not work. Please try again.",
    "login.oidc.confirm": "To link your account with {name}, please sign in once with user and password. The rest happens by itself.",
    "login.oidc.nopassword": "{name} knows you, but your account here is not linked yet and has no password. Please ask the administrator for one, then try again.",
    "err.damaged file": "One of the app’s files is damaged. It has been left as it is; the log has the details.",
    "err.an administrator needs a password before the provider changes": "Please give an administrator a password first. Otherwise nobody could get in after the provider changes.",
    "err.monthly limit must be 0 or more": "The monthly limit cannot be negative. 0 means no limit.",
    "err.server address must start with http:// or https://": "The server address must start with http:// or https://.",
    "err.API key belongs to another provider or address": "The API key belongs to another provider or address. Please enter it again for this one.",
    "err.field": "The field “{field}” is not accepted: {why}",
    "oidc.title": "Sign-in through Pocket ID",
    "oidc.intro": "Instead of user and password, people sign in with their passkey at Pocket ID (or another OpenID Connect provider). User and password always keep working – so you get in even when the provider is down.",
    "oidc.on": "Turn on",
    "oidc.on.hint": "The sign-in page then shows a second button.",
    "oidc.issuer": "Provider address",
    "oidc.client": "Client ID",
    "oidc.secret": "Client secret",
    "oidc.callback": "Callback address",
    "oidc.copy": "Copy",
    "oidc.copied": "Copied.",
    "oidc.callback.hint": "Enter this at the provider (in Pocket ID: the client's callback URL).",
    "oidc.name": "Text on the button",
    "oidc.name.hint": "“Sign in with …”.",
    "oidc.create": "Create new accounts",
    "oidc.create.hint": "Someone signing in through the provider for the first time gets a plain account without administrator rights. An account with the same user name is linked. Off: existing accounts only.",
    "oidc.linked": "Linked: {names}",
    "oidc.linked.none": "No account linked yet – that happens at the first sign-in through the provider.",
    "oidc.test": "Check connection",
    "oidc.test.ok": "The provider answers ({issuer}).",
    "err.provider address must start with https://": "The provider address must start with https://.",
    "err.provider address, client ID and secret are needed first": "Turning it on needs address, client ID and secret.",
    "err.provider unreachable": "The provider does not answer.",
    "err.provider refused": "The provider refused the request.",
    "err.issuer mismatch": "No matching provider answers at this address.",
    "err.no provider address": "Please enter the provider address first.",
    "usr.oidc": "Pocket ID",
    "sec.when": "Notify on",
    "sec.n.ext": "every sign-in from outside",
    "sec.n.lock": "an account locked after failed attempts",
    "sec.n.2fa": "changes to the second factor and used recovery codes",
    "sec.test": "Test message",
    "sec.test.ok": "Test message sent.",
    "sec.saved": "Saved.",
    "sec.where.in": "You are signed in from the home network.",
    "sec.where.out": "You are signed in from outside.",
    "err.invalid code": "The code is wrong.",
    "err.second factor already on": "The second factor is already on.",
    "err.no second factor being set up": "Please start the setup again.",
    "err.set up your own second factor first": "Set up the second factor for your own account first, or you would lock yourself out from outside.",
    "err.ntfy address must start with http:// or https://": "The ntfy address must start with http:// or https://.",
    "err.cross-site request refused": "Request from a foreign page refused.",
    "err.only for personal accounts": "This only works with a personal account.",
    "err.not configured": "Enter a topic address and save first.",
    'usr.new': 'New user', 'usr.edit': 'Edit user {name}', 'usr.name': 'User',
    'usr.display': 'Display name', 'usr.pass': 'Password', 'usr.pass.keep': 'leave empty = unchanged',
    'usr.role': 'Role', 'usr.areas': 'Areas', 'usr.admin': 'Administrator (sees all areas, may change settings)',
    'usr.adminrole': 'Admin', 'usr.userrole': 'User', 'usr.all': 'all', 'usr.none': 'none',
    'usr.delete.q': 'Really delete user {name}?', 'usr.saved': 'Saved.',
    'perm.none': 'no access', 'perm.read': 'read', 'perm.write': 'read + write',
    'fld.title': "Fields",
    'fld.none': "none",
    'fld.count': "{n} value(s)",
    'fld.ki.open': "{n} from the AI, unchecked",
    'fld.vorlage': "Template",
    'fld.v.none': "No template",
    'fld.v.vertrag': "Contract",
    'fld.v.kaufbeleg': "Purchase receipt",
    'fld.v.rechnung': "Invoice",
    'fld.ki': "AI",
    'fld.ki.tip': "Read by the AI, not confirmed yet",
    'fld.ok.one': "Correct – confirm",
    'fld.ok.all': "Confirm all AI values",
    'fld.del': "Remove field",
    'fld.new': "+ Own field",
    'fld.new.ph': "Name, e.g. meter_number",
    'fld.new.bad': "Name: letters, digits and _ (at most 40).",
    'fld.t.text': "Text",
    'fld.t.betrag': "Amount",
    'fld.t.datum': "Date",
    'fld.t.zahl': "Number",
    'fld.t.dauer': "Period",
    'fld.dauer.ph': "e.g. 3 months",
    'fld.saved': "Saved.",
    'fld.ai': "Suggest fields with AI",
    'fld.ai.busy': "AI is reading …",
    'fld.ai.done': "The AI suggested values – please check them.",
    'fld.ai.none': "The AI found nothing that fits.",
    'fld.ib.hint': "Taken over as an AI suggestion when filed; confirm it in the preview.",
    'fld.f.anbieter': "Provider",
    'fld.f.vertragsnummer': "Contract number",
    'fld.f.kundennummer': "Customer number",
    'fld.f.betrag': "Amount",
    'fld.f.intervall': "Interval",
    'fld.f.beginn': "Start",
    'fld.f.mindestlaufzeit_monate': "Minimum term (months)",
    'fld.f.verlaengerung_monate': "Renewal (months)",
    'fld.f.kuendigungsfrist': "Notice period",
    'fld.f.ende': "End",
    'fld.f.haendler': "Seller",
    'fld.f.artikel': "Item",
    'fld.f.preis': "Price",
    'fld.f.kaufdatum': "Purchase date",
    'fld.f.garantie_monate': "Warranty (months)",
    'fld.f.seriennummer': "Serial number",
    'fld.f.aussteller': "Issuer",
    'fld.f.rechnungsnummer': "Invoice number",
    'fld.f.zahlungsziel': "Due date",
    'fld.o.monatlich': "monthly",
    'fld.o.vierteljährlich': "quarterly",
    'fld.o.halbjährlich': "half-yearly",
    'fld.o.jährlich': "yearly",
    'fld.o.einmalig': "once",
    'btn.cancel': 'Cancel', 'btn.save': 'Save', 'btn.edit': 'Edit', 'btn.delete': 'Delete',
    'sys.version': 'Version', 'sys.docs': 'Documents', 'sys.scan': 'Last scan', 'sys.texts': 'Texts extracted',
    'sys.ocr': 'Pages via OCR', 'sys.ocrstate': 'Text recognition (OCR)', 'sys.on': 'active', 'sys.off': 'not available',
    'sys.err.title': "Documents without readable text",
    'sys.err.hint': "These documents open fine, only their text is missing from the full-text search. Title and folder still find them.",
    'sys.err.password': "password-protected – Ordnung! cannot read the text",
    'sys.err.missing': "file was missing while reading – will be retried",
    'sys.err.damaged': "file damaged or not a valid PDF",
    'sys.err.other': "Unknown error",
    'sys.err.retry': "Read again",
    'sys.err.retried': "{n} document(s) are being read again.",
    'sys.errors': 'Read errors', 'sys.mode': 'Archive', 'sys.readonly': 'read-only', 'sys.writable': 'writable',
    'sys.rescan': 'Rescan folders now', 'sys.rescan.ok': 'Scan started.',
    'err.user exists': 'This user already exists.', 'err.invalid user name': 'Only lowercase letters, digits, . _ - allowed.',
    'err.last administrator': 'The last administrator cannot be removed.',
    'err.wrong password': 'Current password is wrong.', 'err.cannot delete yourself': 'You cannot delete yourself.',
    'err.cannot remove your own admin role': 'You cannot give up your own admin role.',
    'usr.emails': 'E-mail addresses', 'usr.emails.hint': 'The mail inbox accepts PDFs from these addresses. Separate several with commas.',
    'usr.mailarea': 'Mails belong to', 'usr.mailarea.auto': 'automatic (own area)',
    'set.mail': 'Mail inbox',
    'ml.intro': 'Send or forward PDFs to an address of their own, from the iPhone for example. Ordnung! collects the mails every minute and puts the PDF attachments into the inbox, with the text of the mail as a PDF of its own (beside attachments only if it is more than a line or two). Only mails from addresses stored with a user are taken; the user decides the area. Everything else stays in the mailbox, moved to “Abgelehnt” and deleted after the set number of days.',
    'ml.enabled': 'Collect mails', 'ml.host': 'IMAP server', 'ml.user': 'User', 'ml.pass': 'Password',
    'ml.pass.set': 'saved – leave empty to keep', 'ml.folder': 'Mailbox folder',
    'ml.auth': 'Refuse forged senders (SPF/DKIM/DMARC of the mail server)',
    'ml.days': 'Delete refused mails after', 'ml.days.unit': 'days (0 = at once)', 'err.invalid number of days': 'Invalid number of days.',
    'ml.senders': 'Known senders', 'ml.senders.edit': 'Enter addresses with the users',
    'ml.senders.none': 'No user has an e-mail address yet – until then every mail is refused.',
    'ml.area.pick': 'choose the area when filing',
    'ml.test': 'Test connection', 'ml.test.ok': 'Connection works, {n} mail(s) waiting.',
    'ml.fetch': 'Collect now', 'ml.fetch.ok': '{n} mail(s) collected, {files} PDF(s) in the inbox.', 'ml.fetch.busy': 'Already running.',
    'ml.log': 'Recently received', 'ml.log.none': 'No mails collected yet.',
    'ml.ev.ok': '{n} PDF(s) → inbox ({area})', 'ml.ev.unknown_sender': 'refused: unknown sender',
    'ml.ev.forged': 'refused: sender not genuine (SPF/DKIM)', 'ml.ev.no_pdf': 'refused: neither text nor a PDF attachment',
    'ml.ev.error': 'error, will be retried: {detail}',
    'err.invalid e-mail address': 'Not a valid e-mail address: {address}',
    'err.e-mail address taken': 'The address {address} already belongs to {name}.',
    'err.mail connection failed': 'Cannot reach the mailbox: {detail}',
    'err.server, user and password are needed': 'Enter server, user and password.',
    'err.invalid port': 'Invalid port.',
  },
};
const LANGS = ['de', 'en', 'fr', 'it'];
// the account's choice (remembered in this browser), else the browser language
let LANG = (() => {
  let saved = null;
  try { saved = JSON.parse(localStorage.getItem('ordnung.lang')); } catch { /* none */ }
  if (LANGS.includes(saved)) return saved;
  const nav = (navigator.language || 'de').slice(0, 2).toLowerCase();
  return LANGS.includes(nav) ? nav : 'en';
})();
let PW_MIN = 8;          // shortest new password, set under Settings → Security; fills {min} in every text
const t = (key, vars = {}) =>
  ((I18N[LANG] || {})[key] || (LANG !== 'de' && I18N.en[key]) || I18N.de[key] || key).replace(/\{(\w+)\}/g, (_, k) => vars[k] ?? (k === 'min' ? PW_MIN : ''));

function passwordRule(min) {
  PW_MIN = min;
  for (const id of ['pw-new', 'usr-pass']) $(id).minLength = min;
  $('pw-hint').textContent = t('acc.new.hint');
}

function applyI18n() {
  document.documentElement.lang = LANG;
  document.querySelectorAll('[data-i18n]').forEach(el => { el.textContent = t(el.dataset.i18n); });
  document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
    el.placeholder = t(el.dataset.i18nPlaceholder);
  });
  document.querySelectorAll('[data-i18n-title]').forEach(el => { el.title = t(el.dataset.i18nTitle); });
}

// --------------------------------------------------------------- storage

const store = {
  get(key, fallback) {
    try { const v = localStorage.getItem('ordnung.' + key); return v === null ? fallback : JSON.parse(v); }
    catch { return fallback; }
  },
  set(key, value) {
    try { localStorage.setItem('ordnung.' + key, JSON.stringify(value)); } catch { /* ignore */ }
  },
};

// ------------------------------------------------------------------- api

// this tab, so that it can skip the change events it caused itself (see Live)
const CLIENT_ID = (crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2) + Date.now());

async function api(path, options = {}) {
  const res = await fetch('api/' + path, {
    credentials: 'same-origin',
    ...options,
    headers: { 'X-Client-Id': CLIENT_ID, ...(options.body ? { 'Content-Type': 'application/json' } : {}), ...(options.headers || {}) },
  });
  if (res.status === 401) { showLogin(); throw new Error('unauthorized'); }
  if (!res.ok) {
    let detail = `${res.status} ${res.statusText}`;
    try { detail = saidWhy((await res.json()).detail) || detail; } catch { /* keep */ }
    const err = new Error(detail === 'damaged file' ? t('err.damaged file') : detail);   // many places show it as it is
    err.status = res.status;
    throw err;
  }
  return res.json();
}

// the reason in an answer: a text, {code: …}, or the list of fields the server does not take
function saidWhy(detail) {
  if (Array.isArray(detail)) {
    const f = detail[0] || {};
    return t('err.field', { field: (f.loc || []).filter(x => typeof x === 'string' && x !== 'body').pop() || '?', why: f.msg || '' });
  }
  return detail && typeof detail === 'object' ? detail.code || '' : detail;
}

// ----------------------------------------------------------------- state

const PAGE = 200;
const AREA_COLORS = ['#0070f2', '#c35500', '#188918', '#a100c2', '#d20a0a', '#007c87', '#5d36ff', '#8f6a00'];

const State = {
  areas: [],          // [{name, count}]
  active: new Set(),  // selected areas
  folder: store.get('folder', ''),
  recursive: store.get('recursive', true),
  withAlt: false,          // search the Altablage too; on purpose not remembered
  sort: 'date',           // date/title/area; searches too are sorted, newest first by default
  desc: true,
  best: false,            // while searching: best hits first instead of the column order
  query: '',
  open: new Set(store.get('open', [])),
  items: [],
  total: 0,
  selected: null,
  me: null,
  tags: new Set(),    // tag filter (all must match)
  sel: new Set(),     // ids ticked in the list
  tagList: [],        // [{name, count}]
  mappen: [],         // [{name, count}] – tags shown like folders
  mappe: null,        // the Mappe currently shown
};

const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const areaColor = name => AREA_COLORS[Math.max(0, State.areas.findIndex(a => a.name === name)) % AREA_COLORS.length];
const areaLabel = name => {
  if (!name) return t('area.none');
  const area = State.areas.find(a => a.name === name);
  return (area && area.label) || name;
};
const highlight = s => esc(s).replace(/\x02/g, '<mark>').replace(/\x03/g, '</mark>');
const errText = e => {
  const k = 'err.' + e.message;
  if (e.message.startsWith('password too short')) return t('setup.short');
  if (I18N[LANG][k]) return t(k);
  const m = /^unknown model: (.+)$/.exec(e.message);
  if (m) return t('err.unknown model', { model: m[1] });
  const d = /^already in the archive: (.+)$/.exec(e.message);
  if (d) return t('err.already in the archive', { path: d[1] });
  const own = /^your own address (.+) would no longer count as home$/.exec(e.message);
  if (own) return t('err.own address', { ip: own[1] });
  const net = /^not a network: (.+)$/.exec(e.message);
  if (net) return t('err.not a network', { net: net[1] });
  const range = /^(\w+) must be between (\d+) and (\d+)$/.exec(e.message);
  if (range) return t('err.range', { low: range[2], high: range[3] });
  const em = /^invalid e-mail address: (.+)$/.exec(e.message);
  if (em) return t('err.invalid e-mail address', { address: em[1] });
  const eo = /^e-mail address already belongs to ([^:]+): (.+)$/.exec(e.message);
  if (eo) return t('err.e-mail address taken', { name: eo[1], address: eo[2] });
  const ec = /^connection failed: (.*)$/.exec(e.message);
  if (ec) return t('err.mail connection failed', { detail: ec[1] });
  return e.message;
};

function formatDate(iso) {
  if (!iso) return '';
  const [y, m, d] = iso.split('-');
  if (LANG === 'de') return `${d}.${m}.${y}`;
  return LANG === 'en' ? iso : `${d}/${m}/${y}`;
}

// ----------------------------------------------------------------- theme

const THEMES = ['system', 'light', 'dark'];
function applyTheme(theme) {
  const dark = theme === 'dark' || (theme === 'system' && matchMedia('(prefers-color-scheme: dark)').matches);
  $('theme-dark').disabled = !dark;
  $('theme-light').disabled = dark;
  document.documentElement.dataset.theme = dark ? 'dark' : 'light';   // look.css
  $('btn-theme').textContent = { system: '◐', light: '☀', dark: '☾' }[theme];
}
let theme = store.get('theme', 'system');
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => applyTheme(theme));

// The colour of the family look (palette.css), chosen per account; '' keeps the app's own.
// Remembered in this browser as well, so the page opens in it before the account has answered.
const APP_ACCENT = '#ff8a3d';
const ACCENTS = [['sonne', '#ffd23f'], ['mandarine', '#ff8a3d'], ['koralle', '#ff6b5b'], ['lagune', '#3ddbb5'], ['himmel', '#5aaeff'],
  ['lavendel', '#a78bfa'], ['limette', '#a3e635'], ['salbei', '#8fc7a2'], ['sand', '#e3c58e'], ['schiefer', '#9aa8c7']];
let accent = store.get('accent', '');
function applyAccent(value) {
  accent = ACCENTS.some(([name]) => name === value) ? value : '';
  store.set('accent', accent);
  if (accent) document.documentElement.dataset.accent = accent; else delete document.documentElement.dataset.accent;
  document.querySelectorAll('#set-accent .lk-swatch').forEach(b => b.setAttribute('aria-checked', String(b.dataset.accent === accent)));
}
function renderAccents() {
  const box = $('set-accent');
  box.setAttribute('aria-label', t('gen.accent'));
  box.innerHTML = `<button class="lk-swatch lk-swatch--std" type="button" role="radio" style="--sw:${APP_ACCENT}" data-accent="">${esc(t('gen.accent.std'))}</button>` +
    ACCENTS.map(([name, colour]) => {
      const label = esc(t('gen.accent.' + name));
      return `<button class="lk-swatch" type="button" role="radio" style="--sw:${colour}" data-accent="${name}" title="${label}" aria-label="${label}"></button>`;
    }).join('');
  applyAccent(accent);
}
applyAccent(accent);

// ----------------------------------------------------------------- views

async function showLogin() {
  Live.stop();
  $('view-app').hidden = true;
  $('view-login').hidden = false;
  let setup = { needed: false, home: true };
  try { setup = await (await fetch('api/setup')).json(); } catch { /* keep the sign-in */ }
  $('login-form').hidden = setup.needed;
  $('setup-form').hidden = !setup.needed;
  $('login-oidc').hidden = !setup.provider;
  if (setup.provider) $('login-oidc-btn').textContent = t('login.oidc', { name: setup.provider });
  const reason = new URLSearchParams(location.search).get('oidc');
  if (reason) {
    history.replaceState(null, '', location.pathname + location.hash);
    $('login-error').textContent = t('login.oidc.' + reason, { name: setup.provider || 'Pocket ID' });
    $('login-error').hidden = false;
  }
  if (setup.needed && !setup.home) {
    $('setup-error').textContent = t('setup.outside');
    $('setup-error').hidden = false;
  }
  $(setup.needed ? 'setup-user' : 'login-user').focus();
}

async function showApp() {
  $('view-login').hidden = true;
  $('view-app').hidden = false;
  State.me = await api('me');
  passwordRule(State.me.min_password);
  if (LANGS.includes(State.me.language) && State.me.language !== LANG) {
    store.set('lang', State.me.language);       // the account's language wins
    if (store.get('lang', null) === State.me.language) { location.reload(); return; }
  }
  if (typeof State.me.accent === 'string' && State.me.accent !== accent) applyAccent(State.me.accent);   // the account's colour wins
  document.querySelectorAll('.admin-only').forEach(el => { el.hidden = !State.me.is_admin; });
  $('btn-inbox').hidden = !writesAny();          // everyone sees the post for the areas they file into
  const areas = await api('areas');
  State.areas = areas;
  const saved = store.get('areas', null);
  State.active = new Set(areas.map(a => a.name).filter(n => !saved || saved.includes(n)));
  if (!State.active.size) State.active = new Set(areas.map(a => a.name));
  $('chk-recursive').checked = State.recursive;
  renderChips();
  if (!location.hash || location.hash === '#') history.replaceState(null, '', '#/start');
  route();
  await loadOpen();
  await Promise.all([loadTree(), loadDocs(), loadStatus(), loadTags()]);
  updateImportButton();
  loadUpdate();
  Live.start();
}

// ------------------------------------------------------------------ live

// The server says what changed (/api/events): another tab, another device, the API, MCP or a
// scan. Only the topic comes along; this page reloads what it shows, with its own rights.
// Open forms, the editor and the selection stay as they are.
const Live = {
  src: null,
  pending: new Set(),
  timer: null,
  start() {
    if (!window.EventSource || (this.src && this.src.readyState !== EventSource.CLOSED)) return;
    this.src = new EventSource('api/events');
    this.src.addEventListener('change', ev => {
      let data;
      try { data = JSON.parse(ev.data); } catch { return; }
      if (data.origin === CLIENT_ID) return;       // this tab did it and shows it already
      data.topics.forEach(topic => this.pending.add(topic));
      this.later();
    });
    this.src.addEventListener('resync', () => {     // restart or long away: events got lost
      ['docs', 'inbox'].forEach(topic => this.pending.add(topic));
      this.later();
    });
  },
  stop() {
    if (this.src) this.src.close();
    this.src = null;
  },
  later() {                                         // a burst of changes, one reload
    clearTimeout(this.timer);
    this.timer = setTimeout(() => this.apply(), 300);
  },
  async apply() {
    if (document.hidden || !State.me) return;       // caught up when the tab is shown again
    const topics = this.pending;
    this.pending = new Set();
    try {
      if (topics.has('docs')) {
        await refreshAreas();
        loadTree();
        loadDocs(false, true);
        loadTags();
        if (!$('trashpage').hidden) loadTrash();
        if (!$('doppelpage').hidden) loadDoppel(true);
        felderReload();
      }
      if (topics.has('pruefung') && !document.querySelector('[data-pane="system"].set-pane').hidden) loadCheck();
      if (topics.has('docs') || topics.has('inbox')) loadStatus();
      if (topics.has('inbox') && !$('inboxpage').hidden) loadInbox();
      if ((topics.has('docs') || topics.has('inbox')) && !$('startpage').hidden) loadStart();
    } catch { /* the next change tries again */ }
  },
};
document.addEventListener('visibilitychange', () => { if (!document.hidden && Live.pending.size) Live.apply(); });

// a new or renamed area elsewhere: the chips follow, the choice made here stays
async function refreshAreas() {
  const areas = await api('areas');
  const before = State.areas.map(a => a.name);
  const all = before.every(n => State.active.has(n));
  State.areas = areas;
  const names = areas.map(a => a.name);
  State.active = new Set(names.filter(n => State.active.has(n) || (all && !before.includes(n))));
  if (!State.active.size) State.active = new Set(names);
  renderChips();
}

// ----------------------------------------------------------------- chips

function renderChips() {
  const box = $('area-chips');
  box.innerHTML = '';
  if (State.areas.length < 2) return;
  for (const area of State.areas) {
    const chip = document.createElement('button');
    chip.type = 'button';
    chip.className = 'chip';
    chip.setAttribute('aria-pressed', State.active.has(area.name));
    chip.innerHTML = `<span class="chip__dot" style="--dot:${areaColor(area.name)}"></span>${esc(areaLabel(area.name))}`;
    chip.addEventListener('click', () => {
      if (State.active.has(area.name)) State.active.delete(area.name); else State.active.add(area.name);
      if (!State.active.size) State.active.add(area.name);
      store.set('areas', [...State.active]);
      renderChips();
      loadTree();
      loadDocs();
      loadTags();
    });
    box.appendChild(chip);
  }
}

const areaParam = () => 'areas=' + encodeURIComponent([...State.active].join(','));

// ------------------------------------------------------------------ tree

let treeData = null;

async function loadTree() {
  treeData = await api('tree?' + areaParam());
  renderTree();
}

function renderTree() {
  const box = $('tree');
  box.innerHTML = '';
  const all = { ...treeData, name: t('tree.all'), path: '' };
  addNode(box, all, 0);
  // the Altablage sits apart below the tree: old papers, out of sight but at hand
  const alt = treeData.alt;
  if (alt && (alt.count || writesAny())) {
    const sep = document.createElement('div');
    sep.className = 'tree-sep';
    box.appendChild(sep);
    addNode(box, { ...alt, name: t('alt.name') }, 1, true);
  }
}

const ALT = 'Altablage';
const isAlt = folder => folder === ALT || (folder || '').startsWith(ALT + '/');
const writesAny = () => !!State.me && (State.me.is_admin || (State.me.write_areas || []).length > 0);
const altLabel = folder => isAlt(folder) ? [t('alt.name'), ...folder.split('/').slice(1)].join('/') : folder;

function addNode(box, node, depth, altRoot = false) {
  const hasKids = node.children.length > 0;
  const isOpen = depth === 0 || State.open.has(node.path);
  const row = document.createElement('div');
  row.className = 'tree-row' + (node.path === State.folder && !State.mappe ? ' is-selected' : '');
  row.style.setProperty('--depth', depth);
  row.setAttribute('role', 'treeitem');
  const dots = State.active.size > 1 && node.areas.length < State.active.size
    ? `<span class="tree-dots">${node.areas.map(a => `<span class="area-dot" style="--dot:${areaColor(a)}" title="${esc(areaLabel(a))}"></span>`).join('')}</span>`
    : '';
  if (!node.count && depth > 0) row.classList.add('is-empty');
  if (isAlt(node.path)) row.classList.add('tree-row--alt');
  if (altRoot) row.title = t('alt.tip');
  row.innerHTML =
    `<span class="tree-caret${isOpen ? ' is-open' : ''}">${hasKids && depth > 0 ? '›' : ''}</span>` +
    `<span class="tree-name">${esc(node.name)}</span>${dots}` +
    `<span class="tree-count">${node.count}</span>` +
    (writesAny() ? `<button type="button" class="tree-menu" title="${esc(t('fo.menu'))}" aria-label="${esc(t('fo.menu'))}">⋯</button>` : '');
  const menuBtn = row.querySelector('.tree-menu');
  if (menuBtn) {
    menuBtn.addEventListener('click', ev => { ev.stopPropagation(); folderMenu(menuBtn, node); });
    row.addEventListener('contextmenu', ev => {
      if (folderMenu(menuBtn, node, { x: ev.clientX, y: ev.clientY }) !== false) ev.preventDefault();
    });
    longPress(row, (x, y) => folderMenu(menuBtn, node, { x, y }));
  }
  box.appendChild(row);

  row.querySelector('.tree-caret').addEventListener('click', ev => {
    if (!hasKids || depth === 0) return;
    ev.stopPropagation();
    toggleOpen(node.path);
  });
  row.addEventListener('click', () => {
    if (hasKids && depth > 0 && State.folder === node.path) { toggleOpen(node.path); return; }
    if (hasKids && depth > 0) State.open.add(node.path);
    selectFolder(node.path);
  });

  treeDropTarget(row, node, hasKids && depth > 0 && !isOpen);
  if (hasKids && isOpen) node.children.forEach(child => addNode(box, child, depth + 1));
}

function toggleOpen(path) {
  if (State.open.has(path)) State.open.delete(path); else State.open.add(path);
  saveOpen();
  renderTree();
}

// Which folders are expanded is kept per person on the server (and in the
// browser as a fallback), so it follows the account to other devices.
let saveOpenTimer = null;
function saveOpen() {
  store.set('open', [...State.open]);
  clearTimeout(saveOpenTimer);
  saveOpenTimer = setTimeout(flushOpen, 600);
}
function flushOpen() {
  if (!saveOpenTimer) return;
  saveOpenTimer = null;
  fetch('api/me/prefs', {
    method: 'PUT', keepalive: true, headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ tree_open: [...State.open] }),
  }).catch(() => {});
}
addEventListener('pagehide', flushOpen);

async function loadOpen() {
  try {
    const prefs = await api('me/prefs');
    if (prefs.tree_open.length || !State.open.size) State.open = new Set(prefs.tree_open);
    else saveOpen();                       // first time: take over what this browser had
  } catch { /* keep the browser's copy */ }
  openAncestors(State.folder);
}

function openAncestors(path) {
  const parts = path ? path.split('/') : [];
  for (let i = 1; i < parts.length; i++) State.open.add(parts.slice(0, i).join('/'));
}

function setAllOpen(open) {
  if (!treeData) return;
  if (open) {
    const walk = node => node.children.forEach(c => { if (c.children.length) { State.open.add(c.path); walk(c); } });
    walk(treeData);
  } else {
    State.open.clear();
  }
  saveOpen();
  renderTree();
}

// logo and name: back to the archive, all folders, no search, filter or preview
function goHome() {
  closePreview();
  State.best = false;
  $('chk-best').checked = false;
  selectFolder('');
  if (location.hash !== '#/start') location.hash = '#/start'; else loadStart();
}

function selectFolder(path) {
  State.folder = path;
  store.set('folder', path);
  openAncestors(path);
  saveOpen();
  $('search').value = '';
  State.query = '';
  State.tags.clear();
  State.mappe = null;
  $('tree-panel').classList.remove('is-open');
  renderTree();
  renderMappen();
  loadDocs();
  loadTags();
}

// ----------------------------------------------------------------- list

let listToken = 0;

async function loadDocs(append = false, keep = false) {
  const token = ++listToken;
  const offset = append ? State.items.length : 0;
  const searching = State.query.trim().length > 0;
  const params = [
    areaParam(),
    // a search or a tag filter always covers the whole archive (of the chosen areas)
    'folder=' + encodeURIComponent(searching || State.tags.size ? '' : State.folder),
    'recursive=' + (searching || State.recursive),
    'tags=' + encodeURIComponent([...State.tags].join(',')),
    'alt=' + State.withAlt,
    'q=' + encodeURIComponent(State.query),
    'sort=' + (bestFirst() ? 'relevance' : State.sort),
    'desc=' + State.desc,
    // keep: reload as many as are shown, so the list does not jump back to the top
    'limit=' + (keep ? Math.max(PAGE, State.items.length) : PAGE),
    'offset=' + offset,
  ].join('&');
  const data = await api('documents?' + params);
  if (token !== listToken) return;
  State.items = append ? State.items.concat(data.items) : data.items;
  State.total = data.total;
  renderList();
}

// clicking a column head sorts by it, clicking again turns the order round
function bestFirst() { return State.best && State.query.trim().length > 0; }

function setSort(key) {
  if (bestFirst()) {  // a column click wins over "best hits first"
    State.best = false;
    $('chk-best').checked = false;
    State.desc = key === 'date';
    State.sort = key;
    return loadDocs();
  }
  if (State.sort === key) State.desc = !State.desc;
  else State.desc = key === 'date';  // dates newest first, names A–Z
  State.sort = key;
  loadDocs();
}

function renderSortHeads() {
  const current = bestFirst() ? '' : State.sort;
  $('best-wrap').hidden = !State.query.trim();
  document.querySelectorAll('[data-sort-col]').forEach(th => {
    const on = th.dataset.sortCol === current;
    th.classList.toggle('is-sorted', on);
    th.setAttribute('aria-sort', on ? (State.desc ? 'descending' : 'ascending') : 'none');
    th.querySelector('.sort-arrow').textContent = on ? (State.desc ? '▼' : '▲') : '';
    th.querySelector('.sort-head').title = t('sort.by', { col: t('col.' + th.dataset.sortCol) });
  });
}

function renderList() {
  renderSortHeads();
  const searching = State.query.trim().length > 0 || State.tags.size > 0;
  const folderName = State.folder === ALT ? t('alt.name') : State.folder ? State.folder.split('/').pop() : t('tree.all');
  $('list-title').textContent = State.query.trim() ? `${t('list.search')}: ${State.query}`
    : State.mappe ? '📎 ' + State.mappe : (State.tags.size ? t('tags.filter') + ':' : folderName);
  const inMappe = !!State.mappe && !State.query.trim();
  $('list-mappe-actions').hidden = !inMappe;
  if (inMappe) {
    const sy = stxYear(State.mappe);
    const q = sy ? `api/steuer/download?fall=${encodeURIComponent(sy.fall.id)}&jahr=${sy.jahr}`
      : 'api/mappen/download?name=' + encodeURIComponent(State.mappe);
    $('mappe-zip').href = q + '&format=zip';
    $('mappe-pdf').href = q + '&format=pdf';
  }
  renderSteuerActions(inMappe);
  $('list-tagfilter').innerHTML = [...State.tags].filter(tag => tag !== State.mappe).map(tag =>
    `<button type="button" class="tag tag--filter" data-tag="${esc(tag)}" title="${esc(t('tags.del'))}">${esc(tag)} ×</button>`).join('');
  $('list-tagfilter').querySelectorAll('[data-tag]').forEach(b => b.addEventListener('click', () => toggleTagFilter(b.dataset.tag)));
  $('list-count').textContent = State.items.length < State.total
    ? t('count.of', { n: State.items.length, total: State.total })
    : t('status.docs', { n: State.total });

  const rows = $('doc-rows');
  rows.innerHTML = '';
  const showFolder = searching || State.recursive;
  for (const doc of State.items) {
    const tr = document.createElement('tr');
    tr.className = 'fd-table__row' + (State.selected && State.selected.id === doc.id ? ' is-selected' : '') +
      (isAlt(doc.folder) && (searching || !isAlt(State.folder)) ? ' is-alt' : '');
    const linked = State.mappe && !State.query.trim();
    const sub = (linked
      ? `<div class="doc-folder"><span class="link-badge">📎 ${esc(t('mp.linked'))}</span> ${esc(t('mp.in'))} ` +
        `<a href="#" class="goto-folder" data-folder="${esc(doc.folder)}">${esc((doc.folder || t('tree.root')).replaceAll('/', ' › '))}</a></div>`
      : showFolder && (searching || doc.folder !== State.folder)
      ? (isAlt(doc.folder) && (searching || !isAlt(State.folder))
        ? `<div class="doc-folder"><span class="alt-badge">${esc(t('alt.badge'))}</span> ${esc(doc.folder.split('/').slice(1).join('/'))}</div>`
        : `<div class="doc-folder">${esc(isAlt(doc.folder) ? altLabel(doc.folder) : (doc.folder || t('tree.root')))}</div>`) : '') +
      (doc.snippet ? `<div class="doc-snippet">${highlight(doc.snippet)}</div>` : '');
    const shownTags = (doc.tags || []).filter(x => !(linked && x === State.mappe));
    const stxB = linked && stxYear(State.mappe) ? (Stx.bereich[doc.sha256] || 'sonstiges') : null;
    const tags = shownTags.length || stxB
      ? `<div class="tag-row">${stxB ? stxBereichSelect(stxB, canWrite(doc)) : ''}${shownTags.map(x => `<span class="tag">${esc(x)}</span>`).join('')}</div>` : '';
    tr.innerHTML =
      `<td class="fd-table__cell col-check"><input type="checkbox"${State.sel.has(doc.id) ? ' checked' : ''} aria-label="${esc(doc.title)}"></td>` +
      `<td class="fd-table__cell col-date">${esc(formatDate(doc.date))}</td>` +
      `<td class="fd-table__cell"><div class="doc-title">${esc(doc.title)}</div>${tags}${sub}</td>` +
      `<td class="fd-table__cell col-area"><span class="doc-area"><span class="area-dot" style="--dot:${areaColor(doc.area)}"></span>${esc(areaLabel(doc.area))}</span></td>` +
      `<td class="fd-table__cell col-menu"><button type="button" class="doc-menu" title="${esc(t('dm.menu'))}" aria-label="${esc(t('dm.menu'))}">⋯</button></td>`;
    const box = tr.querySelector('.col-check input');
    box.addEventListener('click', ev => ev.stopPropagation());
    box.addEventListener('change', () => {
      if (box.checked) State.sel.add(doc.id); else State.sel.delete(doc.id);
      renderBulk();
    });
    tr.querySelector('.col-check').addEventListener('click', ev => ev.stopPropagation());
    tr.addEventListener('click', () => openPreview(doc));
    const menuBtn = tr.querySelector('.doc-menu');
    menuBtn.addEventListener('click', ev => { ev.stopPropagation(); docMenu(menuBtn, doc); });
    tr.querySelector('.col-menu').addEventListener('click', ev => ev.stopPropagation());
    const bsel = tr.querySelector('.stx-bereich');
    if (bsel) {
      bsel.addEventListener('click', ev => ev.stopPropagation());
      bsel.addEventListener('change', async () => {
        try {
          await api('steuer/bereich', { method: 'POST', body: JSON.stringify({ id: doc.id, bereich: bsel.value }) });
          Stx.bereich[doc.sha256] = bsel.value;
          loadSteuer();
        } catch (e) { toast(esc(e.message)); }
      });
    }
    const go = tr.querySelector('.goto-folder');
    if (go) go.addEventListener('click', ev => { ev.preventDefault(); ev.stopPropagation(); selectFolder(go.dataset.folder); });
    if (linked && canWrite(doc)) {
      const out = document.createElement('button');
      out.type = 'button';
      out.className = 'mappe-out';
      out.title = t('mp.out');
      out.setAttribute('aria-label', t('mp.out'));
      out.textContent = '✕';
      out.addEventListener('click', async ev => {
        ev.stopPropagation();
        try {
          await api('tags/change', { method: 'POST', body: JSON.stringify({ ids: [doc.id], remove: [State.mappe] }) });
          toast(esc(t('mp.removed', { name: State.mappe })), null, 3000);
          loadDocs(); loadTags();
        } catch (e) { toast(esc(e.message)); }
      });
      tr.querySelector('.col-area').appendChild(out);
    }
    if (canWrite(doc)) {
      tr.draggable = true;
      tr.addEventListener('dragstart', ev => docDragStart(ev, doc));
      tr.addEventListener('dragend', docDragEnd);
    }
    rows.appendChild(tr);
  }
  renderBulk();
  $('list-empty').hidden = State.items.length > 0;
  $('btn-more').hidden = State.items.length >= State.total;
}

// --------------------------------------------------------------- layout

const Layout = {
  treeWidth: store.get('treeWidth', null),       // px
  pvPos: store.get('previewPos', 'right'),        // 'right' | 'bottom'
  pvSize: store.get('previewSize', {}),           // { right: px, bottom: px }
};

function applyLayout() {
  const root = document.documentElement.style;
  if (Layout.treeWidth) root.setProperty('--tree-w', Layout.treeWidth + 'px');
  const bottom = Layout.pvPos === 'bottom';
  $('work').classList.toggle('work--bottom', bottom);
  const size = Layout.pvSize[Layout.pvPos];
  if (size) $('preview').style.setProperty('--pv-size', size + 'px');
  else $('preview').style.removeProperty('--pv-size');
  const btn = $('pv-layout');
  btn.textContent = (bottom ? '\u25E8 ' : '\u2B13 ') + t(bottom ? 'pv.lay.right' : 'pv.lay.bottom');
  btn.title = t(bottom ? 'pv.right' : 'pv.bottom');
  btn.setAttribute('aria-label', btn.title);
}

function makeSplitter(handle, onMove, onEnd) {
  handle.addEventListener('pointerdown', ev => {
    ev.preventDefault();
    handle.setPointerCapture(ev.pointerId);
    handle.classList.add('is-dragging');
    document.body.classList.add('is-resizing');
    const move = e => onMove(e);
    const up = () => {
      handle.releasePointerCapture(ev.pointerId);
      handle.classList.remove('is-dragging');
      document.body.classList.remove('is-resizing');
      handle.removeEventListener('pointermove', move);
      handle.removeEventListener('pointerup', up);
      handle.removeEventListener('pointercancel', up);
      onEnd();
    };
    handle.addEventListener('pointermove', move);
    handle.addEventListener('pointerup', up);
    handle.addEventListener('pointercancel', up);
  });
}

const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

function initLayout() {
  applyLayout();
  makeSplitter($('split-tree'), e => {
    const left = $('archive-layout').getBoundingClientRect().left;
    Layout.treeWidth = Math.round(clamp(e.clientX - left, 160, window.innerWidth * 0.5));
    document.documentElement.style.setProperty('--tree-w', Layout.treeWidth + 'px');
  }, () => store.set('treeWidth', Layout.treeWidth));

  makeSplitter($('split-preview'), e => {
    const box = $('work').getBoundingClientRect();
    const size = Layout.pvPos === 'bottom'
      ? clamp(box.bottom - e.clientY, 160, box.height - 120)
      : clamp(box.right - e.clientX, 260, box.width - 260);
    Layout.pvSize[Layout.pvPos] = Math.round(size);
    $('preview').style.setProperty('--pv-size', Layout.pvSize[Layout.pvPos] + 'px');
  }, () => store.set('previewSize', Layout.pvSize));

  // double click resets to the default size
  $('split-tree').addEventListener('dblclick', () => {
    Layout.treeWidth = null;
    store.set('treeWidth', null);
    document.documentElement.style.removeProperty('--tree-w');
  });
  $('split-preview').addEventListener('dblclick', () => {
    delete Layout.pvSize[Layout.pvPos];
    store.set('previewSize', Layout.pvSize);
    applyLayout();
  });

  const sideSplitter = (handleId, varName, storeKey, fromRight, min = 180) => {
    const saved = store.get(storeKey, null);
    if (saved) document.documentElement.style.setProperty(varName, saved + 'px');
    let width = saved;
    makeSplitter($(handleId), e => {
      const box = $(handleId).parentElement.getBoundingClientRect();
      width = Math.round(clamp(fromRight ? box.right - e.clientX : e.clientX - box.left, min, box.width * 0.6));
      document.documentElement.style.setProperty(varName, width + 'px');
    }, () => store.set(storeKey, width));
    $(handleId).addEventListener('dblclick', () => {
      store.set(storeKey, null);
      document.documentElement.style.removeProperty(varName);
    });
  };
  sideSplitter('split-rules', '--rules-w', 'rulesWidth', false);
  sideSplitter('split-import', '--import-w', 'importWidth', true);
  sideSplitter('split-inbox', '--inbox-w', 'inboxWidth', false);
  sideSplitter('split-ib-form', '--ib-form-w', 'inboxFormWidth', false, 300);

  $('pv-layout').addEventListener('click', () => {
    Layout.pvPos = Layout.pvPos === 'bottom' ? 'right' : 'bottom';
    store.set('previewPos', Layout.pvPos);
    applyLayout();
  });
}

// -------------------------------------------------------------- preview

function openPreview(doc) {
  State.selected = doc;
  const url = `api/documents/${doc.id}/file`;
  $('pv-title').textContent = doc.title;
  // the folder is a link: jump to it in the tree, the preview stays open
  $('pv-sub').innerHTML = [formatDate(doc.date), areaLabel(doc.area)].filter(Boolean).map(esc)
    .concat(`<a href="#" class="pv-folder" title="${esc(t('pv.gofolder'))}">${esc((doc.folder || t('tree.root')).replaceAll('/', ' › '))}</a>`)
    .join(' · ');
  $('pv-sub').querySelector('.pv-folder').addEventListener('click', ev => {
    ev.preventDefault();
    const keep = State.selected;
    selectFolder(doc.folder || '');
    if (matchMedia('(max-width: 900px)').matches) closePreview();   // phone: the preview covers the list
    else State.selected = keep;
    setTimeout(() => document.querySelector('.tree-row.is-selected')?.scrollIntoView({ block: 'nearest' }), 300);
  });
  tagEditor($('pv-tags'), doc.tags || [], async tags => {
    const r = await api(`documents/${doc.id}/tags`, { method: 'PUT', body: JSON.stringify({ tags }) });
    doc.tags = r.tags;
    State.items.filter(x => x.sha256 === doc.sha256).forEach(x => { x.tags = r.tags; });
    renderList();
    loadTags();
    return r.tags;
  });
  $('pv-open').href = url;
  $('pv-download').href = url + '?download=true';
  shareButtons(doc, url);
  editorButton(doc);
  $('pv-trash').hidden = !canWrite(doc);
  $('pv-meta').hidden = !canWrite(doc);
  $('pv-meta-form').hidden = true;
  const body = $('pv-body');
  pdfPagesClose(body);
  $('preview').hidden = false;                       // first: the pages are drawn as wide as the box is
  $('split-preview').hidden = false;
  if (doc.ext === 'pdf') showPdf(body, url, doc.title);
  else if (['png', 'jpg', 'jpeg'].includes(doc.ext)) body.innerHTML = `<img src="${url}" alt="${esc(doc.title)}">`;
  else body.innerHTML = `<p class="preview__none">${esc(t('pv.none'))}</p>`;
  felderShow(doc);
  renderList();
}

// ---------------------------------------------------------- PDF pages
// Phones and tablets show only the first page of a PDF inside a frame (Safari) or none at all (Chrome on
// Android). There the pages are drawn with pdf.js, one below the other; a computer keeps its own viewer.

const pdfNeedsPages = () => /iPhone|iPad|iPod|Android/.test(navigator.userAgent)
  || (navigator.maxTouchPoints > 1 && /Mac/.test(navigator.platform))        // an iPad calls itself a Mac
  || matchMedia('(hover: none) and (pointer: coarse)').matches;

function showPdf(box, url, title) {
  if (pdfNeedsPages()) pdfPages(box, url, title);
  else box.innerHTML = `<iframe src="${url}#view=FitH" title="${esc(title)}"></iframe>`;
}

function pdfPagesClose(box) {
  const st = box._pdf;
  if (!st) return;
  box._pdf = null;
  st.obs?.disconnect();
  st.pdf?.destroy();
  box.classList.remove('pdf-pages');
}

async function pdfPages(box, url, title) {
  pdfPagesClose(box);
  const st = box._pdf = {};
  const frame = () => { pdfPagesClose(box); box.innerHTML = `<iframe src="${url}#view=FitH" title="${esc(title)}"></iframe>`; };
  box.classList.add('pdf-pages');
  box.innerHTML = `<p class="preview__none">${esc(t('pv.loading'))}</p>`;
  try {
    if (!window.pdfjsLib) {
      window.pdfjsLib = await import('./vendor/pdfjs/pdf.min.mjs');
      pdfjsLib.GlobalWorkerOptions.workerSrc = 'vendor/pdfjs/pdf.worker.min.mjs';
    }
    const res = await fetch(url, { credentials: 'same-origin' });
    if (!res.ok) throw new Error(res.status + ' ' + res.statusText);
    const pdf = await pdfjsLib.getDocument({
      data: new Uint8Array(await res.arrayBuffer()), isEvalSupported: false,
      standardFontDataUrl: new URL('vendor/pdfjs/standard_fonts/', location.href).href,
    }).promise;
    if (box._pdf !== st) { pdf.destroy(); return; }             // another document was opened meanwhile
    st.pdf = pdf;
    box.innerHTML = '';
    const width = Math.max(200, box.clientWidth - 16);
    const dpr = Math.min(window.devicePixelRatio || 1, 2);       // sharp enough, and a long letter still fits into memory
    const first = (await pdf.getPage(1)).getViewport({ scale: 1 });
    // a page is drawn when it comes near and let go when it is far away again
    st.obs = new IntersectionObserver(entries => entries.forEach(async en => {
      const slot = en.target;
      if (!en.isIntersecting) { slot.replaceChildren(); slot._drawn = false; return; }
      if (slot._drawn) return;
      slot._drawn = true;
      try {
        const page = await pdf.getPage(slot._n);
        const vp = page.getViewport({ scale: width / page.getViewport({ scale: 1 }).width });
        slot.style.aspectRatio = `${vp.width} / ${vp.height}`;
        const canvas = document.createElement('canvas');
        canvas.width = Math.floor(vp.width * dpr);
        canvas.height = Math.floor(vp.height * dpr);
        await page.render({ canvasContext: canvas.getContext('2d'), viewport: vp, transform: dpr !== 1 ? [dpr, 0, 0, dpr, 0, 0] : null }).promise;
        if (box._pdf === st && slot._drawn) slot.replaceChildren(canvas);
      } catch (e) { slot._drawn = false; }
    }), { root: box, rootMargin: '150% 0px' });
    for (let n = 1; n <= pdf.numPages; n++) {
      const slot = document.createElement('div');
      slot.className = 'pdf-page';
      slot._n = n;
      slot.style.aspectRatio = `${first.width} / ${first.height}`;
      slot.setAttribute('role', 'img');
      slot.setAttribute('aria-label', t('pv.page', { n, total: pdf.numPages }));
      box.appendChild(slot);
      st.obs.observe(slot);
    }
    if (pdf.numPages > 1) {
      const count = document.createElement('p');
      count.className = 'pdf-count';
      count.textContent = t('pv.pages', { n: pdf.numPages });
      box.prepend(count);
    }
  } catch (e) {
    if (box._pdf === st) frame();                              // as before
  }
}

// -------------------------------------------------------------- fields
// Values a document carries (Vertrag, Kaufbeleg, Rechnung, own fields), stored per content on the server.
// Values the AI proposed are marked and count only once somebody confirms them.

const Fld = { vorlagen: null, doc: null, rec: null, dirty: false, busy: false };
const tf = (key, fallback) => { const v = t(key); return v === key ? fallback : v; };
const fldLabel = f => tf('fld.f.' + f.name, f.label || f.name.replace(/_/g, ' '));
const fldVorlage = v => tf('fld.v.' + v.id, v.label);

async function fldTemplates() {
  if (!Fld.vorlagen) Fld.vorlagen = (await api('felder/vorlagen')).vorlagen;
  return Fld.vorlagen;
}

// every field the record may show: the template's, then the free ones
function fldSpecs(rec) {
  const v = (Fld.vorlagen || []).find(x => x.id === rec.vorlage);
  const out = v ? v.felder.map(f => ({ ...f })) : [];
  const have = new Set(out.map(f => f.name));
  const extra = { ...(rec.zusatz || {}) };
  Object.keys(rec.werte || {}).forEach(n => { if (!have.has(n) && !extra[n]) extra[n] = { typ: 'text' }; });
  Object.entries(extra).forEach(([name, z]) => { if (!have.has(name)) out.push({ name, typ: z.typ || 'text', label: name.replace(/_/g, ' '), frei: true }); });
  return out;
}

// stored form → what the input shows ("12.99" → "12,99" in German)
function fldShow(f, value) {
  if (!value) return '';
  if (f.typ === 'betrag') return Number(value).toLocaleString(LANG, { minimumFractionDigits: 2, maximumFractionDigits: 2, useGrouping: false });
  if (f.typ === 'zahl') return LANG === 'en' ? value : value.replace('.', ',');
  return value;
}

function fldText(f, value) {
  if (f.typ === 'betrag') return Number(value).toLocaleString(LANG, { style: 'currency', currency: 'EUR' });
  if (f.typ === 'datum') return formatDate(value);
  if (f.typ === 'auswahl') return tf('fld.o.' + value, value);
  return fldShow(f, value);
}

function fldSummary(rec) {
  if (!rec || (!rec.vorlage && !Object.keys(rec.werte || {}).length)) return t('fld.none');
  const v = (Fld.vorlagen || []).find(x => x.id === rec.vorlage);
  const n = Object.keys(rec.werte || {}).length;
  const ki = Object.values(rec.quelle || {}).filter(q => q === 'ki').length;
  return [v ? fldVorlage(v) : t('fld.v.none'), t('fld.count', { n }), ki ? t('fld.ki.open', { n: ki }) : '']
    .filter(Boolean).join(' · ');
}

async function felderShow(doc) {
  const box = $('pv-felder');
  Fld.doc = doc;
  Fld.dirty = false;
  Fld.rec = doc.felder || { vorlage: null, werte: {}, quelle: {}, zusatz: {} };
  box.open = store.get('felderOpen', false);
  try {
    await fldTemplates();
    if (!doc.felder) {                                // the list does not carry them
      const r = await api(`documents/${doc.id}/felder`);
      delete r.writable;
      doc.felder = r;
    }
  } catch { if (Fld.doc === doc) box.hidden = true; return; }
  if (Fld.doc !== doc) return;
  Fld.rec = doc.felder;
  const empty = !Fld.rec.vorlage && !Object.keys(Fld.rec.werte || {}).length && !Object.keys(Fld.rec.zusatz || {}).length;
  box.hidden = empty && !canWrite(doc);              // readers only see fields that exist
  felderRender();
}

function felderRender() {
  const doc = Fld.doc, rec = Fld.rec;
  if (!doc) return;
  $('pv-felder-sum').textContent = fldSummary(rec);
  const body = $('pv-felder-body');
  const write = canWrite(doc);
  const specs = fldSpecs(rec);
  const ki = Object.values(rec.quelle || {}).some(q => q === 'ki');
  const input = f => {
    const v = fldShow(f, rec.werte[f.name]);
    const dis = write ? '' : ' disabled';
    const id = `fld-in-${f.name}`;
    if (f.typ === 'auswahl') {
      return `<select class="fd-input set-select" id="${id}" data-f="${esc(f.name)}"${dis}><option value=""></option>` +
        f.optionen.map(o => `<option value="${esc(o)}"${o === rec.werte[f.name] ? ' selected' : ''}>${esc(tf('fld.o.' + o, o))}</option>`).join('') + '</select>';
    }
    const type = f.typ === 'datum' ? 'date' : 'text';
    const mode = f.typ === 'betrag' || f.typ === 'zahl' ? ' inputmode="decimal"' : '';
    const ph = f.typ === 'betrag' ? ' placeholder="0,00 €"' : f.typ === 'dauer' ? ` placeholder="${esc(t('fld.dauer.ph'))}"` :
      f.standard ? ` placeholder="${esc(f.standard)}"` : '';
    return `<input class="fd-input" id="${id}" type="${type}" data-f="${esc(f.name)}" value="${esc(v)}"${mode}${ph}${dis}>`;
  };
  const rows = specs.map(f => {
    const isKi = rec.quelle[f.name] === 'ki' && rec.werte[f.name];
    const side = isKi
      ? `<span class="fld-ki" title="${esc(t('fld.ki.tip'))}">${esc(t('fld.ki'))}` +
        (write ? `<button type="button" class="fd-button fd-button--transparent fld-ok" data-f="${esc(f.name)}" title="${esc(t('fld.ok.one'))}">✓</button>` : '') + '</span>'
      : (f.frei && write ? `<button type="button" class="fd-button fd-button--transparent fld-del" data-f="${esc(f.name)}" title="${esc(t('fld.del'))}">×</button>` : '<span></span>');
    return `<div class="fld-row${isKi ? ' fld-row--ki' : ''}" style="display:contents"><label class="fd-form-label" for="fld-in-${esc(f.name)}">${esc(fldLabel(f))}</label>${input(f)}${side}</div>`;
  }).join('');
  body.innerHTML =
    (write || rec.vorlage ? `<div class="fld-top"><label class="fd-form-label" for="fld-vorlage">${esc(t('fld.vorlage'))}</label>` +
      `<select id="fld-vorlage" class="fd-input set-select"${write ? '' : ' disabled'}><option value="">${esc(t('fld.v.none'))}</option>` +
      Fld.vorlagen.map(v => `<option value="${v.id}"${v.id === rec.vorlage ? ' selected' : ''}>${esc(fldVorlage(v))}</option>`).join('') +
      '</select></div>' : '') +
    (rows ? `<div class="fld-grid">${rows}</div>` : '') +
    (write ? `<div class="fld-add"><input id="fld-new-name" class="fd-input" placeholder="${esc(t('fld.new.ph'))}" maxlength="40">` +
      `<select id="fld-new-typ" class="fd-input set-select">${['text', 'betrag', 'datum', 'zahl', 'dauer'].map(x => `<option value="${x}">${esc(t('fld.t.' + x))}</option>`).join('')}</select>` +
      `<button type="button" id="fld-new" class="fd-button fd-button--transparent">${esc(t('fld.new'))}</button></div>` +
      `<div class="fld-actions"><button type="button" id="fld-save" class="fd-button fd-button--emphasized"${Fld.dirty ? '' : ' disabled'}>${esc(t('btn.save'))}</button>` +
      (ki ? `<button type="button" id="fld-ok-all" class="fd-button">${esc(t('fld.ok.all'))}</button>` : '') +
      (State.status && State.status.ai ? `<button type="button" id="fld-ai" class="fd-button fd-button--transparent">${esc(t('fld.ai'))}</button>` : '') +
      `<span id="fld-msg" class="form-msg"></span></div>` : '');
  if (!write) return;
  const changed = () => { Fld.dirty = true; $('fld-save').disabled = false; };
  body.querySelectorAll('[data-f]').forEach(el => {
    if (el.matches('input, select')) el.addEventListener('input', changed);
    if (el.matches('input')) el.addEventListener('keydown', ev => { if (ev.key === 'Enter') { ev.preventDefault(); felderSave(); } });
  });
  $('fld-vorlage').addEventListener('change', () => {
    fldRead();
    Fld.rec.vorlage = $('fld-vorlage').value || null;
    const v = Fld.vorlagen.find(x => x.id === Fld.rec.vorlage);
    (v ? v.felder : []).forEach(f => { if (f.standard && !Fld.rec.werte[f.name]) Fld.rec.werte[f.name] = f.standard; });
    Fld.dirty = true;
    felderRender();
  });
  $('fld-new').addEventListener('click', () => {
    const name = $('fld-new-name').value.trim().toLowerCase().replace(/[\s-]+/g, '_');
    if (!/^[a-zäöüß][a-z0-9äöüß_]{0,39}$/.test(name)) { setMsg($('fld-msg'), t('fld.new.bad'), false); return; }
    fldRead();
    Fld.rec.zusatz = { ...(Fld.rec.zusatz || {}), [name]: { typ: $('fld-new-typ').value } };
    Fld.dirty = true;
    felderRender();
    $('fld-in-' + name)?.focus();
  });
  body.querySelectorAll('.fld-del').forEach(b => b.addEventListener('click', () => {
    fldRead();
    delete Fld.rec.werte[b.dataset.f];
    delete Fld.rec.quelle[b.dataset.f];
    if (Fld.rec.zusatz) delete Fld.rec.zusatz[b.dataset.f];
    Fld.dirty = true;
    felderRender();
  }));
  body.querySelectorAll('.fld-ok').forEach(b => b.addEventListener('click', () => felderConfirm([b.dataset.f])));
  $('fld-ok-all')?.addEventListener('click', () => felderConfirm(null));
  $('fld-ai')?.addEventListener('click', felderAI);
  $('fld-save').addEventListener('click', felderSave);
}

// what the inputs say now; an AI value that was changed counts as typed by hand
function fldRead() {
  const rec = Fld.rec;
  document.querySelectorAll('#pv-felder-body [data-f]').forEach(el => {
    if (!el.matches('input, select')) return;
    const name = el.dataset.f;
    const spec = fldSpecs(rec).find(f => f.name === name) || { typ: 'text' };
    const before = fldShow(spec, rec.werte[name]);
    const now = el.value.trim();
    if (now === before) return;
    if (now) rec.werte[name] = now; else delete rec.werte[name];
    rec.quelle[name] = 'hand';
  });
}

async function felderSave() {
  if (Fld.busy || !Fld.doc) return;
  fldRead();
  const doc = Fld.doc;
  Fld.busy = true;
  try {
    const r = await api(`documents/${doc.id}/felder`, { method: 'PUT', body: JSON.stringify({
      vorlage: Fld.rec.vorlage, werte: Fld.rec.werte, quelle: Fld.rec.quelle, zusatz: Fld.rec.zusatz || {} }) });
    if (Fld.doc !== doc) return;
    Fld.rec = doc.felder = r;
    Fld.dirty = false;
    felderRender();
    setMsg($('fld-msg'), t('fld.saved'), true);
  } catch (e) { setMsg($('fld-msg'), e.message, false); }
  finally { Fld.busy = false; }
}

async function felderConfirm(names) {
  const doc = Fld.doc;
  if (Fld.dirty) { await felderSave(); if (Fld.dirty) return; }
  try {
    const r = await api(`documents/${doc.id}/felder/bestaetigen`, { method: 'POST', body: JSON.stringify({ felder: names }) });
    if (Fld.doc !== doc) return;
    Fld.rec = doc.felder = r;
    felderRender();
  } catch (e) { setMsg($('fld-msg'), e.message, false); }
}

async function felderAI() {
  const doc = Fld.doc;
  if (Fld.dirty) { await felderSave(); if (Fld.dirty) return; }
  const btn = $('fld-ai');
  btn.disabled = true;
  btn.textContent = t('fld.ai.busy');
  try {
    const r = await api(`documents/${doc.id}/felder/ki`, { method: 'POST' });
    if (Fld.doc !== doc) return;
    Fld.rec = doc.felder = { vorlage: r.vorlage, werte: r.werte, quelle: r.quelle, zusatz: r.zusatz };
    felderRender();
    setMsg($('fld-msg'), t(r.found ? 'fld.ai.done' : 'fld.ai.none'), r.found);
  } catch (e) {
    btn.disabled = false;
    btn.textContent = t('fld.ai');
    setMsg($('fld-msg'), e.message, false);
  }
}

// a change from elsewhere (another tab, MCP): show it unless something is being typed here
async function felderReload() {
  const doc = Fld.doc;
  if (!doc || Fld.dirty || Fld.busy || $('preview').hidden) return;
  try {
    const r = await api(`documents/${doc.id}/felder`);
    if (Fld.doc !== doc || Fld.dirty) return;
    delete r.writable;
    if (JSON.stringify(r) === JSON.stringify(Fld.rec)) return;
    Fld.rec = doc.felder = r;
    felderRender();
  } catch { /* gone: the list reload closes it */ }
}

// inbox: what the AI read from the document, stored as a proposal when it is filed
function inboxFelder(s) {
  const f = s && s.felder;
  const box = $('ib-felder');
  const show = !!(f && f.vorlage && Fld.vorlagen);
  box.hidden = $('ib-felder-label').hidden = !show;
  if (!show) { if (f && f.vorlage) fldTemplates().then(() => inboxFelder(s)).catch(() => {}); return; }
  const v = Fld.vorlagen.find(x => x.id === f.vorlage);
  const specs = fldSpecs(f);
  box.innerHTML = `<strong>${esc(v ? fldVorlage(v) : f.vorlage)}</strong><span class="fld-ki">${esc(t('fld.ki'))}</span><br>` +
    specs.filter(x => f.werte[x.name]).map(x => `${esc(fldLabel(x))}: ${esc(fldText(x, f.werte[x.name]))}`).join(' · ') +
    `<br><span class="set-hint">${esc(t('fld.ib.hint'))}</span>`;
}

// Share: the system's own sheet (iPhone, iPad, Android, Mac) – mail, messages, AirDrop, print, save to files.
// Print: on a computer the PDF goes to the printer straight from a hidden frame.
const Share = { doc: null, file: null };
const canShareFiles = () => !!(navigator.canShare && navigator.canShare({ files: [new File([''], 'x.pdf', { type: 'application/pdf' })] }));

function shareName(doc) {
  const base = (doc.title || 'Dokument').replace(/[\\/:*?"<>|]+/g, ' ').trim().slice(0, 120) || 'Dokument';
  return `${base}.${doc.ext || 'pdf'}`;
}

function shareButtons(doc, url) {
  Share.doc = { ...doc, url };
  Share.file = null;
  $('pv-share').textContent = t('pv.share');
  $('pv-share').hidden = !canShareFiles();
  $('pv-print').hidden = !(matchMedia('(hover: hover) and (pointer: fine)').matches && ['pdf', 'png', 'jpg', 'jpeg'].includes(doc.ext));
}

async function shareDoc() {
  const doc = Share.doc;
  if (!doc) return;
  const btn = $('pv-share');
  try {
    if (!Share.file) {
      btn.disabled = true;
      const res = await fetch(doc.url, { credentials: 'same-origin' });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const blob = await res.blob();
      if (Share.doc !== doc) return;                       // another document was opened meanwhile
      Share.file = new File([blob], shareName(doc), { type: blob.type || 'application/pdf' });
    }
    await navigator.share({ files: [Share.file], title: doc.title });
  } catch (err) {
    // Safari only opens the sheet straight after a tap; loading a large file takes longer – the file is ready now
    if (err.name === 'NotAllowedError' && Share.file) btn.textContent = t('pv.share.again');
    else if (err.name !== 'AbortError') toast(esc(t('pv.share.fail', { err: err.message })));
  } finally {
    btn.disabled = false;
  }
}

function printDoc() {
  const doc = Share.doc;
  if (!doc) return;
  document.getElementById('print-frame')?.remove();
  const frame = document.createElement('iframe');
  frame.id = 'print-frame';
  frame.className = 'print-frame';
  frame.title = doc.title;
  frame.addEventListener('load', () => {
    setTimeout(() => {
      try { frame.contentWindow.focus(); frame.contentWindow.print(); }
      catch { window.open(doc.url, '_blank', 'noopener'); }       // the browser's own viewer has a print button
    }, 300);
  });
  frame.src = doc.url;
  document.body.appendChild(frame);
}

function closePreview() {
  State.selected = null;
  Fld.doc = null;
  $('preview').hidden = true;
  $('split-preview').hidden = true;
  pdfPagesClose($('pv-body'));
  $('pv-body').innerHTML = '';
  renderList();
}

// --------------------------------------------------------------- status

let statusTimer = null;
async function loadStatus() {
  clearTimeout(statusTimer);
  try {
    const s = await api('status');
    State.status = s;
    const time = s.last_scan ? new Date(s.last_scan).toLocaleString(LANG, { dateStyle: 'short', timeStyle: 'short' }) : '–';
    const texts = s.texts && s.texts.done < s.texts.total ? ' · ' + t('status.texts', s.texts) : '';
    $('status').textContent = s.scanning && !s.last_scan
      ? t('status.scanning')
      : `${t('status.docs', { n: s.total })} · ${t('status.scan', { t: time })}${texts} · v${s.version}`;
    const badge = $('ib-badge');
    if (s.inbox) { badge.hidden = !s.inbox.new; badge.textContent = s.inbox.new; }
    $('dp-badge').hidden = !s.duplikate;            // null while the first search still runs
    $('dp-badge').textContent = s.duplikate || '';
    if (!$('startpage').hidden) paintHero();
    if (s.scanning && !s.last_scan) statusTimer = setTimeout(async () => { await loadStatus(); await showApp(); }, 3000);
    else statusTimer = setTimeout(loadStatus, texts ? 15000 : 60000);
  } catch { /* shown elsewhere */ }
}

// -------------------------------------------------------------- settings

const PANES = { allgemein: 'general', konto: 'account', benutzer: 'users', ordner: 'storage', ablage: 'storage', ki: 'ai', steuer: 'steuer', email: 'mail',
  sicherheit: 'security', verbindungen: 'connections', api: 'connections', system: 'system', ueber: 'about' };
const ADMIN_PANES = new Set(['users', 'storage', 'ai', 'steuer', 'mail', 'security', 'connections', 'system']);

function route() {
  if (!State.me) return;
  // a link from elsewhere (Wissen!'s Aufstellung): #/dok/<id> opens that document in the archive
  const dok = location.hash.match(/^#\/dok\/([A-Za-z0-9]{4,64})$/);
  if (dok) {
    history.replaceState(null, '', '#/');
    api('documents/' + dok[1]).then(openPreview).catch(e => toast(esc(e.message)));
  }
  const m = location.hash.match(/^#\/einstellungen(?:\/([a-z]+))?/);
  const r = State.me.is_admin ? location.hash.match(/^#\/regeln(?:\/(.*))?$/) : null;
  const imp = State.me.is_admin && /^#\/import/.test(location.hash);
  const ib = writesAny() && /^#\/eingang/.test(location.hash);
  const trash = /^#\/papierkorb/.test(location.hash);
  const doppel = /^#\/(duplikate|doppel)/.test(location.hash);
  const start = /^#\/start/.test(location.hash);
  $('startpage').hidden = !start;
  $('btn-inbox').classList.toggle('is-active', ib);
  $('btn-dupes').classList.toggle('is-active', doppel);
  $('btn-import').classList.toggle('is-active', !!imp);
  $('btn-rules').classList.toggle('is-active', !!r);
  $('trashpage').hidden = !trash;
  $('doppelpage').hidden = !doppel;
  const inSettings = !!m;
  $('settings').hidden = !inSettings;
  $('rules').hidden = !r;
  $('importpage').hidden = !imp;
  $('inboxpage').hidden = !ib;
  const other = inSettings || !!r || imp || ib || trash || doppel || start;
  $('archive-toolbar').hidden = other;
  $('archive-layout').hidden = other;
  if (other) $('tree-panel').classList.remove('is-open');   // not waiting open behind another page
  if (!ib) clearTimeout(Inb.timer);
  if (ib) { openInbox(); return; }
  if (start) { loadStart(); return; }
  if (trash) { loadTrash(); return; }
  if (doppel) { loadDoppel(); return; }
  if (r) { openRules(r[1] ? decodeURIComponent(r[1]) : ''); return; }
  if (imp) { loadImport(); return; }
  if (!inSettings) return;
  let pane = PANES[m && m[1]] || 'general';
  if (ADMIN_PANES.has(pane) && !State.me.is_admin) pane = 'general';
  $('acc-who').textContent = t('acc.who', { name: State.me.display_name || State.me.name });
  showPane(pane);
}

function showPane(pane) {
  document.querySelectorAll('.set-link').forEach(a => a.classList.toggle('is-active', a.dataset.pane === pane));
  document.querySelectorAll('.set-pane').forEach(p => { p.hidden = p.dataset.pane !== pane; });
  if (pane !== 'users') $('usr-form').hidden = true;
  if (pane === 'general') $('set-theme').value = theme;
  const loaders = {
    users: [loadUsers], account: [loadAccountSecurity], security: [loadSecurity], connections: [loadApiKey, loadMcp, loadDav],
    mail: [loadMail], ai: [loadAI], steuer: [loadSteuerSettings], about: [loadAbout], storage: [loadStorage], system: [loadSystem],
  };
  syncNeeds();
  // the loaders set the switches only once their data is in; grey out the dependent rows after that
  for (const load of loaders[pane] || []) {
    Promise.resolve(load()).catch(e => { if (e.message !== 'unauthorized') toast(esc(errText(e))); }).finally(syncNeeds);
  }
}

// ---- settings that save themselves (like CutStock): a change saves the whole form; text fields
// fire "change" only when they are left, so nothing half-typed goes out. Buttons stay for actions.
function initAutosave() {
  document.querySelectorAll('form[data-autosave]').forEach(form => {
    // several changes in quick succession (a picked folder, a ticked box) go out as one save
    const run = debounce(() => form.requestSubmit(), 250);
    form.addEventListener('change', ev => {
      const el = ev.target;
      if (el.closest('[data-nosave]') || el.hasAttribute('data-nosave')) return;
      syncNeeds();
      const q = el.dataset.confirm;
      if (q && el.value.trim() !== (el.dataset.saved ?? el.defaultValue) && !confirm(t(q, { path: el.value.trim() || '–' }))) {
        el.value = el.dataset.saved ?? el.defaultValue;
        return;
      }
      if (q) el.dataset.saved = el.value.trim();
      run();
    });
    // Enter in a text field saves as well, but must not submit twice
    form.addEventListener('keydown', ev => {
      if (ev.key === 'Enter' && ev.target.matches('input:not([type=checkbox])')) { ev.preventDefault(); ev.target.blur(); }
    });
  });
}

// rows that depend on a switch are greyed out while it is off
function syncNeeds() {
  document.querySelectorAll('#settings [data-needs]').forEach(row => {
    const sw = $(row.dataset.needs);
    row.classList.toggle('is-disabled', !!sw && !sw.checked);
  });
}

async function loadAbout() {
  const s = await api('status');
  $('about-version').textContent = s.version;
  $('about-manual').href = LANG === 'de' ? 'https://worldgate.de/ordnung/handbuch/' : 'https://worldgate.de/en/ordnung-en/manual/';
  if (State.me.is_admin) showUpdateCard(await loadUpdate());
}

function setMsg(el, text, ok) {
  el.textContent = text;
  el.className = 'form-msg ' + (ok ? 'is-ok' : 'is-error');
}

let users = [];
let editing = null;   // null = new user, else name

async function loadUsers() {
  users = await api('users');
  const rows = $('usr-rows');
  rows.innerHTML = '';
  for (const u of users) {
    const tr = document.createElement('tr');
    tr.className = 'fd-table__row';
    const areas = u.is_admin ? t('usr.all')
      : (Object.entries(u.areas).map(([a, p]) => `${areaLabel(a)} (${t('perm.' + p)})`).join(', ') || t('usr.none'));
    tr.innerHTML =
      `<td class="fd-table__cell"><div class="doc-title">${esc(u.display_name || u.name)}</div><div class="doc-folder">${esc(u.name)}</div></td>` +
      `<td class="fd-table__cell"><span class="role-badge">${t(u.is_admin ? 'usr.adminrole' : 'usr.userrole')}</span></td>` +
      `<td class="fd-table__cell">${esc(areas)}</td>` +
      `<td class="fd-table__cell"><span class="mfa-badge${u.totp ? '' : ' is-off'}">${t(u.totp ? 'usr.mfa.on' : 'usr.mfa.off')}</span>${u.oidc ? ` <span class="mfa-badge">${t('usr.oidc')}</span>` : ''}</td>` +
      `<td class="fd-table__cell usr-actions">` +
      `<button class="fd-button fd-button--transparent" data-act="edit">${t('btn.edit')}</button>` +
      (u.name === State.me.name ? '' : `<button class="fd-button fd-button--transparent fd-button--negative" data-act="del">${t('btn.delete')}</button>`) +
      `</td>`;
    tr.querySelector('[data-act="edit"]').addEventListener('click', () => editUser(u));
    tr.querySelector('[data-act="del"]')?.addEventListener('click', () => deleteUser(u));
    rows.appendChild(tr);
  }
}

function editUser(u) {
  editing = u ? u.name : null;
  const form = $('usr-form');
  form.hidden = false;
  $('usr-msg').textContent = '';
  $('usr-form-title').textContent = u ? t('usr.edit', { name: u.name }) : t('usr.new');
  $('usr-name').value = u ? u.name : '';
  $('usr-name').disabled = !!u;
  $('usr-display').value = u ? u.display_name : '';
  $('usr-pass').value = '';
  $('usr-pass').required = !u;
  $('usr-pass').placeholder = u ? t('usr.pass.keep') : '';
  $('usr-admin').checked = u ? u.is_admin : false;
  $('usr-signout').checked = false;
  $('usr-reset-totp').checked = false;
  document.querySelectorAll('.usr-existing').forEach(el => { el.hidden = !u; });
  document.querySelectorAll('.usr-mfa-reset').forEach(el => { el.hidden = !(u && u.totp); });
  const box = $('usr-areas');
  box.innerHTML = '';
  for (const area of State.areas) {
    const label = document.createElement('span');
    label.innerHTML = `<span class="area-dot" style="--dot:${areaColor(area.name)}"></span> ${esc(areaLabel(area.name))}`;
    const select = document.createElement('select');
    select.dataset.area = area.name;
    for (const p of ['none', 'read', 'write']) {
      const opt = document.createElement('option');
      opt.value = p;
      opt.textContent = t('perm.' + p);
      select.appendChild(opt);
    }
    select.value = (u && u.areas[area.name]) || 'none';
    box.append(label, select);
  }
  $('usr-emails').value = u ? (u.emails || []).join(', ') : '';
  const mailArea = $('usr-mail-area');
  mailArea.innerHTML = `<option value="">${esc(t('usr.mailarea.auto'))}</option>` +
    State.areas.map(a => `<option value="${esc(a.name)}">${esc(areaLabel(a.name))}</option>`).join('');
  mailArea.value = (u && u.mail_area) || '';
  syncAdminAreas();
  (u ? $('usr-display') : $('usr-name')).focus();
}

function syncAdminAreas() {
  const admin = $('usr-admin').checked;
  $('usr-areas').querySelectorAll('select').forEach(s => { s.disabled = admin; });
}

async function saveUser(ev) {
  ev.preventDefault();
  const areas = {};
  $('usr-areas').querySelectorAll('select').forEach(s => { if (s.value !== 'none') areas[s.dataset.area] = s.value; });
  const body = {
    display_name: $('usr-display').value,
    is_admin: $('usr-admin').checked,
    areas,
    emails: $('usr-emails').value.split(/[,;\s]+/).map(s => s.trim()).filter(Boolean),
    mail_area: $('usr-mail-area').value,
  };
  if ($('usr-pass').value) body.password = $('usr-pass').value;
  try {
    if (editing) {
      if ($('usr-signout').checked) body.sign_out = true;
      if ($('usr-reset-totp').checked) body.reset_totp = true;
      await api('users/' + encodeURIComponent(editing), { method: 'PATCH', body: JSON.stringify(body) });
    } else {
      body.name = $('usr-name').value.trim().toLowerCase();
      await api('users', { method: 'POST', body: JSON.stringify(body) });
    }
    $('usr-form').hidden = true;
    await loadUsers();
  } catch (e) {
    setMsg($('usr-msg'), errText(e), false);
  }
}

async function deleteUser(u) {
  if (!confirm(t('usr.delete.q', { name: u.name }))) return;
  try {
    await api('users/' + encodeURIComponent(u.name), { method: 'DELETE' });
    await loadUsers();
  } catch (e) {
    alert(errText(e));
  }
}

// ------------------------------------------------- second factor, devices

const fmtTime = ts => new Date(ts * 1000).toLocaleString(LANG, { dateStyle: 'short', timeStyle: 'short' });

function mfaView(mode) {
  // mode: 'off' | 'setup' | 'codes' | 'on'
  $('mfa-start').hidden = mode !== 'off';
  $('mfa-setup').hidden = mode !== 'setup';
  $('mfa-codes').hidden = mode !== 'codes';
  $('mfa-on').hidden = mode !== 'on';
  document.querySelectorAll('#mfa-card .form-msg').forEach(el => { el.textContent = ''; });
}

async function loadAccountSecurity() {
  if (State.me.name === 'api') { $('mfa-card').hidden = true; return; }
  if (!$('mfa-codes').hidden || !$('mfa-setup').hidden) { loadSessions(); return; }   // mid-setup: keep it
  State.me = await api('me');
  passwordRule(State.me.min_password);
  $('mfa-state').textContent = State.me.totp
    ? t('mfa.state.on', { n: State.me.recovery_left }) : t('mfa.state.off');
  mfaView(State.me.totp ? 'on' : 'off');
  loadSessions();
}

async function loadSessions() {
  const list = await api('me/sessions');
  const rows = $('ses-rows');
  rows.innerHTML = '';
  for (const s of list) {
    const tr = document.createElement('tr');
    tr.className = 'fd-table__row';
    const where = [s.external ? t('ses.out') : t('ses.in'), s.ip, s.mfa ? t('ses.mfa') : ''].filter(Boolean).join(' · ');
    tr.innerHTML =
      `<td class="fd-table__cell"><div class="doc-title">${esc(s.device)}${s.current ? ` <span class="mfa-badge">${t('ses.this')}</span>` : ''}</div>` +
      `<div class="doc-folder">${esc(where)}</div></td>` +
      `<td class="fd-table__cell"><div class="doc-folder">${esc(t('ses.seen', { time: fmtTime(s.last_seen) }))}</div>` +
      `<div class="doc-folder">${esc(t('ses.since', { time: fmtTime(s.created) }))}</div></td>` +
      `<td class="fd-table__cell ses-act">` +
      (s.current ? '' : `<button class="fd-button fd-button--transparent" type="button">${t('ses.end')}</button>`) + `</td>`;
    tr.title = s.agent;
    tr.querySelector('button')?.addEventListener('click', async () => {
      await api('me/sessions/' + encodeURIComponent(s.id), { method: 'DELETE' });
      loadSessions();
    });
    rows.appendChild(tr);
  }
  $('ses-others').hidden = list.length < 2;
}

function showRecoveryCodes(codes) {
  $('mfa-code-list').textContent = codes.join('\n');
  mfaView('codes');
}

function initAccountSecurity() {
  $('mfa-start').addEventListener('submit', async ev => {
    ev.preventDefault();
    try {
      const r = await api('me/totp/setup', { method: 'POST', body: JSON.stringify({ password: $('mfa-pass').value }) });
      $('mfa-pass').value = '';
      $('mfa-qr').src = r.qr;
      $('mfa-secret').textContent = r.secret;
      mfaView('setup');
      $('mfa-code').value = '';
      $('mfa-code').focus();
    } catch (e) { setMsg($('mfa-msg-start'), errText(e), false); }
  });
  $('mfa-abort').addEventListener('click', () => { mfaView('off'); });
  $('mfa-confirm').addEventListener('submit', async ev => {
    ev.preventDefault();
    try {
      const r = await api('me/totp/enable', { method: 'POST', body: JSON.stringify({ code: $('mfa-code').value }) });
      showRecoveryCodes(r.recovery_codes);
    } catch (e) { setMsg($('mfa-msg-confirm'), errText(e), false); }
  });
  $('mfa-copy').addEventListener('click', async () => {
    try { await navigator.clipboard.writeText($('mfa-code-list').textContent); toast(esc(t('mfa.copied')), null, 2500); }
    catch { /* select-all on the list still works */ }
  });
  $('mfa-done').addEventListener('click', () => { $('mfa-codes').hidden = true; loadAccountSecurity(); });
  $('mfa-renew').addEventListener('submit', async ev => {
    ev.preventDefault();
    try {
      const r = await api('me/totp/recovery', { method: 'POST', body: JSON.stringify({ code: $('mfa-renew-code').value }) });
      $('mfa-renew-code').value = '';
      showRecoveryCodes(r.recovery_codes);
    } catch (e) { setMsg($('mfa-msg-renew'), errText(e), false); }
  });
  $('mfa-off-form').addEventListener('submit', async ev => {
    ev.preventDefault();
    if (!confirm(t('mfa.off.q'))) return;
    try {
      await api('me/totp/disable', { method: 'POST',
        body: JSON.stringify({ password: $('mfa-off-pass').value, code: $('mfa-off-code').value }) });
      $('mfa-off-pass').value = ''; $('mfa-off-code').value = '';
      toast(esc(t('mfa.off.ok')), null, 4000);
      loadAccountSecurity();
    } catch (e) { setMsg($('mfa-msg-off'), errText(e), false); }
  });
  $('ses-others').addEventListener('click', async () => {
    const r = await api('me/sessions/others', { method: 'POST' });
    toast(esc(t('ses.ended', { n: r.signed_out })), null, 4000);
    loadSessions();
  });
}

// ---------------------------------------------------------------- mail inbox

let mailCfg = null;

async function loadMail() {
  mailCfg = await api('mail');
  $('ml-enabled').checked = mailCfg.enabled;
  $('ml-host').value = mailCfg.host;
  $('ml-port').value = mailCfg.port;
  $('ml-user').value = mailCfg.user;
  $('ml-pass').value = '';
  $('ml-pass').placeholder = mailCfg.has_password ? t('ml.pass.set') : '';
  $('ml-clear-pass').hidden = !mailCfg.has_password;
  $('ml-folder').value = mailCfg.folder;
  $('ml-auth').checked = mailCfg.check_auth;
  $('ml-days').value = mailCfg.reject_days;
  const known = mailCfg.senders.filter(s => s.emails.length);
  $('ml-senders').innerHTML = known.length
    ? known.map(s => `<div class="ml-sender"><b>${esc(s.display_name || s.name)}</b> ` +
        `<span>${s.emails.map(esc).join(', ')}</span> → ` +
        `<span>${s.area ? `<span class="area-dot" style="--dot:${areaColor(s.area)}"></span> ${esc(areaLabel(s.area))}` : esc(t('ml.area.pick'))}</span></div>`).join('')
    : `<p class="field-hint is-warn">${esc(t('ml.senders.none'))}</p>`;
  renderMailLog();
  $('ml-msg').textContent = '';
}

function renderMailLog() {
  const events = mailCfg.events || [];
  $('ml-log').innerHTML = events.length ? events.map(e => {
    const when = new Date(e.time).toLocaleString(LANG, { dateStyle: 'short', timeStyle: 'short' });
    const what = e.result === 'accepted'
      ? t('ml.ev.ok', { n: e.files.length, area: e.area ? areaLabel(e.area) : t('ml.area.pick') })
      : t('ml.ev.' + (e.reason === 'unknown_sender' || e.reason === 'forged' || e.reason === 'no_pdf' ? e.reason : 'error'), { detail: e.reason });
    return `<div class="ml-ev ml-ev--${esc(e.result)}"><span class="ml-ev__when">${esc(when)}</span>` +
      `<span class="ml-ev__from">${esc(e.from || '–')}</span><span class="ml-ev__subj">${esc(e.subject || '')}</span>` +
      `<span class="ml-ev__what">${esc(what)}</span></div>`;
  }).join('') : `<p class="field-hint">${esc(t('ml.log.none'))}</p>`;
}

async function saveMail(extra = {}) {
  const body = {
    enabled: $('ml-enabled').checked,
    host: $('ml-host').value.trim(),
    port: parseInt($('ml-port').value, 10) || 993,
    user: $('ml-user').value.trim(),
    folder: $('ml-folder').value.trim() || 'INBOX',
    check_auth: $('ml-auth').checked,
    reject_days: Math.max(0, parseInt($('ml-days').value, 10) || 0),
    ...extra,
  };
  if ($('ml-pass').value.trim()) body.password = $('ml-pass').value.trim();
  await api('mail', { method: 'PUT', body: JSON.stringify(body) });
  await loadMail();
}

function initMail() {
  $('ml-form').addEventListener('submit', async ev => {
    ev.preventDefault();
    try { await saveMail(); setMsg($('ml-msg'), t('sec.saved'), true); }
    catch (e) { setMsg($('ml-msg'), errText(e), false); }
  });
  $('ml-clear-pass').addEventListener('click', async () => {
    try { await saveMail({ clear_password: true, enabled: false }); } catch (e) { setMsg($('ml-msg'), errText(e), false); }
  });
  $('ml-test').addEventListener('click', async () => {
    try {
      await saveMail();
      const r = await api('mail/test', { method: 'POST' });
      setMsg($('ml-msg'), t('ml.test.ok', { n: r.waiting }), true);
    } catch (e) { setMsg($('ml-msg'), errText(e), false); }
  });
  $('ml-fetch').addEventListener('click', async () => {
    try {
      await saveMail();
      const r = await api('mail/fetch', { method: 'POST' });
      await loadMail();
      setMsg($('ml-msg'), r.started ? t('ml.fetch.ok', { n: r.mails, files: r.files }) : t('ml.fetch.busy'), true);
      loadStatus();
    } catch (e) { setMsg($('ml-msg'), errText(e), false); }
  });
}

// ---------------------------------------------------------------- security

let security = null;

async function loadSecurity() {
  security = await api('security');
  $('sec-where').textContent = t(State.me.external ? 'sec.where.out' : 'sec.where.in');
  $('sec-nets').value = security.internal_networks;
  $('sec-nets').placeholder = security.networks_default;
  $('sec-nets-here').textContent = t('sec.nets.here', { ip: security.client_ip, where: t(State.me.external ? 'sec.nets.out' : 'sec.nets.in') });
  $('sec-ext').checked = security.require_2fa_external;
  $('sec-int').checked = security.require_2fa_internal;
  $('sec-min').value = security.min_password;
  passwordRule(security.min_password);
  $('sec-url').value = security.ntfy_url;
  $('sec-token').value = '';
  $('sec-token').placeholder = security.has_ntfy_token ? t('sec.token.set') : 'tk_…';
  $('sec-clear-token').hidden = !security.has_ntfy_token;
  $('sec-n-ext').checked = security.notify_external_login;
  $('sec-n-lock').checked = security.notify_lockout;
  $('sec-n-2fa').checked = security.notify_2fa_changes;
  $('sec-n-check').checked = security.notify_check;
  $('oidc-on').checked = security.oidc_enabled;
  $('oidc-issuer').value = security.oidc_issuer;
  $('oidc-client').value = security.oidc_client_id;
  $('oidc-secret').value = '';
  $('oidc-secret').placeholder = security.has_oidc_secret ? t('sec.token.set') : '';
  $('oidc-clear-secret').hidden = !security.has_oidc_secret;
  $('oidc-callback').value = security.oidc_callback;
  $('oidc-name').value = security.oidc_name;
  $('oidc-create').checked = security.oidc_auto_create;
  $('oidc-linked').textContent = security.oidc_linked.length
    ? t('oidc.linked', { names: security.oidc_linked.join(', ') }) : t('oidc.linked.none');
  $('oidc-msg').textContent = '';
  const without = security.without_2fa;
  $('sec-without').hidden = !without.length;
  $('sec-without').textContent = t('sec.without', { names: without.join(', ') });
  $('sec-msg').textContent = '';
}

async function saveSecurity(extra = {}) {
  const body = {
    internal_networks: $('sec-nets').value.trim(),
    require_2fa_external: $('sec-ext').checked,
    require_2fa_internal: $('sec-int').checked,
    min_password: Number($('sec-min').value),
    ntfy_url: $('sec-url').value.trim(),
    notify_external_login: $('sec-n-ext').checked,
    notify_lockout: $('sec-n-lock').checked,
    notify_2fa_changes: $('sec-n-2fa').checked,
    notify_check: $('sec-n-check').checked,
    oidc_enabled: $('oidc-on').checked,
    oidc_issuer: $('oidc-issuer').value.trim(),
    oidc_client_id: $('oidc-client').value.trim(),
    oidc_name: $('oidc-name').value.trim() || 'Pocket ID',
    oidc_auto_create: $('oidc-create').checked,
    ...extra,
  };
  if ($('sec-token').value.trim()) body.ntfy_token = $('sec-token').value.trim();
  if ($('oidc-secret').value.trim()) body.oidc_client_secret = $('oidc-secret').value.trim();
  await api('security', { method: 'PUT', body: JSON.stringify(body) });
  await loadSecurity();
}

function initSecurity() {
  $('sec-form').addEventListener('submit', async ev => {
    ev.preventDefault();
    try { await saveSecurity(); setMsg($('sec-msg'), t('sec.saved'), true); }
    catch (e) {
      // say it where it happened; a refused switch goes back to how it is saved
      const box = /provider/.test(e.message) ? $('oidc-msg') : $('sec-msg');
      if (/provider/.test(e.message)) $('oidc-on').checked = security.oidc_enabled;
      setMsg(box, errText(e), false);
    }
  });
  $('sec-clear-token').addEventListener('click', async () => {
    try { await saveSecurity({ clear_ntfy_token: true }); } catch (e) { setMsg($('sec-msg'), errText(e), false); }
  });
  $('oidc-clear-secret').addEventListener('click', async () => {
    try { await saveSecurity({ clear_oidc_secret: true, oidc_enabled: false }); } catch (e) { setMsg($('oidc-msg'), errText(e), false); }
  });
  $('oidc-copy').addEventListener('click', async () => {
    try { await navigator.clipboard.writeText($('oidc-callback').value); setMsg($('oidc-msg'), t('oidc.copied'), true); }
    catch { $('oidc-callback').select(); }
  });
  $('oidc-test').addEventListener('click', async () => {
    try {
      const r = await api('security/oidc/test', { method: 'POST' });
      setMsg($('oidc-msg'), t('oidc.test.ok', { issuer: r.issuer }), true);
    } catch (e) { setMsg($('oidc-msg'), errText(e), false); }
  });
  $('sec-test').addEventListener('click', async () => {
    try {
      await saveSecurity();
      await api('security/test', { method: 'POST' });
      setMsg($('sec-msg'), t('sec.test.ok'), true);
    } catch (e) { setMsg($('sec-msg'), errText(e), false); }
  });
}

function showFreshKey(token) {
  $('api-fresh').hidden = !token;
  $('api-key').value = token || '';
  $('api-example').textContent = `curl -H "Authorization: Bearer ${token || '…'}" \\\n     "${location.origin}/api/documents?q=versicherung&limit=5"`;
  if (token) $('api-key').select();
}

const shortTime = iso => iso ? new Date(iso).toLocaleString(LANG, { dateStyle: 'short', timeStyle: 'short' }) : '–';

async function loadApiKey() {
  $('api-guide').href = LANG === 'de' ? 'https://worldgate.de/ordnung/api/' : 'https://worldgate.de/en/ordnung-en/api/';
  showFreshKey('');
  $('api-msg').textContent = '';
  const keys = await api('security/api-keys');
  $('api-none').hidden = keys.length > 0;
  const rows = $('api-rows');
  rows.innerHTML = '';
  for (const k of keys) {
    const tr = document.createElement('tr');
    tr.className = 'fd-table__row';
    tr.innerHTML =
      `<td class="fd-table__cell"><b>${esc(k.name)}</b> <span class="field-hint">…${esc(k.hint)}</span></td>` +
      `<td class="fd-table__cell"><select class="fd-input api-right-sel">` +
      `<option value="write"${k.right === 'write' ? ' selected' : ''}>${esc(t('api.right.write'))}</option>` +
      `<option value="read"${k.right === 'read' ? ' selected' : ''}>${esc(t('api.right.read'))}</option>` +
      `<option value="app"${k.right === 'app' ? ' selected' : ''}>${esc(t('api.right.app'))}</option></select></td>` +
      `<td class="fd-table__cell">${esc(shortTime(k.made))}</td>` +
      `<td class="fd-table__cell">${esc(k.last ? shortTime(k.last) : t('api.never'))}</td>` +
      `<td class="fd-table__cell api-actions"><button type="button" class="fd-button fd-button--transparent" data-k="renew">${esc(t('api.renew'))}</button>` +
      `<button type="button" class="fd-button fd-button--transparent fd-button--negative" data-k="del">${esc(t('api.del'))}</button></td>`;
    tr.querySelector('.api-right-sel').addEventListener('change', async ev => {
      try {
        await api('security/api-keys/' + k.id, { method: 'PATCH', body: JSON.stringify({ right: ev.target.value }) });
        setMsg($('api-msg'), t('api.saved', { name: k.name }), true);
      } catch (e) { setMsg($('api-msg'), errText(e), false); }
    });
    tr.querySelector('[data-k="renew"]').addEventListener('click', async () => {
      if (!confirm(t('api.renew.q', { name: k.name }))) return;
      try {
        const r = await api(`security/api-keys/${k.id}/renew`, { method: 'POST' });
        await loadApiKey();
        showFreshKey(r.token);
      } catch (e) { setMsg($('api-msg'), errText(e), false); }
    });
    tr.querySelector('[data-k="del"]').addEventListener('click', async () => {
      if (!confirm(t('api.del.q2', { name: k.name }))) return;
      try {
        await api('security/api-keys/' + k.id, { method: 'DELETE' });
        loadApiKey();
      } catch (e) { setMsg($('api-msg'), errText(e), false); }
    });
    rows.appendChild(tr);
  }
}

function initApiKey() {
  $('api-copy').addEventListener('click', async () => {
    try { await navigator.clipboard.writeText($('api-key').value); toast(esc(t('api.copied')), null, 2500); }
    catch { $('api-key').select(); }
  });
  const add = async () => {
    const name = $('api-name').value.trim();
    if (!name) { $('api-name').focus(); return; }
    try {
      const r = await api('security/api-keys', { method: 'POST', body: JSON.stringify({ name, right: $('api-right').value }) });
      $('api-name').value = '';
      await loadApiKey();
      showFreshKey(r.token);
    } catch (e) { setMsg($('api-msg'), errText(e), false); }
  };
  $('api-add').addEventListener('click', add);
  $('api-name').addEventListener('keydown', ev => { if (ev.key === 'Enter') { ev.preventDefault(); add(); } });
  $('mcp-on').addEventListener('change', saveMcp);
}

// the WebDAV door for the phone (Settings → Connections): upload keys that only put files into the inbox
function areaOptions(select, areas, value) {
  select.innerHTML = `<option value="">${esc(t('dav.area.none'))}</option>`
    + areas.map(a => `<option value="${esc(a)}">${esc(areaLabel(a) || a)}</option>`).join('');
  select.value = areas.includes(value) ? value : '';
}

function showDav(state, key = '') {
  $('dav-url').textContent = new URL('dav/', location.href.split('#')[0]).href;
  areaOptions($('dav-area'), state.areas, $('dav-area').value);
  $('dav-fresh').hidden = !key;
  $('dav-key').value = key;
  const rows = $('dav-rows');
  rows.innerHTML = '';
  if (!state.keys.length) {
    rows.innerHTML = `<tr class="fd-table__row"><td class="fd-table__cell field-hint">${esc(t('dav.none'))}</td></tr>`;
    return;
  }
  for (const k of state.keys) {
    const tr = document.createElement('tr');
    tr.className = 'fd-table__row';
    const used = k.last ? t('dav.used', { n: k.count, when: shortTime(new Date(k.last * 1000).toISOString()) }) : t('dav.unused');
    tr.innerHTML =
      `<td class="fd-table__cell"><input class="fd-input dav-name" maxlength="40" value="${esc(k.name)}" aria-label="${esc(t('api.col.name'))}"></td>` +
      `<td class="fd-table__cell"><select class="fd-input dav-area-sel" aria-label="${esc(t('dav.area'))}"></select></td>` +
      `<td class="fd-table__cell field-hint">${esc(used)}</td>` +
      `<td class="fd-table__cell api-actions"><button type="button" class="fd-button fd-button--transparent" data-k="renew">${esc(t('api.renew'))}</button>` +
      `<button type="button" class="fd-button fd-button--transparent fd-button--negative" data-k="del">${esc(t('api.del'))}</button></td>`;
    areaOptions(tr.querySelector('.dav-area-sel'), state.areas, k.area);
    const change = async body => {
      try { showDav(await api('dav/keys/' + k.id, { method: 'PATCH', body: JSON.stringify(body) })); setMsg($('dav-msg'), t('api.saved', { name: body.name ?? k.name }), true); }
      catch (e) { setMsg($('dav-msg'), errText(e), false); }
    };
    tr.querySelector('.dav-name').addEventListener('change', ev => change({ name: ev.target.value }));
    tr.querySelector('.dav-area-sel').addEventListener('change', ev => change({ area: ev.target.value }));
    tr.querySelector('[data-k="renew"]').addEventListener('click', async () => {
      if (!confirm(t('dav.renew.q', { name: k.name || '–' }))) return;
      try { const r = await api(`dav/keys/${k.id}/renew`, { method: 'POST' }); showDav(r, r.key); }
      catch (e) { setMsg($('dav-msg'), errText(e), false); }
    });
    tr.querySelector('[data-k="del"]').addEventListener('click', async () => {
      if (!confirm(t('dav.del.q', { name: k.name || '–' }))) return;
      try { showDav(await api('dav/keys/' + k.id, { method: 'DELETE' })); }
      catch (e) { setMsg($('dav-msg'), errText(e), false); }
    });
    rows.appendChild(tr);
  }
}

async function loadDav() {
  $('dav-msg').textContent = '';
  try { showDav(await api('dav')); } catch (e) { setMsg($('dav-msg'), errText(e), false); }
}

function initDav() {
  $('dav-copy').addEventListener('click', async () => {
    try { await navigator.clipboard.writeText($('dav-key').value); toast(esc(t('api.copied')), null, 2500); }
    catch { $('dav-key').select(); }
  });
  const add = async () => {
    const name = $('dav-name').value.trim();
    if (!name) { $('dav-name').focus(); return; }
    try {
      const r = await api('dav/keys', { method: 'POST', body: JSON.stringify({ name, area: $('dav-area').value }) });
      $('dav-name').value = '';
      showDav(r, r.key);
    } catch (e) { setMsg($('dav-msg'), errText(e), false); }
  };
  $('dav-add').addEventListener('click', add);
  $('dav-name').addEventListener('keydown', ev => { if (ev.key === 'Enter') { ev.preventDefault(); add(); } });
}

// the switch for the MCP endpoint (Settings → Connections); the assistant signs in with a key from above
async function loadMcp() {
  $('mcp-msg').textContent = '';
  $('mcp-url').textContent = new URL('api/mcp', location.href.split('#')[0]).href;
  try { $('mcp-on').checked = (await api('system/settings')).mcp; } catch (e) { setMsg($('mcp-msg'), errText(e), false); }
}

async function saveMcp() {
  const on = $('mcp-on').checked;
  try {
    const saved = await api('system/settings', { method: 'PUT', body: JSON.stringify({ mcp: on }) });
    $('mcp-on').checked = saved.mcp;
    setMsg($('mcp-msg'), t(saved.mcp ? 'mcp.saved.on' : 'mcp.saved.off'), true);
  } catch (e) {
    $('mcp-on').checked = !on;
    setMsg($('mcp-msg'), errText(e), false);
  }
}

async function loadSystem() {
  const s = await api('status');
  const time = s.last_scan ? new Date(s.last_scan).toLocaleString(LANG) : '–';
  const rows = [
    ['sys.version', s.version],
    ['sys.mode', t(s.readonly ? 'sys.readonly' : 'sys.writable')],
    ['sys.docs', s.total],
    ['sys.scan', `${time} (${s.last_scan_seconds ?? '–'} s)`],
    ['sys.texts', `${s.texts.done} / ${s.texts.total}`],
    ['sys.ocrstate', t(s.ocr ? 'sys.on' : 'sys.off')],
    ['sys.ocr', s.texts.ocr_pages],
    ['sys.errors', s.texts.errors],
  ];
  $('sys-info').innerHTML = rows.map(([k, v]) => `<dt>${esc(t(k))}</dt><dd>${esc(v)}</dd>`).join('');
  loadTextErrors();
  if (!State.me.is_admin) return;
  showSystemSettings(await api('system/settings'));
  await loadCheck();
}

// --------------------------------------------------------------- integrity check (only reads, never repairs)

let checkTimer = null;

async function loadCheck() {
  clearTimeout(checkTimer);
  if (!State.me || !State.me.is_admin) return;
  let c;
  try { c = await api('pruefung'); } catch (e) { setMsg($('chk-msg'), errText(e), false); return; }
  showCheck(c);
}

function chkTime(iso) { return iso ? new Date(iso).toLocaleString(LANG, { dateStyle: 'medium', timeStyle: 'short' }) : '–'; }

function chkSize(bytes) {
  const [n, unit] = bytes >= 1e9 ? [bytes / 1e9, 'GB'] : bytes >= 1e6 ? [bytes / 1e6, 'MB'] : [bytes / 1e3, 'kB'];
  return `${n.toLocaleString(LANG, { maximumFractionDigits: 1 })} ${unit}`;
}

function chkItem(f) {
  const d = f.detail;
  const vars = { ...d, good: chkTime(d.good), date: chkTime(d.date), examples: (d.examples || []).join(', ') };
  const why = f.kind === 'damaged' ? 'chk.w.' + d.why
    : f.kind === 'invalid' ? 'chk.i.' + d.why
      : f.kind === 'unreadable' && d.error === 'folder' ? 'chk.w.folder' : 'chk.w.' + f.kind;
  return `<li class="${f.note ? '' : 'is-bad'}"><div class="chk-what"><strong>${esc(t('chk.k.' + f.kind, vars))}</strong>` +
    (f.path ? ` <span class="chk-path">${esc(f.path)}</span>` : '') +
    `<div class="sys-err-why">${esc(t(why, vars))} ${esc(t('chk.since', { time: chkTime(f.found) }))}</div></div>` +
    (f.acceptable ? `<button class="fd-button fd-button--compact" type="button" data-accept="${f.id}" title="${esc(t('chk.accept.title'))}">${esc(t('chk.accept'))}</button>` : '') + '</li>';
}

function showCheck(c) {
  clearTimeout(checkTimer);
  const box = $('chk-state');
  const l = c.last;
  const vars = { time: chkTime(l.finished), files: (l.files || 0).toLocaleString(LANG), size: chkSize(l.bytes || 0), n: c.serious };
  const key = c.running ? (c.progress.total ? 'chk.running' : 'chk.starting')
    : c.state === 'never' ? 'chk.never' : c.state === 'bad' ? 'chk.bad' : l.first ? 'chk.first' : 'chk.ok';
  box.textContent = t(key, c.running ? c.progress : vars);
  box.className = 'chk-state' + (c.running || c.state === 'never' ? '' : c.state === 'bad' ? ' is-bad' : ' is-ok');
  const more = c.more ? `<li>${esc(t('chk.more', { n: c.more }))}</li>` : '';
  const bad = c.items.filter(f => !f.note), notes = c.items.filter(f => f.note);
  $('chk-list').hidden = !bad.length;
  $('chk-list').innerHTML = bad.map(chkItem).join('') + (bad.length ? more : '');
  $('chk-notes').hidden = !notes.length;
  $('chk-notes-sum').textContent = t('chk.notes', { n: c.notes });
  $('chk-notes-list').innerHTML = notes.map(chkItem).join('') + (bad.length ? '' : more);
  $('chk-now').disabled = c.running;
  if (c.running) checkTimer = setTimeout(() => { if (!document.querySelector('[data-pane="system"].set-pane').hidden) loadCheck(); }, 1500);
}

function initCheck() {
  $('chk-now').addEventListener('click', async () => {
    try {
      await api('pruefung', { method: 'POST' });
      setMsg($('chk-msg'), '', true);
      $('chk-now').disabled = true;
      $('chk-state').textContent = t('chk.starting');
      $('chk-state').className = 'chk-state';
      checkTimer = setTimeout(loadCheck, 800);
    } catch (e) { setMsg($('chk-msg'), errText(e), false); }
  });
  $('chk').addEventListener('click', async ev => {
    const btn = ev.target.closest('[data-accept]');
    if (!btn || !confirm(t('chk.accept.q'))) return;
    try {
      showCheck(await api(`pruefung/${btn.dataset.accept}/stimmt`, { method: 'POST' }));
      setMsg($('chk-msg'), '', true);
    } catch (e) { setMsg($('chk-msg'), errText(e), false); }
  });
}

// --------------------------------------------------------------- update check (version.worldgate.de)

function updDate(d) { return d ? new Date(d + 'T12:00').toLocaleDateString(LANG) : '–'; }

async function loadUpdate() {
  const btn = $('btn-update');
  btn.hidden = true;
  if (!State.me.is_admin) return null;
  let u;
  try { u = await api('update'); } catch { return null; }
  if (u.on && u.newer) {
    btn.textContent = t('upd.btn', { v: u.latest });
    btn.hidden = false;
    btn.onclick = () => openUpdateDialog(u);
  }
  return u;
}

function openUpdateDialog(u) {
  $('upd-dlg-title').textContent = t('upd.title', { v: u.latest });
  $('upd-dlg-intro').textContent = t('upd.intro', { cur: u.installed });
  $('upd-dlg-notes').textContent = u.notes || '–';
  const link = $('upd-dlg-link');
  link.hidden = !u.url;
  link.href = u.url || '#';
  $('upd-dlg').showModal();
}

function showUpdateCard(u) {
  if (!u) return;
  $('upd-on').checked = u.on;
  $('upd-on').disabled = u.locked;
  $('upd-check').disabled = !u.on;
  let state;
  if (u.locked) state = t('upd.f.locked');
  else if (!u.on) state = t('upd.state.off', { cur: u.installed });
  else if (u.newer) state = t('upd.state.new', { v: u.latest, cur: u.installed });
  else if (u.error) state = t('upd.state.err', { d: updDate(u.checked) });
  else if (u.checked) state = t('upd.state.ok', { cur: u.installed, d: updDate(u.checked) });
  else state = t('upd.state.never', { cur: u.installed });
  $('upd-state').textContent = state;
}

function bindUpdate() {
  $('upd-dlg-close').addEventListener('click', () => $('upd-dlg').close());
  $('upd-on').addEventListener('change', async () => {
    try {
      showUpdateCard(await api('update', { method: 'PUT', body: JSON.stringify({ on: $('upd-on').checked }) }));
      setMsg($('upd-msg'), t('sec.saved'), true);
      loadUpdate();
    } catch (e) { setMsg($('upd-msg'), errText(e), false); }
  });
  $('upd-check').addEventListener('click', async () => {
    try {
      showUpdateCard(await api('update/check', { method: 'POST' }));
      setMsg($('upd-msg'), t('upd.checked'), true);
      loadUpdate();
    } catch (e) { setMsg($('upd-msg'), errText(e), false); }
  });
}

function showSystemSettings(c) {
  $('sys-ocr').checked = c.ocr;
  $('sys-lang').value = c.ocr_lang;
  $('sys-pages').value = c.ocr_max_pages;
  $('sys-rescan-min').value = c.rescan_minutes;
  $('sys-workers').value = c.text_workers;
  const days = [...new Set([0, 1, 7, 30, c.check_days])].sort((a, b) => a - b);
  $('sys-check').innerHTML = days.map(n =>
    `<option value="${n}">${esc([0, 1, 7, 30].includes(n) ? t('sys.f.check.' + n) : t('sys.f.check.n', { n }))}</option>`).join('');
  $('sys-check').value = c.check_days;
  $('sys-check-hour').value = c.check_hour;
  $('sys-lang-hint').textContent = c.languages.length ? t('sys.f.langs', { list: c.languages.join(', ') }) : t('sys.f.nolangs');
  $('sys-workers-hint').textContent = t('sys.f.cpus', { n: c.cpus });
  $('sys-defaults').onclick = () => { showSystemSettings({ ...c, ...c.defaults }); $('sys-form').requestSubmit(); };
}

async function saveSystemSettings(ev) {
  ev.preventDefault();
  try {
    showSystemSettings(await api('system/settings', { method: 'PUT', body: JSON.stringify({
      ocr: $('sys-ocr').checked,
      ocr_lang: $('sys-lang').value.trim(),
      ocr_max_pages: Number($('sys-pages').value),
      rescan_minutes: Number($('sys-rescan-min').value),
      text_workers: Number($('sys-workers').value),
      check_days: Number($('sys-check').value),
      check_hour: Number($('sys-check-hour').value),
    }) }));
    setMsg($('sys-msg'), t('sec.saved'), true);
  } catch (e) { setMsg($('sys-msg'), errText(e), false); }
}

async function loadTextErrors() {
  const box = $('sys-errors');
  let items = [];
  try { items = (await api('text-errors')).items; } catch { /* keep empty */ }
  box.hidden = !items.length;
  if (!items.length) return;
  $('sys-err-list').innerHTML = items.map(d =>
    `<li><a href="#" data-id="${esc(d.id)}">${esc(d.title)}</a> <span class="doc-folder">${esc(areaLabel(d.area))} · ${esc(d.folder || t('tree.root'))}</span>` +
    `<div class="sys-err-why">${esc(t('sys.err.' + d.reason))}</div></li>`).join('');
  $('sys-err-list').querySelectorAll('a[data-id]').forEach(a => a.addEventListener('click', async ev => {
    ev.preventDefault();
    location.hash = '#/';
    openPreview(await api('documents/' + a.dataset.id));
  }));
  $('sys-err-retry').hidden = !State.me.is_admin;
}

// --------------------------------------------------------------- storage

let storage = null;

function statusHtml(s, files) {
  if (!s || !s.readable) return `<span class="status-bad">✕ ${esc(t('st.missing'))}</span>`;
  const base = s.writable ? `<span class="status-ok">✓ ${esc(t('st.ok.rw'))}</span>` : `<span class="status-warn">● ${esc(t('st.ok.ro'))}</span>`;
  return files == null ? base : `${base} · ${esc(t('st.files', { n: files }))}`;
}

async function loadStorage() {
  storage = await api('storage');
  $('st-archive').value = $('st-archive').dataset.saved = storage.archive_path;
  $('st-archive-status').innerHTML = statusHtml(storage.archive);
  $('st-reference').value = $('st-reference').dataset.saved = storage.reference_path || '';
  $('st-trash-days').value = storage.trash_days ?? 30;
  $('st-reference-status').innerHTML = storage.reference ? statusHtml(storage.reference) : '';
  $('st-msg').textContent = '';
  $('st-switch-msg').textContent = '';
  renderInboxes(storage.inboxes);
  renderAreaLabels();
}

function renderAreaLabels() {
  const box = $('st-areas');
  box.innerHTML = '';
  for (const area of State.areas.filter(a => a.name)) {
    const label = document.createElement('label');
    label.className = 'fd-form-label';
    label.innerHTML = `<span class="area-dot" style="--dot:${areaColor(area.name)}"></span> ${esc(area.name)}`;
    const input = document.createElement('input');
    input.className = 'fd-input';
    input.dataset.area = area.name;
    input.value = storage.area_labels[area.name] || '';
    input.placeholder = area.label;
    const cell = document.createElement('div');
    cell.className = 'inline';
    cell.appendChild(input);
    if (!area.count) {                      // an empty area may go again
      const del = document.createElement('button');
      del.type = 'button';
      del.className = 'fd-button fd-button--transparent';
      del.textContent = '✕';
      del.title = t('st.area.del');
      del.addEventListener('click', async () => {
        if (!confirm(t('st.area.del.q', { name: area.label || area.name }))) return;
        try {
          await api('areas/' + encodeURIComponent(area.name), { method: 'DELETE' });
          State.areas = await api('areas'); renderChips(); renderAreaLabels();
        } catch (e) { toast(esc(errText(e))); }
      });
      cell.appendChild(del);
    }
    box.append(label, cell);
  }
}

function renderInboxes(inboxes) {
  const box = $('st-inboxes');
  box.innerHTML = '';
  inboxes.forEach((ib, i) => box.appendChild(inboxCard(ib, i)));
}

function inboxCard(ib, i) {
  const el = document.createElement('div');
  el.className = 'inbox';
  el.dataset.id = ib.id || '';
  const areaOpts = [`<option value="">${esc(t('st.area.none'))}</option>`]
    .concat(State.areas.filter(a => a.name).map(a => `<option value="${esc(a.name)}"${a.name === ib.area ? ' selected' : ''}>${esc(areaLabel(a.name))}</option>`));
  el.innerHTML = `
    <div class="inbox-head">
      <input class="fd-input" data-f="name" value="${esc(ib.name || '')}" placeholder="${esc(t('st.name'))}">
      <label class="check"><input type="checkbox" data-f="enabled"${ib.enabled ? ' checked' : ''}> ${esc(t('st.enabled'))}</label>
      <button class="fd-button fd-button--transparent fd-button--negative" type="button" data-act="remove">${esc(t('st.remove'))}</button>
    </div>
    <div class="form-grid">
      <label class="fd-form-label">${esc(t('st.path'))}</label>
      <div>
        <div class="inline">
          <input class="fd-input" data-f="path" id="st-inbox-${i}" value="${esc(ib.path || '')}">
          <button class="fd-button" type="button" data-pick="st-inbox-${i}">${esc(t('st.browse'))}</button>
        </div>
        <div class="field-hint">${ib.status ? statusHtml(ib.status, ib.files) : ''}</div>
      </div>
      <label class="fd-form-label">${esc(t('st.area'))}</label>
      <select class="fd-input" data-f="area">${areaOpts.join('')}</select>
      <label class="fd-form-label">${esc(t('st.after'))}</label>
      <select class="fd-input" data-f="after_import">
        <option value="move"${!['keep', 'delete'].includes(ib.after_import) ? ' selected' : ''}>${esc(t('st.after.move'))}</option>
        <option value="delete"${ib.after_import === 'delete' ? ' selected' : ''}>${esc(t('st.after.delete'))}</option>
        <option value="keep"${ib.after_import === 'keep' ? ' selected' : ''}>${esc(t('st.after.keep'))}</option>
      </select>
      <label class="fd-form-label" data-del>${esc(t('st.after.days'))}</label>
      <div data-del>
        <div class="inline"><input class="fd-input st-trash-days" data-f="delete_days" type="number" min="0" max="3650" step="1" value="${Number(ib.delete_days) || 0}"> <span>${esc(t('st.trash.unit'))}</span></div>
        <div class="field-hint">${esc(t('st.after.days.hint'))}</div>
      </div>
    </div>
    <div class="picker" data-for="st-inbox-${i}" hidden></div>`;
  el.querySelector('[data-act="remove"]').addEventListener('click', () => {
    const form = el.closest('form');
    el.remove();
    form?.requestSubmit();
  });
  const after = el.querySelector('[data-f="after_import"]');
  const showDays = () => el.querySelectorAll('[data-del]').forEach(x => { x.hidden = after.value !== 'delete'; });
  after.addEventListener('change', showDays);
  showDays();
  return el;
}

function collectInboxes() {
  return [...$('st-inboxes').querySelectorAll('.inbox')].map(el => {
    const v = f => el.querySelector(`[data-f="${f}"]`);
    return {
      id: el.dataset.id || null,
      name: v('name').value.trim(),
      path: v('path').value.trim(),
      area: v('area').value,
      enabled: v('enabled').checked,
      after_import: v('after_import').value,
      delete_days: Math.max(0, parseInt(v('delete_days').value, 10) || 0),
    };
  }).filter(i => i.path);
}

async function saveStorage(ev) {
  ev.preventDefault();
  try {
    storage = await api('storage', { method: 'PUT', body: JSON.stringify({
      archive_path: $('st-archive').value.trim(),
      reference_path: $('st-reference').value.trim(),
      inboxes: collectInboxes(),
      area_labels: Object.fromEntries([...$('st-areas').querySelectorAll('input')].map(i => [i.dataset.area, i.value.trim()])),
      trash_days: Math.max(0, parseInt($('st-trash-days').value || '0', 10)),
    }) });
    State.areas = await api('areas');
    renderChips();
    renderTree();
    renderList();
    $('st-archive-status').innerHTML = statusHtml(storage.archive);
    $('st-reference-status').innerHTML = storage.reference ? statusHtml(storage.reference) : '';
    renderInboxes(storage.inboxes);
    setMsg($('st-msg'), t('st.saved'), true);
    loadStatus();
  } catch (e) {
    setMsg($('st-msg'), errText(e), false);
  }
}

async function switchArchive() {
  const target = $('st-switch').value.trim();
  if (!target) { $('st-switch').focus(); return; }
  if (!confirm(t('st.switch.q', { new: target, old: storage.archive_path }))) return;
  try {
    const r = await api('storage/switch', { method: 'POST', body: JSON.stringify({ archive_path: target }) });
    setMsg($('st-switch-msg'), t('st.switch.ok', { rules: r.rules_remapped, folders: r.folders_added }), true);
    Rules.tree = null;
    await loadStorage();
    setMsg($('st-switch-msg'), t('st.switch.ok', { rules: r.rules_remapped, folders: r.folders_added }), true);
    State.areas = await api('areas');
    renderChips();
    await Promise.all([loadTree(), loadDocs(), loadStatus()]);
  } catch (e) {
    setMsg($('st-switch-msg'), errText(e), false);
  }
}

// inline folder picker: lists the container's mounted folders, then their subfolders
async function showPicker(inputId) {
  const picker = document.querySelector(`.picker[data-for="${inputId}"]`);
  if (!picker.hidden) { picker.hidden = true; return; }
  picker.hidden = false;
  const input = $(inputId);
  const render = async path => {
    let html;
    if (!path) {
      const roots = await api('fs/roots');
      html = `<div class="picker-bar"><span class="picker-path">${esc(t('st.roots'))}</span></div><div class="picker-list">` +
        roots.map(r => `<button type="button" class="picker-item" data-go="${esc(r.path)}">📁 ${esc(r.path)}</button>`).join('') + '</div>';
    } else {
      let d;
      try { d = await api('fs/list?path=' + encodeURIComponent(path)); } catch { return render(''); }
      html = `<div class="picker-bar"><span class="picker-path" title="${esc(d.path)}">${esc(d.path)}</span>` +
        `<button type="button" class="fd-button fd-button--emphasized" data-choose="${esc(d.path)}">${esc(t('st.choose'))}</button></div>` +
        `<div class="picker-list"><button type="button" class="picker-item" data-go="${esc(d.parent || '')}">↑ ${esc(t('st.up'))}</button>` +
        (d.dirs.length ? d.dirs.map(n => `<button type="button" class="picker-item" data-go="${esc(d.path.replace(/\/$/, '') + '/' + n)}">📁 ${esc(n)}</button>`).join('')
          : `<div class="picker-empty">${esc(t('st.nodirs'))}</div>`) + '</div>';
    }
    picker.innerHTML = html;
    picker.querySelectorAll('[data-go]').forEach(b => b.addEventListener('click', () => render(b.dataset.go)));
    picker.querySelector('[data-choose]')?.addEventListener('click', ev => {
      input.value = ev.currentTarget.dataset.choose;
      picker.hidden = true;
      input.dispatchEvent(new Event('change', { bubbles: true }));
    });
  };
  render(input.value.trim());
}

// ----------------------------------------------------------------- rules

const Rules = { tree: null, overview: null, open: new Set(store.get('rulesOpen', [])), folder: null, editing: null,
  view: store.get('rulesView', 'senders'),   // 'senders' (for everyone) | 'folders' (experts)
  senders: null, sendersShown: 40,
  // last suggestions per folder (AI ones cost money, so they are kept until the page is reloaded)
  suggestions: {} };

async function openRules(folder) {
  if (folder) Rules.view = 'folders';
  setRulesView(Rules.view);
  if (Rules.view === 'senders') { Rules.folder = null; await loadSenders(); return; }
  if (!Rules.tree) {
    [Rules.tree, Rules.overview] = await Promise.all([api('tree?template=true'), api('rules')]);
  }
  Rules.folder = folder;
  pollGeneration();
  folder.split('/').reduce((acc, part) => { const p = acc ? acc + '/' + part : part; if (part) Rules.open.add(p); return p; }, '');
  const folders = Object.values(Rules.overview.folders).filter(f => f.rules > 0).length;
  $('rules-summary').textContent = t('rules.summary', { n: Rules.overview.rule_count, f: folders });
  renderRulesTree();
  $('rules-empty').hidden = !!folder;
  $('rules-folder').hidden = !folder;
  if (folder) await loadRuleFolder(folder);
}

function setRulesView(view) {
  Rules.view = view;
  store.set('rulesView', view);
  const senders = view === 'senders';
  $('rv-senders').setAttribute('aria-selected', senders);
  $('rv-folders').setAttribute('aria-selected', !senders);
  $('snd-side').hidden = !senders;
  $('rules-expert-side').hidden = senders;
  $('rules-senders').hidden = !senders;
  if (senders) { $('rules-empty').hidden = true; $('rules-folder').hidden = true; }
}

let genTimer = null;
async function pollGeneration() {
  clearTimeout(genTimer);
  const g = await api('rules/generate');
  const btn = $('rules-generate');
  if (g.running) {
    btn.disabled = true;
    $('rules-gen-status').textContent = t('rules.gen.run', g);
    genTimer = setTimeout(async () => { await pollGeneration(); }, 3000);
    return;
  }
  btn.disabled = false;
  if (g.finished) {
    $('rules-gen-status').textContent = t('rules.gen.done', { rules: g.rules, fwr: g.folders_with_rules, covered: g.covered });
    await refreshRulesOverview();
    if (Rules.folder) loadRuleFolder(Rules.folder, true);
  }
}

async function refreshRulesOverview() {
  Rules.overview = await api('rules');
  const folders = Object.values(Rules.overview.folders).filter(f => f.rules > 0).length;
  $('rules-summary').textContent = t('rules.summary', { n: Rules.overview.rule_count, f: folders });
  renderRulesTree();
}

function renderRulesTree() {
  const box = $('rules-tree');
  box.innerHTML = '';
  const add = (node, depth) => {
    const hasKids = node.children.length > 0;
    const isOpen = Rules.open.has(node.path);
    const info = Rules.overview.folders[node.path];
    const row = document.createElement('div');
    row.className = 'tree-row' + (node.path === Rules.folder ? ' is-selected' : '');
    row.style.setProperty('--depth', depth);
    row.innerHTML = `<span class="tree-caret${isOpen ? ' is-open' : ''}">${hasKids ? '\u203A' : ''}</span>` +
      `<span class="tree-name">${esc(node.name)}</span>` +
      `<span class="tree-dots">${node.areas.map(a => `<span class="area-dot" style="--dot:${areaColor(a)}" title="${esc(areaLabel(a))}"></span>`).join('')}</span>` +
      (info && info.rules ? `<span class="rule-badge">${info.rules}</span>` : '') +
      `<span class="tree-count">${(Rules.overview.docs && Rules.overview.docs[node.path]) ?? node.own}</span>`;
    row.querySelector('.tree-caret').addEventListener('click', ev => {
      ev.stopPropagation();
      if (!hasKids) return;
      if (Rules.open.has(node.path)) Rules.open.delete(node.path); else Rules.open.add(node.path);
      store.set('rulesOpen', [...Rules.open]);
      renderRulesTree();
    });
    row.addEventListener('click', () => { location.hash = '#/regeln/' + encodeURIComponent(node.path); });
    box.appendChild(row);
    if (hasKids && isOpen) node.children.forEach(c => add(c, depth + 1));
  };
  Rules.tree.children.forEach(c => add(c, 0));
}

function condChips(conds) {
  return conds.map(c => `<span class="cond">${esc(t('cond.' + c.type))} <b>${esc(c.value)}</b></span>`)
    .join(`<span class="cond-and">${esc(t('rules.and'))}</span>`);
}

function statsHtml(s) {
  const out = s.outside ? `<span class="status-warn">${esc(t('rules.out', { n: s.outside }))}</span>`
    : `<span class="status-ok">${esc(t('rules.out0'))}</span>`;
  return `${esc(t('rules.stats', { inside: s.inside, total: s.inside_total }))} · ${out}`;
}

function docList(label, docs) {
  if (!docs || !docs.length) return '';
  return `<div class="field-hint">${esc(label)}</div><ul class="outliers">` + docs.map(d =>
    `<li><a href="api/${d.origin === 'reference' ? 'reference' : 'documents'}/${esc(d.id)}/file" target="_blank" rel="noopener">${esc(d.title)}</a> – ` +
    (d.origin === 'reference' ? `<span class="src-tag">${esc(t('rules.ref'))}</span> ` : '') +
    `${esc(areaLabel(d.area))} · ${esc(d.folder || t('tree.root'))}${d.date ? ' · ' + esc(formatDate(d.date)) : ''}</li>`).join('') + '</ul>';
}

async function loadRuleFolder(folder, keepSuggestions = false) {
  const view = await api('rules/folder?path=' + encodeURIComponent(folder));
  $('rf-title').textContent = folder.split('/').pop();
  $('rf-path').textContent = folder + ' · ' + t('rules.docs', { n: view.doc_count });
  $('rf-desc').value = view.description;
  $('rf-desc-msg').textContent = '';
  $('rf-editor').hidden = true;
  const empty = view.doc_count === 0;
  $('rf-suggest').disabled = empty;
  $('rf-ai').disabled = empty;
  if (empty) {
    $('rf-sugg-meta').textContent = '';
    $('rf-suggestions').innerHTML = `<p class="set-hint">${esc(t('rules.nodocs'))}</p>`;
  } else if (!keepSuggestions) {
    const cached = Rules.suggestions[folder];
    $('rf-sugg-meta').textContent = cached ? cached.meta : '';
    if (cached) renderSuggestions(cached.list, cached.empty); else $('rf-suggestions').innerHTML = '';
  }
  const box = $('rf-rules');
  box.innerHTML = view.rules.length ? '' : `<p class="set-hint">${esc(t('rules.none'))}</p>`;
  for (const r of view.rules) {
    const el = document.createElement('div');
    el.className = 'rule' + (r.enabled ? '' : ' is-off');
    el.innerHTML = `<div class="rule-main"><div class="rule-plain">${lamp(r.stats.grade)} ${esc(r.plain || '')}` +
      ` <span class="src-tag">${esc(t('src.' + r.source))}</span></div>` +
      `<div class="rule-conds rule-conds--small">${condChips(r.conditions)}</div>` +
      `<div class="rule-stats">${statsHtml(r.stats)}</div>` + thumbs(r.stats.examples) +
      docList(t('rules.outliers'), r.stats.outside_docs) + `</div>` +
      `<div class="rule-actions"><label class="check"><input type="checkbox"${r.enabled ? ' checked' : ''}> ${esc(t('rules.active'))}</label>` +
      `<button class="fd-button fd-button--transparent" data-act="edit">${esc(t('btn.edit'))}</button>` +
      `<button class="fd-button fd-button--transparent fd-button--negative" data-act="del">${esc(t('btn.delete'))}</button></div>`;
    el.querySelector('input').addEventListener('change', async ev => {
      await api('rules/' + r.id, { method: 'PATCH', body: JSON.stringify({ enabled: ev.target.checked }) });
      el.classList.toggle('is-off', !ev.target.checked);
    });
    el.querySelector('[data-act="edit"]').addEventListener('click', () => openRuleEditor(r.conditions, r.id));
    el.querySelector('[data-act="del"]').addEventListener('click', async () => {
      if (!confirm(t('rules.delete.q'))) return;
      await api('rules/' + r.id, { method: 'DELETE' });
      await refreshRulesOverview();
      loadRuleFolder(folder, true);
    });
    box.appendChild(el);
  }
}

function condRow(c = { type: 'contains', value: '' }) {
  const row = document.createElement('div');
  row.className = 're-cond';
  row.innerHTML = `<select class="fd-input">${['contains', 'id', 'regex'].map(tp =>
      `<option value="${tp}"${tp === c.type ? ' selected' : ''}>${esc(t('cond.' + tp))}</option>`).join('')}</select>` +
    `<input class="fd-input" value="${esc(c.value)}" autocomplete="off">` +
    `<button class="fd-button fd-button--transparent" type="button" aria-label="Entfernen">&#10005;</button>`;
  row.querySelector('button').addEventListener('click', () => row.remove());
  return row;
}

function openRuleEditor(conds, ruleId = null) {
  Rules.editing = ruleId;
  $('rf-editor').hidden = false;
  $('re-conds').innerHTML = '';
  (conds && conds.length ? conds : [{ type: 'contains', value: '' }]).forEach(c => $('re-conds').appendChild(condRow(c)));
  $('re-stats').innerHTML = '';
  $('re-msg').textContent = '';
  $('re-conds').querySelector('input').focus();
  $('rf-editor').scrollIntoView({ block: 'nearest' });
}

function editorConds() {
  return [...$('re-conds').querySelectorAll('.re-cond')].map(r => ({
    type: r.querySelector('select').value, value: r.querySelector('input').value.trim(),
  })).filter(c => c.value);
}

async function testRule() {
  try {
    const s = await api('rules/evaluate', { method: 'POST', body: JSON.stringify({ folder: Rules.folder, conditions: editorConds() }) });
    $('re-msg').textContent = '';
    $('re-stats').innerHTML = statsHtml(s) + docList(t('rules.outliers'), s.outside_docs) + docList(t('rules.missed'), s.missed_docs.slice(0, 8));
  } catch (e) {
    setMsg($('re-msg'), errText(e), false);
  }
}

async function saveRule(conditions = editorConds(), source = 'manual') {
  try {
    if (Rules.editing) {
      await api('rules/' + Rules.editing, { method: 'PATCH', body: JSON.stringify({ conditions }) });
    } else {
      await api('rules', { method: 'POST', body: JSON.stringify({ folder: Rules.folder, conditions, source }) });
    }
    Rules.editing = null;
    await refreshRulesOverview();
    await loadRuleFolder(Rules.folder, true);
  } catch (e) {
    setMsg($('re-msg'), errText(e), false);
    $('rf-editor').hidden = false;
  }
}

async function loadSuggestions() {
  const box = $('rf-suggestions');
  $('rf-sugg-meta').textContent = '';
  box.innerHTML = `<p class="set-hint">${esc(t('rules.suggest.busy'))}</p>`;
  const folder = Rules.folder;
  const list = await api('rules/suggest?path=' + encodeURIComponent(folder));
  if (folder !== Rules.folder) return;
  Rules.suggestions[folder] = { list, empty: t('rules.suggest.none'), meta: '' };
  renderSuggestions(list, t('rules.suggest.none'));
}

async function loadAISuggestions() {
  const box = $('rf-suggestions');
  $('rf-sugg-meta').textContent = '';
  box.innerHTML = `<p class="set-hint">${esc(t('rules.ai.busy'))}</p>`;
  $('rf-ai').disabled = true;
  const folder = Rules.folder;
  try {
    const res = await api('rules/ai-suggest?path=' + encodeURIComponent(folder), { method: 'POST' });
    if (folder !== Rules.folder) return;
    const meta = t('rules.ai.meta', { model: res.model, samples: res.samples, seconds: res.seconds, cost: res.cost.toFixed(3) });
    $('rf-sugg-meta').textContent = meta;
    Rules.suggestions[folder] = { list: res.suggestions, empty: t('rules.ai.none'), meta };
    renderSuggestions(res.suggestions, t('rules.ai.none'));
  } catch (e) {
    box.innerHTML = `<p class="form-msg is-error">${esc(errText(e))}</p>`;
  } finally {
    $('rf-ai').disabled = false;
  }
}

function renderSuggestions(list, emptyText) {
  const box = $('rf-suggestions');
  box.innerHTML = list.length ? '' : `<p class="set-hint">${esc(emptyText)}</p>`;
  for (const s of list) {
    const el = document.createElement('div');
    el.className = 'rule';
    el.innerHTML = `<div class="rule-main"><div class="rule-conds">${condChips(s.conditions)}</div>` +
      (s.reason ? `<div class="field-hint">KI: ${esc(s.reason)}</div>` : '') +
      `<div class="rule-stats">${statsHtml(s)}</div>${docList(t('rules.outliers'), s.outside_docs)}</div>` +
      `<div class="rule-actions"><button class="fd-button" data-act="adapt">${esc(t('rules.adapt'))}</button>` +
      `<button class="fd-button fd-button--emphasized" data-act="take">${esc(t('rules.take'))}</button></div>`;
    el.querySelector('[data-act="take"]').addEventListener('click', async () => {
      Rules.editing = null;
      await saveRule(s.conditions, s.kind === 'ai' ? 'ai' : 'suggestion');
      el.remove();
      const cached = Rules.suggestions[Rules.folder];
      if (cached) cached.list = cached.list.filter(x => x !== s);
    });
    el.querySelector('[data-act="adapt"]').addEventListener('click', () => openRuleEditor(s.conditions));
    box.appendChild(el);
  }
}

// ---------------------------------------------------------------- import

const Imp = { data: null };

async function loadImport() {
  const [data, tree, folders] = await Promise.all([api('import/plan'), api('import/tree'), api('folders')]);
  Imp.data = data;
  const s = data.summary;
  const kpi = (v, k) => `<div class="kpi"><b>${esc(v)}</b><span>${esc(t(k))}</span></div>`;
  $('imp-summary').innerHTML = kpi(s.documents, 'imp.k.docs') + kpi(s.folders_before, 'imp.k.before') +
    kpi(s.folders_after, 'imp.k.after') + kpi(s.moves, 'imp.k.moves') + kpi(s.no_area, 'imp.k.noarea') + kpi(s.open, 'imp.k.open');
  const targets = [...new Set(data.rows.map(r => r.target_folder).concat(folders.folders.map(f => f.path)).filter(Boolean))].sort();
  $('imp-targets').innerHTML = targets.map(f => `<option value="${esc(f)}">`).join('');
  renderImportRows();
  const box = $('imp-tree');
  box.innerHTML = '';
  const add = (node, depth) => {
    const row = document.createElement('div');
    row.className = 'tree-row';
    row.style.setProperty('--depth', depth);
    row.innerHTML = `<span class="tree-caret"></span><span class="tree-name">${esc(node.name)}</span><span class="tree-count">${node.count}</span>`;
    box.appendChild(row);
    node.children.forEach(c => add(c, depth + 1));
  };
  tree.children.forEach(c => add(c, 0));
}

function renderImportRows() {
  const filter = $('imp-filter').value;
  const q = fold($('imp-search').value);
  const box = $('imp-rows');
  box.innerHTML = '';
  const rows = Imp.data.rows.filter(r => {
    if (filter === 'todo' && !(r.moves || r.hints.length || r.reasons.length || !r.target_area)) return false;
    if (filter === 'open' && r.confirmed) return false;
    if (q && !fold(r.folder + ' ' + r.target_folder + ' ' + areaLabel(r.area)).includes(q)) return false;
    return true;
  });
  if (!rows.length) { box.innerHTML = `<p class="set-hint">${esc(t('imp.empty'))}</p>`; return; }
  for (const r of rows.slice(0, 400)) box.appendChild(importRow(r));
}

function fold(s) { return (s || '').normalize('NFC').toLowerCase(); }

function importRow(r) {
  const el = document.createElement('div');
  el.className = 'imp-row ' + (r.confirmed ? 'is-ok' : (r.hints.length || !r.target_area ? 'is-todo' : ''));
  const tags = r.reasons.map(x => `<span class="tag info">${esc(t('imp.r.' + x))}</span>`)
    .concat(r.hints.map(h => `<span class="tag warn">${esc(t('imp.h.' + h, { list: (r.same_name || []).join(', ') }))}</span>`));
  if (r.confirmed) tags.push(`<span class="tag">✓ ${esc(t('imp.ok'))}</span>`);
  const areaOpts = [`<option value="">–</option>`].concat(State.areas.filter(a => a.name).map(a =>
    `<option value="${esc(a.name)}"${a.name === r.target_area ? ' selected' : ''}>${esc(a.label || a.name)}</option>`));
  const parent = r.folder.includes('/') ? r.folder.split('/').slice(0, -1).join('/') : null;
  el.innerHTML = `<div class="imp-head"><span class="area-dot" style="--dot:${areaColor(r.area)}"></span>` +
    `<span class="imp-src">${esc(areaLabel(r.area))} / ${esc(r.folder || '–')}</span>` +
    `<span class="imp-count">${esc(t('imp.docs', { n: r.count }))}</span></div>` +
    (tags.length ? `<div class="imp-tags">${tags.join('')}</div>` : '') +
    `<div class="imp-target">→ <select class="fd-input">${areaOpts.join('')}</select>` +
    `<input class="fd-input" data-picker="imp-targets" autocomplete="off" value="${esc(r.target_folder)}">` +
    (r.hints.includes('single') && parent ? `<button class="fd-button fd-button--transparent" data-act="parent">${esc(t('imp.toparent'))}</button>` : '') +
    (r.manual ? `<button class="fd-button fd-button--transparent" data-act="reset">${esc(t('imp.reset'))}</button>` : '') +
    `<button class="fd-button${r.confirmed ? '' : ' fd-button--emphasized'}" data-act="ok">${esc(t('imp.confirm'))}</button></div>`;
  const save = async (folder) => {
    if (folder !== undefined) el.querySelector('input').value = folder;
    await api('import/plan/row', { method: 'PUT', body: JSON.stringify({
      area: r.area, folder: r.folder, target_area: el.querySelector('select').value,
      target_folder: el.querySelector('input').value, confirmed: true }) });
    loadImport();
  };
  el.querySelector('[data-act="ok"]').addEventListener('click', () => save());
  el.querySelector('input').addEventListener('keydown', ev => { if (ev.key === 'Enter') save(); });
  el.querySelector('[data-act="parent"]')?.addEventListener('click', () => save(parent));
  el.querySelector('[data-act="reset"]')?.addEventListener('click', async () => {
    await api('import/plan/row?area=' + encodeURIComponent(r.area) + '&folder=' + encodeURIComponent(r.folder), { method: 'DELETE' });
    loadImport();
  });
  return el;
}

// ----------------------------------------------------------------- inbox

const Inb = { data: null, key: null, shown: null, dirty: false, timer: null };

// ---------------------------------------------------------------- start page
// The coloured head (date, what waits, one search field, a few numbers), the post in the inbox with
// the place Ordnung! suggests for it, the newest documents and one tile per area.

const Start = { token: 0, inbox: null };

async function loadStart() {
  const token = ++Start.token;
  document.title = 'Ordnung!';
  paintHero();
  paintStartAreas();
  let recent, inbox = null;
  try {
    [recent, inbox] = await Promise.all([
      api('documents?recursive=true&limit=6&sort=date&desc=true&' + areaParam()),
      writesAny() ? api('inbox?status=new').catch(() => null) : null,
    ]);
  } catch { return; }
  if (token !== Start.token) return;
  Start.inbox = inbox;
  paintHero();
  const list = $('start-recent');
  list.innerHTML = '';
  recent.items.forEach(doc => list.appendChild(startCard(doc)));
  $('start-norecent').hidden = recent.items.length > 0;
  const items = inbox ? inbox.items : [];
  $('start-inboxsec').hidden = !items.length;
  $('start-inboxall').textContent = t('sh.inbox.all', { n: items.length });
  const box = $('start-inbox');
  box.innerHTML = '';
  for (const it of items.slice(0, 5)) {
    const s = it.suggestion || {};
    const row = document.createElement('a');
    row.className = 'lk-row';
    row.href = '#/eingang';
    const where = !it.text ? t('ib.reading') : s.folder ? t('sh.sugg', { place: s.folder.replaceAll('/', ' › ') }) : t('ib.nosugg');
    row.innerHTML = `<span class="lk-row__kind">${esc(it.ext || '')}</span>` +
      `<span class="lk-row__m"><span class="lk-row__t">${esc(it.name)}</span><span class="lk-row__s">${esc(where)}</span></span>` +
      `<span class="lk-row__go">${esc(t('sh.look'))}</span>`;
    row.addEventListener('click', () => { Inb.key = it.key; });
    box.appendChild(row);
  }
}

function paintHero() {
  const now = new Date();
  $('sh-date').textContent = now.toLocaleDateString(LANG, { weekday: 'long', day: 'numeric', month: 'long' });
  const s = State.status;
  const waiting = s && s.inbox ? s.inbox.new : 0;
  const name = State.me ? String(State.me.display_name || State.me.name || '').trim().split(/\s+/)[0] : '';
  const h = now.getHours();
  let title, claim;
  if (writesAny() && waiting) {
    title = t(waiting === 1 ? 'sh.wait1' : 'sh.wait', { n: waiting });
    const placed = Start.inbox ? Start.inbox.items.filter(i => i.suggestion && i.suggestion.folder).length : 0;
    claim = placed ? t(placed === waiting ? 'sh.placed.all' : 'sh.placed', { n: placed }) : t('sh.claim.look');
  } else if (writesAny() && s && s.inbox) {
    title = t('sh.done');
    claim = t('sh.claim');
  } else {
    title = name ? t(h < 11 ? 'sh.morning' : h < 18 ? 'sh.day' : 'sh.evening', { name }) : t('sh.hello');
    claim = t('sh.claim');
  }
  $('sh-title').textContent = title;
  $('sh-claim').textContent = claim;
  const fmt = n => Number(n).toLocaleString(LANG);
  const stats = [];
  if (s && s.total != null) stats.push(`<a class="lk-stat" href="#/"><b>${fmt(s.total)}</b>${esc(t('sh.docs'))}</a>`);
  if (writesAny() && waiting) stats.push(`<a class="lk-stat" href="#/eingang"><b>${fmt(waiting)}</b>${esc(t('sh.inbox'))}</a>`);
  if (s && s.duplikate) stats.push(`<a class="lk-stat" href="#/duplikate"><b>${fmt(s.duplikate)}</b>${esc(t('sh.dupes'))}</a>`);
  $('sh-stats').innerHTML = stats.join('');
}

function startCard(doc) {
  const card = document.createElement('div');
  card.className = 'start-card';
  card.style.setProperty('--stripe', areaColor(doc.area));
  const place = [areaLabel(doc.area), ...(doc.folder ? doc.folder.split('/') : [])].join(' › ');
  card.innerHTML =
    `<a class="start-card__link" href="#/">` +
      `<span class="start-card__title">${esc(doc.title)}</span>` +
      `<span class="start-card__sub"><span class="area-dot" style="--dot:${areaColor(doc.area)}"></span>${esc(place)}</span>` +
      (doc.date ? `<span class="start-card__when">${esc(formatDate(doc.date))}</span>` : '') +
    `</a>`;
  card.querySelector('a').addEventListener('click', ev => { ev.preventDefault(); location.hash = '#/'; openPreview(doc); });
  return card;
}

// one tile per area: a click shows the archive of just that area
function paintStartAreas() {
  const box = $('start-areas');
  box.innerHTML = '';
  $('start-areasec').hidden = State.areas.length < 2;
  for (const area of State.areas) {
    const tile = document.createElement('button');
    tile.type = 'button';
    tile.className = 'lk-tile';
    tile.style.setProperty('--tile', areaColor(area.name));
    const label = areaLabel(area.name);
    tile.innerHTML = `<span class="lk-tile__dot">${esc(label.slice(0, 1).toUpperCase())}</span>` +
      `<span><b>${esc(label)}</b>` + (area.count != null ? `<small>${esc(t('sh.area.n', { n: Number(area.count).toLocaleString(LANG) }))}</small>` : '') + `</span>`;
    tile.addEventListener('click', () => {
      State.active = new Set([area.name]);
      store.set('areas', [...State.active]);
      renderChips();
      loadTree();
      location.hash = '#/';
      selectFolder('');
    });
    box.appendChild(tile);
  }
}

function heroSearch(ev) {
  ev.preventDefault();
  const q = $('sh-q').value.trim();
  if (!q) return;
  $('sh-q').value = '';
  location.hash = '#/';
  $('search').value = q;
  State.query = q;
  loadDocs();
}

const srcTags = src => (src || '').split('+').filter(Boolean)
  .map(x => `<span class="tag ${x === 'rule' ? 'info' : ''}">${esc(t('ib.src.' + x))}</span>`).join('');

async function openInbox() {
  Inb.shown = null;
  await loadInbox();
}

async function loadInbox() {
  clearTimeout(Inb.timer);
  const status = $('ib-status').value;
  let data;
  try { data = await api('inbox?status=' + status); } catch (e) { $('ib-empty-text').textContent = errText(e); return; }
  Inb.data = data;
  const c = data.counts;
  $('ib-summary').textContent = t('ib.summary', c);
  $('ib-badge').hidden = !c.new;
  $('ib-badge').textContent = c.new;
  // uploading always works, so a missing inbox folder is no longer worth a warning
  const warn = !data.archive_writable ? t('ib.ro') : '';
  $('ib-warn').hidden = !warn;
  $('ib-warn').textContent = warn;
  $('ib-folders').innerHTML = data.folders.map(f => `<option value="${esc(f)}">`).join('');
  $('ib-bulk').hidden = status !== 'new' || !data.archive_writable || !State.me.is_admin;
  if (Inb.key && !data.items.some(i => i.key === Inb.key)) Inb.key = null;
  if (!Inb.key && data.items.length && window.innerWidth > 900) Inb.key = data.items[0].key;
  renderInboxList();
  const item = data.items.find(i => i.key === Inb.key);
  // refresh the form only when it shows another item or still waits for its text
  if (!item || Inb.shown !== item.key || (!Inb.dirty && Inb.shownReading && item.text)) showItem(item);
  if ($('inboxpage').hidden) return;
  Inb.timer = setTimeout(loadInbox, c.reading ? 5000 : 30000);
}

function renderInboxList() {
  const box = $('ib-list');
  box.innerHTML = '';
  for (const it of Inb.data.items) {
    const s = it.suggestion;
    const row = document.createElement('div');
    row.className = 'ib-row' + (it.key === Inb.key ? ' is-selected' : '');
    let sub;
    if (it.status === 'filed') sub = `<span class="mono">${esc(it.filed_path)}</span>`;
    else if (!it.text) sub = `<span class="ib-muted">${esc(t('ib.reading'))}</span>`;
    else if (s && s.folder) sub = `<span class="mono">${esc(s.folder)}</span> ${srcTags(s.source)}`;
    else sub = `<span class="ib-muted">${esc(t('ib.nosugg'))}</span>`;
    const flags = [];
    if (s && s.duplicate) flags.push(`<span class="tag warn">${esc(t('ib.dup'))}</span>`);
    else if (s && s.similar) flags.push(`<span class="tag warn">${esc(t('ib.similar'))}</span>`);
    if (s && s.conflict) flags.push(`<span class="tag warn">?</span>`);
    row.innerHTML = `<div class="ib-row-name">${esc(it.name)}</div><div class="ib-row-sub">${sub} ${flags.join('')}</div>`;
    row.addEventListener('click', () => { Inb.key = it.key; renderInboxList(); showItem(it); });
    box.appendChild(row);
  }
  const status = $('ib-status').value;
  $('ib-empty').hidden = !!Inb.key;
  $('ib-empty-text').textContent = Inb.data.items.length ? t('ib.pick') : (status === 'new' ? t('ib.empty') : t('imp.empty'));
}

function showItem(it) {
  Inb.shown = it ? it.key : null;
  Inb.shownReading = it ? !it.text : false;
  Inb.dirty = false;
  $('ib-detail').hidden = !it;
  $('ib-empty').hidden = !!it;
  $('ib-msg').textContent = '';
  if (!it) { $('ib-preview').innerHTML = ''; inboxStampShow(null); return; }
  const s = it.suggestion || {};
  $('ib-name').textContent = it.name;
  $('ib-rel').textContent = `${it.inbox_name} / ${it.rel}` + (it.text ? ' · ' + (it.text.chars
    ? t('ib.text', { pages: it.text.pages, method: it.text.method }) : t('ib.text.none')) : '');

  // why this suggestion
  const why = [];
  if (!it.text) why.push(t('ib.reading'));
  else if (!s.folder) why.push(t('ib.why.none'));
  if (s.conflict) why.push(`<span class="status-warn">${esc(t('ib.conflict'))}</span>`);
  $('ib-why').innerHTML = why.map(w => `<p class="set-hint">${w.startsWith('<') ? w : esc(w)}</p>`).join('');
  const cands = $('ib-cands');
  cands.innerHTML = '';
  for (const c of s.candidates || []) {
    const el = document.createElement('button');
    el.type = 'button';
    el.className = 'ib-cand' + (c.folder === s.folder ? ' is-active' : '');
    const detail = c.rules && c.rules.length ? condChips(c.rules[0].conditions)
      : (c.reason ? esc(c.reason) : (c.source === 'folder' ? esc(t('ib.why.folder', { folder: it.rel.split('/').slice(0, -1).join('/') })) : ''));
    el.innerHTML = `<div class="ib-cand-head"><span class="mono">${esc(c.folder)}</span> ${srcTags(c.source)}</div>` +
      (detail ? `<div class="ib-cand-why">${detail}</div>` : '');
    el.addEventListener('click', () => {
      $('ib-folder').value = c.folder;
      cands.querySelectorAll('.ib-cand').forEach(b => b.classList.toggle('is-active', b === el));
      Inb.dirty = true;
      updateFilename();
    });
    cands.appendChild(el);
  }
  const dup = $('ib-dup');
  dup.hidden = !s.duplicate && !s.similar;
  if (!s.duplicate && s.similar) {
    // another scan of the same page (same numbers): show it, filing stays possible
    const href = `api/documents/${s.similar.sha256}/file`;
    dup.innerHTML = `${esc(t('ib.similar.long', { n: Math.round(s.similar.score * 100) }))}<br>` +
      `<a class="ib-dup-path mono" href="${href}" target="_blank" rel="noopener" title="${esc(t('ib.dup.open'))}">${esc(s.similar.path)}</a>` +
      (it.status === 'new' ? `<span class="ib-dup-actions"><button type="button" class="fd-button fd-button--transparent" id="ib-dup-dismiss">${esc(t('ib.dismiss'))}</button></span>` : '');
    $('ib-dup-dismiss')?.addEventListener('click', dismissItem);
  }
  if (s.duplicate) {
    // identical checksum: show where the copy lies, open it, or drop the new one right here
    const href = `api/documents/${s.duplicate.sha256}/file`;
    dup.innerHTML = `${esc(t('ib.dup.long'))}<br><a class="ib-dup-path mono" href="${href}" target="_blank" rel="noopener" title="${esc(t('ib.dup.open'))}">${esc(s.duplicate.path)}</a>` +
      `<span class="ib-dup-actions">` +
      (it.status === 'new' ? `<button type="button" class="fd-button fd-button--transparent" id="ib-dup-dismiss">${esc(t('ib.dismiss'))}</button>` : '') +
      `<button type="button" class="fd-button fd-button--transparent" id="ib-force">${esc(t('ib.dup.force'))}</button></span>`;
    $('ib-force').addEventListener('click', () => fileItem(true));
    $('ib-dup-dismiss')?.addEventListener('click', dismissItem);
  }

  const areas = Inb.data.areas;
  $('ib-area').innerHTML = `<option value="">${esc(t('ib.area.pick'))}</option>` +
    areas.map(a => `<option value="${esc(a)}">${esc(areaLabel(a))}</option>`).join('');
  $('ib-area').value = s.area || '';
  $('ib-folder').value = s.folder || '';
  $('ib-title').value = s.title || '';
  $('ib-title').placeholder = s.title_fallback || '';
  $('ib-date').value = s.date || s.date_fallback || '';
  inboxFelder(s);
  Inb.tags = [];
  tagEditor($('ib-tags'), [], async tags => { Inb.tags = tags; return tags; });
  const done = it.status !== 'new';
  ['ib-area', 'ib-folder', 'ib-title', 'ib-date', 'ib-submit', 'ib-ai'].forEach(id => { $(id).disabled = done || !Inb.data.archive_writable && id === 'ib-submit'; });
  $('ib-ai').disabled = done || !it.text;
  $('ib-dismiss').hidden = it.status === 'filed';
  $('ib-delete').hidden = it.status === 'filed';
  $('ib-dismiss').textContent = t(it.status === 'dismissed' ? 'ib.undismiss' : 'ib.dismiss');
  updateFilename();

  const url = `api/inbox/${it.key}/file`;
  const pv = $('ib-preview');
  pdfPagesClose(pv);
  if (it.ext === 'pdf') showPdf(pv, url, it.name);
  else if (['png', 'jpg', 'jpeg'].includes(it.ext)) pv.innerHTML = `<img src="${url}" alt="${esc(it.name)}">`;
  else pv.innerHTML = `<p class="preview__none">${esc(t('pv.none'))}</p>`;
  inboxStampShow(it);
}

function updateFilename() {
  const it = Inb.data && Inb.data.items.find(i => i.key === Inb.shown);
  if (!it) return;
  if (document.activeElement && document.activeElement.closest && document.activeElement.closest('#ib-form')) Inb.dirty = true;
  const title = $('ib-title').value.trim() || $('ib-title').placeholder;
  const parts = [$('ib-area').value || '?', $('ib-folder').value.trim().replace(/^\/+|\/+$/g, '')].filter(Boolean);
  $('ib-filename').textContent = `${parts.join('/')}/${$('ib-date').value || '?'}_${title}_…​.${it.ext}`;
}

function nextItem() {
  const items = Inb.data.items;
  const i = items.findIndex(x => x.key === Inb.key);
  const next = items[i + 1] || items[i - 1];
  Inb.key = next ? next.key : null;
}

async function fileItem(force) {
  const key = Inb.shown;
  const body = {
    area: $('ib-area').value,
    folder: $('ib-folder').value.trim(),
    title: $('ib-title').value.trim() || $('ib-title').placeholder,
    date: $('ib-date').value,
    force,
    tags: $('ib-tags').flush ? $('ib-tags').flush() : (Inb.tags || []),
  };
  if (Inb.stamp && Inb.stamp.key === key) {
    body.pdf = pdfBase64(Inb.stamp.bytes);
    body.text = Inb.stamp.texts.join('\n');
  }
  $('ib-submit').disabled = true;
  try {
    const r = await api(`inbox/${key}/file`, { method: 'POST', body: JSON.stringify(body) });
    if (Inb.stamp && Inb.stamp.key === key) inboxStampClear();
    nextItem();
    Inb.shown = null;
    await loadInbox();
    $('ib-msg').innerHTML = esc(t('ib.filed', { path: r.path }));
    $('ib-msg').className = 'form-msg is-ok';
    if (r.proposal) renderProposal($('ib-learn'), r.proposal); else $('ib-learn').innerHTML = '';
    Rules.tree = null;
  } catch (e) {
    setMsg($('ib-msg'), errText(e), false);
  } finally {
    $('ib-submit').disabled = false;
  }
}

async function fileAgreeing() {
  const n = Inb.data.items.filter(i => {
    const s = i.suggestion;
    return s && s.area && s.folder && !s.duplicate && !s.conflict && s.source.startsWith('rule+folder');
  }).length;
  if (!n) { alert(t('ib.agree.none')); return; }
  if (!confirm(t('ib.agree.q', { n }))) return;
  const r = await api('inbox/file-all', { method: 'POST', body: JSON.stringify({ mode: 'agree' }) });
  Inb.shown = null;
  await loadInbox();
  alert(t('ib.agree.done', { n: r.filed }) + (r.failed.length ? '\n\n' + r.failed.map(f => `${f.name}: ${errText(new Error(f.error))}`).join('\n') : ''));
}

// "KI fragen": pick one of the saved instructions (the default is preselected), Enter asks
async function askAI() {
  const key = Inb.shown;
  let cfg;
  try {
    cfg = await api('inbox/ai-prompts');           // for everyone with an inbox, not only admins
  } catch (e) {
    setMsg($('ib-msg'), errText(e), false);
    return;
  }
  const prompts = cfg.prompts || [];
  if (prompts.length <= 1) {                      // nothing to choose
    await runAI(key, prompts[0] ? prompts[0].name : null);
    return;
  }
  const dlg = $('ai-dlg');
  const list = $('ai-dlg-list');
  list.innerHTML = prompts.map((p, i) => {
    const first = p.text.split('\n').find(l => l.trim()) || '';
    const isDefault = p.name === cfg.default;
    return `<label class="ai-choice"><input type="radio" name="ai-choice" value="${i}"${isDefault ? ' checked' : ''}>` +
      `<span><span><b>${esc(p.name)}</b>${isDefault ? ` <em class="ai-choice-std">(${esc(t('ai.prompts.std'))})</em>` : ''}</span>` +
      `<small>${esc(first.length > 140 ? first.slice(0, 140) + ' …' : first)}</small></span></label>`;
  }).join('');
  const radios = [...list.querySelectorAll('input')];
  const current = radios.find(r => r.checked) || radios[0];
  current.checked = true;
  dlg.returnValue = '';
  dlg.onkeydown = ev => {
    if (ev.key === 'Enter' && !ev.isComposing && ev.target.tagName !== 'BUTTON' && ev.target.tagName !== 'A') {
      ev.preventDefault();
      dlg.close('ask');
    }
  };
  $('ai-dlg-edit').hidden = !State.me.is_admin;   // the settings page is for admins
  $('ai-dlg-edit').onclick = () => dlg.close('');
  dlg.onclose = async () => {
    if (dlg.returnValue !== 'ask') return;
    const picked = radios.find(r => r.checked);
    await runAI(key, prompts[picked ? Number(picked.value) : 0].name);
  };
  dlg.showModal();
  current.focus();
}

async function runAI(key, prompt) {
  $('ib-ai').disabled = true;
  setMsg($('ib-msg'), t('ib.ai.run'), true);
  try {
    const r = await api(`inbox/${key}/ai`, { method: 'POST', body: JSON.stringify(prompt ? { prompt } : {}) });
    const item = await api(`inbox/${key}`);
    const i = Inb.data.items.findIndex(x => x.key === key);
    if (i >= 0) Inb.data.items[i] = item;
    renderInboxList();
    showItem(item);
    if (r.folder) $('ib-folder').value = r.folder;
    if (r.title) $('ib-title').value = r.title;
    if (r.date) $('ib-date').value = r.date;
    updateFilename();
    setMsg($('ib-msg'), t('ib.ai.done', { cost: r.cost.toFixed(4) }), true);
  } catch (e) {
    setMsg($('ib-msg'), errText(e), false);
  } finally {
    $('ib-ai').disabled = false;
  }
}

async function dismissItem() {
  const key = Inb.shown;
  const it = Inb.data.items.find(i => i.key === key);
  try {
    await api(`inbox/${key}/dismiss`, { method: 'POST', body: JSON.stringify({ dismissed: it.status !== 'dismissed' }) });
    nextItem();
    Inb.shown = null;
    await loadInbox();
  } catch (e) {
    setMsg($('ib-msg'), errText(e), false);
  }
}

async function deleteItem() {
  const key = Inb.shown;
  const it = Inb.data.items.find(i => i.key === key);
  if (!it || !confirm(t('ib.delete.q', { name: it.name || it.rel }))) return;
  try {
    await api(`inbox/${key}`, { method: 'DELETE' });
    nextItem();
    Inb.shown = null;
    await loadInbox();
  } catch (e) {
    setMsg($('ib-msg'), errText(e), false);
  }
}

// -------------------------------------------------------------------- AI

let aiConfig = null;

async function loadAI() {
  aiConfig = await api('ai');
  $('ai-enabled').checked = aiConfig.enabled;
  $('ai-provider').value = aiConfig.provider;
  $('ai-baseurl').value = aiConfig.base_url;
  fillModels(aiConfig.models.map(m => ({ ...m })), aiConfig.model);
  loadModels();
  $('ai-limit').value = aiConfig.monthly_limit_usd;
  $('ai-inbox-auto').checked = !!aiConfig.inbox_auto;
  renderPrompts(aiConfig.inbox_prompts, aiConfig.inbox_default);
  $('ai-key').value = '';
  $('ai-msg').textContent = '';
  const box = $('ai-exclude');
  box.innerHTML = '';
  for (const area of State.areas) {
    const label = document.createElement('label');
    label.className = 'check';
    label.innerHTML = `<input type="checkbox" value="${esc(area.name)}"${aiConfig.excluded_areas.includes(area.name) ? ' checked' : ''}> ` +
      `<span class="area-dot" style="--dot:${areaColor(area.name)}"></span> ${esc(areaLabel(area.name))}`;
    box.appendChild(label);
  }
  syncAIForm();
}

// named instructions for "KI fragen"
function renderPrompts(prompts, def) {
  const box = $('ai-prompts');
  box.innerHTML = '';
  (prompts.length ? prompts : [{ name: 'Standard', text: aiConfig.inbox_prompt_default }])
    .forEach(p => addPrompt(p, p.name === def));
  if (!box.querySelector('input[type=radio]:checked')) box.querySelector('input[type=radio]').checked = true;
}

function addPrompt(p, isDefault) {
  const row = document.createElement('div');
  row.className = 'ai-prompt';
  row.innerHTML = `<div class="ai-prompt-head">
      <input class="fd-input ai-p-name" maxlength="60" placeholder="${esc(t('ai.prompts.name'))}" aria-label="${esc(t('ai.prompts.name'))}">
      <label class="check"><input type="radio" name="ai-p-default"> <span>${esc(t('ai.prompts.std'))}</span></label>
      <span class="spacer"></span>
      <button class="fd-button fd-button--transparent ai-p-tpl" type="button">${esc(t('ai.prompts.tpl'))}</button>
      <button class="fd-button fd-button--transparent ai-p-del" type="button">${esc(t('ai.prompts.del'))}</button>
    </div>
    <textarea class="fd-input ai-dlg-text ai-p-text" rows="8" spellcheck="true"></textarea>`;
  row.querySelector('.ai-p-name').value = p.name || '';
  row.querySelector('.ai-p-text').value = p.text || '';
  row.querySelector('input[type=radio]').checked = !!isDefault;
  row.querySelector('.ai-p-tpl').onclick = () => {
    const ta = row.querySelector('.ai-p-text');
    if (ta.value.trim() && !confirm(t('ai.prompts.tpl.ask'))) return;
    ta.value = aiConfig.inbox_prompt_default;
    ta.focus();
    ta.dispatchEvent(new Event('change', { bubbles: true }));
  };
  row.querySelector('.ai-p-del').onclick = () => {
    const box = $('ai-prompts');
    if (box.children.length <= 1) { setMsg($('ai-msg'), t('ai.prompts.last'), false); return; }
    const wasDefault = row.querySelector('input[type=radio]').checked;
    row.remove();
    if (wasDefault) box.querySelector('input[type=radio]').checked = true;
    $('ai-form').requestSubmit();
  };
  $('ai-prompts').appendChild(row);
  return row;
}

function promptsPayload() {
  const rows = [...$('ai-prompts').querySelectorAll('.ai-prompt')];
  const prompts = rows.map(r => ({ name: r.querySelector('.ai-p-name').value.trim(), text: r.querySelector('.ai-p-text').value.trim() }));
  const def = rows.find(r => r.querySelector('input[type=radio]').checked);
  return { inbox_prompts: prompts, inbox_default: def ? def.querySelector('.ai-p-name').value.trim() : '' };
}

function syncAIForm() {
  if (!aiConfig) return;
  const openai = $('ai-provider').value !== 'anthropic';
  document.querySelectorAll('.ai-openai-only').forEach(el => { el.hidden = !openai; });
  $('ai-key').placeholder = aiConfig.key_set ? t('ai.key.set', { hint: aiConfig.key_hint })
    : (openai ? t('ai.key.local') : t('ai.key.none'));
  $('ai-clear-key').hidden = !aiConfig.key_set;
  const price = aiConfig.prices[currentModel()];
  $('ai-price').textContent = price && !openai ? t('ai.price', price) : t('ai.price.none');
  const u = aiConfig.month_usage;
  $('ai-usage').textContent = t('ai.usage', { month: aiConfig.month, cost: (u.cost || 0).toFixed(2), calls: u.calls || 0 });
}

const OTHER = '__other__';

function fillModels(models, current) {
  const sel = $('ai-model-select');
  const list = models.slice();
  if (current && !list.some(m => m.id === current)) list.unshift({ id: current, label: current });
  sel.innerHTML = list.map(m => {
    const price = aiConfig.prices[m.id];
    const suffix = m.label !== m.id ? ` – ${m.id}` : '';
    return `<option value="${esc(m.id)}">${esc(m.label)}${esc(suffix)}${price ? ` (${price.input} / ${price.output} $)` : ''}</option>`;
  }).join('') + `<option value="${OTHER}">${esc(t('ai.other'))}</option>`;
  sel.value = current && list.length ? current : (list[0] ? list[0].id : OTHER);
  $('ai-model').hidden = sel.value !== OTHER;
}

let modelsToken = 0;
async function loadModels() {
  const token = ++modelsToken;
  $('ai-models-note').textContent = t('ai.models.loading');
  try {
    const res = await api('ai/models');
    if (token !== modelsToken) return;
    const keep = currentModel() || aiConfig.model;
    if (res.models.length) fillModels(res.models, keep);
    $('ai-models-note').textContent = res.source === 'provider'
      ? t('ai.models.live', { n: res.models.length })
      : t('ai.models.builtin', { reason: errText(new Error(res.error)) });
    syncAIForm();
  } catch (e) {
    $('ai-models-note').textContent = errText(e);
  }
}

function currentModel() {
  const sel = $('ai-model-select');
  return sel.value === OTHER ? $('ai-model').value.trim() : sel.value;
}

function aiPayload() {
  const body = {
    enabled: $('ai-enabled').checked,
    provider: $('ai-provider').value,
    base_url: $('ai-baseurl').value.trim(),
    model: currentModel(),
    monthly_limit_usd: Number($('ai-limit').value || 0),
    excluded_areas: [...$('ai-exclude').querySelectorAll('input:checked')].map(i => i.value),
    inbox_auto: $('ai-inbox-auto').checked,
    ...promptsPayload(),
  };
  if ($('ai-key').value.trim()) body.api_key = $('ai-key').value.trim();
  return body;
}

async function saveAI(ev) {
  if (ev) ev.preventDefault();
  try {
    aiConfig = await api('ai', { method: 'PUT', body: JSON.stringify(aiPayload()) });
    // saving happens on leaving a field: do not pull the next prompt away from under the cursor
    if (!$('ai-prompts').contains(document.activeElement)) renderPrompts(aiConfig.inbox_prompts, aiConfig.inbox_default);
    const keyChanged = !!$('ai-key').value.trim();
    $('ai-key').value = '';
    syncAIForm();
    setMsg($('ai-msg'), t('ai.saved'), true);
    if (keyChanged) loadModels();
    return true;
  } catch (e) {
    setMsg($('ai-msg'), errText(e), false);
    return false;
  }
}

async function testAI() {
  if (!(await saveAI())) return;
  setMsg($('ai-msg'), t('ai.testing'), true);
  try {
    const r = await api('ai/test', { method: 'POST' });
    if (!r.ok) throw new Error(r.error);
    setMsg($('ai-msg'), t('ai.test.ok', { model: r.model, seconds: r.seconds, text: r.text, cost: r.cost.toFixed(4) }), true);
    aiConfig = await api('ai');
    syncAIForm();
  } catch (e) {
    setMsg($('ai-msg'), errText(e), false);
  }
}

// ----------------------------------------------------------------- wire

function debounce(fn, ms) {
  let timer;
  return (...args) => { clearTimeout(timer); timer = setTimeout(() => fn(...args), ms); };
}

document.addEventListener('DOMContentLoaded', async () => {
  applyI18n();
  applyTheme(theme);
  initLayout();
  renderAccents();
  $('set-accent').addEventListener('click', async ev => {
    const button = ev.target.closest('.lk-swatch');
    if (!button) return;
    applyAccent(button.dataset.accent);
    try { await api('me/prefs', { method: 'PUT', body: JSON.stringify({ accent }) }); } catch { /* stays in this browser */ }
  });

  $('set-theme').addEventListener('change', () => {
    theme = $('set-theme').value;
    store.set('theme', theme);
    applyTheme(theme);
  });
  $('btn-theme').addEventListener('click', () => {
    theme = THEMES[(THEMES.indexOf(theme) + 1) % THEMES.length];
    store.set('theme', theme);
    $('set-theme').value = theme;
    applyTheme(theme);
  });

  $('login-form').addEventListener('submit', async ev => {
    ev.preventDefault();
    const error = $('login-error');
    error.hidden = true;
    const body = { username: $('login-user').value.trim(), password: $('login-pass').value };
    const code = $('login-code').value.trim();
    if (!$('login-code-box').hidden && code) body.code = code;
    const res = await fetch('api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    if (!res.ok) {
      let detail = '';
      try { detail = saidWhy((await res.json()).detail) || ''; } catch { /* keep */ }
      const msg = {
        'damaged file': 'err.damaged file',
        'code required': 'login.need.code', 'invalid code': 'login.bad.code',
        'second factor required outside': 'login.need.2fa', 'locked': 'login.locked',
      }[detail] || 'login.error';
      if (detail === 'code required' || detail === 'invalid code') {
        $('login-code-box').hidden = false;
        $('login-code').value = '';
        $('login-code').focus();
      }
      error.textContent = t(msg, { s: res.headers.get('Retry-After') || '60' });
      error.hidden = false;
      return;
    }
    $('login-pass').value = '';
    $('login-code').value = '';
    $('login-code-box').hidden = true;
    showApp();
  });

  $('setup-form').addEventListener('submit', async ev => {
    ev.preventDefault();
    const error = $('setup-error');
    error.hidden = true;
    if ($('setup-pass').value !== $('setup-pass2').value) {
      error.textContent = t('setup.mismatch');
      error.hidden = false;
      return;
    }
    const res = await fetch('api/setup', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username: $('setup-user').value.trim(), display_name: $('setup-name').value.trim(),
                             password: $('setup-pass').value }),
    });
    if (!res.ok) {
      let detail = '';
      try { detail = saidWhy((await res.json()).detail) || ''; } catch { /* keep */ }
      error.textContent = detail.startsWith('password too short') ? t('setup.short')
        : detail === 'damaged file' ? t('err.damaged file')
        : detail === 'invalid user name' ? t('setup.badname')
        : detail === 'first setup only from the home network' ? t('setup.outside')
        : detail === 'already set up' ? t('setup.done') : detail || t('login.error');
      error.hidden = false;
      if (detail === 'already set up') setTimeout(showLogin, 1500);
      return;
    }
    $('setup-pass').value = $('setup-pass2').value = '';
    showApp();
  });

  $('acc-logout').addEventListener('click', () => $('btn-logout').click());
  $('btn-logout').addEventListener('click', async () => {
    await fetch('api/logout', { method: 'POST' });
    showLogin();
  });

  $('search').addEventListener('input', debounce(ev => {
    State.query = ev.target.value;
    if (State.query.trim() && !$('startpage').hidden) location.hash = '#/';   // a search shows its hits in the list
    loadDocs();
  }, 250));

  $('chk-recursive').addEventListener('change', ev => {
    State.recursive = ev.target.checked;
    store.set('recursive', State.recursive);
    loadDocs();
  });

  $('btn-more').addEventListener('click', () => loadDocs(true));
  window.addEventListener('hashchange', route);
  $('sh-form').addEventListener('submit', heroSearch);
  $('fo-starter').addEventListener('click', async () => {
    if (!confirm(t('fo.starter.q'))) return;
    const r = await api('folders/starter', { method: 'POST' });
    setMsg($('fo-msg'), t('fo.starter.ok', { n: r.added }), true);
    Rules.tree = null;            // rules page rebuilds its tree
    await loadTree();
  });
  $('imp-filter').addEventListener('change', renderImportRows);
  $('imp-search').addEventListener('input', debounce(renderImportRows, 200));
  $('imp-confirm-all').addEventListener('click', async () => {
    if (!confirm(t('imp.confirmall.q'))) return;
    await api('import/plan/confirm-all', { method: 'POST' });
    loadImport();
    updateImportButton();
  });
  $('rf-new').addEventListener('click', () => openRuleEditor(null));
  $('rules-generate').addEventListener('click', async () => {
    if (!confirm(t('rules.gen.q'))) return;
    await api('rules/generate', { method: 'POST' });
    setTimeout(pollGeneration, 1000);
  });
  $('rules-starter').addEventListener('click', async () => {
    const preview = await api('rules/starter?adapt=true&dry_run=true', { method: 'POST' });
    if (!preview.added) { alert(t('rules.starter.done', preview)); return; }
    const list = preview.rules.map(r => `• ${r.conditions.map(c => c.value).join(' + ')} → ${r.folder} (${r.inside}/${r.inside + r.outside})`).join('\n');
    if (!confirm(t('rules.starter.q') + '\n\n' + list)) return;
    const r = await api('rules/starter?adapt=true', { method: 'POST' });
    $('rules-gen-status').textContent = t('rules.starter.done', r);
    await refreshRulesOverview();
    if (Rules.folder) loadRuleFolder(Rules.folder, true);
  });
  $('re-add').addEventListener('click', () => $('re-conds').appendChild(condRow()));
  $('re-cancel').addEventListener('click', () => { $('rf-editor').hidden = true; Rules.editing = null; });
  $('re-test').addEventListener('click', testRule);
  $('re-save').addEventListener('click', () => saveRule());
  $('rf-suggest').addEventListener('click', loadSuggestions);
  $('rf-ai').addEventListener('click', loadAISuggestions);
  $('rf-desc-save').addEventListener('click', async () => {
    await api('rules/folder', { method: 'PUT', body: JSON.stringify({ folder: Rules.folder, description: $('rf-desc').value }) });
    setMsg($('rf-desc-msg'), t('rules.saved'), true);
    refreshRulesOverview();
  });
  $('st-form').addEventListener('submit', saveStorage);
  $('st-switch-go').addEventListener('click', switchArchive);
  $('ib-status').addEventListener('change', () => { Inb.key = null; loadInbox(); });
  $('ib-rescan').addEventListener('click', async () => { await api('inbox/rescan', { method: 'POST' }); setTimeout(loadInbox, 3000); });
  $('ib-file-agree').addEventListener('click', fileAgreeing);
  $('ib-form').addEventListener('submit', ev => { ev.preventDefault(); fileItem(false); });
  $('ib-ai').addEventListener('click', askAI);
  dpCouple($('dp-text-a'), $('dp-text-b'));
  $('dp-sync').checked = Dp.sync;
  $('dp-sync').addEventListener('change', ev => {
    Dp.sync = ev.target.checked;
    localStorage.setItem('dpSync', Dp.sync ? '1' : '0');
  });
  document.querySelector('.dp-back').addEventListener('click', () => {   // phone: back to the list of pairs
    $('dp-page').classList.remove('is-detail');
    $('dp-detail').hidden = true;
  });
  initPicker();
  initTags();
  initSenders();
  $('ib-dismiss').addEventListener('click', dismissItem);
  $('ib-delete').addEventListener('click', deleteItem);
  ['ib-area', 'ib-folder', 'ib-title', 'ib-date'].forEach(id => $(id).addEventListener('input', updateFilename));
  $('st-add').addEventListener('click', () => {
    const i = $('st-inboxes').children.length + Date.now() % 1000;
    $('st-inboxes').appendChild(inboxCard({ name: '', path: '', area: '', enabled: false, after_import: 'move' }, i));
  });
  $('settings').addEventListener('click', ev => {
    const btn = ev.target.closest('[data-pick]');
    if (btn) showPicker(btn.dataset.pick);
  });
  $('ai-form').addEventListener('submit', saveAI);
  $('ai-prompt-add').addEventListener('click', () => addPrompt({ name: '', text: '' }, false).querySelector('.ai-p-name').focus());
  $('ai-test').addEventListener('click', testAI);
  $('ai-provider').addEventListener('change', async () => {
    syncAIForm();
    if (await saveAI()) loadModels();
  });
  $('ai-model').addEventListener('input', syncAIForm);
  $('ai-model-select').addEventListener('change', () => {
    $('ai-model').hidden = $('ai-model-select').value !== OTHER;
    if (!$('ai-model').hidden) $('ai-model').focus();
    syncAIForm();
  });
  $('ai-reload-models').addEventListener('click', async () => { if (await saveAI()) loadModels(); });
  $('ai-clear-key').addEventListener('click', async () => {
    aiConfig = await api('ai', { method: 'PUT', body: JSON.stringify({ clear_key: true }) });
    syncAIForm();
  });
  $('usr-new').addEventListener('click', () => editUser(null));
  $('usr-cancel').addEventListener('click', () => { $('usr-form').hidden = true; });
  $('usr-form').addEventListener('submit', saveUser);
  $('usr-admin').addEventListener('change', syncAdminAreas);
  $('sys-form').addEventListener('submit', saveSystemSettings);
  bindUpdate();
  initCheck();
  $('sys-rescan').addEventListener('click', async () => {
    await api('rescan', { method: 'POST' });
    $('sys-rescan').textContent = t('sys.rescan.ok');
    setTimeout(() => { $('sys-rescan').textContent = t('sys.rescan'); loadSystem(); }, 4000);
  });
  $('pw-form').addEventListener('submit', async ev => {
    ev.preventDefault();
    try {
      const r = await api('me/password', { method: 'POST', body: JSON.stringify({ old: $('pw-old').value, new: $('pw-new').value }) });
      $('pw-old').value = ''; $('pw-new').value = '';
      setMsg($('pw-msg'), r.signed_out ? t('acc.ok.out', { n: r.signed_out }) : t('acc.ok'), true);
      if (r.signed_out) loadSessions();
    } catch (e) {
      setMsg($('pw-msg'), errText(e), false);
    }
  });
  $('pv-close').addEventListener('click', closePreview);
  $('pv-felder').addEventListener('toggle', () => store.set('felderOpen', $('pv-felder').open));
  $('pv-share').addEventListener('click', shareDoc);
  $('pv-print').addEventListener('click', printDoc);
  $('acc-lang').value = LANG;
  $('acc-lang').addEventListener('change', async () => {
    const language = $('acc-lang').value;
    try { await api('me/prefs', { method: 'PUT', body: JSON.stringify({ language }) }); } catch { /* keep local */ }
    store.set('lang', language);
    location.reload();
  });
  initEditor();
  initAccountSecurity();
  initSecurity();
  initAutosave();
  initApiKey();
  initDav();
  initMail();
  initDocOps();
  initMeta();
  initUpload();
  $('st-area-add').addEventListener('click', async () => {
    const name = $('st-area-name').value.trim().toLowerCase();
    if (!name) { $('st-area-name').focus(); return; }
    try {
      const r = await api('areas', { method: 'POST', body: JSON.stringify({ name, label: $('st-area-label').value.trim() }) });
      $('st-area-name').value = ''; $('st-area-label').value = '';
      State.areas = await api('areas');
      State.active.add(r.name);
      store.set('areas', [...State.active]);
      storage = await api('storage');
      renderChips(); renderAreaLabels();
      toast(esc(t('st.area.added', { name: r.label })), null, 6000);
    } catch (e) { toast(esc(errText(e))); }
  });
  $('sys-err-retry').addEventListener('click', async () => {
    const r = await api('text-errors/retry', { method: 'POST' });
    toast(esc(t('sys.err.retried', { n: r.retried })), null, 4000);
    setTimeout(loadSystem, 4000);
  });
  $('mappe-new').addEventListener('click', newMappe);
  initSteuer();
  initAufstellung();
  $('btn-tree').addEventListener('click', () => {
    // the folders belong to the archive: from the start page, the inbox … the button leads there and opens them
    if ($('archive-layout').hidden) { $('tree-panel').classList.add('is-open'); location.hash = '#/'; return; }
    $('tree-panel').classList.toggle('is-open');
  });
  $('tree-expand').addEventListener('click', () => setAllOpen(true));
  $('tree-collapse').addEventListener('click', () => setAllOpen(false));
  $('tree-newfolder').addEventListener('click', () => newFolderIn(isAlt(State.folder) || State.mappe ? '' : State.folder));
  document.addEventListener('keydown', ev => {
    if (ev.key !== 'Escape' || !$('editor').hidden) return;
    if (!$('settings').hidden) location.hash = '#/';
    else if (State.selected) closePreview();
  });

  // back from the provider, waiting for the password: also for somebody signed in already
  if (new URLSearchParams(location.search).get('oidc') === 'confirm') { showLogin(); return; }
  try {
    await api('me');
    await showApp();
  } catch {
    showLogin();
  }
});


// ------------------------------------------------------------ folder picker
// A large, searchable folder list for inputs with data-picker="<datalist id>" – the browser's
// own datalist popup is tiny (Safari) and cannot be styled. The datalist stays the source.
const Picker = { input: null, box: null, items: [], active: -1 };

function pickerOptions(input) {
  const list = document.getElementById(input.dataset.picker);
  return list ? [...list.options].map(o => o.value) : [];
}

function pickerRender() {
  const { input, box } = Picker;
  const all = pickerOptions(input);
  const q = input.value.trim().toLowerCase();
  const exact = all.some(f => f.toLowerCase() === q);
  const words = exact ? [] : q.split(/[\s/]+/).filter(Boolean);
  Picker.items = all.filter(f => words.every(w => f.toLowerCase().includes(w)));
  Picker.active = Picker.items.findIndex(f => f.toLowerCase() === q);
  if (!Picker.items.length) { box.hidden = true; return; }
  box.innerHTML = Picker.items.map((f, i) => {
    const cut = f.lastIndexOf('/');
    const head = cut >= 0 ? `<span class="picker-head">${esc(f.slice(0, cut + 1))}</span>` : '';
    return `<div class="picker-item${i === Picker.active ? ' active' : ''}" data-i="${i}" role="option">${head}${esc(f.slice(cut + 1))}</div>`;
  }).join('');
  const r = input.getBoundingClientRect();
  const below = window.innerHeight - r.bottom - 12;
  const above = r.top - 12;
  const up = below < 240 && above > below;
  box.style.left = `${Math.max(8, Math.min(r.left, window.innerWidth - Math.max(r.width, 420) - 8))}px`;
  box.style.minWidth = `${Math.max(r.width, 420)}px`;
  box.style.maxHeight = `${Math.min(window.innerHeight * 0.6, up ? above : below)}px`;
  box.style.top = up ? '' : `${r.bottom + 4}px`;
  box.style.bottom = up ? `${window.innerHeight - r.top + 4}px` : '';
  box.hidden = false;
  pickerScroll();
}

function pickerScroll() {
  const el = Picker.box.querySelector('.picker-item.active');
  if (el) el.scrollIntoView({ block: 'nearest' });
}

function pickerChoose(i) {
  const { input } = Picker;
  input.value = Picker.items[i];
  input.dispatchEvent(new Event('input', { bubbles: true }));
  input.dispatchEvent(new Event('change', { bubbles: true }));
  Picker.box.hidden = true;
}

function initPicker() {
  const box = document.createElement('div');
  box.className = 'picker';
  box.setAttribute('role', 'listbox');
  box.hidden = true;
  document.body.appendChild(box);
  Picker.box = box;
  // mousedown, not click: keep the focus in the input
  box.addEventListener('mousedown', e => {
    const el = e.target.closest('.picker-item');
    e.preventDefault();
    if (el) pickerChoose(+el.dataset.i);
  });
  document.addEventListener('focusin', e => {
    if (e.target.matches('input[data-picker]') && !e.target.disabled) { Picker.input = e.target; pickerRender(); }
  });
  document.addEventListener('focusout', e => {
    if (e.target === Picker.input) box.hidden = true;
  });
  document.addEventListener('input', e => {
    if (e.target === Picker.input && document.activeElement === e.target) pickerRender();
  });
  document.addEventListener('keydown', e => {
    if (e.target !== Picker.input) return;
    if (box.hidden && (e.key === 'ArrowDown' || e.key === 'ArrowUp')) { pickerRender(); e.preventDefault(); return; }
    if (box.hidden) return;
    const n = Picker.items.length;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      Picker.active = (Picker.active + (e.key === 'ArrowDown' ? 1 : -1) + n) % n;
      box.querySelectorAll('.picker-item').forEach((el, i) => el.classList.toggle('active', i === Picker.active));
      pickerScroll();
      e.preventDefault();
    } else if (e.key === 'Enter' && Picker.active >= 0) {
      pickerChoose(Picker.active);
      e.preventDefault();
    } else if (e.key === 'Escape') {
      box.hidden = true;
      e.preventDefault();
    }
  });
  window.addEventListener('resize', () => { box.hidden = true; });
  document.addEventListener('scroll', e => { if (!box.contains(e.target)) box.hidden = true; }, true);
}


// The import planner only matters while moving in from an old archive: show its button
// when there is a learning set with folders not yet planned (it stays reachable via #/import).
async function updateImportButton() {
  const btn = $('btn-import');
  if (!State.me || !State.me.is_admin) { btn.hidden = true; return; }
  try {
    const status = State.status || await api('status');
    if (!status.reference) { btn.hidden = true; return; }
    const plan = await api('import/plan');
    btn.hidden = !(plan.summary && plan.summary.open > 0);
  } catch { /* keep as is */ }
}

// ------------------------------------------------------------------- tags

async function loadTags() {
  loadMappen();
  try {
    State.tagList = await api('tags?' + areaParam() + '&alt=' + (State.withAlt || isAlt(State.folder)));
  } catch { return; }
  $('tag-list').innerHTML = State.tagList.map(x => `<option value="${esc(x.name)}">`).join('');
  const mappenKeys = new Set((State.mappen || []).map(m => m.name.toLowerCase()));
  const plain = State.tagList.filter(x => !mappenKeys.has(x.name.toLowerCase()));
  $('tag-panel').hidden = !plain.length;
  const shut = store.get('tagsShut', false);
  $('tag-panel').classList.toggle('is-shut', shut);
  $('tag-head').setAttribute('aria-expanded', !shut);
  $('tag-head').querySelector('.tree-caret').classList.toggle('is-open', !shut);
  $('tag-head').querySelector('.tag-panel__n').textContent = plain.length;
  const cloud = $('tag-cloud');
  cloud.innerHTML = plain.map(x =>
    `<button type="button" class="tag tag--cloud" data-tag="${esc(x.name)}" aria-pressed="${State.tags.has(x.name)}">` +
    `${esc(x.name)} <span class="tag__n">${x.count}</span></button>`).join('');
  cloud.querySelectorAll('[data-tag]').forEach(b => b.addEventListener('click', () => toggleTagFilter(b.dataset.tag)));
}

function toggleTagFilter(tag) {
  if (State.mappe) { State.tags.delete(State.mappe); State.mappe = null; renderMappen(); }
  if (State.tags.has(tag)) State.tags.delete(tag); else State.tags.add(tag);
  $('tree-panel').classList.remove('is-open');
  loadDocs();
  loadTags();
}

// Chips with × plus an input (folder-picker style suggestions from #tag-list).
// onSave(tags) persists and returns the stored tags. box.flush() adds what is still typed.
function tagEditor(box, tags, onSave) {
  let current = [...tags];
  let keepFocus = false;
  const render = () => {
    const focused = keepFocus || box.contains(document.activeElement);
    keepFocus = false;
    box.innerHTML = current.map((x, i) =>
      `<span class="tag">${esc(x)}<button type="button" class="tag__x" data-i="${i}" aria-label="${esc(t('tags.del'))}">×</button></span>`).join('') +
      `<input class="tag-input" data-picker="tag-list" autocomplete="off" placeholder="${esc(t('tags.new'))}">`;
    box.querySelectorAll('.tag__x').forEach(b => b.addEventListener('click', () => save(current.filter((_, i) => i !== +b.dataset.i))));
    const input = box.querySelector('input');
    input.addEventListener('keydown', ev => {
      if (ev.key === 'Enter' || ev.key === ',') {
        if (ev.key === 'Enter' && !Picker.box.hidden && Picker.active >= 0) return;   // the picker takes it
        ev.preventDefault();
        add(input.value);
      } else if (ev.key === 'Backspace' && !input.value && current.length) {
        save(current.slice(0, -1));
      }
    });
    input.addEventListener('change', () => add(input.value));
    if (focused) input.focus();
  };
  const add = value => {
    const tag = value.replace(/[,#]/g, ' ').replace(/\s+/g, ' ').trim();
    const input = box.querySelector('input');
    if (!tag || current.some(x => x.toLowerCase() === tag.toLowerCase())) { if (input) input.value = ''; return; }
    save([...current, tag]);
  };
  const save = async next => {
    keepFocus = box.contains(document.activeElement);
    try {
      current = await onSave(next);
    } catch (e) {
      alert(errText(e));
    }
    render();
  };
  box.flush = () => {
    const input = box.querySelector('input');
    const tag = input ? input.value.replace(/[,#]/g, ' ').replace(/\s+/g, ' ').trim() : '';
    return tag && !current.some(x => x.toLowerCase() === tag.toLowerCase()) ? [...current, tag] : current;
  };
  render();
}

function renderBulk() {
  const visible = new Set(State.items.map(d => d.id));
  [...State.sel].forEach(id => { if (!visible.has(id)) State.sel.delete(id); });
  $('bulk').hidden = !State.sel.size;
  $('bulk-count').textContent = t('tags.sel', { n: State.sel.size });
  $('bulk-alt').textContent = t(isAlt(State.folder) && !State.query.trim() ? 'alt.bulk.back' : 'alt.bulk');
  $('bulk-alt').hidden = !writesAny();
  const all = $('chk-all');
  all.checked = State.items.length > 0 && State.sel.size === State.items.length;
  all.indeterminate = State.sel.size > 0 && !all.checked;
}

async function bulkTag(mode) {
  const tag = $('bulk-tag').value.replace(/[,#]/g, ' ').replace(/\s+/g, ' ').trim();
  if (!tag || !State.sel.size) { $('bulk-tag').focus(); return; }
  try {
    const r = await api('tags/change', { method: 'POST', body: JSON.stringify({ ids: [...State.sel], [mode]: [tag] }) });
    setMsg($('bulk-msg'), t('tags.done', { n: r.changed }), true);
    $('bulk-tag').value = '';
    await Promise.all([loadDocs(), loadTags()]);
  } catch (e) {
    setMsg($('bulk-msg'), errText(e), false);
  }
}

function initTags() {
  document.querySelectorAll('[data-sort]').forEach(b => b.addEventListener('click', () => setSort(b.dataset.sort)));
  $('chk-all').addEventListener('change', ev => {
    State.items.forEach(d => { if (ev.target.checked) State.sel.add(d.id); else State.sel.delete(d.id); });
    renderList();
  });
  $('bulk-add').addEventListener('click', () => bulkTag('add'));
  $('bulk-remove').addEventListener('click', () => bulkTag('remove'));
  $('bulk-clear').addEventListener('click', () => { State.sel.clear(); renderList(); });
  $('bulk-alt').addEventListener('click', () => {
    const chosen = State.items.filter(d => State.sel.has(d.id) && canWrite(d));
    if (!chosen.length) return;
    // in the Altablage the button takes back, elsewhere it puts away
    const restore = isAlt(State.folder) && !State.query.trim();
    const ids = chosen.filter(d => isAlt(d.folder) === restore).map(d => d.id);
    if (ids.length) altMove({ ids }, restore).then(() => { State.sel.clear(); renderBulk(); });
  });
  $('home').addEventListener('click', ev => { ev.preventDefault(); goHome(); });
  $('chk-best').addEventListener('change', ev => { State.best = ev.target.checked; loadDocs(); });
  $('chk-alt').addEventListener('change', ev => { State.withAlt = ev.target.checked; loadDocs(); loadTags(); });
  $('tag-head').addEventListener('click', () => { store.set('tagsShut', !store.get('tagsShut', false)); loadTags(); });
  $('bulk-tag').addEventListener('keydown', ev => {
    if (ev.key === 'Enter' && (Picker.box.hidden || Picker.active < 0)) { ev.preventDefault(); bulkTag('add'); }
  });
}


// ------------------------------------------------------- learning, senders
// Rules for people: a question in plain words after filing, a traffic light, examples to look at.

const lamp = grade => `<span class="lamp lamp--${esc(grade || 'red')}" title="${esc(t('grade.' + (grade || 'red')))}"></span>`;
const prettyFolder = f => esc(f).split('/').join(' › ');

function thumbs(docs) {
  if (!docs || !docs.length) return '';
  return `<div class="thumbs">` + docs.map(d =>
    `<a class="thumb" href="api/documents/${esc(d.id)}/file" target="_blank" rel="noopener" title="${esc(d.title)}">` +
    `<img src="api/documents/${esc(d.id)}/thumb" alt="" loading="lazy" onerror="this.remove()">` +
    `<span>${esc(d.title)}${d.date ? ' · ' + esc(formatDate(d.date)) : ''}</span></a>`).join('') + `</div>`;
}

// The question "Soll Ordnung! sich das merken?" with Ja/Nein; used after filing and in the sender list.
function renderProposal(box, p, done) {
  const card = document.createElement('div');
  card.className = 'learn';
  const folder = prettyFolder(p.folder);
  card.innerHTML =
    `<div class="learn-q">${t('learn.q', { label: esc(p.label), folder })}</div>` +
    `<div class="learn-meta">${lamp('green')} ${esc(p.inside ? t('learn.meta', { n: p.inside }) : t('learn.meta0'))}</div>` +
    (p.examples && p.examples.length ? `<div class="field-hint">${esc(t('learn.examples'))}</div>` + thumbs(p.examples) : '') +
    (p.sender ? `<label class="learn-name">${esc(t('learn.name'))} <input class="fd-input" value="${esc(p.sender_name)}"> <span class="mono">${esc(p.sender)}</span></label>` : '') +
    `<div class="form-actions"><button class="fd-button" type="button" data-a="no">${esc(t('learn.no'))}</button>` +
    `<button class="fd-button fd-button--emphasized" type="button" data-a="yes">${esc(t('learn.yes'))}</button></div>`;
  box.innerHTML = '';
  box.appendChild(card);
  card.querySelector('[data-a="no"]').addEventListener('click', async () => {
    if (p.sender) await api(`senders/${encodeURIComponent(p.sender)}/decline`, { method: 'POST', body: JSON.stringify({ folder: p.folder }) }).catch(() => {});
    box.innerHTML = '';
    if (done) done(false);
  });
  card.querySelector('[data-a="yes"]').addEventListener('click', async () => {
    let label = p.label;
    const input = card.querySelector('.learn-name input');
    try {
      if (input && input.value.trim() && input.value.trim() !== p.sender_name) {
        const r = await api(`senders/${encodeURIComponent(p.sender)}`, { method: 'PATCH', body: JSON.stringify({ name: input.value.trim() }) });
        label = label.replace(p.sender_name, r.name);
      }
      await api('rules', { method: 'POST', body: JSON.stringify({
        folder: p.folder, conditions: p.conditions, source: 'learned', label }) });
      card.innerHTML = `<div class="learn-q">${lamp('green')} ${esc(t('learn.done', { label, folder: p.folder.split('/').join(' › ') }))}</div>`;
      Rules.tree = null;
      Rules.senders = null;
      if (done) done(true);
    } catch (e) {
      alert(errText(e));
    }
  });
}

async function loadSenders(force = false) {
  if (!Rules.senders || force) {
    $('snd-list').innerHTML = `<p class="set-hint">…</p>`;
    Rules.senders = (await api('senders?' + areaParam())).senders;
  }
  renderSenders();
}

function renderSenders() {
  const q = $('snd-search').value.trim().toLowerCase();
  const all = Rules.senders.filter(x => !q || x.name.toLowerCase().includes(q) || x.domain.includes(q));
  const shown = all.slice(0, Rules.sendersShown);
  const box = $('snd-list');
  box.innerHTML = shown.length ? '' : `<p class="set-hint">${esc(t('snd.none'))}</p>`;
  for (const snd of shown) box.appendChild(senderCard(snd));
  $('snd-more').hidden = all.length <= shown.length;
}

function senderCard(snd) {
  const el = document.createElement('div');
  el.className = 'snd';
  const top = snd.folders.slice(0, 4);
  el.innerHTML =
    `<div class="snd-head">${lamp(snd.grade)} <b class="snd-name">${esc(snd.name)}</b>` +
    ` <span class="mono snd-domain">${esc(snd.domain)}</span> <span class="list-count">${esc(t('snd.docs', { n: snd.docs }))}</span>` +
    `<span class="snd-tools"><button class="fd-button fd-button--transparent" type="button" data-a="rename">${esc(t('snd.rename'))}</button>` +
    `<button class="fd-button fd-button--transparent" type="button" data-a="own">${esc(t('snd.own'))}</button></span></div>` +
    top.map((f, i) => `<div class="snd-folder" data-i="${i}">${lamp(f.grade)} <span class="snd-path">${prettyFolder(f.folder)}</span>` +
      ` <span class="list-count">${esc(t('snd.docs', { n: f.docs }))}</span>` +
      (f.grade !== 'green' ? ` <button class="fd-button fd-button--transparent" type="button" data-a="propose">${esc(t('snd.propose'))}</button>` : '') +
      `<div class="snd-learn"></div></div>`).join('') +
    (snd.folders.length > top.length ? `<div class="field-hint">${esc(t('snd.more', { n: snd.folders.length - top.length }))}</div>` : '');
  el.querySelector('[data-a="rename"]').addEventListener('click', async () => {
    const name = prompt(t('snd.rename'), snd.name);
    if (name === null) return;
    const r = await api(`senders/${encodeURIComponent(snd.domain)}`, { method: 'PATCH', body: JSON.stringify({ name }) });
    snd.name = r.name;
    el.replaceWith(senderCard(snd));
  });
  el.querySelector('[data-a="own"]').addEventListener('click', async () => {
    if (!confirm(t('snd.own.q', { name: snd.name, domain: snd.domain }))) return;
    await api(`senders/${encodeURIComponent(snd.domain)}`, { method: 'PATCH', body: JSON.stringify({ own: true }) });
    Rules.senders = Rules.senders.filter(x => x.domain !== snd.domain);
    el.remove();
  });
  el.querySelectorAll('[data-a="propose"]').forEach(btn => btn.addEventListener('click', async () => {
    const row = btn.closest('.snd-folder');
    const f = top[+row.dataset.i];
    const box = row.querySelector('.snd-learn');
    btn.disabled = true;
    const p = await api(`senders/${encodeURIComponent(snd.domain)}/propose?folder=${encodeURIComponent(f.folder)}`);
    btn.disabled = false;
    if (!p) { box.innerHTML = `<p class="set-hint">${esc(t('snd.propose.none', { name: snd.name }))}</p>`; return; }
    renderProposal(box, p, ok => {
      if (!ok) return;
      btn.remove();
      // fresh numbers for the whole sender (name, overall light) once the confirmation was seen
      setTimeout(async () => {
        const fresh = (await api('senders?' + areaParam())).senders;
        const mine = fresh.find(x => x.domain === snd.domain);
        Rules.senders = fresh;
        if (mine) el.replaceWith(senderCard(mine));
      }, 2500);
    });
  }));
  return el;
}

function initSenders() {
  $('rv-senders').addEventListener('click', () => { location.hash = '#/regeln'; setRulesView('senders'); openRules(''); });
  $('rv-folders').addEventListener('click', () => { setRulesView('folders'); openRules(Rules.folder || ''); });
  $('snd-search').addEventListener('input', debounce(() => { Rules.sendersShown = 40; renderSenders(); }, 200));
  $('snd-more').addEventListener('click', () => { Rules.sendersShown += 40; renderSenders(); });
}

// ------------------------------------------------- move, trash, undo

const canWrite = doc => !!doc && (State.me.write_areas || []).includes(doc.area);

function toast(html, action, ms = 8000) {
  const box = $('toast');
  clearTimeout(box._timer);
  box.innerHTML = `<span>${html}</span>`;
  if (action) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'fd-button fd-button--transparent toast__action';
    b.textContent = action.label;
    b.addEventListener('click', () => { box.hidden = true; action.run(); });
    box.appendChild(b);
  }
  const x = document.createElement('button');
  x.type = 'button';
  x.className = 'fd-button fd-button--transparent toast__close';
  x.textContent = '✕';
  x.addEventListener('click', () => { box.hidden = true; });
  box.appendChild(x);
  box.hidden = false;
  box._timer = setTimeout(() => { box.hidden = true; }, ms);
}

async function refreshArchive() {
  await Promise.all([loadDocs(), loadTree(), loadStatus()].map(p => p.catch(() => null)));
}

// ------------------------------------------------------------ Altablage

// Move documents into the Altablage or back; `what` is {ids}, {folder, areas} or {older_than_years, areas}.
async function altMove(what, restore, undo = true) {
  try {
    const r = await api('altablage', { method: 'POST', body: JSON.stringify({ ...what, restore }) });
    if (State.selected && r.ids.includes(State.selected.id)) closePreview();
    // a folder that went away entirely: show its parent instead of an empty list
    const shown = State.folder;
    if (what.folder && !restore && (shown === what.folder || shown.startsWith(what.folder + '/'))) {
      State.folder = what.folder.split('/').slice(0, -1).join('/');
    } else if (what.folder && restore && isAlt(shown) && shown !== ALT) {
      State.folder = shown.split('/').slice(1).join('/');     // follow the folder back to its old place
    }
    if (State.folder !== shown) store.set('folder', State.folder);
    await refreshArchive();
    let msg = t(restore ? 'alt.restored' : 'alt.moved', { n: r.moved });
    if (r.failed.length) msg += ' ' + t('alt.failed', { n: r.failed.length });
    toast(esc(msg), undo && r.ids.length ? { label: t('op.undo'), run: () => altMove({ ids: r.ids }, !restore, false) } : null,
          r.failed.length ? 12000 : 8000);
    return r;
  } catch (e) {
    toast(esc(errText(e)));
  }
}

function altDialog() {
  const dlg = $('alt-dlg');
  const years = $('alt-years');
  const box = $('alt-preview');
  const areas = [...State.active].join(',');
  $('alt-msg').textContent = '';
  let timer = null, token = 0, count = 0;
  const preview = async () => {
    const n = parseInt(years.value, 10);
    const mine = ++token;
    if (!(n >= 1 && n <= 200)) { box.innerHTML = ''; $('alt-go').disabled = true; return; }
    try {
      const r = await api('altablage', { method: 'POST', body: JSON.stringify({ older_than_years: n, areas, dry_run: true }) });
      if (mine !== token) return;
      const d = new Date(); d.setFullYear(d.getFullYear() - n);
      const date = formatDate(d.toISOString().slice(0, 10));
      count = r.count;
      $('alt-go').disabled = !count;
      const top = r.folders.slice(0, 12);
      box.innerHTML = !count ? `<p class="set-hint">${esc(t('alt.dlg.none', { date }))}</p>` :
        `<p>${esc(t('alt.dlg.count', { n: count, date }))}</p><ul class="alt-list">` +
        top.map(f => `<li><span>${prettyFolder(f.folder || t('tree.root'))}</span><span class="tree-count">${f.count}</span></li>`).join('') +
        `</ul>` + (r.folders.length > top.length ? `<p class="set-hint">${esc(t('alt.dlg.more', { n: r.folders.length - top.length }))}</p>` : '');
    } catch (e) {
      if (mine === token) box.innerHTML = `<p class="form-msg">${esc(errText(e))}</p>`;
    }
  };
  years.oninput = () => { clearTimeout(timer); timer = setTimeout(preview, 300); };
  $('alt-cancel').onclick = () => dlg.close();
  $('alt-form').onsubmit = async ev => {
    ev.preventDefault();
    if (!count) return;
    dlg.close();
    await altMove({ older_than_years: parseInt(years.value, 10), areas }, false);
  };
  preview();
  dlg.showModal();
  years.select();
}

async function trashSelected(doc = State.selected) {
  if (!doc) return;
  try {
    const r = await api(`documents/${doc.id}/trash`, { method: 'POST' });
    if (State.selected && State.selected.id === doc.id) closePreview();
    State.sel.delete(doc.id);
    await refreshArchive();
    toast(esc(t('op.trashed', { title: doc.title })), {
      label: t('op.undo'),
      run: async () => {
        try {
          await api('trash/restore', { method: 'POST', body: JSON.stringify({ trash_path: r.trash_path }) });
          await refreshArchive();
          toast(esc(t('op.restored')), null, 3000);
        } catch (e) { toast(esc(e.message)); }
      },
    });
  } catch (e) {
    toast(esc(e.message));
  }
}

const DRAG_TYPE = 'application/x-ordnung-docs';
let dragIds = [];

function docDragStart(ev, doc) {
  const picked = State.sel.has(doc.id)
    ? State.items.filter(d => State.sel.has(d.id) && canWrite(d)) : [doc];
  dragIds = picked.map(d => d.id);
  ev.dataTransfer.effectAllowed = 'linkMove';
  ev.dataTransfer.setData(DRAG_TYPE, JSON.stringify(dragIds));
  ev.dataTransfer.setData('text/plain', picked.map(d => d.title).join('\n'));
  if (picked.length > 1) {
    const ghost = document.createElement('div');
    ghost.className = 'drag-ghost';
    ghost.textContent = t('op.drag', { n: picked.length });
    document.body.appendChild(ghost);
    ev.dataTransfer.setDragImage(ghost, 10, 10);
    setTimeout(() => ghost.remove(), 0);
  }
  document.body.classList.add('dragging-docs');
}

function docDragEnd() {
  dragIds = [];
  document.body.classList.remove('dragging-docs');
  document.querySelectorAll('.tree-row.is-drop').forEach(r => r.classList.remove('is-drop'));
}

function treeDropTarget(row, node, closed) {
  let openTimer = null;
  row.addEventListener('dragover', ev => {
    if (!ev.dataTransfer.types.includes(DRAG_TYPE)) return;
    ev.preventDefault();
    ev.dataTransfer.dropEffect = 'move';
    if (!row.classList.contains('is-drop')) {
      row.classList.add('is-drop');
      // hovering a closed folder opens it, so deeper folders can be reached
      if (closed) openTimer = setTimeout(() => { State.open.add(node.path); saveOpen(); renderTree(); }, 800);
    }
  });
  row.addEventListener('dragleave', () => { row.classList.remove('is-drop'); clearTimeout(openTimer); });
  row.addEventListener('drop', async ev => {
    ev.preventDefault();
    clearTimeout(openTimer);
    row.classList.remove('is-drop');
    let ids = dragIds;
    try { ids = JSON.parse(ev.dataTransfer.getData(DRAG_TYPE)) || ids; } catch { /* keep */ }
    docDragEnd();
    await moveDocs(ids, node.path, node.path ? node.name : t('tree.root'));
  });
}

async function moveDocs(ids, folder, label) {
  let ok = 0;
  const failed = [];
  for (const id of ids) {
    const doc = State.items.find(d => d.id === id);
    if (doc && (doc.folder || '') === folder) continue;
    try {
      await api(`documents/${id}/move`, { method: 'POST', body: JSON.stringify({ folder }) });
      ok++;
    } catch (e) { failed.push(e.message); }
  }
  if (!ok && !failed.length) return;
  if (State.selected && ids.includes(State.selected.id)) closePreview();
  State.sel.clear();
  await refreshArchive();
  let msg = esc(t('op.moved', { n: ok, folder: label }));
  if (failed.length) msg += '<br>' + esc(t('op.moved.fail', { n: failed.length, err: failed[0] }));
  toast(msg, null, failed.length ? 12000 : 5000);
}

function initDocOps() {
  $('pv-trash').addEventListener('click', () => trashSelected());
  document.addEventListener('keydown', ev => {
    if (ev.key !== 'Delete' || !State.selected || !canWrite(State.selected)) return;
    if (!$('editor').hidden || document.querySelector('dialog[open]')) return;
    if (ev.target.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(ev.target.tagName)) return;
    if ($('archive-layout').hidden) return;
    trashSelected();
  });
}

// ----------------------------------------------------- title and date

function initMeta() {
  $('pv-meta').addEventListener('click', () => {
    const doc = State.selected;
    if (!doc) return;
    $('pv-meta-title').value = doc.title;
    $('pv-meta-date').value = doc.date || new Date().toISOString().slice(0, 10);
    $('pv-meta-msg').textContent = '';
    $('pv-meta-form').hidden = false;
    $('pv-meta-title').focus();
  });
  $('pv-meta-cancel').addEventListener('click', () => { $('pv-meta-form').hidden = true; });
  $('pv-meta-form').addEventListener('keydown', ev => { if (ev.key === 'Escape') { ev.stopPropagation(); $('pv-meta-form').hidden = true; } });
  $('pv-meta-form').addEventListener('submit', async ev => {
    ev.preventDefault();
    const doc = State.selected;
    try {
      await api(`documents/${doc.id}`, { method: 'PATCH', body: JSON.stringify({
        title: $('pv-meta-title').value, date: $('pv-meta-date').value }) });
      await refreshArchive();
      openPreview(await api(`documents/${doc.id}`));
    } catch (e) {
      $('pv-meta-msg').textContent = e.message;
    }
  });
}

// ------------------------------------------------- document menu (⋯)

function docMenu(anchor, doc) {
  document.querySelector('.fo-menu')?.remove();
  const menu = document.createElement('div');
  menu.className = 'fo-menu';
  menu.setAttribute('role', 'menu');
  const url = `api/documents/${doc.id}/file`;
  const write = canWrite(doc);
  menu.innerHTML =
    (write ? `<button type="button" role="menuitem" data-k="edit">${esc(t('dm.edit'))}</button>` : '') +
    `<a role="menuitem" href="${esc(url)}" target="_blank" rel="noopener">${esc(t('dm.open'))}</a>` +
    `<a role="menuitem" href="${esc(url)}?download=true">${esc(t('dm.download'))}</a>` +
    `<button type="button" role="menuitem" data-k="folder">${esc(t('dm.folder'))}</button>` +
    (write ? `<button type="button" role="menuitem" data-k="alt">${esc(t(isAlt(doc.folder) ? 'alt.doc.back' : 'alt.doc.to'))}</button>` : '') +
    (write ? `<button type="button" role="menuitem" data-k="delete">${esc(t('dm.trash'))}</button>` : '');
  document.body.appendChild(menu);
  const r = anchor.getBoundingClientRect();
  menu.style.left = Math.max(8, Math.min(r.right - menu.offsetWidth, innerWidth - menu.offsetWidth - 8)) + 'px';
  menu.style.top = (r.bottom + 4 + menu.offsetHeight > innerHeight ? r.top - menu.offsetHeight - 4 : r.bottom + 4) + 'px';
  const close = ev => { if (!menu.contains(ev.target)) { menu.remove(); removeEventListener('pointerdown', close, true); } };
  addEventListener('pointerdown', close, true);
  menu.addEventListener('click', ev => {
    const el = ev.target.closest('[role=menuitem]');
    if (!el) return;
    menu.remove();
    removeEventListener('pointerdown', close, true);
    const k = el.dataset.k;
    if (k === 'edit') docDialog(doc);
    else if (k === 'delete') trashSelected(doc);
    else if (k === 'alt') altMove({ ids: [doc.id] }, isAlt(doc.folder));
    else if (k === 'folder') {
      selectFolder(doc.folder || '');
      setTimeout(() => document.querySelector('.tree-row.is-selected')?.scrollIntoView({ block: 'nearest' }), 300);
    }
  });
}

function flatFolders(node, out = []) {
  for (const child of node.children || []) { out.push(child.path); flatFolders(child, out); }
  return out;
}

async function fillFolders(area, current) {
  const sel = $('dm-folder');
  const req = sel.dataset.req = String(Date.now() + Math.random());
  let paths = [];
  try { paths = flatFolders(await api('tree?areas=' + encodeURIComponent(area))); } catch { /* top level only */ }
  if (sel.dataset.req !== req) return;              // the area changed meanwhile
  if (current && !paths.includes(current)) paths.push(current);
  paths.sort((a, b) => a.localeCompare(b, LANG));
  sel.innerHTML = `<option value="">${esc(t('dm.root'))}</option>` +
    paths.map(p => `<option value="${esc(p)}">${esc(p.replaceAll('/', ' › '))}</option>`).join('');
  sel.value = paths.includes(current) ? current : '';
}

async function docDialog(doc) {
  const dlg = $('dm-dlg');
  const writable = State.areas.map(a => a.name).filter(a => a && (State.me.write_areas || []).includes(a));
  const start = { title: doc.title, date: doc.date || new Date().toISOString().slice(0, 10),
                  area: doc.area, folder: doc.folder || '', tags: [...(doc.tags || [])] };
  $('dm-title').value = start.title;
  $('dm-date').value = start.date;
  $('dm-area').innerHTML = writable.map(a => `<option value="${esc(a)}">${esc(areaLabel(a))}</option>`).join('');
  $('dm-area').value = start.area;
  $('dm-area-hint').hidden = true;
  $('dm-msg').textContent = '';
  let tags = start.tags;
  tagEditor($('dm-tags'), tags, async next => { tags = next; return next; });
  // open at once with the current folder, the full list follows
  $('dm-folder').innerHTML = `<option value="${esc(start.folder)}">${esc(start.folder ? start.folder.replaceAll('/', ' › ') : t('dm.root'))}</option>`;
  fillFolders(start.area, start.folder);
  $('dm-area').onchange = async () => {
    const area = $('dm-area').value;
    const hint = $('dm-area-hint');
    hint.hidden = area === start.area;
    hint.textContent = t('dm.area.hint', { area: areaLabel(area) });
    await fillFolders(area, $('dm-folder').value);    // keep the folder if the new area has it too
  };
  $('dm-cancel').onclick = () => dlg.close();
  $('dm-form').onsubmit = async ev => {
    ev.preventDefault();
    const now = { title: $('dm-title').value.trim(), date: $('dm-date').value,
                  area: $('dm-area').value, folder: $('dm-folder').value, tags: $('dm-tags').flush() };
    const same = (a, b) => a.length === b.length && a.every((x, i) => x === b[i]);
    try {
      if (now.title !== start.title || now.date !== start.date) {
        await api(`documents/${doc.id}`, { method: 'PATCH', body: JSON.stringify({ title: now.title, date: now.date }) });
        start.title = now.title; start.date = now.date;           // a later step may fail; don't rename twice
      }
      if (now.area !== start.area || now.folder !== start.folder) {
        await api(`documents/${doc.id}/move`, { method: 'POST', body: JSON.stringify({ folder: now.folder, area: now.area }) });
        start.area = now.area; start.folder = now.folder;
      }
      if (!same(now.tags, start.tags)) {
        await api(`documents/${doc.id}/tags`, { method: 'PUT', body: JSON.stringify({ tags: now.tags }) });
      }
      dlg.close();
      await refreshArchive();
      loadTags();
      if (State.selected && State.selected.id === doc.id) openPreview(await api(`documents/${doc.id}`));
      toast(esc(t('dm.saved', { title: now.title })), null, 3000);
    } catch (e) {
      $('dm-msg').textContent = errText(e);
    }
  };
  dlg.showModal();
  $('dm-title').focus();
}

// ------------------------------------------------------------- trash

async function loadTrash() {
  const { items, days } = await api('trash');
  $('trash-rule').textContent = days ? t('tr.rule', { n: days }) : t('tr.rule0');
  const rows = $('trash-rows');
  rows.innerHTML = '';
  $('trash-empty').hidden = items.length > 0;
  for (const it of items) {
    const tr = document.createElement('tr');
    tr.className = 'fd-table__row';
    const url = 'api/trash/file?path=' + encodeURIComponent(it.trash_path);
    const where = [areaLabel(it.area), it.folder || t('tree.root')].join(' · ');
    tr.innerHTML =
      `<td class="fd-table__cell col-date">${esc(formatDate(it.deleted))}${days ? `<div class="doc-folder">${esc(trashLeft(it.deleted, days))}</div>` : ''}</td>` +
      `<td class="fd-table__cell"><div class="doc-title">${esc(it.title)}</div><div class="doc-folder">${esc(formatDate(it.date))}</div></td>` +
      `<td class="fd-table__cell"><span class="doc-area"><span class="area-dot" style="--dot:${areaColor(it.area)}"></span>${esc(where)}</span></td>` +
      `<td class="fd-table__cell trash-actions"><a class="fd-button fd-button--transparent" target="_blank" rel="noopener" href="${esc(url)}">${esc(t('tr.view'))}</a>` +
      (canWrite({ area: it.area }) ? `<button type="button" class="fd-button">${esc(t('tr.restore'))}</button>` : '') + '</td>';
    const btn = tr.querySelector('button');
    if (btn) btn.addEventListener('click', async () => {
      btn.disabled = true;
      try {
        await api('trash/restore', { method: 'POST', body: JSON.stringify({ trash_path: it.trash_path }) });
        toast(esc(t('tr.restored', { title: it.title, folder: it.folder || t('tree.root') })), null, 5000);
        refreshArchive();
        loadTrash();
      } catch (e) { btn.disabled = false; toast(esc(e.message)); }
    });
    rows.appendChild(tr);
  }
}

// ------------------------------------------------------- possible duplicates

const Dp = { pairs: [], shown: -1, pdfs: [], sync: localStorage.getItem('dpSync') !== '0' };

// two scroll boxes move together (same share of their length, pages may differ in number)
function dpCouple(a, b) {
  let leader = null, release;
  const follow = (from, to) => from.addEventListener('scroll', () => {
    if (!Dp.sync || (leader && leader !== from)) return;
    leader = from;
    const range = from.scrollHeight - from.clientHeight;
    to.scrollTop = range > 0 ? from.scrollTop / range * (to.scrollHeight - to.clientHeight) : 0;
    clearTimeout(release);
    release = setTimeout(() => { leader = null; }, 120);
  }, { passive: true });
  follow(a, b);
  follow(b, a);
}

// the pages of a PDF as pictures in a scroll box (the browser's own viewer cannot be scrolled from here)
async function dpRender(d, box, i) {
  const url = `api/documents/${d.sha256}/file`;
  if (/\.(png|jpe?g|gif|webp)$/i.test(d.path)) { box.innerHTML = `<img src="${url}" alt="${esc(d.title)}">`; return; }
  if (!/\.pdf$/i.test(d.path)) { box.innerHTML = `<p class="set-hint">${esc(t('dp.nopreview'))}</p>`; return; }
  box.innerHTML = `<p class="set-hint">${esc(t('dp.loading'))}</p>`;
  try {
    if (!window.pdfjsLib) {
      window.pdfjsLib = await import('./vendor/pdfjs/pdf.min.mjs');
      pdfjsLib.GlobalWorkerOptions.workerSrc = 'vendor/pdfjs/pdf.worker.min.mjs';
    }
    const res = await fetch(url, { credentials: 'same-origin' });
    if (res.status === 404) {                       // deleted or moved meanwhile: the list follows
      box.innerHTML = `<p class="set-hint">${esc(t('dp.gone'))}</p>`;
      setTimeout(() => { if (Dp.shown === i && !$('doppelpage').hidden) loadDoppel(true); }, 1500);
      return;
    }
    if (!res.ok) throw new Error(res.status + ' ' + res.statusText);
    const pdf = await pdfjsLib.getDocument({
      data: new Uint8Array(await res.arrayBuffer()), isEvalSupported: false,
      standardFontDataUrl: new URL('vendor/pdfjs/standard_fonts/', location.href).href,
    }).promise;
    Dp.pdfs.push(pdf);
    if (Dp.shown !== i) return;
    box.innerHTML = '';
    const width = Math.max(200, box.clientWidth - 16);
    const dpr = window.devicePixelRatio || 1;
    for (let n = 1; n <= Math.min(pdf.numPages, 30); n++) {
      const page = await pdf.getPage(n);
      if (Dp.shown !== i) return;
      const vp = page.getViewport({ scale: width / page.getViewport({ scale: 1 }).width });
      const canvas = document.createElement('canvas');
      canvas.width = Math.floor(vp.width * dpr);
      canvas.height = Math.floor(vp.height * dpr);
      canvas.style.width = Math.floor(vp.width) + 'px';
      box.appendChild(canvas);
      await page.render({ canvasContext: canvas.getContext('2d'), viewport: vp, transform: dpr !== 1 ? [dpr, 0, 0, dpr, 0, 0] : null }).promise;
    }
  } catch (e) {
    box.innerHTML = `<iframe src="${url}#view=FitH" title="${esc(d.title)}"></iframe>`;   // as before
  }
}

// the numbers a duplicate is recognised by (as on the server: at least four digits)
function dpNumbers(text) {
  const out = new Set();
  for (const m of (text || '').matchAll(/\d[\d.,/:\-]*\d|\d/g)) {
    const d = m[0].replace(/\D/g, '');
    if (d.length >= 4) out.add(d);
  }
  return out;
}

const dpWord = w => w.toLowerCase().replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu, '');

// the text with every word the other text lacks marked (the order differs from scan to scan)
function dpMarked(text, other) {
  const there = new Set((other || '').split(/\s+/).map(dpWord));
  return (text || '').split(/(\s+)/).map(part => {
    const w = dpWord(part);
    return /\S/.test(part) && w.length > 1 && !there.has(w) ? `<mark>${esc(part)}</mark>` : esc(part);
  }).join('');
}

const dpKey = p => p ? p.a.sha256 + p.b.sha256 : '';

// again = true: something changed while the page is open (live update, a document gone);
// the pair on screen stays if it is still there, otherwise the next one moves up
async function loadDoppel(again = false) {
  const rows = $('doppel-rows');
  const before = again ? Dp.shown : -1;
  const key = again ? dpKey(Dp.pairs[Dp.shown]) : '';
  if (!again) {
    rows.innerHTML = `<p class="set-hint">${esc(t('dp.loading'))}</p>`;
    $('doppel-empty').hidden = true;
    $('dp-detail').hidden = true;
    $('dp-page').classList.remove('is-detail');
  }
  let pairs;
  try {
    ({ pairs } = await api('doppel'));
  } catch (e) { if (!again) rows.innerHTML = ''; toast(esc(e.message)); return; }
  Dp.pairs = pairs.slice();
  const still = key ? Dp.pairs.findIndex(p => dpKey(p) === key) : -1;
  if (still >= 0) { Dp.shown = still; renderDoppelList(); return; }
  Dp.shown = -1;
  renderDoppelList();
  if (!Dp.pairs.length) { showDoppel(-1); return; }
  // a wide screen shows a pair at once; a phone starts with the list (or stays where it was)
  if (before >= 0) showDoppel(Math.min(before, Dp.pairs.length - 1));
  else if (!matchMedia('(max-width: 900px)').matches) showDoppel(0);
}

function renderDoppelList() {
  const rows = $('doppel-rows');
  rows.innerHTML = '';
  $('doppel-empty').hidden = Dp.pairs.length > 0;
  $('dp-page').classList.toggle('is-empty', !Dp.pairs.length);
  Dp.pairs.forEach((p, i) => {
    const row = document.createElement('button');
    row.type = 'button';
    row.className = 'dp-row' + (i === Dp.shown ? ' is-active' : '');
    row.innerHTML = `<span class="tag warn">${esc(p.same_file ? t('dp.samefile') : t('dp.same', { n: Math.round(p.score * 100) }))}</span>` +
      `<span class="doc-title">${esc(p.a.title)}</span><span class="doc-title">${esc(p.b.title)}</span>` +
      `<span class="doc-folder">${esc(areaLabel(p.a.area))} · ${esc(formatDate(p.a.date))} / ${esc(formatDate(p.b.date))}</span>`;
    row.addEventListener('click', () => showDoppel(i));
    rows.appendChild(row);
  });
}

async function showDoppel(i) {
  const p = Dp.pairs[i];
  if (!p) { $('dp-detail').hidden = true; $('dp-page').classList.remove('is-detail'); return; }
  Dp.shown = i;
  renderDoppelList();
  $('dp-page').classList.add('is-detail');
  const detail = $('dp-detail');
  detail.hidden = false;
  $('dp-score').textContent = p.same_file ? t('dp.samefile') : t('dp.same', { n: Math.round(p.score * 100) });
  $('dp-keep').hidden = !canWrite({ area: p.a.area });
  $('dp-summary').textContent = t('dp.loading');
  $('dp-text-a').innerHTML = $('dp-text-b').innerHTML = '';
  const doc = (d, el) => {
    const where = [areaLabel(d.area), d.folder || t('tree.root')].join(' · ');
    const url = `api/documents/${d.sha256}/file`;
    el.innerHTML = `<div class="dp-doc-head"><div class="dp-doc-info"><div class="doc-title">${esc(d.title)}</div>` +
      `<div class="doc-folder">${esc(formatDate(d.date))} · ${esc(where)}</div>` +
      `<div class="mono doc-folder">${esc(d.path.split('/').pop())}</div></div>` +
      `<div class="dp-actions"><a class="fd-button fd-button--transparent" target="_blank" rel="noopener" href="${url}">${esc(t('tr.view'))}</a>` +
      (canWrite({ area: d.area }) ? `<button type="button" class="fd-button" data-trash>${esc(t('dp.trash'))}</button>` : '') +
      `</div></div>` +
      `<div class="dp-scroll"></div>`;
    el.querySelector('[data-trash]')?.addEventListener('click', async ev => {
      ev.target.disabled = true;
      try {
        await api(`documents/${d.id}/trash`, { method: 'POST' });
        toast(esc(t('dp.trashed', { title: d.title })), null, 5000);
        doppelDone(dpKey(p));
        refreshArchive();
      } catch (e) { ev.target.disabled = false; toast(esc(e.message)); }
    });
  };
  doc(p.a, $('dp-doc-a'));
  doc(p.b, $('dp-doc-b'));
  Dp.pdfs.splice(0).forEach(x => x.destroy());
  const [sa, sb] = [$('dp-doc-a'), $('dp-doc-b')].map(el => el.querySelector('.dp-scroll'));
  dpCouple(sa, sb);
  dpRender(p.a, sa, i);
  dpRender(p.b, sb, i);
  $('dp-keep').onclick = async () => {
    try {
      await api('doppel/kein-doppel', { method: 'POST', body: JSON.stringify({ a: p.a.sha256, b: p.b.sha256 }) });
      doppelDone(dpKey(p));
    } catch (e) { toast(esc(e.message)); }
  };
  const text = d => fetch(`api/documents/${d.sha256}/text`, { credentials: 'same-origin', headers: { 'X-Client-Id': CLIENT_ID } })
    .then(r => (r.ok ? r.text() : '')).catch(() => '');
  const [ta, tb] = await Promise.all([text(p.a), text(p.b)]);
  if (Dp.shown !== i) return;                       // another pair was picked meanwhile
  const na = dpNumbers(ta), nb = dpNumbers(tb);
  const both = [...na].filter(n => nb.has(n)).length;
  const onlyA = [...na].filter(n => !nb.has(n)), onlyB = [...nb].filter(n => !na.has(n));
  const list = l => l.length ? l.slice(0, 8).join(', ') + (l.length > 8 ? ' …' : '') : '–';
  $('dp-summary').textContent = t('dp.summary', { both, all: new Set([...na, ...nb]).size, a: list(onlyA), b: list(onlyB) });
  $('dp-text-a').innerHTML = dpMarked(ta, tb);
  $('dp-text-b').innerHTML = dpMarked(tb, ta);
}

// a pair is dealt with: off the list, on to the next one
function doppelDone(key) {
  const i = Dp.pairs.findIndex(p => dpKey(p) === key);
  if (i < 0) return;
  Dp.pairs.splice(i, 1);
  loadStatus();
  if (!Dp.pairs.length) { Dp.shown = -1; renderDoppelList(); showDoppel(-1); return; }
  showDoppel(Math.min(i, Dp.pairs.length - 1));
}

// ------------------------------------------------------- folder menu

// at: {x, y} for a right click or a long press; else the menu opens below the ⋯ button
function folderMenu(anchor, node, at = null) {
  document.querySelector('.fo-menu')?.remove();
  const menu = document.createElement('div');
  menu.className = 'fo-menu';
  menu.setAttribute('role', 'menu');
  const admin = State.me && State.me.is_admin;
  let entries;
  if (node.path === ALT) entries = [['altyears', t('alt.years')]];
  else if (isAlt(node.path)) entries = [['altback', t('alt.fo.back'), !node.count]];
  else {
    entries = !admin ? [] : node.path
      ? [['new', t('fo.new')], ['rename', t('fm.rename')], ['move', t('fm.move')], ['delete', t('fo.delete'), node.count > 0]]
      : [['new', t('fo.newtop')]];
    entries.push(node.path ? ['altto', t('alt.fo.to'), !node.count] : ['altyears', t('alt.years')]);
  }
  menu.innerHTML = entries.map(([k, label, off]) =>
    `<button type="button" role="menuitem" data-k="${k}"${off ? ` disabled${k === 'delete' ? ` title="${esc(t('fo.notempty'))}"` : ''}` : ''}>${esc(label)}</button>`).join('');
  if (!entries.length) return false;
  document.body.appendChild(menu);
  const r = at ? { left: at.x, bottom: at.y - 4 } : anchor.getBoundingClientRect();
  menu.style.left = Math.max(8, Math.min(r.left, innerWidth - menu.offsetWidth - 8)) + 'px';
  menu.style.top = Math.max(8, Math.min(r.bottom + 4, innerHeight - menu.offsetHeight - 8)) + 'px';
  const shut = () => { menu.remove(); removeEventListener('pointerdown', close, true); removeEventListener('keydown', onKey, true); };
  const close = ev => { if (!menu.contains(ev.target)) shut(); };
  const onKey = ev => { if (ev.key === 'Escape') shut(); };
  addEventListener('pointerdown', close, true);
  addEventListener('keydown', onKey, true);
  menu.querySelector('button:not(:disabled)')?.focus();
  menu.addEventListener('click', async ev => {
    const k = ev.target.dataset.k;
    if (!k || ev.target.disabled) return;
    shut();
    if (k === 'altyears') { altDialog(); return; }
    if (k === 'altto') {
      if (!confirm(t('alt.fo.q', { n: node.count, folder: node.path.replaceAll('/', ' › ') }))) return;
      altMove({ folder: node.path, areas: [...State.active].join(',') }, false);
      return;
    }
    if (k === 'altback') { altMove({ folder: node.path, areas: [...State.active].join(',') }, true); return; }
    try {
      if (k === 'new') {
        await newFolderIn(node.path);
        return;
      } else if (k === 'rename' || k === 'move') {
        const parent = node.path.includes('/') ? node.path.slice(0, node.path.lastIndexOf('/') + 1) : '';
        const answer = k === 'rename' ? prompt(t('fm.rename.q'), node.name) : prompt(t('fm.move.q'), node.path);
        if (!answer || !answer.trim()) return;
        const target = k === 'rename' ? parent + answer.trim().replace(/^\/+|\/+$/g, '') : answer.trim();
        if (target === node.path) return;
        const r = await api('folders', { method: 'PATCH', body: JSON.stringify({ old: node.path, new: target }) });
        const swap = p => (p === node.path || p.startsWith(node.path + '/') ? target + p.slice(node.path.length) : p);
        State.open = new Set([...State.open].map(swap));
        if (State.folder === node.path || State.folder.startsWith(node.path + '/')) {
          State.folder = swap(State.folder);
          store.set('folder', State.folder);
        }
        openAncestors(State.folder);
        openAncestors(target);
        saveOpen();
        toast(esc(t('fo.renamed', { rules: r.rules ?? 0 })), null, 5000);
      } else if (k === 'delete') {
        if (!confirm(t('fo.delete.q', { folder: node.path, name: node.path }))) return;
        await api('folders?path=' + encodeURIComponent(node.path), { method: 'DELETE' });
        if (State.folder === node.path || State.folder.startsWith(node.path + '/')) selectFolder('');
      }
      await refreshArchive();
    } catch (e) {
      toast(esc(e.message));
    }
  });
}

async function newFolderIn(parent) {
  const name = prompt(parent ? t('fo.new.q', { folder: parent }) : t('fo.newtop.q'));
  if (!name || !name.trim()) return;
  const path = (parent ? parent + '/' : '') + name.trim().replace(/^\/+|\/+$/g, '');
  try {
    const made = await api('folders', { method: 'POST', body: JSON.stringify({ path }) });
    toast(esc(t('fm.made', { folder: made.path.replaceAll('/', ' › ') })), null, 5000);
    openAncestors(made.path);
    State.open.add(made.path);
    saveOpen();
    await refreshArchive();
  } catch (e) {
    toast(esc(e.message));
  }
}

// touch: holding a finger on an element opens what a right click would (iPad, iPhone)
function longPress(el, fire) {
  let timer = null, start = null, fired = false;
  const cancel = () => { clearTimeout(timer); timer = null; };
  el.addEventListener('pointerdown', ev => {
    if (ev.pointerType === 'mouse') return;
    fired = false;
    start = [ev.clientX, ev.clientY];
    timer = setTimeout(() => { timer = null; fired = true; fire(start[0], start[1]); }, 550);
  });
  el.addEventListener('pointermove', ev => {
    if (timer && Math.hypot(ev.clientX - start[0], ev.clientY - start[1]) > 10) cancel();
  });
  el.addEventListener('pointerup', cancel);
  el.addEventListener('pointercancel', cancel);
  // the finger lifting after a long press is no click on the folder
  el.addEventListener('click', ev => { if (fired) { fired = false; ev.stopImmediatePropagation(); } }, true);
}

// ------------------------------------------------------------ Mappen

async function loadMappen() {
  loadSteuer();
  try { State.mappen = await api('mappen?' + areaParam()); } catch { return; }
  if (State.mappe && !State.mappen.some(m => m.name === State.mappe)) State.mappe = null;
  renderMappen();
}

function renderMappen() {
  const box = $('mappen');
  if (!box) return;
  const list = State.mappen || [];
  box.innerHTML = list.length ? '' : `<p class="mappen-empty">${esc(t('mp.empty'))}</p>`;
  for (const m of list) {
    const row = document.createElement('div');
    row.className = 'tree-row mappe-row' + (State.mappe === m.name ? ' is-selected' : '') + (m.count ? '' : ' is-empty');
    row.style.setProperty('--depth', 0);
    row.setAttribute('role', 'treeitem');
    row.title = areaLabel(m.area);
    row.innerHTML = `<span class="tree-caret">📎</span><span class="tree-name">${esc(m.name)}</span>` +
      `<span class="area-dot" style="--dot:${areaColor(m.area)}"></span>` +
      `<span class="tree-count">${m.count}</span>` +
      (stxYear(m.name)?.vorschlaege ? `<span class="stx-badge" title="${esc(t('stx.props', { n: stxYear(m.name).vorschlaege }))}">${stxYear(m.name).vorschlaege}</span>` : '') +
      `<button type="button" class="tree-menu" aria-label="${esc(t('fo.menu'))}">⋯</button>`;
    row.addEventListener('click', () => selectMappe(m.name));
    const menuBtn = row.querySelector('.tree-menu');
    if (menuBtn) menuBtn.addEventListener('click', ev => { ev.stopPropagation(); mappeMenu(menuBtn, m); });
    mappeDropTarget(row, m);
    box.appendChild(row);
  }
}

function selectMappe(name) {
  State.mappe = name;
  loadSteuerMembers();
  State.tags = new Set([name]);
  State.query = '';
  $('search').value = '';
  $('tree-panel').classList.remove('is-open');
  renderTree();
  renderMappen();
  loadDocs();
}

async function newMappe() {
  const r = await mappeDialog(null);
  if (!r) return;
  await loadMappen();
  selectMappe(r.name);
}

// New or existing Mappe: name and the area it belongs to. Resolves {name} or null.
function mappeDialog(m) {
  const dlg = $('mp-dlg');
  const writable = State.areas.map(a => a.name).filter(a => a && (State.me.write_areas || []).includes(a));
  const preferred = m ? m.area
    : (State.active.size === 1 ? [...State.active][0] : (writable.includes('gemeinsam') ? 'gemeinsam' : writable[0]));
  $('mp-dlg-title').textContent = m ? t('mp.edit') : t('mp.new');
  $('mp-name').value = m ? m.name : '';
  $('mp-area').innerHTML = writable.map(a => `<option value="${esc(a)}">${esc(areaLabel(a))}</option>`).join('');
  $('mp-area').value = writable.includes(preferred) ? preferred : writable[0] || '';
  $('mp-msg').textContent = '';
  return new Promise(resolve => {
    let done = null;
    $('mp-cancel').onclick = () => dlg.close();
    $('mp-form').onsubmit = async ev => {
      ev.preventDefault();
      const name = $('mp-name').value.trim(), area = $('mp-area').value;
      try {
        if (m) {
          await api('mappen', { method: 'PATCH', body: JSON.stringify({ old: m.name, new: name, area }) });
          done = { name };
        } else {
          done = await api('mappen', { method: 'POST', body: JSON.stringify({ name, area }) });
        }
        dlg.close();
      } catch (e) { $('mp-msg').textContent = e.message; }
    };
    dlg.onclose = () => resolve(done);
    dlg.showModal();
    $('mp-name').focus();
  });
}

function mappeDropTarget(row, m) {
  row.addEventListener('dragover', ev => {
    if (!ev.dataTransfer.types.includes(DRAG_TYPE)) return;
    ev.preventDefault();
    ev.dataTransfer.dropEffect = 'link';
    row.classList.add('is-drop');
  });
  row.addEventListener('dragleave', () => row.classList.remove('is-drop'));
  row.addEventListener('drop', async ev => {
    ev.preventDefault();
    row.classList.remove('is-drop');
    let ids = dragIds;
    try { ids = JSON.parse(ev.dataTransfer.getData(DRAG_TYPE)) || ids; } catch { /* keep */ }
    docDragEnd();
    try {
      await api('tags/change', { method: 'POST', body: JSON.stringify({ ids, add: [m.name] }) });
      toast(esc(t('mp.added', { n: ids.length, name: m.name })), null, 4000);
      loadTags();
      loadDocs();
    } catch (e) { toast(esc(e.message)); }
  });
}

function mappeMenu(anchor, m) {
  document.querySelector('.fo-menu')?.remove();
  const menu = document.createElement('div');
  menu.className = 'fo-menu';
  menu.setAttribute('role', 'menu');
  const q = 'api/mappen/download?name=' + encodeURIComponent(m.name);
  menu.innerHTML =
    `<a role="menuitem" href="${esc(q)}&format=zip"${m.count ? '' : ' aria-disabled="true"'}>${esc(t('mp.zip'))}</a>` +
    `<a role="menuitem" href="${esc(q)}&format=pdf"${m.count ? '' : ' aria-disabled="true"'}>${esc(t('mp.pdf'))}</a>` +
    (m.writable ? `<button type="button" role="menuitem" data-k="rename">${esc(t('mp.rename'))}</button>` +
    `<button type="button" role="menuitem" data-k="delete">${esc(t('mp.delete'))}</button>` : '');
  document.body.appendChild(menu);
  const r = anchor.getBoundingClientRect();
  menu.style.left = Math.min(r.left, innerWidth - menu.offsetWidth - 8) + 'px';
  menu.style.top = Math.min(r.bottom + 4, innerHeight - menu.offsetHeight - 8) + 'px';
  const close = ev => { if (!menu.contains(ev.target)) { menu.remove(); removeEventListener('pointerdown', close, true); } };
  addEventListener('pointerdown', close, true);
  menu.addEventListener('click', async ev => {
    const el = ev.target.closest('[role=menuitem]');
    if (!el) return;
    if (el.getAttribute('aria-disabled') === 'true') { ev.preventDefault(); return; }
    menu.remove();
    removeEventListener('pointerdown', close, true);
    const k = el.dataset.k;
    if (!k) return;                 // download links do their own thing
    try {
      if (k === 'rename') {
        const r = await mappeDialog(m);
        if (!r) return;
        if (State.mappe === m.name) { State.mappe = r.name; State.tags = new Set([r.name]); }
      } else if (k === 'delete') {
        if (!confirm(t('mp.delete.q', { name: m.name }))) return;
        await api('mappen?name=' + encodeURIComponent(m.name), { method: 'DELETE' });
        if (State.mappe === m.name) { State.mappe = null; State.tags.clear(); }
      }
      await loadTags();
      loadDocs();
    } catch (e) { toast(esc(e.message)); }
  });
}

function trashLeft(deleted, days) {
  const gone = new Date(deleted + 'T00:00:00');
  gone.setDate(gone.getDate() + days);
  const today = new Date(); today.setHours(0, 0, 0, 0);
  const left = Math.round((gone - today) / 86400000);
  return left > 0 ? t('tr.left', { n: left }) : t('tr.today');
}

// ------------------------------------------------------------ upload

const readB64 = file => new Promise((resolve, reject) => {
  const r = new FileReader();
  r.onload = () => resolve(String(r.result).split(',', 2)[1] || '');
  r.onerror = () => reject(r.error);
  r.readAsDataURL(file);
});

function initUpload() {
  $('ib-upload').addEventListener('click', () => { $('ib-file').value = ''; $('ib-file').click(); });
  $('ib-file').addEventListener('change', async () => {
    const files = [...$('ib-file').files];
    if (!files.length) return;
    const joinable = files.every(f => /\.(pdf|jpe?g|png|heic|heif|tiff?|webp)$/i.test(f.name) || f.type.startsWith('image/'));
    const combine = files.length > 1 && joinable && confirm(t('ib.up.combine.q', { n: files.length }));
    const btn = $('ib-upload');
    btn.disabled = true;
    toast(esc(t('ib.up.busy', { n: files.length })), null, 60000);
    try {
      const payload = { combine, files: [] };
      for (const f of files) {
        // iOS sometimes hands over camera pictures as "image.jpg" without a usable name
        const name = /\.[a-z0-9]+$/i.test(f.name) ? f.name : (f.name || 'Foto') + '.' + ((f.type.split('/')[1] || 'jpg').replace('jpeg', 'jpg'));
        payload.files.push({ name, data: await readB64(f) });
      }
      const r = await api('inbox/upload', { method: 'POST', body: JSON.stringify(payload) });
      toast(esc(t('ib.up.done', { n: r.names.length })), null, 4000);
      $('ib-status').value = 'new';
      setTimeout(async () => {
        await loadInbox();
        const hit = (Inb.data?.items || []).find(i => r.names.includes(i.name));
        if (hit) { Inb.key = hit.key; renderInboxList(); showItem(hit); }
      }, 800);
    } catch (e) {
      toast(esc(errText(e)), null, 10000);
    } finally {
      btn.disabled = false;
    }
  });
}

// ------------------------------------------------------------ Steuer
// A tax case ("Max & Lena") has one Mappe per year. Proposals come from folders, words and the AI;
// a person says yes or no. "Steuer erledigt" closes the year: the Mappe goes, it can come back.

const Stx = { data: null, bereich: {}, current: null };

const stxLabel = id => ((Stx.data?.bereiche || []).find(b => b.id === id) || {}).label || id;

// {fall, jahr, vorschlaege, …} for a Mappe that is an open tax year, else null
function stxYear(name) {
  if (!Stx.data || !name) return null;
  for (const fall of Stx.data.faelle) {
    for (const y of fall.jahre) {
      if (y.status === 'offen' && y.mappe === name) return { ...y, fall };
    }
  }
  return null;
}

async function loadSteuer() {
  try { Stx.data = await api('steuer'); } catch { return; }
  renderMappen();
  if (State.mappe && stxYear(State.mappe)) renderSteuerActions(!State.query.trim());
}

async function loadSteuerMembers() {
  const sy = stxYear(State.mappe);
  if (!sy) return;
  try {
    const r = await api(`steuer/dokumente?fall=${encodeURIComponent(sy.fall.id)}&jahr=${sy.jahr}`);
    Stx.bereich = Object.fromEntries(r.items.map(d => [d.sha256, d.bereich]));
    renderList();
  } catch { /* the list works without */ }
}

function stxBereichSelect(current, writable) {
  const opts = (Stx.data?.bereiche || []).map(b =>
    `<option value="${esc(b.id)}"${b.id === current ? ' selected' : ''}>${esc(b.label)}</option>`).join('');
  return `<select class="stx-bereich"${writable ? '' : ' disabled'} aria-label="${esc(t('col.area'))}">${opts}</select>`;
}

function renderSteuerActions(inMappe) {
  const sy = inMappe ? stxYear(State.mappe) : null;
  $('steuer-props').hidden = !sy || !sy.fall.writable;
  $('steuer-done').hidden = !sy || !sy.fall.writable;
  if (sy) $('steuer-props').textContent = sy.vorschlaege ? t('stx.props', { n: sy.vorschlaege }) : t('stx.props0');
}

function initSteuer() {
  $('steuer-props').addEventListener('click', () => { const sy = stxYear(State.mappe); if (sy) openSteuerDialog(sy); });
  $('steuer-done').addEventListener('click', steuerDone);
  $('stx-close').addEventListener('click', () => $('stx-dlg').close());
  $('stx-dlg').addEventListener('close', async () => { await loadSteuer(); await loadMappen(); loadSteuerMembers(); loadDocs(); });
  $('stx-all').addEventListener('click', async () => {
    const ids = (Stx.current?.items || []).map(d => d.id);
    if (ids.length) await stxDecide(ids, 'ja');
  });
  $('stx-ai').addEventListener('click', stxAskAI);
  $('stx-add').addEventListener('click', () => { stxReadForm(); Stx.form.push({ name: '', areas: [] }); renderSteuerForm(); });
  $('stx-save').addEventListener('click', saveSteuerSettings);
}

async function steuerDone() {
  const sy = stxYear(State.mappe);
  if (!sy || !confirm(t('stx.done.q', { year: sy.jahr, name: sy.fall.name }))) return;
  try {
    await api('steuer/abschliessen', { method: 'POST', body: JSON.stringify({ fall: sy.fall.id, jahr: sy.jahr }) });
    toast(esc(t('stx.done.ok', { year: sy.jahr })), null, 4000);
    State.tags.delete(State.mappe);
    State.mappe = null;
    await loadSteuer();
    await loadMappen();
    loadTags();
    loadDocs();
  } catch (e) { toast(esc(e.message)); }
}

async function openSteuerDialog(sy) {
  Stx.current = { fall: sy.fall, jahr: sy.jahr, items: [], declined: [] };
  $('stx-dlg-title').textContent = t('stx.dlg.title', { name: sy.mappe });
  $('stx-dlg-msg').textContent = '';
  $('stx-ai').hidden = !Stx.data?.ki;
  await stxLoadProposals();
  $('stx-dlg').showModal();
}

async function stxLoadProposals() {
  const c = Stx.current;
  try {
    const r = await api(`steuer/vorschlaege?fall=${encodeURIComponent(c.fall.id)}&jahr=${c.jahr}`);
    c.items = r.items;
    c.declined = r.abgelehnt;
  } catch (e) { $('stx-dlg-msg').textContent = e.message; return; }
  renderSteuerDialog();
}

function renderSteuerDialog() {
  const c = Stx.current;
  const others = (Stx.data?.faelle || []).filter(f => f.id !== c.fall.id && f.writable);
  const list = $('stx-list');
  list.innerHTML = c.items.length ? '' : `<p class="set-hint">${esc(t('stx.none'))}</p>`;
  $('stx-all').disabled = !c.items.length;
  let last = null;
  for (const d of c.items.slice().sort((a, b) => stxOrder(a.bereich) - stxOrder(b.bereich) || (a.date || '').localeCompare(b.date || ''))) {
    if (d.bereich !== last) {
      last = d.bereich;
      const h = document.createElement('h5');
      h.className = 'stx-group';
      h.textContent = stxLabel(d.bereich);
      list.appendChild(h);
    }
    const row = document.createElement('div');
    row.className = 'stx-row';
    row.innerHTML =
      `<span class="stx-date">${esc(formatDate(d.date))}</span>` +
      `<span class="stx-main"><a href="api/documents/${esc(d.id)}/file" target="_blank" rel="noopener">${esc(d.title)}</a>` +
      `<span class="stx-sub">${esc(areaLabel(d.area))} · ${esc((d.folder || '').replaceAll('/', ' › '))} · ` +
      `${esc(t('stx.src.' + d.quelle))}${d.grund ? ': ' + esc(d.grund) : ''}</span></span>` +
      stxBereichSelect(d.bereich, true) +
      (others.length ? `<select class="stx-to" aria-label="${esc(t('stx.to'))}"><option value="">${esc(c.fall.name)}</option>` +
        others.map(f => `<option value="${esc(f.id)}">${esc(f.name)}</option>`).join('') + '</select>' : '') +
      `<button type="button" class="fd-button stx-yes">${esc(t('stx.yes'))}</button>` +
      `<button type="button" class="fd-button fd-button--transparent stx-no">${esc(t('stx.no'))}</button>`;
    const bsel = row.querySelector('.stx-bereich');
    bsel.addEventListener('change', () => { d.bereich = bsel.value; });
    const to = row.querySelector('.stx-to');
    row.querySelector('.stx-yes').addEventListener('click', () => stxDecide([d.id], 'ja', d.bereich, to?.value || null));
    row.querySelector('.stx-no').addEventListener('click', () => stxDecide([d.id], 'nein'));
    list.appendChild(row);
  }
  const dec = $('stx-declined');
  $('stx-declined-box').hidden = !c.declined.length;
  dec.innerHTML = '';
  for (const d of c.declined) {
    const row = document.createElement('div');
    row.className = 'stx-row';
    row.innerHTML = `<span class="stx-date">${esc(formatDate(d.date))}</span>` +
      `<span class="stx-main"><a href="api/documents/${esc(d.id)}/file" target="_blank" rel="noopener">${esc(d.title)}</a></span>` +
      `<button type="button" class="fd-button fd-button--transparent">${esc(t('stx.undo'))}</button>`;
    row.querySelector('button').addEventListener('click', () => stxDecide([d.id], 'offen'));
    dec.appendChild(row);
  }
}

function stxOrder(id) {
  const i = (Stx.data?.bereiche || []).findIndex(b => b.id === id);
  return i < 0 ? 99 : i;
}

async function stxDecide(ids, status, bereich = null, toFall = null) {
  const c = Stx.current;
  try {
    if (status === 'ja' && !bereich && ids.length > 1) {
      // "accept all": every document keeps the Bereich shown for it
      const groups = {};
      for (const d of c.items.filter(x => ids.includes(x.id))) (groups[d.bereich] ||= []).push(d.id);
      for (const [b, g] of Object.entries(groups)) {
        await api('steuer/entscheiden', { method: 'POST', body: JSON.stringify({ fall: c.fall.id, jahr: c.jahr, ids: g, status, bereich: b }) });
      }
    } else {
      await api('steuer/entscheiden', { method: 'POST', body: JSON.stringify({
        fall: c.fall.id, jahr: c.jahr, ids, status, bereich: status === 'ja' ? bereich : null, to_fall: toFall || null }) });
    }
  } catch (e) { $('stx-dlg-msg').textContent = e.message; return; }
  await stxLoadProposals();
}

async function stxAskAI() {
  const c = Stx.current;
  const btn = $('stx-ai');
  btn.disabled = true;
  $('stx-dlg-msg').textContent = t('stx.ai.busy');
  try {
    const r = await api('steuer/ki', { method: 'POST', body: JSON.stringify({ fall: c.fall.id, jahr: c.jahr }) });
    $('stx-dlg-msg').textContent = t('stx.ai.done', { n: r.geprueft, neu: r.neu }) + (r.offen ? t('stx.ai.more', { offen: r.offen }) : '');
    await stxLoadProposals();
  } catch (e) { $('stx-dlg-msg').textContent = e.message; }
  btn.disabled = false;
}

// ---- Settings → Steuer

async function loadSteuerSettings() {
  try { Stx.data = await api('steuer'); } catch (e) { $('stx-msg').textContent = e.message; return; }
  Stx.form = Stx.data.faelle.map(f => ({ id: f.id, name: f.name, areas: [...f.areas], area: f.area }));
  $('stx-ki').checked = !!Stx.data.ki;
  $('stx-msg').textContent = '';
  renderSteuerForm();
  renderSteuerClosed();
}

function renderSteuerForm() {
  const areas = State.areas.map(a => a.name).filter(Boolean);
  const box = $('stx-faelle');
  box.innerHTML = '';
  Stx.form.forEach((f, i) => {
    const div = document.createElement('div');
    div.className = 'stx-fall';
    div.dataset.i = i;
    div.innerHTML =
      `<label class="fd-form-label">${esc(t('stx.name'))}</label>` +
      `<input class="fd-input stx-fname" maxlength="25" value="${esc(f.name)}" placeholder="${esc(t('stx.name.ph'))}">` +
      `<label class="fd-form-label">${esc(t('stx.areas'))}</label>` +
      `<div class="stx-areas">${areas.map(a => `<label><input type="checkbox" value="${esc(a)}"${f.areas.includes(a) ? ' checked' : ''}> ${esc(areaLabel(a))}</label>`).join('')}</div>` +
      `<label class="fd-form-label">${esc(t('stx.owner'))}</label>` +
      `<select class="fd-input set-select stx-owner">${f.areas.map(a => `<option value="${esc(a)}"${a === f.area ? ' selected' : ''}>${esc(areaLabel(a))}</option>`).join('')}</select>` +
      `<button type="button" class="fd-button fd-button--transparent stx-remove">${esc(t('stx.remove'))}</button>` +
      (f.id ? stxYearRow(f.id) : '');
    div.querySelectorAll('.stx-areas input').forEach(cb => cb.addEventListener('change', () => { stxReadForm(); renderSteuerForm(); }));
    div.querySelector('.stx-addyear')?.addEventListener('click', () => stxAddYear(f.id, div.querySelector('.stx-year').value));
    div.querySelector('.stx-remove').addEventListener('click', () => { stxReadForm(); Stx.form.splice(i, 1); renderSteuerForm(); });
    box.appendChild(div);
  });
}

// A saved case can open another year: next year's first receipt, or an earlier return.
function stxYearRow(fid) {
  const now = new Date().getFullYear();
  const open = ((Stx.data.faelle.find(x => x.id === fid) || {}).jahre || [])
    .filter(y => y.status === 'offen').map(y => y.jahr).sort();
  return `<label class="fd-form-label">${esc(t('stx.addyear'))}</label>` +
    `<div class="stx-addyear-row"><input class="fd-input stx-year" type="number" min="${now - 10}" max="${now + 1}" value="${now + 1}">` +
    `<button type="button" class="fd-button fd-button--transparent stx-addyear">${esc(t('stx.addyear.btn'))}</button>` +
    (open.length ? `<span class="set-hint">${esc(t('stx.addyear.open', { years: open.join(', ') }))}</span>` : '') + `</div>`;
}

async function stxAddYear(fid, value) {
  try {
    const r = await api('steuer/jahr', { method: 'POST', body: JSON.stringify({ fall: fid, jahr: +value }) });
    toast(esc(t('stx.addyear.ok', { name: r.mappe })), null, 3000);
    stxReadForm();
    const form = Stx.form;
    await loadSteuerSettings();
    Stx.form = form;          // keep what was typed but not saved yet
    renderSteuerForm();
    loadMappen();
  } catch (e) { setMsg($('stx-msg'), e.message, false); }
}

function stxReadForm() {
  document.querySelectorAll('#stx-faelle .stx-fall').forEach(div => {
    const f = Stx.form[+div.dataset.i];
    f.name = div.querySelector('.stx-fname').value.trim();
    f.areas = [...div.querySelectorAll('.stx-areas input:checked')].map(cb => cb.value);
    const owner = div.querySelector('.stx-owner').value;
    f.area = f.areas.includes(owner) ? owner : f.areas[0];
  });
}

async function saveSteuerSettings() {
  stxReadForm();
  try {
    Stx.data = await api('steuer', { method: 'PUT', body: JSON.stringify({ faelle: Stx.form, ki: $('stx-ki').checked }) });
    setMsg($('stx-msg'), t('stx.saved'), true);
    await loadSteuerSettings();
    loadMappen();
  } catch (e) { setMsg($('stx-msg'), e.message, false); }
}

function renderSteuerClosed() {
  const box = $('stx-closed');
  const rows = [];
  for (const f of Stx.data.faelle) for (const y of f.jahre) if (y.status !== 'offen') rows.push({ f, y });
  box.innerHTML = rows.length ? '' : `<p class="set-hint">${esc(t('stx.closed.none'))}</p>`;
  for (const { f, y } of rows) {
    const row = document.createElement('div');
    row.className = 'stx-row';
    row.innerHTML = `<span class="stx-main">${esc(t('stx.closed.line', { year: y.jahr, name: f.name, n: y.count, date: formatDate(y.closed) }))}</span>` +
      (f.writable ? `<button type="button" class="fd-button fd-button--transparent">${esc(t('stx.reopen'))}</button>` : '');
    row.querySelector('button')?.addEventListener('click', async () => {
      try {
        await api('steuer/zurueckholen', { method: 'POST', body: JSON.stringify({ fall: f.id, jahr: y.jahr }) });
        toast(esc(t('stx.reopened')), null, 3000);
        await loadSteuerSettings();
        loadMappen();
      } catch (e) { toast(esc(e.message)); }
    });
    box.appendChild(row);
  }
}

// ------------------------------------------------------- Aufstellung

const Auf = { name: '', table: null, filter: '' };

function aufMoney(value) {
  return Number(value).toLocaleString(LANG, { style: 'currency', currency: 'EUR' });
}

async function openAufstellung() {
  Auf.name = State.mappe;
  Auf.filter = '';
  $('auf-dlg-title').textContent = t('auf.title', { name: Auf.name });
  $('auf-csv').href = 'api/mappen/aufstellung?format=csv&name=' + encodeURIComponent(Auf.name);
  $('auf-msg').textContent = '';
  $('auf-table').innerHTML = '';
  if (!$('auf-dlg').open) $('auf-dlg').showModal();
  await aufLoad();
}

async function aufLoad() {
  try {
    Auf.table = await api('mappen/aufstellung?name=' + encodeURIComponent(Auf.name));
  } catch (e) {
    setMsg($('auf-msg'), e.message, false);
    return;
  }
  const tags = [...new Set(Auf.table.zeilen.flatMap(r => r.tags))].sort((a, b) => a.localeCompare(b, LANG));
  const opts = [['', t('auf.all')], ...tags.flatMap(tag => [['+' + tag, t('auf.with', { tag })], ['-' + tag, t('auf.without', { tag })]])];
  if (!opts.some(([v]) => v === Auf.filter)) Auf.filter = '';
  $('auf-filter').innerHTML = opts.map(([v, l]) => `<option value="${esc(v)}"${v === Auf.filter ? ' selected' : ''}>${esc(l)}</option>`).join('');
  $('auf-filter').hidden = !tags.length;
  aufRender();
}

function aufRender() {
  const tb = Auf.table;
  const f = Auf.filter;
  const rows = tb.zeilen.filter(r => !f || (f[0] === '+') === r.tags.includes(f.slice(1)));
  const cols = tb.spalten;
  const missing = tb.zeilen.filter(r => !Object.keys(r.werte).length).length;
  const ki = $('auf-ki');
  ki.hidden = !(missing && State.status && State.status.ai && tb.writable !== false);
  ki.textContent = t('auf.ki', { n: missing });
  $('auf-empty').hidden = !!tb.zeilen.length && !!cols.length;
  $('auf-empty').textContent = tb.zeilen.length ? t('auf.nocols') : t('auf.empty');
  $('auf-csv').hidden = !tb.zeilen.length;
  if (!tb.zeilen.length) { $('auf-table').innerHTML = ''; return; }
  const cell = (c, r) => {
    const value = r.werte[c.name];
    if (!value) return `<td${c.typ === 'betrag' ? ' class="auf-num"' : ''}></td>`;
    const cls = [c.typ === 'betrag' ? 'auf-num' : c.typ === 'datum' ? 'auf-date' : '', r.ki.includes(c.name) ? 'auf-ki' : ''].filter(Boolean).join(' ');
    return `<td${cls ? ` class="${cls}"` : ''}${r.ki.includes(c.name) ? ` title="${esc(t('auf.ki.tip'))}"` : ''}>${esc(fldText(c, value))}</td>`;
  };
  const head = `<thead><tr><th>${esc(t('auf.date'))}</th><th>${esc(t('auf.doc'))}</th>` +
    cols.map(c => `<th${c.typ === 'betrag' ? ' class="auf-num"' : ''}>${esc(c.label)}</th>`).join('') + '</tr></thead>';
  const body = '<tbody>' + rows.map(r => `<tr data-id="${esc(r.id)}"><td class="auf-date">${esc(formatDate(r.date))}</td>` +
    `<td>${esc(r.title)}${Object.keys(r.werte).length ? '' : ` <span class="auf-none">(${esc(t('auf.nofields'))})</span>`}</td>` +
    cols.map(c => cell(c, r)).join('') + '</tr>').join('') + '</tbody>';
  let foot = '';
  const money = cols.filter(c => c.typ === 'betrag');
  if (money.length) {
    const sums = money.map(c => {
      const vals = rows.map(r => r.werte[c.name]).filter(Boolean);
      // cents as whole numbers, so 25 invoices add up exactly
      const cents = vals.reduce((s, v) => s + Math.round(Number(v) * 100), 0);
      return { c, text: aufMoney(cents / 100), n: vals.length };
    });
    const n = Math.min(...sums.map(s => s.n));
    const label = n < rows.length ? t('auf.sum.n', { n, m: rows.length }) : t('auf.sum');
    foot = `<tfoot><tr><td></td><td>${esc(label)}</td>` + cols.map(c => {
      const s = sums.find(x => x.c === c);
      return s ? `<td class="auf-num">${esc(s.text)}</td>` : '<td></td>';
    }).join('') + '</tr></tfoot>';
  }
  $('auf-table').innerHTML = head + body + foot;
}

async function aufFillAI() {
  const todo = Auf.table.zeilen.filter(r => !Object.keys(r.werte).length);
  if (!todo.length || !confirm(t('auf.ki.ask', { n: todo.length }))) return;
  const btn = $('auf-ki');
  btn.disabled = true;
  let done = 0, failed = 0, last = '';
  for (const [i, r] of todo.entries()) {
    if (!$('auf-dlg').open) break;
    $('auf-msg').textContent = t('auf.ki.busy', { i: i + 1, n: todo.length });
    try {
      const res = await api(`documents/${r.id}/felder/ki`, { method: 'POST' });
      if (res.found) done++;
    } catch (e) { failed++; last = e.message; }
  }
  btn.disabled = false;
  await aufLoad();
  setMsg($('auf-msg'), t('auf.ki.done', { n: done }) + (failed ? ' ' + t('auf.ki.fail', { n: failed, err: last }) : ''), !failed);
}

function initAufstellung() {
  $('mappe-auf').addEventListener('click', openAufstellung);
  $('auf-close').addEventListener('click', () => $('auf-dlg').close());
  $('auf-filter').addEventListener('change', () => { Auf.filter = $('auf-filter').value; aufRender(); });
  $('auf-ki').addEventListener('click', aufFillAI);
  $('auf-table').addEventListener('click', async ev => {
    const tr = ev.target.closest('tbody tr[data-id]');
    if (!tr) return;
    $('auf-dlg').close();
    try { openPreview(await api('documents/' + tr.dataset.id)); } catch (e) { toast(esc(e.message)); }
  });
}
