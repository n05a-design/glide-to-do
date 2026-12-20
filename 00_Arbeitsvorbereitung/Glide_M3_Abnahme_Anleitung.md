# Glide M3 – persönliche Abnahme: Start und Prüfliste

Stand: 20.12.2026 (inhaltlich Stand 19.12.2026) (Design Quality Review II, lokaler Kandidat, nur der Windows-Teststand V1.140.6 gepusht) · Glide 1.4.0 (Komponentenstände dieser Angabe historisch: Glide 1.3.1, System V1.140.14) · Shell 0.22.1 · Bento 0.11.0 · Formate 27/2/2/2

| | Commit | Zweck |
|---|---|---|
| **M3-Kandidat** | `ca45538f5f2b330fd014a3cb360cefb77fb69903` (Tree `ea9ad83fb8f66731b7c7376aa7de737f737175b4`), Branch `claude/glide-m3-design-system-pilot`, Draft-PR 268 | Prüfling |
| **Main (vorher)** | `4f7a3793ecc6e7ed28afca1f15f6b9abd3dbe50b` | Vergleichsstand |

Alle Starts verwenden einen **frischen, künstlichen Datenbestand** in einem eigenen Ordner (`GLIDE_DATA_DIR`). Ihre echten Glide-Daten werden nicht berührt, vorhandene Arbeitskopien und lokale Stände bleiben unverändert (es werden getrennte Worktrees verwendet, keine Branch-Wechsel). Beide Stände starten mit **denselben Optionen** (Sprache, Design, Schriftstufe) und leeren Daten, damit der Vergleich fair ist. Es läuft immer nur ein Glide-Fenster nach dem anderen.

## macOS (dieser Mac, native Runtime Python 3.14.11 / Tk 9.1.0)

Die beiden Stände liegen fest gepinnt als getrennte Worktrees unter `$HOME/gq/glide-abnahme/m3` und `$HOME/gq/glide-abnahme/main`.

**Nur M3-Kandidat, deutsch, hell:**

```bash
"$HOME/gq/glide-g62-development-2026-12-17/qa-aqua/venv/bin/python" -B "$HOME/gq/glide-abnahme/abnahme_start.py" "$HOME/gq/glide-abnahme/m3" --sprache de --design light --schrift mittel
```

**Direkter Vergleich (erst M3, nach dem Schließen Main; gleiche Optionen):**

```bash
"$HOME/gq/glide-abnahme/abnahme_vergleich.sh" de light mittel
```

Optionen: Sprache `de|en`, Design `light|dark`, Schrift `klein|mittel|gross`. Beispiele für die Wiederholung: `en dark mittel`, `de light gross`. Der Commit des gestarteten Stands wird vor dem Start ausgegeben (`rev-parse HEAD`); er muss mit der Tabelle oben übereinstimmen.

Schnellerfassung öffnen: **Cmd+Alt+N** oder die Schaltfläche in der Kopfzeile.

## Windows (PowerShell 5.1 oder 7, Python 3.14 mit Tk 9.1)

Voraussetzung: Git und Python 3.14 (Referenz ist Tk 9.1). Prüfen:

```powershell
py -3.14 -c "import tkinter; print(tkinter.TkVersion)"
```

Wenn hier 8.6 steht, ist es nicht die Referenz-Runtime; Ergebnisse dann ausdrücklich als „Tk 8.6“ vermerken.

**1. Eigenes Verzeichnis, vorhandene Arbeitskopie unangetastet**

Option A, mit vorhandenem Klon (der Arbeitsbaum darf Änderungen enthalten; Worktrees sind getrennt):

```powershell
$Repo  = "C:\Pfad\zum\vorhandenen\glide-to-do"
$Basis = "$env:USERPROFILE\glide-abnahme"
New-Item -ItemType Directory -Force $Basis | Out-Null
git -C $Repo fetch origin claude/glide-m3-design-system-pilot main
git -C $Repo -c core.longpaths=true worktree add --detach "$Basis\m3"   ca45538f5f2b330fd014a3cb360cefb77fb69903
git -C $Repo -c core.longpaths=true worktree add --detach "$Basis\main" 4f7a3793ecc6e7ed28afca1f15f6b9abd3dbe50b
```

