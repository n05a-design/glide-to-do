# Glide M3.4 – Kontrollierte Ausrollplanung der Gestaltungsrollen

Stand: 26.12.2026 · Glide 1.4.2, System V1.141.40 · **In Umsetzung.** M3.4.1 und M3.4.2 sind in 1.4.1 veröffentlicht. M3.4.2b und M3.4.3 sind in 1.4.2 umgesetzt, die persönliche Mac-Restabnahme auf `bb57b79e` ist bestätigt. M3.4.4 ist über #313 und #319 integriert. R13 bis R16 und der Versionswechsel auf 1.4.3 stehen aus. Grundlagen: M3.1-Inventar (`Glide_M3_1_Designinventar.md`), Rollenreferenz (26 Rollen), Referenzstandard Formulardialoge, Pilotbericht.

## 1. Ausgangslage (gezählt, nicht geschätzt)

Statische Zählung über `app.pyw` (AST, 19.12.2026): **55 Funktionen, die einen Dialog anlegen** (`_new_dialog`, `create_dialog`, `_daily_dialog`), mit **612 von 1290** Abstandsargumenten (396 davon Literalzahlen). Die Schnellerfassung (21 Argumente, 17 über Rollen) ist der einzige migrierte Dialog. Die übrigen 678 Argumente liegen außerhalb von Dialogfunktionen (Hauptansichten, Zeilen, Werkzeugleisten, Startseite). Gemeinsame Hilfen und ihre Aufrufzahlen: `_make_dialog_button` 246, `_make_field_label` 64, `_make_option_menu` 43, `_make_field` 42, `_center_dialog` 56, `_new_dialog` 31, `_daily_dialog` 9, `_dialog_scrollbar` 7, `_capture_text_field` 6.

Nachzählung auf V1.141.23 (25.12.2026): 53 Dialogfunktionen mit 590 von 1293 Argumenten (366 Literale), 703 außerhalb. `_make_dialog_button` 243, `_make_field_label` 63, `_make_option_menu` 42, `_make_field` 42, `_center_dialog` 56, `_new_dialog` 30, `_daily_dialog` 8, `_dialog_scrollbar` 6, `_capture_text_field` 5.

Nicht migriert wird alles aus `EXCLUDED` (Nullabstände, Zeichen-/Kalenderkoordinaten, native Geometrie, berechnete Breiten, Fachmaße, Seitenleiste D113, Startseiten-Spaltenschwellen). Es gibt **keine globale Ersetzung**: jedes Paket ist ein eigener Zweig mit eigenem Nachweis.

## 2. Gemeinsame Regeln für jedes Paket

- Nur Abstände/Maße, die eine Rolle bedeutungsgleich abdeckt; sonst bleibt der Wert und bekommt höchstens einen Ausnahmevermerk. Keine neue Rolle ohne Bedarf in mindestens zwei Ansichten.
- Toleranzen bei 100 % (nur gleiche Plattform vergleichbar): ungewollte Abweichung ≤ 2 px je Kante, bewusst vereinheitlichter Abstand ≤ 4 px je Rolle; größere, gewollte Änderungen einzeln begründen und zeigen.
- Nicht zulässig: abgeschnittener Text, Überlappung, unerreichbare Bedienelemente, ungewollter Bildlauf, schlechtere Mindestgröße, kleinere Trefferflächen, schlechtere Fokusreihenfolge, geänderte Funktionsreihenfolge, Rückschritte bei D112/D113.
- Vorgehen je Dialog: Vorher-Messung (`pilot_geometrie.py`-Ablauf, synthetische Daten) → Umstellung über eine rollenbasierte Layoutfunktion in `ui_design.py` (**kein** neues `ListApp`-Methodenbudget, WA-50) → Nachher-Messung → Vergleich → gezielte Tests.
- Gemeinsame Hilfsfunktionen (z. B. Standardabstand von `_capture_text_field`) werden **nicht** global verändert, sondern je Dialog über Parameter angesteuert, bis das Paket M3.4.3 sie freigibt.
- Versionierung nach D104: nur tatsächlich geänderte Komponenten (Shell/Bento nur bei API-Änderung; App erst mit einer Freigabe).
- Rückkehr je Paket: ein Zweig, wenige Commits, nur Layoutparameter; Zurücknehmen = `git revert` des Paketmerges, keine Datenmigration, keine Formatänderung.

## 3. Pakete

