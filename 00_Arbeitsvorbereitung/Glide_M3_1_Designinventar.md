# M3.1 – Designinventar und Entscheidungsvorlage zu den Gestaltungsverträgen (D115)

Stand 20.12.2026 · Quellstand Main `b6143008` · Glide 1.4.0 (Komponentenstände dieser Angabe sind historisch dokumentiert und nicht fortgeschrieben; aktuell siehe Übergabe, Abschnitt Status 1.4.0) · Glide-System V1.139.0 · Shell 0.21.2 · Bento 0.10.2

M3.1 ist eine **rein lesende Bestandsaufnahme**. Es wurde kein Produktcode, keine Token-Architektur und keine Geometrie geändert. M3.2–M3.4 sind nicht freigegeben. Die Zählungen stammen aus statischer Analyse (reproduzierbar mit `design_inventar.py`, siehe Abschnitt 9); sie zählen Ausdrücke, nicht Pixel auf dem Bildschirm.

## 1. Korrektur des Ausgangsbefunds
Die frühere Angabe „rund 1026 Stellen“ zählte Zeilen mit `padx`/`pady`. Gezählt nach Schlüsselwortargumenten (`padx`, `pady`, `ipadx`, `ipady`) enthält `app.pyw` **1290** Abstandsargumente. Die Zahl allein ist kein Mangel. Entscheidend ist ihre Herkunft:

| Herkunft | `app.pyw` | übrige Module (Shell, Bento, Hilfsmodule) |
|---|---|---|
| direkte Zahl | 847 (66 %) | 268 |
| gemeinsame Konstante `glide_design.SPACING[n]` | 123 | – |
| Token/benannter Wert (`tokens.*`, `gap_*`, `card_padding_*`) | 6 | 57 |
| Variable oder berechneter Ausdruck | 314 | 32 |

Zusätzlich verwendet `app.pyw` an 249 Stellen `glide_design.SPACING[…]` (auch in anderen Argumenten) und definiert 85 benannte Klassenkonstanten für Maße (`…PAD…`, `…GAP…`, `…WIDTH…`, `…HEIGHT…`). Die Bento-Bausteine (`settings_view.py`, `marketing.py`, `components.py`, `card.py`) sind bereits weitgehend tokenbasiert (z. B. `settings_view.py`: 64 Tokenverwendungen, 20 `gap_*`); die Shell enthält nach dieser Zählung keine Tokenverwendung (Seitenleistengeometrie D113 steht als eigene Konstanten in `workspaces.py`).

## 2. Gestaltungsinventar (gesamt, 163 Python-/`.pyw`-Dateien ohne `vendor` und `resources`)

| Kategorie | Anzahl | Bemerkung |
|---|---|---|
| Abstandsargumente (`padx/pady/ipadx/ipady`) | 1647 | davon 1115 direkte Zahlen (alle Dateien: 1208 laut grober Zählung, 1115 laut Klassifikation ohne Tupelteile) |
| Schriftangaben `font=` | 784 | nur 7 mit festem Größenliteral; die übrigen laufen über Rollenhelfer (`resolve_font`, `scaled_font_size`) |
| Text-Ausrichtung links (`anchor/justify` w, nw, sw, left) | 745 | entspricht D115 |
| Zentrierung/Oben/Unten (`center`, `n`, `s`) | 39 (27 in `app.pyw`) | einzeln gegen D115-Ausnahmen zu bewerten |
| Festbreiten/-höhen `width=`/`height=` mit Zahl | 763 | 629 in `app.pyw`; überwiegend Zeichen- oder Widgetgrößen, nicht Abstände |
| Rahmen/Hervorhebung `bd`/`borderwidth`/`highlightthickness` mit Zahl | 401 | meist 0/1 (Rahmen entfernen oder Haarlinie) |
| Radien (`radius…`, `_RADIUS`) | 69 | Rollen in `ui_design.RADII`/`BentoTokens` (card 18, field 16, badge 8, button 10, pill) |
| Mindest-/Fenstergrößen (`minsize`, `geometry`) | 30 | Dialoggrößen, größtenteils fachlich |
| Skalierung (`ui_scale`, `tk scaling`, `scaled`) | 47 | Schrift über `scaled_font_size`, Geometrie über `tk scaling`/Rollenfunktionen |
| Layoutmanager | `pack` 1765, `grid` 84, `place` 54 | `place` und Canvas-Koordinaten sind überwiegend technische Geometrie |
| Canvas-Zeichenaufrufe (`create_*`) | 286 | fachliche/zeichnerische Koordinaten, nicht tokenisierbar |
| Scrollbereiche | 98 | technisch |