Option B, ohne vorhandenen Klon (schlanker Klon, danach dieselben `worktree add`-Befehle mit `$Repo = "$Basis\repo"`):

```powershell
$Basis = "$env:USERPROFILE\glide-abnahme"
New-Item -ItemType Directory -Force $Basis | Out-Null
git clone --filter=blob:none --no-checkout https://github.com/n05a-design/glide-to-do.git "$Basis\repo"
```

**2. Exakten Commit verifizieren (beide Zeilen müssen `OK` ergeben)**

```powershell
if ((git -C "$Basis\m3"   rev-parse HEAD) -eq "ca45538f5f2b330fd014a3cb360cefb77fb69903") { "M3 OK" }   else { "M3 FALSCH" }
if ((git -C "$Basis\main" rev-parse HEAD) -eq "4f7a3793ecc6e7ed28afca1f15f6b9abd3dbe50b") { "Main OK" } else { "Main FALSCH" }
```

**3. Startskript** `abnahme_windows.ps1` (liegt dieser Anleitung bei) nach `$Basis` kopieren. Falls die Ausführung blockiert ist: `powershell -ExecutionPolicy Bypass -File ...` verwenden (ändert keine Systemeinstellung).

**4. Starten, nacheinander**

```powershell
& "$Basis\abnahme_windows.ps1" -Ordner "$Basis\m3"   -Sprache de -Design light -Schrift mittel
& "$Basis\abnahme_windows.ps1" -Ordner "$Basis\main" -Sprache de -Design light -Schrift mittel
```

Schnellerfassung: **Strg+Alt+N**. Danach mit `-Sprache en -Design dark` und `-Schrift gross` wiederholen.

**5. Aufräumen (optional, nur die eigenen Worktrees)**

```powershell
git -C $Repo worktree remove "$Basis\m3"
git -C $Repo worktree remove "$Basis\main"
```

## Prüfliste (je Punkt: vorher = Main, nachher = M3; ✔ besser / = gleich / ✘ schlechter)

| # | Prüfpunkt | Wie | Ergebnis |
|---|---|---|---|
| 1 | Gesamteindruck der Schnellerfassung | Öffnen, ansehen, schließen | |
| 2 | Textachsen | Titel, Beschriftungen, Feldtext, Hinweise stehen sauber untereinander (zwei Achsen) | |
| 3 | Abstände und Gruppierung | Titel, Felder, Hinweise, Option, Meldung wirken geordnet, nichts gedrängt | |
| 4 | Typografie | Titel größer als Beschriftungen, Hinweise ruhiger | |
| 5 | Hell und dunkel | Beide Designs, Kontrast lesbar | |
| 6 | Deutsch und Englisch | Beide Sprachen, nichts abgeschnitten | |
| 7 | Tastatur | Tab, Umschalt+Tab durch alle Elemente; Return erfasst; Esc bricht ab | |
| 8 | Fokusindikator | Auf jedem Element sichtbar | |
| 9 | Feste Aktionsleiste | Bei verkleinertem Fenster bleiben „Erfassen“ und „Abbrechen“ sichtbar | |
| 10 | Scrollbarer Inhalt | Fenster niedrig ziehen: Bildlaufleiste erscheint, Inhalt scrollt; wieder hoch: Leiste verschwindet | |
| 11 | Mindestgröße 500 × 400 | Auf Minimum ziehen: alles erreichbar, Meldung sichtbar | |
| 12 | Fehlerzustand | Ungültiges Datum eingeben, Erfassen: Meldung sichtbar, Eingaben bleiben | |
| 13 | Bestätigung | „Danach eine weitere Aufgabe erfassen“ an, erfassen: Bestätigung sichtbar | |
| 14 | Wiederholte Erfassung | Mehrere Aufgaben hintereinander, Fokus kehrt zum Titelfeld zurück | |

### Nur Windows, echte Anzeigeskalierung