### M3.4.1 – Formulardialoge ähnlicher Struktur (12 Dialoge, 136 Abstandsargumente, 87 Literale)
- **Module/Funktionen:** `create_container_dialog`, `edit_task_field`, `themed_input_dialog`, `themed_choice_dialog`, `themed_due_dialog`, `ask_template_fields`, `show_journal_filter_dialog`, `show_daily_hint_settings`, `show_table_columns_dialog`, `show_exchange_spec_dialog`, `themed_page_details_dialog`, `SavedFilters.edit_dialog` (alle `app.pyw`).
- **Gestaltungsprobleme (zu messen, nicht unterstellt):** abweichende Beschriftungs-/Feldabstände (z. B. `(10, 5)` in `_capture_text_field` statt 6/6), uneinheitliche Innenränder, Aktionsleisten mit eigenem `padx/pady`; Kleinfenster ohne Bildlauf, sofern nicht vorhanden (Befund der Schnellerfassung auf Übertragbarkeit prüfen).
- **Rollen:** `inset.dialog`, `space.tight`, `space.group`, `space.control`, `type.section`, `control.dialog`, `border.hairline`.
- **Erwartete Verbesserung:** gleiche Textachsen und Abstände in allen Formularen; bei Bedarf Bildlauf im kleinsten Bereich.
- **Risiken:** gemeinsame Hilfsfunktionen mit vielen Aufrufern; Texte in EN länger; Dialoge mit eigener Mindestgröße.
- **Tests:** vorhandene Dialogsuiten des Bereichs, pro Dialog Geometrievergleich DE/EN, hell/dunkel, Schriftstufe groß, kleinste Größe; Vertrags- und Importtests (T409, Shell-Importregel); Lieferparität; WA-50.
- **Abnahme:** Toleranzen aus Abschnitt 2 eingehalten, Referenzstandard erfüllt oder begründet abweichend, Inhaber nimmt Bildserie ab.
- **Rückkehr:** Revert des Paketmerges.

### M3.4.2 – Verwaltungs-, Austausch- und Informationsdialoge (26 Dialoge, 305 Argumente, 221 Literale)
- **Funktionen (Auswahl):** Datensicherheit/Speicherstatus, Handbuch, Tastenkürzel, Verlauf, Sicherungskatalog/-vergleich, Verwendungsorte, Label-Verwaltung, Startseiten-Kacheln, Austausch Export/Import/Patch, CSV-/ICS-Import, Kalenderexport, Druck, Notion-Vorschau, App-Sicherung, Erinnerungen, Komponentengalerie, Vorlagenvorschau, Tagesentlastung, Besetztkalender, Auswahl- und Meldungsdialoge. Die Einstellungen selbst liegen in `glide_bento/settings_view.py` (Bento) und werden nur über die Projektion berührt.
- **Probleme:** tabellen- und textlastige Dialoge mit eigenem Bildlauf und eigenen Rändern; heterogene Aktionsleisten.
- **Rollen:** wie M3.4.1 plus `space.section`, `type.body/small/caption`, `row.compact`.
- **Verbesserung:** einheitliche Ränder, Titel- und Aktionsleiste.
- **Risiken:** Tabellenbreiten (`EXCLUDED: computed_widths`), Austausch-/Importdialoge sind funktionskritisch; viele eigene Mindestgrößen.
- **Tests/Nachweis/Abnahme/Rückkehr:** wie M3.4.1; zusätzlich Import/Export-Abläufe der Suiten unverändert grün. Aufteilung in drei Teilpakete (Verwaltung, Austausch, Info) empfohlen, je ein PR.

### M3.4.2b – komplexe Masken
**Umgesetzt in System V1.141.23 (25.12.2026), native Restbefunde auf Mac und Windows nachgeprüft, persönliche Mac-Restabnahme 1.4.2 bestätigt, Windows offen.** Ausgangsmessung 19.12.2026: 16 Funktionen, 150 Argumente. Geprüft sind 22 Zustände, jeder in natürlicher und in kleinster Größe, bei 100 % DE, 150 % DE und EN, 200 % DE, auf 1280 × 720 und 960 × 540, dort auch mit sehr großer Schrift (`tests/tools/dialog_messung.py --masken`, Linux/Tk 8.6, künstliche Daten).

**Soll für alle Masken:** Aktionsleiste immer sichtbar und rechtsbündig, Inhalt scrollt, Texte brechen um statt abzuschneiden, Felder einer Zeile beginnen auf einer Achse, der Bildlauf folgt dem Tastaturfokus. Funktionen, Feldreihenfolge, Fehlerprüfung, Abbruch und Übernahme bleiben gleich. Abstände wurden nur dort geändert, wo ein Mangel gemessen ist.