Wertverteilung der **direkten** Abstandszahlen (Anzahl Nennungen):
- horizontal (`padx`): 0 (184), 8 (98), 10 (56), 6 (51), 12 (47), 4 (33), 16 (32), 2 (19), 1 (18), 24 (13), 14 (11), 20 (11), 3 (10), 5 (5), 28 (4), 18 (2), 48 (2)
- vertikal (`pady`): 0 (400), 4 (137), 8 (119), 6 (109), 10 (100), 12 (77), 2 (63), 14 (41), 1 (35), 5 (31), 16 (25), 3 (20), 18 (11), 20 (10), 24 (2), 9 (2), 22 (1), 40 (1)

Befund: Die Werte folgen im Kern einer 2-px-/4-px-Stufung (4, 6, 8, 10, 12, 16), die in `ui_design.SPACING` und `BentoTokens` als Skala vorliegt, aber **ohne Rollenzuordnung**. Besonders dicht beieinander liegen 6/8/10 (horizontal und vertikal) und 12/14/16. Das sind Kandidaten für historisch gewachsene Streuung (Kategorie 6), nicht automatisch Fehler.

Einordnung der Hauptansichten über das vorhandene OB01-Werkzeug (`tests/tools/design_inventory.py`, Ausgabe für Main `b6143008`):

| Ansicht | Abstandsausdrücke | direkte Zahlen | gemeinsame Werte | verschiedene Werte | nicht auflösbar |
|---|---|---|---|---|---|
| Hauptfenster (`create_ui`) | 39 | 12 | 28 | 9 (0–14) | ja (berechnete Paare) |
| Kopf | 9 | 4 | 5 | 3 | nein |
| Bibliothek | 11 | 0 | 8 | 9 | ja (`card_padding_x/y`) |
| Schnellerfassung | 21 | 2 | 19 | 11 | ja (`FIELD_PAD_X`) |
| Startseite, Heute, Einstellungen | 0 | – | – | – | Aufbau in Bento/Hilfsmethoden, vom Werkzeug nicht erfasst |

Das Werkzeug erfasst nur benannte Methoden (Lücke: Startseite, Heute, Einstellungen laufen über Bento und Hilfsmethoden; eine Erweiterung gehört in M3.2).

## 3. Klassifikation (Kategorien 1–6)
| Kategorie | Typische Fundstellen | Behandlung |
|---|---|---|
| 1 Semantische Gestaltung | Kartenabstand/-innenrand, Dialogränder, Gruppenabstand, Schriftrollen, Radien, Zeilenhöhen (`task` 36, `compact` 28, `action` 40) | Token-/Rollenkandidat |
| 2 Technisch notwendige Geometrie | `highlightthickness=0`, `bd=0`, Null-Abstände (`0` ist mit 400/184 Nennungen der häufigste Wert), Scrollbar-Breiten | **nicht** abstrahieren |
| 3 Fachlich bedingte Koordinaten | Canvas-Zeichnung (286 Aufrufe), Pixelwerkstatt, Brett-/Diagrammkoordinaten, Kalenderraster | **nicht** abstrahieren |
| 4 Dynamische Layoutberechnung | `today_columns`, `page_icon_layout`, Metadatenbreiten (B11), Tempo-/Breitenlogik | bleibt Berechnung; nur Eingangsgrößen rollenbasiert |
| 5 Native plattformabhängige Geometrie | macOS Aqua-Menüs, Windows-DPI, native Dateidialoge | ausgenommen |
| 6 Historisch inkonsistent | Nachbarwerte 6/8/10 und 12/14/16 für gleiche Rolle, mehrere Dialogränder | Kandidaten für M3.2/M3.3, nach Rollenbelegung |