Einstellungen › System › Anzeige › Skalierung auf **100 %, 125 %, 150 %, 200 %** stellen. Nach jeder Änderung Glide neu starten (bei Zweifel Windows ab- und neu anmelden), dann Punkte 1, 7 und 9 bis 11 wiederholen.

| Skalierung | Fenstergröße/Position wirkt natürlich | Nichts abgeschnitten | Fokus sichtbar | Bemerkung |
|---|---|---|---|---|
| 100 % | | | | |
| 125 % | | | | |
| 150 % | | | | |
| 200 % | | | | |

Zusätzlich: Wechsel des Fensters zwischen Monitoren mit unterschiedlicher Skalierung (falls vorhanden); Fensterposition und -größe nach Neustart; Windows-Fokusverhalten (Dialog bekommt Fokus, Rückkehr zum Hauptfenster).

**Hinweis:** Die auf dem Mac gemessene Schriftskalierung (`tk scaling` ×1,5/×2,0) ist eine Simulation und **kein** Ersatz für diese Windows-DPI-Prüfung. Ein Ergebnis gilt erst, wenn Sie es hier eintragen.

## Rückmeldung
Bitte je Punkt ✔/=/✘ und bei ✘ einen Satz oder einen Screenshot (macOS: Cmd+Shift+4, Windows: Win+Shift+S). „Abgenommen“ oder „nicht abgenommen“ als Gesamtentscheidung.


## Zusätzliche Abnahmepunkte R02 (Schnellerfassung)
1. **Bearbeitung nach Fehler:** Fenster auf die kleinste Größe ziehen, in „Fällig“ „kein Datum ???“ eingeben, „Erfassen“ drücken. Die Fehlermeldung unten ist sichtbar. Ohne Mausklick weiterschreiben, Rücktaste, Entf, Pfeiltasten: das Feld „Fällig“ erscheint wieder im Sichtfeld, der Cursor bleibt darin. Shift/Strg/Alt/Cmd allein bewegen nichts; ein Klick auf die Meldung auch nicht. Tab/Umschalt-Tab wandern wie gewohnt.
2. **Speicherbestätigung:** „Danach eine weitere Aufgabe erfassen“ anhaken, Titel eingeben, „Erfassen“. Ohne Bildlauf erscheint die Bestätigung: im Aktionsbereich links (natürliche Größe: mit Listenname; mittlere Breite: „Aufgabe gespeichert“; kleinste Größe: Zeile über den Schaltflächen). Der Fokus liegt im leeren Titelfeld, alle drei Schaltflächen sind sichtbar. Nach einem Fehler verschwindet die Bestätigung, nach neuem Speichern erscheint sie wieder.
3. **Prüfen in:** Deutsch und Englisch, helles und dunkles Design, größere Schrift, sehr langer Listenname.

## Entwicklungskandidat Design Quality Review II (VIS-01 bis VIS-06, UX-01, UX-02)

Der Kandidat liegt auf Branch `claude/glide-vis-ux-integration-v3`, aufgesetzt auf dem gepushten Windows-Teststand (V1.140.6, `5d978254`): V1.140.7 VIS, V1.140.8 Schnitt B, V1.140.9 Schnitt C, V1.140.10 Symbolstart-Korrektur, V1.141.1 Inhaberabnahme-Dokumentation.

**Start exakt dieses Stands (ohne neuen Klon, ohne Ihre echten Daten):** Der vorhandene Abnahme-Worktree `$HOME/gq/glide-abnahme/m3` wird auf den Kandidaten gesetzt (nur ein Worktree-Wechsel, keine Kopie des Repositorys):

```bash
git -C "$HOME/gq/g62-abschluss" worktree list
git -C "$HOME/gq/glide-abnahme/m3" checkout --detach claude/glide-vis-ux-lokal
```

Gestartet wird immer mit dem geprüften Interpreter (CPython 3.14.11 / Tk 9.1.0) und dem Zusatz `--erwarte-commit`: stimmt der Stand des Ordners nicht, bricht der Start ab und startet nichts. `--daten` zeigt auf einen Wegwerfordner; der Start verweigert den produktiven Glide-Datenordner.