| Maske | Gemessen vorher | Änderung und Grund | Rest |
|---|---|---|---|
| Punkt anlegen/bearbeiten, fünf Reiter (`item_form_dialog`) | Bei 200 % bis 474 px gekürzte Beziehungstexte und bis 256 px gekürzte Erläuterungen; Knopf „Entfernen“ schrumpft auf „E…“; Kalenderknopf im Planungsblock auf wenige Pixel; Mindestbreite wächst auf 772 px | Eigener Bildlauf durch `form_dialog.build` ersetzt; Erläuterungen brechen um; Planungsblock nutzt die volle Breite auf der Achse der Fälligkeit; „Entfernen“ hat Vorrang vor dem Text; die Uhrzeit rückt unter das Datum, wenn die Zeile nicht reicht | – |
| Bearbeitungstag und Aufwand (`set_planning_selected`) | 200 %, Mindestgröße: Aktionsleiste nicht erreichbar, Hinweis 59 px gekürzt | `form_dialog.build`; Aktionen rechtsbündig wie in allen Formularen | – |
| Inhalte anheften (`choose_cards`) | Aktionsleiste bei 200 % 32 px über den Rand, auf 960 × 540 nicht sichtbar | `keep_below`: Die Liste gibt nach, nicht die Aktionen | – |
| Eigener Auftrag (`edit_exchange_recipe`) | 200 %: Anweisungsfeld 22 px hoch, Fehlertext und Aktionen fehlen; doppelte Feldrahmen | `form_dialog.build`; Fehlermeldung steht in der festen Leiste; ein Rahmen je Feld | – |
| Vorlage bearbeiten (`TemplateDraft.edit`) | 960 × 540: Baum 32 px hoch, untere Aktionen angeschnitten | `form_dialog.build`; Baum behält fünf Zeilen | – |
| Pixelsymbol (`page_icon_dialog`) | Aktionsleiste ab 150 % in der Mindestgröße nicht sichtbar | `keep_below` | Statuszeile endet am Rand. Bei wenig Höhe stehen die Werkzeuge seit V1.141.24 in zwei Spalten. Zeichenfläche und Raster sind geschützt |
| Projektübersicht (`show_project_dashboard`) | Kein Bildlauf: bei 200 % 12 Bestandteile, auf 960 × 540 ebenso viele nicht erreichbar | `form_dialog.build` | Tabelle und Diagramme bei großer Schrift: mit M3.4.3 behoben |
| Tageshinweise und die übrigen Tagesdialoge (`_daily_dialog`, 8 Aufrufer) | Eigener Bildlauf neben `form_dialog.build` | Auf dasselbe Gerüst gelegt; Öffnungshöhe von „Tag entlasten“ bleibt begrenzt | – |
| Seite wiederherstellen | Vorschau drückt die Aktionen aus dem Bild | Vorschau mit zehn Zeilen, dehnbar | – |
| Filterverwaltung, Gesamtausgabe, Bildfolge, Bildfolgenvorschau, Zeichenfarbe, Symbolvorschau, Zeichnung übernehmen | Unter Linux keine Befunde; unter Windows auf 960 × 540 fehlten die Aktionen der Zeichenfarbe | Zeichendialoge seit V1.141.24 auf `form_dialog.build`, übrige unverändert | Zeichen- und Animationsgeometrie geschützt |

- **Einordnung (§ Framework).** D: Die Masken und ihr Gerüst `form_dialog.py` liegen im Glide-Host. C: Gerüst, Umbruchhilfen und die nutzbare Bildschirmfläche sind Kandidaten für die Shell (M3.4.3, Etappe B). B: die Spaltenbreiten der Bento-Tabelle.
- **Regression.** `test_dialoge_m342.py` misst alle Masken in sieben Läufen; Ausnahmen stehen dort einzeln mit Grund. `test_hauptfenster142.py` prüft, dass Tab jedes Bedienelement der Punktmaske in den sichtbaren Bereich holt. `test_tag3390.py` prüft weiter die Öffnungshöhe der Tagesentlastung.
- **Offen.** Lauf auf Windows und macOS, persönliche Abnahme.

### M3.4.3 – Gemeinsame Komponenten und Hilfen
**Umgesetzt in System V1.141.24 (25.12.2026) mit Shell 0.24.0 und Bento 0.12.0, native Restbefunde auf Mac und Windows nachgeprüft, persönliche Mac-Restabnahme 1.4.2 bestätigt, Windows offen.** Vor jeder Änderung wurden die Aufrufer der Hilfe gezählt und gemessen. Geändert ist nur, was dort uneinheitlich oder abgeschnitten war. Die Standardmaße der Hilfen und `DEFAULT_TOKENS` sind unverändert.