## 4. Bestehende und fehlende semantische Rollen
**Bestehend** (`ui_design.py`, `glide_bento/tokens.py`): Abstandsskala 0–30; `gap_compact` 8, `gap_default` 12, `gap_relaxed` 16, `grid_margin` 16; Karten-Innenrand 18×15 (kompakt 12×10, D112); Radien card 18, field 16, badge 8, button 10, pill; Schriftrollen caption 9, small 10, body 12, subtitle 13, section 16, title 22; Zeilenhöhen task 36, compact 28, action 40; Benutzerschrift klein/mittel/groß/sehr groß = 10/11/12/14 mit `scaled_font_size`; D112 (Kopfkarte), D113 (Seitenleiste), D115 (Textachsen, Rollenlogik in Prosa und Referenztabelle).
**Fehlend (Kandidaten):** Dialogrand und Dialogabstand (Titel–Inhalt–Aktionen), Formularzeile (Label–Feld, `FIELD_PAD_X`), Aktionsleiste (Knopfabstand, Knopfhöhe), Symbol–Text-Abstand und Symbolgrößen, Listenzeilen-Innenabstand, Navigationsebene (Einzug je Ebene), Hinweis-/Leerzustandsabstand, Texteinzug (D115-Achse) als benannte Rolle, Seitenleistenrollen (derzeit eigene D113-Konstanten), Mindest-/Maximalbreiten für Dialoge.

## 5. Kandidaten für gemeinsame Tokens und ausdrücklich nicht zu abstrahierende Werte
**Kandidaten:** (a) Dialog- und Formularabstände, weil sie quer durch `app.pyw` mit 6/8/10/12 gestreut sind; (b) Aktionsleisten (`pady`/`padx` zwischen Knöpfen); (c) Kartenabstände außerhalb von Bento (Bibliothek, Schnellerfassung); (d) Symbol–Text-Abstand; (e) Zeilenhöhen in Seitenleiste und Listen (Bezug zu D113); (f) Dialogmindestgrößen als benannte Rollen.
**Nicht abstrahieren:** Null-Abstände, Rahmenbreiten 0/1, Canvas- und Zeichenkoordinaten, Kalender-/Brettraster, Scrollbereichsberechnungen, native Menü- und Dialoggeometrie, Spaltenbreiten aus Messung, einmalige fachliche Maße (z. B. Bildvorschauformate).

## 6. Architekturvergleich der gemeinsamen Token-Quelle
| Kriterium | Variante A: neutraler Vertrag in der Shell, Bento adaptiert | Variante B: eigenständiger versionierter Gestaltungsvertrag |
|---|---|---|
| Importabhängigkeiten | folgt der heutigen Richtung (Bento verlangt Shell ≥ 0.19.1); kein neuer Pfad | beide Schichten importieren eine dritte Einheit; neue Abhängigkeitskante |
| Verantwortlichkeit | Shell besitzt Rollen, Bento projiziert (`BentoTokens`), Host überschreibt (`bento_token_values`) | Rollenbesitz getrennt von der Widget-Schicht, sauberste Trennung |
| Skalierung | Shell kennt bereits Skalierungs- und Seitenleistenverträge, ein Umrechnungspunkt möglich | Skalierung muss separat vertraglich zugewiesen werden |
| Kompatibilität | bestehende Tokennamen und Host-Overrides bleiben als Projektion erhalten | Alt-Namen müssen auf den neuen Vertrag abgebildet werden |
| Versionsstrategie | Shell-Version trägt den Vertrag (D104: Shell 0.x, Kompatibilitätsbasis); Bento zieht nach | eigene Versionsnummer, zusätzliche Kompatibilitätsmatrix Shell × Bento × Vertrag |
| Übernahme in Consumer | über den vorhandenen Checkpoint (Format 2, 73 Dateien) und M1/M2-Pin-Pfad | neue Einheit braucht eigenen Paket-/Checkpoint-Pfad und Byteparitätsnachweis |
| Lieferparität (`07_Python-Versionen`) | vorhandene Listen in `abgleich_07`, Baulisten | zusätzliche Listen, Tests und Lieferwege |
| Erweiterbarkeit | Rollen können in Shell ergänzt werden; Shell wächst | gut erweiterbar, geringste Kopplung |
| Wartungsaufwand | gering (ein Ort für Version und Checkpoint) | höher (zusätzliche Release-/Pin-Pflege) |
| Risiko Gestaltungsdrift | Drift zwischen Shell und Bento durch Drift-Test (Rollen ↔ `BentoTokens`) abfangbar | Drift zwischen drei Einheiten; Drift-Test wie A, aber mit mehr Fugen |

