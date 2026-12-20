# M3.2 – Gemeinsamer semantischer Gestaltungsvertrag und M3.3-Pilotvorbereitung

Stand 20.12.2026 · Basis Main `b6143008` (Tree `f1499e74`) · Glide 1.4.0 (Komponentenstände dieser Angabe sind historisch dokumentiert und nicht fortgeschrieben; aktuell siehe Übergabe, Abschnitt Status 1.4.0) · System V1.139.0 · Shell 0.21.2 · Bento 0.10.2 · Grundlage: [Glide_M3_1_Designinventar.md](Glide_M3_1_Designinventar.md)

Dies ist ein **Entwurf zur Inhaberentscheidung**. Es wurde kein Produktcode geändert, keine Token-Architektur eingeführt, kein Consumer-Pin gewechselt und keine Version erhöht. Isolierte Machbarkeitsproben sind erlaubt, wurden aber nicht benötigt: Die Aussagen stützen sich auf Quellanalyse und vorhandene Prüfwerkzeuge. Nicht jeder Zahlenwert wird zum Token.

## 1. Auswertung des M3.1-Inventars (Ableitungen)
1. **Die Skala existiert, die Rollen fehlen.** `ui_design.SPACING` und `BentoTokens` enthalten 20 Stufen, aber nur wenige Rollen (`gap_*`, `card_padding_*`, Radien, Schriftrollen, `task`-Zeilenhöhe). In `app.pyw` stehen 847 Abstandsargumente als Direktzahl, 123 als `SPACING[n]`, nur 6 als benannter Token. Der Host nutzt die Skala also als Zahlenvorrat, nicht als Vertrag.
2. **Die Streuung liegt in Nachbarstufen.** Horizontal: 6 (51), 8 (98), 10 (56), 12 (47); vertikal: 4 (137), 6 (109), 8 (119), 10 (100), 12 (77). Gleiche Funktion (Dialogabschnitt, Formularzeile, Knopfleiste) taucht mit mehreren Nachbarwerten auf. Das ist die belegte Konsistenzschuld, nicht die Gesamtzahl.
3. **Technisch/fachlich nicht tokenisierbar** ist der größere Teil: Nullabstände (584 von 1115 Direktzahlen), Rahmen 0/1, 286 Canvas-Aufrufe, 98 Scrollbereiche, native Geometrie.
4. **Bento ist schon tokenbasiert** (`settings_view` 64 Verwendungen, `marketing`, `card`, `components`); die Hostansichten (Dialoge, Bibliothek, Schnellerfassung) sind es nicht. Der Gewinn liegt daher im Host, der Vertrag aber in der gemeinsamen Schicht.
5. **Skalierung ist zweigeteilt:** Schrift über `scaled_font_size` (Nominalwert + Schritt − 11, Minimum 8), Geometrie über `tk scaling`/Rollenfunktionen (D32). Ein Token-Vertrag muss beide Wege benennen, damit keine doppelte Umrechnung entsteht.

## 2. Architekturentscheidungsempfehlung
Vergleich siehe M3.1 Abschnitt 6. Ergänzende Kriterien aus der Code-Prüfung:
- Bento importiert heute keine Shell-Rollen für Abstände, sondern empfängt ein Mapping vom Host (`bento_token_values`). Das ist bereits eine **Host-Quelle** (Variante „C“ aus Bento 0.2.0) und die schwächste Form der Wahrheit: Die Skalen stehen zweimal (`ui_design.py` und `tokens.py`), ihre Gleichheit sichert nur ein Konsistenztest (`test_design_vertrag_konsistenz`).
- Shell 0.21.2 trägt D112/D113-Konstanten (Seitenleiste) bereits selbst; Bento verlangt Shell ≥ 0.19.1.

**Empfehlung A (Vertrag als tk-freies Modul in der Shell, Bento projiziert, Host überschreibt).** Gründe: bestehende Importrichtung, ein Verteilweg (Framework-Checkpoint, 73 Dateien), kein dritter Paketpfad für zwei Consumer, Drift-Test deckt die Doppelquelle ab. **Rücknahmebedingung:** Muss ein Consumer die Bento-Schicht ohne Shell beziehen, oder wächst der Vertrag über Abstand/Typografie hinaus (Farben, Bewegung), ist B zu prüfen. **Nicht entschieden, bis der Inhaber wählt.**

## 3. Der semantische Gestaltungsvertrag (Entwurf)
Aufbau in vier Ebenen. Jede Rolle hat Zweck, Gültigkeit, Verantwortung, Anwendungsfälle und Skalierungsregel. Werte sind **Ausgangswerte aus dem Bestand**, keine neue Gestaltung; Änderungen sichtbarer Maße entscheidet erst M3.3 mit Vorher-/Nachher-Messung.