| Baustein | Befund | Änderung | Einordnung |
|---|---|---|---|
| Feldrahmen `_make_field` (42 Aufrufer) | 31 Felder in 13 gemessenen Masken zeigten den Tastaturfokus nicht, sechs Stellen färbten den Rahmen je selbst | Der Rahmen zeigt den Fokus zentral (`form_dialog.outline_focus`), die Einzelbindungen entfallen | D, Kandidat für C |
| Textauswahl in Eingaben | 40 von 57 Feldern nutzten die Auswahlfarbe der Plattform statt der des Designs | Eine Vorgabe je Fenster (`form_dialog.selection_colors`) | D |
| Fehlerzeilen der Formulare | Eine von sechs (Aufgabenfeld bearbeiten) nutzte die Rolle „überfällig“ statt der Fehlerrolle `delete`; heute gleiche Farbe | Fehlerrolle | D |
| Fußaktionen der Tagesdialoge | 36 px in vier Dialogen, sonst überall 40 px | 40 px | D |
| `_drawing_dialog` (6 Aufrufer) | Eigenes Gerüst ohne Bildlauf | `form_dialog.build` | D |
| Werkzeugspalte der Pixel-Werkstatt | Untere Werkzeuge bei wenig Höhe verdeckt | Zweite Spalte | E |
| `_make_dialog_button` (243), `_make_option_menu` (42), `_make_field_label` (63) | Innerhalb jeder Aktionsreihe gleiche Höhe, keine belegte Abweichung | Unverändert | D |
| Nutzbare Bildschirmfläche, Umbruch an der eigenen Breite | In `form_dialog.py`, Hosts rechneten selbst | `window_geometry.usable_area`, `text_fit.follow_width` | A |
| Navigation | Gruppenüberschriften neben der Textachse, kein Bereich ohne Eintrag | Textachse, `Workspace(listed=False)` | A |
| `BentoTable`, Diagramme, `MetricTrend`, Kartentitel | Bei großer Schrift abgeschnitten oder überlagert | Umbruch, Kürzung mit „…“, Beschriftungen mit Abstand | B |
| Aktionszeile und Auswahlfeld der `SettingsView`, `LicenseView` | Knöpfe abgeschnitten, Rohwerte statt Übersetzung, fester Umbruch bei 520 px | `ButtonRow`, übersetzte Werte, Umbruch an der Breite | B |

- **Weiter in Glide.** Das Dialoggerüst `form_dialog.build` bleibt Kandidat für die Shell (C). Es hängt an Glides Bildlaufregeln; eine Übernahme gehört vor den Checkpoint der Etappe B.
- **Regression.** `test_dialoge_m342.py` prüft zusätzlich Fokusrahmen, Auswahlfarbe, Höhe der Fußaktionen und gestauchte Schaltflächen. Auf V1.141.23 meldet die Messung 31 Felder ohne Fokusrahmen.
- **Offen.** Nativer Lauf auf Windows und macOS, persönliche Abnahme.

Ausgangsplanung vom 19.12.2026:

- **Module:** `_make_dialog_button` (246 Aufrufer), `_make_field_label`, `_make_field`, `_make_option_menu`, `_capture_text_field`, `_daily_dialog`, `_dialog_scrollbar`, Bento-Bausteine (`glide_bento`), Werkzeugleisten.
- **Problem:** dieselben Maße stecken in der Hilfsfunktion, nicht im Aufrufer; Änderung wirkt auf alle.
- **Rollen:** `control.dialog`, `radius.*`, `border.*`, `icon.default`, `space.inline`.
- **Vorbedingung:** M3.4.1 und M3.4.2 abgenommen, damit die Hilfen erst nach Nachweis der Aufrufer geändert werden. Dann Umstellung der Standardwerte in der Hilfe **und** Entfernen der Aufruferparameter in einem Paket.
- **Risiken:** höchste Reichweite aller Pakete; Bento-Standardwerte dürfen sich nicht ändern (`DEFAULT_TOKENS` bleibt gleich; Host-Übernahme der Projektion ist eine eigene Entscheidung).
- **Tests:** Bento-Layout-/Komponententests, Vertragstests, Lieferparität, Sichtprobe aller Dialogtypen.
- **Rückkehr:** Revert; wegen der Reichweite nur nach vollständigem Vorab-Lauf der Dialogserien.

### M3.4.4 – Hauptansichten
- **Beginnt mit einer Messkampagne, nicht mit Änderungen:** Textachsen und Abstände je Ansicht (Liste, Tag, Board, Kalender, Startseite) messen und nur **belegte** Inkonsistenzen aufnehmen (gleiche Bedeutung, verschiedener Wert). Seitenleiste folgt D113, Startseite D112; beide ausgenommen, soweit sie bereits eigene Verträge haben.
- **Risiken:** höchste visuelle Sichtbarkeit, Zeilenhöhen-Verträge (`row.task`, `row.compact`), Kalender-/Zeichenkoordinaten (ausgeschlossen).
- **Nachweis:** Vorher-/Nachher je Hauptansicht mit Zeilenzählung (kein Zeilenumbruch, keine Überlappung), D112/D113-Regressionssuiten.
- **Rückkehr:** Revert je Ansicht.

