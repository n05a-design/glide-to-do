# Glide M3.3 – Pilotbericht Schnellerfassung

Stand: 20.12.2026 · lokaler Entwicklungsschnitt (nicht gepusht) · System V1.140.0, Shell 0.22.0, Bento 0.11.0, App 1.4.0 (Komponentenstände dieser Angabe sind historisch dokumentiert und nicht fortgeschrieben; aktuell siehe Übergabe, Abschnitt Status 1.4.0) · Plattform der Messungen: **macOS 27.3 arm64, CPython 3.14.11, Tcl/Tk 9.1.0 (Aqua)**, `tk scaling` 1,3346, synthetische Daten in isolierter Ablage (`GLIDE_DATA_DIR`). Windows- und Sichtabnahme durch den Inhaber stehen **aus**.

## 1. Gegenstand und Grenzen

Die produktive Schnellerfassung (`ListApp.show_quick_capture`) nutzt als einzige Ansicht Rollen des Gestaltungsvertrags (`ui_design.quick_capture_layout()`, Rollen `inset.dialog`, `space.tight/group/control/inline`, `border.hairline`). Format, Speicherlogik und Domänenfunktionen sind unverändert. Außerhalb dieser Funktion hat sich kein Programmcode geändert: ein AST-Vergleich von `app.pyw` gegen Main zeigt **nur** `show_quick_capture` und die darin liegenden Hilfsfunktionen als verändert; in `ui_design.py` nur die neue Funktion `quick_capture_layout`.

## 2. Vorher-/Nachher-Geometrie (Token-Pilot, Commit M3.3)

Sechs Bedingungen (DE/EN, hell/dunkel, Schriftstufe mittel/groß, Dialog normal/kleine Vorgabe 620 × 560). Ergebnis (siehe `vergleich.md`):

- Alle horizontalen Positionen und Breiten unverändert (Textachsen 24 und 37 px).
- Senkrecht nur Rollenabstände: Titel→Beschriftung 4→6, Beschriftung→Feld und Hinweiszeile 5→6, Aktionsleiste unterer Rand 16→18. Kein Einzelabstand ändert sich um mehr als 2 px; Gruppenabstand (12) und Meldungsabstand (8) bleiben.
- Natürliche Dialoghöhe +11 px (603 → 614; bei großer Schrift 620 → 631).
- Keine abweichende Widgetanzahl, kein Widget außerhalb des Dialogs.

Das belegt **Geometrie**, nicht „besseres Aussehen“; die Aufnahmen (`vorher_*.png`, `nachher_*.png`) sind die Grundlage der Sichtabnahme.

## 3. Befund Kleinfenster (620 × 560 / 500 × 400)

**Frage 1 – Liegt die Größe im unterstützten Fenstervertrag?** Ja. 620 × 560 ist die *Anfangsgröße* (`_center_dialog(min_width=620, min_height=560)`), die *deklarierte Mindestgröße* ist `minsize(500, 400)`; der Dialog ist frei vergrößer- und verkleinerbar. Die natürliche Höhe (614 px, bei großer Schrift 631 px) wird auf 88 % der Bildschirmhöhe begrenzt (`DIALOG_MAX_SCREEN_SHARE`). Rechnerisch betroffen sind damit auch Bildschirme mit weniger als etwa 700 logischen Pixeln Höhe (z. B. Full-HD mit 200 % Skalierung = 540 px).

**Frage 2 – Was ging verloren?** Gemessen im **Ausgangsstand** (Main, unverändert): bei 500 × 400 sind ab der Hinweiszeile alle Widgets nicht abgebildet (`winfo_ismapped = 0`): Vorschau „Fälligkeit …“, Beschreibungsfeld, Option „Danach eine weitere Aufgabe erfassen“ **und die Meldungszeile** (Fehler/Bestätigung). Bei 620 × 560 fehlten Option und Meldungszeile. Die Aktionsleiste blieb sichtbar, weil sie zuerst gepackt wird. Das ist ein echter Defekt im unterstützten Bereich, kein Artefakt einer erzwungenen Größe; ein fehlerhaft eingegebenes Datum wurde nicht sichtbar gemeldet.

**Korrektur (eigener Commit, getrennt vom Token-Pilot):** Der Inhalt liegt in einem Bildlaufbereich (Canvas + `ThemedAutoScrollbar`, wie `_daily_dialog`); die Aktionsleiste bleibt fest. Die Leiste erscheint nur bei Bedarf, die natürliche Größe bleibt gleich (876 × 614 / 956 × 631, gemessen). Fokus und Meldungen werden ins Sichtfeld gescrollt. Mindestgrößen wurden **nicht** angehoben; andere Dialoge sind unverändert.