**Ebene 0 – Skala (unverändert):** 0,1,2,3,4,5,6,7,8,9,10,12,14,15,16,18,22,24,28,30. Neue Stufen nur mit Beleg.

**Ebene 1 – Abstandsrollen** (Verantwortung Shell-Vertrag; Host darf überschreiben, Verbraucher nie Rohzahl):
| Rolle | Zweck / Anwendungsfall | Startwert (Bestand) | Skalierung |
|---|---|---|---|
| `space.inline` | Abstand zwischen Symbol und Text, zwischen Chip und Chip | 4 | Geometrie ×tk scaling |
| `space.tight` | Label–Feld, Zeilen in einer Gruppe | 6 | dito |
| `space.control` | Knopf–Knopf in Aktionsleisten, Feldgruppen | 8 (`gap_compact`) | dito |
| `space.group` | Gruppe–Gruppe im Formular/Dialog | 12 (`gap_default`) | dito |
| `space.section` | Abschnitt–Abschnitt, Karte–Karte | 16 (`gap_relaxed`) | dito |
| `inset.dialog` | Außenrand Dialoginhalt | 24×18 (Schnellerfassung heute 24/18) | dito |
| `inset.card` | Karteninnenrand (D112) | 18×15, kompakt 12×10 | dito |
| `inset.field` | Texteinzug im Feld | `FIELD_TEXT_INSET` | dito, Textachse D115 |
| `inset.row` | Listenzeile innen | an `row_height.*` gebunden | dito |
| `indent.nav` | Einzug je Navigationsebene | D113 | folgt D113 |

**Ebene 2 – Typografische Rollen:** `type.caption` 9, `type.small` 10, `type.body` 12, `type.subtitle` 13, `type.section` 16, `type.title` 22; Benutzerschritt klein/mittel/groß/sehr groß 10/11/12/14 wird **einmal** über `scaled_font_size` angewandt (Regel: Rolle × ein Schritt, nie zweimal). Zeilenhöhe folgt der Schrift (Mindestmaß je Rolle statt fester Pixel).

**Ebene 3 – Komponentenmaße:** `row_height.task` 36, `.compact` 28, `.action` 40; Bedienelementhöhe (D32-Grenze `d32_bedienkante_grenze`), `icon.size.s/m/l` (Kandidaten 12/16/20, aus dem Bestand zu belegen, nicht erfunden), `radius.card` 18, `.field` 16, `.button` 10, `.badge` 8, `.pill`, `border.hairline` 1, `border.none` 0, `dialog.min` (500×400 Schnellerfassung, zentriert mit 620×560).

**Ebene 4 – Layout- und Plattformregeln:** responsive Grenzen (Kompaktmodus Hauptfenster, Dialog-Mindestgröße, Spaltenmessung `today_columns`), Plattformanpassung nur über benannte Regeln (macOS Aqua/Windows DPI getrennt, native Menüs und Dialoge ausgenommen), Textachse D115: Text links, Zahlenvergleichsspalten rechts, Zentrierung nur als dokumentierte Ausnahme.

**Verantwortlichkeiten:** Shell-Vertrag besitzt Namen, Standardwerte, Skalierungsregel und Drift-Test; Bento projiziert und darf Rollen für seine Komponenten bündeln; Host überschreibt nur dokumentiert (Produktidentität bleibt Hostsache); Consumer (STEPS, Chess & Chains) übernehmen den Vertrag erst nach eigener Freigabe und dürfen Standardwerte überschreiben.

**Ausdrücklich außerhalb des Vertrags:** Nullabstände, Canvas-/Zeichenkoordinaten, Kalender- und Brettraster, Scrollbereichsberechnungen, native Plattformgeometrie, einmalige fachliche Maße, dynamisch berechnete Spaltenbreiten (Eingangsgrößen dürfen rollenbasiert sein).

## 4. Designqualität (Ziel jenseits der Zentralisierung)
Sichtbare Verbesserungen sollen entstehen durch: (a) **ein Textbeginn je Gruppe** statt Mischung aus 6/8/10 px; (b) **ein vertikaler Rhythmus** je Dialog (`tight` → `group` → `section`); (c) **gleiche Dialogränder und Aktionsleisten** in allen Dialogen; (d) konsistente Informationsdichte pro Rolle; (e) Lesbarkeit bei kleinen Fenstern über Mindestmaße und Umbruch statt Abschneiden; (f) Tastatur- und Fokusreihenfolge unverändert. Glides Identität (Farben, Logo, Tonfall) und die Anforderungen von STEPS und Chess & Chains bleiben Hostsache und werden nicht vereinheitlicht.