**Empfehlung: Variante A.** Begründung aus der Quellarchitektur: Die Import-Richtung Bento → Shell besteht bereits; die Verteilung läuft ausschließlich über den vorhandenen Framework-Checkpoint; der Vertrag kann Tk-frei und ohne Glide-Importe als eigenes Shell-Modul mit eigener Konstante und einem Test auf Rollen-Drift gegenüber `BentoTokens` und `ui_design` ausgeführt werden. Die Trennvorteile von B rechtfertigen derzeit keinen dritten Verteilweg für zwei Consumer. Bedingung: Das Modul darf keine Glide-Fachbegriffe enthalten; B bleibt der Weg, falls ein Consumer die Shell nicht beziehen darf. **Keine Umsetzung ohne Inhaberentscheid.**

## 7. Vorgeschlagene neutrale Token-Struktur (M3.2, zur Entscheidung)
Rollenregister in drei Ebenen: (1) **Skala** (bestehende Werte 0…30, unverändert); (2) **Rollen** mit Namen nach Funktion, z. B. `dialog.padding`, `dialog.section_gap`, `form.row_gap`, `form.label_gap`, `actions.gap`, `card.padding`, `card.gap`, `icon.text_gap`, `list.row_padding`, `nav.indent`, `hint.gap`; (3) **Varianten** `compact`/`default`/`relaxed` je Rolle. Jede Rolle erhält Standardwert, Skalierungsregel (genau ein Umrechnungsschritt) und eine Zuordnung zur D115-Textachse. Host-Overrides bleiben möglich und werden dokumentiert. Verifikation: Drift-Test zwischen Rollenregister, `BentoTokens` und Glide-`ui_design`; Tk-/Glide-Importfreiheit; Byteparität im Checkpoint.

## 8. Risiken, Pilotumfang, Ausgangsbasis, Migrationsplan
**Risiken:** (1) Streuung: ~1100 Einzelstellen, daher bereichsweise Migration, nie global; (2) visuelle Regression ohne persönliche Abnahme; (3) WA-50: `app.pyw` wächst nicht (Methodenbudget 2055), Logik in Module; (4) Skalierung: doppelte Umrechnung vermeiden (D112); (5) Windows-DPI und Screenreader weiter offen; (6) Rollen, die nur durch Zufall gleich aussehen, dürfen nicht zusammengelegt werden; (7) zu viel Abstraktion erzeugt neue Gestaltungsschuld.
**Pilot (M3.3, Vorschlag):** Schnellerfassung (`show_quick_capture`): abgegrenzter Dialog, 21 Abstandsausdrücke, 11 Werte, OB01-Baseline vorhanden, Abdeckung durch `test_eingabe3333`, `test_features323`, `test_lokalisierung_d93`, `test_arbeitsmodi`. Alternative: Bibliothek (`refresh_library_page`). Ausdrücklich nicht Pilot: Startseite, Seitenleiste, Zeichnung.
**Messbare Ausgangsbasis:** OB01-Ausgabe (`ob01.json`, Quellstand-SHA im Archiv), die Zählungen dieses Dokuments (`inventar.json`), die bestehenden Geometrieprüfungen (`test_uiux_paket` Fall b15_appweit für Knopfflächen in sieben Hauptansichten und fünf Dialogen, `seitenleistenzeilen3507` mit 48 Konfigurationen). **Lücke:** Es gibt auf macOS keine automatische Fensteraufnahme (`tests/tools/screenshots.py` ist Linux/Xvfb), und diese Bestandsaufnahme enthält **keine neuen visuellen Aufnahmen**; vor M3.3 ist je Pilotansicht eine Aufnahme hell/dunkel, DE/EN, 100 %/150 % zu erzeugen (Linux/Xvfb) und persönlich gegenzuprüfen. Konkrete visuelle Inkonsistenzen (statt Wertunterschieden) lassen sich erst damit belegen; bis dahin sind die Befunde in Abschnitt 2 Hinweise, keine Mängel.
**Migrationsplan:** M3.2 Vertrag und Drift-Test (Shell-Modul, Bento-Projektion, keine Host-Änderung); M3.3 Pilot mit Defektgegenprobe, nativer Sichtprüfung und Remote-Matrix; M3.4 bereichsweise Ausweitung (Dialoge → Listen → Navigation), je Bereich ein PR mit gezielten Tests; Consumer (STEPS, Chess & Chains) erst nach eigener Freigabe über den M1/M2-Pfad.

## 9. Reproduktion
`python3 design_inventar.py 01_Repository/Glide/src/glide > inventar.json` (nur lesend, im Review-Archiv `glide-m31-2026-12-19`); `python3 -B tests/tools/design_inventory.py --out ob01.json` (vorhandenes OB01-Werkzeug). Beide Läufe ändern keine Datei im Repository.
