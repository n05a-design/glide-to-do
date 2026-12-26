# Glide M3 – Referenzstandard für Formulardialoge (Schnellerfassung)

Stand: 26.12.2026 · Glide 1.4.2, System V1.141.29 · Grundlage: produktive Schnellerfassung (`ListApp.show_quick_capture`, M3.3-Pilot) und Gestaltungsvertrag D115 (`glide_shell/design_contract.py`, 26 Rollen, siehe `Glide_M3_2_Rollenreferenz.md`). Dieser Standard beschreibt, **was die Schnellerfassung heute tatsächlich tut**; er führt weder eine zweite Token-Quelle noch neue Framework-Komponenten ein. Wo eine Zahl steht, stammt sie aus einer Rolle des Vertrags oder aus einem Widget der Schnellerfassung, gemessen mit `tests/tools/pilot_geometrie.py`.

Der Standard gilt für **neue** Formulardialoge sofort und für bestehende erst, wenn ihr M3.4-Paket freigegeben und migriert ist. Bis zur persönlichen Pilotabnahme bleibt jede Migration gesperrt.

## 1. Aufbau eines Formulardialogs

Von oben nach unten, alles in einem Bildlaufbereich, ausgenommen die Aktionsleiste:

1. Überschrift
2. Pflichtfeld mit Beschriftung (erstes Feld, bekommt den Anfangsfokus)
3. optionale Felder in Gruppen
4. Hinweis- und Vorschauzeilen unter dem Feld, auf das sie sich beziehen
5. Option „Danach …“ (Kontrollkästchen) als letztes Element der Gruppen
6. Meldungszeile (Fehler und Bestätigung)
7. **Aktionsleiste**, fest am unteren Rand, nie im Bildlauf

| Teil | Regel | Rolle / Wert |
|---|---|---|
| Innenrand des Dialogs | links/rechts 24, oben/unten 18 – gilt für Inhalt **und** Aktionsleiste | `inset.dialog` (24, 18) |
| Textachsen | Überschrift, Beschriftungen, Hinweise, Option linksbündig auf **x = 24**; Eingabetext im Feld auf x = 37 (Feldrand + Innenabstand) | folgt aus `inset.dialog` |
| Überschrift | Schriftgröße 16 fett; 6 px Abstand zur ersten Beschriftung | `type.section`, `space.tight` |
| Beschriftung → Feld | 6 px | `space.tight` |
| Feldgruppe → nächste Gruppe | 12 px (Beschriftung der Folgegruppe beginnt 12 px nach dem Feld bzw. der Hinweiszeile) | `space.group` |
| Hinweis-/Vorschauzeile unter dem Feld | 6 px Abstand, Schriftgröße 10 (`type.small`), mehrzeilig umbrochen | `space.tight`, `type.small` |
| Zähler im Feld (rechts) | 4 px vor dem Zähler, 6 px zum Feldrand, Schriftgröße 9 | `space.inline`, `space.tight`, `type.caption` |
| Eingabefeld | Feldrahmen 1 px, Feldhöhe 40 px, Eingabetext Schriftgröße 11 | `border.hairline`, `control.dialog` (40) |
| Mehrzeiliges Feld | Rahmen 1 px; **Tab verlässt das Feld**, es fügt keinen Tabulator ein | `border.hairline` |
| Meldungszeile | 8 px über der Aktionsleiste bzw. nach dem letzten Element, linksbündig, mehrzeilig umbrochen | `space.control` |
| Aktionsleiste | unten, rechtsbündig, Schaltflächenhöhe 40, 8 px zwischen den Schaltflächen | `control.dialog`, `space.control` |

## 2. Aktionen

- Reihenfolge von links nach rechts: **Sekundär (Abbrechen) · weitere Primärvariante (z. B. „Erfassen & öffnen“) · Primär (Erfassen)**. Die Primäraktion steht ganz rechts.
- Farbe: Primär `confirm`, weitere Primärvariante `accent`, Abbrechen `muted`.
- Tasten: **Return** löst die Primäraktion aus (nicht im mehrzeiligen Feld), **Strg/Cmd+Return** immer, **Esc** bricht ab und bewahrt den Entwurf.
- Schaltflächenbreiten sind feste Textbreiten (110/158/110); bei langen Beschriftungen wächst die Schaltfläche mit dem Text, nie umgekehrt.

## 3. Fokus und Tastatur

- Der Anfangsfokus liegt im ersten Feld.
- Tab/Umschalt+Tab durchlaufen alle Bedienelemente in der Lesereihenfolge von oben nach unten; die Reihenfolge ist die Pack-Reihenfolge, nicht eine zweite Liste.
- **Fokusanzeige:** der Feldrahmen wechselt von `input_border` auf `selection`; bei Kontrollkästchen und Schaltflächen zeichnet das jeweilige Bedienelement seinen eigenen Fokus. Die Rahmenbreite bleibt 1 px, damit die Geometrie beim Fokuswechsel nicht springt.
- Erhält ein Element im Bildlaufbereich den Fokus, wird es **sichtbar gescrollt** (8 px Rand).
- Eine Meldung (Fehler wie Bestätigung) wird ebenfalls sichtbar gescrollt; Fehler stehen in `delete`, Bestätigungen in `confirm`, Hinweise in `muted`.

## 4. Größen, Skalierung, Umbruch

- **Natürliche Größe** = Inhaltshöhe, höchstens 88 % der Bildschirmhöhe (`DIALOG_MAX_SCREEN_SHARE`), Anfangsgröße mindestens 620 × 560.
- **Kleinster unterstützter Bereich** = `minsize` des Dialogs (Schnellerfassung 500 × 400). Unterhalb der natürlichen Höhe erscheint der **Bildlauf**, nie abgeschnittener Inhalt. Eine Vergrößerung der Mindestgröße ersetzt keinen Bildlauf.
- Schriftstufen: `scaled_font_size(nominal, step)` des Vertrags; Abstände skalieren geometrisch mit der Anzeige, nicht mit der Schriftstufe.
- Hinweis- und Meldungszeilen umbrechen bei `Breite − 48` (mindestens 240); Beschriftungen dürfen nicht abgeschnitten werden, sie umbrechen.
- Lange Eingaben (Titel bis zur Grenze `CONTAINER_TITLE_MAX`) scrollen im Feld; der Zähler zeigt „noch n“ bzw. „n zu viel“.

## 5. Nicht Teil des Standards

Ausnahmen aus `EXCLUDED` bleiben Sache der Ansicht: Nullabstände, Zeichen- und Kalenderkoordinaten, Bildlaufbereiche zur Laufzeit, native Dialoge, dynamische Spaltenbreiten, einmalige Fachmaße (Bildvorschau, Pixelwerkstatt), Seitenleiste (D113) und die Spaltenschwellen der Startseite.

## 6. Prüfung eines Dialogs gegen den Standard

Mit `python3 tests/tools/pilot_geometrie.py --out <Ordner> --zustaende [--bild]` entsteht ein reproduzierbarer Nachweis für die Schnellerfassung; für jeden migrierten Dialog wird derselbe Ablauf mit synthetischen Daten wiederholt (Bedingungen siehe `Glide_M3_4_Migrationsplan.md`). Abnahme gegen diesen Standard heißt: Textachsen, Gruppenabstände, Aktionsleiste und Fokusanzeige stimmen mit den Tabellen oben überein oder weichen **mit Begründung** ab; Abweichungen stehen im Dialogbericht, nicht in einer neuen Rolle.