## 5. M3.3 – Pilotumfang
**Empfehlung:** Schnellerfassung (`show_quick_capture`, `app.pyw` ab Zeile ~61351). Sie enthält Dialograhmen, Titelfeld, Zähler, Listenwahl, Hinweis/Vorschau, Mehrzeilenfeld, Meldung und Aktionsleiste – also fast alle Rollen aus Ebene 1–3 auf kleinem Raum (21 Abstandsausdrücke, 11 verschiedene Werte, nur 2 Direktzahlen, 1 nicht auflösbarer Ausdruck `FIELD_PAD_X`). Zweiter, optionaler Pilot: Bibliothek (`refresh_library_page`, 9 Werte).
- **Betroffene Module:** neues tk-freies Shell-Vertragsmodul (neu), `glide_bento/tokens.py` (Projektion), `ui_design.py` (Brücke/Host-Overrides), `app.pyw` (nur `show_quick_capture` und die Helfer `_capture_text_field`, `_make_field_label`, `_make_dialog_button`), Tests. WA-50: `app.pyw` darf **kein** Methodenbudget (2055) verbrauchen; Logik gehört in das Modul.
- **Vorher-/Nachher-Geometrie:** je Rolle gemessene Widget-Abstände (Position benachbarter Widgets per `winfo_*`) in 100 %, 150 %, 200 %, DE/EN, Hell/Dunkel, kleinste Dialoggröße; Ausgabe als Tabelle Rolle → Ist-Pixel → Soll-Pixel.
- **Erwartete Verbesserung:** vertikaler Rhythmus 5/6/8/12 → 3 Rollenstufen, gemeinsame Außenränder 24/18 wie die Dialogrolle, Aktionsleiste auf `space.control`.
- **Regressionstests:** `test_eingabe3333`, `test_features323`, `test_lokalisierung_d93`, `test_arbeitsmodi`, `test_uiux_paket` (Knopfflächen), Drift-Test Rollen ↔ `BentoTokens` ↔ `ui_design`, Tk-/Importfreiheit des Vertragsmoduls, Byteparität Checkpoint.
- **Abnahmekriterien (messbar):** (1) jede Pilotrolle hat genau einen Wert je Skalierungsstufe; (2) Abweichung zur Ist-Geometrie ≤ 0 px für bewusst unveränderte Rollen und ≤ 2 px für bewusst vereinheitlichte (in der Tabelle begründet); (3) ein gemeinsamer linker Textrand je Gruppe (Streuung 0 px); (4) Dialog bei Mindestgröße ohne Abschneiden von Knöpfen/Meldungen, (5) Tastatur-Tabreihenfolge und Fokus unverändert, (6) kein neuer Rohzahlwert im Pilotbereich (statisch geprüft), (7) Vollmatrix grün, persönliche Sichtabnahme macOS und Windows separat.
- **Migrationsstrategie:** Vertrag und Drift-Test zuerst ohne Host-Änderung; dann Pilot als eigener PR; je Bereich ein PR; keine Suchen-und-Ersetzen-Läufe; Rohzahlen werden nur dort ersetzt, wo die Rolle eindeutig ist.
- **Rückkehrstrategie:** Pilot-PR ist isoliert revertierbar (kein Datenformat, keine Version); Vertragsmodul bleibt ohne Verbraucher unschädlich; Consumer-Pin bleibt unverändert; Checkpoint wird erst nach Freigabe neu erzeugt.

## 6. Risiken
Doppelumrechnung der Skalierung; visuelle Regression ohne persönliche Abnahme (Windows-DPI und Screenreader sind weiter offen); Überabstraktion (Rollen nur aus gemeinsamem Zweck, nicht gleichem Zahlenwert); Drift Shell ↔ Bento ↔ Host; Methodenbudget WA-50; keine neuen visuellen Aufnahmen vorhanden (macOS hat keine automatische Aufnahme, `tests/tools/screenshots.py` ist Linux/Xvfb).

## 7. Entscheidungen des Inhabers (offen)
1. Variante A (Empfehlung) oder B für die Token-Quelle.
2. Freigabe M3.2-Umsetzung: Vertragsmodul, Projektion, Drift-Test (ohne Host-Änderung).
3. Pilot: Schnellerfassung (Empfehlung) oder Bibliothek.
4. Zulässige sichtbare Abweichung beim Pilot (Empfehlung: ≤ 2 px bei begründeter Vereinheitlichung).