**Vorbereitet am 25.12.2026 für Glide 1.4.3.** Das Ergebnis steht unter den Arbeitspaketen. Zählung auf V1.141.24: 696 Abstandsargumente außerhalb von Dialogen in 148 Funktionen (Ausgangsmessung 678), davon 532 in `ListApp`. Die meisten stehen in `_render_home` (73), `create_ui` (35) und `render_detail_pane` (31).

Gemessen wurden 26 Ansichten, darunter Kalender, Wochenrückblick, Bücher und Pinnwand, mit den Showcase-Daten (Linux/Tk 8.6, 1360 × 860, Textbeginn in Fensterpixeln). Als Arbeit gilt nur, was dieselbe Bedeutung hat und verschieden aussieht:

| Nr. | Befund | Messwert | Vorschlag für 1.4.3 | Einordnung |
|---|---|---|---|---|
| H1 | Bereichsüberschriften in Inhaltskarten beginnen auf zwei Achsen | Startseite und Listen und Ordner 310 px; Notizen, Seiten, Zeichnungen 316 px | Eine Achse über `space`-Rollen, Kartenrand der Übersichten angleichen | D |
| H2 | Hinweis- und Leerzeilen der Aufgabenlisten liegen daneben | „Verspätet“ 312 px, leerer Papierkorb 334 px | Achse aus H1 | D |
| H3 | Karten beginnen verschieden weit unter der Kopfkachel | 11 px in Heute, Tabelle, Verspätet, Labels und Papierkorb; 19 px in Startseite, Vorlagen, Listen und Ordner, Notizen, Seiten und Zeichnungen | Ein Abstand `space.group` oder `space.control`; Startseite D112 bleibt maßgeblich | D |
| H4 | Übersichtszeilen kürzen Namen auf 24 Zeichen, obwohl die Zeile rund 710 px breit ist | „Reisestempel · Lichtw...“, „Abendrunde · Offene F...“ | Die Grenze für Knopftexte (D61) gilt nicht für Objektnamen in Zeilen; nach Breite kürzen wie `text_fit.fit` | C |
| H5 | „Verspätet“ stellt den Pfad vor die Aufgabe, der Aufgabentext fällt zuerst weg; „Labels“ macht es umgekehrt | „Stadtlicht · Fotorei... › Reiseplan — 5. Fotoauswahl für das“ | Aufgabe zuerst, Pfad danach | D |
| H6 | Kopfkachel zeigt in Notizen, Seiten und Zeichnungen keine Suche, sonst schon | Kopfkachel 48 px niedriger | Suchfeld auch dort zeigen (Entscheidung des Inhabers vom 26.12.2026) | D |
| H7 | Kalender: Titel und Schaltflächen stehen ohne Karte auf der Fensterfläche, Tagestexte kleben am Kartenrand | Textbeginn 292 px, 2 bis 3 px neben dem Rand; Wochenrückblick 310 px in einer Karte | Karte und Achse wie im Wochenrückblick; Kalenderkoordinaten bleiben unberührt | D |
| H8 | Notizbuch: Das Suchfeld schrumpft auf einen Rest neben „Zeitraum: alle Tage“ | rund 45 px bei 1360 px Fensterbreite, Platzhalter zeigt „Suc“ | Mindestbreite für Suchfelder, Zeitraum bei Platzmangel in eine zweite Zeile | D |

- **Reihenfolge.** H4, H5 und H8 zuerst, sie verlieren Inhalt oder Bedienbarkeit. Danach H7. Dann H1 bis H3 gemeinsam mit den Fensterresten aus HQA-024 (zwei Aktionsreihen, 720 px Breite bei 125 %).
- **Ohne Befund.** Heute, Tabelle, Listenansicht, Galerie und Zeicheneditor zeigen auf ihren Zeilen keine abweichende Textachse. Kalender-, Zeichen- und Pinnwandkoordinaten bleiben ausgeschlossen.

**Arbeitspakete für 1.4.3 (vorbereitet und umgesetzt am 26.12.2026, System V1.141.33).** Jedes Paket beginnt mit einem Test, der den Messwert der Tabelle als Fehler zeigt.