### Vier Prüfumgebungen

| # | Umgebung | Befehl (Commit durch den Wert aus dem Bericht ersetzen) |
|---|---|---|
| 1 | **Leer, synthetisch** (Standard, Abschnitte oben) | `PY -B abnahme_start.py $HOME/gq/glide-abnahme/m3 --erwarte-commit COMMIT --sprache de` |
| 2 | **Voll, Stadtlicht** (deutsch) | `PY -B abnahme_start.py $HOME/gq/glide-abnahme/m3 --erwarte-commit COMMIT --showcase de --daten /tmp/glide-abnahme-stadtlicht` |
| 3 | **Voll, City Light** (englisch) | `PY -B abnahme_start.py $HOME/gq/glide-abnahme/m3 --erwarte-commit COMMIT --showcase en --sprache en --daten /tmp/glide-abnahme-citylight` |
| 4 | **Additiv: Showcase-Projekt in leere Umgebung importieren** | Umgebung 1 starten, dann **Datei › Importieren › Listen/Ordner aus Glide-Sicherung hinzufügen** und `05_Probelisten_Testdaten/Showcase/Glide-Showcase.glidebackup` (englisch: `en/Glide-Showcase.glidebackup`) wählen. Vorlagen: `Glide-Showcase.glidetemplates` über **Datei › Vorlagen**. |

`PY` steht für `"$HOME/gq/glide-g62-development-2026-12-17/qa-aqua/venv/bin/python"`, `abnahme_start.py` liegt in `$HOME/gq/glide-abnahme/`. Beim ersten Start einer Showcase-Umgebung wird `Glide-Showcase_App.glideapp` in den frischen Datenordner eingespielt (wie der bisherige Showcase-Starter), danach öffnet die App; jeder weitere Start mit demselben `--daten` setzt dort fort. Den Datenordner löschen, um neu zu beginnen. Die Startzeile gibt Commit, Interpreter, Quellordner und Datenordner aus – das ist der Nachweis, welcher Stand läuft.

### Zusätzliche Abnahmepunkte (VIS-05, VIS-06, UX-01, UX-02)
1. **VIS-05:** Kopfkachel einer Liste: kein leerer Streifen zwischen Titel/Unterzeile und Eingabezeile; der Abstand ist der kleine Steuerabstand (8 px), die Kachel ist rund 134 px hoch. Über dem Einstellungsfuß der Seitenleiste bleiben 12 px.
2. **VIS-06:** Einstellungen › Über diese App › Über Glide: eine Zeile mit einem Herz („♥ Mit Herz programmiert (KI-verstärkt) und gestaltet (ohne KI).“ / „♥ Coded with heart (AI-assisted) and designed without AI.“), gleiche Schrift und Farbe, bei schmalem Fenster sauberer Umbruch.
3. **UX-01:** Lupe öffnen und nacheinander „Backup“, „Sicherung“, „Datensicherung“, „Glide Backup importieren“, „App-Sicherung wiederherstellen“, „.glideapp“ eingeben (englisch: „restore app backup“, „task backup“, „import project“): Die Sicherungsaktionen erscheinen, Aufgaben- und App-Sicherung sowie ergänzend und ersetzend sind am Titel unterscheidbar; Auswahl öffnet nur die gewohnte Abfrage.
4. **UX-02:** **Datei › Importieren** und **Datei › Exportieren** enthalten die Sicherungseinträge (Importieren: Aufgabensicherung laden – ersetzt alle Listen; Listen/Ordner hinzufügen – ergänzt; App-Sicherung wiederherstellen. Exportieren: Aufgabensicherung speichern; App-Sicherung speichern). Das Untermenü **Datei › Sicherungen** besteht weiter. In den Umgebungen 2 und 3 ein Wiederherstellen **abbrechen**, um die Vorschau und die Rückfrage zu sehen (nichts wird verändert).
5. **Fenstergröße:** Die App erzwingt mindestens 860 × 700; kleiner gezogene Fenster springen auf diese Größe zurück. Alle Abnahmen „kleines Fenster“ gelten daher bei 860 × 700.