**Nachweis:** `tests/integration/test_eingabe3333.py` prüft jetzt bei 500 × 400: Bildlauf nötig, Aktionsleiste sichtbar, Option erreichbar, Fehlermeldung sichtbar, nichts gespeichert. Der Test **scheitert auf dem unkorrigierten Main** (kein Bildlaufbereich) und besteht mit der Korrektur. `pilot_geometrie.py --zustaende` bestätigt für 620 × 560, 500 × 400, zurück und 900 × 700 (dynamische Größenänderung), dass das unterste Element jeweils erreichbar ist.

## 4. Ergänzende Zustandsnachweise (macOS, DE, hell)

| Zustand | Ergebnis |
|---|---|
| Fokusreihenfolge | 9 Stationen von der Liste bis zum Titelfeld, jede im Sichtbereich; Fokus auf einem Feld zeigt violetten Rahmen (`selection`) statt grauem (`input_border`) |
| Lange Beschriftungen / langer Titel (154 Zeichen zu viel) | Feld scrollt, Zähler „154 zu viel“ in Rot, **keine** abgeschnittene Beschriftung |
| Mehrzeilige Hinweise | Hinweis und Fehlermeldung umbrechen bei kleiner Breite (Aufnahme bei 500 × 400) |
| Fehlerzustand (ungültiges Datum) | Meldung in `delete`-Rot, sichtbar, nichts gespeichert |
| Größere Schriftstufe | alle Elemente erreichbar |
| Simulierte Skalierung 150 % / 200 % (`tk scaling` ×1,5 / ×2,0) | alle Elemente erreichbar, kein abgeschnittener Text, Bildlauf bei 500 × 400 |

**Nicht belegt:** echte Windows-DPI-Skalierung, Screenreader, Hochkontrast, Tastaturwege unter Windows. Die Skalierungssimulation ändert wie unter Windows nur Schriftgrößen, nicht Pixelabstände; sie ersetzt die Windows-Prüfung nicht. Zufallsbefund außerhalb des Pilots: „übermorgen um 9 Uhr“ wird im Feld „Fällig“ als „Datum nicht erkannt“ gemeldet; Ursache nicht untersucht, nicht angefasst.

## 5. Flaky-Test `test_eingabe3333`

**Ursache belegt: nativer Fokus, kein Produktfehler.** `type_into_entry` setzt `focus_force()` und löst dann `event_generate('<KeyRelease>')` aus; Tk liefert Tastenereignisse nur an das Fokusfenster. Läuft gleichzeitig ein zweiter GUI-Prozess, bekommt die Anwendung den Fokus nicht, `root.focus_get()` ist `None`, die Hinweisleiste `_capture_hint` entsteht nie und der Test bricht später mit `AttributeError` ab.

| Messung | Ergebnis |
|---|---|
| Main, nacheinander | 6 von 6 bestanden |
| Entwicklungsstand, nacheinander | 6 von 6 bestanden |
| Main, 3 Prozesse gleichzeitig, 2 Runden | 4 von 6 scheitern mit `_capture_hint` fehlt |
| Diagnoseausgabe in den scheiternden Läufen | `focus_get() is None`, `entry_placeholder_active=False`, `view_mode=list` (Produktzustand in Ordnung); in den bestandenen: Fokus auf der Eingabezeile |

Die früheren „Flakes“ entstanden durch meine gleichzeitig gestarteten Hintergrundsuiten, nicht durch Testreihenfolge oder Zeitgeber. **Korrektur (minimal, ohne Sleep, ohne Abschwächung):** `entry_focus()` fordert den Fokus begrenzt erneut an und meldet sonst eindeutig „Eingabezeile erhielt keinen nativen Fokus: anderer GUI-Prozess aktiv? Suiten nacheinander starten.“ statt eines Folgefehlers. Unter Gleichzeitigkeit bleibt der Lauf ein Fehlschlag, jetzt mit klarer Ursache; Qualifizierungsläufe starten GUI-Suiten nacheinander.

## 6. Offene Punkte

Persönliche Sichtabnahme macOS und Windows, Windows-DPI/Screenreader (siehe `Glide_M3_3_Pilotabnahme.md`), Konformität weiterer Dialoge (M3.4, gesperrt).