| Paket | Befunde | Einstieg im Code | Abnahmekriterium |
|---|---|---|---|
| A Inhalt nicht verlieren | H4, H5 | `render_overview_sections` und `RoundedButton` (`BUTTON_TEXT_MAX_CHARS`, `glide_design.display_title`); Zeilentext in `refresh_task_overview` (`source_title` vor dem Aufgabentext, außer in der Tagesansicht; gilt auch für den Eingangsabschnitt in „Heute“) | Ein Objektname in einer Übersichtszeile endet erst am Zeilenrand mit „…“, Knopftexte behalten ihre Grenze (D61). Bei Platzmangel bleibt in „Verspätet“ der Aufgabentext, der Pfad kürzt |
| B Notizbuchsuche | H8 | `create_ui` (`search_frame`, `journal_filter_button` mit 190 px) | Suchfeld mindestens so breit wie sein Platzhalter bei 1360 und 860 px, normaler und größter Schrift |
| C Kalender | H7 | `render_calendar` (`panel` auf `bg`) | Titel und Schaltflächen in einer Karte, Textachse wie im Wochenrückblick; Tagesraster, Ziehen und Koordinaten unverändert |
| D Achsen und Abstände | H1, H2, H3 | `render_pages_page` und die Geschwister für Notizen und Zeichnungen, Leerzeilen der Aufgabenlisten, `HOME_EDGE_GAP` | Bereichsüberschrift, Hinweis und Leerzeile auf einer Achse, ein Kartenabstand; Startseite nach D112 unverändert |
| E Kleine Fenster | Reste aus HQA-024 | Aktionsreihen von Vorlagen sowie Listen und Ordnern (`template_actions`), Auswahlleiste | Alle Aktionen erreichbar bei 460 px Höhe und bei 720 px Breite |
| F Suche in den Übersichten | H6 | `create_ui` (`search_frame`) und die Übersichten für Notizen, Seiten und Zeichnungen | Suchfeld an derselben Stelle und mit derselben Wirkung wie in den übrigen Ansichten, Kopfkachel gleich hoch; per Tastatur erreichbar, Inhalt auch bei kleinem Fenster erreichbar |

- **H6 entschieden (26.12.2026).** Der Inhaber will das Suchfeld auch über Notizen, Seiten und Zeichnungen. Umsetzung als Paket F.
- **Vor Paket D messen.** Globale Suche und Einstellungen, kleine Fenster und große Schrift, dazu Windows und macOS. Die Pakete A bis C hängen davon nicht ab.
- **Aus den Gegentests zu 1.4.2.** Die Seitenleiste der Shell rundet beim Einblenden einer Zeile wie früher die Dialoge (Raster 12 px, HQA-028); eine Zeile am unteren Rand kann bis zu 6 px angeschnitten sein. Aus dem Code abgeleitet, noch nicht gemessen. Eine Korrektur ändert die Shell und braucht deren Versionsschritt.
- **Ergebnis (V1.141.33, Linux/Tk 8.6, künstliche Daten).**
  - A, C und F wie geplant. Die Messung für F zeigte zusätzlich, dass „Listen und Ordner“ kein Suchfeld hatte; es hat jetzt eines.
  - B: Der Zeitraum wird bei Platzmangel zum Symbol mit Hinweistext, nicht zur zweiten Zeile. Eine zweite Zeile nähme dem Inhalt Höhe und bräche die einzeilige Werkzeugleiste (D61). Suchfeld 233 px bei 1360 px und 230 px bei 860 px Fensterbreite.
  - D: Überschriften, Hinweise und Leerzeilen beginnen bei 310 px. Zwei Kartenabstände bleiben: 10 px in Ansichten mit Inhaltskarte (Vorgabe des Inhabers vom 02.11.2026, jetzt auch Notizen, Seiten und Zeichnungen) und 18 px in Kachelansichten nach der Startseite (D112).
  - E: Fußaktionen, Fristenhinweis, Spalten des Wochenrückblicks und die globale Suche bis 740 × 460 erreichbar. Kleiner wird das Fenster nicht (HQA-024).
- **Korrektur (V1.141.34).** Der Mac-Gegentest fand drei Abweichungen bei Fußaktionen, Suchfeld und Textachse; Ursachen und Messwerte im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md). Ab 1336 px Fensterbreite steht der Zeitraum jetzt ausgeschrieben neben der Suche.
- **Korrektur (V1.141.35).** Der Windows-Gegentest fand das Suchfeld bei sehr großer Schrift um 1200 px fast verschwunden; Eingabe und Suche teilen sich die Zeile jetzt nur bei ausreichendem Platz ([QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md)).
- **Korrektur (V1.141.36).** Zwei ältere Befunde aus demselben Gegentest: Startseite nach Größen- und Schriftwechsel zeitweise zu breit, „Einplanen“ mit Datum bei sehr großer Schrift gekürzt.
- **Korrektur (V1.141.37).** Folge der Korrektur aus V1.141.35: Nach einem Sprung auf ein breites Fenster blieb die Werkzeugleiste zweizeilig.
- **Gegentest abgeschlossen (V1.141.37), Reste behoben (V1.141.38).** Die Gegenprobe auf beiden Plattformen gilt für V1.141.37. Für V1.141.38 prüft T420 die Kopfhöhe nach Schriftwechsel und den Höhenvergleich zweier Werkzeugzeilen. Windows und Linux bestanden in Lauf 51959462145, die native Mac-Gegenprobe steht aus. Der Mac-Paketstart deckt sie nicht ab.
- **Vermessen ohne Befund.** Einstellungen bei 1360 × 860, 740 × 460 und 860 × 700 mit großer Schrift.
- **Offen.** R13 bis R15 auf Mac und Windows, R16 nur auf Windows. Die vermutete Rundung der Shell-Standardnavigation wurde unter Windows bestätigt (bis 5 px) und in Shell 0.24.1 korrigiert. Mac-Gegenprobe und Linux-Einzelbeleg erforderlich. Die allgemeine Linux-Unit-Suite läuft vor dem Start von Xvfb. Der gesonderte T393-Schritt der Vollprüfung wertet einen Skip als Fehler.
- **Feste Prüfungen.** `test_sidebar_teil04.py` (Listenfläche nach jedem Wechsel) und `test_feldfehler.py` (keine Plattformfarben) laufen bei jedem Paket mit.

### M3.4.5 – Abschlussqualifizierung und Konsolidierung
Entfernen toter Parameter, Dokumentation der Rollennutzung je Ansicht (Rollenreferenz ergänzt um „genutzt von“), Entscheidung über die Übernahme der Bento-Projektion durch den Host, **vollständige Plattformqualifizierung** (macOS, Windows, Linux-Hintergrundlauf) auf dem geschlossenen Integrationskandidaten, Versions- und Auslieferungsentscheidung (Glide 1.4 nur auf ausdrückliche Freigabe).

Vorbereitung V1.141.40, 26.12.2026. Die [Rollenreferenz](Glide_M3_2_Rollenreferenz.md) ordnet die gemeinsame Werkzeugzeile 18 geprüften Ansichten zu. 14 Parameter entfielen nach Aufruferprüfung. `review` bleibt Teil des vierstelligen Aufrufs von `build_quick_plan_menu`. Die fünf zusätzlichen Python-Module bleiben wegen ungeklärter externer Nutzung separat erhalten. Die drei getesteten Übersichten zeigten bei Überlänge drei Punkte. Für andere Zeilentypen einzeln messen. Der Pixelsymbolstatus bleibt als Ausnahme offen, weil ein dauerhafter Umbruch die Zeichenfläche verschieben kann.

#### Entscheidungsvorlage zur Projektion (26.12.2026, noch offen)

Glide liefert über `ListApp.bento_host_providers` und `ui_design.bento_token_values` die Werte für Startseite und Galerie. `BentoContext.refresh_from_host` führt sie durch `BentoTokens.from_host`. Die 28 Einträge aus `design_projection.contract_values()` bilden die neutralen Shell-Rollen auf Bento ab. Sie entsprechen den Vorgaben von Bento. Der Host setzt zusätzlich eigene Grenzen für Titel, Knöpfe, Kartenbreiten und Abstände.

Windows-Vorprobe mit den aktiven fünf Layoutwerten und allen 28 Projektionswerten. `BentoTokens.from_host` ergab bei unveränderten Vorgaben, Projektion mit Layout und Projektion mit allen Hostwerten jeweils dieselben effektiven Werte. Die 23 direkten Aufrufe von `glide_form.build` in der App belegen Bedarf in Glide. Kein gemeinsamer Bedarf beider Consumer nachgewiesen.

- **Beibehalten** erhält die bisherigen Abhängigkeiten und lässt doppelte Standardwerte im Host. Das bleibt bis zur Entscheidung der geltende Weg.
- **Übernehmen** würde gemeinsame Werte an einer Stelle pflegen. Dafür die Projektion im vorhandenen Provider zuerst einlesen, die geprüften Hostwerte zuletzt anwenden. Shell bleibt unabhängig von Bento. Die Host-Abhängigkeit von beiden kompatiblen Paketen und das Verhalten bei künftigen Rollenänderungen werden explizit. Eine zweite Skala im Host ist unnötig.
- **Prüfung und Rückweg** vor Freigabe alle effektiven Token mit und ohne Hostüberschreibungen vergleichen, ungültige Werte, DE/EN, hell/dunkel, große Schrift, Fokus, Kartenumbrüche und Randbreiten in Startseite und Galerie nativ prüfen. Kalender- und Zeichenkoordinaten, D61, D112, D113 und D115 erhalten. Bei Abweichung den bisherigen Provider wieder anschließen. Kein Datenwechsel. Consumer erst per getrennt freigegebenem Checkpoint.

Das Formulargerüst bleibt vorläufig im Host. Mehrere Glide-Dialoge belegen Wiederverwendung innerhalb der App. Für Etappe B erst je Host dieselbe Anforderung an Bildlauf, Fokus, Fußaktionen und Größenwechsel nachweisen. Die gemeldete enge Einstellungszeile allein begründet keine gemeinsame Formular-API.

## 4. Reihenfolge, Abhängigkeiten, Prüfökonomie

1. Pilotabnahme durch den Inhaber → 2. Entscheidung über Push/Merge der M3.2/M3.3-Commits → 3. M3.4.1 → 4. M3.4.2 (Teilpakete) → 5. M3.4.3 → 6. M3.4.4 → 7. M3.4.5. Jedes Paket bekommt gezielte Vertrags-, Geometrie- und Regressionstests; die vollständige Integrationsqualifizierung (Native, Windows-Vollmatrix) läuft einmal auf dem geschlossenen Kandidaten, nicht je Schritt. GUI-Suiten laufen **nacheinander** (siehe Flaky-Befund).

## 5. Offene Entscheidungen des Inhabers

Pilotabnahme (macOS/Windows), Freigabe zum Push und Merge der M3-Produktivcommits, Freigabe von M3.4.1, Entscheidung zur Host-Übernahme der Bento-Projektion.

## 6. Nachtrag VIS-01 bis VIS-05 (visuelle Produktabnahme 19.12.2026)

Die Inhaberabnahme der macOS-App nannte fünf Gestaltungsbefunde, die vor M3.4 als Regeln gelten und in jede Migration einfließen: (1) Werkzeuggruppen in Kacheln tragen die Rolle der Kachel (`card`), kein `bg`-Frame; (2) die Kopfkachel führt denselben Glasrand wie Inhaltskacheln (`HeaderCard.set_glass`); (3) die Seitenleiste hat einen eigenen Endabstand über dem Trenner (`sidebar_end_gap`, `space.group`); (4) Symbole mit Geometrieproblemen werden zentral gezeichnet (`search_icon_geometry`) statt aus Systemschriften gesetzt; (5) Titelgruppe und Werkzeugzeile trennt der Steuerabstand (8 px, nicht der Gruppenabstand 12). Für M3.4.4 (Hauptansichten) heißt das: jede migrierte Ansicht prüft ihre Werkzeugframes auf die Kachelrolle und nutzt die Gruppenabstände aus `ui_design.header_layout()`. Offen als Empfehlung: Die Seitenleistenfläche trägt noch keinen Glasrand.

## 7. Inhaberabnahme M3.3 (19.12.2026)

Persönliche Inhaberabnahme am 19.12.2026 (macOS, visuell): Der lokale Integrationskandidat `881ef70a` (damals System V1.140.9, Shell 0.22.1, Bento 0.11.0, App 1.3.1, Formate 27/2/2/2) wurde ohne weitere Beanstandung abgenommen und zur technischen Integration freigegeben; sie umfasst VIS-01 bis VIS-06, UX-01 bis UX-03, den 8-px-Abstand der Kopfkachel, den 12-px-Abstand über dem Einstellungsfuß, die Auffindbarkeit der Sicherungsaktionen, die zusammengeführte Herzzeile und die macOS-Symbolkorrektur. Übertragbarkeit: Die Neubasierung auf den gepushten Windows-Teststand `5d978254` (Versionsfolge V1.140.6 bis V1.140.10, dann V1.141.1 für diese Dokumentation) ändert gegenüber `881ef70a` ausschließlich Versionsdatei, Testdatei `test_eingabe3333.py` und Dokumente (geprüft mit `git diff --name-only`, kein Produktcode, keine Ressource); die visuelle Freigabe bleibt damit übertragbar. Nicht abgedeckt und weiter offen: persönliche Windows-DPI-Abnahme (A10), Screenreader-Abnahme, Windows-Vollprüfung, native macOS-Qualifizierung des zusammengeführten Trees, Paketierungen, CodeQL, Merge-Gate; die heutige Freigabe ersetzt keine davon. M3.4.1 bleibt bis zum Integrationsabschluss und einem gesonderten Entwicklungsauftrag gesperrt; vorbereitet (nur Planung) sind `themed_input_dialog`, `themed_choice_dialog`, `themed_due_dialog`, `edit_task_field`, `ask_template_fields` und `create_container_dialog`, mit der abgenommenen Schnellerfassung als Gestaltungsreferenz und Vorrang für abgeschnittene Inhalte, unerreichbare Aktionen und uneinheitliche Formulargeometrien.
